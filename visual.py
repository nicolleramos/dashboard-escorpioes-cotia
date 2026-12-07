"""Elementos visuais do painel: ilustração do escorpião (SVG próprio), estilo CSS e
componentes de texto (cartões, avisos). Nada aqui calcula dados.
"""
from __future__ import annotations

import base64
from functools import lru_cache
from pathlib import Path

import streamlit as st

import config as C


# --------------------------------------------------------------- ilustração
def escorpiao_svg(cor: str = C.COR_ILUSTRACAO, largura: int = 160, rotulo: str = "Ilustração de um escorpião") -> str:
    """Escorpião visto de cima, desenhado em SVG (ilustração própria do projeto)."""
    pernas = ""
    for i, y in enumerate([98, 108, 118, 128]):
        joelho_y = y - 14 + 9 * i          # patas da frente apontam para cima, as de trás para baixo
        pe_y = y - 6 + 16 * i
        pernas += (f'<polyline points="86,{y} {64 - 2 * i},{joelho_y} {54 - 3 * i},{pe_y}" />'
                   f'<polyline points="114,{y} {136 + 2 * i},{joelho_y} {146 + 3 * i},{pe_y}" />')
    cauda = "".join(
        f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r * 0.82:.1f}" />'
        for x, y, r in [(100, 150, 9), (102, 164, 8.4), (107, 177, 7.8), (116, 187, 7.2), (128, 191, 6.8)]
    )
    return f"""
<svg viewBox="20 8 160 196" width="{largura}" role="img" aria-label="{rotulo}" xmlns="http://www.w3.org/2000/svg">
  <title>{rotulo}</title>
  <g fill="none" stroke="{cor}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round">
    {pernas}
    <polyline points="88,84 70,66 64,48" />
    <polyline points="112,84 130,66 136,48" />
  </g>
  <g fill="{cor}">
    <path d="M57 46 C46 40 46 20 58 14 C64 22 66 30 62 36 C68 34 72 40 70 46 Z" />
    <path d="M143 46 C154 40 154 20 142 14 C136 22 134 30 138 36 C132 34 128 40 130 46 Z" />
    <path d="M84 100 C82 86 88 76 100 76 C112 76 118 86 116 100 Z" />
    <ellipse cx="100" cy="120" rx="19" ry="26" />
    {cauda}
    <path d="M134 186 C146 186 152 176 148 166 C146 172 141 175 136 176 C140 180 138 184 134 186 Z" />
  </g>
  <g stroke="#FFFFFF" stroke-opacity=".4" stroke-width="2" fill="none">
    <path d="M83 108 H117 M82 118 H118 M83 128 H117 M86 138 H114" />
  </g>
</svg>"""


@lru_cache
def imagem_base64(caminho: str) -> str:
    return base64.b64encode(Path(caminho).read_bytes()).decode()


def img_tag(caminho: Path, alt: str, altura: int) -> str:
    return (f'<img src="data:image/png;base64,{imagem_base64(str(caminho))}" alt="{alt}" '
            f'style="height:{altura}px;width:auto;">')


# --------------------------------------------------------------- ícones de linha
# Ícones próprios em traço (contorno), 24x24; a cor segue o tema (TEMA_*["icone"] em config.py).
# Use com moderação: só na abertura, nos avisos de emergência e nos cartões da aba Início.
_ICONES = {
    "casos": '<rect x="5" y="4" width="14" height="17" rx="2"/><rect x="9" y="2.5" width="6" height="3.5" rx="1"/>'
             '<path d="M9 11h6M9 15h4"/>',
    "alta": '<path d="M3 17l6-6 4 4 8-8"/><path d="M15 7h6v6"/>',
    "sol": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2.5M12 19.5V22M2 12h2.5M19.5 12H22M4.9 4.9l1.8 1.8'
           'M17.3 17.3l1.8 1.8M4.9 19.1l1.8-1.8M17.3 6.7l1.8-1.8"/>',
    "mao": '<path d="M8 13V5.5a1.5 1.5 0 0 1 3 0V11M11 10.5V4a1.5 1.5 0 0 1 3 0v6.5M14 10.5V5.5a1.5 1.5 0 0 1 3 0V12'
           'M17 12V9a1.5 1.5 0 0 1 3 0v5a8 8 0 0 1-8 8h-.5a7 7 0 0 1-5.6-2.8l-3-4a1.6 1.6 0 0 1 2.5-2L8 15.5"/>',
    "relogio": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.5 2"/>',
    "alerta": '<path d="M10.3 3.9L2.4 18a2 2 0 0 0 1.7 3h15.8a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/>'
              '<path d="M12 9v4.5M12 17.2v.1"/>',
    "telefone": '<path d="M21 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 1.1 4.2'
                'A2 2 0 0 1 3.1 2h3a2 2 0 0 1 2 1.7c.1 1 .4 1.9.7 2.8a2 2 0 0 1-.5 2.1L7.1 9.9a16 16 0 0 0 6 6l1.3-1.3'
                'a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.8.7a2 2 0 0 1 1.7 2z"/>',
    "escudo": '<path d="M12 2.5l8 3v6c0 5-3.4 8.6-8 10-4.6-1.4-8-5-8-10v-6z"/><path d="M8.5 12l2.5 2.5 4.5-5"/>',
    "lampada": '<path d="M9 18h6M10 21.5h4"/><path d="M12 2.5a6.5 6.5 0 0 0-4 11.6c.6.5 1 1.2 1 2V16h6v-.9'
               'c0-.8.4-1.5 1-2A6.5 6.5 0 0 0 12 2.5z"/>',
}


