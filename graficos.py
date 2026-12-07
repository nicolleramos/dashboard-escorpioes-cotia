"""Gráficos do painel (Plotly), todos com o mesmo padrão visual.

Padrão adotado (vale para todos):
- Título e frase de leitura ficam FORA do gráfico, em HTML (visual.titulo_grafico),
  para que leitores de tela e buscadores leiam e para não disputar espaço com o eixo.
- Margens fixas em pixels e fonte presa ao rodapé por deslocamento em pixels
  (yshift), em vez de posição relativa: assim o rótulo do eixo e a fonte nunca
  se sobrepõem nem ficam longe, qualquer que seja a altura do gráfico.
- Paleta única de config.py; valores escritos nas barras; grade discreta.
- Todo gráfico tem uma tabela equivalente ("Ver os números") para acessibilidade.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

import config as C
from formatacao import fmt_dec, fmt_int, fmt_pct

FONTE_FAMILIA = "Source Sans Pro, Segoe UI, Roboto, Arial, sans-serif"
ESPACO_FONTE = 28
# Linhas e textos neutros: cinza semitransparente funciona igual no tema claro e no escuro.
GRADE = "rgba(128,128,128,0.20)"
LINHA = "rgba(128,128,128,0.45)"
CINZA_TEXTO = "rgba(128,128,128,1)"  # px reservados abaixo do rótulo do eixo X para a linha da fonte


# ------------------------------------------------------------------ padrão comum
def _layout(fig: go.Figure, altura: int = 380, legenda: bool = False, fonte: bool = True,
            margem_esq: int = 10, margem_dir: int = 20, eixo_x_titulo: bool = True) -> go.Figure:
    topo = 44 if legenda else 16
    base = (52 if eixo_x_titulo else 32) + (ESPACO_FONTE if fonte else 0)
    fig.update_layout(
        height=altura, margin=dict(l=margem_esq, r=margem_dir, t=topo, b=base, autoexpand=True),
        font=dict(family=FONTE_FAMILIA, size=14),
        separators=",.", showlegend=legenda,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, xanchor="left", title_text="",
                    font=dict(size=13)),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        hoverlabel=dict(font_size=14, font_family=FONTE_FAMILIA),
        bargap=0.28,
    )
    fig.update_xaxes(showgrid=False, linecolor=LINHA, ticks="", automargin=True, tickangle=0,
                     separatethousands=True,
                     title_standoff=10, title_font=dict(size=13),
                     tickfont=dict(size=13))
    fig.update_yaxes(gridcolor=GRADE, zeroline=False, automargin=True, title_standoff=8, separatethousands=True,
                     title_font=dict(size=13), tickfont=dict(size=13))
    if fonte:
        fig.add_annotation(text=C.FONTE_CURTA, xref="paper", yref="paper", x=1, y=0, xanchor="right",
                           yanchor="top", yshift=-(base - ESPACO_FONTE + 8), showarrow=False,
                           font=dict(size=11, color=CINZA_TEXTO))
    return fig


def mostrar(fig: go.Figure, chave: str, tabela: pd.DataFrame | None = None, nota: str = "") -> None:
    """Exibe o gráfico, a nota de leitura (opcional) e a tabela equivalente."""
    config = {"displaylogo": False, "responsive": True,
              "modeBarButtonsToRemove": ["lasso2d", "select2d", "zoom2d", "pan2d", "autoScale2d",
                                         "zoomIn2d", "zoomOut2d"],
              "toImageButtonOptions": {"format": "png", "filename": chave, "scale": 3}}
    st.plotly_chart(fig, width="stretch", config=config, key=chave)
    if nota:
        st.caption(nota)
    if tabela is not None and not tabela.empty:
        with st.expander("Ver os números em tabela"):
            st.dataframe(tabela, hide_index=True, width="stretch")


def _vazio(msg: str = "Sem dados para os filtros escolhidos") -> go.Figure:
    fig = go.Figure()
    fig.add_annotation(text=msg, showarrow=False, font=dict(size=15, color=CINZA_TEXTO))
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False)
    return _layout(fig, 220, fonte=False)


def _teto(valores, folga: float = 1.18) -> float:
    """Limite do eixo com espaço para o rótulo acima/à direita da barra."""
    v = np.nanmax(np.asarray(valores, dtype=float)) if len(valores) else 1
    return (v if v > 0 else 1) * folga


# ------------------------------------------------------------------ início / evolução
def fig_casos_por_ano(serie: pd.Series, completos: list[int], selecionados: list[int],
                      filtrando_ano: bool, rotulo_parcial: str) -> go.Figure:
    if serie.sum() == 0:
        return _vazio()
    anos = list(serie.index)
    cores = [C.COR_PRINCIPAL if a in completos else C.COR_SEM_INFO for a in anos]
    opac = [1.0 if (not filtrando_ano or a in selecionados) else 0.3 for a in anos]
    rotulos = [str(a) if a in completos else f"{a}<br>{rotulo_parcial}" for a in anos]
    fig = go.Figure(go.Bar(
        x=rotulos, y=serie.values, marker=dict(color=cores, opacity=opac, cornerradius=4),
        text=[fmt_int(v) for v in serie.values], textposition="outside", cliponaxis=False,
        textfont=dict(size=13),
        hovertemplate="%{x}: %{y:,.0f} casos<extra></extra>"))
    fig.update_xaxes(title="Ano em que a picada aconteceu", type="category")
    fig.update_yaxes(title="Casos registrados", rangemode="tozero", range=[0, _teto(serie.values, 1.15)])
    return _layout(fig, 400)


# ------------------------------------------------------------------ onde
def fig_incidencia(taxas: pd.DataFrame, coluna: str, media_regiao: float, foco: str) -> go.Figure:
    """Barras por cidade; a média da região entra como uma barra cinza na própria lista."""
    t = taxas.dropna(subset=[coluna])[["Município", coluna]]
    if t.empty:
        return _vazio()
    rotulo_media = "Média da região"
    if pd.notna(media_regiao):
        t = pd.concat([t, pd.DataFrame({"Município": [rotulo_media], coluna: [media_regiao]})])
    t = t.sort_values(coluna, ascending=True)
    cores = [C.COR_PRINCIPAL if m == foco else (C.COR_SEM_INFO if m == rotulo_media else C.COR_DEMAIS) for m in t["Município"]]
    nomes = [f"<b>{m}</b>" if m in (foco, rotulo_media) else m for m in t["Município"]]
    fig = go.Figure(go.Bar(
        y=nomes, x=t[coluna], orientation="h", marker=dict(color=cores, cornerradius=4),
        text=[fmt_dec(v, 1) for v in t[coluna]], textposition="outside", cliponaxis=False,
        textfont=dict(size=13),
        hovertemplate="%{y}: %{x:.1f} casos por ano a cada 100 mil<extra></extra>"))
    fig.update_yaxes(title="", gridcolor="rgba(0,0,0,0)")
    fig.update_xaxes(title="Casos por ano a cada 100 mil moradores", rangemode="tozero",
                     range=[0, _teto(t[coluna], 1.15)], showgrid=True, gridcolor=GRADE)
    return _layout(fig, max(380, 30 * len(t) + 110))


def fig_mapa(tab: pd.DataFrame, foco: str, estilo_mapa: str = "carto-positron") -> go.Figure:
    t = tab.copy()
    t["lat"] = t["Município"].map(lambda m: C.COORDENADAS.get(m, (np.nan, np.nan))[0])
    t["lon"] = t["Município"].map(lambda m: C.COORDENADAS.get(m, (np.nan, np.nan))[1])
    t = t.dropna(subset=["lat", "lon"])
    t = t[t["Total"] > 0]
    if t.empty:
        return _vazio()
    t["Casos"] = t["Total"]
    fig = px.scatter_map(
        t, lat="lat", lon="lon", size="Casos", size_max=46, zoom=8.3,
        center=dict(lat=-23.60, lon=-46.90), hover_name="Município",
        hover_data={"lat": False, "lon": False, "Casos": ":,d"},
        color_discrete_sequence=[C.COR_PRINCIPAL], map_style=estilo_mapa)
    fig.update_traces(marker=dict(opacity=0.65))
    # Nome de cada cidade escrito no mapa (não depende só da bolha)
    fig.add_trace(go.Scattermap(lat=t["lat"], lon=t["lon"], mode="text", hoverinfo="skip",
                                text=[f"{m} ({fmt_int(n)})" for m, n in zip(t["Município"], t["Casos"])],
                                textposition="bottom center",
                                textfont=dict(size=12)))
    fig.update_layout(height=480, margin=dict(l=0, r=0, t=0, b=0), showlegend=False,
                      font=dict(family=FONTE_FAMILIA))
    return fig


def fig_ocorrencia(tab: pd.DataFrame) -> go.Figure:
    if tab.empty:
        return _vazio()
    tab = tab.iloc[::-1]
    fig = go.Figure()
    for col, nome, cor in [("Mesmo município", "Moradores da própria cidade", C.COR_PRINCIPAL),
                           ("Outro município", "Moradores de outra cidade", C.COR_COMPARACAO)]:
        fig.add_bar(y=tab["Município"], x=tab[col], orientation="h", name=nome,
                    marker=dict(color=cor, line=dict(width=0)),
                    hovertemplate="%{y}: %{x:,.0f} casos<extra>" + nome + "</extra>")
    fig.update_layout(barmode="stack")
    fig.update_yaxes(title="", gridcolor="rgba(0,0,0,0)")
    fig.update_xaxes(title="Casos registrados na cidade onde a picada aconteceu", rangemode="tozero",
                     showgrid=True, gridcolor=GRADE)
    return _layout(fig, max(380, 28 * len(tab) + 140), legenda=True)


# ------------------------------------------------------------------ quando
def fig_media_mensal(tab: pd.DataFrame) -> go.Figure:
    if tab.empty or tab["Media"].isna().all():
        return _vazio("Selecione ao menos um ano completo para ver a média por mês")
    media_geral = tab["Media"].mean()
    acima = tab["Media"] >= media_geral
    cores = [C.COR_PRINCIPAL if a else C.COR_DEMAIS for a in acima]
    rot = [f"{m}<br><span style='font-size:11px'>{e.lower()}</span>" for m, e in zip(tab["Mes_nome"], tab["Estacao"])]
    fig = go.Figure(go.Bar(
        x=rot, y=tab["Media"], marker=dict(color=cores, cornerradius=4),
        text=[fmt_dec(v, 0) for v in tab["Media"]], textposition="outside", cliponaxis=False,
        textfont=dict(size=13),
        hovertemplate="%{x}: %{y:.0f} casos em média<extra></extra>"))
    fig.add_hline(y=media_geral, line=dict(color=CINZA_TEXTO, width=1.5, dash="dash"))
    fig.add_annotation(x=0.5, xref="paper", y=media_geral, yanchor="bottom", xanchor="center", yshift=3,
                       text=f"Média do ano: {fmt_dec(media_geral, 0)} casos por mês", showarrow=False,
                       font=dict(size=12, color=CINZA_TEXTO))
    fig.update_xaxes(title="Mês e estação do ano", type="category")
    fig.update_yaxes(title="Casos por mês (média)", rangemode="tozero", range=[0, _teto(tab["Media"], 1.15)])
    return _layout(fig, 410)


def fig_estacao(tab: pd.DataFrame) -> go.Figure:
    if tab.empty:
        return _vazio()
    tab = tab.iloc[::-1]
    fig = go.Figure(go.Bar(
        y=tab["Estacao"], x=tab["Pct"], orientation="h", marker=dict(color=C.COR_PRINCIPAL, cornerradius=4),
        customdata=tab["Casos"], text=[f"{fmt_pct(p, 0)}  ({fmt_int(n)})" for p, n in zip(tab["Pct"], tab["Casos"])],
        textposition="outside", cliponaxis=False, textfont=dict(size=13),
        hovertemplate="%{y}: %{customdata:,.0f} casos (%{x:.1f}%)<extra></extra>"))
    fig.update_yaxes(title="", gridcolor="rgba(0,0,0,0)")
    fig.update_xaxes(title="% dos casos", range=[0, _teto(tab["Pct"], 1.45)], ticksuffix="%",
                     showgrid=True, gridcolor=GRADE)
    return _layout(fig, 300, margem_dir=30)


def fig_faixa_temperatura(tab: pd.DataFrame) -> go.Figure:
    if tab.empty:
        return _vazio()
    x = [C.ROTULO_FAIXA_TEMP.get(f, f).replace(" a ", " a<br>", 1).replace("Até ", "Até<br>").replace("Acima de ", "Acima de<br>")
         for f in tab["Faixa_temp"]]
    fig = go.Figure(go.Bar(
        x=x, y=tab["Media"], marker=dict(color=C.COR_PRINCIPAL, cornerradius=4), customdata=tab["Dias"],
        text=[fmt_dec(v, 1) for v in tab["Media"]], textposition="outside", cliponaxis=False,
        textfont=dict(size=13),
        hovertemplate="%{x}: %{y:.2f} casos por dia (%{customdata:,.0f} dias medidos)<extra></extra>"))
    fig.update_xaxes(title="Temperatura média do dia", type="category", tickangle=0)
    fig.update_yaxes(title="Casos por dia (média)", rangemode="tozero", range=[0, _teto(tab["Media"], 1.2)])
    return _layout(fig, 360)


def fig_clima_mes(tab: pd.DataFrame) -> go.Figure:
    """Dois painéis com o mesmo eixo de meses (sem dois eixos verticais no mesmo gráfico)."""
    if tab.empty:
        return _vazio()
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.16,
                        subplot_titles=("Chuva: média de milímetros por dia", "Picadas: média de casos por mês"))
    fig.add_bar(x=tab["Mes_nome"], y=tab["Chuva_media_mm"], marker=dict(color=C.COR_COMPARACAO, cornerradius=3),
                row=1, col=1, hovertemplate="%{x}: %{y:.1f} mm de chuva por dia<extra></extra>")
    fig.add_bar(x=tab["Mes_nome"], y=tab["Media"], marker=dict(color=C.COR_PRINCIPAL, cornerradius=3),
                row=2, col=1, hovertemplate="%{x}: %{y:.0f} casos por mês<extra></extra>")
    fig.update_yaxes(title="mm/dia", rangemode="tozero", row=1, col=1)
    fig.update_yaxes(title="casos", rangemode="tozero", row=2, col=1)
    fig.update_xaxes(categoryorder="array", categoryarray=C.MESES)
    fig.update_xaxes(title="Mês do ano", row=2, col=1)
    fig.update_annotations(font=dict(size=13), x=0, xanchor="left", yshift=4,
                           selector=dict(showarrow=False))
    fig = _layout(fig, 440)
    fig.update_layout(margin=dict(t=36))
    return fig


def fig_hist_clima(d: pd.DataFrame, col: str, nome: str) -> go.Figure:
    s = d.dropna(subset=[col])
    if s.empty:
        return _vazio()
    limite = s[col].quantile(0.995)
    fig = go.Figure()
    for flag, rotulo, cor in [(False, "Dias sem picada registrada", C.COR_SEM_INFO), (True, "Dias com picada registrada", C.COR_PRINCIPAL)]:
        x = s.loc[s["caso"] == flag, col]
        fig.add_histogram(x=x[x <= limite], histnorm="probability density", nbinsx=25, name=rotulo,
                          marker_color=cor, opacity=0.6)
    fig.update_layout(barmode="overlay")
    fig.update_xaxes(title=nome)
    fig.update_yaxes(title="Densidade")
    return _layout(fig, 360, legenda=True)


# ------------------------------------------------------------------ quem
def fig_faixa_sexo(tab: pd.DataFrame) -> go.Figure:
    if tab.empty or tab.values.sum() == 0:
        return _vazio()
    fig = go.Figure()
    for sexo in tab.columns:
        fig.add_bar(x=tab.index, y=tab[sexo], name=sexo, marker=dict(color=C.COR_SEXO[sexo], cornerradius=3),
                    hovertemplate="%{x} anos: %{y:,.0f} casos<extra>" + sexo + "</extra>")
    fig.update_layout(barmode="group", bargroupgap=0.08)
    fig.update_xaxes(title="Idade (anos)", type="category", categoryorder="array", categoryarray=C.FAIXAS_ETARIAS)
    fig.update_yaxes(title="Casos registrados", rangemode="tozero")
    return _layout(fig, 380, legenda=True)


def fig_gravidade_faixa(tab: pd.DataFrame) -> go.Figure:
    if tab.empty:
        return _vazio()
    criancas = tab["Faixa_etaria"].isin(["0-4", "5-9"])
    fig = go.Figure(go.Bar(
        x=tab["Faixa_etaria"], y=tab["Pct"], customdata=tab["n"],
        marker=dict(color=[C.COR_PRINCIPAL if c else C.COR_DEMAIS for c in criancas], cornerradius=4),
        text=[fmt_pct(v, 0) for v in tab["Pct"]], textposition="outside", cliponaxis=False,
        textfont=dict(size=13),
        hovertemplate="%{x} anos: %{y:.1f}% dos casos foram moderados ou graves (de %{customdata:,.0f} casos)<extra></extra>"))
    fig.update_xaxes(title="Idade (anos)", type="category", categoryorder="array", categoryarray=C.FAIXAS_ETARIAS)
    fig.update_yaxes(title="% de casos moderados ou graves", rangemode="tozero", ticksuffix="%",
                     range=[0, _teto(tab["Pct"], 1.2)])
    return _layout(fig, 380)


def fig_barras_h(serie: pd.Series, cor: str = C.COR_PRINCIPAL, eixo_x: str = "Casos registrados",
                 manter_ordem: bool = False) -> go.Figure:
    """Barras horizontais com número e %; 'Sem informação' sempre em cinza e por último."""
    if serie.empty or serie.sum() == 0:
        return _vazio()
    s = serie if manter_ordem else serie.sort_values(ascending=False)
    if C.SEM_INFO in s.index:
        s = pd.concat([s.drop(C.SEM_INFO), s[[C.SEM_INFO]]])
    total = s.sum()
    s = s.iloc[::-1]
    cores = [C.COR_SEM_INFO if k == C.SEM_INFO else cor for k in s.index]
    fig = go.Figure(go.Bar(
        y=s.index, x=s.values, orientation="h", marker=dict(color=cores, cornerradius=4),
        customdata=s.values / total * 100,
        text=[f"{fmt_pct(v / total * 100, 0)}  ({fmt_int(v)})" for v in s.values], textposition="outside",
        cliponaxis=False, textfont=dict(size=13),
        hovertemplate="%{y}: %{x:,.0f} casos (%{customdata:.1f}%)<extra></extra>"))
    fig.update_yaxes(title="", gridcolor="rgba(0,0,0,0)")
    fig.update_xaxes(title=eixo_x, rangemode="tozero", range=[0, _teto(s.values, 1.35)],
                     showgrid=True, gridcolor=GRADE)
    return _layout(fig, max(300, 34 * len(s) + 110), margem_dir=30)


# ------------------------------------------------------------------ atendimento
ROTULO_TEMPO_CURTO = {"0 a 1h": "Até<br>1 hora", "1 a 3h": "1 a 3<br>horas", "3 a 6h": "3 a 6<br>horas",
                      "6 a 12h": "6 a 12<br>horas", "12 a 24h": "12 a 24<br>horas", "24h ou mais": "Mais de<br>1 dia",
                      C.SEM_INFO: "Sem<br>informação"}

def fig_tempo(serie: pd.Series) -> go.Figure:
    if serie.sum() == 0:
        return _vazio()
    cores = [C.COR_PRINCIPAL if k in C.ATE_3H else (C.COR_SEM_INFO if k == C.SEM_INFO else C.COR_DEMAIS) for k in serie.index]
    total = serie.sum()
    fig = go.Figure(go.Bar(
        x=[ROTULO_TEMPO_CURTO[k] for k in serie.index],
        y=serie.values, marker=dict(color=cores, cornerradius=4),
        text=[fmt_pct(v / total * 100, 0) for v in serie.values], textposition="outside", cliponaxis=False,
        textfont=dict(size=13), customdata=serie.values / total * 100,
        hovertemplate="%{x}: %{y:,.0f} casos (%{customdata:.1f}%)<extra></extra>"))
    fig.update_xaxes(title="Tempo entre a picada e o atendimento", type="category")
    fig.update_yaxes(title="Casos registrados", rangemode="tozero", range=[0, _teto(serie.values, 1.15)])
    return _layout(fig, 380)


def fig_gravidade(serie: pd.Series) -> go.Figure:
    s = serie.reindex(C.ORD_CLASSIFICACAO, fill_value=0)
    total = s.sum()
    if total == 0:
        return _vazio()
    nomes = {"Leve": "Leve", "Moderado": "Moderado", "Grave": "Grave", C.SEM_INFO: "Sem<br>informação"}
    s = s.iloc[::-1]
    fig = go.Figure(go.Bar(
        y=[nomes[k] for k in s.index], x=s.values / total * 100, orientation="h", customdata=s.values,
        marker=dict(color=[C.COR_CLASSIFICACAO[k] for k in s.index], cornerradius=4,
),
        text=[f"{fmt_pct(v / total * 100, 1)}  ({fmt_int(v)})" for v in s.values], textposition="outside",
        cliponaxis=False, textfont=dict(size=13),
        hovertemplate="%{y}: %{customdata:,.0f} casos (%{x:.1f}%)<extra></extra>"))
    fig.update_yaxes(title="", gridcolor="rgba(0,0,0,0)")
    fig.update_xaxes(title="% dos casos", ticksuffix="%", range=[0, 125], showgrid=True, gridcolor=GRADE)
    return _layout(fig, 300, margem_dir=30)


def fig_soro(pct: pd.DataFrame) -> go.Figure:
    if pct.empty:
        return _vazio()
    nomes = {"Sim": "Recebeu soro", "Não": "Não precisou de soro", C.SEM_INFO: C.SEM_INFO}
    fig = go.Figure()
    for resp in C.ORD_SORO:
        cor_txt = "#FFFFFF" if resp == "Sim" else "#14203A"
        fig.add_bar(y=pct.index, x=pct[resp], orientation="h", name=nomes[resp],
                    marker=dict(color=C.COR_SORO[resp], line=dict(width=0)),
                    customdata=pct["n"], text=[fmt_pct(v, 0) if v >= 7 else "" for v in pct[resp]],
                    textposition="inside", insidetextanchor="middle", textfont=dict(color=cor_txt, size=13),
                    hovertemplate="%{y}: %{x:.1f}% (de %{customdata:,.0f} casos)<extra>" + nomes[resp] + "</extra>")
    fig.update_layout(barmode="stack", legend_traceorder="normal")
    fig.update_yaxes(title="", autorange="reversed", categoryorder="array", categoryarray=list(pct.index),
                     gridcolor="rgba(0,0,0,0)")
    fig.update_xaxes(title="% dos casos de cada gravidade", range=[0, 100], ticksuffix="%")
    return _layout(fig, 320, legenda=True)
