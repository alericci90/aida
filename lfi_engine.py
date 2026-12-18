# %% lfi_engine
# ============================================================================
#  AIDA · LEASYS FINANCIAL INDEX — LETTURA DELL'OUTPUT DEL MODELLO
# ----------------------------------------------------------------------------
#  Un file per azienda: repository_lfi/<id_pratica>.json (schema "lfi-output/4",
#  voci in italiano, descritto in README.md). Il blocco iniziale (id_bp, codice_fiscale,
#  date, ATECO, bilanci in migliaia di euro) e' l'input della pratica, nella struttura
#  del motore di produzione; seguono dati cliente Leasys e output del modello
#  (risultato_lfi, indicatori), con la scheda del modello e i riferimenti di segmento e
#  di portafoglio. Nel mock-up i file sono prodotti da tools/build_cases.py dal df_out
#  del Run O solocore. Questo e' l'UNICO modulo che legge i json: li traduce nel
#  dizionario interno usato da app.py, functions.py e dall'AI Analyst, che quindi non
#  dipendono dalla forma dei file (EBITDA e debiti bancari totali sono ricalcolati qui
#  dalle voci di bilancio).
#
#  Indicatori: nel json sono "indicatore_1" ... "indicatore_11", ognuno con
#  nome, chiave (variabile del modello), valore, mediana_segmento, sottoindice
#  {pd, pd_media_segmento, percentile_rischio, classe} e storico {anni, valori}.
#  Internamente sono indicizzati per chiave, che richiama i metadati in
#  objects.INDICATORS.
# ============================================================================
MOCKUP_BUILD = "2026-12-18.1745"          # versione del mock-up: deve coincidere con app.py

import json
from bisect import bisect_right
from math import ceil
from pathlib import Path

from i18n import tv
from objects import (BAND_COLORS, IND_CLASS_CUTS_PCT, LFI_CLASS_COLORS, LFI_CLASS_CUTS, LFI_CLASS_CUTS_MODEL,
                     OVERRIDE_NEGATIVE_EQUITY)

REPO = Path(__file__).resolve().parent / "repository_lfi"


SCHEMA_VERSION = "lfi-output/4"

# voce del bilancio nel json (migliaia di euro) -> voce interna (euro); mol e saldo servono solo per l'EBITDA
_BILANCIO = {"ricavi": "revenue", "risultato_ante_imposte": "pre_tax_result", "imposte": "taxes",
             "rimanenze": "inventories", "liquidita": "liquidity", "attivo_breve": "current_assets",
             "attivo": "total_assets", "tfr": "severance_provision", "debiti_breve": "short_term_debt",
             "passivo_breve": "current_liabilities", "patrimonio_netto": "equity", "utile_esercizio": "net_income",
             "oneri_finanziari": "financial_expenses", "debiti_consolidati_banche": "bank_debt_long",
             "debiti_breve_banche": "bank_debt_short", "debiti_consolidati": "long_term_debt", "cash_flow": "cash_flow",
             "utile_corrente_ante_gestione_finanziaria": "ebit", "debiti_breve_fornitori": "trade_payables_short"}
_RAPPORTO = {"cliente_dal": "customer_since", "stato_plafond": "plafond_status", "scadenza_plafond": "plafond_expiry",
             "esposizione_in_essere": "outstanding", "plafond_concesso": "plafond_granted",
             "plafond_in_valutazione": "plafond_under_review", "fascia_scaduto": "past_due_band",
             "canoni_scaduti": "past_due_fees", "oneri_accessori_scaduti": "past_due_extra_fees",
             "perdita_fiscale": "tax_loss", "deposito_cauzionale": "security_deposit",
             "rifiuti_precedenti": "previous_rejections", "garanzie": "guarantees", "piani_di_rientro": "repayment_plans"}
_FLOTTA = {"contratti_attivi": "active_contracts", "veicoli_in_pipeline": "pipeline_vehicles",
           "impegno_mensile": "monthly_commitment", "canone_mensile_attuale": "monthly_current",
           "canone_mensile_nuovo": "monthly_new", "sinistri": "claims", "servizi": "services", "riacquisto": "buyback"}
