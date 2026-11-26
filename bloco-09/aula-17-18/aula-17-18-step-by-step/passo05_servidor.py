"""
Passo 5 · 🐛 A memória no servidor — de quem é esta conversa? (Aula 18 · B5)

Até aqui, quem lembrava era o cliente. Agora a API guarda a conversa: o cliente manda SÓ a pergunta nova.

  GLOBAL = True      🐛 a conversa mora numa variável GLOBAL da API — UMA lista, para todo mundo
  GLOBAL = False     uma conversa por id: POST /conversas devolve o id; cada pessoa, a sua

  PERSISTIR = False  as conversas moram na MEMÓRIA do processo: reiniciou a API, sumiram
  PERSISTIR = True   um arquivo JSON por conversa, na pasta conversas_passo05/

(O exemplo de FastAPI do Auffarth serve UM ConversationChain, global, sem id de conversa — e o livro não diz como
separar as conversas de pessoas diferentes [Auffarth, p300–301].)

Rodar:  uvicorn passo05_servidor:app                      (terminal 1)
        python cliente05.py duas                          (terminal 2: duas pessoas, ao mesmo tempo)
        python cliente05.py nova  →  Ctrl+C e suba a API de novo  →  python cliente05.py ler <id>
"""

import json
import uuid
from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from _dados import sistema
from _motores import responder

GLOBAL = True
PERSISTIR = False

PASTA = Path(__file__).resolve().parent / "conversas_passo05"
HISTORICO = []                      # 🐛 com GLOBAL = True: a conversa de TODOS
CONVERSAS = {}                      # com GLOBAL = False e PERSISTIR = False: na memória do processo

app = FastAPI(title=f"Passo 5 — GLOBAL = {GLOBAL} · PERSISTIR = {PERSISTIR}")


class Pergunta(BaseModel):
    pergunta: str = Field(min_length=1, max_length=2000)


def ler(id_conversa: str) -> list[dict]:
    if GLOBAL:
        return HISTORICO
    if PERSISTIR:
        arquivo = PASTA / f"{id_conversa}.json"
        if not arquivo.exists():
            raise HTTPException(404, detail="Não há conversa com esse id.")
        return json.loads(arquivo.read_text(encoding="utf-8"))
    if id_conversa not in CONVERSAS:
        raise HTTPException(404, detail="Não há conversa com esse id.")
    return CONVERSAS[id_conversa]


def guardar(id_conversa: str, conversa: list[dict]) -> None:
    if GLOBAL:
        return                      # a lista global já foi alterada
    if PERSISTIR:
        PASTA.mkdir(exist_ok=True)
        (PASTA / f"{id_conversa}.json").write_text(json.dumps(conversa, ensure_ascii=False), encoding="utf-8")
    else:
        CONVERSAS[id_conversa] = conversa


@app.post("/conversas", status_code=201)
def abrir():
    id_conversa = uuid.uuid4().hex
    guardar(id_conversa, [])
    return {"id": id_conversa}


@app.post("/conversas/{id_conversa}/mensagens")
def perguntar(id_conversa: str, pedido: Pergunta):
    conversa = ler(id_conversa)
    conversa.append({"role": "user", "content": pedido.pergunta})
    r = responder([sistema()] + conversa)
    conversa.append({"role": "assistant", "content": r["texto"]})
    guardar(id_conversa, conversa)
    return {"resposta": r["texto"], "mensagens_lidas": len(conversa) - 1}


@app.get("/conversas/{id_conversa}")
def mostrar(id_conversa: str):
    return {"id": id_conversa, "mensagens": ler(id_conversa)}
