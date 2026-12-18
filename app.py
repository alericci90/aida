# %% app_eng
# streamlit run app.py
# ============================================================================
#  AIDA · LEASYS FINANCIAL INDEX — DASHBOARD (MOCK-UP PER LE PRESENTAZIONI)
# ----------------------------------------------------------------------------
#  STESSO TEMPLATE della versione precedente, sezione per sezione:
#    Data Input -> Customer Data -> Financial Statement Indicators
#    -> Leasys Financial Index – Integrated Score -> Indicator Results
#    -> Risk Profile – Radar -> AI Analyst -> Export PDF
#  Cambia il contenuto: lo score integrato e' l'LFI (Run O, nucleo fisso) e
#  gli indicatori sono i 10 indicatori di bilancio del nucleo (l'eta'
#  dell'azienda resta nel modello, non tra gli indicatori). Accanto al radar, la tabella sintetica dei
#  sottoindici di famiglia.
#
#  I risultati sono letti da lfi_engine (repository_lfi/<case_id>.json, un file per azienda): in questo
#  mock-up non c'e' il motore di scoring, quindi "Upload Excel" e "Manual
#  Entry" restano nel menu ma non calcolano.
# ============================================================================
import tempfile
from pathlib import Path

import importlib
import sys

import streamlit as st

st.set_page_config(page_title="Financial Index Dashboard", layout="wide")

# CONTROLLO DEI FILE: tutti i moduli del mock-up devono essere della stessa versione (MOCKUP_BUILD). Se un file non e'
# stato aggiornato la pagina dice quale, invece di fermarsi su un ImportError senza spiegazioni.
# Il server puo' tenere in memoria i moduli della versione precedente anche dopo che i file sono stati sostituiti: se
# la versione caricata non coincide, il modulo viene ricaricato dal file prima di segnalarlo come non aggiornato.
MOCKUP_BUILD = "2026-12-18.1745"
_MODULES = ("objects", "i18n", "style", "lfi_engine", "functions", "funzione_ai_azure_eng")   # ordine delle dipendenze


def _module_version(name: str):
    try:
        return getattr(importlib.import_module(name), "MOCKUP_BUILD", None)
    except Exception as e:                                  # modulo vecchio che importa nomi che non esistono piu'
        return f"error on import ({type(e).__name__})"


if any(_module_version(_m) != MOCKUP_BUILD for _m in _MODULES):
    importlib.invalidate_caches()
    for _m in _MODULES:                                     # ricarica tutti dal disco, nell'ordine delle dipendenze
        sys.modules.pop(_m, None)
_outdated = [f"{_m}.py ({_module_version(_m) or 'older version'})" for _m in _MODULES
             if _module_version(_m) != MOCKUP_BUILD]
if _outdated:
    st.error("Some files of the mock-up are not up to date: " + ", ".join(_outdated) + ". Replace them with the "
             f"latest version (build {MOCKUP_BUILD}) together with app.py.")
    st.stop()

from functions import (class_badge, class_radar, class_scale, context_ratio_table, indicator_breakdown,
                       indicator_components, fmt_customer, fmt_eur, fmt_pct, fmt_ratio, fmt_value,
                       genera_pdf_lfi, indicator_summary_table, score_trend_comment, sparkline, subindex_description,
                       trend_comment)
from funzione_ai_azure_eng import lfi_ai_component
from i18n import LANGS, band_description, cluster_label, lang, loc, pct_art, t, tv
from lfi_engine import (case_label, indicator_class, lfi_class, load_cases, load_customer,
                        statement_age_months)
from objects import (CUSTOMER_FIELDS,
                     DISPLAY_INDICATORS, FINANCIAL_CARDS, INDICATORS, LFI_CLASS_COLORS, LFI_CLASSES_PROVISIONAL)
from style import inject_lfi_css, inject_theme, kpi_card, section_header

# %% dashboard
APP_DIR = Path(__file__).resolve().parent     # immagini lette dalla cartella dell'app, da qualunque cartella si lanci
# CONFIG
PLOT_CONFIG = {"displayModeBar": False}          # grafici senza la barra degli strumenti di plotly

# CSS + FONT (theme layer, solo estetica)
DARK_MODE = True   # <-- True = dark premium, False = light
inject_theme(dark=DARK_MODE)
inject_lfi_css()

st.markdown(
    """
    <style>
    [data-testid="stImage"] img { max-width: 300px !important; height: auto !important; }
    </style>
    """,
    unsafe_allow_html=True
)


def _cases() -> dict:
    return load_cases()          # nessuna cache: dopo un aggiornamento dei json i dati nuovi sono subito visibili


