# Aula 17 — Material de apoio do aluno
### Quem conversa, lembra · PB Etapa 9 · subcompetência 5.1 · **TP5, Opção 1** (memória conversacional)

> **O que você leva desta aula:** como fazer o seu painel **conversar** sobre os dados do projeto — e **lembrar** o que
> já foi dito. Por que o modelo não lembra, onde a conversa mora, o que o modelo deve ler, e como usar um modelo local
> ou uma API gratuita sem pôr a chave no código. Os passos estão em `../aula-17-18/aula-17-18-step-by-step/`; o projeto completo, na v15
> (`demo/painel_ods_brasil/`).

---

## 1. O modelo não lembra

Cada chamada a um modelo de linguagem começa do zero. Se você manda só a pergunta nova, *"E no ano anterior?"* não tem
resposta — e o modelo **chuta**. Medido (passo 1): o modelo local respondeu com **Paraíba, Ceará e Pernambuco**,
estados que nem estão nos dados; o da API perguntou *"de qual estado se refere 'ela'?"*.

> *"Note that the API does not store previous messages in its context… The entire conversation must be sent each time
> to simulate a chat session."* [Caelen, p105]

**Memória, aqui, é isto:** mandar a conversa **inteira** a cada pergunta.

```python
mensagens = [sistema()] + conversa + [{"role": "user", "content": pergunta}]
resposta = responder(mensagens)
conversa += [{"role": "user", "content": pergunta}, {"role": "assistant", "content": resposta}]
```

## 2. A lista de mensagens e os três papéis

| Papel | O que é | No projeto |
|-------|---------|------------|
| `system` | *"helps set the behavior of the assistant"* [Caelen, p111] | as instruções e os **fatos** — quem põe é o **servidor** |
| `user` | o que a pessoa escreveu | as perguntas |
| `assistant` | o que o modelo já respondeu — *"storing prior messages is necessary to give context"* [p112] | as respostas anteriores |

A lista **só cresce** — e o tamanho dela é o que você paga, em tempo ou em dinheiro (passo 2):

| Turno | Mensagens | Tokens de entrada (com o `system`) | Sem o `system` |
|------:|----------:|-----------------------------------:|---------------:|
| 1 | 2 | 635 | 34 |
| 4 | 8 | 796 | **1.079** |

Sem o `system`, o modelo não sabe nada do painel: 0 de 4 — e responde com parágrafos que voltam na conversa.

> **E o LangChain?** O `ConversationBufferMemory` do Auffarth *"stores the messages in a variable"* [Auffarth, p185] —
> é a mesma lista, com outro nome. O código do livro é de 2023 (LangChain 0.0.x, OpenAI paga); as classes mudaram
> depois. Saber o mecanismo vale mais que decorar a classe.

## 3. Na tela: a conversa mora no `st.session_state`

```python
conversa = st.session_state.setdefault("conversa", [])     # sobrevive ao rerun — é DESTA aba

for fala in conversa:
    with st.chat_message(fala["role"]):                     # "user" e "assistant": os mesmos nomes da lista
        st.markdown(fala["content"])

pergunta = st.chat_input("Pergunte sobre os dados…")
if pergunta:
    ...
```

🐛 Com `conversa = []` no começo do script, a conversa **some** a cada pergunta: o Streamlit roda o script inteiro a
cada interação (Aula 6). E o modelo recebe só a última pergunta — o erro do §1, pela tela.

## 4. O painel calcula; o modelo conversa

Não entregue a tabela para o modelo fazer contas. Com a tabela do PRODES (quatro anos × nove UFs), o modelo local
respondeu *"Rio Grande do Norte (RN), com 229 km²"* — **0 de 4**. Com os **fatos** que o Python calculou, **4 de 4**:

```
- Em 2025, a maior taxa foi a de Pará (PA): 2064 km²; a segunda, Mato Grosso (MT): 1593 km².
- Pará (PA): 2395 km² em 2024 e 2064 km² em 2025 — queda de 331 km² (-13.8%).
- Mato Grosso (MT): 1257 km² em 2024 e 1593 km² em 2025 — aumento de 336 km² (+26.7%).
```

Um modelo grande (da API) acertou a tabela também — **pensando** antes, com mais tokens de saída. Calcular antes serve
aos dois. **No seu projeto:** quais contas o seu painel já faz? São elas que o modelo deve ler. E diga nas instruções o
que fazer quando a resposta **não** estiver nos fatos (o da v15: *"O painel não tem esse dado…"*).

## 5. Dois motores: local ou API — o TP5 aceita os dois

