"""Cálculo dos indicadores (sem nenhuma chamada de Streamlit ou Plotly).

Cada função corresponde a um indicador da ficha do notebook (I01 a I13) e
recebe os dados já filtrados. As fórmulas estão descritas em `catalogo.py`.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import scipy.stats as stats

import config as C
from dados import COL_RES, Filtros

NAN = float("nan")


# ------------------------------------------------------------------ I01
def casos_por_ano(df: pd.DataFrame, anos: list[int]) -> pd.Series:
    """Notificações por ano do acidente (anos sem caso aparecem com 0)."""
    return df.groupby("Ano").size().reindex(anos, fill_value=0)


# ------------------------------------------------------------------ I02 / I03
def media_mensal(df: pd.DataFrame, f: Filtros) -> pd.DataFrame:
    """Média de notificações por mês do calendário, só em anos completos.

    média = notificações do mês (anos completos) ÷ nº de anos completos selecionados.
    """
    n_anos = len(f.anos_completos)
    d = df[df["Ano"].isin(f.anos_completos)]
    soma = d.groupby("Mes").size().reindex(range(1, 13), fill_value=0)
    tab = pd.DataFrame({
        "Mes": range(1, 13),
        "Mes_nome": C.MESES,
        "Estacao": [C.MES_ESTACAO[m] for m in range(1, 13)],
        "Media": (soma.values / n_anos) if n_anos else np.full(12, NAN),
    })
    return tab[tab["Estacao"].isin(f.estacoes)]


def casos_por_estacao(df: pd.DataFrame) -> pd.DataFrame:
    s = df.groupby("Estacao").size().reindex(C.ESTACOES, fill_value=0)
    s = s[s > 0]
    return pd.DataFrame({"Estacao": s.index, "Casos": s.values, "Pct": s.values / s.sum() * 100})


# ------------------------------------------------------------------ I04 / I05
def clima_diario(casos_recorte: pd.DataFrame, clima: pd.DataFrame, f: Filtros) -> pd.DataFrame:
    """Uma linha por dia do arquivo de clima, com o nº de casos do dia (0 se não houve).

    O clima é regional (INMET): o filtro de município não se aplica; ano e estação sim.
    Dias sem medição de uma variável ficam vazios (nunca viram zero).
    """
    d = clima.copy()
    d["Ano"] = d["Data"].dt.year
    d["Mes"] = d["Data"].dt.month
    d["Estacao"] = d["Mes"].map(C.MES_ESTACAO)
    d = d[d["Ano"].isin(f.anos) & d["Estacao"].isin(f.estacoes)].copy()
    por_dia = casos_recorte.groupby("Data do Acidente").size()
    d["n"] = d["Data"].map(por_dia).fillna(0).astype(int)
    d["caso"] = d["n"] > 0
    return d


def casos_por_faixa_temperatura(d: pd.DataFrame) -> pd.DataFrame:
    """Média de casos por dia em cada faixa de temperatura média (I05)."""
    t = (d.dropna(subset=["Faixa_temp"]).groupby("Faixa_temp")["n"]
          .agg(Media="mean", Dias="count").reindex(C.ORD_FAIXA_TEMP).dropna().reset_index())
    return t


def clima_por_mes(d: pd.DataFrame, casos_mes: pd.DataFrame) -> pd.DataFrame:
    """Chuva média diária (mm) por mês do calendário, junto da média mensal de casos."""
    chuva = d.groupby("Mes")["Chuva_mm"].mean().reindex(range(1, 13))
    out = casos_mes[["Mes", "Mes_nome", "Media"]].copy()
    out["Chuva_media_mm"] = out["Mes"].map(chuva)
    return out


def forca(rho: float) -> str:
    a = abs(rho)
    return "muito fraca" if a < .1 else "fraca" if a < .3 else "moderada" if a < .5 else "forte"


def testes_clima(d: pd.DataFrame) -> pd.DataFrame:
    """Spearman (clima x casos/dia) e Mann-Whitney (dias com x sem caso), por variável."""
    variaveis = {"Temp_media_C": "Temperatura média (°C)", "Umidade_pct": "Umidade relativa (%)",
                 "Chuva_mm": "Precipitação (mm)"}
    linhas = []
    for col, nome in variaveis.items():
        s = d.dropna(subset=[col])
        a, b = s.loc[s["caso"], col], s.loc[~s["caso"], col]
        if len(s) < 10 or s["n"].nunique() < 2:
            continue
        rho, p = stats.spearmanr(s[col], s["n"])
        p_mw = stats.mannwhitneyu(a, b).pvalue if len(a) and len(b) else NAN
        linhas.append({
            "Variável": nome, "Dias válidos": len(s), "rho de Spearman": round(rho, 3),
            "Força": forca(rho), "p (rho)": p,
            "Mediana dias com caso": round(a.median(), 1) if len(a) else NAN,
            "Mediana dias sem caso": round(b.median(), 1) if len(b) else NAN,
            "p (Mann-Whitney)": p_mw,
        })
    return pd.DataFrame(linhas)


def fmt_p(p: float) -> str:
    if pd.isna(p):
        return "—"
    return "p < 0,001" if p < 0.001 else f"p = {p:.3f}".replace(".", ",")


# ------------------------------------------------------------------ I06 / I07
def tempo_atendimento(df: pd.DataFrame) -> pd.Series:
    return df["Tempo entre Picada e Atendimento"].value_counts().reindex(C.ORD_TEMPO, fill_value=0)


def pct_ate_3h(df: pd.DataFrame) -> tuple[float, float]:
    """(% sobre casos com tempo informado, % sobre todos os casos). I06."""
    t = df["Tempo entre Picada e Atendimento"]
    informados = (t != C.SEM_INFO).sum()
    ate3 = t.isin(C.ATE_3H).sum()
    return (ate3 / informados * 100 if informados else NAN,
            ate3 / len(df) * 100 if len(df) else NAN)


def soro_por_classificacao(df: pd.DataFrame) -> pd.DataFrame:
    """% de cada resposta de soroterapia dentro de cada classificação (linhas somam 100%)."""
    ct = pd.crosstab(df["Classificação do Caso"], df["Soroterapia Aplicada"])
    ct = ct.reindex(index=C.ORD_CLASSIFICACAO, columns=C.ORD_SORO, fill_value=0)
    ct = ct[ct.sum(axis=1) > 0]
    pct = ct.div(ct.sum(axis=1), axis=0) * 100
    return pct.join(ct.sum(axis=1).rename("n"))


def pct_moderado_grave(df: pd.DataFrame) -> float:
    return df["Classificação do Caso"].isin(["Moderado", "Grave"]).mean() * 100 if len(df) else NAN


def pct_soro_sim(df: pd.DataFrame) -> float:
    return (df["Soroterapia Aplicada"] == "Sim").mean() * 100 if len(df) else NAN


# ------------------------------------------------------------------ I08 / I09
def local_picada(df: pd.DataFrame) -> pd.Series:
    return df["Local da Picada"].value_counts()


def gravidade_por_local(df: pd.DataFrame) -> pd.DataFrame:
    ct = pd.crosstab(df["Local da Picada"], df["Classificação do Caso"])
    ct = ct.reindex(columns=C.ORD_CLASSIFICACAO, fill_value=0)
    return ct.loc[ct.sum(axis=1).sort_values(ascending=False).index]


def ocorrencia_por_municipio(oc: pd.DataFrame) -> pd.DataFrame:
    """Casos por município de ocorrência, separando moradores do próprio município."""
    ct = pd.crosstab(oc["Município de Ocorrência"], oc["Mesmo_município"])
    ct = ct.reindex(columns=["Mesmo município", "Outro município"], fill_value=0)
    ct["Total"] = ct.sum(axis=1)
    ct["% em outro município"] = ct["Outro município"] / ct["Total"] * 100
    return ct.sort_values("Total", ascending=False).reset_index().rename(
        columns={"Município de Ocorrência": "Município"})


# ------------------------------------------------------------------ I10 / I11
def taxas_incidencia(df: pd.DataFrame, f: Filtros, mun: pd.DataFrame) -> pd.DataFrame:
    """Incidência média anual por 100 mil hab., por município de residência.

    df deve estar filtrado por ano e estação, mas NÃO por município (a seleção de
    município é aplicada aqui). Usa só anos completos e a população do Censo 2022.
    taxa = casos ÷ nº de anos completos ÷ população × 100.000
    """
    n_anos = len(f.anos_completos)
    d = df[df["Ano"].isin(f.anos_completos)]
    linhas = []
    for _, m in mun[mun["Município"].isin(f.municipios)].iterrows():
        s = d[d[COL_RES] == m["Município"]]
        ped = int((s["Idade_anos"] < C.IDADE_PEDIATRICA).sum())
        pop, pop09 = m["Populacao"], m["Populacao_0a9"]
        linhas.append({
            "Município": m["Município"], "População": pop, "População 0-9": pop09,
            "Casos": len(s), "Casos < 10 anos": ped,
            "Incidência média anual": len(s) / n_anos / pop * 1e5 if n_anos else NAN,
            "Incidência pediátrica média anual":
                ped / n_anos / pop09 * 1e5 if (n_anos and pd.notna(pop09) and pop09 > 0) else NAN,
        })
    return pd.DataFrame(linhas)


def incidencia_conjunto(df: pd.DataFrame, f: Filtros, mun: pd.DataFrame) -> tuple[float, float]:
    """(incidência geral, incidência pediátrica) do conjunto filtrado.

    Pediátrica: numerador e denominador só com municípios que têm população 0-9
    informada (um município sem esse dado não entra em nenhum dos dois).
    """
    n_anos = len(f.anos_completos)
    sel = mun[mun["Município"].isin(f.municipios)]
    if n_anos == 0 or sel.empty:
        return NAN, NAN
    d = df[df["Ano"].isin(f.anos_completos)]
    geral = len(d) / n_anos / sel["Populacao"].sum() * 1e5

    sel09 = sel.dropna(subset=["Populacao_0a9"])
    d09 = d[d[COL_RES].isin(sel09["Município"]) & (d["Idade_anos"] < C.IDADE_PEDIATRICA)]
    ped = len(d09) / n_anos / sel09["Populacao_0a9"].sum() * 1e5 if len(sel09) else NAN
    return geral, ped


# ------------------------------------------------------------------ I12 / I13
def contagem(df: pd.DataFrame, coluna: str) -> pd.Series:
    return df[coluna].value_counts()


def faixa_sexo(df: pd.DataFrame) -> pd.DataFrame:
    ct = pd.crosstab(df["Faixa_etaria"], df["Sexo"]).reindex(C.FAIXAS_ETARIAS, fill_value=0)
    return ct[[c for c in ["Feminino", "Masculino"] if c in ct.columns]]


def gravidade_por_faixa(df: pd.DataFrame) -> pd.DataFrame:
    """% de casos moderados ou graves em cada faixa etária (denominador: todos os casos da faixa)."""
    g = df.assign(mg=df["Classificação do Caso"].isin(["Moderado", "Grave"])).groupby("Faixa_etaria")
    tab = pd.DataFrame({"Pct": g["mg"].mean() * 100, "n": g.size()}).reindex(C.FAIXAS_ETARIAS)
    return tab.dropna().reset_index()


def resumo_perfil(df: pd.DataFrame) -> dict:
    if df.empty:
        return {}
    return {
        "mediana_idade": df["Idade_anos"].median(),
        "pct_menor_10": (df["Idade_anos"] < C.IDADE_PEDIATRICA).mean() * 100,
        "pct_60_mais": (df["Idade_anos"] >= 60).mean() * 100,
        "pct_trabalho": (df["Acidente Relacionado ao Trabalho"] == "Sim").mean() * 100,
    }


def qualidade_dados(df: pd.DataFrame) -> pd.DataFrame:
    """% de 'Sem informação' nas variáveis-chave (seção 5 do notebook)."""
    cols = ["Tempo entre Picada e Atendimento", "Classificação do Caso", "Soroterapia Aplicada",
            "Local da Picada", "Raça/Cor", "Escolaridade", "Sexo"]
    return pd.DataFrame({"Variável": cols,
                         "Sem informação (%)": [round((df[c] == C.SEM_INFO).mean() * 100, 1) for c in cols]})
