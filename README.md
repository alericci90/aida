# AIDA · Leasys Financial Index — mock-up

Dashboard Streamlit di presentazione: risultato del modello LFI (Run O, nucleo fisso) su 10 pratiche d'esempio e chat con l'AI Analyst.

    pip install -r requirements.txt
    streamlit run app.py

Per l'AI Analyst servono `AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_API_KEY`, `AZURE_OPENAI_API_VERSION`, letti da `new_azure_llm.py` (identico alla versione precedente) dalle variabili d'ambiente o da `st.secrets`. Le credenziali non sono nel codice: vanno configurate nell'ambiente in cui gira l'app (secrets dell'app su Streamlit Cloud, secrets del repository su Codespaces, `.streamlit/secrets.toml` in locale).

| File | Contenuto |
|---|---|
| `app.py` | Stesso template della versione precedente: Data Input, Customer Data, Financial Statement Indicators (12 + 5 card di voci e blocco "Other financial ratios – not used in the LFI model" con 6 indici di contesto), Integrated Score (LFI), Indicator Results (10 indicatori), Radar con tabella sintetica, AI Analyst, PDF |
| `objects.py` | Metadati: scala delle classi LFI (`LFI_CLASS_CUTS`), classi degli indicatori (`IND_CLASS_CUTS_PCT`), override, indicatori, campi cliente, scheda del modello |
| `lfi_engine.py` | **Unico modulo che legge l'output del modello** (i json delle aziende) e lo traduce nel formato interno della dashboard; classi di rischio |
| `functions.py` | Formattazione dei numeri, grafici, PDF |
| `funzione_ai_azure_eng.py` | Prompt di sistema, blocco dati del caso, analisi iniziale e chat |
| `i18n.py` | **Lingua della dashboard** (inglese di default / italiano): testi dell'interfaccia, traduzione di etichette e valori, formato dei numeri. Le versioni italiane delle definizioni del modello (indicatori, segmenti, indici di contesto) sono in `objects.py` (campi `*_it`, `VALUES_IT`) |
| `style.py` | Tema (invariato) + stili dei componenti LFI in fondo |
| `repository_lfi/LFI-01.json` … `LFI-10.json`, `MOTUM.json` | **Input e output del modello, un file per azienda, voci in italiano** (schema sotto). Sono gli unici file di dati della dashboard |
| `tools/build_cases.py` | Genera i 10 json LFI-xx dal df_out e dall'anagrafica: `python tools/build_cases.py <df_out.parquet> repository_lfi <anagrafica_json_completa_v3.parquet>` (MOTUM.json e' un output del motore, non generato qui) |

Tutti i moduli hanno `MOCKUP_BUILD`: se un file non e' aggiornato, la pagina dice quale.

## Lingua (inglese / italiano)

Selettore "Language / Lingua" in alto a destra; default inglese. La lingua vale per tutta la pagina, i grafici
(separatori dei numeri), il PDF e l'AI Analyst: in italiano il prompt di sistema, il blocco dati del caso e la
richiesta iniziale sono in italiano e l'AI risponde in italiano. Numeri in italiano: 1.234,5 (inglese 1,234.5).
La conversazione con l'AI e' conservata per azienda e per lingua: cambiando lingua parte quella nell'altra lingua,
tornando indietro si ritrova quella di prima. Il log `logs/ai_analyst.jsonl` registra la lingua di ogni chiamata.
I json delle aziende non cambiano: le etichette scritte in inglese (settori, nomi degli indicatori, ...) sono tradotte
dalla dashboard con `objects.VALUES_IT`.

## Input e output del modello: un json per azienda (schema `lfi-output/4`, voci in italiano)

`repository_lfi/<id_pratica>.json`, uno per pratica. Ogni file e' autosufficiente. Il blocco iniziale (da `id_bp` a
`bilanci`) e' l'**input** nella struttura del motore di produzione; seguono i dati cliente Leasys e l'**output** del
modello con la scheda del modello e i riferimenti di segmento e di portafoglio. La dashboard legge tutti i json della
cartella con `metadati.schema_version = lfi-output/4`, in ordine di `id_pratica`, e ignora gli altri.

