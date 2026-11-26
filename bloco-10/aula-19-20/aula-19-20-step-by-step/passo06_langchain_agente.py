"""
Passo 6 (opcional) · O mesmo agente, com LangChain — o LangChain de hoje (Aula 20 · em casa)

O plano de ensino aceita dois caminhos: "LangChain/HuggingFace/Streamlit ou OpenAI/FastAPI/Streamlit". O projeto do curso segue o segundo, com o
laço à mão — porque, à mão, dá para VER o laço. Quem preferir LangChain, comece por aqui. Só com o motor da API.

🐛 O QUE OS LIVROS ENSINAM E HOJE NÃO EXISTE (verificado com langchain 1.4.9, 06/11/2026):
   from langchain.agents import initialize_agent, load_tools, AgentType     # [Auffarth, p139–140]  ImportError
   from langchain.agents import create_react_agent, AgentExecutor           # [Caelen, p426–427]    ImportError
O que uma IA copiloto vai sugerir é, muitas vezes, o que está nesses livros. Cheque a versão antes de acreditar.

O QUE EXISTE: create_agent. Medido nas mesmas 12 tarefas: 12 de 12, 27 chamadas — o que o laço à mão fez, em menos linhas, com um
laço que você não vê. E o @tool lê a descrição da DOCSTRING: a ferramenta continua sendo o prompt.

Antes (só para este passo; o projeto não depende disto):
    pip install langchain langchain-openai

Rodar:  python passo06_langchain_agente.py
"""

import time

from langchain.agents import create_agent
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI

import _ferramentas as F
from _laco import TAREFAS, acertou
from _motores import MODELOS_GRATUITOS, URL_OPENROUTER, chave

QUANTAS = 3                   # quantas tarefas entram (12: todas)

if not chave():
    raise SystemExit("Este passo usa o motor da API: ponha a chave OPENROUTER_API_KEY no ambiente ou num .env.")


@tool
def ranking(ano: int) -> str:
    """As UFs da Amazônia Legal, da maior à menor taxa de desmatamento naquele ano (PRODES, 1988 a 2025)."""
    return F.ranking(ano)


@tool
def variacao(uf: str, ano_inicial: int, ano_final: int) -> str:
    """Quanto a taxa de uma UF mudou entre dois anos."""
    return F.variacao(uf, ano_inicial, ano_final)


@tool
def maiores_variacoes(ano: int) -> str:
    """A variação de cada UF em relação ao ano anterior, da maior alta à maior queda."""
    return F.maiores_variacoes(ano)


@tool
def buscar_noticias(termo: str) -> str:
    """Procura nas 15 notícias coletadas: clima, meio ambiente, metas de restauração, conflitos no campo e direitos humanos (dados da CPT, por estado), economia, Petrobras. Use uma ou duas palavras."""
    return F.buscar_v2(termo)


@tool
def relatos(uf: str = "", categoria: str = "") -> str:
    """Relatos enviados ao painel. Categorias: queimada, desmatamento, enchente, seca, lixo. Filtros opcionais."""
    return F.relatos(uf, categoria)


@tool
def calcular(a: float, operacao: str, b: float) -> str:
    """Uma conta: operacao é +, -, * ou /."""
    return F.calcular(a, operacao, b)


modelo = ChatOpenAI(model=MODELOS_GRATUITOS[0], base_url=URL_OPENROUTER.removesuffix("/chat/completions"), api_key=chave(), temperature=0,
                    max_tokens=1500, timeout=60)
agente = create_agent(modelo, tools=[ranking, variacao, maiores_variacoes, buscar_noticias, relatos, calcular],
                      system_prompt="Você é o agente do Painel ODS Brasil. Use as ferramentas. Use SÓ números que vieram delas; contas, com calcular. "
                                    "Se não trouxerem o dado, diga que o painel não tem esse dado. Responda em português, em até três frases.")

certos, chamadas = 0, 0
for numero, (pergunta, padroes) in enumerate(TAREFAS[:QUANTAS], start=1):
    relogio = time.perf_counter()
    r = agente.invoke({"messages": [{"role": "user", "content": pergunta}]}, config={"recursion_limit": 14})   # o limite: o mesmo cuidado
    mensagens = r["messages"]
    final = mensagens[-1].content if isinstance(mensagens[-1].content, str) else str(mensagens[-1].content)
    usadas = [c["name"] for m in mensagens if m.type == "ai" for c in (m.tool_calls or [])]
    n = sum(1 for m in mensagens if m.type == "ai")
    ok = acertou(final, padroes)
    certos += ok
    chamadas += n
    print(f"[{'✓' if ok else '✗'}] {numero} {n} chamadas · {time.perf_counter() - relogio:.1f} s · {usadas}\n      {pergunta}\n      → {final[:190]}\n", flush=True)
print(f"{certos} de {QUANTAS} · {chamadas} chamadas")
