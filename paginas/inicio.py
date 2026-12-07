"""Aba Início: o que é o painel, números principais e a evolução ao longo dos anos."""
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

    # ---------------------------------------------------------------- abertura
    st.markdown(
        f'<div class="hero"><div class="texto">'
        f'<div class="selo">Saúde pública · Cotia e região</div>'
        f'<h1>Picadas de <span class="destaque">escorpião</span> na região de Cotia e Grande São Paulo</h1>'
        f'<p>Veja <b>quando</b>, <b>onde</b> e <b>com quem</b> os acidentes com escorpião acontecem, a partir dos '
        f'registros oficiais de saúde de {min(f.anos_disponiveis)} a {max(f.anos_disponiveis)}, e saiba '
        f'<b>como se prevenir</b> e <b>o que fazer</b> em caso de picada.</p></div>'
        f'<img src="data:image/png;base64,{V.imagem_base64(str(C.FOTO_ESCORPIAO))}" '
        f'alt="Foto de um escorpião amarelado com a cauda erguida"></div>', unsafe_allow_html=True)

    st.markdown(
        f'<div class="alerta" role="alert"><h4>{V.icone("alerta", 26)} Foi picado por um escorpião?</h4>'
        f'Lave o local com água e sabão e <b>procure atendimento de saúde imediatamente</b>, principalmente '
        f'se for criança ou idoso. Em emergência, ligue {V.icone("telefone", 22)} '
        f'<span class="telefone">{C.TEL_SAMU}</span> (SAMU). '
        f'Veja todos os cuidados na aba <b>Prevenção e primeiros socorros</b>.</div>',
        unsafe_allow_html=True)

    # ---------------------------------------------------------------- números principais
    serie = ind.casos_por_ano(ctx.filtrado(ano=False), f.anos_disponiveis)
    completos = [a for a in f.anos_completos_base if serie.get(a, 0) > 0]
    p3, _ = ind.pct_ate_3h(df)
    corpo = df["Local da Picada"].map(C.GRUPO_CORPO)
    validos = corpo[corpo != C.SEM_INFO]
    pct_maos_pes = validos.isin(["Mãos e dedos", "Pés e dedos"]).mean() * 100 if len(validos) else float("nan")
    mes_tab = ind.media_mensal(df, f)

    cartoes = [V.cartao(fmt_int(len(df)), "casos registrados",
                        f"Picadas de moradores de {len(f.municipios)} cidades da região.", "casos")]
    if len(completos) >= 2 and serie[completos[0]] > 0:
        a0, a1 = completos[0], completos[-1]
        razao = serie[a1] / serie[a0]
        cartoes.append(V.cartao(f"{fmt_dec(razao, 1)}×", f"mais casos em {a1} do que em {a0}",
                                f"Foram {fmt_int(serie[a0])} em {a0} e {fmt_int(serie[a1])} em {a1}.", "alta"))
    quentes = df["Mes"].isin([10, 11, 12, 1, 2, 3])
    if len(df) and set(f.estacoes) == set(C.ESTACOES):
        cartoes.append(V.cartao(fmt_pct(quentes.mean() * 100, 0), "das picadas de outubro a março",
                                "Meses de calor e chuva: redobre os cuidados.", "sol"))
    cartoes.append(V.cartao(fmt_pct(pct_maos_pes, 0), "das picadas foram em mãos ou pés",
                            "Sacuda sapatos e roupas e use luvas ao mexer em entulho.", "mao"))
    cartoes.append(V.cartao(fmt_pct(p3, 0), "foram atendidos em até 3 horas",
                            "Quanto mais rápido o atendimento, menor o risco.", "relogio"))
    V.linha_de_cartoes(cartoes)

    # ---------------------------------------------------------------- evolução
    st.markdown("## Os casos estão aumentando?")
    leitura = ""
    if len(completos) >= 2:
        a0, a1 = completos[0], completos[-1]
        leitura = (f"Entre {a0} e {a1}, o número de picadas registradas passou de <b>{fmt_int(serie[a0])}</b> "
                   f"para <b>{fmt_int(serie[a1])}</b> por ano.")
    parcial = [a for a in f.anos_disponiveis if a not in f.anos_completos_base]
    if parcial:
        leitura += (f" A barra cinza de {parcial[0]} ainda está incompleta (dados {ctx.rotulo_parcial.strip('()')}) "
                    f"e não deve ser comparada com os outros anos.")
    V.titulo_grafico("Casos de picada de escorpião registrados por ano", leitura)
    tabela = serie.rename("Casos").rename_axis("Ano").reset_index()
    G.mostrar(G.fig_casos_por_ano(serie, f.anos_completos_base, f.anos,
                                  set(f.anos) != set(f.anos_disponiveis), ctx.rotulo_parcial),
              "g01_casos_por_ano", tabela,
              "Os filtros de cidade e estação valem para este gráfico; o filtro de ano apenas destaca as barras.")

    V.mensagem(
        "Mais registros não significam, necessariamente, mais escorpiões. O aumento pode vir também de "
        "<b>mais pessoas procurando atendimento</b> e de <b>melhor registro dos casos</b> pelos serviços de saúde. "
        "Ainda assim, a tendência de alta mostra que o problema merece atenção.",
        "Como interpretar")

    # ---------------------------------------------------------------- guia
    st.markdown("## Como usar este painel")
    c1, c2, c3 = st.columns(3)
    c1.markdown("**1. Navegue pelas abas** acima: cada uma responde a uma pergunta — *quando*, *onde*, "
                "*quem* e *como é o atendimento*.")
    c2.markdown("**2. Filtre os dados** pelo menu lateral (botão **›** no canto superior esquerdo): "
                "escolha anos, cidade ou estação do ano.")
    c3.markdown("**3. Veja os números** de cada gráfico em **“Ver os números em tabela”**, logo abaixo dele. "
                "Passe o mouse ou toque nas barras para mais detalhes.")
