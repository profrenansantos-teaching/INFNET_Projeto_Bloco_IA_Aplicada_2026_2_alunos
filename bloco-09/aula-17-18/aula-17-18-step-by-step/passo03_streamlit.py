"""
Passo 3 · 🐛 A conversa na tela — e onde ela mora (Aula 17 · B3)

Um chat em Streamlit: st.chat_message desenha cada fala; st.chat_input recebe a pergunta.

  USAR_SESSION_STATE = False   a conversa é uma LISTA COMUM, criada no começo do script
  USAR_SESSION_STATE = True    a conversa mora no st.session_state

🐛 Com a lista comum, pergunte duas vezes. O Streamlit roda o script INTEIRO de novo a cada interação
   (Aula 6): a lista nasce vazia a cada pergunta — a tela perde a conversa, e o modelo só recebe a
   última pergunta. O rodapé de cada resposta diz quantas mensagens foram ao modelo.
O st.session_state sobrevive ao rerun: é a memória desta aba do navegador (Aulas 6 e 8).

Rodar:  streamlit run passo03_streamlit.py
"""

import streamlit as st

from _dados import sistema
from _motores import qual_motor, responder

USAR_SESSION_STATE = False

st.title("Passo 3 — a conversa na tela")
st.caption(f"Motor: {qual_motor()} · USAR_SESSION_STATE = {USAR_SESSION_STATE}")

if USAR_SESSION_STATE:
    if "conversa" not in st.session_state:
        st.session_state["conversa"] = []
    conversa = st.session_state["conversa"]
else:
    conversa = []                                # 🐛 nasce vazia a CADA rerun

for fala in conversa:                            # redesenha o que já foi dito
    with st.chat_message(fala["role"]):
        st.markdown(fala["content"])

pergunta = st.chat_input("Pergunte sobre o desmatamento (ex.: Qual UF mais desmatou em 2025?)")
if pergunta:
    with st.chat_message("user"):
        st.markdown(pergunta)
    conversa.append({"role": "user", "content": pergunta})
    with st.spinner("O modelo está lendo a conversa…"):
        r = responder([sistema()] + conversa)
    with st.chat_message("assistant"):
        st.markdown(r["texto"])
        st.caption(f"foram ao modelo {len(conversa) + 1} mensagens (com a de sistema) · {r['segundos']:.1f} s")
    conversa.append({"role": "assistant", "content": r["texto"]})
