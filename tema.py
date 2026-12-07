"""Gera o tema do Streamlit (.streamlit/config.toml) a partir das cores de config.py.

Assim as cores ficam num lugar só (config.py). Rode `python atualizar_tema.py`
depois de mudar uma cor e reinicie o app.
"""
from pathlib import Path

import config as C

ARQ_TOML = C.RAIZ / ".streamlit" / "config.toml"


def _secao(nome: str, t: dict) -> str:
    return (f"[theme.{nome}]\n"
            f'primaryColor = "{C.COR_PRINCIPAL}"\n'
            f'backgroundColor = "{t["fundo"]}"\n'
            f'secondaryBackgroundColor = "{t["cartao"]}"\n'
            f'textColor = "{t["texto"]}"\n'
            f'borderColor = "{t["borda"]}"\n')


def gerar_toml() -> str:
    return ("# ARQUIVO GERADO por atualizar_tema.py a partir de config.py.\n"
            "# Não edite as cores aqui: mude em config.py e rode  python atualizar_tema.py\n\n"
            "[theme]\n"
            'font = "sans serif"\n\n'
            + _secao("light", C.TEMA_CLARO) + "\n" + _secao("dark", C.TEMA_ESCURO) + "\n"
            "[browser]\ngatherUsageStats = false\n\n"
            '[client]\ntoolbarMode = "minimal"\n')


def tema_sincronizado() -> bool:
    return ARQ_TOML.exists() and ARQ_TOML.read_text(encoding="utf-8") == gerar_toml()


def salvar() -> Path:
    ARQ_TOML.parent.mkdir(exist_ok=True)
    ARQ_TOML.write_text(gerar_toml(), encoding="utf-8")
    return ARQ_TOML
