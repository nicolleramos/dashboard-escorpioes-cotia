"""Aba Atendimento: rapidez do atendimento, gravidade e uso de soro."""
import streamlit as st

import config as C
import graficos as G
import indicadores as ind
import visual as V
from dados import Contexto
from formatacao import fmt_int, fmt_pct


def render(ctx: Contexto) -> None:
    df = ctx.filtrado()
    p3_inf, _ = ind.pct_ate_3h(df)
    cls = df["Classificação do Caso"].value_counts()
    obitos = int((df["Evolução do Caso"] == "Óbito por acidente por animal peçonhento").sum())

    st.markdown("## Como foi o atendimento?")
    st.write("A maioria das picadas causa **dor forte, vermelhidão e inchaço** no local e melhora com "
             "atendimento simples. O **soro antiescorpiônico** só é usado nos casos moderados e graves, "
             "por indicação médica, no hospital.")

    leves = cls.get("Leve", 0) / len(df) * 100 if len(df) else float("nan")
    V.linha_de_cartoes([
        V.cartao(fmt_pct(p3_inf, 0), "atendidos em até 3 horas", "Entre os casos com horário informado."),
        V.cartao(fmt_pct(leves, 0), "dos casos foram leves", "Dor e inchaço só no local da picada."),
        V.cartao(fmt_pct(ind.pct_soro_sim(df), 1), "precisaram de soro", "Aplicado só no hospital."),
        V.cartao(fmt_int(obitos), "mortes pela picada no período", "Raras, mas possíveis. Crianças e idosos correm mais risco."),
    ])

    col_a, col_b = st.columns(2, gap="large")
    with col_a:
        t = ind.tempo_atendimento(df)
        V.titulo_grafico("Quanto tempo as pessoas levaram para ser atendidas",
                         f"<b>{fmt_pct(p3_inf, 0)}</b> dos casos com horário informado foram atendidos em até 3 horas "
                         f"(barras em cor mais forte). O ideal é procurar ajuda <b>logo após a picada</b>.")
        G.mostrar(G.fig_tempo(t), "g15_tempo_atendimento",
                  t.rename(index=C.ROTULO_TEMPO).rename("Casos").rename_axis("Tempo até o atendimento").reset_index())
    with col_b:
        V.titulo_grafico("Gravidade dos casos",
                         "Quase todos os casos foram leves. <b>Leve</b>: dor e inchaço só no local. <b>Moderado</b>: "
                         "sintomas no corpo, como vômito e suor. <b>Grave</b>: risco à vida, exige atendimento rápido.")
        G.mostrar(G.fig_gravidade(cls), "g16_gravidade",
                  cls.reindex(C.ORD_CLASSIFICACAO, fill_value=0).rename("Casos").rename_axis("Gravidade").reset_index())

    soro = ind.soro_por_classificacao(df)
    leitura = ""
    if "Grave" in soro.index:
        leitura = (f"Nos casos graves, <b>{fmt_pct(soro.loc['Grave', 'Sim'], 0)}</b> receberam soro; nos leves, "
                   f"{fmt_pct(soro.loc['Leve', 'Sim'], 0) if 'Leve' in soro.index else '—'}. O soro é reservado a quem precisa.")
    V.titulo_grafico("Uso de soro conforme a gravidade do caso", leitura)
    G.mostrar(G.fig_soro(soro), "g17_soro_gravidade",
              soro.rename(columns={"Sim": "% recebeu soro", "Não": "% não recebeu", "n": "Casos"})
                  .rename_axis("Gravidade").reset_index().round(1),
              "Registro administrativo: não avalia se o tratamento foi adequado.")

    V.mensagem("Não espere os sintomas piorarem. Procure a <b>unidade de saúde mais próxima</b> logo após a picada: "
               "a equipe avalia se é preciso observar ou aplicar soro.", "O que isso significa")
