"""LeadForge — Streamlit UI.

DEMO MODE: runs on bundled, obviously-fictional sample data with zero config and
no live scraping. Launch with:  streamlit run app.py
"""
from __future__ import annotations

import pandas as pd
import streamlit as st

from leadforge import __version__
from leadforge.exporters import (
    EXPORT_COLUMNS,
    leads_to_dataframe,
    to_csv_bytes,
    to_excel_bytes,
)
from leadforge.pipeline import (
    DEFAULT_TARGET_INDUSTRIES,
    DEFAULT_TARGET_SIZES,
    VALID_STATUSES,
    run_pipeline,
    score_lead,
)
from leadforge.scraper import list_fixtures, scrape_fixtures

st.set_page_config(
    page_title="LeadForge — Lead Generation Demo",
    page_icon="🛠️",
    layout="wide",
)

STATUS_EMOJI = {
    "new": "🆕",
    "contacted": "✉️",
    "qualified": "✅",
    "rejected": "🚫",
}


# ---------------------------------------------------------------------------
# State
# ---------------------------------------------------------------------------

def _ensure_state() -> None:
    if "leads" not in st.session_state:
        _run_scrape_into_state()


def _run_scrape_into_state(
    target_industries: list[str] | None = None,
    target_sizes: list[str] | None = None,
) -> None:
    result = scrape_fixtures()
    leads, stats = run_pipeline(
        result.leads,
        target_industries=target_industries or DEFAULT_TARGET_INDUSTRIES,
        target_sizes=target_sizes or DEFAULT_TARGET_SIZES,
    )
    st.session_state.leads = leads
    st.session_state.scrape_stats = stats
    st.session_state.scrape_pages = result.pages_parsed
    st.session_state.statuses = {lead.email or lead.company: lead.status for lead in leads}


def _rescore(target_industries: list[str], target_sizes: list[str]) -> None:
    for lead in st.session_state.leads:
        score_lead(lead, target_industries, target_sizes)
    st.session_state.leads.sort(key=lambda x: x.score, reverse=True)


def _lead_key(lead) -> str:
    return lead.email or lead.company


# ---------------------------------------------------------------------------
# UI
# ---------------------------------------------------------------------------

def banner() -> None:
    st.info(
        "🧪 **Demo mode** — runs on bundled **sample data**; **no live scraping**. "
        "Every company, name, email and phone number below is **fictional** "
        "(Acme, Globex, Initech… · `example.com` emails · `555-01xx` phone numbers).",
        icon="🧪",
    )


def sidebar_filters(df: pd.DataFrame) -> dict:
    st.sidebar.header("🔎 Filters")

    industries = sorted([i for i in df["industry"].dropna().unique() if i])
    regions = sorted([r for r in df["region"].dropna().unique() if r])
    sizes = sorted([s for s in df["size_bucket"].dropna().unique() if s])

    search = st.sidebar.text_input("Search (company / contact / email)")
    sel_industries = st.sidebar.multiselect("Industry", industries)
    sel_regions = st.sidebar.multiselect("Region", regions)
    sel_sizes = st.sidebar.multiselect("Company size", sizes)
    sel_status = st.sidebar.multiselect("Status", VALID_STATUSES)
    min_score = st.sidebar.slider("Minimum score", 0, 100, 0, step=5)

    st.sidebar.divider()
    st.sidebar.header("🎯 Scoring profile")
    st.sidebar.caption("The score is transparent and rule-based. Tune the ideal-customer profile and re-score.")
    all_inds = sorted(set(industries) | set(DEFAULT_TARGET_INDUSTRIES))
    all_sizes = [
        "Micro (1-10)",
        "Small (11-50)",
        "Medium (51-200)",
        "Large (201-1000)",
        "Enterprise (1000+)",
    ]
    tgt_inds = st.sidebar.multiselect(
        "Target industries", all_inds, default=DEFAULT_TARGET_INDUSTRIES
    )
    tgt_sizes = st.sidebar.multiselect(
        "Target company sizes", all_sizes, default=DEFAULT_TARGET_SIZES
    )
    if st.sidebar.button("↻ Re-score with this profile", use_container_width=True):
        _rescore(tgt_inds, tgt_sizes)
        st.rerun()

    return {
        "search": search.strip().lower(),
        "industries": sel_industries,
        "regions": sel_regions,
        "sizes": sel_sizes,
        "status": sel_status,
        "min_score": min_score,
    }


def apply_filters(df: pd.DataFrame, f: dict) -> pd.DataFrame:
    out = df
    if f["search"]:
        s = f["search"]
        mask = (
            out["company"].str.lower().str.contains(s, na=False)
            | out["contact_name"].str.lower().str.contains(s, na=False)
            | out["email"].str.lower().str.contains(s, na=False)
        )
        out = out[mask]
    if f["industries"]:
        out = out[out["industry"].isin(f["industries"])]
    if f["regions"]:
        out = out[out["region"].isin(f["regions"])]
    if f["sizes"]:
        out = out[out["size_bucket"].isin(f["sizes"])]
    if f["status"]:
        out = out[out["status"].isin(f["status"])]
    out = out[out["score"] >= f["min_score"]]
    return out


