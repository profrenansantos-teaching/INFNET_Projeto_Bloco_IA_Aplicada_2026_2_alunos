"""
A conversa GUARDADA na API — Painel ODS Brasil, v16 (Aula 18).

    POST   /conversas                   abre uma conversa e escolhe a memória → 201, com o id
    POST   /conversas/{id}/mensagens    manda SÓ a pergunta nova; a API junta o resto, responde e guarda
    GET    /conversas/{id}              a conversa inteira — o que a pessoa vê
    DELETE /conversas/{id}              apaga a conversa → 204

QUEM LEMBRA, AGORA, É A API. Na v15, o cliente mandava a conversa inteira a cada pergunta e a API esquecia tudo.
Agora o cliente guarda só o id; a conversa mora em data/conversas/ (src/memoria.py) e sobrevive à aba fechada
— e à API reiniciada.

🐛 Tropeço real (Aula 18, passo 4): a primeira versão guardava a conversa numa variável GLOBAL da API. (O exemplo
   de FastAPI do Auffarth também serve UM ConversationChain, global, sem id de conversa — e o livro não diz como
   separar as conversas de pessoas diferentes [Auffarth, p300–301].) Com duas pessoas ao mesmo tempo, a pergunta
   de uma ("E no ano anterior?") foi respondida com a conversa da outra. Uma conversa por id resolve.

O QUE A MEMÓRIA MANDA AO MODELO (notas · resumo · janela · inteira) é decidido em src/memoria.py. A rota só orquestra:
carregar → acrescentar a pergunta → (resumir, se for a hora) → perguntar ao modelo → guardar. Tudo dentro da
TRAVA da conversa: duas perguntas na mesma conversa, ao mesmo tempo, não se atropelam.

Os erros: 404 (o id não existe), 409 (a memória inteira chegou a 20 mensagens), 422 (o id nem tem o formato),
503 (o motor não pode responder — e nada é guardado: a pergunta sem resposta não entra na conversa).
"""

import logging
import time

from fastapi import APIRouter, HTTPException, Path, Response, status

from api.erros import erro
from api.modelos import PedidoNovaConversa, PerguntaNaConversa
from api.respostas import ConversaGuardada, RespostaNaConversa
from api.rotas.conversa import linhas_do_prodes, responder_com
from src import memoria
from src.conversa import mensagem_de_sistema

router = APIRouter(prefix="/conversas", tags=["conversa guardada"])
log = logging.getLogger("uvicorn.error")

IdConversa = Path(pattern=r"^[0-9a-f]{32}$", description="O id que o POST /conversas devolveu.")
NAO_EXISTE = erro("Não há conversa com esse id (nunca existiu, ou foi apagada).")


def _estados(linhas: list[dict]) -> dict[str, str]:
    """{nome: sigla} das UFs do PRODES — o que a memória de notas procura nas perguntas."""
    return {linha["estado"]: linha["uf"] for linha in linhas}


def _com_notas(conversa: dict) -> dict:
    """A conversa, como a API a mostra: na memória de notas, com o que o painel anotou."""
    if conversa["memoria"] != "notas":
        return conversa
    return {**conversa, "notas": memoria.notas(conversa["mensagens"], _estados(linhas_do_prodes()))}


def _carregar_ou_404(id_conversa: str) -> dict:
    conversa = memoria.carregar(id_conversa)
    if conversa is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND,
                            detail="Não há conversa com esse id (nunca existiu, ou foi apagada). Abra outra: POST /conversas.")
    return conversa


@router.post("", response_model=ConversaGuardada, status_code=status.HTTP_201_CREATED,
             summary="Abrir uma conversa (e escolher o que o modelo lembra)")
def abrir(pedido: PedidoNovaConversa):
    """Abre uma conversa vazia na API. Guarde o `id`: é com ele que se pergunta, lê e apaga."""
    conversa = memoria.nova_conversa(pedido.memoria)
    memoria.salvar(conversa)
    return conversa


@router.post(
    "/{id_conversa}/mensagens",
    response_model=RespostaNaConversa,
    responses={404: NAO_EXISTE,
               409: erro("A memória inteira chegou ao limite de mensagens: abra outra conversa."),
               503: erro("O motor escolhido não pode responder agora (sem chave, ocupado ou não carregado).")},
    summary="Perguntar, numa conversa guardada",
)
def perguntar(pedido: PerguntaNaConversa, id_conversa: str = IdConversa):
    """Manda **só a pergunta nova**: a API junta o que a memória da conversa escolhe, pergunta ao modelo e guarda
    a pergunta e a resposta. Se o modelo não responder (503), nada é guardado."""
    linhas = linhas_do_prodes()
    with memoria.trava(id_conversa):
        conversa = _carregar_ou_404(id_conversa)
        if conversa["memoria"] == "inteira" and len(conversa["mensagens"]) >= memoria.LIMITE_INTEIRA:
            raise HTTPException(status.HTTP_409_CONFLICT,
                                detail=f"Esta conversa chegou a {memoria.LIMITE_INTEIRA} mensagens, o limite da memória "
                                       "inteira. Abra outra conversa — ou use as memórias de notas ou de resumo, que não têm limite.")
        conversa["mensagens"].append({"role": "user", "content": pedido.pergunta})

        segundos_resumo = None
        trecho = memoria.trecho_a_resumir(conversa)
        if trecho:                                       # a hora de resumir: uma chamada a mais ao modelo
            relogio = time.perf_counter()
            resumo = responder_com(pedido.motor, memoria.pedido_de_resumo(conversa, *trecho))
            conversa["resumo"], conversa["resumido_ate"] = resumo["resposta"], trecho[1]
            segundos_resumo = round(time.perf_counter() - relogio, 1)
            log.info("Conversa %s…: resumidas as mensagens %d a %d em %.1f s", id_conversa[:8], trecho[0] + 1,
                     trecho[1], segundos_resumo)

        lidas = memoria.o_que_o_modelo_le(conversa, mensagem_de_sistema(linhas), _estados(linhas))
        resposta = responder_com(pedido.motor, lidas)
        conversa["mensagens"].append({"role": "assistant", "content": resposta["resposta"], "modelo": resposta["modelo"],
                                      "segundos": resposta["segundos"], "tokens_entrada": resposta["tokens_entrada"],
                                      "mensagens_lidas": len(lidas)})
        memoria.salvar(conversa)                         # só agora: se o modelo falhou, nada foi guardado
    return {**resposta, "mensagens_na_conversa": len(conversa["mensagens"]), "mensagens_lidas": len(lidas),
            "segundos_resumo": segundos_resumo}


@router.get("/{id_conversa}", response_model=ConversaGuardada, responses={404: NAO_EXISTE},
            summary="Ler uma conversa guardada")
def ler(id_conversa: str = IdConversa):
    """A conversa inteira, como a pessoa a vê — e o que o modelo lê no lugar das mensagens antigas: o resumo
    (memória de resumo) ou as notas do painel (memória de notas)."""
    return _com_notas(_carregar_ou_404(id_conversa))


@router.delete("/{id_conversa}", status_code=status.HTTP_204_NO_CONTENT, responses={404: NAO_EXISTE},
               summary="Apagar uma conversa")
def apagar(id_conversa: str = IdConversa):
    """Apaga a conversa do servidor — o arquivo some de data/conversas/. Quem escreveu tem o direito de apagar."""
    with memoria.trava(id_conversa):
        if not memoria.apagar(id_conversa):
            _carregar_ou_404(id_conversa)                # levanta o 404
    return Response(status_code=status.HTTP_204_NO_CONTENT)
