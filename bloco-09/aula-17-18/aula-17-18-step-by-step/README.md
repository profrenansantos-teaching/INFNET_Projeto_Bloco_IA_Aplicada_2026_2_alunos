# Aulas 17–18 — Passo a passo: quem conversa, lembra; quem lembra, escolhe o que lembrar

> Os passos das **duas** aulas numa pasta só: os cinco da Aula 17 (scripts que conversam com um modelo; o passo 3 é um
> chat em Streamlit) e os cinco da Aula 18 (quatro memórias em dez turnos, e uma API com o seu cliente). Cada aula tem a
> sua numeração, por isso há dois "passo 1" — a tabela abaixo dá a ordem. O destino é a **v16** em
> `../../aula-18/demo/painel_ods_brasil/`. Os dados (o CSV do PRODES, lido da v16) e os dois diálogos de teste moram em
> `_dados.py`; quem responde, em `_motores.py`.

**Antes:** o ambiente da Etapa 8 (com o Streamlit, para o passo 3 da Aula 17) e **um dos dois motores**:

| Motor | O que precisa | Por resposta (medido) |
|-------|---------------|-----------------------|
| `api` — um modelo gratuito do OpenRouter | a sua chave (openrouter.ai → *Keys*) em `OPENROUTER_API_KEY` ou num `.env` — **nesta pasta ou na da v16**: um só `.env` na v16 serve aos passos e ao demo | em geral 2–5 s; às vezes muito mais (a fila do gratuito) |
| `local` — o Qwen2.5-1.5B-Instruct da Aula 16 | o modelo baixado: `cd ../../aula-18/demo/painel_ods_brasil` e `python -m src.baixar_modelo` | 11–24 s, na CPU (cresce com a conversa) |

`_motores.py` escolhe sozinho (`MOTOR = None`): a API, se achar a chave; senão, o local. Para forçar, troque `MOTOR`.

```bash
pip install -r ../../aula-18/demo/painel_ods_brasil/requirements-api.txt     # já inclui o requirements.txt
python passo01_sem_memoria.py
```

> O `.env` **nunca** vai para o Git (o `.gitignore` já o ignora) e nunca aparece na tela. A lista de modelos gratuitos
> **muda**: se o primeiro sumir, troque `MODELOS_GRATUITOS` em `_motores.py` (confira em openrouter.ai/models). Um `429`
> é a fila do gratuito: espere e tente de novo. Só **uma** API por vez na porta 8000 (a v16 e o passo 5 da Aula 18 usam
> a mesma).

## A ordem dos passos

**Em aula** = rodamos no encontro, no motor da API; **em casa** = a saída medida apareceu nos slides, e o passo é seu —
os do modelo local levam minutos.

| # | Aula · passo | Arquivo (o que trocar) | Como rodar | Rodamos | O que deve aparecer |
|--:|:------------:|------------------------|------------|:-------:|---------------------|
| 1 | 17 · 1 | `passo01_sem_memoria.py` (`LEMBRAR`) | `python passo01_sem_memoria.py` | em aula | `False`: *"E no ano anterior?"* vira chute; *"ela"* fica sem dono · `True`: 4 de 4 |
| 2 | 17 · 2 | `passo02_mensagens.py` (`COM_SISTEMA`) | `python passo02_mensagens.py` | **em casa** | a lista vai de 2 a 8 mensagens — e a entrada, de ~640 a ~800 tokens |
| 3 | 17 · 3 | `passo03_streamlit.py` (`USAR_SESSION_STATE`) | `streamlit run passo03_streamlit.py` | **em casa** | lista comum: depois da 2ª pergunta, **2 falas** na tela · `session_state`: 4 |
| 4 | 17 · 4 | `passo04_painel_calcula.py` (`FATOS`) | `python passo04_painel_calcula.py` | **em casa** | local, com a tabela: **0 de 4** (*"Rio Grande do Norte (RN), com 229 km²"*) · com os fatos: 4 de 4 |
| 5 | 17 · 5 | `passo05_api_por_dentro.py` (`MAX_TOKENS`) | `python passo05_api_por_dentro.py` | em aula | teto 400: **200** e `content: None` (o modelo pensou até o teto) · teto 1500: a resposta |
| 6 | 18 · 1 | `passo01_custo.py` | `python passo01_custo.py` | **em casa** | dez turnos, a conversa inteira: a entrada cresce a cada pergunta |
| 7 | 18 · 2 | `passo02_janela.py` (`JANELA`) | `python passo02_janela.py` | em aula | *"leu 5 das 19"* — e a 10ª pergunta erra: o Acre saiu da janela |
| 8 | 18 · 3 | `passo03_resumo.py` (`RESUMIDOR`; `MOTOR = "local"` em `_motores.py`) | `python passo03_resumo.py` | **em casa** | o local "resume": *"A capital do Pará é Belém."* — uma conversa que nunca aconteceu |
| 9 | 18 · 4 | `passo04_notas.py` (`NOTAS`) | `python passo04_notas.py` | em aula | as notas: *"Acre (AC), Mato Grosso (MT), Amazonas (AM), Rondônia (RO)"* — e a 10ª acerta |
| 10 | 18 · 5 | `passo05_servidor.py` (`GLOBAL`, `PERSISTIR`) + `cliente05.py` | `uvicorn passo05_servidor:app` · noutro terminal, `python cliente05.py duas` | em aula | `GLOBAL = True`: a 2ª pergunta da Ana é respondida com o **Amazonas do Bruno** |
| 11 | — | `../../aula-18/demo/painel_ods_brasil/` | `uvicorn api.main:app` + `streamlit run app.py` → **💬 Conversa** | em aula | a **v16**: o `/docs`, a página, o F5 (a conversa volta), o Apagar |

