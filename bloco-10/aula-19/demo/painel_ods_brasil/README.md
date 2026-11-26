# Painel de Indicadores Sustentáveis do Brasil — v17

Demo do **Projeto de Bloco: Inteligência Artificial Aplicada** (INFNET) · **Aula 19 · PB Etapa 10**.

Painel ESG/ODS em **Python puro** (sem pandas), com uma **API** própria (FastAPI). Até a v16, o painel conversava sobre o
desmatamento. Na **v17**, ele **resume**: as 15 notícias da coleta (10.182 palavras) viram 923 palavras e um boletim de
uma leitura — e cada resumo vem com o que o Python conseguiu conferir nele, quem o escreveu e, número por número, a frase
da notícia de onde ele veio.

É a **Opção 2 do TP5 — automação de sumarização**, completa.

## Três ambientes, três arquivos de requisitos

| Para… | Instale | O que vem |
|-------|---------|-----------|
| **usar** o app (e o que o Community Cloud instala) | `pip install -r requirements.txt` | Streamlit, requests, urllib3, beautifulsoup4 |
| **coletar** a fonte dinâmica (só na sua máquina) | `pip install -r requirements-coleta.txt` | tudo acima **+ selenium** |
| **servir a API — com o modelo** (só na sua máquina) | `pip install -r requirements-api.txt` | tudo acima do app **+ fastapi + uvicorn + transformers + torch + huggingface_hub** |

> **Nenhuma dependência nova na v17.** O conferidor é Python puro (`re`, `unicodedata`); a página só lê um arquivo.

## Rodar localmente

```bash
python -m src.resumir_noticias          # o LOTE, à parte: grava data/processed/resumos.json (já vem um, gerado em 06/11/2026)
```

| Terminal 1 — o **painel** (pessoas) | Terminal 2 — a **API** (programas) |
|---|---|
| `streamlit run app.py` | `uvicorn api.main:app` |
| http://localhost:8501 → **📝 Resumos das notícias** | http://127.0.0.1:8000/docs → **resumos** |

A página 📝 funciona **sem a API**: ela só lê o arquivo do lote. Só *"Resumir um texto seu"* precisa da API.

## O que foi medido

**O banco de provas do resumo:** 10 notícias, 40 fatos que um resumo fiel não pode perder, rotulados à mão **antes** de
rodar qualquer modelo. A conferência dos fatos é automática; os erros foram **lidos por uma pessoa**.

| Quem resume | Fatos | Palavras por resumo | Erros lidos | s por notícia |
|-------------|-----:|-------------------:|-------------|-------------:|
| **ninguém: as primeiras frases** (`primeiras_frases`, Python) | **29/40** | ~68 | 0 | 0 |
| modelo local, *"Resuma"* | 28/40 | ~142 | *"sete filhos"*, *"21,7%"*… | 67 |
| modelo local, com instruções | 26/40 | ~95 | em **6 de 10**: *"de 80 para 80 dias"*, *"de 711 para 841"* | 44 |
| modelo local, com instruções, lendo só 150 palavras | 21/40 | ~50 | em 1 de 10 | ~20 |
| API gratuita, *"Resuma"* | 40/40 | ~187 | datas inventadas: *"1º de abril"*, *"1º de agosto"* | 17 |
| API gratuita, com instruções | 38/40 | ~83 | 0 — mas **1 cortado** no meio de uma frase (status 200) | 16 |
| **API gratuita, com instruções, sem raciocinar** (o padrão) | **36/40** | ~60 | 0 | **5,3** |
| API gratuita, *chain of density* [Auffarth, p128] | 2/40 | — | 29 de 30 pedidos **vazios**: raciocinou até o limite | — |

**O texto longo — as 15 notícias de uma vez (~18 mil tokens):**

| Estratégia | Chamadas | Tempo | Assuntos citados | O que aconteceu |
|------------|---------:|------:|----------------:|-----------------|
| direto, API, raciocinando (`max_tokens` 1.500) | 1 | 56 s | 9/15 | dois modelos vazios; o terceiro **cortou** no item 10 — nenhuma notícia de economia |
| direto, API, sem raciocinar | 1 | 6,7 s | 13/15 | coube: a janela do gratuito é enorme |
| em partes, API, raciocinando | 16 | 363 s | 13/15 | uma chamada por notícia + o boletim |
| **em partes, API, sem raciocinar** (o lote) | 16 | 109 s | 14/15 | e cada notícia tem o **seu** resumo, conferível |
| direto, modelo local | 1 | 361 s | 4/15 | cortado no limite |
| em partes, modelo local | 16 | 1.015 s | 0/15 | o boletim degenerou em *"RN, CE, PB, AL, BA, RN, CE…"* → na v17, **quem junta é o Python** |

**Por que em partes, se o direto coube?** Porque o direto só coube neste modelo; porque cada resumo pode ser conferido com a
**sua** fonte (e ganha um link); e porque uma notícia nova custa **uma** chamada, não dezesseis. *"Start with simpler
approaches and move to map-reduce if needed"* [Auffarth, p132].

## O conferidor, e o que ele não vê

```python
conferir(resumo, fonte)   # {'numeros_fora': ['23,0'], 'transicoes_suspeitas': ['de 80 para 80'], 'alarme': True}
de_onde_veio(resumo, fonte)   # para cada número do resumo, a primeira frase da fonte que o traz
```

| Pega | Não pega |
|------|----------|
| número que não está no texto (*"dezesseis das 25"*: são 13) | número certo no lugar errado (*"corresponde a 0,6% do PIB"*: o 0,6 é de outra frase) |
| *"de X para Y"* impossível (*"de 80 para 80"*, *"de 711 para 841"*) | data errada com número certo (*"1º de abril"*: o 1º está no texto) |
| | nome trocado (*"seguido por Minas Gerais"*) |

