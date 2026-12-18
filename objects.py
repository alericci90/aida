# %% objects
# ============================================================================
#  AIDA · LEASYS FINANCIAL INDEX — METADATI DEL MODELLO (nessuna logica)
# ----------------------------------------------------------------------------
#  Unica fonte per: scala delle classi, aree, indicatori del nucleo, scheda del
#  modello. La dashboard (app.py) e il prompt dell'AI Analyst
#  (funzione_ai_azure_eng.py) leggono da qui: cambiando una definizione in
#  questo file cambiano insieme la pagina e cio' che viene detto all'LLM.
# ============================================================================

# ---------------------------------------------------------------------------
# SCALA DELLE CLASSI DI RISCHIO
# ---------------------------------------------------------------------------
# Tagli ufficiali del modello (forniti dall'utente il 18/12/2026, Run O del 14/12/2026): 6 soglie sulla PD calibrata
# (pd_cal) -> 7 classi del modello, 1-5, 6a, 6b. Ogni valore e' l'estremo superiore della classe (PD < soglia).
# Nella dashboard 6a e 6b CONFLUISCONO nella classe 6: le classi mostrate sono 6 e i tagli della dashboard sono i
# primi 5 (LFI_CLASS_CUTS). Il numero di classi mostrate e' len(LFI_CLASS_CUTS) + 1.
MOCKUP_BUILD = "2026-12-18.1745"          # versione del mock-up: deve coincidere con app.py

LFI_CLASS_CUTS_MODEL = [0.005418700438648956, 0.015403749052786988, 0.028615732127552924, 0.05183087153966093,
                        0.0865149966552906, 0.1404307639020278]
LFI_CLASS_LABELS_MODEL = {1: "1", 2: "2", 3: "3", 4: "4", 5: "5", 6: "6a", 7: "6b"}   # classe del modello -> etichetta
LFI_CLASS_CUTS = LFI_CLASS_CUTS_MODEL[:5]                                     # 6a + 6b = classe 6
LFI_CLASSES_PROVISIONAL = False     # True mostra in pagina l'avviso "scala provvisoria"

# Override: patrimonio netto negativo -> classe peggiore, qualunque sia la PD.
OVERRIDE_NEGATIVE_EQUITY = True

# Colori di riferimento (il colore di ogni classe e' interpolato su questa scala) ed etichette di fascia.
BAND_COLORS = {1: "#16976A", 2: "#67B35A", 3: "#E9B820", 4: "#EE6B2C", 5: "#9E1B14"}     # classe 3 = giallo
# Colori delle 6 classi dell'LFI (1 verde -> 3 giallo -> 6 rosso scuro)
LFI_CLASS_COLORS = {1: "#16976A", 2: "#67B35A", 3: "#E9B820", 4: "#EE8A2C", 5: "#E0532A", 6: "#9E1B14"}

# Classi degli INDICATORI (5 classi, 1 = lowest risk): percentile di rischio del sottoindice di famiglia nel
# portafoglio. Classe 1 [0, 20), 2 [20, 50), 3 [50, 75), 4 [75, 90), 5 [90, 100].
IND_CLASS_CUTS_PCT = [20, 50, 75, 90]
BAND_LABELS = {1: "EXCELLENT", 2: "GOOD", 3: "ADEQUATE", 4: "WEAK", 5: "CRITICAL"}
BAND_DESCRIPTIONS = {
    1: "Default risk well below the portfolio average.",
    2: "Default risk below the portfolio average.",
    3: "Default risk in line with the portfolio average.",
    4: "Default risk above the portfolio average.",
    5: "Default risk well above the portfolio average.",
}
BAND_LABELS_IT = {1: "OTTIMO", 2: "BUONO", 3: "ADEGUATO", 4: "DEBOLE", 5: "CRITICO"}
BAND_DESCRIPTIONS_IT = {
    1: "Rischio di default ben inferiore alla media del portafoglio.",
    2: "Rischio di default inferiore alla media del portafoglio.",
    3: "Rischio di default in linea con la media del portafoglio.",
    4: "Rischio di default superiore alla media del portafoglio.",
    5: "Rischio di default ben superiore alla media del portafoglio.",
}

