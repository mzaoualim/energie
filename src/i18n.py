# -*- coding: utf-8 -*-
from __future__ import annotations

DEFAULT_LOCALE = "fr_qc"

LOCALE_LABELS = {"fr_qc": "FR‑QC", "fr": "FR", "en": "EN"}

STRINGS = {
    "fr_qc": {
        "app_title": "CSS de l'Énergie — Budget & contrôles internes (MVP)",
        "sidebar_language": "Langue",
        "sidebar_mode": "Mode présentation (entretien)",
        "tabs": [
            "0) Accueil — démo entretien",
            "1) Données",
            "2) Qualité & contrôles",
            "3) Tableau de bord",
            "4) Triage anomalies",
            "5) Scénarios",
        ],
        "kpi_title": "Aperçu exécutif",
        "download_briefing": "Télécharger — Note de service (PDF)",
        "download_pack": "Télécharger — Pack (ZIP)",
        "download_template": "Télécharger le gabarit CSV",
        "data_generate": "Générer données synthétiques",
        "data_upload": "Importer un CSV",
        "dq_summary": "Résumé",
        "dq_issues": "Anomalies détectées",
        "triage_filters": "Filtres",
        "triage_topn": "Top N",
        "triage_min_score": "Score minimum",
        "scenario_title": "Scénario (capacité d'analyse et seuil)",
        "disclaimer": "Démo sur données synthétiques. Les règles d'anomalies sont explicables et doivent être calibrées selon vos politiques/contrôles internes.",
        "talk_track": "Ce que tu peux dire",
    },
    "fr": {
        "app_title": "CSS de l'Énergie — Budget et contrôles internes (MVP)",
        "sidebar_language": "Langue",
        "sidebar_mode": "Mode présentation (entretien)",
        "tabs": [
            "0) Accueil — démo entretien",
            "1) Données",
            "2) Qualité et contrôles",
            "3) Tableau de bord",
            "4) Triage anomalies",
            "5) Scénarios",
        ],
        "kpi_title": "Aperçu exécutif",
        "download_briefing": "Télécharger — Note de service (PDF)",
        "download_pack": "Télécharger — Pack (ZIP)",
        "download_template": "Télécharger le modèle CSV",
        "data_generate": "Générer des données synthétiques",
        "data_upload": "Importer un CSV",
        "dq_summary": "Résumé",
        "dq_issues": "Anomalies détectées",
        "triage_filters": "Filtres",
        "triage_topn": "Top N",
        "triage_min_score": "Score minimum",
        "scenario_title": "Scénario (capacité d'analyse et seuil)",
        "disclaimer": "Démo sur données synthétiques. Les règles d'anomalies sont explicables et doivent être calibrées selon vos politiques/contrôles internes.",
        "talk_track": "Ce que vous pouvez dire",
    },
    "en": {
        "app_title": "CSS de l'Énergie — Budget & Internal Controls (MVP)",
        "sidebar_language": "Language",
        "sidebar_mode": "Presenter mode (interview)",
        "tabs": [
            "0) Home — interview demo",
            "1) Data",
            "2) Data quality & controls",
            "3) Dashboard",
            "4) Anomaly triage",
            "5) Scenarios",
        ],
        "kpi_title": "Executive snapshot",
        "download_briefing": "Download — Briefing note (PDF)",
        "download_pack": "Download — Pack (ZIP)",
        "download_template": "Download CSV template",
        "data_generate": "Generate synthetic data",
        "data_upload": "Upload a CSV",
        "dq_summary": "Summary",
        "dq_issues": "Detected issues",
        "triage_filters": "Filters",
        "triage_topn": "Top N",
        "triage_min_score": "Minimum score",
        "scenario_title": "Scenario (review capacity & threshold)",
        "disclaimer": "Demo uses synthetic data. Anomaly rules are explainable and must be calibrated to your internal control policy.",
        "talk_track": "Talk track",
    },
}


def t(locale: str, key: str):
    loc = locale if locale in STRINGS else DEFAULT_LOCALE
    return STRINGS.get(loc, {}).get(key) or STRINGS["en"].get(key) or key


def localize_reason_codes(value: str, locale: str) -> str:
    if not value or value == "—":
        return "—"
    codes = [c.strip() for c in str(value).split(";") if c.strip()]
    mapping = {
        "fr_qc": {
            "DUPLICATE_INVOICE": "Facture potentiellement dupliquée",
            "NO_PO": "Absence de bon de commande (PO)",
            "WEEKEND_PAYMENT": "Paiement en fin de semaine",
            "AMOUNT_OUTLIER": "Montant atypique",
            "NEW_VENDOR": "Nouveau fournisseur",
            "SPLIT_PAYMENTS": "Paiements fractionnés",
        },
        "fr": {
            "DUPLICATE_INVOICE": "Facture potentiellement dupliquée",
            "NO_PO": "Absence de bon de commande (PO)",
            "WEEKEND_PAYMENT": "Paiement le week‑end",
            "AMOUNT_OUTLIER": "Montant atypique",
            "NEW_VENDOR": "Nouveau fournisseur",
            "SPLIT_PAYMENTS": "Paiements fractionnés",
        },
        "en": {
            "DUPLICATE_INVOICE": "Potential duplicate invoice",
            "NO_PO": "Missing purchase order",
            "WEEKEND_PAYMENT": "Weekend payment",
            "AMOUNT_OUTLIER": "Amount outlier",
            "NEW_VENDOR": "New vendor",
            "SPLIT_PAYMENTS": "Split payments",
        },
    }
    loc = locale if locale in mapping else "fr_qc"
    return "; ".join([mapping[loc].get(c, c) for c in codes])


def localize_action(value: str, locale: str) -> str:
    mapping = {
        "fr_qc": {
            "review_now": "Réviser maintenant",
            "request_docs": "Demander justificatifs",
            "verify_contract": "Valider contrat / fournisseur",
            "monitor": "Surveiller",
        },
        "fr": {
            "review_now": "Réviser maintenant",
            "request_docs": "Demander des justificatifs",
            "verify_contract": "Valider le contrat / fournisseur",
            "monitor": "Surveiller",
        },
        "en": {
            "review_now": "Review now",
            "request_docs": "Request supporting docs",
            "verify_contract": "Verify contract/vendor",
            "monitor": "Monitor",
        },
    }
    loc = locale if locale in mapping else "fr_qc"
    return mapping[loc].get(str(value), str(value))


def localize_tier(value: str, locale: str) -> str:
    if locale == "en":
        return {"Faible": "Low", "Moyen": "Medium", "Élevé": "High", "Critique": "Critical"}.get(value, value)
    return value