E dispara à toa numa conta certa que o texto não traz (*"aumento de 23,0 bilhões"*). **É um alarme, não um juiz** — por
isso a página mostra de onde veio cada número, e o link da notícia.

## O que mudou da v16 para a v17

| # | Mudança | Onde | Por quê |
|---|---------|------|---------|
| 1 | **Resumir** com instruções; o baseline das primeiras frases | `src/resumo.py` | *"Resuma"* deu 187 palavras e datas inventadas; e as primeiras frases, sem modelo, já davam 29/40 |
| 2 | O **conferidor** e o **de onde veio** | `src/resumo.py` | o modelo escreve *"de 80 para 80 dias"* com a cara mais tranquila do mundo (🐛, passo 3) |
| 3 | O motor diz quando **cortou**; o resumo não aceita texto pela metade | `src/motores_conversa.py` | 200, e o resumo parava em *"…e 4,14%"* (🐛, passo 1) |
| 4 | **Sem raciocinar**, no resumo | `src/motores_conversa.py` (`pensar=False`) | 111 tokens e 5,3 s × ~1.100 tokens e 16 s por notícia — e nenhum vazio |
| 5 | O **lote** à parte, que não paga duas vezes | `src/resumir_noticias.py` | 16 chamadas não cabem num clique; o painel publicado só lê o arquivo |
| 6 | **Em partes**, e quem junta depende do motor | `src/resumo.py` | o local não junta (🐛, passo 4) |
| 7 | O modelo local lê **só o começo** | `src/resumir_noticias.py` (`LIDE_DO_LOCAL`) | inteira, ele trocava os números de lugar; com 150 palavras, ~20 s e bem menos erros (e menos fatos) |
| 8 | `POST /resumir` (com **cache na memória**) · `GET /resumos` | `api/rotas/resumos.py` | o texto de quem pede não vai para arquivo; o da coleta, sim |
| 9 | A página **📝 Resumos das notícias** | `paginas/resumos.py` | o boletim, o alarme, de onde veio cada número, o link |

## Estrutura

```
painel_ods_brasil/
├── paginas/resumos.py          o boletim · notícia por notícia · de onde veio cada número · resumir um texto seu  ← v17
├── src/
│   ├── resumo.py               matérias · primeiras frases · o conferidor · resumir · o boletim                  ← v17
│   ├── resumir_noticias.py     o LOTE: python -m src.resumir_noticias                                           ← v17
│   ├── motores_conversa.py     + pensar, aceitar_cortada, "cortada"
│   └── cliente_api.py          + resumir_texto
├── api/
│   ├── rotas/resumos.py        POST /resumir · GET /resumos · o cache · 503                                      ← v17
│   ├── modelos.py              + PedidoResumo
│   └── respostas.py            + ResultadoResumo, ResumoDaColeta, ResumosDaColeta
└── data/processed/resumos.json o que o lote gravou — VERSIONADO, como a coleta                                   ← v17
```

## Publicar

```bash
git status                    # confira: o .env não pode aparecer aqui; data/processed/resumos.json, sim
git add .
git commit -m "v17: resumir as notícias, e conferir o que foi escrito"
git push
```

No Community Cloud, a página 📝 funciona: ela só lê o arquivo. Ver [DEPLOY §19](DEPLOY.md).

## Verificação

Confirmado em 06/11/2026 — Python 3.13, torch 2.14.1 (CPU), Transformers 5.21, FastAPI 0.142, uvicorn 0.52, Streamlit 1.61
(Windows 11 · i5-12400F, 12 *threads*, 32 GB, só CPU); OpenRouter, modelos `:free`: servidor **real** (`uvicorn`) + `requests`;
`AppTest` das doze páginas (com a API, sem a API); o lote rodado de verdade nos dois motores.

| Afirmação | Verificação |
|---|---|
| O lote (API) | 15 notícias, 16 chamadas, 109 s; 10.182 → 923 palavras; 0 cortado; 0 alarme; boletim com 14 dos 15 assuntos |
| O lote (local) | 15 notícias, 15 chamadas, 363 s; o modelo lê 2.462 palavras (o começo de cada uma) e escreve 758; **4 cortados** no limite de 120 tokens (a página marca ⚠️); 1 alarme (*23,0*, #13); sem boletim do modelo: fica o do Python |
| `POST /resumir` | API: 200 em 2,3 s (o Pix) · o mesmo texto: `do_cache`, 0,004 s · local: 200 em 12,6 s, 171 palavras lidas |
| Os erros | texto curto, campo a mais, mais de 20.000 caracteres → 422 · sem a chave (motor `api`) e sem o modelo (motor `local`) → 503, e o outro motor continua · sem o lote: `GET /resumos` → 503 e a página avisa |
| A página 📝 | sem a API: os resumos aparecem, e *"Resumir um texto seu"* avisa · com a API: 15 expanders; *"de onde veio"* mostra a frase do 841 |
| O conferidor | nos resumos reais: local com instruções, 4 de 10 com alarme (711→841, 100→109, 16, 23,0, 80→80); API com instruções, 0 de 10. **Falso alarme testado:** *"1º"* no resumo, *"primeiro"* na fonte: ele dispara. É um alarme, não um juiz |

**Não verificado:** o limite de 50 pedidos por dia das contas sem créditos (é da documentação do OpenRouter; a conta do
teste tem créditos, e nela o limite é outro); a API gratuita noutro dia — os modelos `:free` mudam; outra máquina.

Fontes: AUFFARTH, cap. 4 [I4] · CAELEN & BLETE, cap. 3 [N3] · a coleta da Aula 7.