# ---------------------------------------------------------------------------
# SEGMENTI (cluster del modello)
# ---------------------------------------------------------------------------
CLUSTER_LABELS = {
    "industria_lower": "Agriculture, Industry & Manufacturing · revenue below EUR 5M",
    "industria_higher": "Agriculture, Industry & Manufacturing · revenue above EUR 5M",
    "costruzioni": "Construction & Real Estate",
    "commercio_lower": "Trade, Tourism & Consumer Services · revenue below EUR 5M",
    "commercio_higher": "Trade, Tourism & Consumer Services · revenue above EUR 5M",
    "finance": "ICT, Finance, Insurance & Professional Services",
    "socioculturali": "Social, Cultural & Recreational Services",
    "rac": "Rental & Transport",
}
CLUSTER_LABELS_IT = {
    "industria_lower": "Agricoltura, industria e manifattura · ricavi fino a 5 mln di euro",
    "industria_higher": "Agricoltura, industria e manifattura · ricavi oltre 5 mln di euro",
    "costruzioni": "Costruzioni e immobiliare",
    "commercio_lower": "Commercio, turismo e servizi al consumo · ricavi fino a 5 mln di euro",
    "commercio_higher": "Commercio, turismo e servizi al consumo · ricavi oltre 5 mln di euro",
    "finance": "ICT, finanza, assicurazioni e servizi professionali",
    "socioculturali": "Servizi sociali, culturali e ricreativi",
    "rac": "Noleggio e trasporti",
}

# ---------------------------------------------------------------------------
# AREE (sottoscore del nucleo): ordine di presentazione
# ---------------------------------------------------------------------------
AREAS = {
    "liquidity": "Liquidity",
    "anagrafica": "Company age",
    "structure": "Workforce structure",
    "efficiency": "Efficiency",
    "dynamics": "Revenue stability",
    "earnings_quality": "Earnings quality",
    "leverage": "Short-term leverage",
    "growth": "Asset growth",
    "profitability": "Profitability trend",
}
AREAS_IT = {
    "liquidity": "Liquidità", "anagrafica": "Età dell'azienda", "structure": "Struttura del personale",
    "efficiency": "Efficienza", "dynamics": "Stabilità dei ricavi", "earnings_quality": "Qualità degli utili",
    "leverage": "Leva a breve", "growth": "Crescita dell'attivo", "profitability": "Andamento della redditività",
}

