# %% functions
# ============================================================================
#  AIDA · LEASYS FINANCIAL INDEX — FORMATTAZIONE, GRAFICI, PDF
# ----------------------------------------------------------------------------
#  Nessun calcolo del modello: qui si formattano numeri e si disegnano i
#  risultati letti da lfi_engine. Le funzioni fmt_* sono le stesse usate per
#  costruire il testo passato all'AI Analyst: un numero ha la stessa forma
#  nella pagina e nel prompt.
# ============================================================================
MOCKUP_BUILD = "2026-12-18.1745"          # versione del mock-up: deve coincidere con app.py

import math

import plotly.graph_objects as go

from i18n import MONTHS, RADAR_SHORT, band_label, is_it, lang, loc, num, t, tv
from lfi_engine import class_color, indicator_class
from objects import CONTEXT_RATIOS, CONTEXT_STATUS_TEXT, INDICATOR_BREAKDOWN, INDICATOR_COMPONENTS, DISPLAY_INDICATORS, FINANCIAL_ITEMS, INDICATORS
from style import chart_colors

NA = "n/a"                     # valore mancante in inglese; na() lo da' nella lingua corrente


def na() -> str:
    return "n.d." if is_it() else NA
RISK_UP, RISK_DOWN, NEUTRAL = "#E5544A", "#1FBE86", "#7c8aa6"
DRIVER_NEUTRAL = 0.02          # |driver| sotto questa soglia = effetto trascurabile


# ---------------------------------------------------------------------------
# FORMATTAZIONE (inglese: 1,234.5 | italiano: 1.234,5)
# ---------------------------------------------------------------------------
def _missing(x) -> bool:
    return x is None or (isinstance(x, float) and math.isnan(x))


def fmt_eur(x) -> str:
    """Importo in euro senza decimali: €1,234,000 / -€313,000."""
    if _missing(x):
        return na()
    return num(f"{'-' if x < 0 else ''}€{abs(x):,.0f}")


def fmt_pct(x, nd: int = 2, signed: bool = False) -> str:
    """Quota espressa come percentuale: 0.0149 -> 1.49%."""
    if _missing(x):
        return na()
    return num(f"{x * 100:{'+' if signed else ''},.{nd}f}%")


def fmt_ratio(x, nd: int = 3, signed: bool = False) -> str:
    if _missing(x):
        return na()
    return num(f"{x:{'+' if signed else ''},.{nd}f}")


def fmt_value(x, kind: str) -> str:
    """Valore di un indicatore secondo il suo formato (objects.INDICATORS[...]['fmt'])."""
    if kind == "eur":
        return fmt_eur(x)
    if kind == "pct":
        return fmt_pct(x, 1)
    if kind == "pct_signed":
        return fmt_pct(x, 1, signed=True)
    if kind == "ratio_signed":
        return fmt_ratio(x, 3, signed=True)
    if kind == "years":
        return na() if _missing(x) else num(f"{x:.1f}") + " " + t("years_unit")
    if kind == "multiple":
        return na() if _missing(x) else num(f"{x:,.2f}x")
    return fmt_ratio(x, 3)


def fmt_context(x, status: str, kind: str, key: str = "") -> str:
    """Valore di un indice di contesto (objects.CONTEXT_RATIOS) con il suo stato: i casi non significativi sono
    scritti in parole ("n.s. (EBIT ≤ 0)", "No financial charges"), mai come numero. PFN / EBIT con PFN negativa
    (piu' liquidita' che debiti bancari, stato "net_cash") e' mostrato come multiplo negativo (es. -1.86x)."""
    if status not in ("ok", "net_cash") or _missing(x):
        return tv(CONTEXT_STATUS_TEXT.get(status, NA)) if status not in ("ok", "net_cash") else na()
    return fmt_pct(x, 1) if kind == "pct" else fmt_value(x, kind)


def fmt_driver(d) -> str:
    """Driver in punti di log-odds con il moltiplicatore sugli odds: +0.61 (odds ×1.84)."""
    if _missing(d):
        return na()
    return num(f"{d:+.2f} (odds ×{math.exp(d):.2f})")


