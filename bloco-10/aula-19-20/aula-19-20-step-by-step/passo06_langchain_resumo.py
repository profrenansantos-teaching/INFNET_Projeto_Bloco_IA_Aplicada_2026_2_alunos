"""
Passo 6 (opcional) · O mesmo resumo, com LangChain — o LangChain de hoje (Aula 19 · em casa)

O plano de ensino aceita dois caminhos: "LangChain/HuggingFace/Streamlit ou OpenAI/FastAPI/Streamlit". O projeto do curso segue
o segundo, com a API no formato da OpenAI. Quem preferir LangChain, comece por aqui. Só com o motor da API.

🐛 O QUE O LIVRO ENSINA E HOJE NÃO EXISTE (verificado com langchain 1.4.9, 06/11/2026):
   from langchain.chains.summarize import load_summarize_chain   # [Auffarth, p131]  ModuleNotFoundError
   from langchain import OpenAI, PromptTemplate                  # [Auffarth, p128]  não existe mais
   from langchain.callbacks import get_openai_callback           # [Auffarth, p133]  ModuleNotFoundError
   pipeline("summarization")                                     # Transformers 5:   KeyError — a tarefa foi removida
O que uma IA copiloto vai sugerir é, muitas vezes, o que está nesses livros. Cheque a versão antes de acreditar.

O QUE CONTINUA: a composição `prompt | modelo | saída` (LCEL), que o próprio livro recomenda [Auffarth, p128, p192]. Em partes:
`.batch()` resume as notícias; uma cadeia a mais junta os resumos. É o que o passo 4 fez à mão.

Antes (só para este passo; o projeto não depende disto):
    pip install langchain langchain-openai

Rodar:  python passo06_langchain_resumo.py
"""

import time

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

from _dados import INSTRUCOES, NOTICIAS
from _motores import MODELOS_GRATUITOS, URL_OPENROUTER, chave

QUANTAS = 3                   # quantas notícias entram (uma chamada por notícia + uma para juntar)

if not chave():
    raise SystemExit("Este passo usa o motor da API: ponha a chave OPENROUTER_API_KEY no ambiente ou num .env.")

modelo = ChatOpenAI(model=MODELOS_GRATUITOS[0], base_url=URL_OPENROUTER.removesuffix("/chat/completions"), api_key=chave(),
                    temperature=0, max_tokens=1500, timeout=60, extra_body={"reasoning": {"enabled": False}})

resumir = ChatPromptTemplate.from_messages([("system", INSTRUCOES), ("user", "{texto}")]) | modelo | StrOutputParser()
juntar = (ChatPromptTemplate.from_messages([("system", "Junte os resumos num boletim de até cinco frases, em português. Copie os "
                                                       "números exatamente como aparecem."), ("user", "{resumos}")])
          | modelo | StrOutputParser())

escolhidas = list(NOTICIAS.values())[:QUANTAS]
relogio = time.perf_counter()
resumos = resumir.batch([{"texto": n["texto"]} for n in escolhidas], config={"max_concurrency": 2})
for noticia, resumo in zip(escolhidas, resumos):
    print(f"- {noticia['titulo']}\n  {resumo}\n")
boletim = juntar.invoke({"resumos": "\n".join(resumos)})
print(f"BOLETIM\n{boletim}\n\n{QUANTAS + 1} chamadas · {time.perf_counter() - relogio:.1f} s")
print("A mesma lógica do passo 4, em menos linhas — e com uma dependência a mais, que muda de versão em versão.")