# ---------------------------------------------------------------------------
# GLI 11 INDICATORI DEL NUCLEO (Run O solocore)
# ---------------------------------------------------------------------------
# trend_good: verso favorevole dell'indicatore nel grafico a 3 esercizi ("up" / "down"), coerente con direction
# family    : famiglia del modello (una per indicatore: e' la chiave del sottoindice di famiglia)
# direction : "risk" = valori alti aumentano il rischio; "protective" = lo riducono
#             (verso con cui l'indicatore entra nel modello; "from data" dove non era imposto)
# fmt       : come si mostra il valore -> "ratio" | "pct" | "pct_signed" | "ratio_signed" | "years"
# history   : (chiave di case["indicator_history"], etichetta (None = label), formato) oppure None.
#             Il grafico mostra l'INDICATORE STESSO sui tre bilanci, con la mediana del segmento dell'indicatore.
INDICATORS = {
    "liquidita_su_attivo": dict(
        trend_good='up', family="liquidity", family_label="Liquidity",
        label="Cash buffer", area="liquidity", direction="protective", fmt="pct",
        formula="Liquidity / Total assets",
        reading="Share of assets held in cash and liquid financial assets: the buffer available to meet payments.",
        history=("liquidita_su_attivo", None, "pct")),
    "quick_ratio_aumento_estremo": dict(
        trend_good='down', family="dyn_liquidity", family_label="Liquidity dynamics",
        label="Sharp rise in quick ratio", area="liquidity", direction="risk", fmt="ratio",
        formula="max(Quick ratio(t) − Quick ratio(t−1), 0)  ·  Quick ratio = (Current assets − Inventories) / Current liabilities",
        reading="Size of the one-year jump in the quick ratio (0 if it fell). In the portfolio the one-year change in "
                "the quick ratio has a U-shaped relation with default: an abrupt jump goes with higher risk, like an "
                "abrupt fall.",
        history=("quick_ratio_aumento_estremo", None, "ratio")),
    "eta_azienda": dict(
        trend_good=None, family="anagrafica", family_label="Company age",
        label="Company age", area="anagrafica", direction="protective", fmt="years",
        formula="Years since the start of activity, at the application date",
        reading="In the portfolio, younger companies default more often.",
        history=None),
    "tfr_su_attivo": dict(
        trend_good='up', family="structure", family_label="Structure",
        label="Severance provision on assets", area="structure", direction="protective (from data)", fmt="pct",
        formula="Employee severance provision (TFR) / Total assets",
        reading="A proxy of a stable, structured workforce: companies with a sizeable provision built up over the "
                "years default less often.",
        history=("tfr_su_attivo", None, "pct")),
    "asset_turnover": dict(
        trend_good='up', family="efficiency", family_label="Efficiency",
        label="Asset turnover", area="efficiency", direction="protective", fmt="ratio",
        formula="Revenue / Total assets",
        reading="Revenue generated per euro of assets.",
        history=("asset_turnover", None, "ratio")),
    "d_asset_turnover_2y": dict(
        trend_good='up', family="dyn_efficiency", family_label="Efficiency dynamics",
        label="Asset turnover change (2Y)", area="efficiency", direction="protective", fmt="ratio_signed",
        formula="Asset turnover(t) − Asset turnover(t−2)",
        reading="Whether assets are producing more or less revenue than two years earlier.",
        history=("d_asset_turnover_2y", None, "ratio")),
    "vol_ricavi_3y": dict(
        trend_good='down', family="dynamics", family_label="Revenue dynamics",
        label="Revenue volatility (3Y)", area="dynamics", direction="risk", fmt="ratio",
        formula="Standard deviation / |mean| of revenue over the last three fiscal years",
        reading="How unstable revenue has been, in either direction: strong swings go with higher risk.",
        history=("vol_ricavi_3y", None, "ratio")),
    "imposte_su_utile_ante": dict(
        trend_good='up', family="earnings_quality", family_label="Earnings quality",
        label="Effective tax rate", area="earnings_quality", direction="protective (from data)", fmt="pct",
        formula="Taxes / Pre-tax result  (only if the pre-tax result is positive; capped at 150%)",
        reading="In the portfolio a higher effective tax rate goes with lower risk. Not available when the "
                "pre-tax result is zero or negative: in that case the model uses the risk level observed for "
                "companies without a positive pre-tax result.",
        history=("imposte_su_utile_ante", None, "pct")),
    "clca": dict(
        trend_good='down', family="leverage", family_label="Leverage",
        label="Short-term debt on assets", area="leverage", direction="risk", fmt="pct",
        formula="Debts due within 12 months / Total assets",
        reading="Weight of the debts to be repaid within the year on total assets.",
        history=("clca", None, "pct")),
    "cagr_attivo_1y": dict(
        trend_good='down', family="dyn_growth", family_label="Growth dynamics",
        label="Asset growth (1Y)", area="growth", direction="risk (from data)", fmt="pct_signed",
        formula="Total assets(t) / Total assets(t−1) − 1",
        reading="Very fast balance-sheet growth in one year goes with higher risk (expansion ahead of the company's "
                "financial capacity).",
        history=("cagr_attivo_1y", None, "pct")),
    "d_ebitda_su_attivo_2y": dict(
        trend_good='up', family="dyn_profitability", family_label="Profitability dynamics",
        label="EBITDA on assets change (2Y)", area="profitability", direction="protective", fmt="ratio_signed",
        formula="EBITDA / Total assets(t) − EBITDA / Total assets(t−2)  ·  EBITDA = gross operating margin + other income/charges",
        reading="Whether gross operating profitability has improved or worsened over two years.",
        history=("d_ebitda_su_attivo_2y", None, "ratio")),
}

# ---------------------------------------------------------------------------
# VOCI DI BILANCIO MOSTRATE (chiave in case["financials_eur"] -> etichetta)
# ---------------------------------------------------------------------------
FINANCIAL_ITEMS = [
    ("Income statement", [
        ("revenue", "Revenue"), ("ebitda", "EBITDA"), ("ebit", "EBIT"),
        ("financial_expenses", "Financial expenses"), ("pre_tax_result", "Pre-tax result"),
        ("taxes", "Taxes"), ("net_income", "Net income"), ("cash_flow", "Cash flow")]),
    ("Assets", [
        ("total_assets", "Total assets"), ("current_assets", "Current assets"),
        ("inventories", "Inventories"), ("liquidity", "Liquidity")]),
    ("Equity and liabilities", [
        ("equity", "Equity"), ("severance_provision", "Severance provision (TFR)"),
        ("long_term_debt", "Debts due beyond 12 months"), ("bank_debt_long", "  of which bank debt (beyond 12 months)"),
        ("short_term_debt", "Debts due within 12 months"), ("bank_debt_short", "  of which bank debt (within 12 months)"),
        ("current_liabilities", "Current liabilities")]),
]

