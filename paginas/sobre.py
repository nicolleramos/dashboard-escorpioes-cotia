"""Aba Sobre o projeto: contexto, equipe, fontes, glossário e métodos."""
import pandas as pd
import streamlit as st

import config as C
import indicadores as ind
import visual as V
from catalogo import CATALOGO
from dados import Contexto
from formatacao import fmt_int


def render(ctx: Contexto) -> None:
    casos = ctx.casos
    st.markdown("## Sobre o projeto")

    col_a, col_b = st.columns([3, 2], gap="large")
    with col_a:
        st.markdown("### Por que este painel existe")
        st.write(
            "Os acidentes com escorpião são hoje os **acidentes com animais peçonhentos mais comuns no Brasil**, "
            "e o número de casos cresce ano após ano, sobretudo nas cidades. O escorpião-amarelo se adaptou bem à vida "
            "urbana: encontra abrigo em entulho e esgoto e comida nas baratas.\n\n"
            "Este painel nasceu no **Projeto Integrador** da **Fatec Cotia**. A proposta inicial era olhar para "
            "**Cotia**; como a base de dados traz também as cidades vizinhas, ampliamos a análise para "
            f"**{len(ctx.municipios)} cidades** da região, sem perder o destaque para Cotia.\n\n"
            "O objetivo é transformar registros oficiais de saúde em informação **clara e útil** para a população: "
            "saber quando o risco é maior, quem precisa de mais cuidado e como agir.")
        st.markdown("### Perguntas que o painel responde")
        st.markdown(
            "1. **Os casos estão aumentando?** → aba Início\n"
            "2. **Em que época do ano há mais picadas? O clima influencia?** → aba Quando acontece\n"
            "3. **Quais cidades têm mais casos e maior risco?** → aba Onde acontece\n"
            "4. **Quem é mais picado e quem corre mais risco?** → aba Quem é picado\n"
            "5. **O atendimento é rápido? Quantos casos são graves?** → aba Atendimento")
    with col_b:
        st.markdown(f'<div style="text-align:center;margin:1rem 0">'
                    f'{V.logo_html("logo_fatec", 64, "Fatec Cotia")}&nbsp;&nbsp;&nbsp;{V.logo_html("logo_cps", 64, "Centro Paula Souza")}</div>',
                    unsafe_allow_html=True)
        st.markdown("### Quem fez")
        linhas = [f"**{C.PROJETO}** · {C.INSTITUICAO}"]
        if C.CURSO:
            linhas.append(f"Curso: {C.CURSO}")
        linhas.append(f"**{C.EQUIPE}**: tratamento dos dados, cálculo dos indicadores e construção deste painel.")
        linhas.append("**Equipe 1**: coleta e organização da base de dados.")
        if C.INTEGRANTES:
            linhas.append("Integrantes: " + ", ".join(C.INTEGRANTES) + ".")
        if C.ORIENTADOR:
            linhas.append(f"Orientação: {C.ORIENTADOR}.")
        st.markdown("\n\n".join(linhas))
        st.markdown("### De onde vêm os dados")
        st.markdown(
            f"- **Casos:** {C.FONTE_PRIMARIA}. Todo acidente com escorpião atendido deve ser notificado.\n"
            f"- **População:** {C.FONTE_POP}.\n"
            f"- **Clima:** {C.FONTE_CLIMA}.\n"
            f"- **Versão da base:** {C.VERSAO_BASE}.")

    st.markdown("### Como fizemos")
    passos = [("1. Coleta", "Registros do SINAN, população do IBGE e clima diário do INMET."),
              ("2. Limpeza", "Padronização de datas, idades e cidades; campos vazios marcados como “sem informação”."),
              ("3. Indicadores", "13 indicadores definidos com fórmula, unidade e limitações (veja abaixo)."),
              ("4. Painel", "Gráficos com linguagem simples, cores acessíveis e tabelas com os números.")]
    for col, (titulo, texto) in zip(st.columns(4), passos):
        col.markdown(V.cartao(titulo, "", texto).replace('class="numero"', 'class="numero" style="font-size:1.2rem"'),
                     unsafe_allow_html=True)

    st.markdown("### Glossário")
    st.markdown(
        "- **Caso registrado (notificação):** cada atendimento de picada de escorpião informado ao sistema de saúde. "
        "Não é a contagem de escorpiões encontrados.\n"
        "- **Taxa a cada 100 mil moradores (incidência):** número de casos por ano dividido pela população, vezes 100 mil. "
        "Permite comparar cidades grandes e pequenas.\n"
        "- **Caso leve / moderado / grave:** leve = dor e sintomas só no local; moderado = sintomas no corpo (vômito, suor, "
        "agitação); grave = risco à vida.\n"
        "- **Soro antiescorpiônico:** remédio aplicado no hospital que neutraliza o veneno; usado só em casos moderados e graves.\n"
        "- **Ano incompleto:** o último ano ainda não terminou; por isso não é comparado com os anos completos.\n"
        "- **Mediana:** valor do meio — metade das pessoas está abaixo e metade acima.")

    st.markdown("### Cuidados ao interpretar")
    st.markdown(
        "- Mais registros não provam que há mais escorpiões: podem refletir mais procura por atendimento e melhor registro.\n"
        "- Clima e picadas andam juntos, mas isso não prova causa; o clima é medido para a região, não para cada cidade.\n"
        "- A população do Censo 2022 é usada para todos os anos; cidades com poucos casos têm taxas instáveis.\n"
        "- Os dados descrevem quem foi atendido e registrado; casos não atendidos não aparecem.")

    # ---------------------------------------------------------------- detalhes técnicos
    with st.expander("Detalhes técnicos: recorte, indicadores e qualidade dos dados"):
        st.markdown(
            f"- **Unidade de análise:** notificação de acidente por escorpião.\n"
            f"- **Recorte:** {len(ctx.municipios)} municípios, por município de **residência** "
            f"(a incidência usa sempre a residência, porque a população é de quem mora na cidade).\n"
            f"- **Notificações no recorte:** {fmt_int(len(casos))}, de {casos['Ano'].min()} a {casos['Ano'].max()} "
            f"(último ano parcial, até {casos['Data do Acidente'].max():%d/%m/%Y}).\n"
            f"- **Anos completos** (usados em médias e taxas): {ctx.f.anos_completos_base[0]}–{ctx.f.anos_completos_base[-1]}.\n"
            "- **Filtros:** cidade = município de residência (não se aplica ao clima nem ao mapa); ano: médias e taxas usam só "
            "anos completos; estação: pelo mês do acidente.\n"
            "- A população de 0 a 9 anos de Cotia (38.011) foi informada pela Equipe 2; a fonte ainda deve ser confirmada.")
        st.markdown("**Ficha dos indicadores**")
        st.dataframe(pd.DataFrame(CATALOGO), hide_index=True, width="stretch",
                     column_config={"Fórmula": st.column_config.TextColumn(width="large"),
                                    "Limitações": st.column_config.TextColumn(width="large")})
        st.markdown("**Qualidade dos dados** (% de registros sem a informação)")
        st.dataframe(ind.qualidade_dados(casos), hide_index=True, width="stretch")
