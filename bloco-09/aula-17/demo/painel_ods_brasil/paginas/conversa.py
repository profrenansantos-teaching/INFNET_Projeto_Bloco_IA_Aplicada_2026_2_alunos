"""Página Conversa — perguntas sobre o desmatamento, numa conversa que LEMBRA (v15, Aula 17).

O MODELO NÃO LEMBRA; QUEM LEMBRA É A PÁGINA.
  A cada pergunta, a página manda à API a conversa INTEIRA (POST /conversar) — é assim que "E no ano
  anterior?" vira uma pergunta que o modelo entende. A conversa mora no st.session_state: a memória
  desta aba do navegador (Aulas 6 e 8).
  🐛 Tropeço real (Aula 17, passo 3): na primeira versão, a conversa era uma lista comum, criada no
  começo do script. O Streamlit roda o script INTEIRO de novo a cada interação — a lista nascia vazia a
  cada pergunta, e o assistente só via a última. Uma variável comum não sobrevive ao rerun; o
  st.session_state, sim.

Cada aba é uma sessão: duas pessoas, duas conversas — ninguém lê a do outro. Fechou a aba, a conversa
acabou (na Aula 18, ela passa a morar na API, e sobrevive).
"""

import streamlit as st

from src.cliente_api import FalhaDaAPI, api_no_ar, conversar, endereco_api
from src.conversa import fatos_desmatamento

MOTORES = {"API gratuita (OpenRouter) — em geral 2 a 5 s": "api", "Modelo local (CPU) — 13 a 17 s": "local"}

st.title("💬 Conversa com os dados")
st.caption(
    "Pergunte sobre o desmatamento na Amazônia Legal (INPE/PRODES) — e continue a conversa: o assistente "
    "lembra o que vocês já disseram. As contas são do painel; o modelo só conversa."
)

url = endereco_api()
if not api_no_ar(url):
    st.info(f"A API do painel não está no ar em `{url}` — e é ela que fala com o modelo. "
            "Suba-a à parte: `uvicorn api.main:app`, na pasta do projeto.")
    st.stop()

esquerda, direita = st.columns([3, 1])
rotulo = esquerda.radio("Quem responde", list(MOTORES), horizontal=True, key="conversa_motor")
if direita.button("🧹 Nova conversa", use_container_width=True):
    st.session_state["conversa"] = []
if MOTORES[rotulo] == "api":
    st.caption("🔒 Com a API gratuita, a conversa sai desta máquina (vai ao OpenRouter e ao provedor do modelo): "
               "não escreva dados pessoais. Com o modelo local, nada sai.")

# A memória: a conversa inteira, guardada na sessão (comum.inicializar_estado cria a lista vazia).
conversa = st.session_state["conversa"]
for fala in conversa:
    with st.chat_message(fala["role"]):
        st.markdown(fala["content"])
        if fala.get("rodape"):
            st.caption(fala["rodape"])

pergunta = st.chat_input("Pergunte sobre o desmatamento… (ex.: Qual UF mais desmatou em 2025?)")
if pergunta:
    with st.chat_message("user"):
        st.markdown(pergunta)
    conversa.append({"role": "user", "content": pergunta})
    # À API vai SÓ o que ela aceita (role e content) — o rodapé é coisa da tela.
    historico = [{"role": f["role"], "content": f["content"]} for f in conversa]
    try:
        with st.spinner("O modelo está lendo a conversa…"):
            r = conversar(url, historico, MOTORES[rotulo])
    except FalhaDaAPI as falha:
        conversa.pop()                      # a pergunta sem resposta não fica no histórico
        aviso = st.warning if falha.status == 503 else st.error
        for mensagem in falha.mensagens:
            aviso(mensagem)
        st.stop()
    rodape = (f"{r['modelo']} · {r['segundos']:.1f} s · a conversa enviada já tinha {r['tokens_entrada']} tokens"
              if r.get("tokens_entrada") else f"{r['modelo']} · {r['segundos']:.1f} s")
    with st.chat_message("assistant"):
        st.markdown(r["resposta"])
        st.caption(rodape)
    conversa.append({"role": "assistant", "content": r["resposta"], "rodape": rodape})

with st.expander("O que o assistente sabe — os fatos que o painel calculou"):
    st.text(fatos_desmatamento() or "Sem a coleta do PRODES nesta máquina.")
    st.caption("A cada pergunta, estes fatos e as instruções vão no início da conversa (a mensagem de sistema). "
               "Um modelo de linguagem erra contas; o Python, não.")
