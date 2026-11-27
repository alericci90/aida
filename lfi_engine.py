# %% lfi_engine
# ============================================================================
#  AIDA · LEASYS FINANCIAL INDEX — LETTURA DELL'OUTPUT DEL MODELLO
# ----------------------------------------------------------------------------
#  Unico file di dati: repository_lfi/lfi_output.json (schema "lfi-output/2",
#  descritto in README.md). Nel mock-up e' prodotto da tools/build_cases.py
#  dal df_out del Run O solocore; in produzione lo scrivera' il motore di
#  scoring con la stessa struttura. Questo e' l'UNICO modulo che legge il
#  json: lo traduce nel dizionario interno usato da app.py, functions.py e
#  dall'AI Analyst, che quindi non dipendono dalla forma del file.
#
#  Indicatori: nel json sono "indicator_1" ... "indicator_11", ognuno con
#  name (etichetta), key (variabile del modello, es. "liquidita_su_attivo"),
#  value, segment_median, sub_index {pd, segment_mean_pd, risk_percentile,
#  class} e history {years, values, source}. Internamente sono indicizzati
#  per key, che richiama i metadati in objects.INDICATORS.
# ============================================================================
MOCKUP_BUILD = "2026-11-27.1100"          # versione del mock-up: deve coincidere con app.py

import json
from bisect import bisect_right
from math import ceil
from pathlib import Path

from objects import BAND_COLORS, IND_CLASS_CUTS_PCT, LFI_CLASS_COLORS, LFI_CLASS_CUTS, OVERRIDE_NEGATIVE_EQUITY

REPO = Path(__file__).resolve().parent / "repository_lfi"


OUTPUT_FILE = REPO / "lfi_output.json"
SCHEMA_VERSION = "lfi-output/2"


def _read_output() -> dict:
    with open(OUTPUT_FILE, "r", encoding="utf-8") as f:
        doc = json.load(f)
    if doc.get("schema_version") != SCHEMA_VERSION:
        raise ValueError(f"{OUTPUT_FILE.name}: schema {doc.get('schema_version')!r}, expected {SCHEMA_VERSION!r}")
    return doc


def _to_internal(c: dict) -> dict:
    """Caso del json -> dizionario interno della dashboard (indicatori indicizzati per key)."""
    comp, fs, lfi, app_ = c["company"], c["financial_statements"], c["lfi"], c["application"]
    indicators, indicator_history = {}, {}
    for slot, ind in c["indicators"].items():
        k, sub = ind["key"], ind["sub_index"]
        indicators[k] = dict(slot=slot, name=ind["name"], family_name=ind["family"],
                             shown=ind["shown_in_dashboard"], value=ind["value"],
                             cluster_median=ind["segment_median"], portfolio_pct=ind["portfolio_percentile"],
                             sub_pd=sub["pd"], sub_pd_cluster_mean=sub["segment_mean_pd"],
                             sub_pct=sub["risk_percentile"], sub_class=sub["class"])
        if ind.get("history"):
            indicator_history[k] = dict(values=ind["history"]["values"], source=ind["history"]["source"])
    h = lfi["history"]
    return dict(
        case_id=c["case_id"], note=app_.get("note", ""), scoring_month=app_["scoring_month"],
        customer_type=app_["customer_type"], name=comp["name"], sector=comp["sector"],
        ateco_2dgt=comp["ateco_division"], size_class=comp["size_class"], cluster=comp["segment"]["key"],
        years=fs["years"], financials_eur=fs["items_eur"], ratio_history=fs["ratios"],
        lfi=dict(pd=lfi["pd"], pd_low=lfi["pd_band_90"]["low"], pd_high=lfi["pd_band_90"]["high"],
                 cluster_pd_mean=lfi["segment"]["pd_mean"], pd_pct_cluster=lfi["segment"]["pd_percentile"],
                 pd_pct_portfolio=lfi["portfolio"]["pd_percentile"], n_missing_core=lfi["missing_indicators"],
                 negative_equity=lfi["negative_equity"], lfi_class=lfi["class"]),
        lfi_history=dict(years=h["years"], pd=h["pd"], negative_equity=h["negative_equity"], source=h["source"]),
        indicators=indicators, indicator_history=indicator_history,
        customer=dict(company={"name": comp["name"], "tax_code": comp["tax_code"], "id_bp": comp["id_bp"],
                               "ateco": comp["ateco_code"], "cluster": comp["segment"]["label"]},
                      relationship=c["relationship"], fleet=c["fleet"]),
        simulated_fields=c.get("simulated_fields", []),
    )


