# Projeto de Bloco: Inteligência Artificial Aplicada — Materiais do Aluno
### Ciência de Dados Aplicada · Faculdade INFNET · 2026/2 (3T26)

Professor: **Renan Santos** · Plano de Ensino: `IAAP01d`

Este repositório reúne **tudo o que você recebe** da disciplina: os slides de cada encontro,
o material de apoio, os passos executáveis e o código do painel que construímos juntos.

---

## O que você vai construir

Um **dashboard interativo em Python com Streamlit** — o **Painel ODS Brasil** — que integra
**WebScraping, APIs e LLMs**, aplicando métodos de gestão de projetos data-driven
(**CRISP-DM** e **TDSP**). O fio condutor dos trabalhos práticos são **soluções sustentáveis
alinhadas a ESG e à Agenda 2030 (ODS)**.

O painel cresce a cada aula. Cada pasta `demo/painel_ods_brasil/` é uma **versão** dele, e o
`README.md` de dentro lista exatamente **o que mudou da versão anterior e por quê** — é a melhor
forma de ver a progressão.

---

## Mapa das aulas

| Aula | Pasta | Tema | Etapa do PB | Entrega |
|:----:|-------|------|:-----------:|:-------:|
| **1** | [aula-01/](aula-01/) · [aula-01-colab/](aula-01-colab/) | Introdução ao planejamento de projeto de Ciência de Dados | 1 | TP1 |
| **2–3** | [aula-02/](aula-02/) · [aula-02-colab/](aula-02-colab/) | Coleta e visualização de dados com Python e Streamlit | 2 | TP1 |
| **5** | [bloco-03/aula-05/](bloco-03/aula-05/) | Do meu computador para a internet (ambiente, Git, deploy) | 3 | TP2 |
| **6** | [bloco-03/aula-06/](bloco-03/aula-06/) | O painel responde ao usuário (widgets, formulário, estado) | 3 | TP2 |
| **7** | [bloco-04/aula-07/](bloco-04/aula-07/) | Quando não existe API (extração de conteúdo web) | 4 | TP2 |
| **8** | [bloco-04/aula-08/](bloco-04/aula-08/) | O arquivo entra, o arquivo sai (upload/download, cache, estado) | 4 | TP2 |
| **9** | [bloco-05/aula-09/](bloco-05/aula-09/) | Uma pergunta, uma página (aplicação multipáginas) | 5 | TP3 |
| **10** | [bloco-05/aula-10/](bloco-05/aula-10/) | Quando o dado chega depois (páginas dinâmicas com Selenium) | 5 | TP3 |
| **11** | [bloco-06/aula-11/](bloco-06/aula-11/) | Do outro lado da API (FastAPI: o ambiente e as primeiras rotas) | 6 | TP3 |
| **12** | [bloco-06/aula-12/](bloco-06/aula-12/) | Quem recebe, valida (FastAPI: POST, validação, routers, o painel como cliente) | 6 | TP4 |
| **13–14** | [bloco-07/aula-13-14/](bloco-07/aula-13-14/) · [aula-13/](bloco-07/aula-13/) · [aula-14/](bloco-07/aula-14/) | Quem responde, promete; quem falha, explica (FastAPI: response models e exceções HTTP) | 7 | TP4 |
| **15–16** | [bloco-08/aula-15-16/](bloco-08/aula-15-16/) · [aula-15/](bloco-08/aula-15/) · [aula-16/](bloco-08/aula-16/) | Quem escolhe, mede; quem pesa, carrega uma vez (o modelo LLM: escolher medindo e integrar com FastAPI) | 8 | TP4 |
| **17–18** | [bloco-09/aula-17-18/](bloco-09/aula-17-18/) · [aula-17/](bloco-09/aula-17/) · [aula-18/](bloco-09/aula-18/) | Quem conversa, lembra; quem lembra, escolhe o que lembrar (memória conversacional) | 9 | TP5 |
| **19–20** | [bloco-10/aula-19-20/](bloco-10/aula-19-20/) · [aula-19/](bloco-10/aula-19/) · [aula-20/](bloco-10/aula-20/) | Quem resume, decide o que fica; quem age, presta contas (sumarização e agentes com LLMs) | 10 | TP5 |

