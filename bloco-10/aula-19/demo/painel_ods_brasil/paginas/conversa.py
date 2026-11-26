"""Página Conversa — a conversa que a API guarda (v16, Aula 18; criada na v15, Aula 17).

DA v15 PARA A v16: QUEM LEMBRA, AGORA, É A API.
  Na v15, a página guardava a conversa inteira no st.session_state e a mandava toda, a cada pergunta: fechou a
  aba (ou apertou F5), a conversa acabou. Agora a página guarda SÓ o id da conversa — no st.session_state e no
  endereço da página (?conversa=…). A conversa mora na API (POST /conversas): volta com o F5, com a aba
  reaberta pelo mesmo endereço, e com a API reiniciada.
  ⚠️ O endereço vira uma chave: quem tiver o link, lê a conversa. O id é impossível de adivinhar — não o
  compartilhe. E quem escreveu pode apagar (🗑️ → DELETE /conversas/{id}).

O QUE O MODELO LÊ é decidido pela MEMÓRIA da conversa, escolhida quando ela é aberta: inteira, janela ou resumo
(src/memoria.py). A pessoa vê tudo; o rodapé de cada resposta diz quanto o modelo leu.
"""

import streamlit as st

from src.cliente_api import (FalhaDaAPI, abrir_conversa, apagar_conversa, api_no_ar, endereco_api, ler_conversa,
                             perguntar)
from src.conversa import fatos_desmatamento

MOTORES = {"API gratuita (OpenRouter) — em geral 2 a 5 s": "api", "Modelo local (CPU) — 13 a 17 s": "local"}
MEMORIAS = {
    "Notas — as 4 últimas mensagens + os estados que você já perguntou, anotados pelo painel": "notas",
    "Resumo — as 4 últimas + um resumo escrito pelo modelo (uma chamada a mais; só com a API)": "resumo",
    "Janela — só as 4 últimas mensagens (o resto, ele esquece)": "janela",
    "Inteira — tudo (a entrada cresce a cada pergunta; até 20 mensagens)": "inteira",
}

st.title("💬 Conversa com os dados")
st.caption(
    "Pergunte sobre o desmatamento na Amazônia Legal (INPE/PRODES) — e continue a conversa: ela fica guardada na "
    "API. As contas são do painel; o modelo só conversa."
)

url = endereco_api()
if not api_no_ar(url):
    st.info(f"A API do painel não está no ar em `{url}` — e é ela que guarda a conversa e fala com o modelo. "
            "Suba-a à parte: `uvicorn api.main:app`, na pasta do projeto.")
    st.stop()


def esquecer_conversa() -> None:
    st.session_state["conversa_id"] = None
    if "conversa" in st.query_params:
        del st.query_params["conversa"]


# ---------------------------------------------------------------- 1. o id: da sessão ou do endereço
id_conversa = st.session_state.get("conversa_id") or st.query_params.get("conversa")
conversa = None
if id_conversa:
    try:
        conversa = ler_conversa(url, id_conversa)
    except FalhaDaAPI as falha:
        if falha.status not in (404, 422):
            for mensagem in falha.mensagens:
                st.error(mensagem)
            st.stop()
        st.info("A conversa deste endereço não existe mais (foi apagada?). A próxima pergunta abre outra.")
if conversa:
    st.session_state["conversa_id"] = conversa["id"]
    st.query_params["conversa"] = conversa["id"]          # o F5 e o link voltam a ela
else:
    esquecer_conversa()

esquerda, meio, direita = st.columns([3, 1, 1])
rotulo_motor = esquerda.radio("Quem responde", list(MOTORES), horizontal=True, key="conversa_motor")
if meio.button("🧹 Nova conversa", use_container_width=True):
    esquecer_conversa()
    st.rerun()
