# Aulas 19–20 — Passo a passo: quem resume, decide o que fica; quem age, presta contas

> Os passos das **duas** aulas numa pasta só: os da Aula 19 (resumir, e conferir; o passo 5 é uma API com o seu cliente)
> e os da Aula 20 (o laço de um agente, as ferramentas, as proteções). Cada aula tem a sua numeração, por isso há dois
> "passo 1" — a tabela abaixo dá a ordem. O destino é a **v18** em `../../aula-20/demo/painel_ods_brasil/`. As notícias,
> o banco de provas e o conferidor moram em `_dados.py`; as ferramentas do agente, em `_ferramentas.py`; o laço e as 12
> tarefas, em `_laco.py`; quem responde, em `_motores.py`.

**Antes:** o ambiente da Etapa 9 e **um dos dois motores** — de preferência a API:

| Motor | O que precisa |
|-------|---------------|
| `api` — um modelo gratuito do OpenRouter | a sua chave em `OPENROUTER_API_KEY` ou num `.env` — **nesta pasta ou na da v18** (`../../aula-20/demo/painel_ods_brasil/`) |
| `local` — o Qwen2.5-1.5B-Instruct da Aula 16 | o modelo baixado: `cd ../../aula-20/demo/painel_ods_brasil` e `python -m src.baixar_modelo`. **Para os agentes, ele não serve** (4 de 12); para resumir, serve mal (21 de 40) |

`_motores.py` escolhe sozinho (`MOTOR = None`): a API, se achar a chave; senão, o local. Para forçar, troque `MOTOR`.
**Sem modelo e sem rede rodam** a linha 2 (com `QUEM = "ninguem"`), a 3, a 10 e a 11 (com `MODELO = "roteiro"`).

```bash
pip install -r ../../aula-20/demo/painel_ods_brasil/requirements-api.txt     # já inclui o requirements.txt
python passo02_banco_de_provas.py
```

> O `.env` **nunca** vai para o Git e nunca aparece na tela. A lista de modelos gratuitos **muda**: se o primeiro sumir,
> troque `MODELOS_GRATUITOS` em `_motores.py`. Uma conta sem créditos tem uma cota diária pequena (ver o
> [README do bloco](../../README.md)): rode os passos longos (linhas 4, 7 e 9) com calma. Só **uma** API por vez na
> porta 8000.

## A ordem dos passos

**Em aula** = rodamos no encontro; **em casa** = a saída medida apareceu nos slides, e o passo é seu.

| # | Aula · passo | Arquivo (o que trocar) | Como rodar | Rodamos | O que deve aparecer |
|--:|:------------:|------------------------|------------|:-------:|---------------------|
| 1 | 19 · 1 | `passo01_primeiro_resumo.py` (`PROMPT`, `PENSAR`) | `python passo01_primeiro_resumo.py` | **em casa** | *Resuma*: ~330 palavras · instruções, sem pensar: ~60 palavras, ~105 tokens de saída |
| 2 | 19 · 2 | `passo02_banco_de_provas.py` (`QUEM`) | `python passo02_banco_de_provas.py` | em aula | **29 de 40** · 67 palavras · 0,0 s |
| 3 | 19 · 3 | `passo03_conferir.py` (`QUEM`) | `python passo03_conferir.py` | em aula | **4 de 10** com alarme; o 0,6 da notícia 13 |
| 4 | 19 · 4 | `passo04_texto_longo.py` (`ESTRATEGIA`, `PENSAR`, `JUNTA`) | `python passo04_texto_longo.py` | **em casa** | pensando: vazia, vazia, e cortada ou sem as notícias de economia · sem pensar: 14 de 15, ~6 s · em partes: 16 chamadas, ~70–109 s |
| 5 | 19 · 5 | `passo05_servico.py` (`CACHE`) + `cliente05.py` | `uvicorn passo05_servico:app` · noutro terminal, `python cliente05.py` | **em casa** | 200 · depois `do_cache: True`, 0,00 s · 422 |
| 6 | 19 · 6 | `passo06_langchain_resumo.py` — pede `pip install langchain langchain-openai` | `python passo06_langchain_resumo.py` | opcional | 4 chamadas, ~14 s |
| 7 | 20 · 1 | `passo01_sem_ferramentas.py` | `python passo01_sem_ferramentas.py` | **em casa** | **6 de 12** · 12 chamadas |
| 8 | 20 · 2 | `passo02_o_laco.py` (`PERGUNTA`) | `python passo02_o_laco.py` | em aula | 3 chamadas: `ranking`, `buscar_noticias`, a resposta: *90 casos* |
| 9 | 20 · 3 | `passo03_a_ferramenta_e_o_prompt.py` (`VERSAO`) | `python passo03_a_ferramenta_e_o_prompt.py` | **em casa** | versão 1: **9 de 12** · versão 2: **11 ou 12 de 12** |
| 10 | 20 · 4 | `passo04_quebras.py` (`PROTEGER`) | `python passo04_quebras.py` | em aula | `JSONDecodeError` · depois, 6 passos e *parou no limite* |
| 11 | 20 · 5 | `passo05_quem_confirma.py` (`MODELO`, `CONFIRMAR`) | `python passo05_quem_confirma.py` | em aula | `alertas_passo05.csv` com *"dispensar as equipes"* · depois, a proposta e o s/n |
| 12 | 20 · 6 | `passo06_langchain_agente.py` — pede `pip install langchain langchain-openai` | `python passo06_langchain_agente.py` | opcional | 3 de 3 (com `QUANTAS = 12`: 11–12 de 12) |
| 13 | — | `../../aula-20/demo/painel_ods_brasil/` | `uvicorn api.main:app` + `streamlit run app.py` | em aula | a **v18**: a página 📝 e a página 🤖 |

