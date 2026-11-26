"""
O cliente do passo 5 — duas pessoas conversando com a mesma API. (Não é um passo: é quem testa o passo 5.)

  python cliente05.py duas        Ana pergunta sobre o Acre; Bruno, sobre o Amazonas — intercalados.
                                  Os dois perguntam, em seguida, "E no ano anterior?". Quem recebe o quê?
  python cliente05.py nova        abre UMA conversa, faz uma pergunta e imprime o id
  python cliente05.py ler <id>    lê a conversa — rode depois de reiniciar a API (Ctrl+C e uvicorn de novo)
"""

import sys

import requests

URL = "http://127.0.0.1:8000"


def abrir() -> str:
    return requests.post(f"{URL}/conversas", timeout=10).json()["id"]


def perguntar(id_conversa: str, pergunta: str) -> dict:
    r = requests.post(f"{URL}/conversas/{id_conversa}/mensagens", json={"pergunta": pergunta}, timeout=120)
    r.raise_for_status()
    return r.json()


modo = sys.argv[1] if len(sys.argv) > 1 else "duas"
if modo == "duas":
    ana, bruno = abrir(), abrir()
    for quem, id_conversa, pergunta in [("Ana", ana, "Quanto o Acre desmatou em 2025?"),
                                        ("Bruno", bruno, "Quanto o Amazonas desmatou em 2025?"),
                                        ("Ana", ana, "E no ano anterior?"),
                                        ("Bruno", bruno, "E no ano anterior?")]:
        r = perguntar(id_conversa, pergunta)
        n = r["mensagens_lidas"]
        print(f"{quem:<5} ({id_conversa[:6]}…): {pergunta}\n      → {r['resposta'][:110]}  "
              f"[o modelo leu {n} mensage{'m' if n == 1 else 'ns'} da conversa]")
elif modo == "nova":
    id_conversa = abrir()
    print(perguntar(id_conversa, "Quanto o Acre desmatou em 2025?")["resposta"])
    print(f"\nO id: {id_conversa}\nAgora: Ctrl+C na API, suba de novo, e rode  python cliente05.py ler {id_conversa}")
elif modo == "ler":
    r = requests.get(f"{URL}/conversas/{sys.argv[2]}", timeout=10)
    print(r.status_code, r.json())
