"""Normalize, classify, deduplicate, persist history, and export Gold JSONs."""

from __future__ import annotations

import datetime
import hashlib
import json
import re
import sqlite3
import statistics
from collections import Counter, defaultdict
from pathlib import Path

from pipeline.config import (
    DOCS_DATA_DIR,
    HOSPITALS_FILE,
    MAX_AGE_DAYS,
    ROMANDIE_CANTONS,
    STATE_DIR,
)
from src.matcher import extract_signals
from src.taxonomy import (
    CLUSTER_MAP,
    PUBLISHED_SPECIALTIES,
    classify_career_level,
    classify_employer_type,
    classify_posting,
    detect_language,
    fold,
)

# Source priority when deduplicating identical postings across sources
SOURCE_PRIORITY = {
    "direct_hospital": 0,
    "jobroom_ch": 1,
    "ba_de": 2,
}

# Common bilingual / variant city aliases in DE & CH
CITY_ALIASES = {
    "zurich": "zuerich",
    "genf": "geneve",
    "geneva": "geneve",
    "basel-stadt": "basel",
    "basle": "basel",
    "bale": "basel",
    "berne": "bern",
    "lucerne": "luzern",
    "freiburg im breisgau": "freiburg",
    "freiburg": "freiburg",
    "fribourg": "fribourg",
    "frankfurt am main": "frankfurt",
    "frankfurt (oder)": "frankfurt (oder)",
    "munich": "muenchen",
    "cologne": "koeln",
    "nuremberg": "nuernberg",
    "st. gallen": "st. gallen",
    "sankt gallen": "st. gallen",
    "saint-gall": "st. gallen",
    "biel/bienne": "biel",
    "bienne": "biel",
    "neuenburg": "neuchatel",
    "sitten": "sion",
    "visp": "visp",
    "viege": "visp",
    "brig": "brig",
    "brigue": "brig",
    "chur": "chur",
    "coire": "chur",
    "aarau": "aarau",
    "winterthur": "winterthur",
    "bellinzone": "bellinzona",
    "lugano": "lugano",
    "morges": "morges",
    "rennaz": "rennaz",
    "meyrin": "meyrin",
    "thonex": "geneve",
    "carouge": "geneve",
    "chene-bougeries": "geneve",
    "vernier": "geneve",
    "lancy": "geneve",
}


def _strip_html(text: str | None) -> str:
    if not text:
        return ""
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", text)).strip()


def normalize_city(raw_city: str | None, country: str = "") -> str:
    if not raw_city:
        return "unknown"
    c = fold(raw_city)
    # Remove leading/trailing postal codes and district suffixes
    c = re.sub(r"^\d{4,5}\s+", "", c)
    c = re.sub(r"\s+\d{4,5}$", "", c)
    c = re.sub(r"\s*\(.*?\)\s*$", "", c)
    c = re.sub(r",\s*.*$", "", c)
    c = re.sub(r"[-\s](umgebung|umland|land|stadt)$", "", c)
    c = re.sub(r"^(region|regionalverband|stadt|gemeinde|ville\s+de)\s+", "", c)
    c = re.sub(r"\s+im\s+breisgau$", "", c)
    c = re.sub(r"\s+am\s+main$", "", c)
    c = re.sub(r"\s+am\s+rhein$", "", c)
    c = re.sub(r"\s+an\s+der\s+.*$", "", c)
    c = re.sub(r"\s+bei\s+.*$", "", c)
    c = c.strip(" -/,.")
    if not c:
        return "unknown"
    # Keep Fribourg (CH) separate from Freiburg (DE)
    if c == "freiburg" and country == "ch":
        return "fribourg"
    return CITY_ALIASES.get(c, c)


def _parse_date(val: str | None, fallback: str) -> str:
    if not val:
        return fallback
    m = re.match(r"(\d{4}-\d{2}-\d{2})", str(val))
    return m.group(1) if m else fallback


