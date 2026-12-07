# Painel – Picadas de escorpião na região de Cotia e Grande São Paulo

Projeto Integrador II · **Equipe 2 (Estatística e Análise)** · Fatec Cotia / Centro Paula Souza.

## Como executar

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

O mapa carrega o mapa-base da internet (carto-positron). Sem conexão, ele fica em branco.

## Roteiro do painel (abas)

| Aba | Pergunta que responde |
| --- | --- |
| Início | O que é o painel? Os casos estão aumentando? O que fazer se for picado? |
| Quando acontece | Em que época do ano há mais picadas? Calor e chuva influenciam? |
| Onde acontece | Quais cidades têm mais casos e maior risco? Como está Cotia? |
| Quem é picado | Idade, sexo, parte do corpo; quem corre mais risco (crianças) |
| Atendimento | Rapidez do atendimento, gravidade e uso de soro |
| Prevenção e primeiros socorros | Como evitar escorpiões e o que fazer (e não fazer) |
| Sobre o projeto | Contexto, equipe, fontes, glossário, métodos e qualidade dos dados |
