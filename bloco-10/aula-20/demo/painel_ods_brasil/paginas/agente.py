"""Página Agente — a pergunta, a resposta e o rastro (v18, Aula 20; subcompetência 5.3).

QUEM AGE, PRESTA CONTAS. A página mostra, passo a passo, o que o agente pediu e o que recebeu; diz como o laço terminou; liga o
alarme se um número da resposta não veio de nenhuma ferramenta. E o que o agente PROPÕE fica pendente: só um clique de uma
pessoa grava o alerta (POST /alertas). O agente não tem nenhuma ferramenta que escreva.

A resposta fica no st.session_state porque o clique em "Confirmar" é um rerun (Aula 6): sem isso, ela sumiria da tela no clique — e
a página pediria ao agente tudo de novo.

No Community Cloud, a página abre com o aviso de "API fora do ar": quem fala com o modelo é a API.
"""

import streamlit as st

from src.cliente_api import FalhaDaAPI, api_no_ar, confirmar_alerta, endereco_api, listar_alertas, perguntar_ao_agente

MOTORES = {"API gratuita (OpenRouter) — ~20 s por pergunta": "api", "Modelo local (CPU) — ~1 min por pergunta, e erra muito": "local"}
EXEMPLOS = [
    "Qual UF da Amazônia Legal mais aumentou o desmatamento de 2024 para 2025?",
    "A UF que mais desmatou em 2025 aparece entre as que mais registraram conflitos no campo? Com quantos casos?",
    "Qual UF deve ser a prioridade da fiscalização, e por quê? Proponha um alerta para ela.",
]

st.title("🤖 Agente")
st.caption("Faça uma pergunta que pede mais de um passo. O agente decide quais ferramentas usar — o desmatamento (PRODES), as notícias da "
           "coleta, os relatos, uma calculadora — e mostra o caminho. As contas são do Python; o modelo só decide e escreve.")

url = endereco_api()
if not api_no_ar(url):
    st.info(f"A API do painel não está no ar em `{url}` — e é ela que fala com o modelo. Suba-a à parte: `uvicorn api.main:app`, na pasta "
            "do projeto.")
    st.stop()

rotulo = st.radio("Quem decide", list(MOTORES), horizontal=True, key="agente_motor")
if MOTORES[rotulo] == "local":
    st.warning("Medido: o modelo local acertou 4 de 12 tarefas e levou 14 minutos — repete a mesma ferramenta, inventa contas. Um agente pede "
               "um modelo maior. Use-o para ver o laço falhar.")
else:
    st.caption("🔒 A pergunta e o que as ferramentas devolvem saem desta máquina (vão ao OpenRouter e ao provedor do modelo): não escreva dados "
               "pessoais.")

esquerda, direita = st.columns([3, 2])
pergunta = esquerda.text_area("A pergunta", height=90, key="agente_pergunta", placeholder=EXEMPLOS[1])
with direita:
    st.caption("Experimente:")
    for exemplo in EXEMPLOS:
        st.caption(f"· {exemplo}")

if st.button("Perguntar", type="primary", disabled=not pergunta.strip()):
    try:
        with st.spinner("O agente está trabalhando: cada passo é uma chamada ao modelo…"):
            st.session_state["agente_resultado"] = perguntar_ao_agente(url, pergunta, MOTORES[rotulo])
            st.session_state["agente_confirmados"] = []
    except FalhaDaAPI as falha:
        aviso = st.warning if falha.status in (422, 503) else st.error
        for mensagem in falha.mensagens:
            aviso(mensagem)
        st.stop()

r = st.session_state.get("agente_resultado")
if r:
    if r["parou"] == "limite":
        st.error(f"O agente parou no limite, sem chegar a uma resposta ({r['chamadas']} chamadas). Veja o caminho abaixo.")
    else:
        st.success(r["resposta"])
    if r["alarme"]:
        st.warning("Confira: estes números da resposta não vieram de nenhuma ferramenta: " + ", ".join(r["numeros_fora"]))
    st.caption(f"{r['modelo']} · {r['chamadas']} chamadas ao modelo · {r['segundos']:.1f} s · {r['tokens_entrada']} tokens lidos, somando os passos. "
               "A falta de alarme não garante que a resposta está certa: leia o caminho.")

    st.subheader("O caminho")
    if not r["passos"]:
        st.caption("Nenhuma ferramenta: o agente respondeu direto.")
    for passo in r["passos"]:
        titulo = f"{passo['numero']}. {passo['ferramenta'] or '(não entendi o que o modelo escreveu)'}" + (f" {passo['argumentos']}" if passo["argumentos"] else "")
        with st.expander(f"{titulo} · {passo['segundos']:.1f} s", expanded=len(r["passos"]) <= 3):
            st.write(passo["observacao"])

    if r["propostas"]:
        st.subheader("O que o agente propõe — e só você pode gravar")
        for i, proposta in enumerate(r["propostas"]):
            st.info(f"**Alerta para {proposta['uf']}:** {proposta['motivo']}")
            if i in st.session_state.get("agente_confirmados", []):
                st.success("Gravado.")
            elif st.button("✅ Confirmar e gravar", key=f"confirmar_{i}"):
                try:
                    confirmar_alerta(url, proposta["uf"], proposta["motivo"], origem=r["modelo"])
                    st.session_state["agente_confirmados"].append(i)
                    st.rerun()
                except FalhaDaAPI as falha:
                    for mensagem in falha.mensagens:
                        st.warning(mensagem)

try:
    alertas = listar_alertas(url)["dados"]
except FalhaDaAPI:
    alertas = []
if alertas:
    with st.expander(f"Alertas confirmados ({len(alertas)})"):
        st.dataframe(alertas, hide_index=True)
