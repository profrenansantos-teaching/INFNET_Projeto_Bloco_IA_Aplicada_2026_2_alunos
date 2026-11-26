# Aulas 17–18 (versão compacta) — Material de apoio do aluno
### Quem conversa, lembra; quem lembra, escolhe o que lembrar · PB Etapa 9 · subcompetência 5.1 · **TP5, Opção 1**

> **Este guia é um MAPA.** A Etapa 9 inteira foi dada num encontro só; o material completo continua nos guias das aulas
> separadas — **leia-os**: `../aula-17/student-guide.md` (lembrar) e `../aula-18/student-guide.md` (escolher o que
> lembrar, e onde). Aqui estão o essencial, a ordem de leitura e o checklist da Opção 1 do TP5.
>
> **Antes de tudo:** um dos dois motores — uma chave gratuita do OpenRouter num `.env` (nunca no código), ou o
> Qwen2.5-1.5B da Etapa 8 baixado.

---

## 1. O essencial, em dez linhas

1. **O modelo não lembra** — cada chamada começa do zero. Memória é mandar a conversa **inteira** [Caelen, p105].
2. **A lista de mensagens:** `system` (instruções e dados — quem põe é o servidor), `user`, `assistant`.
3. **Na tela, a conversa mora no `st.session_state`** — numa lista comum, o rerun a apaga.
4. **O painel calcula; o modelo conversa:** dê ao modelo **fatos** calculados, não a tabela (o local: 0/4 × 4/4).
5. **Local ou API** (o TP5 aceita os dois): o local não manda nada para fora e leva ~15 s; a API gratuita, 2–5 s em
   geral — com fila (429), respostas vazias e a conversa indo a terceiros.
6. **Lembrar tudo custa:** a entrada cresce a cada turno (632 → 1.084 tokens em dez turnos).
7. **A janela** é barata e esquece; **o resumo** pelo modelo custa uma chamada, perde coisas — e o modelo pequeno não
   resume; **as notas** (as entidades já citadas, anotadas pelo Python) lembram sem custo.
8. **Teste com uma pergunta que volta ao começo** — senão o teste não separa uma memória da outra.
9. **No servidor: uma conversa por id** (`uuid4`), em arquivo, com trava — nunca numa variável global.
10. **Conversa é dado pessoal:** fora do Git, apagável (`DELETE`), e o link da conversa é a chave.

## 2. A ordem de leitura

| # | Leia | Para |
|--:|------|------|
| 1 | `../aula-17/student-guide.md` §1–§4 | a memória, a lista, o `session_state`, os fatos |
| 2 | `../aula-17/student-guide.md` §5–§6 | os dois motores, a chave, o que o gratuito faz, a rota |
| 3 | `../aula-18/student-guide.md` §1–§5 | o custo e as quatro memórias |
| 4 | `../aula-18/student-guide.md` §6–§7 | a conversa no servidor e o dado pessoal |
| 5 | `aula-17-18-step-by-step/README.md` (o detalhe de cada passo: os READMEs das pastas das Aulas 17 e 18) | os passos que não rodaram em sala |

## 3. O seu TP5 — a Opção 1, completa

- [ ] A conversa **inteira** (ou o que a sua memória escolhe) vai ao modelo a cada pergunta
- [ ] Na tela, `st.chat_message` + `st.chat_input` — e a conversa (ou o id dela) no `st.session_state`
- [ ] Os **fatos** que o seu painel calcula, na mensagem de sistema — e o que dizer quando não houver o dado
- [ ] O motor (local ou API), justificado; a chave (se houver) fora do código e do Git
- [ ] Um teste de dez perguntas — a última voltando à primeira — e a memória escolhida, com o que ela custa e esquece
- [ ] A conversa guardada por id, fora do processo — ou, se ficou no cliente, por quê; um jeito de apagar
- [ ] Charter e DSR: dados + IA + prompt alinhados ao problema; a conversa como dado (onde mora, quem lê, quem apaga)
- [ ] O argumento (item 4): por que essa memória, para esse problema
