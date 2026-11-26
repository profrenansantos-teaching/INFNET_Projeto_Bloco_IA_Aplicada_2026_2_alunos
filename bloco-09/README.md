# Bloco 9 — Memória conversacional
### PB Etapa 9 · Competência 5 · **TP5, Opção 1** (memória conversacional; entrega na semana de 23–28/11)

**Competência 5:** utilizar Prompt Engineering e LLMs na criação de apps inteligentes.

As duas aulas desta etapa couberam em **um encontro** (12/11). Por isso o bloco tem três pastas — comece pela primeira:

| Pasta | Subcomp. | Tema | O que tem |
|-------|:--------:|------|-----------|
| [aula-17-18/](aula-17-18/) | **5.1** | **Quem conversa, lembra; quem lembra, escolhe o que lembrar** | **Comece por aqui:** os slides em PDF, o [mapa da aula](aula-17-18/student-guide.md) e [todos os passos](aula-17-18/aula-17-18-step-by-step/) |
| [aula-17/](aula-17/) | **5.1** | **Quem conversa, lembra** | o [guia completo](aula-17/student-guide.md) da conversa que lembra e o painel **v15** |
| [aula-18/](aula-18/) | **5.1** | **Quem lembra, escolhe o que lembrar** | o [guia completo](aula-18/student-guide.md) das quatro memórias e o painel **v16**, o do fim da aula |

| Subcomp. | O que você deve ser capaz de fazer | Leitura de apoio |
|---------:|-----------------------------------|------------------|
| **5.1** | Implementar memória conversacional para manter o contexto nas interações. | CAELEN & BLETE, *Developing Apps with GPT-4 and ChatGPT*, caps. **2** e **3** · AUFFARTH, *Generative AI with LangChain*, cap. **5** (*Memory*) |

## O arco do bloco

No Bloco 8, o modelo entrou na API: escolhido medindo, carregado uma vez. Agora ele **conversa** — e conversa pede
memória. A **v15** descobre que o modelo **não lembra**: quem lembra é quem **chama**, reenviando a lista de mensagens a
cada pergunta; na tela, a conversa mora no `st.session_state`; e o modelo não lê a tabela crua — **o painel calcula** os
fatos, e o modelo conversa sobre eles. São dois motores: o modelo local da Etapa 8 ou um modelo gratuito pela API do
OpenRouter, com a chave fora do código. A **v16** escolhe **o que lembrar**: a conversa inteira custa mais a cada
pergunta; a janela esquece o primeiro estado; o resumo custa uma chamada e pode inventar; as **notas** — o painel calcula
também a memória — acertam sem chamada a mais. E a conversa sai da tela e vai para o servidor, **por id** e em arquivo:
passa a ser **dado pessoal**.

> **O livro não cobre tudo.** Os [guias](aula-17/student-guide.md) dizem, com página, o que veio dos livros e o que foi
> medido no lugar: o 200 vazio do modelo que "pensa", o 429 do gratuito, a conversa que mistura duas pessoas.

## ⚠️ Antes de rodar: um dos dois motores

| Motor | O que precisa | Por resposta (medido) |
|-------|---------------|-----------------------|
| **API** — um modelo gratuito do OpenRouter | uma conta em openrouter.ai → *Keys* (ponha um **limite de gasto**) e a chave em `OPENROUTER_API_KEY` ou num `.env` na pasta do demo — o `.env.example` mostra o formato | em geral 2–5 s |
| **local** — o Qwen2.5-1.5B da Etapa 8 | o modelo baixado: `python -m src.baixar_modelo`, da pasta do demo (3,1 GB, uma vez) | 11–24 s, na CPU |

- **Sem chave, nada quebra:** os passos usam o modelo local sozinhos (`MOTOR = None` em `_motores.py`); a API do demo
  responde **503** só no motor da API.
- **Com a API gratuita, a conversa sai da sua máquina.** Não mande dado pessoal. O `.env` nunca vai para o Git (o
  `.gitignore` já o ignora) e nunca aparece na tela.
- **A lista de modelos gratuitos muda.** Se o primeiro sumir, troque `MODELOS_GRATUITOS` — em `_motores.py` (passos) ou
  em `src/motores_conversa.py` (demo); confira em openrouter.ai/models. Um `429` é a fila do gratuito: espere e tente de
  novo.

## Avisos práticos

- **Os avisos do [Bloco 8](../bloco-08/README.md) continuam valendo:** o ambiente fora de pastas sincronizadas, as APIs
  sem `--reload`, uma coisa pesada por vez.
- **Cada aula tem os seus passos 1 a 5.** `passo01_sem_memoria.py` é o passo 1 da Aula 17; `passo01_custo.py`, o da
  Aula 18. O [`README.md` da pasta](aula-17-18/aula-17-18-step-by-step/README.md) dá a ordem.
- **Só uma API por vez na porta 8000:** a v16 e o passo 5 da Aula 18 usam a mesma.
- **Leia as respostas.** O ✓ dos passos só confere se a resposta tem os números certos; uma resposta pode acertar o
  número numa frase sem pé nem cabeça.

**O TP5, Opção 1:** o checklist está na seção 3 do [`aula-17-18/student-guide.md`](aula-17-18/student-guide.md).
