# %% i18n
# ============================================================================
#  AIDA · LEASYS FINANCIAL INDEX — LINGUA DELLA DASHBOARD (inglese / italiano)
# ----------------------------------------------------------------------------
#  Lingua scelta dal selettore in testata (st.session_state["lang"]): "en" (default) o "it".
#  - t(chiave, **valori): testi dell'interfaccia (TEXT qui sotto)
#  - tv(testo): etichette e valori dei dati scritti in inglese (settori, segmenti, indicatori, voci di bilancio,
#    campi cliente, ...) -> italiano; in inglese restituisce il testo invariato
#  - loc(meta, campo): campo di un dizionario di objects.py con la versione italiana "<campo>_it"
#  - num(testo): separatori dei numeri (italiano: 1.234,5)
#  Fuori da Streamlit (script, test) la lingua si fissa con set_lang().
# ============================================================================
MOCKUP_BUILD = "2026-12-18.1730"          # versione del mock-up: deve coincidere con app.py

from objects import (AREAS, AREAS_IT, BAND_DESCRIPTIONS, BAND_DESCRIPTIONS_IT, BAND_LABELS, BAND_LABELS_IT,
                     CLUSTER_LABELS, CLUSTER_LABELS_IT, CONTEXT_RATIOS, INDICATORS, VALUES_IT)

LANGS = {"en": "English", "it": "Italiano"}
DEFAULT_LANG = "en"
_forced = None


def set_lang(lang: str | None) -> None:
    """Fissa la lingua fuori da Streamlit (None = torna a leggere st.session_state)."""
    global _forced
    _forced = lang


def lang() -> str:
    if _forced in LANGS:
        return _forced
    try:
        import streamlit as st
        v = st.session_state.get("lang", DEFAULT_LANG)
    except Exception:                                   # fuori da una sessione Streamlit
        return DEFAULT_LANG
    return v if v in LANGS else DEFAULT_LANG


def is_it() -> bool:
    return lang() == "it"


def pct_art(n: float) -> str:
    """Percentuale con articolo per l'italiano ('del 46%', 'dell'80%'); in inglese solo '46%'."""
    v = int(round(n))
    if not is_it():
        return f"{v}%"
    elide = v in (8, 11, 18) or 80 <= v <= 89
    return f"{'dell’' if elide else 'del '}{v}%"


def num(s: str) -> str:
    """Numero gia' formattato all'inglese (1,234.5) -> separatori della lingua (italiano 1.234,5)."""
    return s.translate(str.maketrans({",": ".", ".": ","})) if is_it() else s


def tv(s):
    """Etichetta / valore dei dati in inglese -> lingua corrente. Testi non in tabella: invariati."""
    if not is_it() or not isinstance(s, str):
        return s
    if s in VALUES_IT:
        return VALUES_IT[s]
    lead = len(s) - len(s.lstrip(" "))                  # voci "  of which ..." con rientro
    return " " * lead + VALUES_IT[s.strip()] if s.strip() in VALUES_IT else s


def loc(meta: dict, field: str):
    """meta[field] nella lingua corrente (versione italiana in meta[field + '_it'])."""
    return meta.get(f"{field}_it", meta[field]) if is_it() else meta[field]


def band_label(b: int) -> str:
    return (BAND_LABELS_IT if is_it() else BAND_LABELS)[b]


def band_description(b: int) -> str:
    return (BAND_DESCRIPTIONS_IT if is_it() else BAND_DESCRIPTIONS)[b]


def cluster_label(key: str) -> str:
    return (CLUSTER_LABELS_IT if is_it() else CLUSTER_LABELS).get(key, key)


def area_label(key: str) -> str:
    return (AREAS_IT if is_it() else AREAS)[key]


def t(key: str, **kw) -> str:
    s = TEXT[key][lang()]
    return s.format(**kw) if kw else s


