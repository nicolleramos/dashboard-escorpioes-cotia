# =========================================================================
# Painel: Picadas de escorpião na região de Cotia e Grande São Paulo
# Projeto Integrador II · Equipe 2 (Estatística e Análise) · Fatec Cotia
# Versão 4 – temas claro e escuro, paleta azul e âmbar, ícones de linha
# =========================================================================
import streamlit as st

import config as C
import tema
import visual as V
from dados import carregar_dados, montar_contexto
from paginas import atendimento, inicio, onde, prevencao, quando, quem, sobre

st.set_page_config(
    page_title="Picadas de escorpião – região de Cotia | Fatec Cotia",
    page_icon=str(C.FOTO_ESCORPIAO),
    layout="wide",
    initial_sidebar_state="collapsed",
)
V.aplicar_estilo()

try:
    casos, clima, calendario, municipios = carregar_dados()
except FileNotFoundError as erro:
    st.error(f"Arquivo de dados não encontrado: {erro.filename}. "
             "Coloque os quatro arquivos CSV na pasta `dados/` (veja o README).")
    st.stop()

anos_disp = sorted(casos["Ano"].unique().tolist())
completos = sorted(calendario.loc[calendario["Ano_completo"], "Ano"].unique().tolist())
ultima_data = casos["Data do Acidente"].max()
mes_parcial = C.MESES[(ultima_data.month - 2) % 12].lower() + "."  # último mês completo
rotulo_parcial = f"(até {mes_parcial})"


def limpar_filtros() -> None:
    for chave in ("f_anos", "f_municipios", "f_estacoes"):
        st.session_state[chave] = []
    st.session_state["f_foco"] = C.CIDADE_FOCO


# ------------------------------------------------------------------ filtros
with st.sidebar:
    st.markdown("### Filtrar os dados")
    st.caption("Deixe em branco para ver tudo. Os filtros valem para todas as abas.")
    anos = st.multiselect("Anos", anos_disp, placeholder="Todos os anos", key="f_anos",
                          format_func=lambda a: str(a) if a in completos else f"{a} {rotulo_parcial}")
    mun_sel = st.multiselect("Cidade onde a pessoa mora", municipios["Município"].tolist(),
                             placeholder="Todas as cidades", key="f_municipios")
    est_sel = st.multiselect("Estação do ano", C.ESTACOES, placeholder="Todas as estações", key="f_estacoes")
    st.divider()
    foco = st.selectbox("Cidade em destaque nos gráficos", sorted(municipios["Município"].tolist()),
                        index=sorted(municipios["Município"].tolist()).index(C.CIDADE_FOCO), key="f_foco",
                        help="A cidade escolhida aparece em cor mais forte nas comparações entre cidades.")
    st.button("Limpar filtros", on_click=limpar_filtros, width="stretch")
    st.caption("Tema claro ou escuro: menu ⋮ no canto superior direito.")
    if not tema.tema_sincronizado():
        st.warning("As cores de config.py mudaram. Rode `python atualizar_tema.py` e reinicie o app "
                   "para atualizar botões e filtros.")

ctx = montar_contexto(casos, clima, calendario, municipios,
                      {"anos": anos, "municipios": mun_sel, "estacoes": est_sel})
ctx.foco = foco
ctx.rotulo_parcial = rotulo_parcial
ctx.ultima_data = ultima_data

# ------------------------------------------------------------------ cabeçalho
st.markdown(
    f'<div class="faixa-logos">'
    f'<div class="orgs">{V.logo_html("logo_fatec", 46, "Fatec Cotia")}{V.logo_html("logo_cps", 46, "Centro Paula Souza")}</div>'
    f'<div class="proj">{C.PROJETO} · {C.EQUIPE}<br>Dados atualizados em {C.VERSAO_BASE}</div></div>',
    unsafe_allow_html=True)

if ctx.filtro_resumo():
    V.mensagem(f"<b>Filtros ativos:</b> {ctx.filtro_resumo()}. Abra o menu <b>›</b> no canto superior esquerdo para mudar.")

if ctx.filtrado().empty:
    st.warning("Nenhum caso encontrado com os filtros escolhidos. Abra o menu lateral e ajuste os filtros.")
    st.stop()

# Ícones de linha do Google Material Symbols (já vêm com o Streamlit); trocar em fonts.google.com/icons
abas = st.tabs([":material/home: Início", ":material/calendar_month: Quando acontece",
                ":material/location_on: Onde acontece", ":material/groups: Quem é picado",
                ":material/local_hospital: Atendimento", ":material/health_and_safety: Prevenção e primeiros socorros",
                ":material/info: Sobre o projeto"])
for aba, pagina in zip(abas, [inicio, quando, onde, quem, atendimento, prevencao, sobre]):
    with aba:
        pagina.render(ctx)

st.markdown(
    f'<div class="rodape">{C.FONTE_CURTA}. Base de dados de {C.VERSAO_BASE}.<br>'
    f'Painel desenvolvido por estudantes da {C.INSTITUICAO} ({C.PROJETO}). '
    f'As informações não substituem orientação médica. Em caso de picada, procure atendimento '
    f'imediatamente ou ligue <b>{C.TEL_SAMU}</b>.</div>', unsafe_allow_html=True)
