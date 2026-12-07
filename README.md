# Painel – Picadas de escorpião na região de Cotia e Grande São Paulo (temas claro e escuro)

Projeto Integrador II · **Equipe 2 (Estatística e Análise)** · Fatec Cotia / Centro Paula Souza.
Painel em **Streamlit** feito para a população: linguagem simples, identidade visual e acessibilidade.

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
| 🏠 Início | O que é o painel? Os casos estão aumentando? O que fazer se for picado? |
| 📅 Quando acontece | Em que época do ano há mais picadas? Calor e chuva influenciam? |
| 📍 Onde acontece | Quais cidades têm mais casos e maior risco? Como está Cotia? |
| 👥 Quem é picado | Idade, sexo, parte do corpo; quem corre mais risco (crianças) |
| 🏥 Atendimento | Rapidez do atendimento, gravidade e uso de soro |
| 🛡️ Prevenção e primeiros socorros | Como evitar escorpiões e o que fazer (e não fazer) |
| ℹ️ Sobre o projeto | Contexto, equipe, fontes, glossário, métodos e qualidade dos dados |

## Estrutura

```
app.py          # cabeçalho com logos, filtros e abas
config.py       # fontes, PALETA ÚNICA de cores, rótulos em linguagem simples, dados da equipe
visual.py       # ilustração do escorpião (SVG próprio), CSS, cartões e caixas de mensagem
graficos.py     # gráficos Plotly com padrão único (margens fixas, fonte presa ao rodapé)
indicadores.py  # cálculo dos indicadores I01–I13 (igual à versão 1)
dados.py        # leitura dos CSVs e filtros
catalogo.py     # ficha técnica dos indicadores
tema.py         # gera o tema do Streamlit a partir de config.py
atualizar_tema.py  # rode depois de mudar cores: python atualizar_tema.py
paginas/        # uma aba por arquivo
assets/         # logos (e camadas de cor), foto do escorpião
```

## 🎨 Como mudar as cores

Todas as cores ficam em **um lugar só**: o bloco `CORES DO PAINEL — MUDE AQUI` do **`config.py`**.

1. Altere o código da cor em `config.py`.
2. Rode `python atualizar_tema.py` (copia as cores de fundo/texto/destaque para `.streamlit/config.toml`).
3. Reinicie o app.

Se esquecer o passo 2, o painel mostra um aviso na barra lateral. **Não edite `.streamlit/config.toml` à mão**:
ele é gerado pelo script.

| Onde no `config.py` | Cor atual | Onde aparece |
| --- | --- | --- |
| `COR_PRINCIPAL` | `#3B6FD8` azul | barras, números grandes, destaques (igual nos dois temas) |
| `COR_COMPARACAO` | `#C7781A` âmbar | 2ª série, casos graves, chuva, desenho do escorpião |
| `COR_SEM_INFO` | `#8A93A6` cinza-azulado | "sem informação" e ano incompleto |
| `TEMA_CLARO[...]` | fundo `#FFFFFF`, cartão `#F3F6FC`, texto `#14203A` | interface no tema claro |
| `TEMA_ESCURO[...]` | fundo `#0B1120`, cartão `#141C30`, texto `#E7ECF6` | interface no tema escuro |

Azul × âmbar foram testados para daltonismo (diferença ΔE ≈ 28, meta ≥ 8) e têm contraste ≥ 3:1 no fundo
claro e no escuro. Os tons "apagados" (ex.: cidades não destacadas) são o próprio azul com transparência,
por isso funcionam nos dois temas.

## ☀️🌙 Tema claro e escuro

O painel segue automaticamente o tema do celular/computador do visitante. Para trocar, use o menu **⋮**
(canto superior direito) → **Light**, **Dark** ou **System**. Textos, cartões, gráficos e logos mudam
na hora (o CSS usa `light-dark()`, e os gráficos usam o tema do Streamlit). Só o mapa-base troca na próxima
interação com a página.

## Imagens e ícones

- `assets/escorpiao_foto.png`: foto enviada pela equipe, com o fundo removido (aba Início).
  **Confirmem a licença de uso** da foto antes de publicar no site oficial.
- Logos: `assets/logo_*_mascara_cinza.png` e `_vermelho.png` são as duas camadas de cor de cada logo; o CSS pinta
  cada camada (colorido no claro, branco no escuro). Os arquivos originais também estão na pasta.
- Ícones das abas: Material Symbols (já vêm com o Streamlit). Para trocar, edite os nomes `:material/...:`
  em `app.py` (catálogo em fonts.google.com/icons).
- Ícones de linha dos cartões e avisos: desenhados em `visual.py` (dicionário `_ICONES`), usados só no Início,
  nos avisos de emergência e na aba de prevenção.

## Padrões dos gráficos

Título e frase de leitura em HTML acima do gráfico, valores escritos nas barras, rótulos de eixo na
horizontal, nenhum gráfico com dois eixos Y e uma tabela "Ver os números em tabela" abaixo de cada um.

## Números de referência (todos os filtros em "todos")

Casos no recorte 6.893 · incidência média anual 4,35 por 100 mil · incidência 0–9 anos 3,54 ·
atendidos até 3 h 81,5% (iguais à versão 1).

## Antes de publicar

- Complete `INTEGRANTES`, `CURSO` e `ORIENTADOR` em `config.py`.
- `dados/casos_tratados.csv` tem dados por pessoa (data, idade, sexo, cidade). Para um site público,
  confirme com a orientação/órgão responsável se pode circular, ou publique só tabelas agregadas.
- Confirme a fonte da população de 0 a 9 anos de Cotia (38.011).
- Peça a um profissional de saúde/vigilância para revisar a aba de prevenção e primeiros socorros.
