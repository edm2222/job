"""Multi-source ingestion for Germany & Switzerland physician jobs.

Sources (all 100% free, zero API keys required):
  1. Germany: Bundesagentur für Arbeit Official API (pc/v6/jobs)
  2. Switzerland (nationwide + deep Romandie): Swiss Job-Room / SECO API
  3. Direct Hospital ATS Feeds: configured in data/hospitals_de_ch.json (e.g. HUG SmartRecruiters)
"""

from __future__ import annotations

import datetime
import json
import random
import re
import time
from pathlib import Path

import requests

from pipeline.config import (
    BA_HEADERS,
    BA_PAGE_SIZE,
    BA_QUERIES,
    BA_URL,
    HOSPITALS_FILE,
    JOBROOM_HEADERS,
    JOBROOM_NATIONWIDE_QUERIES,
    JOBROOM_ONLINE_SINCE_DAYS,
    JOBROOM_PAGE_SIZE,
    JOBROOM_ROMANDIE_QUERIES,
    JOBROOM_URL,
    RAW_DIR,
    REQUEST_PACE_SEC,
    ROMANDIE_CANTONS,
    SMARTRECRUITERS_BASE,
)

RETRY_STATUS = {429, 500, 502, 503, 504}


def _slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def _request_with_retry(method: str, url: str, retries: int = 4, **kwargs) -> requests.Response:
    for attempt in range(retries):
        try:
            resp = requests.request(method, url, timeout=25, **kwargs)
        except requests.exceptions.RequestException as exc:
            wait = min(15, 2 ** attempt) * (0.5 + random.random())
            print(f"  [{type(exc).__name__}] retrying in {wait:.1f}s...")
            time.sleep(wait)
            continue

        if resp.status_code in RETRY_STATUS:
            wait = min(20, 2 ** attempt) * (0.5 + random.random())
            print(f"  [HTTP {resp.status_code}] retrying in {wait:.1f}s...")
            time.sleep(wait)
            continue

        return resp

    raise RuntimeError(f"Request failed after {retries} attempts: {url}")


def ingest_ba_germany(run_date: str) -> list[dict]:
    """Pull German physician postings from Bundesagentur für Arbeit v6 API."""
    out_dir = RAW_DIR / run_date / "ba_de"
    out_dir.mkdir(parents=True, exist_ok=True)
    rows: list[dict] = []

    print("==> Ingesting Germany (Bundesagentur für Arbeit v6)...")
    for query, max_pages in BA_QUERIES:
        total_reported = None
        pulled_q = 0
        for page in range(1, max_pages + 1):
            cache_file = out_dir / f"de__{_slug(query)}__p{page}.json"
            if cache_file.exists():
                data = json.loads(cache_file.read_text(encoding="utf-8"))
            else:
                resp = _request_with_retry(
                    "GET",
                    BA_URL,
                    headers=BA_HEADERS,
                    params={
                        "was": query,
                        "size": BA_PAGE_SIZE,
                        "page": page,
                        "angebotsart": 1,  # Arbeit (regular employment, excludes Ausbildung/Praktikum)
                    },
                )
                if not resp.ok:
                    print(f"  WARN BA '{query}' p{page}: HTTP {resp.status_code}")
                    break
                data = resp.json()
                cache_file.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
                time.sleep(REQUEST_PACE_SEC)

            items = data.get("ergebnisliste") or []
            if page == 1:
                total_reported = data.get("maxErgebnisse", 0)
            for item in items:
                item["_query"] = query
                item["_source"] = "ba_de"
                rows.append(item)
            pulled_q += len(items)
            if len(items) < BA_PAGE_SIZE:
                break

        print(f"  DE BA '{query:20}' reported={str(total_reported):>6}  pulled={pulled_q:4}")

    return rows


