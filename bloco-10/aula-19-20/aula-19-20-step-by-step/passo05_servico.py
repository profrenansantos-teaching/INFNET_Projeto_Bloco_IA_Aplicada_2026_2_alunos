"""
Passo 5 · O resumo vira uma rota — com contrato, cache e conferência (Aula 19 · B5)

O que a Etapa 7 ensinou, agora no resumo: POST /resumir recebe um texto validado (422) e devolve um response model que conta
o que NÃO se garante: quem escreveu, se cortou, o que o Python conferiu. E a rota é `def` (Aula 16).

Novo aqui: o CACHE. "Cache frequently used queries" [Caelen, p299]. O mesmo texto, com as mesmas instruções, é o mesmo resumo:
não se paga duas vezes. MAS o texto é de quem pediu, e pode ter dado pessoal — por isso o cache mora só na MEMÓRIA do processo.

  CACHE = True    o segundo pedido igual volta em milissegundos, com "do_cache": true
  CACHE = False   🐛 cada pedido igual é uma chamada ao modelo (e, numa conta sem créditos, um dos 50 do dia)

Rodar — terminal 1:   uvicorn passo05_servico:app       (sem --reload: com o modelo local, cada reinício o recarrega)
        terminal 2:   python cliente05.py
"""

import hashlib

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from _dados import INSTRUCOES, numeros, transicoes_suspeitas
from _motores import qual_motor, responder

CACHE = True                  # troque para False

app = FastAPI(title="Passo 5 · o resumo vira uma rota")
JA_RESUMIDOS: dict[str, dict] = {}


class PedidoResumo(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    texto: str = Field(min_length=200, max_length=20000, description="O texto a resumir, em 200 a 20.000 caracteres.")


class ResultadoResumo(BaseModel):
    resumo: str
    modelo: str = Field(description="Quem escreveu.")
    segundos: float
    cortado: bool = Field(description="O modelo parou no limite: o resumo pode estar pela metade.")
    numeros_fora: list[str] = Field(description="Números do resumo que não estão no texto.")
    transicoes_suspeitas: list[str] = Field(description='"de X para Y" que o texto não sustenta.')
    alarme: bool = Field(description="True: confira. False NÃO garante que o resumo está certo.")
    do_cache: bool = Field(description="True: nenhum modelo foi chamado.")


@app.post("/resumir", response_model=ResultadoResumo)
def resumir(pedido: PedidoResumo):
    chave = hashlib.sha256(f"{qual_motor()}\n{INSTRUCOES}\n{pedido.texto}".encode("utf-8")).hexdigest()
    if CACHE and chave in JA_RESUMIDOS:
        return {**JA_RESUMIDOS[chave], "segundos": 0.0, "do_cache": True}
    try:
        r = responder([{"role": "system", "content": INSTRUCOES}, {"role": "user", "content": pedido.texto}], pensar=False)
    except RuntimeError as falha:
        raise HTTPException(status_code=503, detail=str(falha))
    fora = sorted(numeros(r["texto"]) - numeros(pedido.texto))
    transicoes = transicoes_suspeitas(r["texto"], pedido.texto)
    resultado = {"resumo": r["texto"], "modelo": r["modelo"], "segundos": round(r["segundos"], 1), "cortado": r["cortada"],
                 "numeros_fora": fora, "transicoes_suspeitas": transicoes, "alarme": bool(fora or transicoes)}
    JA_RESUMIDOS[chave] = resultado
    return {**resultado, "do_cache": False}
