"""Aba Prevenção e primeiros socorros: conteúdo educativo (sem dados)."""
import streamlit as st

import config as C
import visual as V
from dados import Contexto


def _passos(itens: list[str], nao: bool = False) -> str:
    classe = "passo nao" if nao else "passo"
    marca = "✕" if nao else None
    return "".join(f'<div class="{classe}"><div class="n" aria-hidden="true">{marca or i}</div><div>{t}</div></div>'
                   for i, t in enumerate(itens, 1))


def render(ctx: Contexto) -> None:
    st.markdown("## Como se proteger e o que fazer em caso de picada")

    col_a, col_b = st.columns([1, 2], gap="large")
    with col_a:
        st.markdown(f'<div style="text-align:center">{V.escorpiao_svg(largura=200, rotulo="Ilustração do escorpião-amarelo")}</div>',
                    unsafe_allow_html=True)
    with col_b:
        st.markdown("### Conheça o escorpião-amarelo")
        st.write(
            "O **escorpião-amarelo** (*Tityus serrulatus*) é o mais comum nas cidades de São Paulo e o que mais causa "
            "acidentes graves no Brasil. Tem o corpo amarelo-claro, com as patas e a cauda amareladas e uma mancha "
            "escura no fim da cauda.\n\n"
            "- **Vive perto das pessoas:** em entulho, tijolos, madeira empilhada, caixas de esgoto e de gordura, ralos e frestas.\n"
            "- **Se alimenta de baratas:** onde há baratas, pode haver escorpiões.\n"
            "- **Se reproduz sozinho:** a fêmea não precisa de macho, por isso a infestação cresce rápido.\n"
            "- **Gosta de lugares escuros e úmidos** e sai mais à noite.")

    st.divider()
    col_a, col_b = st.columns(2, gap="large")
    with col_a:
        st.markdown(f"<h3>{V.icone('escudo', 30)} Como evitar escorpiões em casa</h3>", unsafe_allow_html=True)
        st.markdown(_passos([
            "Mantenha quintal e jardim <b>limpos</b>, sem entulho, folhas secas, tijolos ou madeira acumulados.",
            "Coloque <b>telas nos ralos</b> e tampe caixas de esgoto e de gordura.",
            "<b>Vede frestas</b> em paredes, rodapés e portas (use rolinhos de pano ou borracha embaixo das portas).",
            "<b>Sacuda sapatos, roupas, toalhas e roupas de cama</b> antes de usar.",
            "Afaste <b>camas e berços</b> da parede e não deixe lençóis encostando no chão.",
            "Guarde o <b>lixo bem fechado</b> e combata as baratas, que servem de alimento.",
            "Use <b>luvas e calçados fechados</b> ao mexer em entulho, jardim ou materiais guardados.",
            "Não coloque as mãos em <b>buracos ou frestas</b> sem enxergar o que tem dentro.",
        ]), unsafe_allow_html=True)
        st.caption("Inseticidas comuns não são recomendados contra escorpiões: costumam não funcionar e podem "
                   "fazê-los sair do esconderijo e entrar nas casas.")
    with col_b:
        st.markdown(f"<h3>{V.icone('alerta', 30)} Se alguém for picado</h3>", unsafe_allow_html=True)
        st.markdown(_passos([
            "<b>Lave o local</b> com água e sabão.",
            "Se ajudar a aliviar a dor, faça <b>compressa morna</b> no local.",
            "<b>Procure atendimento imediatamente</b> na unidade de saúde ou pronto-socorro mais próximo. "
            "Crianças e idosos: não espere.",
            "Se for seguro, <b>tire uma foto</b> do escorpião para mostrar à equipe de saúde.",
        ]), unsafe_allow_html=True)
        st.markdown("#### O que NÃO fazer")
        st.markdown(_passos([
            "Não amarre, não corte, não fure, não esprema e não chupe o local.",
            "Não passe nada na picada (pó de café, álcool, querosene, ervas).",
            "Não tome remédios por conta própria e não espere os sintomas piorarem.",
        ], nao=True), unsafe_allow_html=True)

    st.markdown(
        f'<div class="alerta"><h4>Sinais de alerta: procure o pronto-socorro com urgência</h4>'
        f'Vômitos, suor excessivo, salivação, agitação ou sonolência, tremores, falta de ar ou coração acelerado.<br><br>'
        f'{V.icone("telefone", 22)} <b>SAMU:</b> <span class="telefone">{C.TEL_SAMU}</span> &nbsp;&nbsp; '
        f'{V.icone("telefone", 22)} <b>Disque-Intoxicação (gratuito):</b> <span class="telefone">{C.TEL_DISQUE_INTOX}</span></div>',
        unsafe_allow_html=True)

    V.mensagem("Encontrou escorpiões em casa ou no bairro? Avise o <b>Centro de Controle de Zoonoses</b> ou a "
               "<b>Vigilância Ambiental/Epidemiológica</b> da sua cidade. Eles orientam sobre a captura e a "
               "limpeza da área.", "Avise a prefeitura")
    st.caption("Orientações baseadas nas recomendações do Ministério da Saúde e do Instituto Butantan. "
               "Este painel não substitui a orientação de profissionais de saúde.")