def fmt_customer(v, kind: str) -> str:
    """Valore di un campo cliente (objects.CUSTOMER_FIELDS): eur | int | date (AAAA-MM-GG) | text. None = '—'."""
    if v is None or v == "":
        return "—"
    if kind == "eur":
        return num(f"€ {v:,.0f}")
    if kind == "int":
        return num(f"{int(v):,}")
    if kind == "date":
        y, m, d = (int(x) for x in str(v)[:10].split("-"))
        return f"{d:02d} {MONTHS[lang()][m - 1]} {y}"
    return tv(str(v))


def driver_effect(d) -> str:
    """Lettura qualitativa del driver rispetto alla pratica media del segmento."""
    if _missing(d) or abs(d) < DRIVER_NEUTRAL:
        return "neutral"
    return "raises risk" if d > 0 else "lowers risk"


def ordinal(n: float) -> str:
    n = int(round(n))
    if is_it():
        return f"{n}°"
    suf = "th" if 10 <= n % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
    return f"{n}{suf}"


# ---------------------------------------------------------------------------
# HTML (solo presentazione)
# ---------------------------------------------------------------------------
def class_badge(cls: dict) -> str:
    """Badge della classe: stesso aspetto del template originale (functions.badge), con il colore della classe."""
    col, lab = cls["color"], band_label(cls["band"])
    return (
        f"<span style='display:inline-flex;align-items:center;gap:.5rem;"
        f"background:{col};color:#fff;padding:.5rem .85rem;border-radius:11px;"
        f"font-family:\"Space Grotesk\",sans-serif;font-weight:700;font-size:.82rem;"
        f"letter-spacing:.01em;box-shadow:0 12px 24px -14px rgba(0,0,0,.45);'>"
        f"<span style='width:8px;height:8px;border-radius:50%;background:rgba(255,255,255,.85);'></span>"
        f"{t('class')} {cls['final']}"
        f"<span style='font-family:\"JetBrains Mono\",monospace;font-size:.6rem;"
        f"letter-spacing:.12em;opacity:.85;'>{lab}</span>"
        f"</span>"
    )


def score_trend_comment(classes) -> str:
    """Commento al trend dello score integrato (stesso testo del template). Classi None (nessuna richiesta su quel
    bilancio): il confronto e' tra il primo e l'ultimo anno disponibili; con un solo anno, nessun trend."""
    known = [c for c in classes if c is not None]
    if len(known) < 2:
        return t("score_partial")
    first, last = known[0], known[-1]
    if last < first:
        return t("score_improve")
    if last > first:
        return t("score_worse")
    return t("score_stable")


def subindex_description(sub_pd: float, reference_pd: float, reading: str) -> str:
    """Testo sotto l'indicatore: livello di rischio del sottoindice rispetto alla media del segmento + lettura."""
    r = sub_pd / reference_pd
    level = t("lvl_well_below" if r < 0.5 else "lvl_below" if r < 0.85 else "lvl_in_line" if r <= 1.15
              else "lvl_above" if r <= 1.75 else "lvl_well_above")
    return t("subindex_text", level=level, reading=reading)


def trend_comment(values, label: str, trend_good) -> str:
    """Commento all'andamento su tre esercizi (stessa soglia del template: variazione oltre il 5 % del valore
    iniziale). trend_good = "up" / "down" se il verso e' favorevole per il modello, None se non e' univoco."""
    v0, v2 = values[0], values[-1]
    if _missing(v0) or _missing(v2):
        return t("trend_na", label=label)
    delta = v2 - v0
    if abs(delta) <= max(abs(v0) * 0.05, 1e-6):
        return t("trend_stable", label=label)
    state = "up" if delta > 0 else "down"
    moved = t("trend_up" if state == "up" else "trend_down", label=label)
    if trend_good is None:
        return moved + "."
    return moved + t("trend_good" if state == trend_good else "trend_bad")


def class_scale(cls: dict) -> str:
    """Striscia delle classi con la classe finale evidenziata (e quella del modello, se c'e' override)."""
    n = cls["n"]
    cells = []
    for c in range(1, n + 1):
        css = "cell on" if c == cls["final"] else ("cell model" if c == cls["model"] else "cell")
        cells.append(f"<div class='{css}' style='--cc:{class_color(c, n)};'>{c}</div>")
    return (
        "<div class='lfi-scale'>" + "".join(cells) + "</div>"
        f"<div class='lfi-scale-legend'><span>{t('lowest_risk')}</span><span>{t('highest_risk')}</span></div>"
    )


