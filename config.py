"""Configurações e constantes do painel.

Tudo o que muda de uma versão da base para outra (arquivos, versão, fonte) e a
paleta de cores única usada em todos os gráficos ficam aqui.
"""
from pathlib import Path

# ---------------------------------------------------------------- arquivos
RAIZ = Path(__file__).resolve().parent
PASTA_DADOS = RAIZ / "dados"
PASTA_ASSETS = RAIZ / "assets"
ARQ_CASOS = "casos_tratados.csv"
ARQ_CLIMA = "clima.csv"
ARQ_CALENDARIO = "calendario.csv"
ARQ_MUNICIPIOS = "municipios.csv"
# Logos coloridos (tema claro) e brancos (tema escuro); o cabeçalho troca sozinho conforme o tema.
LOGO_FATEC = PASTA_ASSETS / "logo_fatec.png"
LOGO_CPS = PASTA_ASSETS / "logo_cps.png"
LOGO_COMPLETO = PASTA_ASSETS / "logo_fatec_cps.png"
LOGO_FATEC_BRANCO = PASTA_ASSETS / "logo_fatec_branco.png"
LOGO_CPS_BRANCO = PASTA_ASSETS / "logo_cps_branco.png"
LOGO_COMPLETO_BRANCO = PASTA_ASSETS / "logo_fatec_cps_branco.png"
FOTO_ESCORPIAO = PASTA_ASSETS / "escorpiao_foto.png"   # foto com fundo removido (aba Início)

# ---------------------------------------------------------------- metadados
VERSAO_BASE = "22/10/2026"  # versão oficial da base da Equipe 1 (igual ao notebook)
FONTE_PRIMARIA = "SINAN (Sistema de Informação de Agravos de Notificação, Ministério da Saúde)"
FONTE_POP = "IBGE, Censo 2022"
FONTE_CLIMA = "INMET (estação meteorológica regional)"
FONTE_CURTA = "Fonte: SINAN/Ministério da Saúde · INMET · IBGE (Censo 2022)"
CIDADE_FOCO = "Cotia"

# ---------------------------------------------------------------- categorias
SEM_INFO = "Sem informação"
ESTACOES = ["Verão", "Outono", "Inverno", "Primavera"]
MESES = ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun", "Jul", "Ago", "Set", "Out", "Nov", "Dez"]
MESES_LONGOS = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto",
                "setembro", "outubro", "novembro", "dezembro"]
MES_ESTACAO = {12: "Verão", 1: "Verão", 2: "Verão", 3: "Outono", 4: "Outono", 5: "Outono",
               6: "Inverno", 7: "Inverno", 8: "Inverno", 9: "Primavera", 10: "Primavera", 11: "Primavera"}
FAIXAS_ETARIAS = ["0-4", "5-9", "10-14", "15-19", "20-29", "30-39", "40-49", "50-59", "60-69", "70+"]
ORD_TEMPO = ["0 a 1h", "1 a 3h", "3 a 6h", "6 a 12h", "12 a 24h", "24h ou mais", SEM_INFO]
ROTULO_TEMPO = {"0 a 1h": "Até 1 hora", "1 a 3h": "1 a 3 horas", "3 a 6h": "3 a 6 horas",
                "6 a 12h": "6 a 12 horas", "12 a 24h": "12 a 24 horas", "24h ou mais": "Mais de 1 dia",
                SEM_INFO: SEM_INFO}
ATE_3H = ["0 a 1h", "1 a 3h"]
ORD_CLASSIFICACAO = ["Leve", "Moderado", "Grave", SEM_INFO]
ORD_SORO = ["Sim", "Não", SEM_INFO]
ORD_FAIXA_TEMP = ["até 16", "16-19", "19-22", "22-25", "acima de 25"]
ROTULO_FAIXA_TEMP = {"até 16": "Até 16 °C", "16-19": "16 a 19 °C", "19-22": "19 a 22 °C",
                     "22-25": "22 a 25 °C", "acima de 25": "Acima de 25 °C"}
IDADE_PEDIATRICA = 10  # menores de 10 anos (0 a 9)

# Partes do corpo agrupadas para leitura rápida
GRUPO_CORPO = {"Mão": "Mãos e dedos", "Dedo da mão": "Mãos e dedos", "Pé": "Pés e dedos",
               "Dedo do pé": "Pés e dedos", "Perna": "Pernas e coxas", "Coxa": "Pernas e coxas",
               "Braço": "Braços", "Antebraço": "Braços", "Tronco": "Tronco", "Cabeça": "Cabeça",
               SEM_INFO: SEM_INFO}

