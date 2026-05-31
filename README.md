# LeadForge — Scraping & Lead Generation

> A real, end-to-end **lead-generation pipeline**: a working scraper (**requests + BeautifulSoup**) extracts records from web pages, then they're **normalized → de-duplicated → enriched → scored**, filtered, worked through a **status workflow**, and **exported to CSV / Excel**. The demo runs **100% offline with zero config** — the scraper parses **bundled, obviously-fictional HTML fixtures** instead of live sites.

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776ab)](https://www.python.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-app-ff4b4b)](https://streamlit.io)
[![BeautifulSoup](https://img.shields.io/badge/BeautifulSoup-scraper-4b8bbe)](https://www.crummy.com/software/BeautifulSoup/)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)

LeadForge proves the **Scraping & Lead Generation** service area: the kind of tool a small sales team could point at a source of company listings to build, score and work a clean lead list. **Every record is fake by construction** — fictional companies (Acme, Globex, Initech…), `example.com` emails, and reserved `555-01xx` phone numbers.

---

## Screenshots

![Dashboard](docs/screenshots/dashboard.png)

| Run scrape (demo) | Lead detail + scoring |
| --- | --- |
| ![Scrape](docs/screenshots/scrape.png) | ![Detail](docs/screenshots/detail.png) |

---

## What it proves

A genuine scraping + lead pipeline, not a mockup:

1. **Scrape** — `requests` + `BeautifulSoup`/`lxml` parse the source pages. The bundled fixtures deliberately use **three different HTML shapes** (a `<table>` directory, `<div>` cards, and `<dl>` definition lists), and the scraper has a **structure-specific parser for each** — exactly the real-world skill of adapting selectors per source.
2. **Normalize** — clean whitespace, lowercase/validate emails, standardize phone numbers and website URLs.
3. **De-duplicate** — collapse the same company appearing across sources (keyed on email → domain → name), keeping the most complete record. (The fixtures plant a few duplicates so you can see this work.)
4. **Enrich** — derive the **domain** from email/website, split location into **city / country**, infer a **region** bucket (North America / Europe / Middle East / Asia-Pacific), parse the headcount into an **employee count** and a **company-size bucket**.
5. **Score** — a **transparent, rule-based 0–100 score** from *completeness* (contactable?), *industry fit*, and *size fit* against an editable ideal-customer profile. Every point is explained ("Why this score?").
6. **Work the list** — filter/search by industry, region, size, status and minimum score; open a detail view; set each lead's **status** (`new` / `contacted` / `qualified` / `rejected`).
7. **Export** — download the current (filtered) list as **CSV** or **Excel (`.xlsx`)**.

## Ethical scraping

The demo **does not scrape live websites.** It runs the real scraper against local HTML files in [`fixtures/`](fixtures/) so the technique is demonstrated with **zero config and no network access**.

The codebase includes a working `fetch_url()` helper (`requests` + a polite, identifying User-Agent) showing *how* you'd retrieve a live page — but live fetching is **disabled by default** (it refuses to run unless `LEADFORGE_ALLOW_LIVE_SCRAPING=true`). Before pointing any scraper at a real site you must **respect its `robots.txt` and Terms of Service**, rate-limit politely, and only collect data you're permitted to.

## Tech stack

**Python** · **Streamlit** (UI) · **requests** + **BeautifulSoup4** / **lxml** (scraper) · **pandas** (pipeline + CSV) · **openpyxl** (Excel export). No database and no API keys required for the demo.

```
leadforge/
├── app.py                  # Streamlit UI (KPIs, filters, table, detail, exports)
├── leadforge/
│   ├── scraper.py          # requests + BeautifulSoup; per-fixture parsers
│   ├── pipeline.py         # normalize → dedupe → enrich → score
│   └── exporters.py        # CSV + Excel (xlsx) export
├── fixtures/               # bundled, fictional sample HTML "directory" pages
├── tools/
│   ├── generate_fixtures.py  # how the fixtures were produced
│   ├── smoke.py              # end-to-end pipeline check (no UI)
│   └── shoot.py              # screenshot capture (Playwright)
└── docs/screenshots/
```

## Quick start (zero-config demo)

```bash
git clone git@github.com:MoAdelMamoun/leadforge.git
cd leadforge

python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

streamlit run app.py          # opens http://localhost:8501
```

That's it — no keys, no network. The app boots straight into **demo mode** on the bundled sample data. Click **Run scrape (demo)** to re-run the scraper over the fixtures and watch the pipeline recompute.

Sanity-check the pipeline without the UI:

```bash
python tools/smoke.py
```

## Configuration (full / live version — optional)

The demo needs nothing. For a real deployment, copy `.env.example` to `.env`:

| Variable | Purpose |
| --- | --- |
| `LEADFORGE_ALLOW_LIVE_SCRAPING` | Master switch for live fetching (default `false`). |
| `LEADFORGE_REQUEST_DELAY` | Polite delay (seconds) between live requests. |
| `LEADFORGE_ENRICHMENT_API_KEY` | Optional enrichment provider key (demo enriches locally, no API). |

To extend it for real sources: add a parser for the target page's structure in `leadforge/scraper.py`, fetch with the included `fetch_url()` helper **after** confirming `robots.txt`/ToS allow it, and feed the results through the existing `run_pipeline()`.

## Deploy the demo

Because the demo is self-contained and makes no external calls, it's safe to host publicly:

- **Streamlit Community Cloud** — push to GitHub, then "New app" → point at `app.py`. Free, zero maintenance.
- **Any container/VM** — `pip install -r requirements.txt && streamlit run app.py --server.port $PORT`.

## Author

Built by **Mohamed Adel Mamoun** — full-stack developer.
🌐 [mohamedadelmamoun.com](https://mohamedadelmamoun.com)

One of a series of open-source portfolio projects, each proving a service area. LeadForge proves **Scraping & Lead Generation**.

## License

[MIT](./LICENSE)
