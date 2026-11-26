# Painel de Indicadores Sustentáveis do Brasil — v16

Demo do **Projeto de Bloco: Inteligência Artificial Aplicada** (INFNET) · **Aula 18 · PB Etapa 9**.

Painel ESG/ODS em **Python puro** (sem pandas), com uma **API** própria (FastAPI). Na v15, o painel aprendeu a
**conversar** sobre o desmatamento — e quem lembrava era a página, que mandava a conversa **inteira** a cada pergunta.
Na **v16**, quem lembra é a **API**: a conversa mora no servidor, com um número (o `id`), sobrevive à aba fechada e à
API reiniciada — e o servidor **escolhe o que o modelo lê** dela. A pessoa vê a conversa toda; o modelo lê o que a
**memória** da conversa manda.

É a **Opção 1 do TP5 — memória conversacional**, completa.

## Três ambientes, três arquivos de requisitos

| Para… | Instale | O que vem |
|-------|---------|-----------|
| **usar** o app (e o que o Community Cloud instala) | `pip install -r requirements.txt` | Streamlit, requests, urllib3, beautifulsoup4 |
| **coletar** a fonte dinâmica (só na sua máquina) | `pip install -r requirements-coleta.txt` | tudo acima **+ selenium** |
| **servir a API — com o modelo** (só na sua máquina) | `pip install -r requirements-api.txt` | tudo acima do app **+ fastapi + uvicorn + transformers + torch + huggingface_hub** |

> **Nenhuma dependência nova na v16.** As conversas são arquivos JSON (`json`, da biblioteca padrão); o id, um
> `uuid4` (`uuid`); a trava, um `threading.Lock`.

## Rodar localmente

Como na v15 ([DEPLOY §17](DEPLOY.md)): o modelo local baixado (`python -m src.baixar_modelo`) e/ou a chave do
OpenRouter no `.env`.

| Terminal 1 — o **painel** (pessoas) | Terminal 2 — a **API** (programas) |
|---|---|
| `streamlit run app.py` | `uvicorn api.main:app` |
| http://localhost:8501 → **💬 Conversa com os dados** | http://127.0.0.1:8000/docs → **conversa guardada** |

## As quatro memórias

Quem abre a conversa escolhe o que o modelo vai lembrar dela. Medido com um diálogo de **dez** perguntas — a última
volta ao **primeiro** estado perguntado (*"Voltando ao primeiro estado que eu perguntei: aumentou ou diminuiu?"*):

| Memória | O que o modelo lê (além das instruções e dos fatos) | Motor da API | Modelo local (CPU) |
|---------|------------------------------------------------------|--------------|--------------------|
| **notas** (padrão) | as 4 últimas mensagens + *"Estados que a pessoa já perguntou, na ordem: Acre (AC), Mato Grosso (MT)…"* — **o Python anota**, sem chamar o modelo | **10/10** · ~740–780 tokens por pergunta | **9/10** · 659–861 tokens · 12–24 s |
| **resumo** | as 4 últimas + um resumo do que saiu delas, **escrito pelo modelo** (uma chamada a mais a cada 2 trocas) | 9 ou 10/10 (varia) · +17 a 81 s de resumos | ⚠️ **não resume** — inventou *"A capital do Pará é Belém"* |
| **janela** | só as 4 últimas | 9/10 — esqueceu o 1º estado · ~720–750 tokens | 6/10 |
| **inteira** | tudo — até 20 mensagens (depois, **409**) | 10/10 · 632 → 1.088 tokens, crescendo | 8/10 · 639 → 1.308 tokens |

**Por que notas é a padrão:** acertou o diálogo nos dois motores, com a entrada **parada** e **nenhuma** chamada a
mais. É o princípio da Aula 17 — *o painel calcula; o modelo conversa* — aplicado à memória. Ela é **deste domínio**
(procura as UFs do PRODES): no seu projeto, as "notas" são as entidades do seu assunto.

## A conversa guardada, por dentro

```json
POST /conversas                     {"memoria": "notas"}
201  {"id": "8f5c4211…", "memoria": "notas", "criada_em": "2026-10-28T…", "mensagens": [], "resumo": "", "notas": []}

POST /conversas/8f5c4211…/mensagens  {"pergunta": "Voltando ao primeiro estado que eu perguntei: aumentou ou diminuiu?", "motor": "api"}
200  {"resposta": "O desmatamento no Acre (AC) diminuiu, de 449 km² em 2024 para 324 km² em 2025.",
      "motor": "api", "modelo": "nvidia/nemotron-3.5-super-vl:free", "segundos": 2.9, "tokens_entrada": 776, …,
      "mensagens_na_conversa": 20, "mensagens_lidas": 6, "segundos_resumo": null}
```

O cliente manda **só a pergunta nova**. `mensagens_lidas: 6` — de 19 mensagens na conversa, o modelo leu as instruções
e as 5 últimas; o resto, a memória de notas resumiu numa linha.