# =====================================================================
# 🎨  CORES DO PAINEL — MUDE AQUI (único lugar)
# =====================================================================
# Como trocar uma cor:
#   1. altere o código hexadecimal abaixo (ex.: "#3B6FD8"). Escolha cores em https://htmlcolorcodes.com/
#   2. rode no terminal:   python atualizar_tema.py
#      (ele copia as cores de fundo/texto/destaque para .streamlit/config.toml)
#   3. reinicie o app (Ctrl+C e  streamlit run app.py)
# Se esquecer o passo 2, o painel mostra um aviso na barra lateral.
#
# O visitante escolhe claro/escuro no menu ⋮ (canto superior direito) > "Light", "Dark" ou "System".
# Por padrão, o painel segue o tema do celular/computador da pessoa.

# --- 1. Cores dos DADOS: as mesmas nos dois temas -----------------------------
# Testadas para daltonismo e contraste (>= 3:1) no fundo claro e no escuro.
COR_PRINCIPAL = "#3B6FD8"   # azul: barras, números grandes, destaques e links
COR_COMPARACAO = "#C7781A"  # âmbar (cor do escorpião): 2ª série, casos graves, chuva
COR_SEM_INFO = "#8A93A6"    # cinza-azulado: "sem informação" e ano incompleto

# --- 2. Cores da INTERFACE: uma para cada tema ---------------------------------
TEMA_CLARO = {
    "fundo": "#FFFFFF",       # fundo da página
    "cartao": "#F3F6FC",      # cartões, barra lateral, caixas
    "borda": "#D9E1F0",       # contornos e linhas divisórias
    "texto": "#14203A",       # texto principal
    "texto_sec": "#4A5873",   # textos de apoio
    "alerta": "#C62828",      # caixas de emergência (nunca em dados)
    "icone": "#14203A",       # contorno dos ícones de linha
}
TEMA_ESCURO = {
    "fundo": "#0B1120",
    "cartao": "#141C30",
    "borda": "#26314D",
    "texto": "#E7ECF6",
    "texto_sec": "#A3AFC6",
    "alerta": "#FF6B5E",
    "icone": "#FFFFFF",
}
MAPA_CLARO, MAPA_ESCURO = "carto-positron", "carto-darkmatter"   # mapa-base de cada tema

# --- 3. Derivadas (não precisa mexer) -------------------------------------------
def _transparente(hex_cor: str, alfa: float) -> str:
    h = hex_cor.lstrip("#")
    return f"rgba({int(h[0:2], 16)},{int(h[2:4], 16)},{int(h[4:6], 16)},{alfa})"

COR_DEMAIS = _transparente(COR_PRINCIPAL, 0.40)   # "os outros" quando um item é destacado
COR_CLASSIFICACAO = {"Leve": _transparente(COR_PRINCIPAL, 0.40), "Moderado": COR_PRINCIPAL,
                     "Grave": COR_COMPARACAO, SEM_INFO: COR_SEM_INFO}
COR_SORO = {"Sim": COR_PRINCIPAL, "Não": "#A9BEEC", SEM_INFO: COR_SEM_INFO}   # "Não" sólido: texto escuro legível nos 2 temas
COR_SEXO = {"Feminino": COR_COMPARACAO, "Masculino": COR_PRINCIPAL}
COR_ILUSTRACAO = COR_COMPARACAO   # desenho do escorpião (aba Prevenção)
# =====================================================================

# ---------------------------------------------------------------- telefones úteis
TEL_SAMU = "192"
TEL_DISQUE_INTOX = "0800 722 6001"  # Disque-Intoxicação (Anvisa/Renaciat), ligação gratuita

# ---------------------------------------------------------------- mapa
# Coordenadas APROXIMADAS (centro urbano); servem só para posicionar as bolhas.
COORDENADAS = {
    "São Paulo": (-23.5505, -46.6333), "Osasco": (-23.5325, -46.7917),
    "Barueri": (-23.5106, -46.8761), "Carapicuíba": (-23.5225, -46.8407),
    "Jandira": (-23.5278, -46.9028), "Itapevi": (-23.5489, -46.9342),
    "Cotia": (-23.6039, -46.9192), "Embu das Artes": (-23.6489, -46.8522),
    "Taboão da Serra": (-23.6094, -46.7586), "Itapecerica da Serra": (-23.7169, -46.8489),
    "Vargem Grande Paulista": (-23.5997, -47.0219), "São Roque": (-23.5292, -47.1356),
    "Ibiúna": (-23.6567, -47.2217),
}

# ---------------------------------------------------------------- projeto
PROJETO = "Projeto Integrador II"
EQUIPE = "Equipe 2 – Estatística e Análise"
INSTITUICAO = "FATEC Cotia | Centro Paula Souza"
# Complete com os nomes da equipe e o curso (listas vazias não aparecem no painel).
INTEGRANTES: list[str] = ["Nicolle Ramos Batista"]
CURSO = "Ciências de Dados"
ORIENTADOR = ""
