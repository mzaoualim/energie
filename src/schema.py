# -*- coding: utf-8 -*-
from __future__ import annotations

import pandas as pd


REQUIRED = [
    "txn_id",
    "date",
    "cost_center",
    "school",
    "category",
    "vendor",
    "amount_cad",
    "invoice_id",
    "po_number",
]

SYNONYMS = {
    "amount": "amount_cad",
    "amount_$": "amount_cad",
    "amount_cad": "amount_cad",
    "invoice": "invoice_id",
    "invoice_no": "invoice_id",
    "po": "po_number",
    "purchase_order": "po_number",
    "cc": "cost_center",
    "vendor_name": "vendor",
}


def required_columns():
    return list(REQUIRED)


def standardize_columns(df: pd.DataFrame):
    rename = {}
    for c in df.columns:
        key = str(c).strip().lower()
        if key in SYNONYMS:
            rename[c] = SYNONYMS[key]
    out = df.rename(columns=rename).copy()
    return out, rename


def field_specs():
    return {
        "txn_id": "Identifiant transaction",
        "date": "Date (YYYY-MM-DD)",
        "cost_center": "Centre de coût",
        "school": "École",
        "category": "Catégorie",
        "vendor": "Fournisseur",
        "amount_cad": "Montant (CAD)",
        "invoice_id": "Facture",
        "po_number": "Bon de commande (PO) — vide si N/A",
    }
