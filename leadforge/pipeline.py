"""Lead pipeline: normalize -> dedupe -> enrich -> score.

Pure, transparent, rule-based logic — no ML, no external calls. Every derived
field and every point of the score can be explained, which is the point: a small
business can trust and tune it.
"""
from __future__ import annotations

import re
from dataclasses import asdict, dataclass, field

from .scraper import RawLead

VALID_STATUSES = ["new", "contacted", "qualified", "rejected"]

# Region inference from the country part of a location string.
_COUNTRY_TO_REGION = {
    "united states": "North America",
    "usa": "North America",
    "canada": "North America",
    "mexico": "North America",
    "united kingdom": "Europe",
    "uk": "Europe",
    "germany": "Europe",
    "ireland": "Europe",
    "netherlands": "Europe",
    "sweden": "Europe",
    "switzerland": "Europe",
    "spain": "Europe",
    "portugal": "Europe",
    "france": "Europe",
    "italy": "Europe",
    "united arab emirates": "Middle East",
    "uae": "Middle East",
    "saudi arabia": "Middle East",
    "japan": "Asia-Pacific",
    "singapore": "Asia-Pacific",
    "australia": "Asia-Pacific",
    "new zealand": "Asia-Pacific",
    "india": "Asia-Pacific",
}

# Company-size buckets keyed by employee count.
_SIZE_BUCKETS = [
    (10, "Micro (1-10)"),
    (50, "Small (11-50)"),
    (200, "Medium (51-200)"),
    (1000, "Large (201-1000)"),
    (float("inf"), "Enterprise (1000+)"),
]

# Default "ideal customer profile" used by the scorer. Editable in the UI.
DEFAULT_TARGET_INDUSTRIES = ["SaaS", "Fintech", "E-commerce"]
DEFAULT_TARGET_SIZES = ["Medium (51-200)", "Large (201-1000)"]

_EMAIL_RE = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")


@dataclass
class Lead:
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
    # Derived / enriched:
    domain: str = ""
    city: str = ""
    country: str = ""
    region: str = ""
    employee_count: int = 0
    size_bucket: str = ""
    # Scoring:
    score: int = 0
    score_reasons: list[str] = field(default_factory=list)
    # Workflow:
    status: str = "new"

    def as_row(self) -> dict:
        d = asdict(self)
        d["score_reasons"] = "; ".join(self.score_reasons)
        return d


# ---------------------------------------------------------------------------
# Normalize
# ---------------------------------------------------------------------------

def _clean(s: str) -> str:
    return re.sub(r"\s+", " ", (s or "").strip())


def _normalize_phone(raw: str) -> str:
    raw = _clean(raw)
    if not raw:
        return ""
    digits = re.sub(r"[^\d+]", "", raw)
    # Keep a leading + then group US-style if it looks like +1XXXXXXXXXX.
    m = re.match(r"\+?1?(\d{3})(\d{3})(\d{4})$", digits.lstrip("+"))
    if m:
        return f"+1 ({m.group(1)}) {m.group(2)}-{m.group(3)}"
    return raw


def _normalize_website(raw: str) -> str:
    raw = _clean(raw).lower()
    raw = re.sub(r"^https?://", "", raw)
    return raw.rstrip("/")


def _normalize_email(raw: str) -> str:
    raw = _clean(raw).lower()
    m = _EMAIL_RE.search(raw)
    return m.group(0) if m else ""


def normalize(raw: RawLead) -> Lead:
    email = _normalize_email(raw.email)
    return Lead(
        company=_clean(raw.company),
        contact_name=_clean(raw.contact_name),
        role=_clean(raw.role),
        email=email,
        phone=_normalize_phone(raw.phone),
        website=_normalize_website(raw.website),
        industry=_clean(raw.industry),
        location=_clean(raw.location),
        company_size_raw=_clean(raw.company_size_raw),
        source=raw.source,
    )


# ---------------------------------------------------------------------------
# Enrich
# ---------------------------------------------------------------------------

def _domain_from(email: str, website: str) -> str:
    if website:
        return website.split("/")[0]
    if "@" in email:
        return email.split("@", 1)[1]
    return ""


def _split_location(location: str) -> tuple[str, str]:
    if "," in location:
        city, country = location.rsplit(",", 1)
        return _clean(city), _clean(country)
    return "", _clean(location)


