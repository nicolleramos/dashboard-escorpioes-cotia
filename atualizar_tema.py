"""Copia as cores de config.py para .streamlit/config.toml.

Uso:  python atualizar_tema.py   (depois reinicie o app)
"""
import tema

caminho = tema.salvar()
print(f"Tema atualizado em {caminho}. Reinicie o app: Ctrl+C e  streamlit run app.py")
