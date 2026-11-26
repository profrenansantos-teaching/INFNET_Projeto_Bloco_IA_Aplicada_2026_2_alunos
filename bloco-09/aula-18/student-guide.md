# Aula 18 — Material de apoio do aluno
### Quem lembra, escolhe o que lembrar · PB Etapa 9 · subcompetência 5.1 · **TP5, Opção 1** (fecha a memória)

> **O que você leva desta aula:** como escolher **o que** o modelo lembra de uma conversa — medindo o que cada memória
> custa e o que ela esquece — e **onde** a conversa mora: na API, uma por pessoa, em arquivo, fora do Git, apagável.
> Os passos estão em `../aula-17-18/aula-17-18-step-by-step/`; o projeto completo, na v16 (`demo/painel_ods_brasil/`).

---

## 1. Lembrar tudo custa

A memória da Aula 17 manda a conversa **inteira** a cada pergunta. Ela cresce (passo 1, dez turnos):

| | 1º turno | 10º turno |
|---|---:|---:|
| tokens de entrada (API) | 632 | 1.084 |
| tokens de entrada (local) | 639 | 1.308 |
| segundos (local) | 12,7 | 23,3 |

> *"because of the stateless nature of the API, each call will need to send messages over again, making each call more
> and more expensive"* [Caelen, p283]

Na API paga, é dinheiro; no modelo local, segundos; e todo modelo tem um teto de entrada.

## 2. A pessoa vê tudo; o modelo lê o que a memória manda

> *"The conversation shown to the user does not have to match what is sent to the LLM."* [Caelen, p284]

| Memória | O que o modelo lê | No teste de 10 turnos (API · local) | Custa | Esquece |
|---------|-------------------|--------------------------------------|-------|---------|
| **inteira** | tudo | 10/10 · 8/10 | a entrada cresce | nada (até o teto) |
| **janela** | as 4 últimas mensagens | 9/10 · 6/10 | nada a mais | o que saiu da janela |
| **resumo** | a janela + um resumo **escrito pelo modelo** | 9–10/10 · ⚠️ o local não resume | uma chamada a cada 2 trocas (+17 a 81 s) | o que o resumo não guardou |
| **notas** | a janela + os estados já perguntados, **anotados pelo Python** | 10/10 · 9/10 | nada a mais | o que não é estado |

O teste: dez perguntas, a última **voltando à primeira** (*"Voltando ao primeiro estado que eu perguntei…"*). Sem uma
pergunta assim, o teste não separa uma memória da outra.

## 3. A janela

```python
lidas = [sistema()] + conversa[-(JANELA + 1):]       # as últimas JANELA mensagens + a pergunta nova
```

É a `ConversationBufferWindowMemory` — *"only keeps the last k interactions"* [Auffarth, p185]. Barata e **esquecida**.

## 4. O resumo — e o que ele faz de errado

O que sai da janela vira um parágrafo, escrito pelo próprio modelo (a `ConversationSummaryMemory` [Auffarth, p187]).
Três coisas medidas:

- **O pedido decide o que fica.** *"Mantenha os estados e os números"* guardou os números e perdeu **o que a pessoa
  perguntou primeiro**. *"O que a pessoa perguntou e o que o assistente respondeu, NA ORDEM"* foi melhor — até o resumo
  **do resumo** perder a primeira pergunta.
- **Cada resumo é uma chamada a mais** ao modelo: +17 a 81 s em dez turnos.
- **O modelo pequeno não resume.** O Qwen2.5-1.5B, pedido para resumir, escreveu *"A capital do Pará é Belém."* — uma
  conversa que nunca aconteceu. Resumir é uma **tarefa**; teste se o seu motor sabe fazê-la antes de confiar nele.

## 5. As notas: o painel calcula — também a memória

Do que a pergunta "o primeiro estado" precisa? De saber **qual foi o primeiro estado** — e isso o Python sabe:

```python
def notas(conversa, estados):                # estados = {"Acre": "AC", "Pará": "PA", …}
    vistos = []
    for m in conversa:
        if m["role"] == "user":
            for nome in estados:             # (na v16, procura também a sigla, e respeita a ordem na frase)
                if nome in m["content"] and nome not in vistos:
                    vistos.append(nome)
    return [f"{nome} ({estados[nome]})" for nome in vistos]

# nas instruções: "Estados que a pessoa já perguntou, na ordem: Acre (AC), Mato Grosso (MT), …"
```

