"""
Passo 2 · A lista de mensagens — os papéis, e o preço de lembrar (Aula 17 · B2)

Com memória, cada chamada leva a LISTA inteira. Cada mensagem tem um papel [Caelen, p104–112]:
  system      quem o assistente é e o que ele sabe (as instruções e os fatos) — a pessoa não vê
  user        o que a pessoa perguntou
  assistant   o que o modelo respondeu antes — volta para ele como parte da conversa

Este passo imprime a lista que vai ao modelo a cada turno, e o tamanho dela em tokens. Ela só cresce.

  COM_SISTEMA = True    a primeira mensagem traz as instruções e os fatos
  COM_SISTEMA = False   🐛 sem ela: o modelo responde com o que "acha" que sabe

Rodar:  python passo02_mensagens.py
"""

from _dados import PERGUNTAS, confere, sistema
from _motores import qual_motor, responder

COM_SISTEMA = True

print(f"Motor: {qual_motor()} · COM_SISTEMA = {COM_SISTEMA}")
mensagens = [sistema()] if COM_SISTEMA else []
custo = []
for turno, (pergunta, padroes) in enumerate(PERGUNTAS, start=1):
    mensagens.append({"role": "user", "content": pergunta})
    print(f"\n── turno {turno}: vão ao modelo {len(mensagens)} mensagens")
    for m in mensagens:
        print(f"   {m['role']:<9} │ {m['content'][:70].replace(chr(10), ' ')}{'…' if len(m['content']) > 70 else ''}")
    r = responder(mensagens)
    print(f"   → [{'✓' if confere(r['texto'], padroes) else '✗'}] {r['texto']}")
    mensagens.append({"role": "assistant", "content": r["texto"]})
    custo.append((turno, len(mensagens) - 1, r["tokens_entrada"], r["segundos"]))

print("\nturno │ mensagens enviadas │ tokens de entrada │ segundos")
for turno, n, tokens, segundos in custo:
    print(f"{turno:>5} │ {n:>18} │ {tokens:>17} │ {segundos:>8.1f}")
