"""
Passo 3 · 🐛 O resumo — o modelo resume o que saiu da janela (Aula 18 · B4)

A janela esquece. O resumo tenta não esquecer: o que sai da janela vira um parágrafo, escrito pelo PRÓPRIO
modelo, que vai junto com as instruções. É a ConversationSummaryMemory do LangChain — "generates a summary of the
conversation as it progresses" [Auffarth, p187] — e a sugestão do Caelen: "summarize the history of the
conversation every five messages" [p284].

  RESUMIDOR = RESUMIDOR_1   "resuma… mantendo os estados e os números"
  RESUMIDOR = RESUMIDOR_2   "escreva o que a pessoa perguntou e o que o assistente respondeu, NA ORDEM…"

Três coisas para olhar, a cada "⟳ resumo":
  1. o CUSTO: cada resumo é uma chamada a mais ao modelo (os segundos aparecem);
  2. o CONTEÚDO: o que o resumo guardou — e o que perdeu (a 10ª pergunta volta ao 1º estado);
  3. o MOTOR: rode também com o modelo local (MOTOR = "local" em _motores.py). 🐛

Rodar:  python passo03_resumo.py
"""

from _dados import DIALOGO_LONGO, confere, sistema
from _motores import qual_motor, responder

RESUMIDOR_1 = ("Você resume conversas. Resuma a conversa abaixo em no máximo três frases, em português, mantendo os "
               "estados (UFs) e os números citados, na ordem em que apareceram.")
RESUMIDOR_2 = ("Você resume conversas. Escreva, em português e em no máximo três frases, o que a pessoa perguntou e o "
               "que o assistente respondeu, NA ORDEM em que aconteceu, mantendo os estados (UFs) e os números.")
RESUMIDOR = RESUMIDOR_2
JANELA = 4              # as últimas mensagens que o modelo lê, como no passo 2
PASSO = 4               # resume quando 4 mensagens já saíram da janela

print(f"Motor: {qual_motor()} · memória: janela de {JANELA} + resumo · "
      f"resumidor {'1' if RESUMIDOR == RESUMIDOR_1 else '2'}\n")
conversa, resumo, resumido_ate, certos, segundos_resumindo = [], "", 0, 0, 0.0
for turno, (pergunta, padroes) in enumerate(DIALOGO_LONGO, start=1):
    conversa.append({"role": "user", "content": pergunta})
    fim = len(conversa) - 1 - JANELA                         # o que já saiu da janela (a pergunta nova fica)
    if fim - resumido_ate >= PASSO:                          # a hora de resumir: UMA CHAMADA A MAIS
        trecho = "\n".join(f"{m['role']}: {m['content']}" for m in conversa[resumido_ate:fim])
        if resumo:
            trecho = f"Resumo anterior: {resumo}\n\n{trecho}"
        r = responder([{"role": "system", "content": RESUMIDOR}, {"role": "user", "content": trecho}])
        resumo, resumido_ate = r["texto"], fim
        segundos_resumindo += r["segundos"]
        print(f"   ⟳ resumo ({r['segundos']:.1f} s): {resumo[:220]}")
    instrucoes = sistema()
    if resumo:
        instrucoes = {"role": "system", "content": f"{instrucoes['content']}\nResumo da conversa até aqui: {resumo}"}
    r = responder([instrucoes] + conversa[resumido_ate:])
    conversa.append({"role": "assistant", "content": r["texto"]})
    ok = confere(r["texto"], padroes)
    certos += ok
    print(f"[{'✓' if ok else '✗'}] {turno:>2}. {r['tokens_entrada']} tokens · {pergunta}\n      → {r['texto'][:110]}")
print(f"\n{certos} de {len(DIALOGO_LONGO)} certas · {segundos_resumindo:.1f} s a mais, só resumindo.")
