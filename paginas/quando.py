"""Aba Quando acontece: meses, estações e clima."""
import streamlit as st

import config as C
import graficos as G
import indicadores as ind
import visual as V
from dados import Contexto
from formatacao import fmt_dec, fmt_int, fmt_pct


def render(ctx: Contexto) -> None:
    f = ctx.f
    df = ctx.filtrado()
    st.markdown("## Em que época do ano acontecem mais picadas?")
    st.write("Escorpiões ficam mais ativos no **calor**, quando saem dos esconderijos para procurar comida "
             "(principalmente baratas) e para se reproduzir. As **chuvas** também os tiram de bueiros, ralos e "
             "galerias. Os gráficos abaixo mostram se isso aparece nos registros da região.")

    # ---------------------------------------------------------------- meses
    media = ind.media_mensal(df, f)
    leitura = ""
    if not media.empty and media["Media"].notna().any():
        mx, mn = media.loc[media["Media"].idxmax()], media.loc[media["Media"].idxmin()]
        leitura = (f"<b>{C.MESES_LONGOS[int(mx['Mes']) - 1].capitalize()}</b> é o mês com mais picadas "
                   f"(em média {fmt_dec(mx['Media'], 0)} casos), e <b>{C.MESES_LONGOS[int(mn['Mes']) - 1]}</b>, "
                   f"o com menos ({fmt_dec(mn['Media'], 0)}). Barras em cor mais forte estão acima da média do ano.")
    V.titulo_grafico("Média de casos em cada mês do ano", leitura)
    if not f.anos_completos:
        st.info("A média por mês usa apenas anos completos. Selecione ao menos um ano completo no filtro.")
    tab_mes = media[["Mes_nome", "Estacao", "Media"]].rename(
        columns={"Mes_nome": "Mês", "Estacao": "Estação", "Media": "Casos por mês (média)"}).round(1)
    G.mostrar(G.fig_media_mensal(media), "g02_media_mensal", tab_mes,
              "Média dos anos completos. Mostra quando as picadas foram registradas, não a causa.")

    col_a, col_b = st.columns([1, 1], gap="large")
    with col_a:
        est = ind.casos_por_estacao(df)
        leitura = ""
        if not est.empty:
            quentes = est[est["Estacao"].isin(["Primavera", "Verão"])]["Pct"].sum()
            leitura = f"Primavera e verão juntos concentram <b>{fmt_pct(quentes, 0)}</b> dos casos."
        V.titulo_grafico("Casos por estação do ano", leitura)
        G.mostrar(G.fig_estacao(est), "g03_casos_por_estacao",
                  est.rename(columns={"Estacao": "Estação", "Pct": "%"}).round(1),
                  "Verão: dez–fev · outono: mar–mai · inverno: jun–ago · primavera: set–nov.")

    # ---------------------------------------------------------------- clima
    d = ind.clima_diario(ctx.casos, ctx.clima, f)
    with col_b:
        if d.empty:
            st.warning("Não há dados de clima para o período escolhido.")
            return
        faixa = ind.casos_por_faixa_temperatura(d)
        leitura = ""
        if len(faixa) >= 2:
            fria, quente = faixa.iloc[0], faixa.iloc[-1]
            if fria["Media"] > 0:
                leitura = (f"Em dias com mais de 25 °C há, em média, <b>{fmt_dec(quente['Media'] / fria['Media'], 1)} vezes</b> "
                           f"mais picadas do que em dias com até 16 °C.")
        V.titulo_grafico("Picadas por dia conforme a temperatura", leitura)
        G.mostrar(G.fig_faixa_temperatura(faixa), "g04_casos_temperatura",
                  faixa.assign(Faixa_temp=faixa["Faixa_temp"].map(C.ROTULO_FAIXA_TEMP)).rename(
                      columns={"Faixa_temp": "Temperatura", "Media": "Casos por dia (média)", "Dias": "Dias medidos"}).round(2),
                  "Temperatura medida pelo INMET para a região; vale para todas as cidades.")

    casos_mes = ind.media_mensal(ctx.filtrado(municipio=False), f)
    cm = ind.clima_por_mes(d, casos_mes)
    V.titulo_grafico("Chuva e picadas ao longo do ano",
                     "As picadas aumentam a partir de setembro, com a volta do calor e das chuvas, e diminuem no outono e no "
                     "inverno, quando o tempo fica mais frio e seco.")
    G.mostrar(G.fig_clima_mes(cm), "g05_clima_casos_mes",
              cm.rename(columns={"Mes_nome": "Mês", "Media": "Casos por mês (média)",
                                 "Chuva_media_mm": "Chuva (mm por dia)"}).drop(columns="Mes").round(1),
              "Dois gráficos separados com os mesmos meses, para comparar sem misturar escalas. "
              "O filtro de cidade não se aplica (o clima é regional).")

    V.mensagem("O calor e a chuva <b>acompanham</b> o aumento de picadas, mas isso não prova que são a única causa. "
               "Na prática: <b>redobre os cuidados de outubro a março</b>.", "O que isso significa")

    # ---------------------------------------------------------------- para especialistas
    with st.expander("Para especialistas: testes estatísticos (Spearman e Mann-Whitney)"):
        st.write("Cada dia da série do INMET recebe o número de casos do dia (0 se não houve). Entram só os dias "
                 "com medição válida. Usamos a correlação de Spearman (variáveis assimétricas; contagem de casos) e o "
                 "teste de Mann-Whitney para comparar o clima de dias com e sem caso.")
        tab = ind.testes_clima(d)
        if tab.empty:
            st.info("Poucos dias para calcular os testes com os filtros atuais.")
        else:
            exib = tab.copy()
            exib["p (rho)"] = exib["p (rho)"].map(ind.fmt_p)
            exib["p (Mann-Whitney)"] = exib["p (Mann-Whitney)"].map(ind.fmt_p)
            st.dataframe(exib, hide_index=True, width="stretch")
            st.caption("Correlação não indica causa; o clima regional pode não representar cada cidade.")
            nomes = {"Temperatura média (°C)": "Temp_media_C", "Umidade relativa (%)": "Umidade_pct",
                     "Precipitação (mm)": "Chuva_mm"}
            escolha = st.selectbox("Variável do histograma", list(nomes), key="var_hist_clima")
            G.mostrar(G.fig_hist_clima(d, nomes[escolha], escolha), "g06_histograma_clima")
