"""
Passo 4 · 🐛 O agente foge do combinado — as proteções do laço (Aula 20 · B4)

Sem modelo nenhum, sem rede: um ROTEIRO faz o papel do modelo, como o FakeListLLM do livro [Auffarth, p95]. Tudo o que está no roteiro
aconteceu de verdade com o modelo local (Qwen2.5-1.5B), nas 12 tarefas: 8 JSON inválidos, 5 argumentos errados, a mesma
ferramenta pedida seis vezes seguidas.

  PROTEGER = False   o laço nu do passo 2. Cai no primeiro desvio: JSONDecodeError. Quem vê é o usuário
  PROTEGER = True    o laço do demo: o erro volta ao modelo como observação; a repetição é avisada; e existe um LIMITE

Rodar:  python passo04_quebras.py
"""

import json

from _ferramentas import FERRAMENTAS_V2
from _laco import rodar

PROTEGER = False              # troque para True

ROTEIRO = [
    'Claro! Vou procurar o ranking de 2025 para você.',                                        # prosa, em vez de JSON
    '{"ferramenta": "consultar_banco", "argumentos": {"sql": "SELECT * FROM desmatamento"}}',  # a ferramenta não existe
    '{"ferramenta": "ranking", "argumentos": {"ano": 2025, "uf": "PI"}}',                      # o argumento não existe
    '{"ferramenta": "ranking", "argumentos": {"ano": 2025}}',                                  # finalmente!
    '{"ferramenta": "ranking", "argumentos": {"ano": 2025}}',                                  # 🐛 e de novo…
    '{"ferramenta": "ranking", "argumentos": {"ano": 2025}}',                                  # 🐛 …e de novo
]


def modelo_de_roteiro(_mensagens: list[dict]) -> dict:
    return {"texto": ROTEIRO.pop(0) if ROTEIRO else '{"ferramenta": "ranking", "argumentos": {"ano": 2025}}', "segundos": 0.0}


PERGUNTA = "Qual foi a taxa de desmatamento do Piauí em 2025?"
print(f"Pergunta: {PERGUNTA}\nPROTEGER = {PROTEGER}\n")
if PROTEGER:
    r = rodar(PERGUNTA, modelo_de_roteiro, FERRAMENTAS_V2)
    print(f"\nparou: {r['parou']} · {r['chamadas']} chamadas · o programa continuou de pé; o usuário recebe um aviso, e o rastro mostra o que houve.")
else:
    while True:                       # o laço nu, sem limite e sem try — como quase todo exemplo da internet
        acao = json.loads(modelo_de_roteiro([])["texto"])
        print(FERRAMENTAS_V2[acao["ferramenta"]][0](**acao["argumentos"]))