def load_cases() -> dict:
    """Tutti i casi dell'output, per case_id (ordine del file), nel formato interno della dashboard."""
    return {c["case_id"]: _to_internal(c) for c in _read_output()["cases"]}


def load_portfolio() -> dict:
    """Statistiche del portafoglio di stima, nel formato interno della dashboard."""
    p = _read_output()["portfolio"]
    return dict(n_applications=p["n_applications"], pd_mean_all=p["pd_mean"], dr_observed=p["observed_default_rate"],
                cluster_pd_median={k: v["pd_median"] for k, v in p["segments"].items()},
                clusters={k: dict(n=v["n_applications"], pd_mean=v["pd_mean"]) for k, v in p["segments"].items()})


def load_customer(case: dict) -> dict:
    """Dati cliente: chiavi di objects.CUSTOMER_FIELDS (valori grezzi) piu' monthly_current / monthly_new (euro),
    dalle sezioni company / relationship / fleet dell'output. Nessun dato: {}."""
    j = case.get("customer") or {}
    return {k: v for group in ("company", "relationship", "fleet") for k, v in j.get(group, {}).items()}


def case_label(case: dict) -> str:
    """Etichetta del caso nel menu: non contiene ne' la PD ne' la classe."""
    return f"{case.get('name', case['case_id'])}  ·  {case['sector']}"


def lfi_class(pd_value: float, negative_equity: bool) -> dict:
    """Classe di rischio dalla PD calibrata, con l'override del patrimonio netto negativo.
    model = classe assegnata dalla PD; final = classe mostrata; band = fascia 1-5 per colore ed etichetta."""
    n = len(LFI_CLASS_CUTS) + 1
    model = bisect_right(LFI_CLASS_CUTS, pd_value) + 1
    final = n if (OVERRIDE_NEGATIVE_EQUITY and negative_equity) else model
    return dict(final=final, model=model, n=n, overridden=final != model, band=class_band(final, n),
                color=class_color(final, n))


def indicator_class(sub_pct: float) -> dict:
    """Classe di un indicatore (1-5) dal percentile di rischio del suo sottoindice di famiglia nel portafoglio:
    1 [0, 20), 2 [20, 50), 3 [50, 75), 4 [75, 90), 5 [90, 100] (objects.IND_CLASS_CUTS_PCT)."""
    n = len(IND_CLASS_CUTS_PCT) + 1
    c = bisect_right(IND_CLASS_CUTS_PCT, sub_pct) + 1
    return dict(final=c, model=c, n=n, overridden=False, band=class_band(c, n), color=class_color(c, n))


def class_band(c: int, n: int) -> int:
    """Fascia 1-5 della classe c su n classi (solo per l'etichetta del badge). Con 6 classi: 1 EXCELLENT, 2 GOOD,
    3 ADEQUATE (la classe che contiene il default medio di portafoglio), 4 WEAK, 5 e 6 CRITICAL."""
    return max(1, min(5, ceil(c * 5 / n)))


def class_color(c: int, n: int) -> str:
    """Colore della classe c su n classi: 5 classi -> BAND_COLORS, 6 -> LFI_CLASS_COLORS (classe 3 gialla in
    entrambe), altrimenti interpolato sui 5 colori di riferimento."""
    if n == len(BAND_COLORS):
        return BAND_COLORS[c]
    if n == len(LFI_CLASS_COLORS):
        return LFI_CLASS_COLORS[c]
    t = 2.0 if n == 1 else (c - 1) * 4 / (n - 1)
    lo = min(int(t), 3)
    f = t - lo
    a, b = (BAND_COLORS[lo + 1].lstrip("#"), BAND_COLORS[lo + 2].lstrip("#"))
    rgb = [round(int(a[i:i + 2], 16) * (1 - f) + int(b[i:i + 2], 16) * f) for i in (0, 2, 4)]
    return "#{:02X}{:02X}{:02X}".format(*rgb)


def statement_age_months(case: dict) -> int:
    """Mesi tra la chiusura dell'ultimo bilancio (31/12 dell'esercizio) e il mese di scoring."""
    y, m = (int(v) for v in case["scoring_month"].split("-"))
    return (y - case["years"][-1]) * 12 + m - 12
