"""
O agente na API — POST /agente, POST /alertas e GET /alertas. Painel ODS Brasil, v18 (Aula 20; subcompetência 5.3).

    POST /agente     uma pergunta → a resposta, o RASTRO de cada passo, a conferência e o que o agente PROPÕE
    POST /alertas    grava um alerta — quem chama é o painel, depois do clique de uma pessoa (201)
    GET  /alertas    os alertas confirmados

QUEM AGE, PRESTA CONTAS: o contrato traz como se chegou à resposta (`passos`) e como o laço terminou (`parou`). Um agente que
responde sem mostrar o caminho é uma caixa-preta com acesso aos seus dados.

O AGENTE NÃO GRAVA. Nenhuma ferramenta escreve. `propostas` só volta na resposta; POST /alertas é uma rota separada, e o agente
não a alcança: o laço só chama o que está em src/ferramentas.py. A separação é do código, não de um pedido no prompt.

Rota `def`: cada passo é uma chamada ao modelo (Aula 16). O timeout do cliente é folgado; o `limite` é daqui, não do cliente.
"""

import logging

from fastapi import APIRouter, HTTPException, status

from api.erros import erro
from api.modelos import AlertaConfirmado, PedidoAgente
from api.respostas import AlertaGravado, ListaDeAlertas, RespostaAgente
from api.rotas.analise import MOTORES
from src.agente import rodar
from src.alertas import carregar_alertas, gravar_alerta
from src.motores_conversa import MotorIndisponivel, responder_api, responder_local

router = APIRouter(tags=["agente"])
log = logging.getLogger("uvicorn.error")


def _responder(motor: str):
    if motor == "local":
        if "analise" not in MOTORES:
            raise MotorIndisponivel("O modelo local não foi carregado quando a API subiu. Use o motor da API.")
        return lambda mensagens: responder_local(mensagens, MOTORES["analise"])
    return lambda mensagens: responder_api(mensagens, aceitar_cortada=False)


@router.post(
    "/agente",
    response_model=RespostaAgente,
    responses={503: erro("O motor escolhido não pode responder agora (sem chave, ocupado ou não carregado).")},
    summary="Fazer uma pergunta ao agente",
)
def perguntar_ao_agente(pedido: PedidoAgente):
    """Responde usando ferramentas — o PRODES, as notícias da coleta, os relatos, uma calculadora —, no máximo seis passos.

    A resposta traz o **rastro**: o que o agente pediu a cada passo e o que recebeu. `parou: "limite"` quer dizer que ele não chegou a
    uma resposta. Número da resposta que não veio de nenhuma ferramenta liga o `alarme`. O que ele **propõe** não é gravado.
    """
    try:
        r = rodar(pedido.pergunta, _responder(pedido.motor))
    except MotorIndisponivel as falha:
        log.warning("Agente sem resposta (%s): %s", pedido.motor, falha)
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(falha))
    caminho = " → ".join(str(p["ferramenta"]) for p in r["passos"]) or "(nenhuma)"
    log.info("Agente (%s): %d chamadas · %.1f s · %s · parou: %s%s", pedido.motor, r["chamadas"], r["segundos"], caminho, r["parou"],
             " · ALARME" if r["alarme"] else "")
    return r


@router.post(
    "/alertas",
    response_model=AlertaGravado,
    status_code=status.HTTP_201_CREATED,
    summary="Gravar um alerta confirmado por uma pessoa",
)
def confirmar_alerta(alerta: AlertaConfirmado):
    """Grava um alerta à equipe de campo. **O agente não chama esta rota**: quem chama é o painel, depois que uma pessoa confirma."""
    return gravar_alerta(alerta.uf, alerta.motivo, alerta.origem, alerta.confirmado_por)


@router.get("/alertas", response_model=ListaDeAlertas, summary="Os alertas confirmados")
def listar_alertas():
    """Os alertas já confirmados, do mais antigo ao mais novo."""
    alertas = carregar_alertas()
    return {"linhas": len(alertas), "dados": alertas}