_MESI = {m: i for i, m in enumerate(["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"], 1)}


def _read_outputs() -> list:
    """I json delle aziende in repository_lfi, ordinati per id_pratica. I json con un altro schema (per esempio il
    vecchio file unico lfi_output.json o i file a schema precedente) sono ignorati. Nessun file valido:
    FileNotFoundError; id_pratica ripetuto: ValueError."""
    docs = []
    for path in sorted(REPO.glob("*.json")):
        with open(path, "r", encoding="utf-8") as f:
            doc = json.load(f)
        if isinstance(doc, dict) and doc.get("metadati", {}).get("schema_version") == SCHEMA_VERSION:
            docs.append(doc)
    for d in docs:      # tagli del json = tagli della dashboard (objects.LFI_CLASS_CUTS_MODEL)
        cuts = d.get("modello", {}).get("tagli_classi_lfi_pd")
        if cuts is not None and [round(x, 12) for x in cuts] != [round(x, 12) for x in LFI_CLASS_CUTS_MODEL]:
            raise ValueError(f"{d['metadati']['id_pratica']}: the LFI class cuts in the json differ from the dashboard "
                             f"scale (objects.LFI_CLASS_CUTS_MODEL)")
    if not docs:
        raise FileNotFoundError(f"no company file with schema {SCHEMA_VERSION!r} in {REPO.name}/")
    ids = [d["metadati"]["id_pratica"] for d in docs]
    if len(set(ids)) != len(ids):
        raise ValueError(f"id_pratica repeated in {REPO.name}/: {sorted({i for i in ids if ids.count(i) > 1})}")
    return sorted(docs, key=lambda d: d["metadati"]["id_pratica"])


def _class(v):
    """Classe del json ("1" ... "5", "6a", "6b"; anche numero) -> classe della dashboard (1-6): 6a e 6b, e una
    eventuale classe 7, confluiscono nella 6. None resta None."""
    if v is None:
        return None
    t = str(v).strip().lower()
    return min(int(t[0]) if t[:1] == "6" else int(t), len(LFI_CLASS_CUTS) + 1)


def _ateco(c: dict):
    """Codice ATECO mostrato: il primo disponibile tra ateco_cerved, ateco, ateco_p, ateco_i, ateco_bo (stesso ordine
    di p0c), con i punti (293209 -> 29.32.09, 7711 -> 77.11, 412 -> 41.2). Nessun codice: None."""
    for k in ("ateco_cerved", "ateco", "ateco_p", "ateco_i", "ateco_bo"):
        v = c.get(k)
        if v not in (None, ""):
            d = str(v).strip()
            return ".".join(d[i:i + 2] for i in range(0, len(d), 2))
    return None


def _scoring_month(data_richiesta: str) -> str:
    """'10-APR-25 11.55.23.829931 AM' -> '2025-04'."""
    d, mon, yy = data_richiesta.split(" ")[0].split("-")
    return f"20{yy}-{_MESI[mon.upper()]:02d}"


def _euro(v):
    """Migliaia di euro -> euro (None resta None)."""
    return None if v is None else round(v * 1000)


def _financials_eur(bilanci: list) -> dict:
    """Voci di bilancio interne (euro) dalle righe di 'bilanci'; EBITDA = MOL + saldo ricavi/oneri diversi (saldo
    mancante = 0) e debiti verso banche = oltre + entro i 12 mesi (n/d solo se mancano entrambi)."""
    fin = {k: [_euro(b[voce]) for b in bilanci] for voce, k in _BILANCIO.items()}
    fin["ebitda"] = [None if b["mol"] is None else _euro(b["mol"] + (b["saldo_ricavi_oneri_diversi"] or 0))
                     for b in bilanci]
    fin["bank_debt"] = [None if a is None and c is None else (a or 0) + (c or 0)
                        for a, c in zip(fin["bank_debt_long"], fin["bank_debt_short"])]
    return fin