# ---------------------------------------------------------------------------
# TESTI DELL'INTERFACCIA
# ---------------------------------------------------------------------------
TEXT = {
    # testata e input
    "lang_label": {"en": "Language", "it": "Lingua"},
    "hero_sub": {"en": "Credit Analytics Dashboard", "it": "Dashboard di analisi del credito"},
    "hero_tag": {"en": "Enterprise Credit Risk", "it": "Rischio di credito imprese"},
    "sec_input": {"en": ("Data Input", "Entering Financial Statement Data"),
                  "it": ("Dati di input", "Inserimento dei dati di bilancio")},
    "mode": {"en": "Mode:", "it": "Modalità:"},
    "mode_db": {"en": "Companies DB", "it": "Archivio aziende"},
    "mode_excel": {"en": "Upload Excel", "it": "Carica Excel"},
    "mode_manual": {"en": "Manual Entry", "it": "Inserimento manuale"},
    "repo_error": {"en": "The model output in repository_lfi/ (one json per company) cannot be read ({err}). "
                         "Replace the files with the latest ones.",
                   "it": "L'output del modello in repository_lfi/ (un json per azienda) non si riesce a leggere "
                         "({err}). Sostituisci i file con quelli più recenti."},
    "mode_disabled": {"en": "In this mock-up the Leasys Financial Index is available for the companies of the "
                            "repository only: this mode will be enabled with the production scoring engine.",
                      "it": "In questo mock-up il Leasys Financial Index è disponibile solo per le aziende "
                            "dell'archivio: questa modalità sarà attiva con il motore di scoring di produzione."},
    "select_company": {"en": "Select a company from repository:", "it": "Seleziona un'azienda dall'archivio:"},
    "load_company": {"en": "Load Company Data", "it": "Carica i dati dell'azienda"},
    "no_customer": {"en": "Customer data not available for this company: its json in repository_lfi/ has no data "
                          "in company / relationship / fleet for this case.",
                    "it": "Dati cliente non disponibili per questa azienda: il suo json in repository_lfi/ non ha "
                          "dati di anagrafica, rapporto o flotta per questo caso."},
    # dati cliente e bilancio
    "sec_customer": {"en": ("Counterparty", "Customer Data"), "it": ("Controparte", "Dati cliente")},
    "customer_type_na": {"en": "customer type n/a", "it": "tipo cliente n.d."},
    "sec_financials": {"en": ("Financials", "Financial Statement Indicators"),
                       "it": ("Bilancio", "Indicatori di bilancio")},
    "last_fy": {"en": "Most recent Financial Year", "it": "Ultimo esercizio"},
    "reporting_year": {"en": "Reporting year", "it": "Anno di riferimento"},
    "other_ratios": {"en": "Other financial ratios – not used in the LFI model",
                     "it": "Altri indici di bilancio – non usati nel modello LFI"},
    "neg_equity_note": {"en": " Negative equity ratio in red: in the latest statement it triggers the LFI override "
                              "to class 6.",
                        "it": " Equity ratio negativo in rosso: nell'ultimo bilancio fa scattare l'override dell'LFI "
                              "in classe 6."},
    "context_caption": {"en": "Context for the analyst: these ratios describe the financial statements but do not "
                              "enter the PD and have no risk class.",
                        "it": "Contesto per l'analista: questi indici descrivono il bilancio ma non entrano nella PD "
                              "e non hanno una classe di rischio."},
    "ratio": {"en": "Ratio", "it": "Indice"},
    "eur": {"en": "EUR", "it": "EUR"},
    # score integrato
    "sec_score": {"en": ("Composite", "Leasys Financial Index – Integrated Score"),
                  "it": ("Sintesi", "Leasys Financial Index – Score integrato")},
    "override_descr": {"en": "Class assigned by the negative-equity override, not by the PD.",
                       "it": "Classe assegnata dall'override per patrimonio netto negativo, non dalla PD."},
    "pd_12m": {"en": "Probability of default · 12 months", "it": "Probabilità di default · 12 mesi"},
    "band_90": {"en": "90% credible band", "it": "Intervallo di credibilità al 90%"},
    "ref_segment": {"en": "Reference segment", "it": "Segmento di riferimento"},
    "avg_pd": {"en": "average PD", "it": "PD media"},
    "below": {"en": "below", "it": "inferiore alla"},
    "above": {"en": "above", "it": "superiore alla"},
    "in_line": {"en": "in line with", "it": "in linea con la"},
    "pd_vs_segment": {"en": "The PD is {versus} the average of the reference segment ({ratio}×) and higher than "
                            "{pct_seg}% of the applications of the same segment ({pct_port}% of the whole portfolio).",
                      "it": "La PD è {versus} media del segmento di riferimento ({ratio}×) e più alta di quella "
                            "{pct_seg_art} delle richieste dello stesso segmento ({pct_port}% nell'intero "
                            "portafoglio)."},
    "integrated_title": {"en": "LEASYS FINANCIAL INDEX – Score Integrato",
                         "it": "LEASYS FINANCIAL INDEX – Score integrato"},
    "trend_3y": {"en": "3Y trend", "it": "trend a 3 anni"},
    "segment_median_class": {"en": "Segment median (class {c})", "it": "Mediana del segmento (classe {c})"},
    "segment_median": {"en": "Segment median", "it": "Mediana del segmento"},
    "override_alert": {"en": "<b>Override applied · negative equity.</b> The PD alone gives class {model} (dashed on "
                             "the scale). Equity is {equity} in {year}, so the company is assigned to class {final}, "
                             "the highest-risk class.",
                       "it": "<b>Override applicato · patrimonio netto negativo.</b> La sola PD darebbe la classe "
                             "{model} (tratteggiata sulla scala). Il patrimonio netto è {equity} nel {year}, quindi "
                             "l'azienda è assegnata alla classe {final}, quella a rischio più alto."},
    "provisional": {"en": "Class scale: provisional, pending the official class boundaries.",
                    "it": "Scala delle classi provvisoria, in attesa dei tagli ufficiali."},
    # indicatori
    "sec_indicators": {"en": ("Assessment", "Indicator Results"), "it": ("Valutazione", "Risultati degli indicatori")},
    "components": {"en": "Components", "it": "Componenti"},
    "supplier_note": {"en": "Supplier detail not reported in the financial statements: included in Other.",
                      "it": "Dettaglio dei fornitori non riportato in bilancio: compreso in Altro."},
    "indicator": {"en": "Indicator", "it": "Indicatore"},
    "indicator_value": {"en": "Indicator value", "it": "Valore dell'indicatore"},
    "of_which_assets": {"en": "of which, on total assets", "it": "di cui, sul totale attivo"},
    # radar
    "sec_radar": {"en": ("Risk Profile", "Risk Profile – Radar"), "it": ("Profilo di rischio", "Profilo di rischio – Radar")},
    "radar_caption": {"en": "Family sub-index = 12-month PD on that indicator alone. Risk percentile = share of the "
                            "portfolio with a lower sub-index (0 = lowest risk, 100 = highest risk); the ticks mark "
                            "the class cut-offs at 20, 50, 75 and 90.",
                      "it": "Sottoindice di famiglia = PD a 12 mesi sul solo indicatore. Percentile di rischio = quota "
                            "del portafoglio con un sottoindice più basso (0 = rischio minimo, 100 = rischio massimo); "
                            "le tacche segnano i tagli delle classi a 20, 50, 75 e 90."},
    "th_indicator_family": {"en": "Indicator · family", "it": "Indicatore · famiglia"},
    "th_subindex": {"en": "Sub-index PD", "it": "PD del sottoindice"},
    "th_segment_avg": {"en": "Segment avg", "it": "Media segmento"},
    "th_risk_pct": {"en": "Risk percentile", "it": "Percentile di rischio"},
    "th_class": {"en": "Class", "it": "Classe"},
    "value": {"en": "value", "it": "valore"},
    "risk_profile": {"en": "Risk Profile", "it": "Profilo di rischio"},
    # classi e commenti
    "class": {"en": "Class", "it": "Classe"},
    "lowest_risk": {"en": "lowest risk", "it": "rischio minimo"},
    "highest_risk": {"en": "highest risk", "it": "rischio massimo"},
    "score_improve": {"en": "The overall risk profile shows a progressive improvement over the three-year period.",
                      "it": "Il profilo di rischio complessivo mostra un miglioramento progressivo nel triennio."},
    "score_worse": {"en": "The overall risk profile shows a deterioration over the period analysed.",
                    "it": "Il profilo di rischio complessivo mostra un peggioramento nel periodo analizzato."},
    "score_stable": {"en": "The overall risk profile appears broadly stable over the three-year period.",
                     "it": "Il profilo di rischio complessivo appare sostanzialmente stabile nel triennio."},
    "score_partial": {"en": "The LFI is not available for every statement of the three-year period (no "
                            "application on that statement).",
                      "it": "L'LFI non è disponibile per tutti i bilanci del triennio (nessuna richiesta su quel "
                            "bilancio)."},
    "lvl_well_below": {"en": "well below", "it": "ben inferiore alla"},
    "lvl_below": {"en": "below", "it": "inferiore alla"},
    "lvl_in_line": {"en": "in line with", "it": "in linea con la"},
    "lvl_above": {"en": "above", "it": "superiore alla"},
    "lvl_well_above": {"en": "well above", "it": "ben superiore alla"},
    "subindex_text": {"en": "On this indicator, default risk is {level} the average of its segment. {reading}",
                      "it": "Su questo indicatore il rischio di default è {level} media del suo segmento. "
                            "{reading}"},
    "trend_na": {"en": "{label}: the three-year trend is not available for all fiscal years.",
                 "it": "{label}: l'andamento a tre anni non è disponibile per tutti gli esercizi."},
    "trend_stable": {"en": "{label} is broadly stable over the three-year period.",
                     "it": "{label} sostanzialmente stabile nel triennio."},
    "trend_up": {"en": "{label} has increased over the three-year period", "it": "{label} in aumento nel triennio"},
    "trend_down": {"en": "{label} has decreased over the three-year period",
                   "it": "{label} in diminuzione nel triennio"},
    "trend_good": {"en": ": a favourable signal on this indicator.", "it": ": segnale favorevole su questo indicatore."},
    "trend_bad": {"en": ": an unfavourable signal on this indicator.",
                  "it": ": segnale sfavorevole su questo indicatore."},
    "years_unit": {"en": "years", "it": "anni"},
    "year": {"en": "Year", "it": "Anno"},
    # AI Analyst
    "ai_start": {"en": "🧠 Start AI Analysis", "it": "🧠 Avvia l'analisi AI"},
    "ai_spinner": {"en": "Analysis of the LFI and of the financial statements in progress...",
                   "it": "Analisi dell'LFI e del bilancio in corso..."},
    "ai_unavailable": {"en": "The AI Analyst is not available at the moment ({err}). The LFI results above are not "
                             "affected.",
                       "it": "L'AI Analyst al momento non è disponibile ({err}). I risultati dell'LFI qui sopra non "
                             "cambiano."},
    "ai_initial_title": {"en": "Initial credit analysis", "it": "Analisi creditizia iniziale"},
    "ai_disclaimer": {"en": "<b>Disclaimer</b><br>The AI Analyst comments on the Leasys Financial Index and on the "
                            "financial statements shown in this page and may contain inaccuracies. It does not change "
                            "the LFI, does not replace the analyst's professional judgement and does not constitute a "
                            "credit decision.",
                      "it": "<b>Avvertenza</b><br>L'AI Analyst commenta il Leasys Financial Index e il bilancio "
                            "mostrati in questa pagina e può contenere imprecisioni. Non modifica l'LFI, non "
                            "sostituisce il giudizio professionale dell'analista e non costituisce una decisione di "
                            "credito."},
    "ai_conversation": {"en": "Conversation", "it": "Conversazione"},
    "ai_chat_title": {"en": "Chat with the AI Analyst", "it": "Chat con l'AI Analyst"},
    "ai_operator": {"en": "Operator", "it": "Operatore"},
    "ai_new_question": {"en": "New question", "it": "Nuova domanda"},
    "ai_placeholder": {"en": "E.g. Which elements of the last three statements explain the liquidity class, and has "
                             "the cash position improved or worsened?",
                       "it": "Es. Quali elementi degli ultimi tre bilanci spiegano la classe della liquidità, e la "
                             "posizione di cassa è migliorata o peggiorata?"},
    "ai_send": {"en": "💬 Send", "it": "💬 Invia"},
    "ai_empty": {"en": "Insert a question before sending.", "it": "Scrivi una domanda prima di inviare."},
    "ai_too_long": {"en": "The question is too long (maximum {n} characters).",
                    "it": "La domanda è troppo lunga (massimo {n} caratteri)."},
    "ai_processing": {"en": "Processing response...", "it": "Elaborazione della risposta..."},
    "ai_failed": {"en": "The AI Analyst could not answer ({err}). Please try again.",
                  "it": "L'AI Analyst non è riuscito a rispondere ({err}). Riprova."},
    # PDF
    "sec_pdf": {"en": ("Report", "Export PDF"), "it": ("Report", "Esporta PDF")},
    "pdf_button": {"en": "⬇️ Download Leasys PDF", "it": "⬇️ Scarica il PDF Leasys"},
    "pdf_download": {"en": "📥 Download PDF", "it": "📥 Scarica il PDF"},
    "pdf_file": {"en": "Scoring_Integrato_Leasys.pdf", "it": "Scoring_Integrato_Leasys.pdf"},
    "pdf_head": {"en": "<b>{case}</b> · {sector} · {size} · latest statement {year} · scored {month}",
                 "it": "<b>{case}</b> · {sector} · {size} · ultimo bilancio {year} · scoring {month}"},
    "pdf_result": {"en": "LFI result", "it": "Risultato LFI"},
    "pdf_risk_class": {"en": "Risk class", "it": "Classe di rischio"},
    "pdf_class_of": {"en": "{c} of {n} ({band})", "it": "{c} su {n} ({band})"},
    "pdf_pd": {"en": "Probability of default (12 months)", "it": "Probabilità di default (12 mesi)"},
    "pdf_seg_pd": {"en": "Segment average PD", "it": "PD media del segmento"},
    "pdf_override": {"en": "Negative equity: class {model} from the PD moved to class {final}",
                     "it": "Patrimonio netto negativo: dalla classe {model} della PD alla classe {final}"},
    "pdf_indicators": {"en": "Indicator results", "it": "Risultati degli indicatori"},
    "pdf_cols": {"en": ["Family", "Indicator", "Value", "Sub-index PD", "Segment avg", "Class"],
                 "it": ["Famiglia", "Indicatore", "Valore", "PD sottoindice", "Media segm.", "Classe"]},
    "pdf_statements": {"en": "Financial statements (EUR)", "it": "Bilancio (EUR)"},
    "pdf_disclaimer": {"en": "The LFI is a statistical estimate based on financial statements and company age only. "
                             "It does not replace the analyst's judgement nor constitute a formal credit decision.",
                       "it": "L'LFI è una stima statistica basata solo sul bilancio e sull'età dell'azienda. Non "
                             "sostituisce il giudizio dell'analista né costituisce una decisione di credito formale."},
}

