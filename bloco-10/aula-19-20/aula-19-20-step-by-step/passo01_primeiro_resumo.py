"""
Passo 1 · O primeiro resumo — e o prompt como especificação (Aula 19 · B3)

"Summarize this text in one sentence" [Auffarth, p126]: um resumo é uma chamada ao modelo. A pergunta não é "como resumir",
é "o que sai". Rode com os dois prompts e compare o tamanho, os tokens, os segundos — e leia.

  PROMPT = "simples"      "Resuma o texto a seguir."
  PROMPT = "instrucoes"   para quem, em quantas frases, o que manter, o que não fazer
  PENSAR = True           o modelo gratuito raciocina antes de escrever (o pensamento conta como saída)
  PENSAR = False          não raciocina. 🐛 Compare os "tokens de saída"
  MOTOR  = "local"        (em _motores.py) o modelo da máquina. 🐛 Confira o prazo: "de 80 para 80 dias"

Olhe a linha "cortada": se for True, o modelo parou no limite — com status 200 — e o texto pode acabar no meio de uma frase.

Rodar:  python passo01_primeiro_resumo.py
"""

from _dados import INSTRUCOES, NOTICIAS
from _motores import qual_motor, responder

NOTICIA = 15                  # 15: a nova regra do Pix · 6: os conflitos no campo · 14: o querosene de aviação
PROMPT = "simples"            # troque para "instrucoes"
PENSAR = True                 # troque para False

SISTEMA = {"simples": "Resuma o texto a seguir.", "instrucoes": INSTRUCOES}[PROMPT]
noticia = NOTICIAS[NOTICIA]
print(f"Motor: {qual_motor()} · prompt: {PROMPT} · pensar: {PENSAR}")
print(f"#{NOTICIA} {noticia['titulo']} ({len(noticia['texto'].split())} palavras)\n")

r = responder([{"role": "system", "content": SISTEMA}, {"role": "user", "content": noticia["texto"]}], pensar=PENSAR)

print(r["texto"])
print(f"\n{len(r['texto'].split())} palavras · {r['tokens_entrada']} tokens de entrada → {r['tokens_saida']} tokens de saída · "
      f"{r['segundos']:.1f} s · cortada: {r['cortada']} · {r['modelo']}")
