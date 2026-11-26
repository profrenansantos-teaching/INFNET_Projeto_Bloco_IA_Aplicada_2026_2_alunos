"""
A memória da conversa, NO SERVIDOR — e o que o modelo lê dela. Painel ODS Brasil, v16 (Aula 18).

Na v15, quem lembrava era o painel (o st.session_state): fechou a aba, a conversa acabou — e cada pergunta
mandava a conversa INTEIRA, cada vez maior. Na v16, a conversa mora na API, com um número (o id), e o servidor
ESCOLHE o que o modelo lê. Quatro memórias [Caelen, p283–284; Auffarth, p77 e p184–189]:

  inteira   tudo, como na v15 — a entrada cresce a cada turno; até 20 mensagens (depois, 409: comece outra)
  janela    só as 4 últimas mensagens (2 trocas) e a pergunta — a entrada não cresce; o que saiu da janela, o
            modelo não sabe mais
  resumo    a janela + um RESUMO do que saiu dela, escrito pelo próprio modelo — uma chamada a mais a cada 2 trocas
  notas     a janela + o que o PAINEL anota: os estados que a pessoa já perguntou, na ordem — sem chamar o modelo

"The conversation shown to the user does not have to match what is sent to the LLM." [Caelen, p284] — a pessoa
vê a conversa toda (GET /conversas/{id}); o modelo lê o que a memória escolhida manda.

MEDIDO (Aula 18, o diálogo de 10 turnos — a 10ª pergunta volta ao 1º estado perguntado):
                motor da API                                 motor local (Qwen2.5-1.5B)
  inteira       10/10 · 632 → 1.095 tokens                   8/10 · 639 → 1.308 tokens · 13,4 → 24,3 s
  janela         9/10 · ~740 tokens (esqueceu o 1º estado)   6/10
  resumo     9 ou 10/10 · ~930 tokens no 10º · +17 a 81 s     não resume (abaixo)
  notas         10/10 · ~750–780 tokens, sem chamada extra    9/10 · 659–861 tokens
  🐛 Tropeço real 1: com o primeiro prompt do resumidor ("mantenha os estados e os números"), o resumo guardou os
     números — e perdeu O QUE A PESSOA PERGUNTOU PRIMEIRO; a 10ª pergunta foi respondida sobre Rondônia. O prompt
     de agora pede as perguntas e as respostas, NA ORDEM.
  🐛 Tropeço real 2: o modelo LOCAL não resume. Pedido para resumir, inventou uma conversa sobre capitais ("A
     capital do Pará é Belém") — e a 10ª resposta saiu sobre o Maranhão; com o pedido reescrito, copiou a
     conversa inteira, em mais de 30 s, sem encurtar nada. Resumir é uma TAREFA — e o modelo pequeno não a faz.
  Daí as NOTAS: o painel calcula — também a memória. É a ideia da "entity memory" do LangChain [Auffarth, p77],
  feita em Python: sem modelo, sem custo, sem inventar.

ONDE MORA: um arquivo JSON por conversa em data/conversas/ — que o Git ignora, como os relatos (Aula 12): é texto
livre de pessoas. O id é um uuid4 (32 caracteres hexadecimais): impossível de adivinhar — e conferido antes de
virar nome de arquivo (um id como "../../api/main" não pode sair da pasta).

Python puro: sem FastAPI, sem Streamlit, sem modelo. Quem chama o modelo é a rota (api/rotas/conversas.py).
"""

import json
import re
import threading
import uuid
from datetime import datetime, timezone
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
PASTA = BASE / "data" / "conversas"

MEMORIAS = ("notas", "resumo", "janela", "inteira")
LIMITE_INTEIRA = 20      # mensagens; depois, a memória inteira recusa (409) — "implement a guardrail" [Caelen, p283]
JANELA = 4               # as últimas mensagens que o modelo lê (2 trocas), além da pergunta nova
PASSO_RESUMO = 4         # resume quando 4 mensagens já saíram da janela (o livro: "every five messages", p284)

RESUMIDOR = (
    "Você resume conversas. Escreva, em português e em no máximo três frases, o que a pessoa perguntou e o que o "
    "assistente respondeu, NA ORDEM em que aconteceu, mantendo os estados (UFs) e os números."
)

_ID_VALIDO = re.compile(r"^[0-9a-f]{32}$")
_TRAVAS: dict[str, threading.Lock] = {}
_TRAVA_DAS_TRAVAS = threading.Lock()


# ---------------------------------------------------------------- guardar
def nova_conversa(memoria: str) -> dict:
    """Uma conversa vazia, com um id que ninguém adivinha."""
    return {"id": uuid.uuid4().hex, "memoria": memoria,
            "criada_em": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "mensagens": [], "resumo": "", "resumido_ate": 0}


def _arquivo(id_conversa: str) -> Path | None:
    return PASTA / f"{id_conversa}.json" if _ID_VALIDO.match(id_conversa) else None


def salvar(conversa: dict) -> None:
    PASTA.mkdir(parents=True, exist_ok=True)
    _arquivo(conversa["id"]).write_text(json.dumps(conversa, ensure_ascii=False, indent=1), encoding="utf-8")