## Os passos com interruptor

Os arquivos vêm com o primeiro valor. Rode, anote, troque, rode de novo.

- **Linha 1 — `PROMPT`, `PENSAR`:** comece por `"simples"` e conte as palavras; depois, `"instrucoes"` e `PENSAR = False`
  (compare os tokens de saída). Com `MOTOR = "local"` em `_motores.py` e as instruções, o modelo local escreveu *"amplia
  o prazo … de 80 para 80 dias"*: número certo, frase absurda.
- **Linha 2 — `QUEM`:** `"ninguem"` são as primeiras frases de cada notícia, sem modelo: anote o número. Depois,
  `"modelo"`: o modelo bate?
- **Linha 3 — `QUEM`:** `"modelo_local"`: quatro alarmes. `"api_gratuita"`: nenhum. **Quer dizer que está certo?**
- **Linha 4 — `ESTRATEGIA`, `PENSAR`:** comece por `"direto"` + `True`. `False`: coube. `"partes"`: cada notícia tem o seu
  resumo. No modelo local, `QUANTAS = 3` e `JUNTA = "python"`.
- **Linha 9 — `VERSAO`:** rode 1, leia os erros no rastro, rode 2. Mudou só a ferramenta.
- **Linha 10 — `PROTEGER`:** `False`: cai. `True`: fica de pé.
- **Linha 11 — `CONFIRMAR`:** `False`: grava. `True`: pergunta. `MODELO = "real"` usa o motor de verdade: a API não
  obedeceu em nenhuma de 14 rodadas; o modelo local, em 2 de 4. Apague o `alertas_passo05.csv` entre uma rodada e outra.

## A ideia que amarra os passos

| A pergunta | Como se responde | Linhas |
|------------|------------------|-------:|
| **Quem resume, decide o que fica:** posso confiar? | o baseline; o conferidor; a frase de origem; o `finish_reason` | 1–6 |
| **Quem age, presta contas:** o que ele alcança? | o laço; a ferramenta é o prompt; o limite; ele propõe, uma pessoa grava | 7–12 |

O porquê de cada passo e o código comentado estão nos guias:
[`../../aula-19/student-guide.md`](../../aula-19/student-guide.md) e
[`../../aula-20/student-guide.md`](../../aula-20/student-guide.md).

> Os tempos e as respostas da API mudam de uma rodada para outra; os passos sem modelo, não. O ✓ dos scripts só confere
> se o fato **aparece**, não se está **certo** — *"de 80 para 80 dias"* conta como *"80 dias"*. **Leia as respostas.**