> As aulas 1 e 2 têm uma **versão paralela para Google Colab** (pastas `-colab`): o mesmo conteúdo,
> com a parte de dados rodando no navegador, sem instalar nada. O **app Streamlit** continua local.

---

## O que tem dentro de cada pasta de aula

| Arquivo / pasta | Para quê |
|-----------------|----------|
| `student-guide.md` | **Comece por aqui.** O material de apoio: o que ler antes, a cola de código da aula, os erros comuns e o checklist do TP. |
| `Aula XX-DDMMM2026.pdf` | Os slides **como foram apresentados** em sala, em PDF. |
| `PB_IA_Aplicada_AulaXX_slides.pptx` | O deck completo da aula (versão de referência). **Só até a Aula 8** — a partir da Aula 9, os slides vêm apenas em PDF. |
| `aula-XX-step-by-step/` | Os **passos executáveis**: um arquivo por conceito, que roda sozinho e explica no `print` o que acabou de acontecer. Tem um `README.md` com a ordem recomendada. |
| `demo/painel_ods_brasil/` | O **código do painel** na versão daquela aula, rodável. |

---

## Como rodar o código

Você precisa de **Python 3.12+**. Em qualquer pasta `demo/painel_ods_brasil/`:

```bash
python -m venv .venv
.venv\Scripts\Activate.ps1        # Windows  ·  source .venv/bin/activate no macOS/Linux
pip install -r requirements.txt
streamlit run app.py
```

Os passos executáveis rodam do mesmo jeito, um por vez:

```bash
cd aula-02/aula-02-step-by-step
python passo01_chamada_basica.py
```

**Sem internet ou com a API bloqueada?** Quase todos os passos funcionam offline: eles leem
respostas reais já salvas em JSON (pastas `dados/` e `data/sample/`). Os `README.md` de cada pasta
dizem quais passos precisam de rede.

A partir da Aula 7, a **coleta** é uma etapa separada do app — rode-a antes:

```bash
python -m src.coleta_web     # coleta e grava em data/processed/
streamlit run app.py         # o app lê o que a coleta gravou
```

A partir da Aula 11, o projeto tem também uma **API** (FastAPI), que roda **noutro terminal**, ao lado do
app — sempre **da pasta `painel_ods_brasil/`**:

```bash
pip install -r requirements-api.txt      # tudo do app + fastapi + uvicorn
uvicorn api.main:app --reload            # e abra http://127.0.0.1:8000/docs
```

A partir da Aula 15, o `requirements-api.txt` traz também o **modelo de linguagem** (`transformers`, `torch`), e os pesos
dos modelos são baixados **uma vez**, com internet. A API com o modelo sobe **sem** `--reload`. Os tamanhos, a memória e os
comandos estão no [README do Bloco 8](bloco-08/README.md).

A partir da Aula 17, o painel conversa com um modelo: o local, da Etapa 8, ou um **gratuito**, pela API do OpenRouter.
Para o gratuito, a chave vai em `OPENROUTER_API_KEY` ou num `.env` na pasta do demo (copie o `.env.example`) — **nunca**
no código nem no Git. Sem chave, nada quebra: o motor local responde. Os detalhes estão no
[README do Bloco 9](bloco-09/README.md).

---

## Bibliografia de apoio

Os livros de referência da disciplina são indicados no Plano de Ensino e estão disponíveis na
**biblioteca virtual da INFNET**. Eles **não** são distribuídos aqui — são material protegido por
direitos autorais. Os guias de cada aula citam capítulo e página (ex.: `[Richards, p174]`) para
você ir direto ao ponto.

---

## IA como copiloto

Usar IA generativa para programar é **encorajado** nesta disciplina — com uma condição que vale
para toda entrega: **você precisa entender o que foi gerado e saber explicar as decisões**. O
`student-guide.md` da Aula 1 tem a seção com as regras e bons prompts.

---

## Dúvidas

Traga para a aula ou use o canal da turma. Se um comando não funcionar, copie a **mensagem de erro
inteira** — ela é metade do diagnóstico.

---
Materiais da disciplina · uso didático · © Renan Santos / INFNET