# radar: etichette brevi (il grafico sta in mezza pagina)
RADAR_SHORT = {
    "en": {"liquidita_su_attivo": "Cash buffer", "quick_ratio_aumento_estremo": "Quick ratio<br>jump",
           "tfr_su_attivo": "TFR /<br>assets", "asset_turnover": "Asset<br>turnover",
           "d_asset_turnover_2y": "Asset turnover<br>change 2Y", "vol_ricavi_3y": "Revenue<br>volatility",
           "imposte_su_utile_ante": "Tax<br>rate", "clca": "Short-term<br>debt", "cagr_attivo_1y": "Asset<br>growth",
           "d_ebitda_su_attivo_2y": "EBITDA/assets<br>change 2Y"},
    "it": {"liquidita_su_attivo": "Liquidità /<br>attivo", "quick_ratio_aumento_estremo": "Salto del<br>quick ratio",
           "tfr_su_attivo": "TFR /<br>attivo", "asset_turnover": "Rotazione<br>dell'attivo",
           "d_asset_turnover_2y": "Var. rotazione<br>attivo 2 anni", "vol_ricavi_3y": "Volatilità<br>ricavi",
           "imposte_su_utile_ante": "Aliquota<br>fiscale", "clca": "Debiti<br>a breve",
           "cagr_attivo_1y": "Crescita<br>attivo", "d_ebitda_su_attivo_2y": "Var. EBITDA/<br>attivo 2 anni"},
}

MONTHS = {"en": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
          "it": ["gen", "feb", "mar", "apr", "mag", "giu", "lug", "ago", "set", "ott", "nov", "dic"]}

# controllo: ogni testo ha entrambe le lingue
assert all(set(v) == set(LANGS) for v in TEXT.values()), [k for k, v in TEXT.items() if set(v) != set(LANGS)]
assert all({"label_it", "formula_it"} <= set(m) for m in CONTEXT_RATIOS.values())