# LINGUA (default inglese): selettore in testata; la scelta resta in st.session_state["lang"] e vale per tutta la
# pagina, il PDF e l'AI Analyst (i18n.py)
_, col_lang = st.columns([5, 1])
with col_lang:
    st.radio(t("lang_label"), list(LANGS), format_func=LANGS.get, key="lang", horizontal=True)

# HEADER
st.markdown('<div class="center-logo">', unsafe_allow_html=True)
st.image(str(APP_DIR / "logo_nuovo.png"), width="content")
st.markdown('</div>', unsafe_allow_html=True)

st.markdown(
    f"""
    <div class="aida-hero">
      <div class="brand">
        <div class="glyph">AI</div>
        <div class="txt">
          <div class="t">AIDA · Leasys Financial Index</div>
          <div class="s">{t("hero_sub")}</div>
        </div>
      </div>
      <div class="tag">{t("hero_tag")}</div>
    </div>
    """,
    unsafe_allow_html=True
)

st.divider()

# MODALITÀ INPUT
st.markdown(section_header(*t("sec_input")), unsafe_allow_html=True)

# Widget con etichette tradotte: Streamlit ricorda la scelta tramite l'etichetta mostrata, quindi ogni lingua ha il
# suo widget (key con la lingua) e la scelta passa da una lingua all'altra in st.session_state (valori interni fissi).
MODES = ["db", "excel", "manual"]
_mode = st.session_state.get("mode_value", "db")
_mode_labels = {m: t(f"mode_{m}") for m in MODES}           # etichette fissate qui, nella lingua della pagina
modalita = st.radio(t("mode"), MODES, index=MODES.index(_mode) if _mode in MODES else 0,
                    format_func=lambda m: _mode_labels.get(m, m), key=f"modalita_{lang()}")
st.session_state.mode_value = modalita

if "submitted" not in st.session_state:
    st.session_state.submitted = False
if "selected_company" not in st.session_state:
    st.session_state.selected_company = None

try:
    cases = _cases()
except (FileNotFoundError, ValueError, KeyError) as e:      # nessun file, case_id ripetuto o campo mancante
    st.error(t("repo_error", err=f"{type(e).__name__}: {e}"))
    st.stop()

if modalita != "db":
    st.session_state.submitted = False
    st.session_state.selected_company = None
    st.info(t("mode_disabled"))
else:
    _ids = sorted(cases, key=lambda k: (str(cases[k].get("name", k)).casefold(), k))   # ordine alfabetico per nome
    _choice = st.session_state.get("company_choice")
    selected_company = st.selectbox(t("select_company"), _ids, index=_ids.index(_choice) if _choice in _ids else 0,
                                    format_func=lambda k, _m={k: case_label(c) for k, c in cases.items()}: _m.get(k, k),
                                    key=f"company_{lang()}")
    st.session_state.company_choice = selected_company
    with st.form("load_company_form"):
        submit_company = st.form_submit_button(t("load_company"))
    if submit_company:
        st.session_state.selected_company = selected_company
        st.session_state.submitted = True