def icone(nome: str, tamanho: int = 28, cor: str = "currentColor") -> str:
    return (f'<svg width="{tamanho}" height="{tamanho}" viewBox="0 0 24 24" fill="none" stroke="{cor}" '
            f'stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" '
            f'style="vertical-align:-0.2em">{_ICONES[nome]}</svg>')


# --------------------------------------------------------------- estilo
# As cores vêm de config.py. Cada variável CSS usa light-dark(claro, escuro): o navegador escolhe
# na hora conforme o tema ativo do Streamlit, sem precisar recarregar a página.
def _ld(chave: str) -> str:
    return f"light-dark({C.TEMA_CLARO[chave]}, {C.TEMA_ESCURO[chave]})"


CSS = f"""
<style>
  .stApp {{
    --fundo: {_ld("fundo")}; --cartao: {_ld("cartao")}; --borda: {_ld("borda")};
    --texto: {_ld("texto")}; --texto-sec: {_ld("texto_sec")}; --alerta: {_ld("alerta")};
    --icone: {_ld("icone")}; --principal: {C.COR_PRINCIPAL}; --comparacao: {C.COR_COMPARACAO};
    /* destaque em texto: um pouco mais claro no escuro para manter contraste de leitura */
    --principal-texto: light-dark({C.COR_PRINCIPAL}, color-mix(in srgb, {C.COR_PRINCIPAL} 70%, white));
    --logo-cinza: light-dark(#3F4A52, #FFFFFF); --logo-vermelho: light-dark(#AE0C0C, #FFFFFF);
  }}
  html, body, [class*="css"] {{ font-size: 17px; }}
  .block-container {{ padding-top: 3.2rem; max-width: 1200px; }}
  h2 {{ border-left: 5px solid var(--principal); padding-left: .6rem !important; }}
  p, li {{ line-height: 1.6; }}

  .faixa-logos {{ display:flex; align-items:center; justify-content:space-between; gap:1rem;
                  flex-wrap:wrap; padding:.2rem 0 .8rem; border-bottom:1px solid var(--borda); margin-bottom:1rem; }}
  .faixa-logos .orgs {{ display:flex; gap:1.6rem; align-items:center; }}
  .faixa-logos .proj {{ font-size:.85rem; color:var(--texto-sec); text-align:right; }}
  .logo {{ position:relative; display:inline-block; }}
  .logo span {{ position:absolute; inset:0; -webkit-mask-size:contain; mask-size:contain;
                -webkit-mask-repeat:no-repeat; mask-repeat:no-repeat; }}

  .hero {{ display:flex; gap:1rem; align-items:center; justify-content:space-between;
           background: radial-gradient(circle at 82% 50%, color-mix(in srgb, var(--comparacao) 22%, transparent) 0%,
                       var(--cartao) 48%, var(--cartao) 100%);
           border-radius:20px; padding:1.6rem 2rem; margin-bottom:1.2rem; border:1px solid var(--borda); }}
  .hero .texto {{ flex: 1 1 55%; }}
  .hero .selo {{ display:inline-block; font-size:.8rem; font-weight:700; letter-spacing:.08em; text-transform:uppercase;
                 color:#FFFFFF; background:var(--principal); border-radius:999px; padding:.15rem .7rem; margin-bottom:.7rem; }}
  .hero h1 {{ font-size:2.3rem; margin:0 0 .5rem; line-height:1.15; padding:0; color:var(--texto) !important; }}
  .hero h1 .destaque {{ color:var(--principal-texto); }}
  .hero p {{ font-size:1.08rem; margin:0; color:var(--texto-sec); }}
  .hero p b {{ color:var(--texto); }}
  .hero img {{ flex:0 1 40%; max-width:420px; width:100%; height:auto; filter: drop-shadow(0 12px 22px rgba(0,0,0,.35)); }}
  @media (max-width: 760px) {{ .hero {{ flex-direction:column-reverse; text-align:center; padding:1.2rem; }}
                               .hero h1 {{ font-size:1.7rem; }} .hero img {{ max-width:260px; }} }}

  .cartao {{ background:var(--cartao); border:1px solid var(--borda); border-radius:14px; padding:1rem 1.1rem; height:100%; }}
  .cartao .icone {{ line-height:1; margin-bottom:.2rem; color:var(--icone); }}
  .cartao .numero {{ font-size:2rem; font-weight:700; color:var(--principal-texto); margin:.25rem 0 .1rem; line-height:1.1; }}
  .cartao .rotulo {{ font-size:.98rem; color:var(--texto); font-weight:600; }}
  .cartao .explica {{ font-size:.88rem; color:var(--texto-sec); margin-top:.3rem; }}

  .mensagem {{ border-left:5px solid var(--principal); background:var(--cartao); padding:.85rem 1.1rem;
               border-radius:0 12px 12px 0; margin:.4rem 0 1rem; font-size:1.05rem; }}
  .mensagem b {{ color:var(--principal-texto); }}
  .alerta {{ border:1px solid color-mix(in srgb, var(--alerta) 45%, transparent); border-left:5px solid var(--alerta);
             background:color-mix(in srgb, var(--alerta) 8%, transparent);
             padding:1rem 1.2rem; border-radius:0 12px 12px 0; margin:.4rem 0 1rem; }}
  .alerta h4, .mensagem h4 {{ margin:.1rem 0 .4rem; padding:0; display:flex; gap:.5rem; align-items:center; }}
  .alerta svg {{ color:var(--alerta); }}
  .telefone {{ font-size:1.5rem; font-weight:700; color:var(--alerta); white-space:nowrap; }}
  h3 svg {{ color:var(--icone); }}

  .passo {{ display:flex; gap:.8rem; align-items:flex-start; margin:.5rem 0; }}
  .passo .n {{ flex:0 0 2rem; height:2rem; border-radius:50%; border:2px solid var(--principal); color:var(--principal-texto);
               font-weight:700; display:flex; align-items:center; justify-content:center; }}
  .passo.nao .n {{ border-color:var(--alerta); color:var(--alerta); }}

  .grafico-titulo {{ font-size:1.2rem; font-weight:700; margin:.6rem 0 .1rem; }}
  .grafico-leitura {{ font-size:.98rem; color:var(--texto-sec); margin:0 0 .3rem; }}
  .grafico-leitura b {{ color:var(--principal-texto); }}

  .rodape {{ margin-top:2.5rem; padding-top:1rem; border-top:1px solid var(--borda); font-size:.85rem; color:var(--texto-sec); }}

  button[role="tab"] {{ padding: .6rem 1rem; }}
  button[role="tab"] p {{ font-size: 1.02rem; font-weight: 600; }}
</style>
"""