É a *"entity memory"* [Auffarth, p77], em Python: sem modelo, sem custo, sem inventar. **No seu projeto, as "notas"
são as entidades do seu assunto** — os produtos, as cidades, os indicadores — que o Python consegue achar numa lista
conhecida.

> 🐛 **Escreva as notas no formato dos fatos.** Só com os nomes (*"Acre, Mato Grosso"*), o modelo local acertou 6 de 10;
> com as siglas, como nos fatos (*"Acre (AC)"*), 9 de 10.

## 6. Onde a conversa mora: na API, uma por id, em arquivo

| Decisão | Errado (medido) | Certo |
|---------|-----------------|-------|
| uma conversa por pessoa | `HISTORICO = []` global — a pergunta da Ana respondida com a conversa do Bruno | `POST /conversas` → um **id**; `/conversas/{id}/mensagens` |
| id impossível de adivinhar | `1, 2, 3…` — quem tem a 7 tenta a 6 | `uuid.uuid4().hex` (32 caracteres) |
| sobreviver ao reinício | um dicionário na memória do processo → 404 depois de reiniciar | um arquivo `.json` por conversa |
| duas perguntas ao mesmo tempo | sem trava: 2 de 4 mensagens guardadas | `threading.Lock` por conversa |

```python
@router.post("/{id_conversa}/mensagens")
def perguntar(pedido: PerguntaNaConversa, id_conversa: str = Path(pattern=r"^[0-9a-f]{32}$")):
    with memoria.trava(id_conversa):
        conversa = memoria.carregar(id_conversa)            # None → 404
        conversa["mensagens"].append({"role": "user", "content": pedido.pergunta})
        lidas = memoria.o_que_o_modelo_le(conversa, mensagem_de_sistema(linhas), estados)
        resposta = responder_com(pedido.motor, lidas)       # 503 → nada é guardado
        conversa["mensagens"].append({"role": "assistant", "content": resposta["resposta"]})
        memoria.salvar(conversa)
```

No painel, guarde **só o id** — no `st.session_state` e no endereço (`st.query_params["conversa"] = id`): o F5 volta à
conversa. ⚠️ O endereço vira a chave: não o compartilhe.

## 7. Conversa é dado pessoal

- **Fora do Git:** `data/conversas/` no `.gitignore` (a regra dos relatos, Aula 12). Confira com `git status`.
- **Apagável:** `DELETE /conversas/{id}` → 204.
- **Com a API gratuita, ela também sai da máquina** (Aula 17).

## 8. Anti-padrões desta aula

| Anti-padrão | O que acontece |
|-------------|----------------|
| a memória inteira sem limite | cada resposta mais lenta e mais cara; um dia, o teto |
| a janela sem pensar no que ela esquece | a pergunta que volta ao começo erra |
| resumir com um modelo que não resume | uma conversa inventada vira memória |
| o resumo do resumo, sem conferir | o começo some |
| a conversa numa variável global | a conversa de uma pessoa na resposta da outra |
| só na memória do processo | reiniciou, sumiu |
| id sequencial · id como arquivo sem conferir | qualquer um lê a conversa do outro · 500 no lugar de 404 |
| `data/conversas/` no Git · sem apagar | texto de pessoas num repositório público, para sempre |

## 9. O seu TP5 — a Opção 1, completa

- [ ] Um teste de dez perguntas — a última voltando à primeira — e o resultado de cada memória que você tentou
- [ ] A memória escolhida, justificada: o que custa e o que esquece (a tabela do §2, com os **seus** números)
- [ ] A conversa guardada por id, fora do processo — ou, se ficou no cliente, por quê
- [ ] `data/conversas/` (ou o equivalente) fora do Git; um jeito de apagar
- [ ] O DSR: a conversa como fonte de dados — onde mora, quem lê, quem apaga
- [ ] O argumento (item 4): por que essa memória, para esse problema

## 10. Fontes

- CAELEN, O.; BLETE, M.-A. *Developing Apps with GPT-4 and ChatGPT*. 2. ed. O'Reilly, 2024 — cap. 3, *Cost Management*
  (p281–285).
- AUFFARTH, B. *Generative AI with LangChain*. Packt, 2023 — cap. 2 (p77) e cap. 5, *Memory* (p183–190); cap. 9 (p299–302).
- Documentação do Streamlit (`st.query_params`) e da biblioteca padrão (`uuid`, `threading`, `json`).
