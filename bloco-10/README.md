# Bloco 10 — Sumarização e agentes
### PB Etapa 10 · Competência 5 · **TP5, Opções 2 e 3** (já entregue) — a próxima entrega é a do **Projeto de Bloco** (30/11–05/12)

**Competência 5:** utilizar Prompt Engineering e LLMs na criação de apps inteligentes.

As duas aulas desta etapa foram dadas com o material da **versão compacta** (em 26/11 e 03/12), depois da entrega do TP5.
Por isso o bloco tem três pastas — comece pela primeira:

| Pasta | Subcomp. | Tema | O que tem |
|-------|:--------:|------|-----------|
| [aula-19-20/](aula-19-20/) | **5.2 + 5.3** | **Quem resume, decide o que fica; quem age, presta contas** | **Comece por aqui:** os slides em PDF, o [mapa da aula](aula-19-20/student-guide.md) e [todos os passos](aula-19-20/aula-19-20-step-by-step/) |
| [aula-19/](aula-19/) | **5.2** | **Quem resume, decide o que fica** | o [guia completo](aula-19/student-guide.md) da sumarização e o painel **v17** |
| [aula-20/](aula-20/) | **5.3** | **Quem age, presta contas** | o [guia completo](aula-20/student-guide.md) dos agentes e o painel **v18**, o do fim da aula |

| Subcomp. | O que você deve ser capaz de fazer | Leitura de apoio |
|---------:|-----------------------------------|------------------|
| **5.2** | Automatizar a sumarização de textos com LLMs utilizando LangChain/HuggingFace/Streamlit ou OpenAI/FastAPI/Streamlit. | AUFFARTH, *Generative AI with LangChain*, cap. **4** · CAELEN & BLETE, *Developing Apps with GPT-4 and ChatGPT*, cap. **3** |
| **5.3** | Desenvolver agentes para resolver problemas complexos utilizando LangChain/HuggingFace/Streamlit ou OpenAI/FastAPI/Streamlit. | AUFFARTH, cap. **4** · CAELEN & BLETE, caps. **2** e **5** |

## O arco do bloco

No Bloco 9, o modelo conversou: quem lembra é quem chama. Agora ele **escreve** e **decide**. A **v17** resume as
notícias da coleta — e mede: o prompt é a especificação; um banco de provas com 40 fatos rotulados **antes** de rodar; o
**baseline** das primeiras frases, sem modelo nenhum (29 de 40), que ganhou de um dos modelos; o **conferidor**, que
acha número fora do texto (*"de 80 para 80 dias"*) e diz o que não vê; o gratuito que "pensa" e devolve vazio ou
cortado, com status 200; de uma vez ou em partes; e o **lote** à parte, que o painel só lê. A **v18** age: o **laço** do
agente (o modelo pede; o Python executa); **a ferramenta é o prompt** (de 9 para 11–12 de 12, com o mesmo modelo); as
proteções (o limite, o erro que vira observação); a notícia envenenada que manda *"dispensar as equipes de campo"*; e a
regra que fecha a etapa: **ele propõe; uma pessoa grava**.

> **O livro não cobre tudo.** `pipeline("summarization")`, `load_summarize_chain` e `initialize_agent` não existem mais
> nas versões de hoje. Os [guias](aula-19/student-guide.md) dizem, com página, o que veio dos livros e o que foi medido
> no lugar.

## ⚠️ Antes de rodar

- **A chave é a mesma da Etapa 9:** `OPENROUTER_API_KEY` no ambiente ou num `.env` na pasta do demo (o `.env.example`
  mostra o formato). Os passos a procuram na pasta deles ou na do demo da Aula 20. Nunca no Git.
- **Para agentes (Opção 3), o modelo local não serve:** acertou 4 de 12 tarefas, em 14 minutos. Para resumir, serve mal
  (21 de 40) — leia os resumos.
- **A cota do gratuito:** segundo a documentação do OpenRouter, uma conta sem créditos tem 20 pedidos por minuto e **50
  por dia** (não verificado por nós). Um lote de 15 notícias gasta 16 pedidos; o banco de 12 tarefas, ~27. O lote não
  paga duas vezes: o que já foi resumido fica no arquivo.
- **Sem modelo e sem rede rodam:** os passos 19.2 (com `QUEM = "ninguem"`), 19.3, 20.4 e 20.5 (com `MODELO = "roteiro"`).
- **Os passos 6 são opcionais** e pedem `pip install langchain langchain-openai`.

## Avisos práticos

- **Os avisos do [Bloco 9](../bloco-09/README.md) continuam valendo:** um dos dois motores, a lista de modelos gratuitos
  que muda, o `429` da fila, uma API por vez na porta 8000.
- **Cada aula tem os seus passos 1 a 6.** `passo01_primeiro_resumo.py` é o passo 1 da Aula 19;
  `passo01_sem_ferramentas.py`, o da Aula 20. O [`README.md` da pasta](aula-19-20/aula-19-20-step-by-step/README.md) dá a
  ordem.
- **Nunca vão para o Git:** o `.env`, `data/alertas/`, `data/conversas/`, `data/relatos/` e `alertas_passo05.csv` — o
  `.gitignore` já cuida. **Vão:** `data/processed/resumos.json` e `data/agente/avaliacao_*.json`.
- **Os tempos e as respostas da API mudam** de uma rodada para outra; os passos sem modelo, não.

**Depois do TP5:** para conferir o que você entregou — e levar o item 4 (*por que confiar?*) para a entrega do Projeto
de Bloco —, use o checklist da seção 4 do [`aula-19-20/student-guide.md`](aula-19-20/student-guide.md).