def aplicar_estilo() -> None:
    st.markdown(CSS, unsafe_allow_html=True)


# --------------------------------------------------------------- componentes
def cartao(numero: str, rotulo: str, explica: str = "", icone_nome: str = "") -> str:
    ic = f'<div class="icone">{icone(icone_nome)}</div>' if icone_nome else ""
    exp = f'<div class="explica">{explica}</div>' if explica else ""
    return (f'<div class="cartao">{ic}<div class="numero">{numero}</div>'
            f'<div class="rotulo">{rotulo}</div>{exp}</div>')


def linha_de_cartoes(cartoes: list[str]) -> None:
    cols = st.columns(len(cartoes))
    for col, html in zip(cols, cartoes):
        col.markdown(html, unsafe_allow_html=True)


def mensagem(texto: str, titulo: str = "") -> None:
    t = f"<h4>{titulo}</h4>" if titulo else ""
    st.markdown(f'<div class="mensagem">{t}{texto}</div>', unsafe_allow_html=True)


def titulo_grafico(titulo: str, leitura: str = "") -> None:
    """Título do gráfico em HTML (lido por leitores de tela) + frase de leitura em linguagem simples."""
    st.markdown(f'<div class="grafico-titulo" role="heading" aria-level="3">{titulo}</div>'
                + (f'<p class="grafico-leitura">{leitura}</p>' if leitura else ""), unsafe_allow_html=True)


def logo_html(nome: str, altura: int, alt: str) -> str:
    """Logo em duas camadas (cinza e vermelho) pintadas pelo CSS: colorido no tema claro, branco no escuro."""
    from PIL import Image
    w, h = Image.open(C.PASTA_ASSETS / f"{nome}.png").size
    largura = round(altura * w / h)
    camadas = "".join(
        f'<span style="background:var(--logo-{cor});-webkit-mask-image:url(data:image/png;base64,'
        f'{imagem_base64(str(C.PASTA_ASSETS / f"{nome}_mascara_{cor}.png"))});mask-image:url(data:image/png;base64,'
        f'{imagem_base64(str(C.PASTA_ASSETS / f"{nome}_mascara_{cor}.png"))})"></span>'
        for cor in ("cinza", "vermelho"))
    return (f'<div class="logo" role="img" aria-label="{alt}" style="width:{largura}px;height:{altura}px">'
            f'{camadas}</div>')