# ---------------------------------------------------------------------------
# SCHEDA DEL MODELLO (numeri dal log del Run O solocore, rilancio del 14/12/2026)
# ---------------------------------------------------------------------------
MODEL_INFO = {
    "name": "Leasys Financial Index (LFI)",
    "version": "Run O · fixed core",
    "target": "Default on Leasys within 12 months of the application (more than 90 days past due)",
    "sample": "58,873 applications from 40,851 companies, April 2022 – November 2025",
    "structure": "Logistic model on 11 indicators shared by all companies; level and slope specific to each of the "
                 "8 sector / size segments",
    "calibration": "Hierarchical Bayesian calibration on observed 12-month defaults, with a 90% credible band",
    "gini_test": "53.59%",          # Gini test osservate, media sui 12 fold (log del Run O del 14/12/2026)
    "gini_test_activated": "53.71%",
    "gini_train": "56.07%",
    "validation": "3 × 4-fold cross-validation by company",
}

# ---------------------------------------------------------------------------
# INDICATORI MOSTRATI IN "INDICATOR RESULTS" E NEL RADAR
# ---------------------------------------------------------------------------
# L'eta' dell'azienda non e' un indicatore di bilancio: resta nel modello e nello SHAP, non in queste sezioni.
DISPLAY_INDICATORS = [k for k in INDICATORS if k != "eta_azienda"]

# Voci dell'ultimo bilancio mostrate nelle card "Financial Statement Indicators" (chiave -> etichetta)
FINANCIAL_CARDS = [
    ("equity", "Net Worth"), ("total_assets", "Total Assets"), ("current_assets", "Current Assets"),
    ("inventories", "Inventories"), ("liquidity", "Liquidity"), ("current_liabilities", "Current Liabilities"),
    ("short_term_debt", "Debts Due Within 12 Months"), ("severance_provision", "Severance Provision (TFR)"),
    ("revenue", "Revenues"), ("ebitda", "EBITDA"), ("pre_tax_result", "Pre-tax Result"), ("taxes", "Taxes"),
    # voci di contesto (27/11/2026): non entrano nel modello LFI
    ("net_income", "Net Income"), ("financial_expenses", "Financial Expenses"),
    ("bank_debt", "Bank Debt"),                                  # debiti verso banche entro + oltre 12 mesi
    ("long_term_debt", "Debts Due Beyond 12 Months"), ("cash_flow", "Cash Flow"),
]

# ---------------------------------------------------------------------------
# INDICI DI CONTESTO: NON ENTRANO NEL MODELLO LFI (blocco "Other financial ratios" in Financial Statement Indicators)
# ---------------------------------------------------------------------------
# Nomi e formule di ratios.py; valori dalle colonne <chiave>_lastbil, _lastbil-1, _lastbil-2 del parquet.
# fmt: pct (percentuale) | multiple (x). trend_good: verso favorevole nella lettura di bilancio.
# Niente classe di rischio 1-5: quelle classi vengono dai sotto-indici del modello, che qui non esistono.
CONTEXT_RATIOS = {
    "equity_ratio": dict(label="Equity ratio", family="Leverage", fmt="pct", trend_good="up",
                         formula="Equity / Total assets"),
    "current_ratio": dict(label="Current ratio", family="Liquidity", fmt="multiple", trend_good="up",
                          formula="Current assets / Current liabilities"),
    "nfp_su_ebit": dict(label="Net financial position / EBIT", family="Debt sustainability", fmt="multiple",
                        trend_good="down",
                        formula="(Bank debt beyond 12 months + Bank debt within 12 months − Liquidity) / EBIT"
                                "  ·  only if EBIT > 0  ·  negative = net cash (liquidity above bank debt)"
                                "  ·  EBIT = operating result before financial items"),
    "net_cash_su_ricavi": dict(label="Net cash / Revenue", family="Leverage", fmt="pct_signed", trend_good="up",
                               formula="(Liquidity − Bank debt beyond 12 months − Bank debt within 12 months) / Revenue"
                                       "  ·  positive = net cash, negative = net debt"),
    "interest_coverage": dict(label="Interest coverage", family="Debt sustainability", fmt="multiple",
                              trend_good="up", formula="EBITDA / Financial expenses"),
    "roa": dict(label="Return on assets (ROA)", family="Profitability", fmt="pct", trend_good="up",
                formula="EBIT / Total assets  ·  EBIT = operating result before financial items"),
    "ebitda_margin": dict(label="EBITDA margin", family="Profitability", fmt="pct", trend_good="up",
                          formula="EBITDA / Revenue  ·  EBITDA = gross operating margin + other income/charges"),
}
# Indici senza colonna <indice>_lastbil nel parquet: calcolati da build_cases.py dalle voci (stesse formule, importi
# in migliaia: nei rapporti le unita' si elidono).
CONTEXT_RATIOS_COMPUTED = ("nfp_su_ebit", "net_cash_su_ricavi")
# SCOMPOSIZIONE DEL NUMERATORE DI UN INDICATORE DEL MODELLO (solo lettura, il modello usa il totale)
# Calcolata dalla dashboard sulle voci di financial_statements.items_eur: il json degli indicatori resta uguale per tutti.
# total = voce del numeratore; parts = "di cui" (etichetta, voce); il residuo e' "Other"; denominator = voce del denominatore.
# detail_missing: voce di dettaglio a 0 con totale > 0 = dettaglio non compilato (stessa regola di _fornitori in ratios.py).
INDICATOR_BREAKDOWN = {
    "clca": dict(total="short_term_debt", denominator="total_assets", other_label="Other",
                 parts=[("Banks", "bank_debt_short"), ("Suppliers", "trade_payables_short")],
                 detail_missing="trade_payables_short"),
}

