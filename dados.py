"""Leitura dos dados e aplicação dos filtros.

Os quatro CSVs em `dados/` são os mesmos que alimentavam o Power BI
(gerados na seção 14 do notebook): casos_tratados, clima, calendario e
municipios. Separador `;`, decimal `,`, codificação UTF-8 com BOM.
"""
from __future__ import annotations

from dataclasses import dataclass

import pandas as pd
import streamlit as st

import config as C

COL_RES = "Município de Residência"
COL_OCO = "Município de Ocorrência"


def _ler(nome: str) -> pd.DataFrame:
    return pd.read_csv(C.PASTA_DADOS / nome, sep=";", decimal=",", encoding="utf-8-sig")


@st.cache_data(show_spinner="Carregando dados…")
def carregar_dados():
    """Lê e tipa os quatro arquivos. O resultado fica em cache."""
    casos = _ler(C.ARQ_CASOS)
    for col in ["Data da Notificação", "Data do Acidente", "Data do Óbito"]:
        casos[col] = pd.to_datetime(casos[col], format="%Y-%m-%d", errors="coerce")
    clima = _ler(C.ARQ_CLIMA)
    clima["Data"] = pd.to_datetime(clima["Data"], format="%Y-%m-%d", errors="coerce")
    calendario = _ler(C.ARQ_CALENDARIO)
    calendario["Data"] = pd.to_datetime(calendario["Data"], format="%Y-%m-%d", errors="coerce")
    municipios = _ler(C.ARQ_MUNICIPIOS)
    return casos, clima, calendario, municipios


@dataclass
class Filtros:
    """Seleção feita na barra lateral (lista vazia = 'Todos' já foi resolvida)."""
    anos: list[int]
    municipios: list[str]
    estacoes: list[str]
    anos_disponiveis: list[int]
    anos_completos_base: list[int]

    @property
    def anos_completos(self) -> list[int]:
        """Anos selecionados que estão completos (usados em médias e taxas)."""
        return [a for a in self.anos if a in self.anos_completos_base]

    @property
    def filtro_ativo(self) -> bool:
        return (set(self.anos) != set(self.anos_disponiveis)
                or len(self.municipios) != self._n_mun
                or len(self.estacoes) != len(C.ESTACOES))

    _n_mun: int = 0


@dataclass
class Contexto:
    """Tudo o que as páginas precisam: dados já recortados + filtros."""
    casos: pd.DataFrame        # recorte por RESIDÊNCIA (13 municípios), sem filtros
    ocorrencias: pd.DataFrame  # recorte por OCORRÊNCIA, sem filtros
    clima: pd.DataFrame
    municipios: pd.DataFrame
    f: Filtros
    foco: str = "Cotia"          # cidade destacada nos gráficos
    rotulo_parcial: str = ""     # ex.: "(até ago.)" para o ano incompleto
    ultima_data: pd.Timestamp | None = None

    def filtro_resumo(self) -> str:
        """Frase com os filtros ativos ('' quando nada foi filtrado)."""
        f, partes = self.f, []
        if set(f.anos) != set(f.anos_disponiveis):
            partes.append("anos " + ", ".join(map(str, sorted(f.anos))))
        if len(f.municipios) != f._n_mun:
            partes.append("moradores de " + ", ".join(f.municipios))
        if len(f.estacoes) != len(C.ESTACOES):
            partes.append("estação: " + ", ".join(e.lower() for e in f.estacoes))
        return "; ".join(partes)

    def filtrado(self, *, municipio: bool = True, ano: bool = True, estacao: bool = True) -> pd.DataFrame:
        """Casos (residência) com os filtros escolhidos."""
        return _aplicar(self.casos, self.f, COL_RES, municipio, ano, estacao)

    def filtrado_ocorrencia(self) -> pd.DataFrame:
        """Casos por município de ocorrência: só ano e estação (ficha do indicador I09)."""
        return _aplicar(self.ocorrencias, self.f, COL_OCO, False, True, True)


def _aplicar(df, f: Filtros, col_mun: str, municipio: bool, ano: bool, estacao: bool) -> pd.DataFrame:
    mask = pd.Series(True, index=df.index)
    if municipio:
        mask &= df[col_mun].isin(f.municipios)
    if ano:
        mask &= df["Ano"].isin(f.anos)
    if estacao:
        mask &= df["Estacao"].isin(f.estacoes)
    return df[mask]


def montar_contexto(casos, clima, calendario, municipios, f_parcial) -> Contexto:
    """Monta o contexto a partir das seleções (anos, municipios, estacoes) da barra lateral."""
    anos_disp = sorted(casos["Ano"].unique().tolist())
    completos = sorted(calendario.loc[calendario["Ano_completo"], "Ano"].unique().tolist())
    f = Filtros(
        anos=f_parcial["anos"] or anos_disp,
        municipios=f_parcial["municipios"] or municipios["Município"].tolist(),
        estacoes=f_parcial["estacoes"] or C.ESTACOES,
        anos_disponiveis=anos_disp,
        anos_completos_base=completos,
    )
    f._n_mun = len(municipios)
    return Contexto(
        casos=casos[casos["Residência_no_recorte"]],
        ocorrencias=casos[casos["Ocorrência_no_recorte"]],
        clima=clima, municipios=municipios, f=f,
    )
