"""
Passo 4 · 🐛 O texto longo — de uma vez ou em partes (Aula 19 · B4)

As 15 notícias somam 10 mil palavras. "if your video is long, the transcript will be too long… This is called a map reduce"
[Caelen, p233]: resuma cada parte, depois junte os resumos [Auffarth, p130]. Mas "Start with simpler approaches and move to
map-reduce if needed" [Auffarth, p132] — então MEÇA as duas.

  ESTRATEGIA = "direto"   tudo numa chamada só
  ESTRATEGIA = "partes"   uma chamada por notícia + uma para juntar (com QUANTAS = 15: 16 chamadas — ~2 min na API)
  PENSAR = True           🐛 com "direto", olhe: vazio? cortado? quais assuntos entraram?
  PENSAR = False          não raciocina
  JUNTA  = "modelo"       a etapa final é uma chamada a mais
  JUNTA  = "python"       o Python monta os resumos em ordem. 🐛 No modelo local, "modelo" degenera em repetição

No modelo local, QUANTAS = 3 para não esperar: a notícia inteira leva ~1 min. As 15 de uma vez, medido: 6 minutos.

Rodar:  python passo04_texto_longo.py
"""

import time

from _dados import INSTRUCOES, NOTICIAS, numeros, sem_acento
from _motores import TENTATIVAS, qual_motor, responder

ESTRATEGIA = "direto"         # troque para "partes"
PENSAR = True                 # troque para False
JUNTA = "modelo"              # "modelo" · "python" (só em "partes")
QUANTAS = 15                  # quantas notícias entram

JUNTAR = ("Você escreve o boletim de uma gestora pública. A seguir, notícias da semana. Escreva o boletim em português: uma "
          "frase para cada assunto, em até dez frases. Use SÓ o que está no texto. Copie os números exatamente como aparecem.")
# Uma pista de cada assunto: um boletim "cita" a notícia se traz a pista. Conta presença, não correção.
PISTAS = {1: ["frente fria", "sul do nordeste"], 2: ["ressaca", "alerta rio"], 3: ["ciclone"], 4: ["umidade", "agosto termina"], 5: ["163"], 6: ["841"],
          7: ["200 mil"], 8: ["7,5 mil", "7.500"], 9: ["parda"], 10: ["volunt"], 11: ["0,2"], 12: ["1,3"], 13: ["133,8"], 14: ["13,9"], 15: ["80 dias"]}
escolhidas = dict(list(NOTICIAS.items())[:QUANTAS])
print(f"Motor: {qual_motor()} · {ESTRATEGIA} · pensar={PENSAR} · {QUANTAS} notícias · "
      f"{sum(len(n['texto'].split()) for n in escolhidas.values())} palavras\n")
relogio, chamadas, entrada, saida = time.perf_counter(), 0, 0, 0


def chamar(sistema: str, texto: str) -> dict:
    global chamadas, entrada, saida
    r = responder([{"role": "system", "content": sistema}, {"role": "user", "content": texto}], pensar=PENSAR)
    chamadas += 1
    entrada += r["tokens_entrada"] or 0
    saida += r["tokens_saida"] or 0
    return r


if ESTRATEGIA == "direto":
    tudo = "\n\n".join(f"Notícia {i}: {n['titulo']}\n{n['texto']}" for i, n in escolhidas.items())
    r = chamar(JUNTAR, tudo)
    boletim, cortada = r["texto"], r["cortada"]
else:
    resumos = []
    for i, n in escolhidas.items():
        r = chamar(INSTRUCOES, n["texto"])
        resumos.append(f"- {n['titulo']}: {r['texto']}")
        print(f"   #{i:>2} {r['segundos']:>5.1f} s · {r['tokens_entrada']} → {r['tokens_saida']} tokens · {n['titulo'][:50]}", flush=True)
    if JUNTA == "modelo":
        r = chamar(JUNTAR, "\n".join(resumos))
        boletim, cortada = r["texto"], r["cortada"]
    else:
        boletim, cortada = "\n".join(resumos), False

print(f"\n{boletim}\n")
citadas = [i for i in escolhidas if any(p in sem_acento(boletim) for p in PISTAS[i])]
faltam = [i for i in escolhidas if i not in citadas]
fonte = " ".join(n["texto"] for n in escolhidas.values())
print(f"{chamadas} chamadas · {time.perf_counter() - relogio:.0f} s · {entrada} tokens de entrada · {saida} de saída · cortado: {cortada}")
print(f"respostas vazias antes desta: {TENTATIVAS['vazias']} · 429: {TENTATIVAS['429']}")
print(f"assuntos citados: {len(citadas)} de {len(escolhidas)}" + (f" · faltam: {faltam}" if faltam else ""))
print(f"números fora do texto: {sorted(numeros(boletim) - numeros(fonte)) or 'nenhum'}")
