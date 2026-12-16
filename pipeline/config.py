"""Configuration for the DE + CH Physician Job Market pipeline."""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
STATE_DIR = DATA_DIR / "state"
DOCS_DATA_DIR = ROOT / "docs" / "data"
HOSPITALS_FILE = DATA_DIR / "hospitals_de_ch.json"

# Germany: Official Bundesagentur für Arbeit API v6 (free, no key required)
BA_URL = "https://rest.arbeitsagentur.de/jobboerse/jobsuche-service/pc/v6/jobs"
BA_HEADERS = {
    "X-API-Key": "jobboerse-jobsuche",
    "Accept": "application/json",
}
BA_QUERIES = [
    ("Assistenzarzt", 8),
    ("Facharzt", 10),
    ("Oberarzt", 8),
    ("Chefarzt", 5),
    ("Arzt Weiterbildung", 5),
    ("Hausarzt", 5),
    ("Notarzt", 3),
    ("Betriebsarzt", 4),
]
BA_PAGE_SIZE = 100

# Switzerland: Official Swiss Job-Room (SECO) API (free, no key required)
JOBROOM_URL = "https://www.job-room.ch/jobadservice/api/jobAdvertisements/_search"
JOBROOM_HEADERS = {
    "Content-Type": "application/json",
    "Accept": "application/json",
    "User-Agent": "Mozilla/5.0 (compatible; DE-CH-MedJobTracker/1.0)",
}
JOBROOM_ONLINE_SINCE_DAYS = 60
JOBROOM_PAGE_SIZE = 50

# Nationwide Swiss queries (German, French, Italian)
JOBROOM_NATIONWIDE_QUERIES = [
    ("Assistenzarzt", 8),
    ("Facharzt", 8),
    ("Oberarzt", 8),
    ("Chefarzt", 6),
    ("Spitalarzt", 4),
    ("Hausarzt", 4),
    ("médecin", 12),
    ("medico", 8),
]

# Dedicated Romandie (French-speaking Switzerland) deep-dive queries
ROMANDIE_CANTONS = ["GE", "VD", "VS", "NE", "FR", "JU"]
JOBROOM_ROMANDIE_QUERIES = [
    ("médecin", 10),
    ("chef de clinique", 4),
    ("médecin assistant", 3),
    ("médecin adjoint", 3),
    ("médecin cadre", 4),
    ("médecin interne", 4),
    ("médecin hospitalier", 3),
    ("médecin spécialiste", 4),
    ("médecin urgentiste", 2),
    ("psychiatre", 2),
    ("pédiatre", 2),
    ("chirurgien", 2),
    ("radiologue", 2),
    ("gynécologue", 2),
]

# SmartRecruiters direct hospital API (free, official public posting API)
SMARTRECRUITERS_BASE = "https://api.smartrecruiters.com/v1/companies"

MAX_AGE_DAYS = 365
REQUEST_PACE_SEC = 0.25