def normalize_ba_record(item: dict, run_date: str) -> dict:
    title = _strip_html(item.get("stellenangebotsTitel"))
    company = _strip_html(item.get("firma")) or "Unknown Employer"
    locs = item.get("stellenlokationen") or []
    loc0 = locs[0] if locs else {}
    addr = loc0.get("adresse") or {}
    city_raw = addr.get("ort") or ""
    region = addr.get("region") or "unknown"
    lat = loc0.get("breite")
    lon = loc0.get("laenge")

    ref = item.get("referenznummer") or ""
    url = f"https://www.arbeitsagentur.de/jobsuche/jobdetail/{ref}" if ref else ""
    created = _parse_date(
        item.get("datumErsteVeroeffentlichung")
        or (item.get("veroeffentlichungszeitraum") or {}).get("von"),
        run_date,
    )
    occ = item.get("hauptberuf") or ""
    all_occ = " ".join(item.get("alleBerufe") or [])
    occupation = f"{occ} {all_occ}".strip()

    is_part_time = any(
        bool(item.get(k))
        for k in (
            "arbeitszeitTeilzeitFlexibel",
            "arbeitszeitTeilzeitVormittag",
            "arbeitszeitTeilzeitNachmittag",
            "arbeitszeitTeilzeitAbend",
        )
    )
    structured_flags = {
        "part_time": is_part_time,
        "permanent": item.get("vertragsdauer") == "UNBEFRISTET",
        "night_weekend_shifts": bool(item.get("arbeitszeitSchichtNachtWochenende")),
        "telemedicine_remote": bool(item.get("homeofficemoeglich")),
    }

    return {
        "source": "ba_de",
        "source_id": ref,
        "country": "de",
        "title_raw": title,
        "company": company,
        "city_raw": city_raw,
        "city": normalize_city(city_raw, "de"),
        "region": region,
        "lat": float(lat) if lat is not None else None,
        "lon": float(lon) if lon is not None else None,
        "created_date": created,
        "occupation": occupation,
        "description": "",
        "url": url,
        "structured_flags": structured_flags,
    }


def normalize_jobroom_record(item: dict, run_date: str) -> dict:
    ja = item.get("jobAdvertisement") or {}
    jc = ja.get("jobContent") or {}
    descs = jc.get("jobDescriptions") or [{}]
    d0 = descs[0] if descs else {}
    title = _strip_html(d0.get("title"))
    desc = _strip_html(d0.get("description"))
    company_obj = jc.get("company") or {}
    company = _strip_html(company_obj.get("name")) or "Unknown Employer"
    loc = jc.get("location") or {}
    city_raw = loc.get("city") or ""
    canton = (loc.get("cantonCode") or "unknown").upper()
    coords = loc.get("coordinates") or {}
    lat = coords.get("lat")
    lon = coords.get("lon")

    pub = ja.get("publication") or {}
    created = _parse_date(pub.get("startDate") or ja.get("createdTime"), run_date)
    jid = ja.get("id") or ""
    ext_url = jc.get("externalUrl") or ""
    url = ext_url if ext_url.startswith("http") else (
        f"https://www.job-room.ch/job-search/{jid}" if jid else ""
    )

    emp = jc.get("employment") or {}
    w_min = emp.get("workloadPercentageMin")
    w_max = emp.get("workloadPercentageMax")
    is_part_time = False
    try:
        if w_min is not None and int(w_min) < 100:
            is_part_time = True
    except (TypeError, ValueError):
        pass

    structured_flags = {
        "part_time": is_part_time,
        "permanent": bool(emp.get("permanent")),
        "night_weekend_shifts": bool(emp.get("workForms") and any(
            w in str(emp.get("workForms")).upper() for w in ("NIGHT", "SHIFT", "WEEKEND")
        )),
        "telemedicine_remote": bool(emp.get("workForms") and "HOME" in str(emp.get("workForms")).upper()),
    }

    return {
        "source": "jobroom_ch",
        "source_id": jid,
        "country": "ch",
        "title_raw": title,
        "company": company,
        "city_raw": city_raw,
        "city": normalize_city(city_raw, "ch"),
        "region": canton,
        "lat": float(lat) if lat is not None else None,
        "lon": float(lon) if lon is not None else None,
        "created_date": created,
        "occupation": "",
        "description": desc,
        "url": url,
        "structured_flags": structured_flags,
    }


