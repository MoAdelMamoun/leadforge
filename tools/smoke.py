"""Quick end-to-end smoke check of the LeadForge pipeline (no Streamlit)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from leadforge.scraper import scrape_fixtures
from leadforge.pipeline import run_pipeline
from leadforge.exporters import leads_to_dataframe, to_csv_bytes, to_excel_bytes


def main():
    res = scrape_fixtures()
    leads, stats = run_pipeline(res.leads)
    print("pages parsed   :", res.pages_parsed)
    print("raw records    :", stats.raw_count)
    print("dups removed   :", stats.duplicates_removed)
    print("unique leads   :", stats.after_dedupe)
    print("score range    :", min(l.score for l in leads), "-", max(l.score for l in leads))
    print("regions        :", sorted(set(l.region for l in leads)))
    print("size buckets   :", sorted(set(l.size_bucket for l in leads)))
    print("missing domain :", [l.company for l in leads if not l.domain])
    df = leads_to_dataframe(leads)
    print("dataframe shape:", df.shape)
    print("csv bytes      :", len(to_csv_bytes(df)))
    print("xlsx bytes     :", len(to_excel_bytes(df)))
    assert stats.duplicates_removed >= 2, "expected the planted duplicates to be removed"
    assert all(l.domain for l in leads), "every lead should have a derived domain"
    assert 0 <= min(l.score for l in leads) and max(l.score for l in leads) <= 100
    print("\nOK: pipeline healthy")


if __name__ == "__main__":
    main()
