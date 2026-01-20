# -*- coding: utf-8 -*-
from __future__ import annotations

from datetime import date, timedelta
import numpy as np
import pandas as pd

from .schema import required_columns


def make_template_csv() -> pd.DataFrame:
    return pd.DataFrame(columns=required_columns())


def generate_mock_transactions(n: int = 1200, seed: int = 7) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    today = date.today()

    schools = ["École A", "École B", "École C", "Centre administratif"]
    cost_centers = ["CC-100", "CC-200", "CC-300", "CC-400"]
    categories = ["Fournitures", "Services", "Transport", "IT", "Entretien"]
    vendors = ["Fournisseur Nord", "Services ABC", "Papeterie Mauricie", "TechQC", "Transport X", "Entretien Pro", "Nouveau Fournisseur"]

    dates = [today - timedelta(days=int(rng.integers(0, 120))) for _ in range(n)]
    vendor = rng.choice(vendors, size=n, p=[0.18,0.18,0.16,0.16,0.14,0.14,0.04])

    base_amount = rng.lognormal(mean=5.2, sigma=0.65, size=n)
    # Make "Nouveau Fournisseur" a bit higher variance
    base_amount = base_amount * np.where(vendor == "Nouveau Fournisseur", 1.4, 1.0)

    df = pd.DataFrame({
        "txn_id": [f"TX-{i:05d}" for i in range(1, n+1)],
        "date": [d.isoformat() for d in dates],
        "cost_center": rng.choice(cost_centers, size=n),
        "school": rng.choice(schools, size=n),
        "category": rng.choice(categories, size=n),
        "vendor": vendor,
        "amount_cad": np.round(base_amount, 2),
        "invoice_id": [f"INV-{int(rng.integers(1000, 9999))}" for _ in range(n)],
        "po_number": rng.choice(["", "PO-"+str(int(rng.integers(10000, 99999)))], size=n, p=[0.25, 0.75]),
    })

    # Inject duplicates
    dup_idx = rng.choice(df.index, size=max(3, n//200), replace=False)
    df.loc[dup_idx, "invoice_id"] = df.loc[dup_idx, "invoice_id"].iloc[0]
    df.loc[dup_idx, "vendor"] = df.loc[dup_idx, "vendor"].iloc[0]

    # Inject split payments pattern: same vendor/day with many small amounts
    split_base = rng.choice(df.index, size=max(6, n//250), replace=False)
    for i in split_base[:6]:
        df.loc[i, "vendor"] = "Papeterie Mauricie"
        df.loc[i, "amount_cad"] = float(rng.uniform(450, 499))
        df.loc[i, "po_number"] = ""

    return df