| | Modelo local (o da Aula 16) | API gratuita (OpenRouter, modelos `:free`) |
|---|---|---|
| Tempo por resposta (medido) | 13–17 s, na CPU | em geral 2–5 s; às vezes bem mais (58,9 s, uma vez) |
| A conversa sai da máquina? | não | **sim** — não mande dado pessoal |
| Precisa de | o modelo baixado (~3,1 GB) | uma **chave** — e paciência com a fila |

**A chave.** Crie em openrouter.ai → *Keys*, com um **limite de gasto**. Ela vai no **ambiente** ou num arquivo `.env`
que o `.gitignore` ignora — nunca no código:

```bash
cp .env.example .env          # e cole: OPENROUTER_API_KEY=sk-or-…
git status                    # o .env NÃO pode aparecer aqui
```

> *"Never have your API key written directly in your code."* [Caelen, p211] — o livro vai além: nem num arquivo da pasta
> do projeto. O `.env` ignorado pelo Git é o meio-termo comum; a variável de ambiente, o mais seguro. Vazou? **Revogue**
> no site e crie outra — o histórico do Git guarda.

**O que o gratuito faz (passo 5):**

| Sintoma | O que é | O que fazer |
|---------|---------|-------------|
| **429** *"temporarily rate-limited upstream"* | a fila de quem não paga | esperar e tentar de novo (espera crescente), ou passar a outro modelo |
| **200** com `content: None` | o modelo **pensou** até o teto (`max_tokens`) | `max_tokens` folgado — e **conferir a resposta**, não só o status |
| uma resposta de quase 1 minuto | a fila, de novo | um limite por modelo (a v15: 25 s) e o próximo da lista |

## 6. A rota da conversa: o servidor põe as instruções

```python
class Mensagem(BaseModel):
    role: Literal["user", "assistant"]          # o cliente NÃO manda "system"
    content: str = Field(min_length=1, max_length=2000)

@router.post("/conversar", response_model=RespostaConversa)
def conversar(pedido: PedidoConversa):          # def: o modelo local bloqueia (Aula 16)
    mensagens = [mensagem_de_sistema()] + [m.model_dump() for m in pedido.mensagens]
    ...                                          # o motor escolhido; MotorIndisponivel → 503
```

A rota **não guarda nada**: quem lembra é o painel, que manda a conversa inteira. (Na Aula 18, a memória passa para o
servidor.)

## 7. Anti-padrões desta aula

| Anti-padrão | O que acontece |
|-------------|----------------|
| mandar só a pergunta nova | o modelo chuta o resto (Paraíba, Ceará) |
| esquecer a mensagem de sistema | o modelo não sabe nada dos seus dados (0 de 4) |
| deixar o **cliente** mandar o `system` | qualquer um troca as instruções do seu assistente |
| a conversa numa variável comum, no Streamlit | some a cada pergunta |
| a tabela crua para o modelo fazer contas | *"Rio Grande do Norte, 229 km²"* |
| a chave no código ou no Git | qualquer um usa a sua conta |
| conferir só o status | o 200 vazio passa — e o usuário vê um balão em branco (ou um 500) |
| esconder que a conversa vai a terceiros | quem escreve não sabe para onde vai o que escreveu |

## 8. O seu TP5 — Opção 1, até aqui

- [ ] A conversa **inteira** vai ao modelo a cada pergunta (onde está a lista?)
- [ ] Na tela, a conversa no `st.session_state`, com `st.chat_message` e `st.chat_input`
- [ ] Os **fatos** que o seu painel calcula, na mensagem de sistema — e o que dizer quando não houver o dado
- [ ] O motor (local ou API), justificado: tempo, custo, o que sai da máquina
- [ ] A chave (se houver) fora do código e do Git; o `.env.example` no repositório
- [ ] Um **teste**: quatro perguntas em sequência, com as respostas certas tiradas dos seus dados
- [ ] Charter e DSR: como os dados, a IA e o prompt se alinham ao problema; para onde vão os dados

## 9. Fontes

- CAELEN, O.; BLETE, M.-A. *Developing Apps with GPT-4 and ChatGPT*. 2. ed. O'Reilly, 2024 — cap. 2 (a lista de
  mensagens, p104–113) e cap. 3 (o app de conversa, a chave, os erros, o custo, p207–301).
- AUFFARTH, B. *Generative AI with LangChain*. Packt, 2023 — cap. 5, *Memory* (p183–190).
- Documentação do Streamlit (`st.chat_message`, `st.chat_input`, `st.session_state`) e do OpenRouter.
