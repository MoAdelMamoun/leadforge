"""Export leads to CSV and Excel (.xlsx), returned as in-memory bytes."""
from __future__ import annotations

import io

import pandas as pd

# Column order for exports / display.
EXPORT_COLUMNS = [
    "company",
    "contact_name",
    "role",
    "email",
    "phone",
    "website",
    "domain",
    "industry",
    "city",
    "country",
    "region",
    "employee_count",
    "size_bucket",
    "score",
    "status",
    "source",
    "score_reasons",
]


def leads_to_dataframe(leads) -> pd.DataFrame:
    rows = [lead.as_row() for lead in leads]
    df = pd.DataFrame(rows)
    if df.empty:
        return pd.DataFrame(columns=EXPORT_COLUMNS)
    # Keep known columns in order, then append any extras.
    cols = [c for c in EXPORT_COLUMNS if c in df.columns]
    extras = [c for c in df.columns if c not in cols]
    return df[cols + extras]


def to_csv_bytes(df: pd.DataFrame) -> bytes:
    return df.to_csv(index=False).encode("utf-8")


def to_excel_bytes(df: pd.DataFrame) -> bytes:
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Leads")
        worksheet = writer.sheets["Leads"]
        # Auto-ish column widths for readability.
        for idx, col in enumerate(df.columns, start=1):
            max_len = max([len(str(col))] + [len(str(v)) for v in df[col].head(200)])
            worksheet.column_dimensions[
                worksheet.cell(row=1, column=idx).column_letter
            ].width = min(max_len + 2, 60)
    return buffer.getvalue()