```
{
  "id_bp": 4203335, "codice_fiscale": "...",
  "data_richiesta": "17-FEB-25 05.56.52.186000 PM",
  "data_inizio_attivita", "data_atto_costitutivo", "data_iscrizione_cciaa", "data_inizio_stato_attivita",   // AAAA-MM-GG
  "ateco_cerved", "ateco", "ateco_bo", "ateco_i", "ateco_p",
  "bilanci": [                                   // un elemento per esercizio, in MIGLIAIA di euro, dal piu' vecchio
    {"data_bilancio": "31/12/2023", "ricavi", "mol", "saldo_ricavi_oneri_diversi", "risultato_ante_imposte", "imposte",
     "rimanenze", "liquidita", "attivo_breve", "attivo", "tfr", "debiti_breve", "passivo_breve", "patrimonio_netto",
     "utile_esercizio", "oneri_finanziari", "debiti_consolidati_banche", "debiti_breve_banche", "debiti_consolidati",
     "cash_flow", "utile_corrente_ante_gestione_finanziaria", "debiti_breve_fornitori"}, ...],
  "pratica": {"tipo_cliente", "nota"},
  "anagrafica": {"ragione_sociale", "macro_settore", "classe_dimensionale", "segmento": {"chiave", "etichetta"}, "eta_azienda_anni"},
  "rapporto_leasys": {"cliente_dal", "stato_plafond", "scadenza_plafond", "esposizione_in_essere", "plafond_concesso",
     "plafond_in_valutazione", "fascia_scaduto", "canoni_scaduti", "oneri_accessori_scaduti", "perdita_fiscale",
     "deposito_cauzionale", "rifiuti_precedenti", "garanzie", "piani_di_rientro"},     // importi in euro
  "flotta": {"contratti_attivi", "veicoli_in_pipeline", "impegno_mensile", "canone_mensile_attuale",
     "canone_mensile_nuovo", "sinistri", "servizi", "riacquisto"},
  "modello": {"nome", "versione", "tagli_classi_lfi_pd": [6 tagli sulla PD -> 7 classi del modello: 1-5, 6a, 6b],
              "tagli_classi_indicatori_percentile": [20, 50, 75, 90], "override"},
  "risultato_lfi": {
    "pd", "banda_pd_90": {"min", "max"},
    "classe": {"da_pd": "1".."5" | "6a" | "6b", "finale", "n_classi": 7, "override": null | "patrimonio_netto_negativo"},
    "patrimonio_netto_negativo", "indicatori_mancanti",
    "segmento": {"n_pratiche", "pd_media", "pd_mediana", "percentile_pd"},
    "portafoglio": {"n_pratiche", "pd_media", "tasso_default_osservato", "percentile_pd"},
    "storico": {"anni", "pd", "classe", "patrimonio_netto_negativo"}},   // null = nessuna pratica su quel bilancio
  "rapporti_di_bilancio": {
    "quick_ratio": [t-2, t-1, t], "ebitda_su_attivo": [t-2, t-1, t],
    "indici_contesto": {                           // NON nel modello LFI
      "<equity_ratio | current_ratio | nfp_su_ebit | net_cash_su_ricavi | interest_coverage | roa | ebitda_margin>": {
        "valori": [t-2, t-1, t],                   // null se lo stato non e' "ok"
        "stato": ["ok | ebit_not_positive | net_cash | no_financial_charges | not_available", ...],
        "mediana_segmento": 0.0}}},
  "indicatori": {
    "indicatore_1": {"nome": "Cash buffer", "chiave": "liquidita_su_attivo", "famiglia": "Liquidity",
       "mostrato_in_dashboard": true,
       "mostra_componenti": true,                  // pastiglia "Components" nella riga dell'indicatore
       "valore", "mediana_segmento", "percentile_portafoglio",
       "sottoindice": {"pd", "pd_media_segmento", "percentile_rischio", "classe"},
       "storico": {"anni", "valori"}},
    ...
    "indicatore_11": {"nome": "Company age", "chiave": "eta_azienda", "mostrato_in_dashboard": false, ...}},
  "metadati": {"schema_version": "lfi-output/4", "id_pratica": "LFI-01", "generato_da": "..."}
}
```

- **Classi**: il modello ha 7 classi (6 tagli in `objects.LFI_CLASS_CUTS_MODEL`); nella dashboard 6a e 6b confluiscono nella classe 6, con le etichette attuali. Patrimonio netto negativo -> classe massima (6b, mostrata come 6). I tagli di ogni json devono coincidere con quelli di `objects.py`, altrimenti la pagina segnala l'errore.
- **Campi null**: ammessi ovunque nel blocco cliente (`id_bp`, `tipo_cliente`, `rapporto_leasys`, `flotta`) e per ATECO (si usa il primo disponibile tra `ateco_cerved`, `ateco`, `ateco_p`, `ateco_i`, `ateco_bo`).
- **Voci in italiano, valori invariati**: le chiavi sono in italiano; le etichette mostrate in pagina (nomi degli indicatori, settori, stati) restano quelle inglesi della dashboard.
- **Voci calcolate dal motore**: nel json non ci sono EBITDA (= `mol` + `saldo_ricavi_oneri_diversi`, saldo mancante = 0) e debiti verso banche totali (= oltre + entro 12 mesi): li ricalcola `lfi_engine.py` dalle voci di bilancio.
- **Indicatori numerati**: `indicatore_1` … `indicatore_10` sono i 10 indicatori mostrati, nell'ordine della pagina; `indicatore_11` e' l'eta' dell'azienda (nel modello, non mostrata). `chiave` e' il nome della variabile del modello e richiama i metadati in `objects.INDICATORS`.
- **Unita'**: PD, quote e percentuali come frazioni (0.0215 = 2.15%); percentili 0-100; `bilanci` in migliaia di euro, importi di `rapporto_leasys` e `flotta` in euro.
- **`sottoindice`**: PD della sola famiglia dell'indicatore; `percentile_rischio` = quota del portafoglio con sottoindice piu' basso; `classe` 1-5 dai tagli `tagli_classi_indicatori_percentile`.

