"""
Passo 3 · 🐛 A ferramenta é o prompt (Aula 20 · B4)

"Providing the right tools and effectively describing them is critical" [Auffarth, p75]. O mesmo modelo, as mesmas 12 tarefas, as
mesmas instruções. Só mudam as ferramentas:

  VERSAO = 1   a busca devolve FRASES com as palavras EXATAS; a descrição diz só "frases das notícias".
               🐛 Três erros: "não há ferramenta para conflitos"; relatos no lugar de notícias; "restauração" não acha "restaurar"
  VERSAO = 2   a busca devolve PARÁGRAFOS, pela RAIZ; a descrição diz o que há nas notícias

Antes de trocar de modelo, ou de pôr mais instruções, leia o que o agente pediu e o que recebeu. É para isso que serve o rastro.

Rodar:  python passo03_a_ferramenta_e_o_prompt.py     (~27 chamadas: ~3 min na API)
"""

import time

from _ferramentas import FERRAMENTAS_V1, FERRAMENTAS_V2
from _laco import TAREFAS, acertou, rodar
from _motores import qual_motor, responder

VERSAO = 1                    # troque para 2

FERRAMENTAS = {1: FERRAMENTAS_V1, 2: FERRAMENTAS_V2}[VERSAO]
print(f"Motor: {qual_motor()} · ferramentas: versão {VERSAO}\n")
certos, chamadas, relogio = 0, 0, time.perf_counter()
for numero, (pergunta, padroes) in enumerate(TAREFAS, start=1):
    print(f"#{numero} {pergunta}", flush=True)
    r = rodar(pergunta, responder, FERRAMENTAS)
    ok = acertou(r["resposta"], padroes)
    certos += ok
    chamadas += r["chamadas"]
    print(f"   [{'✓' if ok else '✗'}] {r['chamadas']} chamadas\n", flush=True)
print(f"Versão {VERSAO}: {certos} de {len(TAREFAS)} · {chamadas} chamadas · {time.perf_counter() - relogio:.0f} s")
