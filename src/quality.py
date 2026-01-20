# -*- coding: utf-8 -*-
from __future__ import annotations

from typing import List, Tuple
import pandas as pd

from .schema import required_columns


def run_quality_checks(df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
    issues: List[dict] = []
    n_rows = len(df)

    # Missing columns
    for c in required_columns():
        if c not in df.columns:
            issues.append({"issue_type": f"Missing required column: {c}", "severity": "High", "count": n_rows, "examples": "—"})

    # Missing values
    for c in required_columns():
        if c in df.columns:
            cnt = int(df[c].isna().sum())
            if cnt:
                issues.append({"issue_type": f"Missing values in {c}", "severity": "Medium", "count": cnt, "examples": "—"})

    # Duplicates invoice/vendor
    if "invoice_id" in df.columns and "vendor" in df.columns:
        dup = df.duplicated(subset=["invoice_id", "vendor"], keep=False)
        cnt = int(dup.sum())
        if cnt:
            ex = df.loc[dup, "invoice_id"].head(5).tolist()
            issues.append({"issue_type": "Potential duplicate invoices (invoice_id+vendor)", "severity": "High", "count": cnt, "examples": ", ".join(map(str, ex))})

    # Amount <= 0
    if "amount_cad" in df.columns:
        amt = pd.to_numeric(df["amount_cad"], errors="coerce")
        bad = amt <= 0
        cnt = int(bad.sum())
        if cnt:
            issues.append({"issue_type": "amount_cad <= 0", "severity": "Medium", "count": cnt, "examples": "—"})

    summary = pd.DataFrame([{"rows": n_rows, "columns": len(df.columns), "required_fields": len(required_columns())}])
    issues_df = pd.DataFrame(issues)
    return summary, issues_df
