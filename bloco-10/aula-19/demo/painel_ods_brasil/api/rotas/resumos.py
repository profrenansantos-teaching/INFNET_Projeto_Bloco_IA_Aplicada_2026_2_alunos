"""
O resumo — POST /resumir e GET /resumos. Painel ODS Brasil, v17 (Aula 19; subcompetência 5.2).

    POST /resumir     um texto seu → o resumo + o que o Python conferiu nele
    GET  /resumos     os resumos das notícias da coleta, que o lote gravou (python -m src.resumir_noticias)

AS DUAS ROTAS TÊM UM CONTRATO QUE CONTA O QUE NÃO SE GARANTE: `alarme`, `numeros_fora`, `transicoes_suspeitas`, `cortado`,
`modelo`. Quem lê a resposta sabe quem escreveu e o que foi conferido — e que `alarme: false` não quer dizer "certo": o
conferidor não vê um número certo no lugar errado (src/resumo.py).

O CACHE MORA NA MEMÓRIA, DE PROPÓSITO. O mesmo texto com o mesmo motor não vai ao modelo duas vezes ("Cache frequently
used queries" [Caelen, p299]): medido, de ~5 s para 0,0 s. Mas o texto é de quem pediu, e pode ter dado pessoal — por
isso não vai para arquivo (a regra de relatos e conversas). A API reiniciou, o cache acabou. Sem problema: é só cache.

Rota `def`, não `async def`: o modelo local bloqueia enquanto pensa, e a chamada à API espera a rede (Aula 16).
"""

import logging

from fastapi import APIRouter, HTTPException, status

from api.erros import erro
from api.modelos import PedidoResumo
from api.respostas import ResultadoResumo, ResumosDaColeta
from api.rotas.analise import MOTORES
from src.motores_conversa import MotorIndisponivel, responder_api, responder_local
from src.noticias import metadados
from src.resumo import carregar_resumos, chave_do_resumo, primeiras_frases, resumir
from src.resumir_noticias import LIDE_DO_LOCAL, TOKENS_DO_LOCAL

router = APIRouter(tags=["resumos"])
log = logging.getLogger("uvicorn.error")

JA_RESUMIDOS: dict[str, dict] = {}                     # o cache: chave do texto → o resultado. Só na memória (ver acima)
LIMITE_DO_CACHE = 200


def _resumir_com(motor: str, texto: str) -> dict:
    """Pergunta ao motor escolhido. MotorIndisponivel → 503 (o padrão da Aula 14)."""
    try:
        if motor == "local":
            if "analise" not in MOTORES:
                raise MotorIndisponivel("O modelo local não foi carregado quando a API subiu. Use o motor da API.")
            return resumir(primeiras_frases(texto, LIDE_DO_LOCAL),
                           lambda m: responder_local(m, MOTORES["analise"], max_novos=TOKENS_DO_LOCAL))
        return resumir(texto, lambda m: responder_api(m, pensar=False, aceitar_cortada=False))
    except MotorIndisponivel as falha:
        log.warning("Resumo sem resposta (%s): %s", motor, falha)
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(falha))


@router.post(
    "/resumir",
    response_model=ResultadoResumo,
    responses={503: erro("O motor escolhido não pode responder agora (sem chave, ocupado ou não carregado).")},
    summary="Resumir um texto — e conferir o resumo",
)
def resumir_texto(pedido: PedidoResumo):
    """Devolve um resumo de até três frases, escrito por um modelo de linguagem, e o que o Python conseguiu conferir.

    `alarme: true` pede que uma pessoa confira. `alarme: false` **não garante** que o resumo está certo. Com o motor
    `local`, o modelo lê só o começo do texto (150 palavras).
    """
    entrada = primeiras_frases(pedido.texto, LIDE_DO_LOCAL) if pedido.motor == "local" else pedido.texto
    chave = chave_do_resumo(entrada, pedido.motor)
    if chave in JA_RESUMIDOS:
        return {**JA_RESUMIDOS[chave], "do_cache": True, "segundos": 0.0}
    resultado = _resumir_com(pedido.motor, pedido.texto)
    log.info("Resumo (%s): %d → %d palavras · %s tokens de entrada · %s em %.1f s%s", pedido.motor,
             resultado["palavras_fonte"], resultado["palavras_resumo"], resultado["tokens_entrada"], resultado["modelo"],
             resultado["segundos"], " · ALARME" if resultado["alarme"] else "")
    if len(JA_RESUMIDOS) >= LIMITE_DO_CACHE:           # um limite simples: memória não é infinita
        JA_RESUMIDOS.clear()
    JA_RESUMIDOS[chave] = resultado
    return {**resultado, "do_cache": False}


@router.get(
    "/resumos",
    response_model=ResumosDaColeta,
    responses={503: erro("O lote ainda não rodou nesta máquina.")},
    summary="Os resumos das notícias da coleta",
)
def resumos_da_coleta():
    """O que o lote gravou. Esta rota não chama modelo nenhum: só lê `data/processed/resumos.json`."""
    gravados = carregar_resumos()
    if not gravados:
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE,
                            detail="Os resumos ainda não foram gerados nesta máquina. Rode o lote: "
                                   "python -m src.resumir_noticias.")
    meta = metadados()
    return {
        "gerado_em": gravados["gerado_em"],
        "motor": gravados["motor"],
        "aviso": "Resumos escritos por um modelo de linguagem, conferidos só no que o Python consegue conferir. "
                 "Em caso de dúvida, leia a notícia.",
        "fonte": meta.get("site", "Agência Brasil"),
        "licenca": meta.get("licenca", "Creative Commons Atribuição 3.0 Brasil"),
        "linhas": len(gravados["materias"]),
        "boletim": gravados.get("boletim_modelo") or gravados["boletim_python"],
        "dados": gravados["materias"],
    }
