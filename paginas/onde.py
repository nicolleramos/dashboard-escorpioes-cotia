"""Aba Onde acontece: mapa, taxa por cidade e destaque para a cidade escolhida."""
import streamlit as st

import config as C
import graficos as G
import indicadores as ind
import visual as V
from dados import Contexto
from formatacao import fmt_dec, fmt_int


def render(ctx: Contexto) -> None:
    f = ctx.f
    foco = ctx.foco
    st.markdown("## Em quais cidades acontecem as picadas?")
    st.write("O painel reúne **13 cidades** da região de Cotia e da Grande São Paulo. Como as cidades têm "
             "tamanhos muito diferentes, comparamos de dois jeitos: o **total de casos** (mapa) e a **taxa a cada "
             "100 mil moradores**, que mostra o risco de forma justa entre cidades grandes e pequenas.")

    oc = ind.ocorrencia_por_municipio(ctx.filtrado_ocorrencia())
    taxas = ind.taxas_incidencia(ctx.filtrado(municipio=False), f, ctx.municipios)
    inc_reg, inc_ped_reg = ind.incidencia_conjunto(ctx.filtrado(municipio=False), f, ctx.municipios)

    # ---------------------------------------------------------------- destaque da cidade
    if foco in set(taxas["Município"]) and f.anos_completos:
        lin = taxas.set_index("Município").loc[foco]
        tx = lin["Incidência média anual"]
        comp = "acima" if tx > inc_reg else "abaixo"
        ranking = taxas.sort_values("Incidência média anual", ascending=False)["Município"].tolist()
        pos = ranking.index(foco) + 1
        V.mensagem(
            f"<b>{fmt_int(lin['Casos'])}</b> moradores de {foco} tiveram picadas registradas nos anos completos "
            f"selecionados. Isso dá <b>{fmt_dec(tx, 1)} casos por ano a cada 100 mil moradores</b> — "
            f"{comp} da média da região ({fmt_dec(inc_reg, 1)}). {foco} ocupa a <b>{pos}ª posição</b> entre "
            f"{len(ranking)} cidades.", f"Destaque: {foco}")

    col_a, col_b = st.columns([1, 1], gap="large")
    with col_a:
        V.titulo_grafico("Mapa: onde as picadas aconteceram",
                         "Quanto maior o círculo, mais casos. Entre parênteses, o total de casos na cidade.")
        estilo = C.MAPA_ESCURO if st.context.theme.type == "dark" else C.MAPA_CLARO
        st.plotly_chart(G.fig_mapa(oc, foco, estilo), width="stretch", key="g07_mapa",
                        config={"displaylogo": False, "scrollZoom": False})
        st.caption("Posição aproximada do centro de cada cidade. Conta o local da picada, que pode ser diferente da "
                   "cidade onde a pessoa mora. Só os filtros de ano e estação se aplicam.")
    with col_b:
        V.titulo_grafico("Risco por cidade: casos a cada 100 mil moradores")
        modo = st.radio("Mostrar a taxa para:", ["Todas as idades", "Crianças de 0 a 9 anos"],
                        horizontal=True, key="modo_incidencia")
        col = "Incidência média anual" if modo == "Todas as idades" else "Incidência pediátrica média anual"
        media = inc_reg if modo == "Todas as idades" else inc_ped_reg
        topo = taxas.dropna(subset=[col]).sort_values(col, ascending=False)
        leitura = ""
        if not topo.empty and f.anos_completos:
            leitura = (f"<b>{topo.iloc[0]['Município']}</b> tem a maior taxa: {fmt_dec(topo.iloc[0][col], 1)} "
                       f"casos por ano a cada 100 mil {'moradores' if modo == 'Todas as idades' else 'crianças'}.")
        if leitura:
            st.markdown(f'<p class="grafico-leitura">{leitura} A barra em cor mais forte é {foco}; a cinza, a média da região.</p>',
                        unsafe_allow_html=True)
        if not f.anos_completos:
            st.info("A taxa usa apenas anos completos. Selecione ao menos um ano completo no filtro.")
        tab = taxas[["Município", "População", "Casos", "Incidência média anual",
                     "Casos < 10 anos", "Incidência pediátrica média anual"]].rename(columns={
            "Incidência média anual": "Casos/ano por 100 mil", "Casos < 10 anos": "Casos em crianças (0–9)",
            "Incidência pediátrica média anual": "Casos/ano por 100 mil crianças"}).round(2)
        G.mostrar(G.fig_incidencia(taxas, col, media, foco), "g08_taxa_por_cidade", tab,
                  "Usa a população do Censo 2022 e só anos completos. Cidades com poucos casos podem variar "
                  "bastante de um ano para outro.")

    with st.expander("Pessoas picadas fora da cidade onde moram"):
        V.titulo_grafico("Casos por cidade onde a picada aconteceu",
                         "Mostra quantas picadas em cada cidade foram em moradores dela e quantas em visitantes "
                         "(trabalho, estudo, passeio).")
        G.mostrar(G.fig_ocorrencia(oc), "g09_ocorrencia_municipio",
                  oc.rename(columns={"Mesmo município": "Moradores", "Outro município": "Visitantes",
                                     "% em outro município": "% visitantes"}).round(1))