# COMPONENTI DI OGNI INDICATORE DEL MODELLO: pastiglia "Components" nella riga di Indicator Results, uguale per tutti.
# Calcolate dalla dashboard su financial_statements (items_eur e ratios): il json degli indicatori non cambia.
# (etichetta, sorgente, formato, esercizi) - sorgente: "item:<voce>" | "ratio:<indice>" | "calc:<voce>/<voce>";
# formato: eur | pct | ratio2 | ratio3; esercizi: posizioni tra i tre bilanci (0 = t-2, 1 = t-1, 2 = t).
INDICATOR_COMPONENTS = {
    "liquidita_su_attivo": [("Liquidity", "item:liquidity", "eur", [2]), ("Total assets", "item:total_assets", "eur", [2])],
    "quick_ratio_aumento_estremo": [("Quick ratio", "ratio:quick_ratio", "ratio2", [1, 2])],
    "tfr_su_attivo": [("Severance provision", "item:severance_provision", "eur", [2]),
                      ("Total assets", "item:total_assets", "eur", [2])],
    "asset_turnover": [("Revenue", "item:revenue", "eur", [2]), ("Total assets", "item:total_assets", "eur", [2])],
    "d_asset_turnover_2y": [("Total assets", "item:total_assets", "eur", [0, 2])],
    "vol_ricavi_3y": [("Revenue", "item:revenue", "eur", [0, 1, 2])],
    "imposte_su_utile_ante": [("Taxes", "item:taxes", "eur", [2]), ("Pre-tax result", "item:pre_tax_result", "eur", [2])],
    "clca": [("Debts due within 12 months", "item:short_term_debt", "eur", [2]),      # + "di cui" da INDICATOR_BREAKDOWN
             ("Total assets", "item:total_assets", "eur", [2])],
    "cagr_attivo_1y": [("Total assets", "item:total_assets", "eur", [0, 1, 2])],
    "d_ebitda_su_attivo_2y": [("EBITDA / Total assets", "ratio:ebitda_su_attivo", "pct", [0, 2])],
}
# Indicatori con la pastiglia "Components" spenta: nei json delle aziende hanno component_show = false (chiave presente
# per tutti gli indicatori). Per riaccenderla: togliere la chiave da qui e rigenerare il json, o mettere true nel json.
COMPONENT_HIDDEN = ["quick_ratio_aumento_estremo", "d_ebitda_su_attivo_2y", "eta_azienda"]

# Stato di ciascun valore nel json di ogni azienda (financial_statements.context_ratios.<chiave>.status)
CONTEXT_STATUS_TEXT = {"ebit_not_positive": "n.s. (EBIT ≤ 0)", "net_cash": "Net cash",   # "net_cash" ora e' un numero: testo solo di riserva
                       "no_financial_charges": "No financial charges",
                       "not_available": "n/a"}