## Dati: tutti reali
- **LFI-01 … LFI-10**: pratiche reali del df_out del Run O (14/12/2026), scelte per `id_inquiry` (lista `CASES` in `tools/build_cases.py`). Bilanci, indicatori, PD, banda, sottoindici e confronti dal df_out; ragione sociale, codice fiscale, `id_bp`, `data_richiesta`, date societarie e codici ATECO dall'anagrafica Cerved (`anagrafica_json_completa_v3.parquet`, stessa `id_inquiry`).
- **Non disponibili nelle fonti, quindi null**: `rapporto_leasys` e `flotta` (in pagina "—", per l'AI Analyst "not available").
- **Trend a 3 anni dello score integrato**: PD del modello sulle pratiche precedenti della stessa azienda su quel bilancio; se non c'e' una pratica, null (punto vuoto nel grafico).
- **Grafici a 3 anni degli indicatori**: valori del df_out, delle pratiche precedenti o ricalcolati dalle voci di bilancio; altrimenti null. Nessun valore simulato.
- **MOTUM.json**: output del motore di produzione, inserito cosi' com'e'.

## Indici di contesto (non nel modello LFI)

Tabella in fondo a "Financial Statement Indicators" (solo valori sui tre esercizi, senza mediana
del segmento e senza grafici), 7 indici nell'ordine del foglio "indicatori chiave" di voci_indicatori_aida_v5.xlsx:
equity_ratio, current_ratio, nfp_su_ebit, net_cash_su_ricavi, interest_coverage, roa, ebitda_margin. Valori dalle colonne
`<indice>_lastbil`, `_lastbil-1`, `_lastbil-2` del parquet; nfp_su_ebit e net_cash_su_ricavi non hanno colonne nel parquet
e sono calcolati dalle voci (PFN = debiti bancari oltre + entro 12 mesi − liquidita', ciascuna con fillna(0)). Nessun grafico, nessun box di rischio 1-5, nessun radar. La mediana del segmento sull'ultimo bilancio
resta nei json (`mediana_segmento`) e nel blocco dati dell'AI Analyst;
per interest_coverage calcolata solo sulle pratiche con oneri finanziari > 0 (con oneri = 0 ratios.py mette il tetto
1e4). Casi non significativi: nfp_su_ebit con EBIT <= 0 -> "n.s. (EBIT ≤ 0)", con PFN negativa ed EBIT > 0 -> multiplo negativo (es. -1.86x = cassa netta; stato `net_cash` nel json); net_cash_su_ricavi con ricavi mancanti o <= 0 -> "n/a" (e' definito anche
con EBIT <= 0; con segno esplicito: + cassa netta, − debito netto); interest_coverage con oneri
finanziari nulli o mancanti -> "No financial charges"; valore mancante -> "n/a". La card "Bank Debt" e' la somma dei
debiti verso banche entro e oltre 12 mesi (somma calcolata dal motore).

## Scomposizione del numeratore di "Short-term debt on assets" (clca)

Nella riga dell'indicatore, sotto valore e mediana: "of which Banks · Suppliers · Other" in quote dell'attivo
dell'ultimo bilancio (sommano al valore dell'indicatore). Il json degli indicatori non cambia: la dashboard la calcola da
`bilanci` (`debiti_breve`, `debiti_breve_banche`, `debiti_breve_fornitori` = voce Cerved 03.03.03, `attivo`),
configurazione in `objects.INDICATOR_BREAKDOWN`. Fornitori a 0 con debiti a breve > 0 = dettaglio non compilato
(regola `_fornitori` di ratios.py): "n/a" e la quota finisce in Other. Solo descrittiva: il modello usa il totale.

## Pastiglia "Components" su tutti gli indicatori

Ogni riga di Indicator Results ha, sotto valore e mediana, la pastiglia "Components" (ultimo bilancio, o gli esercizi indicati) con le grandezze di bilancio
da cui nasce l'indicatore (configurazione in `objects.INDICATOR_COMPONENTS`). Per clca il "di cui" banche / fornitori /
altri segue tra parentesi nella stessa pastiglia. Tutto calcolato dalla dashboard su `bilanci` e `rapporti_di_bilancio`. La pastiglia si accende o spegne per indicatore con la chiave
`mostra_componenti` del json (presente in tutti gli indicatori; oggi false per Sharp rise in quick ratio, EBITDA on assets
change (2Y) e Company age, elenco in `objects.COMPONENT_HIDDEN`).