if direita.button("🗑️ Apagar esta", use_container_width=True, disabled=conversa is None,
                  help="Apaga a conversa do servidor (DELETE /conversas/{id})."):
    try:
        apagar_conversa(url, conversa["id"])
    except FalhaDaAPI as falha:
        st.warning(" ".join(falha.mensagens))
    esquecer_conversa()
    st.rerun()

rotulo_memoria = st.radio("O que o modelo lembra", list(MEMORIAS), key="conversa_memoria",
                          disabled=conversa is not None,
                          help="Escolhida quando a conversa é aberta. Para trocar, comece uma nova conversa.")
if conversa:
    st.caption(f"Esta conversa: memória **{conversa['memoria']}** · {len(conversa['mensagens'])} mensagens guardadas "
               "na API · o endereço desta página leva de volta a ela — e é a chave: não o compartilhe.")
memoria_em_uso = conversa["memoria"] if conversa else MEMORIAS[rotulo_memoria]
if memoria_em_uso == "resumo" and MOTORES[rotulo_motor] == "local":
    st.warning("O modelo local não resume: medido, ele inventou uma conversa sobre capitais no lugar do resumo. "
               "Com a memória de resumo, use a API — ou a memória de notas.")
if MOTORES[rotulo_motor] == "api":
    st.caption("🔒 Com a API gratuita, a conversa sai desta máquina (vai ao OpenRouter e ao provedor do modelo): "
               "não escreva dados pessoais. Com o modelo local, nada sai.")

# ---------------------------------------------------------------- 2. a conversa, como a PESSOA a vê
for posicao, fala in enumerate((conversa or {}).get("mensagens", [])):
    with st.chat_message(fala["role"]):
        st.markdown(fala["content"])
        if fala["role"] == "assistant" and fala.get("modelo"):
            # posicao = quantas mensagens a conversa tinha quando esta resposta foi escrita
            st.caption(f"{fala['modelo']} · {fala['segundos']:.1f} s · o modelo leu {fala['mensagens_lidas'] - 1} das "
                       f"{posicao} mensagens da conversa (+ as instruções): {fala['tokens_entrada']} tokens")

pergunta = st.chat_input("Pergunte sobre o desmatamento… (ex.: Qual UF mais desmatou em 2025?)")
if pergunta:
    with st.chat_message("user"):
        st.markdown(pergunta)
    try:
        if conversa is None:                              # a primeira pergunta abre a conversa na API
            conversa = abrir_conversa(url, MEMORIAS[rotulo_memoria])
            st.session_state["conversa_id"] = conversa["id"]
            st.query_params["conversa"] = conversa["id"]
        with st.spinner("O modelo está lendo o que a memória guardou…"):
            perguntar(url, conversa["id"], pergunta, MOTORES[rotulo_motor])
    except FalhaDaAPI as falha:                           # 409 (a memória inteira encheu), 503 (o motor): avisos
        aviso = st.warning if falha.status in (409, 503) else st.error
        for mensagem in falha.mensagens:
            aviso(mensagem)
        st.stop()
    st.rerun()                                            # redesenha a partir da API: a conversa é a que ela guardou

if conversa and conversa["memoria"] == "resumo" and conversa["resumo"]:
    with st.expander("O resumo que o modelo lê no lugar das mensagens antigas"):
        st.write(conversa["resumo"])
if conversa and conversa.get("notas"):
    with st.expander("O que o painel anotou para o modelo ler"):
        st.write("Estados que você já perguntou, na ordem: " + ", ".join(conversa["notas"]) + ".")
        st.caption("Anotado pelo Python, sem chamar o modelo — o painel calcula, também a memória.")
with st.expander("O que o assistente sabe — os fatos que o painel calculou"):
    st.text(fatos_desmatamento() or "Sem a coleta do PRODES nesta máquina.")
    st.caption("A cada pergunta, estes fatos e as instruções vão no início do que o modelo lê (a mensagem de "
               "sistema). Um modelo de linguagem erra contas; o Python, não.")