def normalize_direct_hospital_record(item: dict, run_date: str) -> dict:
    h = item.get("_hospital") or {}
    title = _strip_html(item.get("name"))
    loc = item.get("location") or {}
    city_raw = loc.get("city") or h.get("city") or ""
    country = h.get("country") or (loc.get("country") or "ch").lower()
    region = h.get("region") or loc.get("region") or "unknown"
    pid = item.get("id") or ""
    cid = h.get("connector_id") or ""
    url = f"https://jobs.smartrecruiters.com/{cid}/{pid}" if (cid and pid) else (h.get("career_url") or "")
    created = _parse_date(item.get("releasedDate"), run_date)
    dept = (item.get("department") or {}).get("label") or ""
    emp_type = (item.get("typeOfEmployment") or {}).get("label") or ""

    structured_flags = {
        "part_time": "part" in emp_type.lower() or bool(re.search(r"\b[4-9]0\s*%", title)),
        "permanent": "permanent" in emp_type.lower() or "cdi" in title.lower(),
    }

    return {
        "source": "direct_hospital",
        "source_id": pid,
        "country": country,
        "title_raw": title,
        "company": h.get("name") or "Unknown Hospital",
        "city_raw": city_raw,
        "city": normalize_city(city_raw, country),
        "region": region,
        "lat": h.get("lat"),
        "lon": h.get("lon"),
        "created_date": created,
        "occupation": dept,
        "description": f"{dept} {emp_type}".strip(),
        "url": url,
        "structured_flags": structured_flags,
    }


def _make_posting_id(title_raw: str, company: str, city: str, country: str) -> str:
    key = "|".join([fold(title_raw), fold(company), city, country])
    return hashlib.sha256(key.encode("utf-8")).hexdigest()


def _init_db(db_path: Path) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path))
    conn.execute("""
        CREATE TABLE IF NOT EXISTS history (
            snapshot_date TEXT NOT NULL,
            metric TEXT NOT NULL,
            dimension TEXT NOT NULL,
            value REAL NOT NULL,
            PRIMARY KEY (snapshot_date, metric, dimension)
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS posting_registry (
            posting_id TEXT PRIMARY KEY,
            first_seen_date TEXT NOT NULL,
            created_date TEXT NOT NULL,
            country TEXT NOT NULL,
            role_family TEXT NOT NULL,
            seniority TEXT NOT NULL
        )
    """)
    conn.commit()
    return conn


def _round1(x: float) -> float:
    return round(float(x), 1)


def _age_bucket(days: int) -> tuple[str, int]:
    if days <= 7:
        return "0-7 days", 1
    if days <= 14:
        return "8-14 days", 2
    if days <= 30:
        return "15-30 days", 3
    if days <= 60:
        return "31-60 days", 4
    if days <= 90:
        return "61-90 days", 5
    if days <= 180:
        return "91-180 days", 6
    return "181-365 days", 7


def _write_json(path: Path, obj, compact: bool = False):
    path.parent.mkdir(parents=True, exist_ok=True)
    if compact:
        text = json.dumps(obj, separators=(",", ":"), ensure_ascii=False)
    else:
        text = json.dumps(obj, indent=1, ensure_ascii=False)
    path.write_text(text, encoding="utf-8")
    print(f"  wrote {path.name:28} ({len(text)/1024:6.1f} KB)")


