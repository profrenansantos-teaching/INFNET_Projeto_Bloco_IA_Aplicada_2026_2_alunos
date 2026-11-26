"""
Passo 2 · O banco de provas do resumo — e o número a bater (Aula 19 · B3)

"Quem escolhe, mede" (Aula 15). Antes de rodar qualquer modelo, rotulamos à mão 40 fatos de 10 notícias: o que um resumo fiel,
para a gestora, não pode perder (_dados.py). E, antes de qualquer modelo, o BASELINE: as primeiras frases da notícia. Sem
modelo, sem chave, zero segundo. Notícia põe o mais importante no começo. Esse é o número a bater.

  QUEM = "ninguem"     as primeiras frases (roda em 0 s) — anote o número
  QUEM = "modelo"      o motor de _motores.py, com o PROMPT e o PENSAR abaixo. São 10 chamadas: ~1 min na API sem
                       raciocinar; ~7 min no modelo local.

Rodar:  python passo02_banco_de_provas.py
"""

import time

from _dados import FATOS, INSTRUCOES, NOTICIAS, cobertura, primeiras_frases
from _motores import qual_motor, responder

QUEM = "ninguem"              # troque para "modelo"
PROMPT = "instrucoes"         # "simples" · "instrucoes"
PENSAR = False                # True: raciocina antes de escrever

SISTEMA = {"simples": "Resuma o texto a seguir.", "instrucoes": INSTRUCOES}[PROMPT]
print(f"Quem resume: {'as primeiras frases, sem modelo' if QUEM == 'ninguem' else f'{qual_motor()} · {PROMPT} · pensar={PENSAR}'}\n")
total, palavras, cortados, relogio = 0, 0, 0, time.perf_counter()
for numero, fatos in FATOS.items():
    texto = NOTICIAS[numero]["texto"]
    if QUEM == "ninguem":
        resumo = primeiras_frases(texto)
    else:
        r = responder([{"role": "system", "content": SISTEMA}, {"role": "user", "content": texto}], pensar=PENSAR)
        resumo = r["texto"]
        cortados += r["cortada"]
    certos, faltam = cobertura(resumo, fatos)
    total += certos
    palavras += len(resumo.split())
    print(f"#{numero:>2} {certos}/{len(fatos)} · {len(resumo.split()):>3} palavras · {NOTICIAS[numero]['titulo'][:46]:<46} "
          + (f"faltam: {'; '.join(faltam)}" if faltam else ""))
print(f"\n{total} de {sum(len(f) for f in FATOS.values())} fatos · {palavras / len(FATOS):.0f} palavras por resumo · "
      f"{(time.perf_counter() - relogio) / len(FATOS):.1f} s por notícia · {cortados} cortados")
print("⚠️ Isso diz se o fato APARECE, não se está CERTO. Quem confere o resto: o passo 3 — e uma pessoa.")