def indicator_summary_table(case: dict) -> str:
    """Tabella sintetica accanto al radar: per indicatore il sottoindice di famiglia, la media del segmento, il
    percentile di rischio nel portafoglio (con i tagli delle classi) e la classe 1-5. Dal piu' al meno rischioso."""
    cuts = "".join(f"<span class='cut' style='left:{p}%;'></span>" for p in (20, 50, 75, 90))
    rows = []
    for k in sorted(DISPLAY_INDICATORS, key=lambda k: -case["indicators"][k]["sub_pct"]):
        m, ind = INDICATORS[k], case["indicators"][k]
        c = indicator_class(ind["sub_pct"])
        pct = ind["sub_pct"]
        rows.append(
            f"<tr><td>{tv(ind['name'])}<div class='ind'>{tv(ind['family_name'])} · {t('value')} "
            f"{fmt_value(ind['value'], m['fmt'])}"
            f"</div></td>"
            f"<td class='num'>{fmt_pct(ind['sub_pd'])}</td><td class='num dim'>{fmt_pct(ind['sub_pd_cluster_mean'])}</td>"
            f"<td class='bar'><div class='track'>{cuts}<div class='mark' style='left:{pct:.0f}%;"
            f"background:{c['color']};'></div></div><span>{pct:.0f}</span></td>"
            f"<td class='num'><span class='lfi-pill' style='background:{c['color']};'>{c['final']}</span></td></tr>")
    return (f"<table class='lfi-table lfi-subtable'><thead><tr><th>{t('th_indicator_family')}</th>"
            f"<th>{t('th_subindex')}</th><th>{t('th_segment_avg')}</th><th>{t('th_risk_pct')}</th>"
            f"<th>{t('th_class')}</th></tr></thead><tbody>" + "".join(rows) + "</tbody></table>")


def indicator_breakdown(case: dict, key: str, j: int = -1):
    """Scomposizione del numeratore di un indicatore (objects.INDICATOR_BREAKDOWN) per l'esercizio j, in quote del
    denominatore: [(etichetta, quota | None)]. None se l'indicatore non ha scomposizione o mancano totale o
    denominatore. Le quote sommano al valore dell'indicatore. Voci "di cui" mancanti = 0; se la voce di dettaglio
    e' a 0 con totale > 0 il dettaglio non e' compilato: quota None ("n/a") e il residuo la comprende."""
    spec = INDICATOR_BREAKDOWN.get(key)
    if spec is None:
        return None
    fin = case["financials_eur"]
    tot, den = fin[spec["total"]][j], fin[spec["denominator"]][j]
    if _missing(tot) or _missing(den) or den == 0:
        return None
    out, used = [], 0.0
    for label, item in spec["parts"]:
        v = fin.get(item, [None] * 3)[j]
        v = 0.0 if _missing(v) else v
        if item == spec.get("detail_missing") and v == 0 and tot > 0:
            out.append((label, None))
            continue
        out.append((label, v / den))
        used += v
    out.append((spec["other_label"], (tot - used) / den))
    return out


def breakdown_text(parts) -> str:
    """'Banks 11.9% · Suppliers n/a · Other 30.6%'."""
    return " · ".join(f"{tv(lab)} {fmt_pct(q, 1)}" for lab, q in parts)


