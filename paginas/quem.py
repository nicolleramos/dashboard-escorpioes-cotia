"""Aba Quem é picado: idade, sexo, gravidade por idade e parte do corpo."""
import streamlit as st

import config as C
import graficos as G
import indicadores as ind
import visual as V
from dados import Contexto
from formatacao import fmt_dec, fmt_int, fmt_pct


def render(ctx: Contexto) -> None:
    df = ctx.filtrado()
    r = ind.resumo_perfil(df)
    st.markdown("## Quem são as pessoas picadas?")
    st.write("Qualquer pessoa pode ser picada, mas **crianças e idosos** correm mais risco de ter um quadro grave, "
             "porque o veneno age mais forte em corpos menores ou mais frágeis.")

    grav = ind.gravidade_por_faixa(df)
    crianca = grav[grav["Faixa_etaria"].isin(["0-4", "5-9"])]
    adulto = grav[~grav["Faixa_etaria"].isin(["0-4", "5-9", "10-14"])]
    pct_cri = (crianca["Pct"] * crianca["n"]).sum() / crianca["n"].sum() if crianca["n"].sum() else float("nan")
    pct_adu = (adulto["Pct"] * adulto["n"]).sum() / adulto["n"].sum() if adulto["n"].sum() else float("nan")

    V.linha_de_cartoes([
        V.cartao(f"{fmt_dec(r['mediana_idade'], 0)} anos", "idade mais comum (mediana)",
                 "Metade das pessoas picadas tinha menos que essa idade."),
        V.cartao(fmt_pct(r["pct_menor_10"], 0), "eram crianças de 0 a 9 anos",
                 "Grupo com maior risco de complicações."),
        V.cartao(fmt_pct(r["pct_60_mais"], 0), "tinham 60 anos ou mais", ""),
        V.cartao(fmt_pct(r["pct_trabalho"], 0), "foram picadas trabalhando",
                 "Ex.: construção, jardinagem, limpeza."),
    ])

    col_a, col_b = st.columns(2, gap="large")
    with col_a:
        tab = ind.faixa_sexo(df)
        homens = tab["Masculino"].sum() if "Masculino" in tab.columns else 0
        leitura = (f"Homens são <b>{fmt_pct(homens / tab.values.sum() * 100, 0)}</b> dos casos. A maior parte "
                   f"das picadas acontece entre 20 e 49 anos, idades de mais atividade fora de casa e no trabalho."
                   if tab.values.sum() else "")
        V.titulo_grafico("Casos por idade e sexo", leitura)
        G.mostrar(G.fig_faixa_sexo(tab), "g10_idade_sexo", tab.rename_axis("Idade").reset_index())
    with col_b:
        leitura = ""
        if pct_adu and pct_adu > 0:
            leitura = (f"Entre crianças de 0 a 9 anos, <b>{fmt_pct(pct_cri, 0)}</b> dos casos foram moderados ou graves "
                       f"— cerca de <b>{fmt_dec(pct_cri / pct_adu, 1)} vezes</b> mais que entre pessoas com 15 anos ou mais ({fmt_pct(pct_adu, 0)}).")
        V.titulo_grafico("Quanto mais nova a criança, maior o risco de um caso sério", leitura)
        G.mostrar(G.fig_gravidade_faixa(grav), "g11_gravidade_idade",
                  grav.rename(columns={"Faixa_etaria": "Idade", "Pct": "% moderados ou graves", "n": "Casos"}).round(1),
                  "Porcentagem sobre todos os casos de cada faixa de idade.")

    V.mensagem("Criança picada por escorpião deve ser levada <b>imediatamente</b> ao pronto-socorro, "
               "mesmo que pareça bem. Os sintomas graves podem surgir nas primeiras horas.", "Atenção com as crianças")

    # ---------------------------------------------------------------- corpo
    corpo = df["Local da Picada"].map(C.GRUPO_CORPO).value_counts()
    validos = corpo.drop(C.SEM_INFO, errors="ignore")
    leitura = ""
    if validos.sum():
        mp = validos.reindex(["Mãos e dedos", "Pés e dedos"]).fillna(0).sum() / validos.sum() * 100
        leitura = (f"<b>{fmt_pct(mp, 0)}</b> das picadas (com local informado) foram em <b>mãos ou pés</b>: "
                   f"geralmente ao calçar um sapato, pegar uma roupa ou mexer em objetos guardados.")
    V.titulo_grafico("Em que parte do corpo as pessoas foram picadas", leitura)
    G.mostrar(G.fig_barras_h(corpo), "g12_parte_do_corpo",
              corpo.rename("Casos").rename_axis("Parte do corpo").reset_index())

    with st.expander("Mais detalhes: cor/raça e escolaridade"):
        st.caption("Muitos registros não têm essa informação (barras cinza), por isso estes dados devem ser lidos com cuidado.")
        c1, c2 = st.columns(2, gap="large")
        with c1:
            V.titulo_grafico("Casos por cor ou raça")
            s = ind.contagem(df, "Raça/Cor")
            G.mostrar(G.fig_barras_h(s), "g13_raca_cor", s.rename("Casos").rename_axis("Cor/raça").reset_index())
        with c2:
            V.titulo_grafico("Casos por escolaridade")
            s = ind.contagem(df, "Escolaridade")
            G.mostrar(G.fig_barras_h(s), "g14_escolaridade", s.rename("Casos").rename_axis("Escolaridade").reset_index())
        st.caption("Estes números descrevem quem foi registrado, não o risco de cada grupo.")