# CALCOLO + OUTPUT
if st.session_state.submitted and st.session_state.selected_company in cases:
    case_id = st.session_state.selected_company
    case = cases[case_id]
    lfi = case["lfi"]
    fin = case["financials_eur"]
    years = case["years"]
    cls = lfi_class(lfi["pd"], lfi["negative_equity"])
    customer = load_customer(case)
    if not customer:
        st.warning(t("no_customer"))

    # ----- CUSTOMER DATA (stesse card del template) -----
    st.divider()
    st.markdown(section_header(*t("sec_customer")), unsafe_allow_html=True)

    groups = {}
    for group, key, label, kind in CUSTOMER_FIELDS:
        groups.setdefault(group, []).append((key, label, kind))
    for group, fields in groups.items():
        st.markdown(f'<div class="aida-ind-fam" style="margin-top:.9rem;">{tv(group)}</div>', unsafe_allow_html=True)
        col1, col2 = st.columns(2)
        for i, (key, label, kind) in enumerate(fields):
            testo = fmt_customer(customer.get(key), kind)
            if key == "cluster":                            # segmento: etichetta nella lingua della pagina
                testo = cluster_label(case["cluster"])
            if kind == "text" and len(testo) > 34:          # testi lunghi: carattere piu' piccolo
                testo = f"<span style='font-size:.98rem;line-height:1.3;display:block;'>{testo}</span>"
            sub = (f"{tv(case['sector'])} · {tv(case['size_class'])} · "
                   + (tv(case['customer_type']) if case['customer_type'] != "n/a" else t("customer_type_na"))
                   ) if key == "name" else ""
            with (col1 if i < len(fields) / 2 else col2):
                st.markdown(kpi_card(tv(label), testo, sub=sub), unsafe_allow_html=True)

    # ----- FINANCIAL STATEMENT INDICATORS (stesse card del template, voci usate dal modello) -----
    st.divider()
    st.markdown(section_header(*t("sec_financials")), unsafe_allow_html=True)

    dati_bilancio = [(t("last_fy"), years[-1])] + [(tv(lab), fin[key][-1]) for key, lab in FINANCIAL_CARDS]
    col1, col2 = st.columns(2)
    for i, (nome, valore) in enumerate(dati_bilancio):
        if i == 0:
            with col1:
                st.markdown(kpi_card(nome, f"{int(valore)}", sub=t("reporting_year"), accent_ink=True),
                            unsafe_allow_html=True)
            continue
        col = col1 if i < len(dati_bilancio) / 2 else col2
        with col:
            st.markdown(kpi_card(nome, fmt_customer(valore, "eur") if valore is not None else tv("n/a")),
                        unsafe_allow_html=True)

    # Indici di contesto per l'analista: NON entrano nel modello LFI. Solo una tabella con i valori sui tre esercizi
    # e la mediana del segmento: niente grafici, niente box di rischio, niente radar.
    st.markdown(f'<div class="aida-ind-fam" style="margin-top:1.6rem;">{t("other_ratios")}</div>',
                unsafe_allow_html=True)
    st.markdown(context_ratio_table(case, LFI_CLASS_COLORS[6]), unsafe_allow_html=True)
    eq = case["context_ratios"]["equity_ratio"]
    nota_pn = (t("neg_equity_note")
               if eq["status"][-1] == "ok" and eq["values"][-1] is not None and eq["values"][-1] < 0 else "")
    st.caption(t("context_caption") + nota_pn)

    # ----- LEASYS FINANCIAL INDEX – INTEGRATED SCORE -----
    st.divider()
    st.markdown(section_header(*t("sec_score")), unsafe_allow_html=True)

    colA, colB, colC = st.columns([1, 3, 2.5])

    with colA:
        st.markdown(class_badge(cls), unsafe_allow_html=True)
        descr = t("override_descr") if cls["overridden"] else band_description(cls["band"])
        st.markdown(f'<div class="aida-ind-desc" style="margin-top:10px;">{descr}</div>', unsafe_allow_html=True)

    with colB:
        ratio = lfi["pd"] / lfi["cluster_pd_mean"]
        versus = t("below" if ratio < 0.95 else "above" if ratio > 1.05 else "in_line")
        st.markdown(
            f'<div class="aida-ind-fam">{t("pd_12m")}</div>'
            f'<div class="lfi-pd">{fmt_pct(lfi["pd"])}</div>'
            f'<div class="aida-ind-value" style="margin-top:.6rem;">{t("band_90")} &nbsp; '
            f'<b>{fmt_pct(lfi["pd_low"])} – {fmt_pct(lfi["pd_high"])}</b></div><br>'
            f'<div class="aida-ind-value">{t("ref_segment")} &nbsp; <b>{cluster_label(case["cluster"])}</b>'
            f' &nbsp;·&nbsp; {t("avg_pd")} <b>{fmt_pct(lfi["cluster_pd_mean"])}</b></div>'
            f'<div class="aida-ind-desc">'
            + t("pd_vs_segment", versus=versus, ratio=fmt_ratio(ratio, 2), pct_seg=f"{lfi['pd_pct_cluster']:.0f}", pct_seg_art=pct_art(lfi['pd_pct_cluster']),
                pct_port=f"{lfi['pd_pct_portfolio']:.0f}") + '</div>',
            unsafe_allow_html=True
        )
        st.markdown(class_scale(cls), unsafe_allow_html=True)

    nome_intg = t("integrated_title")
    with colC:
        hist = case["lfi_history"]
        classi_storico = [None if p is None else lfi_class(p, ne)["final"]       # null = nessuna pratica su quel bilancio
                          for p, ne in zip(hist["pd"], hist["negative_equity"])]
        st.markdown(f"<div class='aida-spark-title'>{nome_intg} · {t('trend_3y')}</div>", unsafe_allow_html=True)
        seg_med_class = lfi_class(lfi["cluster_pd_median"], False)["final"]
        st.plotly_chart(sparkline(classi_storico, years, "class", y_range=[0.7, cls["n"] + 0.3], reference=seg_med_class,
                                  reference_label=t("segment_median_class", c=seg_med_class)),
                        width="stretch", key="spark_integrated_score", config=PLOT_CONFIG)
        st.markdown(f"<div class='aida-spark-note'>{score_trend_comment(classi_storico)}</div>",
                    unsafe_allow_html=True)

    if cls["overridden"]:
        st.markdown(
            "<div class='lfi-alert'>" + t("override_alert", model=cls["model"], equity=fmt_eur(fin["equity"][-1]),
                                          year=years[-1], final=cls["final"]) + "</div>",
            unsafe_allow_html=True
        )
    if LFI_CLASSES_PROVISIONAL:
        st.caption(t("provisional"))

    st.divider()

    # ----- INDICATOR RESULTS (stessa riga del template: badge | indicatore | trend a 3 anni) -----
    st.markdown(section_header(*t("sec_indicators")), unsafe_allow_html=True)

    for key in DISPLAY_INDICATORS:
        meta, ind = INDICATORS[key], case["indicators"][key]
        c = indicator_class(ind["sub_pct"])
        colA, colB, colC = st.columns([1, 3, 2.5])

        with colA:
            st.markdown(class_badge(c), unsafe_allow_html=True)

        with colB:
            parts = indicator_breakdown(case, key)          # "di cui" del numeratore, dove definito
            breakdown = "" if not ind["component_show"] else (      # component_show: chiave dell'indicatore nel json
                f'<div class="aida-ind-value">{t("components")} &nbsp; <b>{indicator_components(case, key)}</b></div>'
                         + (f'<div class="aida-ind-desc" style="margin-top:-.3rem;font-size:.8rem;">'
                            f'{t("supplier_note")}</div>'
                            if parts and any(q is None for _, q in parts) else ""))
            st.markdown(
                f'<div class="aida-ind-fam">{t("indicator")}</div>'
                f'<div class="aida-ind-name">{tv(ind["name"])}</div>'
                f'<div class="aida-formula">{loc(meta, "formula")}</div>'
                f'<div class="aida-ind-value">{t("indicator_value")} &nbsp; <b>{fmt_value(ind["value"], meta["fmt"])}</b></div> '
                f'<div class="aida-ind-value">{t("segment_median")} &nbsp; <b>{fmt_value(ind["cluster_median"], meta["fmt"])}</b>'
                f'</div>{breakdown}'
                f'<div class="aida-ind-desc">'
                f'{subindex_description(ind["sub_pd"], ind["sub_pd_cluster_mean"], loc(meta, "reading"))}</div>',
                unsafe_allow_html=True
            )
            st.markdown(class_scale(c), unsafe_allow_html=True)

        with colC:
            series_key, series_label, series_fmt = meta["history"]
            hist_ = case.get("indicator_history", {}).get(series_key)
            if hist_ is None:                                       # indicatore senza storico: niente grafico
                st.divider()
                continue
            series = hist_["values"]                                # l'indicatore stesso sui tre bilanci
            series_label = tv(series_label) if series_label else loc(meta, "label")
            st.markdown(f"<div class='aida-spark-title'>{series_label} · {t('trend_3y')}</div>", unsafe_allow_html=True)
            ref = ind["cluster_median"]                             # mediana del segmento dell'indicatore
            st.plotly_chart(sparkline(series, years, series_fmt, reference=ref), width="stretch", key=f"spark_{key}",
                            config=PLOT_CONFIG)
            st.markdown(f"<div class='aida-spark-note'>{trend_comment(series, series_label, meta['trend_good'])}</div>",
                        unsafe_allow_html=True)

        st.divider()

    # ----- RADAR -----
    st.markdown(section_header(*t("sec_radar")), unsafe_allow_html=True)
    colR1, colR2 = st.columns([2.2, 3])
    with colR1:
        st.plotly_chart(class_radar(case, DARK_MODE), width="stretch", key="radar_risk_profile", config=PLOT_CONFIG)
    with colR2:
        st.markdown(indicator_summary_table(case), unsafe_allow_html=True)
        st.caption(t("radar_caption"))

    st.divider()

    # ----- AI ANALYST -----
    col_logo_2, col_title_2 = st.columns([2, 4])
    with col_logo_2:
        st.image(str(APP_DIR / "aida.png"), width="stretch")

    proposal = ({"monthly_fee": customer["monthly_new"], "months": 0} if customer.get("monthly_new") else None)
    lfi_ai_component(case, cls, proposal, customer)

    st.divider()

    # ----- PDF -----
    st.markdown(section_header(*t("sec_pdf")), unsafe_allow_html=True)

    if st.button(t("pdf_button"), key="pdf_button"):
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
            genera_pdf_lfi(output_path=tmp.name, logo_path=str(APP_DIR / "logo_nuovo.png"), case=case, cls=cls)
            with open(tmp.name, "rb") as f:
                st.download_button(t("pdf_download"), f.read(), file_name=t("pdf_file"),
                                   mime="application/pdf")