def indicator_components(case: dict, key: str) -> str:
    """Testo della pastiglia "Components" di un indicatore (objects.INDICATOR_COMPONENTS): le grandezze di bilancio
    da cui nasce il valore. Stessa struttura per tutti gli indicatori; dove e' definita una scomposizione del
    numeratore (INDICATOR_BREAKDOWN) le quote sull'attivo seguono tra parentesi."""
    years, fin, ratios = case["years"], case["financials_eur"], case["ratio_history"]
    f = {"eur": fmt_eur, "pct": lambda v: fmt_pct(v, 1), "ratio2": lambda v: fmt_ratio(v, 2),
         "ratio3": lambda v: fmt_ratio(v, 3)}
    out = []
    for i, (label, source, kind, lags) in enumerate(INDICATOR_COMPONENTS.get(key, [])):
        src, name = source.split(":")
        if src == "item":
            serie = fin[name]
        elif src == "ratio":
            serie = ratios[name]
        else:
            n, d = name.split("/")
            serie = [None if _missing(a) or _missing(b) or b == 0 else a / b for a, b in zip(fin[n], fin[d])]
        sep = "; " if is_it() else ", "            # in italiano la virgola e' il separatore decimale
        if len(lags) == 1:
            txt = f"{tv(label)} {f[kind](serie[lags[0]])}"
        else:
            txt = f"{tv(label)} " + sep.join(f"{years[j]} {f[kind](serie[j])}" for j in lags)
        if i == 0 and indicator_breakdown(case, key):
            txt += (f" ({t('of_which_assets')}: "
                    f"{breakdown_text(indicator_breakdown(case, key)).replace(' · ', sep)})")
        out.append(txt)
    return " · ".join(out)


def context_ratio_table(case: dict, neg_color: str) -> str:
    """Tabella sobria degli indici di contesto (non nel modello LFI): solo i valori sui tre esercizi.
    Nessun grafico e nessuna classe, per non dare loro lo stesso peso degli indicatori del modello. I casi non
    significativi sono scritti in parole; l'equity ratio negativo e' nel colore della classe 6 (override)."""
    years, ctx = case["years"], case["context_ratios"]
    head = "".join(f"<th>{y}</th>" for y in years)
    rows = []
    for key, m in CONTEXT_RATIOS.items():
        cr = ctx[key]
        cells = []
        for v, s in zip(cr["values"], cr["status"]):
            style = f" style='color:{neg_color};font-weight:600;'" if key == "equity_ratio" and s == "ok" and v < 0 else ""
            cells.append(f"<td class='num'{style}>{fmt_context(v, s, m['fmt'], key)}</td>")
        label = (f"{loc(m, 'label')}<div style='font-size:.72rem;opacity:.65;line-height:1.3;'>"
                 f"{loc(m, 'formula')}</div>")
        rows.append(f"<tr><td>{label}</td>{''.join(cells)}</tr>")
    return (f"<table class='lfi-table'><thead><tr><th>{t('ratio')}</th>{head}</tr></thead>"
            f"<tbody>{''.join(rows)}</tbody></table>")


def financial_table(case: dict) -> str:
    """Tabella HTML delle voci di bilancio sui tre esercizi (euro)."""
    years, fin = case["years"], case["financials_eur"]
    head = "".join(f"<th>{y}</th>" for y in years)
    rows = []
    for group, items in FINANCIAL_ITEMS:
        rows.append(f"<tr class='grp'><td colspan='{len(years) + 1}'>{tv(group)}</td></tr>")
        for key, label in items:
            sub = " class='sub'" if label.startswith("  ") else ""
            cells = "".join(
                f"<td class='num{' neg' if (not _missing(v) and v < 0) else ''}'>{fmt_eur(v)}</td>" for v in fin[key])
            rows.append(f"<tr{sub}><td>{tv(label.strip())}</td>{cells}</tr>")
    return (f"<table class='lfi-table'><thead><tr><th>{t('eur')}</th>{head}</tr></thead>"
            f"<tbody>{''.join(rows)}</tbody></table>")


# ---------------------------------------------------------------------------
# GRAFICI
# ---------------------------------------------------------------------------
def _base_layout(cc: dict, height: int) -> dict:
    return dict(
        height=height, margin=dict(l=30, r=12, t=12, b=26),
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, system-ui, sans-serif", color=cc["tick"]),
        hoverlabel=dict(bgcolor=cc["line"], font=dict(color=cc["hover"], family="JetBrains Mono")),
        separators=",." if is_it() else ".,",          # decimali, migliaia nella lingua della pagina
    )