def ingest_jobroom_switzerland(run_date: str) -> list[dict]:
    """Pull Swiss physician postings from SECO Job-Room (nationwide + deep Romandie)."""
    out_dir = RAW_DIR / run_date / "jobroom_ch"
    out_dir.mkdir(parents=True, exist_ok=True)
    rows: list[dict] = []

    def _run_batch(label: str, queries: list[tuple[str, int]], cantons: list[str]):
        print(f"==> Ingesting Switzerland Job-Room ({label})...")
        for query, max_pages in queries:
            total_reported = None
            pulled_q = 0
            for page in range(max_pages):
                scope_tag = "romandie" if cantons else "all"
                cache_file = out_dir / f"ch_{scope_tag}__{_slug(query)}__p{page}.json"
                if cache_file.exists():
                    payload_cached = json.loads(cache_file.read_text(encoding="utf-8"))
                    items = payload_cached.get("items", [])
                    total_reported = payload_cached.get("total")
                else:
                    body = {
                        "keywords": [query],
                        "communalCodes": [],
                        "cantonCodes": cantons,
                        "onlineSince": JOBROOM_ONLINE_SINCE_DAYS,
                        "displayRestricted": False,
                        "professionCodes": [],
                    }
                    resp = _request_with_retry(
                        "POST",
                        JOBROOM_URL,
                        headers=JOBROOM_HEADERS,
                        params={"page": page, "size": JOBROOM_PAGE_SIZE, "sort": "date_desc"},
                        json=body,
                    )
                    if not resp.ok:
                        print(f"  WARN Job-Room '{query}' p{page}: HTTP {resp.status_code}")
                        break
                    items = resp.json() if isinstance(resp.json(), list) else []
                    total_reported = resp.headers.get("X-Total-Count")
                    cache_file.write_text(
                        json.dumps({"total": total_reported, "items": items}, ensure_ascii=False),
                        encoding="utf-8",
                    )
                    time.sleep(REQUEST_PACE_SEC)

                for item in items:
                    item["_query"] = query
                    item["_source"] = "jobroom_ch"
                    item["_romandie_query"] = bool(cantons)
                    rows.append(item)
                pulled_q += len(items)
                if len(items) < JOBROOM_PAGE_SIZE:
                    break

            print(f"  CH JR ({label:8}) '{query:20}' reported={str(total_reported):>5}  pulled={pulled_q:4}")

    _run_batch("all CH", JOBROOM_NATIONWIDE_QUERIES, [])
    _run_batch("Romandie", JOBROOM_ROMANDIE_QUERIES, ROMANDIE_CANTONS)
    return rows


def ingest_direct_hospitals(run_date: str) -> list[dict]:
    """Pull live vacancies directly from hospital ATS feeds listed in hospitals_de_ch.json."""
    out_dir = RAW_DIR / run_date / "direct_hospitals"
    out_dir.mkdir(parents=True, exist_ok=True)
    hospitals = json.loads(HOSPITALS_FILE.read_text(encoding="utf-8"))
    rows: list[dict] = []

    print("==> Ingesting Direct Hospital ATS Feeds...")
    for h in hospitals:
        if h.get("connector") != "smartrecruiters":
            continue
        cid = h["connector_id"]
        offset = 0
        limit = 100
        pulled_h = 0
        while True:
            cache_file = out_dir / f"{h['id']}__off{offset}.json"
            if cache_file.exists():
                data = json.loads(cache_file.read_text(encoding="utf-8"))
            else:
                resp = _request_with_retry(
                    "GET",
                    f"{SMARTRECRUITERS_BASE}/{cid}/postings",
                    params={"limit": limit, "offset": offset},
                )
                if not resp.ok:
                    print(f"  WARN Direct {h['name']}: HTTP {resp.status_code}")
                    break
                data = resp.json()
                cache_file.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
                time.sleep(REQUEST_PACE_SEC)

            content = data.get("content") or []
            for p in content:
                p["_hospital"] = h
                p["_source"] = "direct_hospital"
                rows.append(p)
            pulled_h += len(content)
            if len(content) < limit or pulled_h >= data.get("totalFound", 0):
                break
            offset += limit

        print(f"  Direct ATS '{h['name']}' pulled={pulled_h}")

    return rows


def ingest_all(run_date: str | None = None) -> dict[str, list[dict]]:
    run_date = run_date or datetime.date.today().isoformat()
    return {
        "ba_de": ingest_ba_germany(run_date),
        "jobroom_ch": ingest_jobroom_switzerland(run_date),
        "direct_hospital": ingest_direct_hospitals(run_date),
    }
