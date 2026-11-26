"""Página Resumos — as notícias, resumidas e conferidas (v17, Aula 19; subcompetência 5.2).

ELA SÓ LÊ UM ARQUIVO: data/processed/resumos.json, que o lote grava à parte (python -m src.resumir_noticias). Por isso funciona
no Community Cloud, onde não há API nem modelo — a regra da coleta (Aula 7). A parte "Resumir um texto seu" é a única que
precisa da API, e avisa se ela não está no ar.

QUEM RESUME, RESPONDE PELO QUE ESCREVEU. Para cada resumo, a página diz quem o escreveu, mostra o alarme do conferidor e
abre, número por número, a frase da notícia de onde ele veio — para uma PESSOA conferir o que o Python não consegue ver: o
número certo no lugar errado. E o link da notícia fica ao lado: resumo não substitui fonte.
"""

import streamlit as st

from comum import obter_resumos
from src.cliente_api import FalhaDaAPI, api_no_ar, endereco_api, resumir_texto
from src.resumo import carregar_materias, de_onde_veio, primeiras_frases

MOTORES = {"API gratuita (OpenRouter) — ~5 s": "api", "Modelo local (CPU) — ~20 s, lê só o começo": "local"}

st.title("📝 Resumos das notícias")
st.caption("Quinze notícias da Agência Brasil (CC BY 3.0 BR), coletadas pelo painel e resumidas por um modelo de linguagem, "
           "para quem tem um minuto. As contas e a conferência são do Python; a escrita, do modelo.")

gravados = obter_resumos()
if not gravados:
    st.info("Os resumos ainda não foram gerados nesta máquina. Rode o lote, à parte: `python -m src.resumir_noticias`.")
else:
    resumos = gravados["materias"]
    modelos = sorted({r["modelo"] for r in resumos})
    alarmes = sum(r["alarme"] for r in resumos)
    esquerda, meio, direita = st.columns(3)
    esquerda.metric("Notícias", len(resumos))
    meio.metric("Palavras: das notícias → dos resumos",
                f"{sum(r['palavras_fonte'] for r in resumos):,} → {sum(r['palavras_resumo'] for r in resumos):,}".replace(",", "."))
    direita.metric("Com alarme do conferidor", alarmes)
    st.caption(f"Gerados em {gravados['gerado_em']} · quem escreveu: {', '.join(modelos)} · {gravados['chamadas']} chamadas ao "
               f"modelo nesta rodada · o alarme avisa de número que não está na notícia; a falta dele **não garante** que o "
               "resumo está certo.")

    st.subheader("O boletim, numa leitura só")
    if gravados.get("boletim_modelo"):
        st.markdown(gravados["boletim_modelo"])
        st.caption("Escrito pelo modelo, a partir dos resumos abaixo (uma chamada a mais).")
    else:
        st.text(gravados["boletim_python"])
        st.caption("Montado pelo Python, a partir dos resumos abaixo: o modelo local não junta (ele entrou em repetição).")

    st.subheader("Notícia por notícia")
    secoes = sorted({r["secao"] for r in resumos if r["secao"]})
    st.session_state.setdefault("resumos_secoes", secoes)        # o padrão dos filtros preservados (comum.py): valor
    escolhidas = st.multiselect("Seções", secoes, key="resumos_secoes")   # inicial no estado; o widget, só com a key
    materias = {m["id"]: m for m in carregar_materias()}
    for r in resumos:
        if r["secao"] and r["secao"] not in escolhidas:
            continue
        marca = "⚠️ " if r["alarme"] or r["cortado"] else ""
        with st.expander(f"{marca}{r['titulo']}"):
            st.write(r["resumo"])
            if r["cortado"]:
                st.warning("O modelo parou no limite de tamanho: este resumo pode estar pela metade.")
            if r["numeros_fora"]:
                st.warning("Números que **não estão** na notícia: " + ", ".join(r["numeros_fora"]))
            if r["transicoes_suspeitas"]:
                st.warning("A notícia não sustenta: " + "; ".join(r["transicoes_suspeitas"]))
            st.caption(f"{r['palavras_fonte']} palavras lidas → {r['palavras_resumo']} · {r['modelo']}"
                       + (f" · [leia a notícia]({r['url']})" if r["url"] else ""))
            materia = materias.get(r["id"])
            if materia:
                if st.toggle("🔎 De onde veio cada número", key=f"rastro_{r['id']}"):
                    for item in de_onde_veio(r["resumo"], materia["texto"]):
                        st.markdown(f"**{item['numero']}** — " + (f"*{item['frase']}*" if item["frase"] else "⚠️ não está na notícia"))
                st.caption("Sem modelo nenhum, as primeiras frases da notícia dizem: " + primeiras_frases(materia["texto"]))

st.divider()
st.subheader("Resumir um texto seu")
url = endereco_api()
if not api_no_ar(url):
    st.info(f"Esta parte precisa da API do painel, que não está no ar em `{url}`. Suba-a à parte: `uvicorn api.main:app`.")
    st.stop()
rotulo = st.radio("Quem resume", list(MOTORES), horizontal=True, key="resumos_motor")
if MOTORES[rotulo] == "api":
    st.caption("🔒 Com a API gratuita, o texto sai desta máquina (vai ao OpenRouter e ao provedor do modelo): não cole dados "
               "pessoais. Com o modelo local, nada sai.")
texto = st.text_area("O texto (200 a 20.000 caracteres)", height=160, key="resumos_texto")
if st.button("Resumir", type="primary", disabled=not texto.strip()):
    try:
        with st.spinner("O modelo está lendo…"):
            r = resumir_texto(url, texto, MOTORES[rotulo])
    except FalhaDaAPI as falha:
        aviso = st.warning if falha.status in (422, 503) else st.error
        for mensagem in falha.mensagens:
            aviso(mensagem)
        st.stop()
    st.success(r["resumo"])
    if r["cortado"]:
        st.warning("O modelo parou no limite de tamanho: este resumo pode estar pela metade.")
    if r["alarme"]:
        st.warning("Confira: " + "; ".join(r["numeros_fora"] + r["transicoes_suspeitas"]))
    st.caption(f"{r['palavras_fonte']} palavras lidas → {r['palavras_resumo']} · {r['modelo']} · "
               + ("já estava no cache: nenhum modelo foi chamado" if r["do_cache"] else f"{r['segundos']:.1f} s"))
    with st.expander("🔎 De onde veio cada número"):
        for item in de_onde_veio(r["resumo"], texto):
            st.markdown(f"**{item['numero']}** — " + (f"*{item['frase']}*" if item["frase"] else "⚠️ não está no texto"))