def sparkline(values, years, kind: str = "ratio", reference=None, reference_label: str | None = None,
              y_range=None):
    """Andamento su tre esercizi. kind = formato dei valori ("ratio" | "pct" | "eur" | "class").
    reference = valore del segmento di riferimento, disegnato come linea tratteggiata; y_range = [min, max]."""
    cc = chart_colors()
    tickformat = {"pct": ".1%", "eur": ",.0f", "class": "d", "multiple": ".2f"}.get(kind, ".3f")
    hover = {"pct": "%{y:.1%}", "eur": "€%{y:,.0f}", "class": t("class") + " %{y}",
             "multiple": "%{y:.2f}x"}.get(kind, "%{y:.3f}")
    reference_label = reference_label or t("segment_median")
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=years, y=values, mode="lines+markers", connectgaps=False,
        line=dict(color=cc["line"], width=2.5, shape="spline", smoothing=0.6),
        marker=dict(size=8, color=cc["marker"], line=dict(color=cc["hover"], width=2)),
        hovertemplate=t("year") + " %{x}<br>" + hover + "<extra></extra>"
    ))
    layout = _base_layout(cc, 200)
    layout.update(
        xaxis=dict(title="", tickmode="array", tickvals=years, tickfont=dict(size=10, color=cc["tick"]),
                   showgrid=False, showline=True, linewidth=1, linecolor=cc["axis"], zeroline=False),
        yaxis=dict(title="", tickformat=tickformat, ticksuffix="x" if kind == "multiple" else "", tickfont=dict(size=10, color=cc["tick"]), showgrid=True,
                   gridcolor=cc["grid"], showline=False, zeroline=False),
    )
    if y_range is not None:
        layout["yaxis"].update(range=y_range, dtick=1)
    elif reference is not None and not _missing(reference):
        # la scala comprende sempre la linea del segmento, anche quando e' fuori dall'intervallo dei valori
        pts = [v for v in values if not _missing(v)] + [reference]
        lo, hi = min(pts), max(pts)
        pad = (hi - lo) * 0.15 if hi > lo else max(abs(hi) * 0.1, 1e-3)
        layout["yaxis"].update(range=[lo - pad, hi + pad])
    fig.update_layout(**layout)
    if reference is not None and not _missing(reference):
        fig.add_hline(y=reference, line=dict(color=cc["tick"], width=1.2, dash="dash"),
                      annotation_text=reference_label, annotation_position="top left",
                      annotation_font=dict(size=9, color=cc["tick"]))
    return fig


def class_radar(case: dict, dark: bool = True):
    """Radar del profilo di rischio (stesso grafico del template): classe 1-5 di ogni indicatore."""
    cc = chart_colors()
    classes = [indicator_class(case["indicators"][k]["sub_pct"]) for k in DISPLAY_INDICATORS]
    n = classes[0]["n"]
    closed = lambda x: x + [x[0]]
    short = RADAR_SHORT[lang()]                    # etichette brevi: il radar sta in mezza pagina (i18n.py)
    labels = closed([short.get(k, loc(INDICATORS[k], "label")) for k in DISPLAY_INDICATORS])
    values = closed([c["final"] for c in classes])
    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(r=values, theta=labels, fill="toself", fillcolor=cc["radar_fill"],
                                  line=dict(color=cc["radar_line"], width=2.5), name=t("risk_profile"), showlegend=False))
    fig.add_trace(go.Scatterpolar(r=values, theta=labels, mode="markers", showlegend=False,
                                  marker=dict(size=14, color=closed([c["color"] for c in classes]),
                                              line=dict(color=cc["hover"] if dark else "white", width=2))))
    fig.update_layout(
        font=dict(family="Inter, system-ui, sans-serif", color=cc["tick"]),
        separators=",." if is_it() else ".,",
        polar=dict(bgcolor="rgba(255,255,255,0)",
                   radialaxis=dict(visible=True, range=[0, n], tickvals=list(range(1, n + 1)),   # da 0: anche la classe 1 ha superficie
                                   tickfont=dict(size=11, color=cc["tick"]), gridcolor=cc["grid"], linecolor=cc["grid"]),
                   angularaxis=dict(tickfont=dict(size=11, color=cc["angular"]), gridcolor=cc["grid"],
                                    linecolor=cc["grid"])),
        showlegend=False, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", height=560,
        margin=dict(t=60, b=60, l=95, r=95))
    return fig


