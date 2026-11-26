"""
Passo 1 · O preço de lembrar tudo (Aula 18 · B3)

A memória da Aula 17: a conversa INTEIRA vai ao modelo a cada pergunta. Funciona — e a entrada cresce a cada
turno. Este passo conversa dez turnos e mede cada um: quantas mensagens, quantos tokens, quantos segundos.

"because of the stateless nature of the API, each call will need to send messages over again, making each call
more and more expensive" [Caelen, p283]. Na API paga, tokens são dinheiro; no modelo local, são SEGUNDOS — e o
modelo tem um teto de entrada (a janela de contexto).

Rodar:  python passo01_custo.py
"""

from _dados import DIALOGO_LONGO, confere, sistema
from _motores import qual_motor, responder

print(f"Motor: {qual_motor()} · memória: a conversa inteira\n")
conversa, linhas, certos = [], [], 0
for turno, (pergunta, padroes) in enumerate(DIALOGO_LONGO, start=1):
    conversa.append({"role": "user", "content": pergunta})
    r = responder([sistema()] + conversa)
    conversa.append({"role": "assistant", "content": r["texto"]})
    ok = confere(r["texto"], padroes)
    certos += ok
    linhas.append((turno, len(conversa), r["tokens_entrada"], r["segundos"]))
    print(f"[{'✓' if ok else '✗'}] {turno:>2}. {pergunta}\n      → {r['texto'][:110]}")

print("\nturno │ mensagens na conversa │ tokens de entrada │ segundos")
for turno, n, tokens, segundos in linhas:
    print(f"{turno:>5} │ {n - 1:>21} │ {tokens:>17} │ {segundos:>8.1f}")

por_turno = (linhas[-1][2] - linhas[0][2]) / (len(linhas) - 1)
print(f"\n{certos} de {len(DIALOGO_LONGO)} certas · a entrada cresceu ~{por_turno:.0f} tokens por turno.")
projecao = f"{linhas[0][2] + por_turno * 49:,.0f}".replace(",", ".")
print(f"Projeção (conta, não medida): no 50º turno, ~{projecao} tokens — a cada pergunta.")