# Card "Customer Data": tre gruppi, in quest'ordine. (gruppo, chiave nelle sezioni company / relationship / fleet del json di ogni azienda, etichetta, formato)
# formato: eur | int | date | text. Nel mock-up i valori sono simulati da tools/build_cases.py.
CUSTOMER_FIELDS = [
    ("Company details", "name", "Company name", "text"),
    ("Company details", "tax_code", "Tax code", "text"),
    ("Company details", "id_bp", "Business partner ID (id_bp)", "text"),
    ("Company details", "ateco", "ATECO code", "text"),
    ("Company details", "cluster", "Assigned cluster", "text"),
    ("Relationship with Leasys", "customer_since", "Customer since", "date"),
    ("Relationship with Leasys", "plafond_status", "Credit line (plafond) status", "text"),
    ("Relationship with Leasys", "plafond_expiry", "Last plafond expiry", "date"),
    ("Relationship with Leasys", "outstanding", "Outstanding", "eur"),
    ("Relationship with Leasys", "plafond_granted", "Last plafond granted", "eur"),
    ("Relationship with Leasys", "plafond_under_review", "Plafond under review", "eur"),
    ("Relationship with Leasys", "past_due_band", "Past-due band", "text"),
    ("Relationship with Leasys", "past_due_fees", "Past-due rental fees", "eur"),
    ("Relationship with Leasys", "past_due_extra_fees", "Past-due extra fees", "eur"),
    ("Relationship with Leasys", "tax_loss", "Written-off amount (tax loss)", "eur"),
    ("Relationship with Leasys", "security_deposit", "Security deposit held by Leasys", "eur"),
    ("Relationship with Leasys", "previous_rejections", "Previous rejections", "text"),
    ("Relationship with Leasys", "guarantees", "Sureties and guarantors on previous applications", "text"),
    ("Relationship with Leasys", "repayment_plans", "Repayment plans", "text"),
    ("Leasys fleet", "active_contracts", "Active contracts (vehicles in fleet)", "int"),
    ("Leasys fleet", "pipeline_vehicles", "Pipeline: vehicles approved, not yet delivered", "int"),
    ("Leasys fleet", "monthly_commitment", "Monthly commitment: current + new request", "text"),
    ("Leasys fleet", "claims", "Previous claims or total losses", "text"),
    ("Leasys fleet", "services", "Vehicles with fire & theft / road tax or other services", "text"),
    ("Leasys fleet", "buyback", "Vehicles with Stellantis buy-back", "text"),
]


# ---------------------------------------------------------------------------
# VERSIONI ITALIANE (selettore di lingua, i18n.py)
# ---------------------------------------------------------------------------
# Indicatori: label_it, family_label_it, formula_it, reading_it, direction_it
_INDICATORS_IT = {
    "liquidita_su_attivo": dict(label_it='Cuscinetto di liquidità', family_label_it='Liquidità',
                formula_it='Liquidità / Totale attivo',
                reading_it="Quota dell'attivo detenuta in cassa e in attività finanziarie liquide: il cuscinetto disponibile per far fronte ai pagamenti.",
                direction_it='protettivo'),
    "quick_ratio_aumento_estremo": dict(label_it='Aumento brusco del quick ratio', family_label_it='Dinamica della liquidità',
                formula_it='max(Quick ratio(t) − Quick ratio(t−1), 0)  ·  Quick ratio = (Attivo a breve − Rimanenze) / Passivo a breve',
                reading_it='Ampiezza del salto annuo del quick ratio (0 se è sceso). Nel portafoglio la variazione annua del quick ratio ha una relazione a U con il default: un salto brusco si accompagna a un rischio più alto, come un calo brusco.',
                direction_it='rischioso'),
    "eta_azienda": dict(label_it="Età dell'azienda", family_label_it="Età dell'azienda",
                formula_it="Anni dall'inizio dell'attività alla data della richiesta",
                reading_it='Nel portafoglio le aziende più giovani vanno in default più spesso.',
                direction_it='protettivo'),
    "tfr_su_attivo": dict(label_it='Fondo TFR su attivo', family_label_it='Struttura',
                formula_it='Fondo trattamento di fine rapporto (TFR) / Totale attivo',
                reading_it='Approssima una forza lavoro stabile e strutturata: le aziende con un fondo consistente, accumulato negli anni, vanno in default meno spesso.',
                direction_it='protettivo (dai dati)'),
    "asset_turnover": dict(label_it="Rotazione dell'attivo", family_label_it='Efficienza',
                formula_it='Ricavi / Totale attivo',
                reading_it='Ricavi generati per ogni euro di attivo.',
                direction_it='protettivo'),
    "d_asset_turnover_2y": dict(label_it="Variazione della rotazione dell'attivo (2 anni)", family_label_it="Dinamica dell'efficienza",
                formula_it="Rotazione dell'attivo(t) − Rotazione dell'attivo(t−2)",
                reading_it="Indica se l'attivo produce più o meno ricavi rispetto a due anni prima.",
                direction_it='protettivo'),
    "vol_ricavi_3y": dict(label_it='Volatilità dei ricavi (3 anni)', family_label_it='Dinamica dei ricavi',
                formula_it='Deviazione standard / |media| dei ricavi degli ultimi tre esercizi',
                reading_it="Quanto sono stati instabili i ricavi, in un senso o nell'altro: forti oscillazioni si accompagnano a un rischio più alto.",
                direction_it='rischioso'),
    "imposte_su_utile_ante": dict(label_it='Aliquota fiscale effettiva', family_label_it='Qualità degli utili',
                formula_it='Imposte / Risultato ante imposte  (solo se il risultato ante imposte è positivo; tetto al 150%)',
                reading_it="Nel portafoglio un'aliquota effettiva più alta si accompagna a un rischio più basso. Non disponibile quando il risultato ante imposte è nullo o negativo: in quel caso il modello usa il livello di rischio osservato per le aziende senza un risultato ante imposte positivo.",
                direction_it='protettivo (dai dati)'),
    "clca": dict(label_it='Debiti a breve su attivo', family_label_it='Leva finanziaria',
                formula_it='Debiti entro 12 mesi / Totale attivo',
                reading_it="Peso dei debiti da rimborsare entro l'anno sul totale attivo.",
                direction_it='rischioso'),
    "cagr_attivo_1y": dict(label_it="Crescita dell'attivo (1 anno)", family_label_it='Dinamica della crescita',
                formula_it='Totale attivo(t) / Totale attivo(t−1) − 1',
                reading_it="Una crescita molto rapida dello stato patrimoniale in un anno si accompagna a un rischio più alto (espansione oltre la capacità finanziaria dell'azienda).",
                direction_it='rischioso (dai dati)'),
    "d_ebitda_su_attivo_2y": dict(label_it='Variazione EBITDA su attivo (2 anni)', family_label_it='Dinamica della redditività',
                formula_it='EBITDA / Totale attivo(t) − EBITDA / Totale attivo(t−2)  ·  EBITDA = margine operativo lordo + saldo ricavi/oneri diversi',
                reading_it='Indica se la redditività operativa lorda è migliorata o peggiorata in due anni.',
                direction_it='protettivo'),
}
for _k, _v in _INDICATORS_IT.items():
    INDICATORS[_k].update(_v)

