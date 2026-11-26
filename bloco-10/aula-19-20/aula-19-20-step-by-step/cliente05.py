"""
O cliente do passo 5 (com `uvicorn passo05_servico:app` no ar, noutro terminal). (Não é um passo.)

Pede o resumo da MESMA notícia duas vezes, e um texto curto demais. Olhe os segundos da segunda vez.
Rodar:  python cliente05.py
"""

import time

import requests

from _dados import NOTICIAS

URL = "http://127.0.0.1:8000/resumir"
TEXTO = NOTICIAS[14]["texto"]


def pedir(rotulo: str, texto: str) -> None:
    relogio = time.perf_counter()
    r = requests.post(URL, json={"texto": texto}, timeout=180)
    segundos = time.perf_counter() - relogio
    if not r.ok:
        print(f"{rotulo}: {r.status_code} em {segundos:.2f} s · {r.json()['detail'][0]['msg'] if r.status_code == 422 else r.json()['detail']}\n")
        return
    d = r.json()
    print(f"{rotulo}: {r.status_code} em {segundos:.2f} s · do_cache: {d['do_cache']} · alarme: {d['alarme']} · cortado: {d['cortado']} · {d['modelo']}")
    print(f"   {d['resumo'][:230]}\n")


pedir("1º pedido", TEXTO)
pedir("2º pedido, o mesmo texto", TEXTO)
pedir("texto curto", "Choveu ontem.")