def kpis(df: pd.DataFrame, full_df: pd.DataFrame) -> None:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Leads (filtered)", f"{len(df)}", help=f"{len(full_df)} total in pipeline")
    qualified = int((df["status"] == "qualified").sum())
    c2.metric("Qualified", f"{qualified}")
    avg = round(df["score"].mean(), 1) if len(df) else 0.0
    c3.metric("Avg score", f"{avg}")
    high = int((df["score"] >= 70).sum())
    c4.metric("High-fit (score ≥ 70)", f"{high}")


def detail_view(df: pd.DataFrame) -> None:
    st.subheader("🔍 Lead detail")
    if df.empty:
        st.caption("No leads match the current filters.")
        return
    options = {
        f"{row.company} — {row.contact_name} ({row.score})": idx
        for idx, row in df.iterrows()
    }
    label = st.selectbox("Pick a lead", list(options.keys()))
    idx = options[label]
    lead = next(l for l in st.session_state.leads if _lead_key(l) == df.loc[idx, "_key"])

    left, right = st.columns([2, 1])
    with left:
        st.markdown(f"### {lead.company}")
        st.write(f"**Contact:** {lead.contact_name or '—'} · {lead.role or '—'}")
        st.write(f"**Email:** {lead.email or '—'}  |  **Phone:** {lead.phone or '—'}")
        st.write(f"**Website:** {lead.website or '—'}  ·  **Domain:** {lead.domain or '—'}")
        st.write(f"**Industry:** {lead.industry or '—'}  ·  **Region:** {lead.region}  ·  **Size:** {lead.size_bucket}")
        st.write(f"**Source fixture:** `{lead.source}`")
    with right:
        st.metric("Score", lead.score)
        new_status = st.selectbox(
            "Status",
            VALID_STATUSES,
            index=VALID_STATUSES.index(lead.status),
            format_func=lambda s: f"{STATUS_EMOJI[s]} {s}",
            key=f"status_{_lead_key(lead)}",
        )
        if new_status != lead.status:
            lead.status = new_status
            st.rerun()

    st.markdown("**Why this score?**")
    st.write(" · ".join(lead.score_reasons) if lead.score_reasons else "—")


def main() -> None:
    _ensure_state()

    st.title("🛠️ LeadForge")
    st.caption(
        f"Scraping & Lead Generation — portfolio demo · v{__version__} · "
        "real scraper + transparent scoring pipeline"
    )
    banner()

    full_df = leads_to_dataframe(st.session_state.leads)
    full_df["_key"] = [
        _lead_key(l) for l in st.session_state.leads
    ]

    # --- Scrape control -----------------------------------------------------
    with st.expander("⚙️ Run scrape (demo) — parses bundled local HTML fixtures", expanded=False):
        st.write(
            "The scraper uses **requests + BeautifulSoup** over these bundled, "
            "fictional fixture files (no network access):"
        )
        st.code("\n".join(f"fixtures/{name}" for name in list_fixtures()), language="text")
        if st.button("▶️ Run scrape on bundled fixtures", type="primary"):
            _run_scrape_into_state()
            st.success("Scrape complete — pipeline re-run on the fixtures.")
            st.rerun()
        stats = st.session_state.get("scrape_stats")
        if stats:
            st.caption(
                f"Parsed **{st.session_state.scrape_pages}** fixture pages → "
                f"**{stats.raw_count}** raw records → **{stats.duplicates_removed}** "
                f"duplicates removed → **{stats.after_dedupe}** unique leads."
            )

    filters = sidebar_filters(full_df)
    filtered = apply_filters(full_df, filters)

    kpis(filtered, full_df)
    st.divider()

    # --- Table --------------------------------------------------------------
    st.subheader("📋 Leads")
    display_cols = [
        "company", "contact_name", "role", "email", "phone",
        "industry", "region", "size_bucket", "score", "status", "source",
    ]
    table = filtered[display_cols].reset_index(drop=True)
    st.dataframe(
        table,
        use_container_width=True,
        hide_index=True,
        column_config={
            "score": st.column_config.ProgressColumn(
                "score", min_value=0, max_value=100, format="%d"
            ),
        },
    )

    # --- Exports ------------------------------------------------------------
    export_df = filtered[[c for c in EXPORT_COLUMNS if c in filtered.columns]]
    e1, e2, _ = st.columns([1, 1, 4])
    e1.download_button(
        "⬇️ Export CSV",
        data=to_csv_bytes(export_df),
        file_name="leadforge_leads.csv",
        mime="text/csv",
        use_container_width=True,
    )
    e2.download_button(
        "⬇️ Export Excel",
        data=to_excel_bytes(export_df),
        file_name="leadforge_leads.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        use_container_width=True,
    )

    st.divider()
    detail_view(filtered)

    st.divider()
    st.caption(
        "LeadForge is a portfolio demo by **Mohamed Adel Mamoun** · "
        "[mohamedadelmamoun.com](https://mohamedadelmamoun.com) · "
        "Live scraping is intentionally disabled; real sources require respecting "
        "robots.txt and site Terms of Service."
    )


if __name__ == "__main__":
    main()
