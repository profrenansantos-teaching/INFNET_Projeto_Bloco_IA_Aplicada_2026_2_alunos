"""
Passo 2 · 🐛 A janela — barata, e esquecida (Aula 18 · B3)

A saída mais simples para o custo do passo 1: mandar só as ÚLTIMAS mensagens. É a ConversationBufferWindowMemory
do LangChain — "only keeps the last k interactions, where k is the window size specified" [Auffarth, p185].

  JANELA = 4    as 4 últimas mensagens (2 trocas) + a pergunta nova
  JANELA = 8    as 8 últimas (4 trocas)

A pessoa continua vendo a conversa toda; o modelo, não: "The conversation shown to the user does not have to
match what is sent to the LLM." [Caelen, p284]

🐛 Olhe a 10ª pergunta: "Voltando ao primeiro estado que eu perguntei…". O primeiro estado saiu da janela.

Rodar:  python passo02_janela.py
"""

from _dados import DIALOGO_LONGO, confere, sistema
from _motores import qual_motor, responder

JANELA = 4

print(f"Motor: {qual_motor()} · memória: janela de {JANELA} mensagens\n")
conversa, certos = [], 0
for turno, (pergunta, padroes) in enumerate(DIALOGO_LONGO, start=1):
    conversa.append({"role": "user", "content": pergunta})
    lidas = [sistema()] + conversa[-(JANELA + 1):]          # a pessoa vê tudo; o modelo lê isto
    r = responder(lidas)
    conversa.append({"role": "assistant", "content": r["texto"]})
    ok = confere(r["texto"], padroes)
    certos += ok
    print(f"[{'✓' if ok else '✗'}] {turno:>2}. leu {len(lidas) - 1:>2} das {len(conversa) - 1:>2} mensagens · "
          f"{r['tokens_entrada']} tokens · {pergunta}\n      → {r['texto'][:110]}")
print(f"\n{certos} de {len(DIALOGO_LONGO)} certas. A entrada não cresce — e o que saiu da janela, o modelo não sabe.")
