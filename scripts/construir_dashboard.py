"""
Calcula los indicadores y construye el dashboard interactivo (HTML + Plotly).

    python scripts/construir_dashboard.py   ->  docs/index.html  (publicable con GitHub Pages)
"""
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go

BASE = Path(__file__).resolve().parents[1]
DATA, DOCS = BASE / "data", BASE / "docs"

AZUL, NARANJA = "#257de0", "#f47230"
AZULES = ["#eaf2fc", "#b9d5f5", "#7fb1ec", "#4a8fe4", "#257de0", "#1a5ca8", "#123f73"]
TEXTO, TEXTO2, GRID = "#191919", "#666666", "#ececec"
FUENTE = "Inter, Segoe UI, system-ui, sans-serif"


def periodo_idx(p: str) -> int:
    a, s = map(int, p.split("-"))
    return a * 2 + s - 1


def layout(fig: go.Figure, titulo: str, alto: int = 340, **kw) -> go.Figure:
    fig.update_layout(
        title=dict(text=titulo, x=0, font=dict(size=15, color=TEXTO)),
        font=dict(family=FUENTE, size=12, color=TEXTO2),
        paper_bgcolor="#ffffff", plot_bgcolor="#ffffff", height=alto,
        margin=dict(l=10, r=20, t=48, b=10), hoverlabel=dict(bgcolor="#ffffff", font_color=TEXTO),
        **kw,
    )
    fig.update_xaxes(gridcolor=GRID, zeroline=False, linecolor="#cccccc")
    fig.update_yaxes(gridcolor=GRID, zeroline=False, linecolor="#cccccc")
    return fig


