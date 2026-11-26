# Aulas 19–20 (versão compacta) — Material de apoio do aluno
### Quem resume, decide o que fica; quem age, presta contas · PB Etapa 10 · subcompetências 5.2 e 5.3 · **TP5, Opções 2 e 3** (já entregue)

> **Este guia é um MAPA.** A Etapa 10 inteira foi dada num encontro só; o material completo continua nos guias das aulas separadas — **leia-os**: `../aula-19/student-guide.md` (resumir) e `../aula-20/student-guide.md` (agir). Aqui estão o essencial, a ordem de leitura e o checklist do TP5.
>
> **Antes:** a chave gratuita do OpenRouter (`OPENROUTER_API_KEY` ou um `.env`). **Nenhuma dependência nova.**

---

## 1. O essencial, em dez linhas

1. **O prompt é a especificação:** para quem, em quanto, o quê, de onde, o que não fazer. *"Resuma"* deu 187 palavras e datas inventadas; com instruções, 83, sem erro lido.
2. **Antes do modelo, o baseline.** As primeiras frases, sem modelo: 29 de 40 fatos. O modelo local, com a notícia inteira: 26–28, e com erros em 6 de 10.
3. **O Python confere o que dá; uma pessoa, o resto.** O conferidor pega *"de 80 para 80 dias"*; não pega *"0,6% do PIB"* no lugar errado. `alarme: false` não quer dizer *"certo"*.
4. **Olhe o `finish_reason`.** Status 200, e o texto para no meio. O gratuito **pensa**, e o pensamento conta: resumir não pede raciocínio.
5. **O caro, à parte; o painel só lê.** O lote, como a coleta. De uma vez ou em partes: meça.
6. **Um agente é um laço:** o modelo pede; o Python executa; a observação volta. Cada volta é uma chamada.
7. **A ferramenta é o prompt.** O mesmo modelo: 9 de 12 → 11–12 de 12, só melhorando as ferramentas. Antes de trocar de modelo, leia o rastro.
8. **Proteja o laço:** o limite; o erro vira observação; a repetição; o primeiro JSON.
9. **A trava está no código.** Uma notícia pode trazer uma ordem: o modelo local obedeceu, **com** o aviso no prompt. O agente propõe; uma pessoa grava. Nada de `eval`.
10. **Comece pelo mais simples que resolve.** O agente custa o dobro de chamadas, e pede um modelo que o local não é (4 de 12).

## 2. Ordem de leitura

| Para… | Leia | E rode |
|-------|------|--------|
| resumir e conferir | `../aula-19/student-guide.md` §1–§8 | `aula-19-20-step-by-step/` — os passos da Aula 19 |
| ver um resumidor pronto | `../aula-20/demo/painel_ods_brasil/src/resumo.py` | `python -m src.resumir_noticias` · a página 📝 |
| escrever o agente | `../aula-20/student-guide.md` §1–§7 | `aula-19-20-step-by-step/` — os passos da Aula 20 |
| ver o agente pronto | `../aula-20/demo/painel_ods_brasil/src/agente.py` | `uvicorn api.main:app` · `streamlit run app.py` → 🤖 |
| medir o seu | `python -m src.provas_do_agente` | o seu banco de tarefas |
| o caminho LangChain do plano | `passo06_langchain_resumo.py` · `passo06_langchain_agente.py` | `pip install langchain langchain-openai` |

## 3. Os números que você vai encontrar (todos medidos)

| Resumir (10 notícias, 40 fatos) | | Agir (12 tarefas) | |
|---|---|---|---|
| as primeiras frases, sem modelo | **29**, 0 s | fatos no prompt | 6 |
| local, instruções | 26, 44 s, erros em 6 de 10 | o laço, ferramentas v1 | 9 |
| local, lendo 150 palavras | 21, 22 s, erros em 1 de 10 | **o laço, ferramentas v2** | **11–12**, 26–27 chamadas |
| API, *"Resuma"* | 40, 187 palavras, datas inventadas | `tools=` | 12, 24 chamadas |
| API, instruções, pensando | 38, 16 s, 1 cortado | LangChain `create_agent` | 11–12 |
| **API, instruções, sem pensar** | **36–37**, ~5 s | o laço, modelo local | 4, 14 min |

## 4. O checklist do TP5 — para conferir o que você entregou

O TP5 pedia **um** caminho: memória (Etapa 9), sumarização **ou** agentes — e já foi entregue.

| # | O TP5 pedia | Sumarização | Agentes |
|--:|------------|-------------|---------|
| 2 | a solução, sobre os dados coletados | `src/resumo.py` · `src/resumir_noticias.py` | `src/ferramentas.py` · `src/agente.py` |
| 1 | DSR e Charter | Fonte 7 · Revisão da Aula 19 | Fonte 8 · Revisão da Aula 20 |
| 3 | o dashboard: dados, resultados, interação em tempo real | `paginas/resumos.py` | `paginas/agente.py` |
| 4 | a apresentação: *por que confiar?* | o seu banco de provas, o baseline, o que o conferidor não vê | o seu banco de tarefas, o rastro, o que o agente não alcança |

Use esta tabela para conferir o que você entregou, e leve o item 4 (*por que confiar?*) para a entrega do **Projeto de Bloco** (30/11–05/12/2026, no calendário discente).

## 5. Fontes

AUFFARTH, B. *Generative AI with LangChain* (Packt, 2023), caps. 2 e 4 [I4] · CAELEN, O.; BLETE, M.-A. *Developing Apps with GPT-4 and ChatGPT* (O'Reilly, 2ª ed., 2024), caps. 2, 3 e 5 [N3]. O que os livros ensinam e hoje não existe (`load_summarize_chain`, `initialize_agent`, `pipeline("summarization")`) está nos guias completos, com a versão.
