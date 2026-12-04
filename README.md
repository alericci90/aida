# AIDA · Leasys Financial Index — mock-up

Dashboard Streamlit di presentazione: risultato del modello LFI (Run O, nucleo fisso) su 10 pratiche d'esempio e chat con l'AI Analyst.

    pip install -r requirements.txt
    streamlit run app.py

Per l'AI Analyst servono `AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_API_KEY`, `AZURE_OPENAI_API_VERSION`, letti da `new_azure_llm.py` (identico alla versione precedente) dalle variabili d'ambiente o da `st.secrets`. Le credenziali non sono nel codice: vanno configurate nell'ambiente in cui gira l'app (secrets dell'app su Streamlit Cloud, secrets del repository su Codespaces, `.streamlit/secrets.toml` in locale).

| File | Contenuto |
|---|---|
| `app.py` | Stesso template della versione precedente: Data Input, Customer Data, Financial Statement Indicators (12 + 5 card di voci e blocco "Other financial ratios – not used in the LFI model" con 6 indici di contesto), Integrated Score (LFI), Indicator Results (10 indicatori), Radar con tabella sintetica, AI Analyst, PDF |
| `objects.py` | Metadati: scala delle classi LFI (`LFI_CLASS_CUTS`), classi degli indicatori (`IND_CLASS_CUTS_PCT`), override, indicatori, campi cliente, scheda del modello |
| `lfi_engine.py` | **Unico modulo che legge l'output del modello** e lo traduce nel formato interno della dashboard; classi di rischio |
| `functions.py` | Formattazione dei numeri, grafici, PDF |
| `funzione_ai_azure_eng.py` | Prompt di sistema, blocco dati del caso, analisi iniziale e chat |
| `style.py` | Tema (invariato) + stili dei componenti LFI in fondo |
| `repository_lfi/lfi_output.json` | **Output del modello: unico file di dati della dashboard** (schema sotto) |
| `tools/build_cases.py` | Genera `lfi_output.json` dal df_out: `python tools/build_cases.py <df_out.parquet> repository_lfi` |

Tutti i moduli hanno `MOCKUP_BUILD`: se un file non e' aggiornato, la pagina dice quale.

## Output del modello: `lfi_output.json` (schema `lfi-output/2`)

```
{
  "schema_version": "lfi-output/2",
  "generated_from": "df_out_v1_runO_solocore.parquet",
  "model": {
    "name", "version",
    "lfi_class_cuts_pd": [5 tagli sulla PD calibrata -> 6 classi],
    "indicator_class_cuts_percentile": [20, 50, 75, 90],
    "override": "negative equity -> highest class"
  },
  "portfolio": {
    "n_applications", "pd_mean", "observed_default_rate",
    "segments": { "<segmento>": {"label", "n_applications", "pd_mean", "pd_median"} }
  },
  "cases": [
    {
      "case_id": "LFI-01",
      "application": {"scoring_month": "AAAA-MM", "customer_type", "note"},
      "company": {
        "name", "tax_code", "id_bp", "ateco_code", "ateco_division", "sector", "size_class",
        "segment": {"key", "label"}, "age_years"
      },
      "relationship": {
        "customer_since", "plafond_status", "plafond_expiry", "outstanding", "plafond_granted",
        "plafond_under_review", "past_due_band", "past_due_fees", "past_due_extra_fees", "tax_loss",
        "security_deposit", "previous_rejections", "guarantees", "repayment_plans"
      },
      "fleet": {
        "active_contracts", "pipeline_vehicles", "monthly_commitment", "monthly_current", "monthly_new",
        "claims", "services", "buyback"
      },
      "financial_statements": {
        "years": [t-2, t-1, t],
        "items_eur": { "<voce>": [t-2, t-1, t] },
        "ratios": {"quick_ratio", "ebitda_su_attivo"},
        "context_ratios": {                      // indici di contesto, NON nel modello LFI
          "<equity_ratio | current_ratio | nfp_su_ebit | net_cash_su_ricavi | interest_coverage | roa | ebitda_margin>": {
            "values": [t-2, t-1, t],             // null se lo stato non e' "ok"
            "status": ["ok | ebit_not_positive | net_cash | no_financial_charges | not_available", ...],
            "segment_median": 0.0
          }
        }
      },
      "lfi": {
        "pd", "pd_band_90": {"low", "high"},
        "class": {"from_pd", "final", "n_classes", "override": null | "negative_equity"},
        "negative_equity", "missing_indicators",
        "segment": {"pd_mean", "pd_percentile"},
        "portfolio": {"pd_percentile"},
        "history": {"years", "pd", "class", "negative_equity"}
      },
      "indicators": {
        "indicator_1": {
          "name": "Cash buffer",
          "key": "liquidita_su_attivo",
          "family": "Liquidity",
          "shown_in_dashboard": true,
          "component_show": true,              // pastiglia "Components" nella riga dell'indicatore: true | false
          "value", "segment_median", "portfolio_percentile",
          "sub_index": {"pd", "segment_mean_pd", "risk_percentile", "class"},
          "history": {"years", "values"}
        },
        ...
        "indicator_11": {"name": "Company age", "key": "eta_azienda", "shown_in_dashboard": false, ...}
      }
    }
  ]
}
```

- **Indicatori numerati**: `indicator_1` … `indicator_10` sono i 10 indicatori di bilancio mostrati nella dashboard, nell'ordine della pagina; `indicator_11` e' l'eta' dell'azienda (nel modello, non mostrata tra gli indicatori). `name` e' l'etichetta mostrata, `key` e' il nome della variabile del modello e richiama il valore calcolato e i metadati in `objects.INDICATORS`.
- **Unita'**: PD, quote e percentuali come frazioni (0.0215 = 2.15%); percentili 0-100; importi in euro; date `AAAA-MM-GG`.
- **`sub_index`**: PD della sola famiglia dell'indicatore; `risk_percentile` = quota del portafoglio con sottoindice piu' basso; `class` 1-5 dai tagli `indicator_class_cuts_percentile`.

## Dati reali e dati simulati
- **Dal parquet del modello (reali)**: voci di bilancio, 11 indicatori, PD calibrata e banda, sottoindici di famiglia, confronti con il segmento e con il portafoglio, settore, dimensione, eta' dell'azienda, id_bp e codice ATECO.
- **Simulati da `tools/build_cases.py` (realistici, non reali; seed fisso)**: nome e partita IVA (codice ufficio 999, inesistente); rapporti con Leasys e flotta, coerenti con la classe LFI, il tipo di cliente e l'eta' dell'azienda. Il json non contiene marcatori di simulazione: e' scritto come l'output reale di produzione.
- **Trend a 3 anni dello score integrato**: PD del modello sulle pratiche precedenti della stessa azienda: reale per 28 punti su 30, 2 simulati.
- **Grafici a 3 anni degli indicatori**: mostrano l'indicatore stesso. Sui 10 casi 191 valori su 200 sono reali (2 ricalcolati dalle voci di bilancio), 9 simulati.

## Indici di contesto (non nel modello LFI)

Tabella in fondo a "Financial Statement Indicators" (solo valori sui tre esercizi, senza mediana
del segmento e senza grafici), 7 indici nell'ordine del foglio "indicatori chiave" di voci_indicatori_aida_v5.xlsx:
equity_ratio, current_ratio, nfp_su_ebit, net_cash_su_ricavi, interest_coverage, roa, ebitda_margin. Valori dalle colonne
`<indice>_lastbil`, `_lastbil-1`, `_lastbil-2` del parquet; nfp_su_ebit e net_cash_su_ricavi non hanno colonne nel parquet
e sono calcolati dalle voci (PFN = debiti bancari oltre + entro 12 mesi − liquidita', ciascuna con fillna(0)). Nessun grafico, nessun box di rischio 1-5, nessun radar. La mediana del segmento sull'ultimo bilancio
resta nel json e nel blocco dati dell'AI Analyst;
per interest_coverage calcolata solo sulle pratiche con oneri finanziari > 0 (con oneri = 0 ratios.py mette il tetto
1e4). Casi non significativi: nfp_su_ebit con EBIT <= 0 -> "n.s. (EBIT ≤ 0)", con PFN negativa ed EBIT > 0 -> "Net cash"
(il valore resta nel json, stato `net_cash`); net_cash_su_ricavi con ricavi mancanti o <= 0 -> "n/a" (e' definito anche
con EBIT <= 0; con segno esplicito: + cassa netta, − debito netto); interest_coverage con oneri
finanziari nulli o mancanti -> "No financial charges"; valore mancante -> "n/a". La card "Bank Debt" e' la somma dei
debiti verso banche entro e oltre 12 mesi (voce `bank_debt` in `items_eur`).

## Scomposizione del numeratore di "Short-term debt on assets" (clca)

Nella riga dell'indicatore, sotto valore e mediana: "of which Banks · Suppliers · Other" in quote dell'attivo
dell'ultimo bilancio (sommano al valore dell'indicatore). Il json degli indicatori non cambia: la dashboard la calcola da
`items_eur` (`short_term_debt`, `bank_debt_short`, `trade_payables_short` = voce Cerved 03.03.03, `total_assets`),
configurazione in `objects.INDICATOR_BREAKDOWN`. Fornitori a 0 con debiti a breve > 0 = dettaglio non compilato
(regola `_fornitori` di ratios.py): "n/a" e la quota finisce in Other. Solo descrittiva: il modello usa il totale.

## Pastiglia "Components" su tutti gli indicatori

Ogni riga di Indicator Results ha, sotto valore e mediana, la pastiglia "Components" (ultimo bilancio, o gli esercizi indicati) con le grandezze di bilancio
da cui nasce l'indicatore (configurazione in `objects.INDICATOR_COMPONENTS`). Per clca il "di cui" banche / fornitori /
altri segue tra parentesi nella stessa pastiglia. Tutto calcolato dalla dashboard su `items_eur` e `ratios`. La pastiglia si accende o spegne per indicatore con la chiave
`component_show` del json (presente in tutti gli indicatori; oggi false per Sharp rise in quick ratio, EBITDA on assets
change (2Y) e Company age, elenco in `objects.COMPONENT_HIDDEN`).