def process_and_export(raw_batches: dict[str, list[dict]], run_date: str | None = None) -> dict:
    run_date = run_date or datetime.date.today().isoformat()
    run_dt = datetime.date.fromisoformat(run_date)
    snapshot_iso = f"{run_date}T00:00:00.000"

    # 1. Normalize all raw batches
    normalized: list[dict] = []
    for item in raw_batches.get("ba_de", []):
        normalized.append(normalize_ba_record(item, run_date))
    for item in raw_batches.get("jobroom_ch", []):
        normalized.append(normalize_jobroom_record(item, run_date))
    for item in raw_batches.get("direct_hospital", []):
        normalized.append(normalize_direct_hospital_record(item, run_date))

    print(f"\n==> Normalizing & classifying {len(normalized):,} raw rows...")

    # 2. Quality check + deduplicate across sources
    dedup: dict[str, dict] = {}
    quarantined = 0

    for rec in normalized:
        title = rec["title_raw"]
        company = rec["company"]
        country = rec["country"]
        if country not in ("de", "ch"):
            continue
        if not title or len(title) <= 3 or not company or len(company) <= 1 or not rec["url"]:
            quarantined += 1
            continue

        try:
            c_dt = datetime.date.fromisoformat(rec["created_date"])
        except ValueError:
            quarantined += 1
            continue
        age_days = (run_dt - c_dt).days
        if age_days < 0:
            age_days = 0
        if c_dt < datetime.date(2024, 1, 1):
            quarantined += 1
            continue

        pid = _make_posting_id(title, company, rec["city"], country)
        rec["posting_id"] = pid
        rec["age_days"] = age_days

        existing = dedup.get(pid)
        if existing is None:
            rec["sources"] = [rec["source"]]
            dedup[pid] = rec
        else:
            if rec["source"] not in existing["sources"]:
                existing["sources"].append(rec["source"])
            # Prefer higher-priority source (direct_hospital > jobroom_ch > ba_de)
            if SOURCE_PRIORITY.get(rec["source"], 9) < SOURCE_PRIORITY.get(existing["source"], 9):
                merged_sources = existing["sources"]
                rec["sources"] = merged_sources
                dedup[pid] = rec
            else:
                # Keep earliest created_date and richer description/coordinates
                if rec["created_date"] < existing["created_date"]:
                    existing["created_date"] = rec["created_date"]
                    existing["age_days"] = max(age_days, existing["age_days"])
                if len(rec["description"]) > len(existing["description"]):
                    existing["description"] = rec["description"]
                if existing["lat"] is None and rec["lat"] is not None:
                    existing["lat"], existing["lon"] = rec["lat"], rec["lon"]

    # 3. Classify & scope-filter
    clean: list[dict] = []
    excluded_counts = Counter()
    excluded_samples: dict[str, list[str]] = defaultdict(list)

    for rec in dedup.values():
        spec, reason = classify_posting(
            rec["title_raw"],
            occupation=rec["occupation"],
            description=rec["description"],
        )
        if reason:
            excluded_counts[reason] += 1
            if len(excluded_samples[reason]) < 5:
                excluded_samples[reason].append(rec["title_raw"])
            continue
        if rec["age_days"] > MAX_AGE_DAYS:
            excluded_counts[f"older than {MAX_AGE_DAYS}d"] += 1
            continue

        level = classify_career_level(rec["title_raw"], occupation=rec["occupation"])
        emp_type, is_agency = classify_employer_type(rec["company"])
        lang = detect_language(rec["title_raw"], rec["description"])
        sigs = extract_signals(rec["title_raw"], rec["description"], rec["structured_flags"])

        rec["role_family"] = spec
        rec["role_group"] = CLUSTER_MAP.get(spec, "general")
        rec["seniority"] = level
        rec["employer_type"] = emp_type
        rec["is_agency"] = is_agency
        rec["language"] = lang
        rec["skills_pairs"] = sigs
        rec["skills"] = [k for k, _ in sigs]
        clean.append(rec)

    print(f"  unique raw records  : {len(dedup):,}")
    print(f"  in-scope physicians : {len(clean):,}")
    print(f"  quarantined         : {quarantined:,}")
    print("  excluded breakdown  :", dict(excluded_counts))
    for rsn, samps in excluded_samples.items():
        print(f"    [{rsn}] samples: {samps[:3]}")

    # Country & Romandie summary
    by_ctry = Counter(r["country"] for r in clean)
    romandie_n = sum(
        1 for r in clean if r["country"] == "ch" and r["region"] in ROMANDIE_CANTONS
    )
    print(f"  by country          : DE={by_ctry['de']:,}, CH={by_ctry['ch']:,} (Romandie={romandie_n:,})")

    # 4. Aggregate Gold tables
    n_total = len(clean)
    if n_total == 0:
        raise RuntimeError("No in-scope postings found; aborting export.")

    ages = [r["age_days"] for r in clean]
    employers_total = len({fold(r["company"]) for r in clean})

    market_summary = [{
        "snapshot_date": snapshot_iso,
        "live_postings": n_total,
        "employers": employers_total,
        "avg_age_days": _round1(statistics.mean(ages)),
        "median_age_days": _round1(statistics.median(ages)),
        "pct_over_7d": _round1(100 * sum(a > 7 for a in ages) / n_total),
        "pct_over_30d": _round1(100 * sum(a > 30 for a in ages) / n_total),
        "pct_over_60d": _round1(100 * sum(a > 60 for a in ages) / n_total),
        "pct_over_90d": _round1(100 * sum(a > 90 for a in ages) / n_total),
        "pct_agency": _round1(100 * sum(r["is_agency"] for r in clean) / n_total),
        "pct_french": _round1(100 * sum(r["language"] == "fr" for r in clean) / n_total),
        "pct_part_time": _round1(100 * sum("part_time" in r["skills"] for r in clean) / n_total),
        "romandie_postings": romandie_n,
    }]

    # Age distribution
    bucket_counts = Counter(_age_bucket(r["age_days"]) for r in clean)
    age_distribution = [
        {
            "bucket": b,
            "sort_key": sk,
            "n_postings": cnt,
            "pct": _round1(100 * cnt / n_total),
        }
        for (b, sk), cnt in sorted(bucket_counts.items(), key=lambda x: x[0][1])
    ]

    # Agency comparison
    agency_comparison = []
    for label, flag in [("Direct hospital / clinic", False), ("Recruitment agency", True)]:
        sub = [r for r in clean if r["is_agency"] is flag]
        if not sub:
            continue
        sa = [r["age_days"] for r in sub]
        agency_comparison.append({
            "poster_type": label,
            "n_postings": len(sub),
            "pct": _round1(100 * len(sub) / n_total),
            "avg_age_days": _round1(statistics.mean(sa)),
            "median_age_days": _round1(statistics.median(sa)),
            "pct_over_60d": _round1(100 * sum(a > 60 for a in sa) / len(sub)),
        })

    # Country breakdown (DE & CH only)
    country_breakdown = []
    for c in ("de", "ch"):
        sub = [r for r in clean if r["country"] == c]
        if not sub:
            continue
        sa = [r["age_days"] for r in sub]
        country_breakdown.append({
            "country": c,
            "n_postings": len(sub),
            "employers": len({fold(r["company"]) for r in sub}),
            "avg_age_days": _round1(statistics.mean(sa)),
            "median_age_days": _round1(statistics.median(sa)),
            "pct_over_30d": _round1(100 * sum(a > 30 for a in sa) / len(sub)),
            "pct_over_60d": _round1(100 * sum(a > 60 for a in sa) / len(sub)),
            "pct_over_90d": _round1(100 * sum(a > 90 for a in sa) / len(sub)),
            "pct_resident": _round1(100 * sum(r["seniority"] == "resident" for r in sub) / len(sub)),
            "pct_part_time": _round1(100 * sum("part_time" in r["skills"] for r in sub) / len(sub)),
            "pct_french": _round1(100 * sum(r["language"] == "fr" for r in sub) / len(sub)),
            "pct_agency": _round1(100 * sum(r["is_agency"] for r in sub) / len(sub)),
        })

    # City breakdown + city coordinates
    city_groups: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for r in clean:
        city_groups[(r["country"], r["city"])].append(r)

    city_breakdown = []
    city_coords = {}
    for (ctry, city), sub in sorted(city_groups.items(), key=lambda x: -len(x[1])):
        sa = [r["age_days"] for r in sub]
        lats = [r["lat"] for r in sub if r["lat"] is not None]
        lons = [r["lon"] for r in sub if r["lon"] is not None]
        if lats and lons and city != "unknown":
            city_coords[f"{ctry}:{city}"] = [round(statistics.mean(lats), 4), round(statistics.mean(lons), 4)]
        city_breakdown.append({
            "country": ctry,
            "city": city,
            "n_postings": len(sub),
            "avg_age_days": _round1(statistics.mean(sa)),
            "pct_resident": _round1(100 * sum(r["seniority"] == "resident" for r in sub) / len(sub)),
            "pct_part_time": _round1(100 * sum("part_time" in r["skills"] for r in sub) / len(sub)),
            "pct_agency": _round1(100 * sum(r["is_agency"] for r in sub) / len(sub)),
        })

    # City x specialty breakdown
    cr_groups: dict[tuple[str, str, str], list[dict]] = defaultdict(list)
    for r in clean:
        cr_groups[(r["country"], r["city"], r["role_family"])].append(r)
    city_role_breakdown = [
        {
            "country": ctry,
            "city": city,
            "role_family": rf,
            "n_postings": len(sub),
            "avg_age_days": _round1(statistics.mean(r["age_days"] for r in sub)),
            "pct_resident": _round1(100 * sum(r["seniority"] == "resident" for r in sub) / len(sub)),
            "pct_part_time": _round1(100 * sum("part_time" in r["skills"] for r in sub) / len(sub)),
            "pct_agency": _round1(100 * sum(r["is_agency"] for r in sub) / len(sub)),
        }
        for (ctry, city, rf), sub in sorted(cr_groups.items(), key=lambda x: -len(x[1]))
    ]

    # Role breakdown (country x role_group x role_family x seniority)
    rb_groups: dict[tuple[str, str, str, str], list[dict]] = defaultdict(list)
    for r in clean:
        rb_groups[(r["country"], r["role_group"], r["role_family"], r["seniority"])].append(r)
    role_breakdown = []
    for (ctry, rg, rf, sen), sub in sorted(rb_groups.items(), key=lambda x: -len(x[1])):
        sa = [r["age_days"] for r in sub]
        role_breakdown.append({
            "country": ctry,
            "role_group": rg,
            "role_family": rf,
            "seniority": sen,
            "n_postings": len(sub),
            "avg_age_days": _round1(statistics.mean(sa)),
            "median_age_days": _round1(statistics.median(sa)),
            "pct_over_7d": _round1(100 * sum(a > 7 for a in sa) / len(sub)),
            "pct_over_30d": _round1(100 * sum(a > 30 for a in sa) / len(sub)),
            "pct_over_60d": _round1(100 * sum(a > 60 for a in sa) / len(sub)),
            "pct_over_90d": _round1(100 * sum(a > 90 for a in sa) / len(sub)),
            "pct_part_time": _round1(100 * sum("part_time" in r["skills"] for r in sub) / len(sub)),
        })

    # Skill / Signal demand
    sig_groups: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for r in clean:
        for k, cat in r["skills_pairs"]:
            sig_groups[(k, cat)].append(r)
    skill_demand = [
        {
            "skill": k,
            "skill_category": cat,
            "n_postings": len(sub),
            "pct_postings": _round1(100 * len(sub) / n_total),
            "avg_age_days": _round1(statistics.mean(r["age_days"] for r in sub)),
            "snapshot_date": snapshot_iso,
        }
        for (k, cat), sub in sorted(sig_groups.items(), key=lambda x: -len(x[1]))
    ]

    # Signal by specialty
    role_counts = Counter(r["role_family"] for r in clean)
    sr_groups: dict[tuple[str, str, str], list[dict]] = defaultdict(list)
    for r in clean:
        for k, cat in r["skills_pairs"]:
            sr_groups[(r["role_family"], k, cat)].append(r)
    skill_by_role = [
        {
            "role_family": rf,
            "skill": k,
            "skill_category": cat,
            "n_postings": len(sub),
            "role_postings": role_counts[rf],
            "pct_role_postings": _round1(100 * len(sub) / max(role_counts[rf], 1)),
            "avg_age_days": _round1(statistics.mean(r["age_days"] for r in sub)),
            "snapshot_date": snapshot_iso,
        }
        for (rf, k, cat), sub in sorted(sr_groups.items(), key=lambda x: (x[0][0], -len(x[1])))
        if len(sub) >= 2
    ]

    # Stale by company
    comp_groups: dict[str, list[dict]] = defaultdict(list)
    for r in clean:
        comp_groups[r["company"]].append(r)
    stale_by_company = []
    for comp, sub in comp_groups.items():
        if len(sub) < 3:
            continue
        sa = [r["age_days"] for r in sub]
        stale_by_company.append({
            "company": comp,
            "is_agency": sub[0]["is_agency"],
            "n_postings": len(sub),
            "avg_age_days": _round1(statistics.mean(sa)),
            "oldest_days": max(sa),
            "pct_over_60d": _round1(100 * sum(a > 60 for a in sa) / len(sub)),
        })
    stale_by_company.sort(key=lambda x: (-x["avg_age_days"], -x["n_postings"]))
    stale_by_company = stale_by_company[:60]

    # Sources breakdown
    src_labels = {
        "ba_de": "Bundesagentur für Arbeit (DE)",
        "jobroom_ch": "Swiss Job-Room / SECO (CH)",
        "direct_hospital": "Direct Hospital ATS (e.g. HUG)",
    }
    src_counts = Counter(r["source"] for r in clean)
    sources_breakdown = [
        {
            "source": s,
            "label": src_labels.get(s, s),
            "n_postings": cnt,
            "pct": _round1(100 * cnt / n_total),
        }
        for s, cnt in src_counts.most_common()
    ]

    # Hospital directory enriched with live counts
    hospitals_raw = json.loads(HOSPITALS_FILE.read_text(encoding="utf-8"))
    hospitals_dir = []
    for h in hospitals_raw:
        h_name_fold = fold(h["name"])
        tokens = [t for t in re.split(r"[\s()\-—]+", h_name_fold) if len(t) >= 3 and t not in ("der", "des", "und", "von", "fuer")]
        matched = 0
        for r in clean:
            cf = fold(r["company"])
            if h["id"] == "hug-geneva" and ("hug" in cf.split() or "hopitaux universitaires de geneve" in cf):
                matched += 1
            elif h_name_fold in cf or (len(tokens) >= 2 and all(tok in cf for tok in tokens[:2])):
                matched += 1
        hospitals_dir.append({**h, "live_postings": matched})

    # 5. Update persistent SQLite history & posting registry
    conn = _init_db(STATE_DIR / "history.sqlite")
    cur = conn.cursor()

    hist_rows = [
        (snapshot_iso, "live_postings", "all", float(n_total)),
        (snapshot_iso, "avg_age_days", "all", float(market_summary[0]["avg_age_days"])),
        (snapshot_iso, "employers", "all", float(employers_total)),
    ]
    for c in ("de", "ch"):
        hist_rows.append((snapshot_iso, "live_postings", f"country:{c}", float(by_ctry[c])))
    for rf in PUBLISHED_SPECIALTIES:
        sub = [r for r in clean if r["role_family"] == rf]
        if sub:
            hist_rows.append((snapshot_iso, "live_postings", rf, float(len(sub))))
            hist_rows.append((snapshot_iso, "avg_age_days", rf, _round1(statistics.mean(r["age_days"] for r in sub))))
    for sd in skill_demand:
        hist_rows.append((snapshot_iso, "skill_pct", sd["skill"], float(sd["pct_postings"])))

    cur.executemany(
        "INSERT OR REPLACE INTO history (snapshot_date, metric, dimension, value) VALUES (?, ?, ?, ?)",
        hist_rows,
    )
    cur.executemany(
        """INSERT OR IGNORE INTO posting_registry
           (posting_id, first_seen_date, created_date, country, role_family, seniority)
           VALUES (?, ?, ?, ?, ?, ?)""",
        [
            (r["posting_id"], run_date, r["created_date"], r["country"], r["role_family"], r["seniority"])
            for r in clean
        ],
    )
    conn.commit()

    # Read full history & new_postings_daily back for export
    history_export = [
        {"snapshot_date": s, "metric": m, "dimension": d, "value": v}
        for s, m, d, v in cur.execute(
            "SELECT snapshot_date, metric, dimension, value FROM history ORDER BY snapshot_date, metric, dimension"
        )
    ]

    np_rows = cur.execute("""
        SELECT created_date, country, role_family, seniority, COUNT(*) as n
        FROM posting_registry
        WHERE created_date >= date(?, '-90 days')
        GROUP BY created_date, country, role_family, seniority
        ORDER BY created_date
    """, (run_date,)).fetchall()
    new_postings_daily = [
        {
            "created_date": f"{cd}T00:00:00.000",
            "country": ctry,
            "role_family": rf,
            "seniority": sen,
            "n": n,
        }
        for cd, ctry, rf, sen, n in np_rows
    ]
    conn.close()

    # 6. Public postings table (newest first)
    clean_sorted = sorted(clean, key=lambda r: (r["created_date"], r["posting_id"]), reverse=True)
    postings_public = [
        {
            "posting_id": r["posting_id"][:16],
            "title": r["title_raw"],
            "company": r["company"],
            "city": r["city"],
            "region": r["region"],
            "country": r["country"],
            "role_group": r["role_group"],
            "role_family": r["role_family"],
            "seniority": r["seniority"],
            "employer_type": r["employer_type"],
            "source": r["source"],
            "language": r["language"],
            "is_agency": r["is_agency"],
            "age_days": r["age_days"],
            "created_date": f"{r['created_date']}T00:00:00.000",
            "url": r["url"],
            "skills": r["skills"],
            "snapshot_date": snapshot_iso,
        }
        for r in clean_sorted
    ]

    meta = {
        "updated": run_date,
        "live_postings": n_total,
        "employers": employers_total,
        "avg_age_days": market_summary[0]["avg_age_days"],
        "median_age_days": market_summary[0]["median_age_days"],
        "pct_over_60d": market_summary[0]["pct_over_60d"],
        "romandie_postings": romandie_n,
        "quarantined": quarantined,
        "quarantine_rate": round(quarantined / max(n_total + quarantined, 1), 4),
        "postings_published": len(postings_public),
        "excluded_total": sum(excluded_counts.values()),
        "excluded_breakdown": dict(excluded_counts),
    }

    print(f"\n==> Exporting Gold JSON files to {DOCS_DATA_DIR}...")
    _write_json(DOCS_DATA_DIR / "meta.json", meta)
    _write_json(DOCS_DATA_DIR / "market_summary.json", market_summary)
    _write_json(DOCS_DATA_DIR / "age_distribution.json", age_distribution)
    _write_json(DOCS_DATA_DIR / "agency_comparison.json", agency_comparison)
    _write_json(DOCS_DATA_DIR / "country_breakdown.json", country_breakdown)
    _write_json(DOCS_DATA_DIR / "city_breakdown.json", city_breakdown)
    _write_json(DOCS_DATA_DIR / "city_role_breakdown.json", city_role_breakdown, compact=True)
    _write_json(DOCS_DATA_DIR / "city_coords.json", city_coords, compact=True)
    _write_json(DOCS_DATA_DIR / "role_breakdown.json", role_breakdown)
    _write_json(DOCS_DATA_DIR / "skill_demand.json", skill_demand)
    _write_json(DOCS_DATA_DIR / "skill_by_role.json", skill_by_role)
    _write_json(DOCS_DATA_DIR / "stale_by_company.json", stale_by_company)
    _write_json(DOCS_DATA_DIR / "sources_breakdown.json", sources_breakdown)
    _write_json(DOCS_DATA_DIR / "hospitals_directory.json", hospitals_dir)
    _write_json(DOCS_DATA_DIR / "history.json", history_export, compact=True)
    _write_json(DOCS_DATA_DIR / "new_postings_daily.json", new_postings_daily, compact=True)
    _write_json(DOCS_DATA_DIR / "postings.json", postings_public, compact=True)

    return meta