# ---------------------------------------------------------------------------
# PDF
# ---------------------------------------------------------------------------
def genera_pdf_lfi(output_path: str, logo_path: str, case: dict, cls: dict) -> None:
    """Report PDF del caso: risultato LFI, aree, indicatori, bilancio."""
    from reportlab.lib.colors import HexColor
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import cm
    from reportlab.platypus import Image as RLImage, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

    blu = HexColor("#00467a")
    doc = SimpleDocTemplate(output_path, pagesize=A4, rightMargin=2 * cm, leftMargin=2 * cm,
                            topMargin=2 * cm, bottomMargin=2 * cm)
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="Titolo", fontName="Helvetica-Bold", fontSize=18, textColor=blu, spaceAfter=14))
    styles.add(ParagraphStyle(name="Sezione", fontName="Helvetica-Bold", fontSize=12, textColor=blu,
                              spaceBefore=10, spaceAfter=6))
    styles.add(ParagraphStyle(name="Testo", fontSize=10, leading=13, spaceAfter=6))

    def _table(data, widths, header=True):
        t = Table(data, colWidths=widths)
        style = [("GRID", (0, 0), (-1, -1), 0.4, blu), ("FONT", (0, 0), (-1, -1), "Helvetica"),
                 ("FONTSIZE", (0, 0), (-1, -1), 8.5), ("VALIGN", (0, 0), (-1, -1), "MIDDLE")]
        if header:
            style += [("BACKGROUND", (0, 0), (-1, 0), HexColor("#eaf1f8")), ("FONT", (0, 0), (-1, 0), "Helvetica-Bold")]
        t.setStyle(TableStyle(style))
        return t

    lfi = case["lfi"]
    _x = lambda s: str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")   # testo dentro Paragraph
    story = [RLImage(logo_path, width=6 * cm, height=3 * cm), Spacer(1, 14),
             Paragraph("Leasys Financial Index", styles["Titolo"]),
             Paragraph(t("pdf_head", case=_x(case["case_id"]), sector=_x(tv(case["sector"])),
                         size=_x(tv(case["size_class"])), year=case["years"][-1], month=case["scoring_month"]),
                       styles["Testo"]),
             Paragraph(t("pdf_result"), styles["Sezione"])]
    res = [[t("pdf_risk_class"), t("pdf_class_of", c=cls["final"], n=cls["n"], band=band_label(cls["band"]))],
           [t("pdf_pd"), fmt_pct(lfi["pd"])],
           [t("band_90"), f"{fmt_pct(lfi['pd_low'])} – {fmt_pct(lfi['pd_high'])}"],
           [t("pdf_seg_pd"), fmt_pct(lfi["cluster_pd_mean"])]]
    if cls["overridden"]:
        res.append(["Override", t("pdf_override", model=cls["model"], final=cls["final"])])
    story.append(_table(res, [7 * cm, 9 * cm], header=False))

    story.append(Paragraph(t("pdf_indicators"), styles["Sezione"]))
    cell = ParagraphStyle(name="Cella", fontName="Helvetica", fontSize=8.5, leading=10)   # nomi lunghi: a capo
    head = ParagraphStyle(name="Intest", fontName="Helvetica-Bold", fontSize=8.5, leading=10)
    rows = [[Paragraph(_x(h), head) for h in t("pdf_cols")]]             # intestazioni a capo: colonne strette
    for k in DISPLAY_INDICATORS:
        meta, ind = INDICATORS[k], case["indicators"][k]
        rows.append([Paragraph(_x(loc(meta, "family_label")), cell), Paragraph(_x(loc(meta, "label")), cell),
                     fmt_value(ind["value"], meta["fmt"]),
                     fmt_pct(ind["sub_pd"]), fmt_pct(ind["sub_pd_cluster_mean"]), str(indicator_class(ind["sub_pct"])["final"])])
    story.append(_table(rows, [3.4 * cm, 5 * cm, 2.3 * cm, 2.2 * cm, 1.3 * cm, 1.8 * cm]))

    story.append(Paragraph(t("pdf_statements"), styles["Sezione"]))
    rows = [[""] + [str(y) for y in case["years"]]]
    for _, items in FINANCIAL_ITEMS:
        for key, label in items:
            rows.append([tv(label.strip())] + [fmt_eur(v) for v in case["financials_eur"][key]])
    story.append(_table(rows, [7 * cm, 3 * cm, 3 * cm, 3 * cm]))
    story.append(Spacer(1, 10))
    story.append(Paragraph(t("pdf_disclaimer"), styles["Testo"]))
    doc.build(story)
