# Germany & Switzerland Physician Job Market Tracker

**[Open the live tracker → https://edm2222.github.io/job/](https://edm2222.github.io/job/)**

A daily, zero-cost tracker of live **human-medicine physician vacancies** across **Germany and Switzerland** (excluding Austria), with dedicated coverage of **French-speaking Switzerland (Romandie: GE, VD, VS, NE, FR, JU)**.

Inspired by [Chrisinho8/DACH-data-job-market](https://github.com/Chrisinho8/DACH-data-job-market) (MIT License).

## Data Sources (100% Free, Zero API Keys)
- **Germany (`de`):** Official *Bundesagentur für Arbeit* Jobsuche API (`pc/v6/jobs`)
- **Switzerland (`ch`):** Official *Swiss Job-Room / SECO* API (`job-room.ch`) — nationwide DE/FR/IT + dedicated Romandie queries across GE, VD, VS, NE, FR, JU (includes Jobup syndication)
- **Direct Hospital ATS Feeds:** Configured in `data/hospitals_de_ch.json` (starting with *Hôpitaux universitaires de Genève — HUG* via SmartRecruiters public API)

## Scope
- **Included:** Physicians across 15 medical specialties (+ General/Unspecified) and 4 career levels (`Resident / Assistenzarzt`, `Specialist / Facharzt`, `Attending / Oberarzt / Chef de clinique`, `Chief / Chefarzt`).
- **Excluded:** Dentistry (*Zahnarzt / Médecin-dentiste*), veterinary medicine, nursing, medical assistants (*MFA / MPA*), allied health, students/internships.

## Run Locally
```bash
pip install -r requirements.txt
python3 -m unittest discover -s tests -v
python3 -m pipeline.run_all
python3 -m http.server 8765 --directory docs
# Open http://localhost:8765
```

## Deploy to GitHub Pages (Free Daily Auto-Updates)
1. Create a new public repository on GitHub (e.g. `de-ch-medical-job-market`).
2. Push this directory to `main`:
   ```bash
   git remote add origin https://github.com/<YOUR_USERNAME>/de-ch-medical-job-market.git
   git push -u origin main
   ```
3. In GitHub → **Settings → Pages**: set **Source** to `Deploy from a branch`, **Branch** to `main`, and **Folder** to `/docs`.
4. GitHub Actions (`.github/workflows/daily_pipeline.yml`) will automatically refresh all data every day at 06:00 UTC and update your live site.