def _employee_count(raw: str) -> int:
    """Pull the first integer out of free text like '1,400 employees'."""
    digits = re.sub(r"[^\d]", "", (raw or "").split("employee")[0].split("staff")[0].split("people")[0])
    return int(digits) if digits else 0


def _size_bucket(count: int) -> str:
    if count <= 0:
        return "Unknown"
    for ceiling, label in _SIZE_BUCKETS:
        if count <= ceiling:
            return label
    return "Enterprise (1000+)"


def enrich(lead: Lead) -> Lead:
    lead.domain = _domain_from(lead.email, lead.website)
    lead.city, lead.country = _split_location(lead.location)
    lead.region = _COUNTRY_TO_REGION.get(lead.country.lower(), "Other") if lead.country else "Other"
    lead.employee_count = _employee_count(lead.company_size_raw)
    lead.size_bucket = _size_bucket(lead.employee_count)
    return lead


# ---------------------------------------------------------------------------
# Score (transparent, rule-based, 0-100)
# ---------------------------------------------------------------------------

def score_lead(
    lead: Lead,
    target_industries: list[str] | None = None,
    target_sizes: list[str] | None = None,
) -> Lead:
    target_industries = target_industries if target_industries is not None else DEFAULT_TARGET_INDUSTRIES
    target_sizes = target_sizes if target_sizes is not None else DEFAULT_TARGET_SIZES

    score = 0
    reasons: list[str] = []

    # Completeness — up to 50 pts (a contactable lead is the baseline of value).
    if lead.email:
        score += 20
        reasons.append("+20 email present")
    if lead.phone:
        score += 10
        reasons.append("+10 phone present")
    if lead.website:
        score += 10
        reasons.append("+10 website present")
    if lead.contact_name:
        score += 5
        reasons.append("+5 named contact")
    if lead.role:
        score += 5
        reasons.append("+5 contact role known")

    # Industry fit — up to 25 pts.
    if lead.industry in target_industries:
        score += 25
        reasons.append(f"+25 target industry ({lead.industry})")
    elif lead.industry:
        score += 5
        reasons.append("+5 industry known (off-target)")

    # Size fit — up to 25 pts.
    if lead.size_bucket in target_sizes:
        score += 25
        reasons.append(f"+25 target company size ({lead.size_bucket})")
    elif lead.size_bucket not in ("", "Unknown"):
        score += 10
        reasons.append("+10 size known (off-target)")

    lead.score = min(score, 100)
    lead.score_reasons = reasons
    return lead


# ---------------------------------------------------------------------------
# Dedupe
# ---------------------------------------------------------------------------

def _dedupe_key(lead: Lead) -> str:
    """Prefer email; fall back to domain; finally company name."""
    if lead.email:
        return f"email:{lead.email}"
    if lead.domain:
        return f"domain:{lead.domain}"
    return f"company:{lead.company.lower()}"


def dedupe(leads: list[Lead]) -> tuple[list[Lead], int]:
    """Keep the most complete record per key. Returns (kept, removed_count)."""
    best: dict[str, Lead] = {}
    for lead in leads:
        key = _dedupe_key(lead)
        existing = best.get(key)
        if existing is None or _completeness(lead) > _completeness(existing):
            best[key] = lead
    kept = list(best.values())
    return kept, len(leads) - len(kept)


def _completeness(lead: Lead) -> int:
    return sum(
        bool(v)
        for v in (
            lead.email,
            lead.phone,
            lead.website,
            lead.contact_name,
            lead.role,
            lead.industry,
            lead.location,
            lead.company_size_raw,
        )
    )


# ---------------------------------------------------------------------------
# Full pipeline
# ---------------------------------------------------------------------------

@dataclass
class PipelineStats:
    raw_count: int = 0
    after_dedupe: int = 0
    duplicates_removed: int = 0


def run_pipeline(
    raw_leads: list[RawLead],
    target_industries: list[str] | None = None,
    target_sizes: list[str] | None = None,
) -> tuple[list[Lead], PipelineStats]:
    normalized = [enrich(normalize(r)) for r in raw_leads]
    deduped, removed = dedupe(normalized)
    for lead in deduped:
        score_lead(lead, target_industries, target_sizes)
    deduped.sort(key=lambda x: x.score, reverse=True)
    stats = PipelineStats(
        raw_count=len(raw_leads),
        after_dedupe=len(deduped),
        duplicates_removed=removed,
    )
    return deduped, stats
