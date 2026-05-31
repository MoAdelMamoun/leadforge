"""Scraper module — real requests + BeautifulSoup parsing.

In DEMO MODE this never touches the network. It parses the bundled, fictional
LOCAL HTML fixtures in ``fixtures/`` so the scraping *technique* is genuinely
demonstrated with zero config. The fixtures intentionally use three different
HTML shapes (a ``<table>``, ``<div>`` cards, and ``<dl>`` definition lists) so
the parsers below show real, structure-specific extraction.

For a REAL source you would fetch the page over HTTP first — the
``fetch_url`` helper shows exactly how (requests + a polite User-Agent) — but
you MUST respect each site's ``robots.txt`` and Terms of Service before doing
so. Live fetching is disabled by default in this project.
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

import requests
from bs4 import BeautifulSoup

FIXTURES_DIR = Path(__file__).resolve().parent.parent / "fixtures"

USER_AGENT = (
    "LeadForgeDemoBot/1.0 (+https://mohamedadelmamoun.com; portfolio demo; "
    "respects robots.txt)"
)


@dataclass
class RawLead:
    """A record exactly as pulled out of the page, before normalization."""

    company: str = ""
    contact_name: str = ""
    role: str = ""
    email: str = ""
    phone: str = ""
    website: str = ""
    industry: str = ""
    location: str = ""
    company_size_raw: str = ""
    source: str = ""

    def as_dict(self) -> dict:
        return {
            "company": self.company,
            "contact_name": self.contact_name,
            "role": self.role,
            "email": self.email,
            "phone": self.phone,
            "website": self.website,
            "industry": self.industry,
            "location": self.location,
            "company_size_raw": self.company_size_raw,
            "source": self.source,
        }


@dataclass
class ScrapeResult:
    leads: list[RawLead] = field(default_factory=list)
    pages_parsed: int = 0
    rows_seen: int = 0


def _text(node) -> str:
    return node.get_text(strip=True) if node else ""


# ---------------------------------------------------------------------------
# Structure-specific parsers. Each takes a BeautifulSoup tree + source label
# and returns RawLead records. This is the part that demonstrates the actual
# scraping skill: different sites = different selectors.
# ---------------------------------------------------------------------------

def parse_table(soup: BeautifulSoup, source: str) -> list[RawLead]:
    """Parse a classic <table> directory (one <tr> per company)."""
    leads: list[RawLead] = []
    for row in soup.select("table#directory tbody tr.lead-row"):
        leads.append(
            RawLead(
                company=_text(row.select_one(".company")),
                contact_name=_text(row.select_one(".contact")),
                role=_text(row.select_one(".role")),
                email=_text(row.select_one(".email")),
                phone=_text(row.select_one(".phone")),
                website=_text(row.select_one(".website")),
                industry=_text(row.select_one(".industry")),
                location=_text(row.select_one(".location")),
                company_size_raw=_text(row.select_one(".size")),
                source=source,
            )
        )
    return leads


def parse_cards(soup: BeautifulSoup, source: str) -> list[RawLead]:
    """Parse a card/grid layout (<div class="company-card"> per company)."""
    leads: list[RawLead] = []
    for card in soup.select("#listings .company-card"):
        person = card.select_one(".person")
        leads.append(
            RawLead(
                company=_text(card.select_one(".name")),
                contact_name=_text(person.select_one(".contact-name")) if person else "",
                role=_text(person.select_one(".title")) if person else "",
                email=_text(card.select_one(".contact-info .email")),
                phone=_text(card.select_one(".contact-info .tel")),
                website=_text(card.select_one(".contact-info .site")),
                industry=card.get("data-industry", ""),
                location=_text(card.select_one(".meta .hq")),
                company_size_raw=_text(card.select_one(".meta .headcount")),
                source=source,
            )
        )
    return leads


def parse_deflist(soup: BeautifulSoup, source: str) -> list[RawLead]:
    """Parse <article> blocks that use <dl> definition lists."""
    leads: list[RawLead] = []
    for art in soup.select("#members article.member"):
        contact_blob = _text(art.select_one("dd.contact"))
        contact_name, _, role = contact_blob.partition(",")
        leads.append(
            RawLead(
                company=_text(art.select_one(".org")),
                contact_name=contact_name.strip(),
                role=role.strip(),
                email=_text(art.select_one("dd.email")),
                phone=_text(art.select_one("dd.phone")),
                website=_text(art.select_one("dd.web")),
                industry=_text(art.select_one("dd.sector")),
                location=_text(art.select_one("dd.based")),
                company_size_raw=_text(art.select_one("dd.headcount")),
                source=source,
            )
        )
    return leads


# Map each bundled fixture to the parser that matches its HTML shape.
FIXTURE_PARSERS: list[tuple[str, Callable[[BeautifulSoup, str], list[RawLead]]]] = [
    ("acme-business-directory.html", parse_table),
    ("globex-vendor-listings.html", parse_cards),
    ("initech-chamber-roster.html", parse_deflist),
    ("vandelay-supplier-index.html", parse_table),
]


def list_fixtures() -> list[str]:
    return [name for name, _ in FIXTURE_PARSERS]


def scrape_fixtures(fixtures_dir: Path | None = None) -> ScrapeResult:
    """Run the scraper over every bundled local fixture (no network)."""
    base = fixtures_dir or FIXTURES_DIR
    result = ScrapeResult()
    for name, parser in FIXTURE_PARSERS:
        path = base / name
        if not path.exists():
            continue
        html_text = path.read_text(encoding="utf-8")
        soup = BeautifulSoup(html_text, "lxml")
        leads = parser(soup, source=name)
        result.leads.extend(leads)
        result.pages_parsed += 1
        result.rows_seen += len(leads)
    return result


def fetch_url(url: str, *, timeout: int = 15) -> str:
    """Fetch a real page over HTTP (DISABLED path in the demo).

    Kept as honest, working reference code: this is how you'd retrieve a live
    page with a polite User-Agent. Before pointing it at any real site, confirm
    that the site's robots.txt and Terms of Service permit automated access.

    Live fetching is OFF unless ``LEADFORGE_ALLOW_LIVE_SCRAPING=true`` is set, so
    the demo can never hit the network by accident.
    """
    if os.getenv("LEADFORGE_ALLOW_LIVE_SCRAPING", "false").strip().lower() != "true":
        raise RuntimeError(
            "Live scraping is disabled. Set LEADFORGE_ALLOW_LIVE_SCRAPING=true to "
            "enable it, and only after confirming the target site's robots.txt and "
            "Terms of Service permit automated access."
        )
    resp = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=timeout)
    resp.raise_for_status()
    return resp.text