def carregar(id_conversa: str) -> dict | None:
    """A conversa guardada — ou None, se o id não existe (ou nem tem o formato de um id)."""
    arquivo = _arquivo(id_conversa)
    if arquivo is None or not arquivo.exists():
        return None
    return json.loads(arquivo.read_text(encoding="utf-8"))


def apagar(id_conversa: str) -> bool:
    arquivo = _arquivo(id_conversa)
    if arquivo is None or not arquivo.exists():
        return False
    arquivo.unlink()
    return True


def trava(id_conversa: str) -> threading.Lock:
    """Uma trava POR CONVERSA: duas perguntas na mesma conversa esperam uma pela outra (senão, uma resposta
    apagaria a outra no arquivo); conversas diferentes não se esperam — o modelo leva segundos."""
    with _TRAVA_DAS_TRAVAS:
        return _TRAVAS.setdefault(id_conversa, threading.Lock())


# ---------------------------------------------------------------- o que o modelo lê
def notas(mensagens: list[dict], estados: dict[str, str]) -> list[str]:
    """O que o PAINEL anota, sem modelo: os estados que a pessoa citou nas perguntas, na ordem em que apareceram.
    `estados` é {nome: sigla} — os do PRODES. Acha o nome ("Rondônia") ou a sigla como palavra ("RO")."""
    vistos = []
    for m in mensagens:
        if m["role"] != "user":
            continue
        achados = [(m["content"].find(nome), nome) for nome in estados if nome in m["content"]]
        achados += [(m["content"].find(sigla), nome) for nome, sigla in estados.items()
                    if re.search(rf"\b{sigla}\b", m["content"])]
        for _, nome in sorted(achados):
            if nome not in vistos:
                vistos.append(nome)
    return [f"{nome} ({estados[nome]})" for nome in vistos]


def _so_o_que_o_modelo_aceita(mensagens: list[dict]) -> list[dict]:
    """As mensagens guardadas têm mais campos (o modelo, os segundos…); ao modelo vão só role e content."""
    return [{"role": m["role"], "content": m["content"]} for m in mensagens]


def _com_acrescimo(sistema: dict, texto: str) -> dict:
    return {"role": "system", "content": f"{sistema['content']}\n{texto}"} if texto else sistema


def o_que_o_modelo_le(conversa: dict, sistema: dict, estados: dict[str, str]) -> list[dict]:
    """A lista que vai ao modelo, segundo a memória da conversa. A última mensagem é a pergunta nova."""
    mensagens = conversa["mensagens"]
    memoria = conversa["memoria"]
    if memoria == "inteira":
        return [sistema] + _so_o_que_o_modelo_aceita(mensagens)
    janela = _so_o_que_o_modelo_aceita(mensagens[-(JANELA + 1):])
    if memoria == "janela":
        return [sistema] + janela
    if memoria == "notas":
        anotados = notas(mensagens, estados)
        texto = f"Estados que a pessoa já perguntou, na ordem: {', '.join(anotados)}." if anotados else ""
        return [_com_acrescimo(sistema, texto)] + janela
    # resumo: o que saiu da janela vira um parágrafo na mensagem de sistema
    texto = f"Resumo da conversa até aqui: {conversa['resumo']}" if conversa["resumo"] else ""
    return [_com_acrescimo(sistema, texto)] + _so_o_que_o_modelo_aceita(mensagens[conversa["resumido_ate"]:])


def trecho_a_resumir(conversa: dict) -> tuple[int, int] | None:
    """Na memória de resumo: (de, até) — as mensagens que saíram da janela e ainda não foram resumidas; ou None."""
    if conversa["memoria"] != "resumo":
        return None
    fim = len(conversa["mensagens"]) - 1 - JANELA          # -1: a pergunta nova fica de fora
    if fim - conversa["resumido_ate"] < PASSO_RESUMO:
        return None
    return conversa["resumido_ate"], fim


def pedido_de_resumo(conversa: dict, de: int, ate: int) -> list[dict]:
    """O que vai ao modelo para ele resumir: o resumo anterior (se houver) e as mensagens que saem da janela."""
    texto = "\n".join(f"{m['role']}: {m['content']}" for m in conversa["mensagens"][de:ate])
    if conversa["resumo"]:
        texto = f"Resumo anterior: {conversa['resumo']}\n\n{texto}"
    return [{"role": "system", "content": RESUMIDOR}, {"role": "user", "content": texto}]


if __name__ == "__main__":
    estados = {"Acre": "AC", "Pará": "PA", "Mato Grosso": "MT", "Rondônia": "RO"}
    c = nova_conversa("notas")
    for p, r in [("Quanto o Acre desmatou em 2025?", "324 km²."), ("Qual UF mais desmatou?", "O Pará."),
                 ("E o MT?", "Aumentou."), ("E Rondônia?", "229 km².")]:
        c["mensagens"] += [{"role": "user", "content": p}, {"role": "assistant", "content": r}]
    c["mensagens"].append({"role": "user", "content": "Voltando ao primeiro estado que eu perguntei?"})
    lidas = o_que_o_modelo_le(c, {"role": "system", "content": "(instruções e fatos)"}, estados)
    print(f"A pessoa vê {len(c['mensagens'])} mensagens; o modelo lê {len(lidas)}:")
    for m in lidas:
        print(f"  {m['role']:<9} {m['content']}")