_CONTEXT_RATIOS_IT = {
    "equity_ratio": dict(label_it="Equity ratio", formula_it="Patrimonio netto / Totale attivo"),
    "current_ratio": dict(label_it="Current ratio", formula_it="Attivo a breve / Passivo a breve"),
    "nfp_su_ebit": dict(label_it="Posizione finanziaria netta / EBIT",
                        formula_it="(Debiti bancari oltre 12 mesi + Debiti bancari entro 12 mesi − Liquidità) / EBIT"
                                   "  ·  solo se EBIT > 0  ·  negativo = cassa netta (liquidità superiore ai debiti "
                                   "bancari)  ·  EBIT = risultato operativo prima della gestione finanziaria"),
    "net_cash_su_ricavi": dict(label_it="Cassa netta / Ricavi",
                               formula_it="(Liquidità − Debiti bancari oltre 12 mesi − Debiti bancari entro 12 mesi) / "
                                          "Ricavi  ·  positivo = cassa netta, negativo = debito netto"),
    "interest_coverage": dict(label_it="Copertura degli oneri finanziari", formula_it="EBITDA / Oneri finanziari"),
    "roa": dict(label_it="Redditività dell'attivo (ROA)",
                formula_it="EBIT / Totale attivo  ·  EBIT = risultato operativo prima della gestione finanziaria"),
    "ebitda_margin": dict(label_it="Margine EBITDA",
                          formula_it="EBITDA / Ricavi  ·  EBITDA = margine operativo lordo + saldo ricavi/oneri diversi"),
}
for _k, _v in _CONTEXT_RATIOS_IT.items():
    CONTEXT_RATIOS[_k].update(_v)

MODEL_INFO_IT = {
    "target": "Default verso Leasys entro 12 mesi dalla richiesta (oltre 90 giorni di scaduto)",
    "sample": "58.873 richieste di 40.851 aziende, aprile 2022 – novembre 2025",
}

