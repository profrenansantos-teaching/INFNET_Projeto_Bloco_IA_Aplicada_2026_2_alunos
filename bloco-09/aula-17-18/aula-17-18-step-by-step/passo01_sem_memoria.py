"""
Passo 1 · 🐛 O modelo não lembra (Aula 17 · B1)

Quatro perguntas em sequência. A 1ª se entende sozinha; a 2ª ("E no ano anterior?"), a 3ª ("Quanto ELA
caiu?") e a 4ª ("no mesmo período?") só fazem sentido com o que veio antes.

  LEMBRAR = False   cada pergunta vai SOZINHA ao modelo (com as instruções e os fatos, mas sem a conversa)
  LEMBRAR = True    cada pergunta vai com a conversa INTEIRA: as perguntas e as respostas anteriores

"the API does not store previous messages… The entire conversation must be sent each time to simulate a
chat session" [Caelen, p105]. Não há memória no modelo: a memória é o que NÓS mandamos de novo.

Rodar:  python passo01_sem_memoria.py
"""

from _dados import PERGUNTAS, confere, sistema
from _motores import qual_motor, responder

LEMBRAR = False

print(f"Motor: {qual_motor()} · LEMBRAR = {LEMBRAR}\n")
conversa = []                                   # as falas, na ordem: pergunta, resposta, pergunta, resposta…
certos = 0
for pergunta, padroes in PERGUNTAS:
    pedido = {"role": "user", "content": pergunta}
    if LEMBRAR:
        mensagens = [sistema()] + conversa + [pedido]      # tudo o que já foi dito, e a pergunta nova
    else:
        mensagens = [sistema(), pedido]                    # 🐛 só a pergunta nova
    r = responder(mensagens)
    conversa += [pedido, {"role": "assistant", "content": r["texto"]}]
    ok = confere(r["texto"], padroes)
    certos += ok
    print(f"[{'✓' if ok else '✗'}] {pergunta}\n    → {r['texto']}\n      ({len(mensagens)} mensagens · {r['segundos']:.1f} s)\n")
print(f"{certos} de {len(PERGUNTAS)} certas.")
