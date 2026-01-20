# -*- coding: utf-8 -*-
from __future__ import annotations

from datetime import date
import pandas as pd
import altair as alt
import streamlit as st

from src.i18n import DEFAULT_LOCALE, LOCALE_LABELS, t, localize_action, localize_reason_codes, localize_tier
from src.mock_data import generate_mock_transactions, make_template_csv
from src.schema import field_specs, standardize_columns
from src.quality import run_quality_checks
from src.scoring import score_transactions, make_action_list
from src.reporting import build_audit_trail, audit_trail_to_bytes, dataframe_to_csv_bytes, make_zip_bytes, make_pdf_briefing_note

APP_ID = "css"
SCORING_VERSION = "v0.1"


def k(page: str, name: str) -> str:
    return f"{APP_ID}__{page}__{name}"


def _localize_display(df: pd.DataFrame, locale: str) -> pd.DataFrame:
    out = df.copy()
    if "risk_tier" in out.columns:
        out["risk_tier"] = out["risk_tier"].map(lambda x: localize_tier(str(x), locale))
    if "recommended_action" in out.columns:
        out["recommended_action"] = out["recommended_action"].map(lambda x: localize_action(str(x), locale))
    if "reason_codes" in out.columns:
        out["reason_codes"] = out["reason_codes"].map(lambda x: localize_reason_codes(str(x), locale))
    return out


def _kpis(df_scored: pd.DataFrame) -> dict:
    n = len(df_scored)
    crit = int((df_scored.get("risk_tier", "") == "Critique").sum()) if n else 0
    high = int(df_scored.get("risk_tier", "").isin(["Élevé", "Critique"]).sum()) if n else 0
    avg = float(pd.to_numeric(df_scored.get("risk_score"), errors="coerce").mean()) if n else 0
    amt = float(pd.to_numeric(df_scored.get("amount_cad"), errors="coerce").sum()) if n else 0
    return {
        "transactions": n,
        "high/critical": high,
        "critical": crit,
        "avg score": f"{avg:,.1f}",
        "total amount": f"{amt:,.0f} $",
    }