def main() -> None:
    est = pd.read_csv(DATA / "estudiantes.csv")
    mat = pd.read_csv(DATA / "matriculas.csv")
    DESDE = periodo_idx("2023-1")  # ventana del tablero; las cohortes previas sólo aportan continuantes
    ultimo = max(mat.periodo, key=periodo_idx)
    mat = mat.merge(est, on="id_estudiante")

    # ---------------- KPIs
    mat_actual = (mat.periodo == ultimo).sum()
    previo = sorted(mat.periodo.unique(), key=periodo_idx)[-3]  # mismo semestre del año anterior
    mat_previo = (mat.periodo == previo).sum()
    # retención de 1.er a 2.º semestre: cohortes que ya tuvieron la oportunidad de pasar a 2.º
    elegibles = est[est.cohorte.map(periodo_idx).between(DESDE, periodo_idx(ultimo) - 1)]
    pasaron = mat[(mat.semestre == 2)].id_estudiante.unique()
    ret_1_2 = elegibles.id_estudiante.isin(pasaron).mean()
    cerradas = est[est.cohorte.map(periodo_idx).between(DESDE - 2, periodo_idx(ultimo) - 3)]
    tasa_grado = (cerradas.estado == "Graduado").mean()
    desercion = (cerradas.estado == "Retirado").mean()

    pct = lambda v, signo=False: (f"{v:+.1%}" if signo else f"{v:.1%}").replace(".", ",").replace("%", " %")
    kpis = [
        ("Matriculados " + ultimo, f"{mat_actual:,}".replace(",", "."), f"{pct(mat_actual / mat_previo - 1, True)} vs {previo}"),
        ("Retención 1.º → 2.º semestre", pct(ret_1_2), f"{len(elegibles):,} estudiantes evaluados".replace(",", ".")),
        ("Tasa de graduación", pct(tasa_grado), "cohortes con ciclo cerrado"),
        ("Deserción acumulada", pct(desercion), "cohortes con ciclo cerrado"),
    ]

    # ---------------- 1. Matrícula por periodo: nuevos vs continuantes
    serie = mat.groupby(["periodo", mat.semestre.eq(1)]).size().unstack(fill_value=0)
    serie = serie.loc[sorted([p for p in serie.index if periodo_idx(p) >= DESDE], key=periodo_idx)]
    f1 = go.Figure()
    for col, nombre, color in [(False, "Continuantes", AZUL), (True, "Nuevos", NARANJA)]:
        f1.add_scatter(x=serie.index, y=serie[col], name=nombre, mode="lines+markers",
                       line=dict(width=2, color=color), marker=dict(size=8, line=dict(width=2, color="#fff")),
                       hovertemplate=f"<b>{nombre}</b><br>%{{x}}: %{{y}} estudiantes<extra></extra>")
        f1.add_annotation(x=serie.index[-1], y=serie[col].iloc[-1], text=nombre, xanchor="left", xshift=10,
                          showarrow=False, font=dict(color=TEXTO, size=12))
    layout(f1, "Matrícula por periodo", showlegend=True,
           legend=dict(orientation="h", y=1.12, x=1, xanchor="right"), hovermode="x unified")
    f1.update_xaxes(type="category")
    f1.update_layout(margin=dict(r=100))

    # ---------------- 2. Retención 1.º→2.º por programa
    ret_prog = (elegibles.assign(paso=elegibles.id_estudiante.isin(pasaron))
                .groupby("programa").paso.mean().sort_values())
    f2 = go.Figure(go.Bar(x=ret_prog.values, y=ret_prog.index, orientation="h", marker_color=AZUL,
                          marker_line=dict(width=2, color="#fff"),
                          text=[f"{v:.0%}" for v in ret_prog.values], textposition="outside",
                          textfont=dict(color=TEXTO), cliponaxis=False,
                          hovertemplate="<b>%{y}</b><br>Retención: %{x:.1%}<extra></extra>"))
    layout(f2, "Retención de 1.º a 2.º semestre por programa")
    f2.update_xaxes(tickformat=".0%", range=[0, 1.08])

    # ---------------- 3. Causas de retiro
    causas = est[est.estado == "Retirado"].causa_retiro.value_counts().sort_values()
    f3 = go.Figure(go.Bar(x=causas.values, y=causas.index, orientation="h", marker_color=AZUL,
                          marker_line=dict(width=2, color="#fff"),
                          text=[f"{v / causas.sum():.0%}" for v in causas.values], textposition="outside",
                          textfont=dict(color=TEXTO), cliponaxis=False,
                          hovertemplate="<b>%{y}</b><br>%{x} retiros<extra></extra>"))
    layout(f3, "Causas de retiro")

    # ---------------- 4. Supervivencia por cohorte (heatmap)
    tam = est[est.cohorte.map(periodo_idx) >= DESDE].groupby("cohorte").size()
    activos = mat.groupby(["cohorte", "semestre"]).id_estudiante.nunique().unstack()
    superv = activos.loc[tam.index].div(tam, axis=0).loc[sorted(tam.index, key=periodo_idx)]
    f4 = go.Figure(go.Heatmap(
        z=superv.values, x=[f"Semestre {c}" for c in superv.columns], y=superv.index,
        colorscale=[[i / (len(AZULES) - 1), c] for i, c in enumerate(AZULES)], zmin=0.4, zmax=1,
        text=[[("" if pd.isna(v) else f"{v:.0%}") for v in fila] for fila in superv.values],
        texttemplate="%{text}", xgap=2, ygap=2, colorbar=dict(tickformat=".0%", thickness=10),
        hovertemplate="Cohorte %{y} · %{x}<br>%{z:.1%} sigue matriculado<extra></extra>"))
    layout(f4, "% de cada cohorte que sigue matriculado, por semestre", alto=380)
    f4.update_yaxes(autorange="reversed", type="category")

    # ---------------- 5. Retención por jornada y sede
    rj = (elegibles.assign(paso=elegibles.id_estudiante.isin(pasaron))
          .groupby(["jornada", "sede"]).paso.mean().unstack())
    f5 = go.Figure()
    for sede, color in zip(rj.columns, [AZUL, NARANJA]):
        f5.add_bar(x=rj.index, y=rj[sede], name=sede, marker_color=color, marker_line=dict(width=2, color="#fff"),
                   text=[f"{v:.0%}" for v in rj[sede]], textposition="outside", textfont=dict(color=TEXTO),
                   cliponaxis=False, hovertemplate=f"<b>{sede}</b><br>%{{x}}: %{{y:.1%}}<extra></extra>")
    layout(f5, "Retención 1.º → 2.º por jornada y sede", alto=380, barmode="group", bargap=0.35,
           legend=dict(orientation="h", y=1.12, x=1, xanchor="right"))
    f5.update_yaxes(tickformat=".0%", range=[0, 1.08])

    # ---------------- HTML
    graf = lambda f: f.to_html(full_html=False, include_plotlyjs=False, config={"displaylogo": False, "responsive": True})
    tiles = "".join(f'<div class="kpi"><div class="k-t">{t}</div><div class="k-v">{v}</div><div class="k-s">{s}</div></div>'
                    for t, v, s in kpis)
    tabla = superv.map(lambda v: "" if pd.isna(v) else f"{v:.1%}")
    tabla.columns = [f"Semestre {c}" for c in tabla.columns]
    html = f"""<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Dashboard de matrícula y retención · Instituto Demo</title>
<script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>
<style>
 body{{margin:0;background:#f5f6f8;font-family:{FUENTE};color:{TEXTO}}}
 header{{background:#fff;border-bottom:1px solid #e5e7eb;padding:20px 32px}}
 header h1{{margin:0;font-size:22px}} header p{{margin:4px 0 0;color:{TEXTO2};font-size:13px}}
 main{{max-width:1240px;margin:0 auto;padding:24px 32px 40px}}
 .kpis{{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;margin-bottom:16px}}
 .kpi,.card{{background:#fff;border:1px solid #e5e7eb;border-radius:10px}}
 .kpi{{padding:16px 18px}} .k-t{{font-size:13px;color:{TEXTO2}}} .k-v{{font-size:30px;font-weight:700;margin:6px 0 2px}}
 .k-s{{font-size:12px;color:{TEXTO2}}}
 .grid{{display:grid;grid-template-columns:1fr 1fr;gap:16px}} .card{{padding:8px 12px}} .full{{grid-column:1/-1}}
 details{{margin-top:16px;background:#fff;border:1px solid #e5e7eb;border-radius:10px;padding:12px 18px}}
 table{{border-collapse:collapse;font-size:13px;margin-top:10px}} th,td{{padding:6px 12px;border-bottom:1px solid #eee;text-align:right}}
 th:first-child,td:first-child{{text-align:left}}
 footer{{color:{TEXTO2};font-size:12px;margin-top:20px}}
 @media(max-width:900px){{.kpis{{grid-template-columns:1fr 1fr}}.grid{{grid-template-columns:1fr}}}}
</style></head><body>
<header><h1>Matrícula y retención · Instituto Demo</h1>
<p>Datos ficticios generados para portafolio · Periodos 2023-1 a {ultimo}</p></header>
<main>
<section class="kpis">{tiles}</section>
<section class="grid">
 <div class="card full">{graf(f1)}</div>
 <div class="card">{graf(f2)}</div>
 <div class="card">{graf(f3)}</div>
 <div class="card">{graf(f4)}</div>
 <div class="card">{graf(f5)}</div>
</section>
<details><summary>Ver tabla de supervivencia por cohorte</summary>{tabla.to_html(border=0)}</details>
<footer>Construido con Python (pandas + Plotly). Medidas equivalentes en DAX para Power BI en <code>docs/medidas_dax.md</code>.</footer>
</main></body></html>""".replace(f"{len(est):,}", f"{len(est):,}".replace(",", "."))
    DOCS.mkdir(exist_ok=True)
    (DOCS / "index.html").write_text(html, encoding="utf-8")
    print("KPIs:", kpis)


if __name__ == "__main__":
    main()