def _to_internal(c: dict) -> dict:
    """Json di un'azienda -> dizionario interno della dashboard (indicatori indicizzati per key)."""
    ana, res, pr, rb = c["anagrafica"], c["risultato_lfi"], c["pratica"], c["rapporti_di_bilancio"]
    indicators, indicator_history = {}, {}
    for slot, ind in c["indicatori"].items():
        k, sub = ind["chiave"], ind["sottoindice"]
        indicators[k] = dict(slot=slot.replace("indicatore_", "indicator_"), name=ind["nome"], family_name=ind["famiglia"],
                             shown=ind["mostrato_in_dashboard"], component_show=ind["mostra_componenti"],
                             value=ind["valore"], cluster_median=ind["mediana_segmento"],
                             portfolio_pct=ind["percentile_portafoglio"], sub_pd=sub["pd"],
                             sub_pd_cluster_mean=sub["pd_media_segmento"], sub_pct=sub["percentile_rischio"],
                             sub_class=sub["classe"])
        if ind.get("storico"):
            indicator_history[k] = dict(values=ind["storico"]["valori"])
    h, seg, port, cl = res["storico"], res["segmento"], res["portafoglio"], res["classe"]
    ateco = _ateco(c)
    return dict(
        case_id=c["metadati"]["id_pratica"], note=pr.get("nota", ""), scoring_month=_scoring_month(c["data_richiesta"]),
        customer_type=pr.get("tipo_cliente") or "n/a", name=ana["ragione_sociale"], sector=ana["macro_settore"],
        ateco_2dgt=ateco[:2] if ateco else "n/a", size_class=ana["classe_dimensionale"], cluster=ana["segmento"]["chiave"],
        years=[int(b["data_bilancio"][-4:]) for b in c["bilanci"]], financials_eur=_financials_eur(c["bilanci"]),
        ratio_history={k: rb[k] for k in ("quick_ratio", "ebitda_su_attivo")},
        context_ratios={k: dict(values=v["valori"], status=v["stato"], segment_median=v["mediana_segmento"])
                        for k, v in rb["indici_contesto"].items()},
        lfi=dict(pd=res["pd"], pd_low=res["banda_pd_90"]["min"], pd_high=res["banda_pd_90"]["max"],
                 cluster_pd_mean=seg["pd_media"], cluster_pd_median=seg["pd_mediana"],
                 pd_pct_cluster=seg["percentile_pd"], pd_pct_portfolio=port["percentile_pd"],
                 n_missing_core=res["indicatori_mancanti"], negative_equity=res["patrimonio_netto_negativo"],
                 lfi_class=dict(from_pd=_class(cl["da_pd"]), final=_class(cl["finale"]), n_classes=len(LFI_CLASS_CUTS) + 1,
                                override="negative_equity" if cl["override"] else None)),
        lfi_history=dict(years=h["anni"], pd=h["pd"], negative_equity=h["patrimonio_netto_negativo"]),
        indicators=indicators, indicator_history=indicator_history,
        customer=dict(company={"name": ana["ragione_sociale"], "tax_code": c["codice_fiscale"],
                               "id_bp": None if c["id_bp"] is None else str(c["id_bp"]), "ateco": ateco,
                               "cluster": ana["segmento"]["etichetta"]},
                      relationship={_RAPPORTO[k]: v for k, v in c["rapporto_leasys"].items()},
                      fleet={_FLOTTA[k]: v for k, v in c["flotta"].items()}),
    )


def load_cases() -> dict:
    """Tutte le aziende del repository, per case_id, nel formato interno della dashboard."""
    return {c["metadati"]["id_pratica"]: _to_internal(c) for c in _read_outputs()}


def load_customer(case: dict) -> dict:
    """Dati cliente: chiavi di objects.CUSTOMER_FIELDS (valori grezzi) piu' monthly_current / monthly_new (euro),
    dalle sezioni company / relationship / fleet del json dell'azienda. Nessun dato: {}."""
    j = case.get("customer") or {}
    return {k: v for group in ("company", "relationship", "fleet") for k, v in j.get(group, {}).items()}


def case_label(case: dict) -> str:
    """Etichetta del caso nel menu: non contiene ne' la PD ne' la classe."""
    return f"{case.get('name', case['case_id'])}  ·  {tv(case['sector'])}"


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