| Pedido | Resposta |
|--------|----------|
| `GET /conversas/{id}` | a conversa **inteira** (o que a pessoa vê), o resumo e as notas |
| `DELETE /conversas/{id}` | **204** — o arquivo some de `data/conversas/` |
| um id que não existe (ou já apagado) | **404** — *"Não há conversa com esse id…"* |
| um id fora do formato (`abc`, `../../api/main`) | **422** (formato) ou **404** — nunca vira caminho de arquivo |
| a 21ª mensagem na memória **inteira** | **409** — *"Esta conversa chegou a 20 mensagens… Abra outra conversa — ou use as memórias de notas ou de resumo"* |
| o motor não responde | **503** — e **nada** é guardado: a pergunta sem resposta não entra na conversa |

## O que mudou da v15 para a v16

| # | Mudança | Onde | Por quê |
|---|---------|------|---------|
| 1 | A conversa mora na **API**: abrir, perguntar, ler, apagar | `api/rotas/conversas.py` | na v15, fechou a aba, a conversa acabou — e o cliente mandava tudo, a cada vez |
| 2 | **Uma conversa por id** (`uuid4`), nunca uma variável global | `src/memoria.py` | numa global, a pergunta de uma pessoa foi respondida com a conversa da outra (🐛, passo 5) |
| 3 | **Um arquivo** por conversa em `data/conversas/` — fora do Git | `src/memoria.py` · `.gitignore` | na memória do processo, reiniciar a API apagou as conversas (🐛, passo 5); e é texto de pessoas |
| 4 | **Uma trava** por conversa | `src/memoria.py` · `api/rotas/conversas.py` | sem ela, duas perguntas simultâneas guardaram 2 das 4 mensagens (medido) |
| 5 | **Quatro memórias**: notas (padrão), resumo, janela, inteira | `src/memoria.py` | a inteira cresce; a janela esquece; o resumo custa e perde — e o modelo local não resume (🐛, passos 1–4) |
| 6 | O resumidor pede **as perguntas, na ordem** | `src/memoria.py` (`RESUMIDOR`) | o primeiro guardou os números e perdeu o 1º estado perguntado (🐛, passo 3) |
| 7 | A página guarda **só o id** — no `session_state` e no endereço (`?conversa=…`) | `paginas/conversa.py` | o F5 e o link voltam à conversa; o rodapé mostra quanto o modelo leu |
| 8 | **Apagar** a conversa (`DELETE`, 🗑️) | `api/rotas/conversas.py` · `paginas/conversa.py` | quem escreveu tem o direito de apagar |

## Estrutura

```
painel_ods_brasil/
├── paginas/conversa.py       o id (session_state + ?conversa=) · a memória · o rodapé "leu 5 das 19" · 🗑️   ← v16
├── src/
│   ├── memoria.py            guardar, carregar, apagar, a trava · o que o modelo lê: notas/resumo/janela/inteira ← v16
│   ├── cliente_api.py        + abrir_conversa, perguntar, ler_conversa, apagar_conversa
│   └── …
├── api/
│   ├── rotas/conversas.py    POST /conversas · POST /{id}/mensagens · GET · DELETE · 404 · 409 · 503         ← v16
│   ├── rotas/conversa.py     POST /conversar (v15, sem estado) · responder_com() — os dois motores
│   ├── modelos.py            + PedidoNovaConversa, PerguntaNaConversa
│   └── respostas.py          + ConversaGuardada, MensagemGuardada, RespostaNaConversa
└── data/conversas/           um .json por conversa — NÃO vai ao Git                                           ← v16
```

## Publicar

```bash
git status                    # confira: nem o .env nem data/conversas/ podem aparecer aqui
git add .
git commit -m "v16: a conversa guardada na API — quatro memórias, uma por id, em arquivo, apagável"
git push
```

## Verificação

Confirmado em 28/10/2026 — Python 3.13, torch 2.14.1 (CPU), Transformers 5.21, FastAPI 0.142, uvicorn 0.52,
Streamlit 1.61 (Windows 11 · i5-12400F, 12 *threads*, 32 GB): servidor **real** (`uvicorn`) + `requests`, o diálogo de
dez turnos em cada memória; `AppTest` da página e das onze páginas — também sem `torch`.

| Afirmação | Verificação |
|---|---|
| As quatro memórias, motor da API | notas 10/10 · resumo 9/10 (noutra rodada, 10/10) · janela 9/10 · inteira 10/10 |
| O modelo local | notas 9/10 · inteira 8/10 · janela 6/10 · resumo: inventou uma conversa; reescrito o pedido, copiou a conversa (mais de 30 s) |
| O limite da inteira | a 11ª pergunta → **409** com a frase |
| A persistência | a API reiniciada: `GET` → 200 com as mesmas mensagens; a conversa continua; `DELETE` → 204; `GET` → 404 |
| Duas pessoas | Acre × Amazonas, intercaladas: cada *"E no ano anterior?"* respondida com a própria conversa |
| A trava | duas perguntas simultâneas na mesma conversa: 4 de 4 mensagens guardadas (sem a trava: 2 de 4) |
| O 503 | sem o modelo local: 503 — e a conversa continua com 0 mensagens |
| Os ids | inexistente → 404 · `abc` → 422 · `..%2F..%2Fapi%2Fmain` → 404 |
| A página | a 1ª pergunta abre a conversa; o F5 (`?conversa=`) volta a ela; *Apagar* → o aviso; resumo + local → o aviso |