## Os passos com interruptor

Os arquivos vêm com o primeiro valor. Rode, anote, troque, rode de novo.

- **Linha 1 — `LEMBRAR`:** com `False`, só a pergunta nova vai ao modelo. Antes de rodar, preveja o que ele responde a
  *"E no ano anterior?"*. Depois, `True`.
- **Linha 5 — `MAX_TOKENS`:** com 400, o status é **200** e a resposta vem **vazia** (`finish_reason: length`): o
  pensamento conta no teto. Troque para 1500 e rode de novo. A chave nunca aparece na tela.
- **Linha 7 → linha 9:** a mesma janela de 4 mensagens e a mesma 10ª pergunta. Na janela, o modelo lê 5 das 19
  mensagens e erra; com `NOTAS = True`, uma linha de Python lembra os estados perguntados — e ele acerta. (Numa rodada da
  API, a janela pode acertar por sorte: olhe o rodapé *"leu 5 das 19"*.)
- **Linha 10 — `GLOBAL` e `PERSISTIR`:**
  1. `GLOBAL = True` (o padrão) · `python cliente05.py duas`: a Ana e o Bruno, intercalados, numa conversa só.
  2. Ctrl+C, `GLOBAL = False`, suba de novo, `duas` outra vez: cada um, a sua.
  3. `python cliente05.py nova` → Ctrl+C e suba de novo → `python cliente05.py ler <id>`: **404** — a conversa morava
     na memória do processo. Com `PERSISTIR = True`: **200** — ela estava em `conversas_passo05/` (o `.gitignore`
     desta pasta a ignora: é texto de quem testou).

## A ideia que amarra os passos

| A pergunta | A resposta | Linhas |
|------------|------------|-------:|
| **Quem conversa, lembra:** quem guarda a conversa? | quem **chama** o modelo — que reenvia a lista inteira, com a mensagem de sistema, a cada pergunta; na tela, o `st.session_state` | 1–3 |
| E o que o modelo deve ler dos dados? | os **fatos que o Python calculou**, não a tabela crua | 4–5 |
| **Quem lembra, escolhe o que lembrar:** o que vai ao modelo? | a conversa que a pessoa vê e a que o modelo lê não precisam ser a mesma — inteira, janela, resumo, notas: cada uma esquece ou custa algo | 6–9 |
| E onde a conversa mora? | no servidor, **por id** (não numa variável global), num arquivo — e é dado pessoal | 10 |

O porquê de cada passo e o código comentado estão nos guias:
[`../../aula-17/student-guide.md`](../../aula-17/student-guide.md) e
[`../../aula-18/student-guide.md`](../../aula-18/student-guide.md).

## Números medidos (não estimados)

**Motor local:** medido em 29/10/2026 · **motor da API:** em 28/10/2026 — o mesmo código. (i5-12400F, 32 GB, só CPU ·
Python 3.13 · torch 2.14 CPU · Transformers 5.21 · Streamlit 1.61 · FastAPI 0.142 · OpenRouter gratuito.) Os tempos
mudam de máquina para máquina, e as respostas da API, de uma rodada para outra.

| Linha | Local | API |
|------:|-------|-----|
| 1 | `False`: 3 de 4 — **inventa** *"Paraíba (PB): 1223 km²… Ceará (CE)… Pernambuco (PE)…"* e chama o desmatamento do MT de *"taxa de cobertura urbana"* · `True`: 4 de 4, 12,5–14,4 s | `False`: 3 de 4 (*"Não foi informado… 'ela'"*) · `True`: 4 de 4 |
| 2 | 642 → 808 tokens de entrada, 11,8–13,0 s, 4 de 4 | 635 → 796 tokens, 2,2–2,7 s · sem a mensagem de sistema: 0 de 4 |
| 3 | `AppTest`: lista comum, 2 falas e 2 mensagens após a 2ª pergunta · `session_state`: 4 e 4 · 0 exceções | — |
| 4 | tabela: **0 de 4** (*"Rio Grande do Norte (RN), com 229 km²"*; o MT *ao contrário*) · fatos: **4 de 4** | 4 de 4 e 4 de 4 (213–268 → 116–225 tokens de saída) |
| 5 | sem chave, o passo para: *"Sem a chave OPENROUTER_API_KEY (ambiente ou .env)…"* | teto 100 e 400 → vazio · 1500 → a resposta, 542 tokens |
| 6 | 8 de 10 · 639 → 1.308 tokens (~74 por turno) · **12,5 → 23,7 s** | 10 de 10 · 632 → 1.084 tokens (~50 por turno) |
| 7 | 6 de 10 · ~745–795 tokens a partir do 4º turno · a 10ª errada | 9 de 10 · a 10ª errada |
| 8 | 8 de 10 · o 1º "resumo": *"user: Qual é a capital do Pará? assistant: A capital do Pará é Belém."* · +45,5 s em resumos | resumidor 2: 10 de 10 numa rodada, 9 de 10 em duas (+35 a 81 s) |
| 9 | **9 de 10** · a 10ª certa (*"…no estado do Acre (AC) diminuiu…"*) · 0 chamadas a mais | **10 de 10** (~740–770 tokens) |
| 10 | global: a Ana recebe o Amazonas do Bruno · por id: cada um, a sua · sem persistir: **404** após reiniciar · com: **200** | o mesmo (o Bruno, no global: *"O painel não tem esse dado."*) |

> O ✓ dos scripts só confere se a resposta tem os números certos. **Leia as respostas:** um ✓ pode vir com uma frase sem
> pé nem cabeça.
