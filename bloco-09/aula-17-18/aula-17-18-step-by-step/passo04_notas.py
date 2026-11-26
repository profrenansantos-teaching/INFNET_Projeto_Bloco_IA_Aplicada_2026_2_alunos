"""
Passo 4 · O painel calcula — também a memória (Aula 18 · B4)

O resumo custa uma chamada, perde coisas — e o modelo pequeno nem resume (passo 3). Mas o que a 10ª pergunta
precisa não é um parágrafo: é saber QUAL foi o primeiro estado perguntado. Isso o Python sabe, sem modelo:
basta procurar os nomes (ou as siglas) das UFs nas perguntas, na ordem.

  NOTAS = False   a janela do passo 2, sozinha
  NOTAS = True    a janela + uma linha nas instruções: "Estados que a pessoa já perguntou, na ordem: …"

É a ideia da "entity memory" do LangChain — guardar as ENTIDADES da conversa [Auffarth, p77] —, feita em Python:
sem chamada a mais, sem custo, sem inventar. A Aula 17 disse "o painel calcula; o modelo conversa". Vale aqui.

Rodar:  python passo04_notas.py
"""

import re

from _dados import DIALOGO_LONGO, confere, estados, sistema
from _motores import qual_motor, responder

NOTAS = True
JANELA = 4


def notas(conversa: list[dict]) -> list[str]:
    """Os estados que a pessoa citou nas perguntas, na ordem — pelo nome ("Rondônia") ou pela sigla ("RO")."""
    vistos = []
    for m in conversa:
        if m["role"] != "user":
            continue
        achados = [(m["content"].find(nome), nome) for nome in estados() if nome in m["content"]]
        achados += [(m["content"].find(sigla), nome) for nome, sigla in estados().items()
                    if re.search(rf"\b{sigla}\b", m["content"])]
        for _, nome in sorted(achados):
            if nome not in vistos:
                vistos.append(nome)
    return [f"{nome} ({estados()[nome]})" for nome in vistos]     # "Acre (AC)" — o formato da v16


print(f"Motor: {qual_motor()} · memória: janela de {JANELA}{' + notas' if NOTAS else ''}\n")
conversa, certos = [], 0
for turno, (pergunta, padroes) in enumerate(DIALOGO_LONGO, start=1):
    conversa.append({"role": "user", "content": pergunta})
    instrucoes = sistema()
    if NOTAS and notas(conversa):
        linha = "Estados que a pessoa já perguntou, na ordem: " + ", ".join(notas(conversa)) + "."
        instrucoes = {"role": "system", "content": f"{instrucoes['content']}\n{linha}"}
    r = responder([instrucoes] + conversa[-(JANELA + 1):])
    conversa.append({"role": "assistant", "content": r["texto"]})
    ok = confere(r["texto"], padroes)
    certos += ok
    print(f"[{'✓' if ok else '✗'}] {turno:>2}. {r['tokens_entrada']} tokens · {r['segundos']:.1f} s · {pergunta}\n"
          f"      → {r['texto'][:110]}")
print(f"\n{certos} de {len(DIALOGO_LONGO)} certas" + (f" · as notas no fim: {', '.join(notas(conversa))}" if NOTAS else ""))