def main():
    st.set_page_config(page_title="CSS MVP", layout="wide")

    locale = st.sidebar.selectbox(
        t(DEFAULT_LOCALE, "sidebar_language"),
        options=list(LOCALE_LABELS.keys()),
        format_func=lambda x: LOCALE_LABELS.get(x, x),
        index=list(LOCALE_LABELS.keys()).index(DEFAULT_LOCALE),
        key=k("sidebar", "locale"),
    )
    presenter = st.sidebar.toggle(t(locale, "sidebar_mode"), value=True, key=k("sidebar", "presenter"))

    st.title(t(locale, "app_title"))
    tabs = st.tabs(t(locale, "tabs"))

    if "df_raw" not in st.session_state:
        st.session_state["df_raw"] = generate_mock_transactions(n=1200, seed=7)
        st.session_state["data_source"] = "synthetic"

    df_raw = st.session_state.get("df_raw")
    df_std, rename_map = standardize_columns(df_raw)
    df_scored = score_transactions(df_std)

    # --- Home ---
    with tabs[0]:
        st.subheader(t(locale, "kpi_title"))
        kpis = _kpis(df_scored)
        cols = st.columns(5)
        for i, (kpi, val) in enumerate(kpis.items()):
            cols[i].metric(str(kpi), val)

        al = make_action_list(df_scored, top_n=80)
        top_actions = al["recommended_action"].value_counts().head(5).to_dict() if len(al) else {}
        st.markdown("#### Top actions")
        if top_actions:
            show = pd.DataFrame({"action": list(top_actions.keys()), "count": list(top_actions.values())})
            show["action"] = show["action"].map(lambda x: localize_action(str(x), locale))
            st.dataframe(show, use_container_width=True, height=220)

        note_title = "Note de service — Contrôles internes (anomalies)" if locale != "en" else "Briefing note — Internal controls (anomalies)"
        note_sub = "Démo MVP (données synthétiques) — triage anomalies, exports traçables." if locale != "en" else "MVP demo (synthetic data) — anomaly triage, traceable exports."
        pdf = make_pdf_briefing_note(
            locale=locale,
            title=note_title,
            subtitle=note_sub,
            as_of=f"Date: {date.today().isoformat()}",
            kpis={str(k): str(v) for k, v in kpis.items()},
            top_actions=[(localize_action(a, locale), int(c)) for a, c in top_actions.items()],
            plan_30_60_90=[
                ("30 jours" if locale != "en" else "30 days", ["Valider règles & seuils", "Gabarit export + DQ", "Premier pack mensuel"]),
                ("60 jours" if locale != "en" else "60 days", ["Brancher GL/ERP", "Automatiser contrôles récurrents", "Boucle d'amélioration"]),
                ("90 jours" if locale != "en" else "90 days", ["Tableau de bord direction", "Historique pour calibration", "Réduction du temps de revue"]),
            ],
            disclaimer=t(locale, "disclaimer"),
        )

        c1, c2 = st.columns([1, 1])
        with c1:
            st.download_button(t(locale, "download_briefing"), data=pdf, file_name=("css_note.pdf" if locale != "en" else "css_briefing.pdf"), mime="application/pdf", key=k("home", "brief"))

        audit = build_audit_trail(
            dataset_source=st.session_state.get("data_source", "unknown"),
            n_rows=len(df_scored),
            columns=list(df_scored.columns),
            scoring_version=SCORING_VERSION,
            params={"top_n": 80},
        )
        pack = make_zip_bytes({
            "prioritized_transactions.csv": dataframe_to_csv_bytes(_localize_display(al, locale)),
            "audit_trail.json": audit_trail_to_bytes(audit),
        })
        with c2:
            st.download_button(t(locale, "download_pack"), data=pack, file_name="css_pack.zip", mime="application/zip", key=k("home", "pack"))

        if presenter:
            st.info(f"**{t(locale, 'talk_track')}**: Profil hybride (contrôle + data). Je propose un système explicable: règles, preuves, exports audit-ready — puis calibration sur l'historique.")

    # --- Data ---
    with tabs[1]:
        col1, col2 = st.columns([1, 2])
        with col1:
            st.markdown(t(locale, "download_template"))
            template = make_template_csv()
            st.download_button(
                t(locale, "download_template"),
                data=template.to_csv(index=False).encode("utf-8"),
                file_name="template_css_budget.csv",
                mime="text/csv",
                key=k("data", "template"),
            )
            st.caption(t(locale, "disclaimer"))

            st.markdown("---")
            if st.button(t(locale, "data_generate"), key=k("data", "gen_btn")):
                seed = st.session_state.get("seed", 7)
                st.session_state["df_raw"] = generate_mock_transactions(n=1200, seed=int(seed))
                st.session_state["data_source"] = "synthetic"
                st.rerun()

            uploaded = st.file_uploader(t(locale, "data_upload"), type=["csv"], key=k("data", "uploader"))
            if uploaded is not None:
                dfu = pd.read_csv(uploaded)
                st.session_state["df_raw"] = dfu
                st.session_state["data_source"] = "uploaded_csv"
                st.rerun()

        with col2:
            st.markdown("### Preview")
            st.dataframe(df_std.head(30), use_container_width=True)

        st.markdown("### Data dictionary")
        specs = field_specs()
        st.dataframe(pd.DataFrame([{"field": k, "desc": v} for k, v in specs.items()]), use_container_width=True, height=260)

    # --- Quality ---
    with tabs[2]:
        summary, issues = run_quality_checks(df_std)
        st.markdown(f"### {t(locale, 'dq_summary')}")
        st.dataframe(summary, use_container_width=True)
        st.markdown(f"### {t(locale, 'dq_issues')}")
        if len(issues):
            st.dataframe(issues, use_container_width=True, height=320)
        else:
            st.success("OK")

    # --- Dashboard ---
    with tabs[3]:
        st.markdown("### Budget variance (mock)")
        df = df_scored.copy()
        df["date_parsed"] = pd.to_datetime(df["date"], errors="coerce")
        df["month"] = df["date_parsed"].dt.to_period("M").astype(str)
        agg = df.groupby(["month", "cost_center"], dropna=False)["amount_cad"].sum().reset_index()
        chart = alt.Chart(agg).mark_line().encode(
            x="month:N",
            y="amount_cad:Q",
            color="cost_center:N",
            tooltip=["month", "cost_center", "amount_cad"],
        ).properties(height=300)
        st.altair_chart(chart, use_container_width=True)

        top_v = df.groupby("vendor", dropna=False)["amount_cad"].sum().sort_values(ascending=False).head(10).reset_index()
        st.markdown("### Top vendors")
        st.dataframe(top_v, use_container_width=True, height=260)

    # --- Triage ---
    with tabs[4]:
        st.markdown(f"### {t(locale, 'triage_filters')}")
        colf1, colf2 = st.columns([1, 1])
        with colf1:
            min_score = st.slider(t(locale, "triage_min_score"), 0, 100, 40, 5, key=k("triage", "min_score"))
        with colf2:
            top_n = st.slider(t(locale, "triage_topn"), 10, 300, 80, 10, key=k("triage", "top_n"))

        filtered = df_scored[pd.to_numeric(df_scored["risk_score"], errors="coerce").fillna(0) >= min_score]
        al2 = make_action_list(filtered, top_n=int(top_n))
        al2_disp = _localize_display(al2, locale)
        st.dataframe(al2_disp, use_container_width=True, height=420)

        audit = build_audit_trail(
            dataset_source=st.session_state.get("data_source", "unknown"),
            n_rows=len(df_scored),
            columns=list(df_scored.columns),
            scoring_version=SCORING_VERSION,
            params={"min_score": int(min_score), "top_n": int(top_n)},
        )

        c1, c2 = st.columns([1, 1])
        with c1:
            st.download_button("CSV", data=dataframe_to_csv_bytes(al2_disp), file_name="css_anomaly_triage.csv", mime="text/csv", key=k("triage", "csv"))
        with c2:
            st.download_button("Audit JSON", data=audit_trail_to_bytes(audit), file_name="audit_trail.json", mime="application/json", key=k("triage", "audit"))

    # --- Scenarios ---
    with tabs[5]:
        st.markdown(f"### {t(locale, 'scenario_title')}")
        cap = st.slider("Capacité (dossiers/semaine)" if locale != "en" else "Review capacity (cases/week)", 10, 200, 60, 5, key=k("scen", "cap"))
        min_score = st.slider(t(locale, "triage_min_score"), 0, 100, 40, 5, key=k("scen", "min"))
        weeks = st.slider("Horizon (semaines)" if locale != "en" else "Horizon (weeks)", 2, 16, 8, 1, key=k("scen", "weeks"))

        candidates = df_scored[pd.to_numeric(df_scored["risk_score"], errors="coerce").fillna(0) >= min_score]
        backlog = max(0, len(candidates) - int(cap) * int(weeks))
        st.metric("Backlog (approx.)", backlog)

        st.caption(t(locale, "disclaimer"))


if __name__ == "__main__":
    main()
