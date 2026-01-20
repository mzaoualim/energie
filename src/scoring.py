# -*- coding: utf-8 -*-
from __future__ import annotations

import pandas as pd
import numpy as np


def score_transactions(df: pd.DataFrame, min_history_days: int = 90) -> pd.DataFrame:
    out = df.copy()

    # Parse date
    dt = pd.to_datetime(out.get("date"), errors="coerce")
    out["date_parsed"] = dt

    amount = pd.to_numeric(out.get("amount_cad"), errors="coerce")

    # Vendor history
    vendor = out.get("vendor").astype(str)
    vendor_counts = vendor.value_counts(dropna=False)

    reasons = []
    scores = []
    tiers = []
    actions = []

    # Detect duplicates
    dup = out.duplicated(subset=["invoice_id", "vendor"], keep=False) if set(["invoice_id","vendor"]).issubset(out.columns) else pd.Series(False, index=out.index)

    # Amount outlier by category (simple robust method)
    cat = out.get("category").astype(str) if "category" in out.columns else pd.Series("", index=out.index)
    outlier = pd.Series(False, index=out.index)
    for c in cat.unique():
        mask = cat == c
        vals = amount[mask]
        if vals.notna().sum() < 10:
            continue
        q1, q3 = vals.quantile(0.25), vals.quantile(0.75)
        iqr = q3 - q1
        thr = q3 + 2.5 * iqr
        outlier.loc[mask] = vals > thr

    # Weekend
    weekend = dt.dt.dayofweek.isin([5,6])

    # Missing PO
    no_po = out.get("po_number").astype(str).str.strip().eq("") if "po_number" in out.columns else pd.Series(False, index=out.index)

    # New vendor
    new_vendor = vendor.map(lambda v: vendor_counts.get(v, 0) <= 3)

    # Split payments (same vendor + date, many payments in 450-499 range)
    split = pd.Series(False, index=out.index)
    if "vendor" in out.columns and "date" in out.columns:
        key = vendor + "|" + out.get("date").astype(str)
        grp = key.value_counts()
        split = key.map(lambda k: grp.get(k, 0) >= 4) & amount.between(440, 510)

    for i, row in out.iterrows():
        r = []
        s = 0
        if bool(dup.loc[i]):
            s += 35
            r.append("DUPLICATE_INVOICE")
        if bool(no_po.loc[i]):
            s += 15
            r.append("NO_PO")
        if bool(weekend.loc[i]):
            s += 10
            r.append("WEEKEND_PAYMENT")
        if bool(outlier.loc[i]):
            s += 20
            r.append("AMOUNT_OUTLIER")
        if bool(new_vendor.loc[i]):
            s += 10
            r.append("NEW_VENDOR")
        if bool(split.loc[i]):
            s += 20
            r.append("SPLIT_PAYMENTS")

        s = int(np.clip(s, 0, 100))
        if s < 25:
            tier = "Faible"
            action = "monitor"
        elif s < 50:
            tier = "Moyen"
            action = "request_docs"
        elif s < 75:
            tier = "Élevé"
            action = "review_now"
        else:
            tier = "Critique"
            action = "verify_contract"

        scores.append(s)
        tiers.append(tier)
        actions.append(action)
        reasons.append(";".join(r) if r else "—")

    out["risk_score"] = scores
    out["risk_tier"] = tiers
    out["recommended_action"] = actions
    out["reason_codes"] = reasons

    return out


def make_action_list(df_scored: pd.DataFrame, top_n: int = 60) -> pd.DataFrame:
    cols = [
        "txn_id",
        "date",
        "school",
        "cost_center",
        "category",
        "vendor",
        "amount_cad",
        "invoice_id",
        "po_number",
        "risk_score",
        "risk_tier",
        "recommended_action",
        "reason_codes",
    ]
    existing = [c for c in cols if c in df_scored.columns]
    df_sorted = df_scored.sort_values(by=["risk_score", "amount_cad"], ascending=[False, False], kind="mergesort")
    return df_sorted[existing].head(top_n).reset_index(drop=True)