# Etichette e valori dei dati scritti in inglese -> italiano (i18n.tv). Comprende settori, classi dimensionali, tipo
# cliente, nomi e famiglie degli indicatori, voci di bilancio, componenti, campi cliente, stati degli indici di contesto.
VALUES_IT = {
    # settori, dimensione, tipo cliente
    "Agriculture, Industry & Manufacturing": "Agricoltura, industria e manifattura",
    "Construction & Real Estate": "Costruzioni e immobiliare",
    "Trade, Tourism & Consumer Services": "Commercio, turismo e servizi al consumo",
    "ICT, Finance, Insurance & Professional Services": "ICT, finanza, assicurazioni e servizi professionali",
    "Social, Cultural & Recreational Services": "Servizi sociali, culturali e ricreativi",
    "Rental & Transport": "Noleggio e trasporti",
    "Revenue above EUR 5M": "Ricavi oltre 5 mln di euro", "Revenue below EUR 5M": "Ricavi fino a 5 mln di euro",
    "Active customer": "Cliente attivo", "New customer": "Nuovo cliente", "Returning customer": "Cliente di ritorno",
    "n/a": "n.d.",
    # voci di bilancio (card, tabelle, PDF) e componenti degli indicatori
    "Income statement": "Conto economico", "Assets": "Attivo", "Equity and liabilities": "Patrimonio netto e passivo",
    "Revenue": "Ricavi", "Revenues": "Ricavi", "EBITDA": "EBITDA", "EBIT": "EBIT",
    "Financial expenses": "Oneri finanziari", "Financial Expenses": "Oneri finanziari",
    "Pre-tax result": "Risultato ante imposte", "Pre-tax Result": "Risultato ante imposte",
    "Taxes": "Imposte", "Net income": "Utile netto", "Net Income": "Utile netto",
    "Cash flow": "Cash flow", "Cash Flow": "Cash flow",
    "Total assets": "Totale attivo", "Total Assets": "Totale attivo",
    "Current assets": "Attivo a breve", "Current Assets": "Attivo a breve",
    "Inventories": "Rimanenze", "Liquidity": "Liquidità", "Equity": "Patrimonio netto", "Net Worth": "Patrimonio netto",
    "Severance provision (TFR)": "Fondo TFR", "Severance Provision (TFR)": "Fondo TFR",
    "Severance provision": "Fondo TFR",
    "Debts due beyond 12 months": "Debiti oltre 12 mesi", "Debts Due Beyond 12 Months": "Debiti oltre 12 mesi",
    "of which bank debt (beyond 12 months)": "di cui verso banche (oltre 12 mesi)",
    "Debts due within 12 months": "Debiti entro 12 mesi", "Debts Due Within 12 Months": "Debiti entro 12 mesi",
    "of which bank debt (within 12 months)": "di cui verso banche (entro 12 mesi)",
    "Current liabilities": "Passivo a breve", "Current Liabilities": "Passivo a breve",
    "Bank Debt": "Debiti verso banche", "Bank debt (within and beyond 12 months)": "Debiti verso banche (entro e oltre 12 mesi)",
    "Quick ratio": "Quick ratio", "EBITDA / Total assets": "EBITDA / Totale attivo",
    "Banks": "Banche", "Suppliers": "Fornitori", "Other": "Altro",
    # campi cliente
    "Company details": "Anagrafica", "Relationship with Leasys": "Rapporto con Leasys", "Leasys fleet": "Flotta Leasys",
    "Company name": "Ragione sociale", "Tax code": "Codice fiscale",
    "Business partner ID (id_bp)": "ID business partner (id_bp)", "ATECO code": "Codice ATECO",
    "Assigned cluster": "Segmento assegnato", "Customer since": "Cliente dal",
    "Credit line (plafond) status": "Stato del plafond", "Last plafond expiry": "Scadenza dell'ultimo plafond",
    "Outstanding": "Esposizione in essere", "Last plafond granted": "Ultimo plafond concesso",
    "Plafond under review": "Plafond in valutazione", "Past-due band": "Fascia di scaduto",
    "Past-due rental fees": "Canoni scaduti", "Past-due extra fees": "Oneri accessori scaduti",
    "Written-off amount (tax loss)": "Importo stralciato (perdita fiscale)",
    "Security deposit held by Leasys": "Deposito cauzionale presso Leasys",
    "Previous rejections": "Rifiuti precedenti",
    "Sureties and guarantors on previous applications": "Fideiussioni e garanti su richieste precedenti",
    "Repayment plans": "Piani di rientro", "Active contracts (vehicles in fleet)": "Contratti attivi (veicoli in flotta)",
    "Pipeline: vehicles approved, not yet delivered": "Pipeline: veicoli approvati, non ancora consegnati",
    "Monthly commitment: current + new request": "Impegno mensile: attuale + nuova richiesta",
    "Previous claims or total losses": "Sinistri o perdite totali precedenti",
    "Vehicles with fire & theft / road tax or other services": "Veicoli con incendio e furto / bollo o altri servizi",
    "Vehicles with Stellantis buy-back": "Veicoli con riacquisto Stellantis",
    # stati degli indici di contesto
    "No financial charges": "Nessun onere finanziario", "Net cash": "Cassa netta",
}
for _k, _m in INDICATORS.items():                       # nomi e famiglie degli indicatori (anche come scritti nei json)
    VALUES_IT[_m["label"]] = _m["label_it"]
    VALUES_IT[_m["family_label"]] = _m["family_label_it"]
for _k, _m in CONTEXT_RATIOS.items():
    VALUES_IT.setdefault(_m["label"], _m["label_it"])
VALUES_IT.update({v: CLUSTER_LABELS_IT[k] for k, v in CLUSTER_LABELS.items()})
