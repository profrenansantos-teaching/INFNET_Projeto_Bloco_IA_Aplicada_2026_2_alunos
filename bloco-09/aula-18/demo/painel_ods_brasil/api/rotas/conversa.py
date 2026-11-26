"""
A conversa com os dados — POST /conversar. Painel ODS Brasil, v15 (Aula 17); v16: responder_com() é
usada também pela conversa guardada (api/rotas/conversas.py).

    POST /conversar     recebe a conversa INTEIRA e devolve a próxima resposta do assistente

A ROTA NÃO GUARDA NADA. Como a API de chat da OpenAI, ela recebe o histórico a cada pedido e esquece tudo
depois de responder: "the API does not store previous messages… The entire conversation must be sent each
time to simulate a chat session" [Caelen, p105]. Quem lembra é o cliente — no painel, o st.session_state
(paginas/conversa.py). (Na Aula 18, a memória passa a morar AQUI, no servidor.)

O que a rota acrescenta à conversa: a mensagem de SISTEMA — as instruções e os fatos que o painel calculou
(src/conversa.py). O cliente não a manda, nem pode trocá-la.

Os dois motores (src/motores_conversa.py), escolhidos pelo campo `motor`:
  api   — um modelo gratuito do OpenRouter (em geral 2–5 s por resposta, medido); precisa da chave OPENROUTER_API_KEY
  local — o Qwen2.5-1.5B que a API já carrega para o /processar_texto (13–17 s, medido)
A rota é `def`, não `async def`: o modelo local bloqueia enquanto pensa, e a chamada à API espera a rede
(Aula 16).
"""

import logging

from fastapi import APIRouter, HTTPException, status

from api.erros import erro
from api.modelos import PedidoConversa
from api.respostas import FatosConversa, RespostaConversa
from api.rotas.analise import MOTORES
from src.conversa import fatos_desmatamento, mensagem_de_sistema
from src.desmatamento import carregar_desmatamento
from src.motores_conversa import MotorIndisponivel, responder_api, responder_local

router = APIRouter(tags=["conversa"])
log = logging.getLogger("uvicorn.error")


@router.post(
    "/conversar",
    response_model=RespostaConversa,
    responses={503: erro("O motor escolhido não pode responder agora (sem chave, ocupado ou não carregado).")},
    summary="Conversar sobre os dados do desmatamento",
)
def conversar(pedido: PedidoConversa):
    """Responde à última mensagem da conversa, sobre o desmatamento na Amazônia Legal (INPE/PRODES).

    Mande a conversa **inteira** — esta rota não guarda nada entre um pedido e outro (para a API guardar, use
    `POST /conversas`, v16). O assistente usa só os fatos que o painel calculou (os dois últimos anos da série).
    """
    mensagens = [mensagem_de_sistema(linhas_do_prodes())] + [m.model_dump() for m in pedido.mensagens]
    return responder_com(pedido.motor, mensagens)   # o response_model deixa passar só os campos de RespostaConversa


def linhas_do_prodes() -> list[dict]:
    """Os dados de que a conversa precisa — ou 503 (a coleta não está nesta máquina)."""
    linhas = carregar_desmatamento()
    if not linhas:
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE,
                            detail="A conversa precisa dos dados do PRODES, que não foram coletados nesta máquina. "
                                   "Rode a coleta: python -m src.coleta_dinamica.")
    return linhas


def responder_com(motor: str, mensagens: list[dict]) -> dict:
    """Pergunta ao motor escolhido. MotorIndisponivel → 503. Usada pelas duas rotas: /conversar (v15) e
    /conversas/{id}/mensagens (v16) — e pelo resumo da memória (v16)."""
    try:
        if motor == "local":
            if "analise" not in MOTORES:
                raise MotorIndisponivel("O modelo local não foi carregado quando a API subiu. Use o motor da API.")
            resposta = responder_local(mensagens, MOTORES["analise"])
        else:
            resposta = responder_api(mensagens)
    except MotorIndisponivel as falha:
        log.warning("Conversa sem resposta (%s): %s", motor, falha)
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(falha))
    # No terminal da API, o custo de cada resposta — e o que falhou antes dela (o cliente não vê).
    if resposta.get("falhas"):
        log.warning("Conversa: antes de responder, %s", "; ".join(resposta["falhas"]))
    log.info("Conversa (%s): %d mensagens · %s tokens de entrada · %s em %.1f s", motor, len(mensagens),
             resposta["tokens_entrada"], resposta["modelo"], resposta["segundos"])
    return resposta


@router.get("/conversar/fatos", response_model=FatosConversa, summary="O que o assistente sabe")
def fatos():
    """Os fatos que o painel calculou e que vão, junto com as instruções, no início de toda conversa."""
    return {"fatos": fatos_desmatamento()}
