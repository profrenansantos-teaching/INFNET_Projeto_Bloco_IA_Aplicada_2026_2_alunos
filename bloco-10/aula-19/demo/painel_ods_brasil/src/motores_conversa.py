"""
Os dois motores da conversa — o modelo LOCAL e uma API GRATUITA. Painel ODS Brasil, v15 (Aula 17).

Os dois têm a MESMA forma: recebem a lista de mensagens e devolvem a resposta.
    responder_local(mensagens, motor)       o Qwen2.5-1.5B que a API já carrega para classificar (Aula 16)
    responder_api(mensagens)                o OpenRouter: um endpoint no formato da API da OpenAI

O MODELO NÃO LEMBRA — QUEM LEMBRA É QUEM CHAMA.
  "the API does not store previous messages" [Caelen, p105]; "Models do not have any memory of past
  requests" [p112]. Cada chamada recebe a conversa INTEIRA (a lista `mensagens`): é isso a memória.
  Quanto maior a conversa, maior a entrada (medido, no modelo local: 642 tokens no 1º turno, 808 no 4º) — e
  mais lenta a resposta.

A API GRATUITA (OpenRouter, o formato da OpenAI):
  · a chave vem do ambiente (OPENROUTER_API_KEY) ou do arquivo .env — NUNCA do código, nunca no Git (Aula 5);
  · 🐛 os modelos gratuitos respondem 429 ("temporarily rate-limited upstream") quando o provedor está
    cheio — medido: os dois Gemma 4 gratuitos falharam em 17 de 18 tentativas numa manhã. Por isso há uma
    LISTA de modelos, em ordem, e uma nova tentativa (com espera crescente) a cada 429;
  · 🐛 alguns modelos "pensam" antes de responder: com max_tokens=400, o Nemotron 3.5 Lightning gastou
    tudo pensando e devolveu uma resposta VAZIA. Daí o max_tokens folgado — e a checagem do vazio;
  · 🐛 gratuito não tem prazo: o mesmo modelo que em geral responde em 2–5 s levou 16,8 s numa
    resposta e 58,9 s noutra. Daí o limite por modelo (25 s): passado ele, tenta o próximo da lista.
O que falhou antes da resposta volta em "falhas" — a rota escreve no terminal da API (o cliente não vê).

NA v17 (Aula 19), DUAS PERGUNTAS NOVAS AO MESMO MOTOR — porque resumir expôs dois tropeços:
  · 🐛 O CORTADO: a resposta vem com status 200 e para no meio de uma frase — finish_reason "length", o modelo chegou ao
    max_tokens. Medido: gastou os 1.500 tokens pensando e entregou "…e 4,14%". Agora o motor devolve "cortada", e quem
    não aceita um texto pela metade (o resumo) passa aceitar_cortada=False: vai para o próximo modelo da lista;
  · PENSAR custa: os modelos gratuitos "pensam" antes de responder, e o pensamento conta como saída. Num resumo, medido
    em 10 matérias: pensando, ~1.100 tokens e ~16 s por matéria (38 de 40 fatos); com pensar=False, 111 tokens e 5,3 s
    (36 de 40). Resumir não precisa de raciocínio; a conversa continua pensando (o padrão não mudou).
"""

import os
import time
from pathlib import Path

import requests

BASE = Path(__file__).resolve().parent.parent
URL_OPENROUTER = "https://openrouter.ai/api/v1/chat/completions"

# Em ordem: o primeiro que responder. Medidos em 28/10/2026 com o diálogo do teste (4 de 4 em cada um):
# super-vl em geral 2–5 s por resposta · lightning 8–14 s. Em 25/11/2026 o dots-3-note saiu do ar; entraram o ultra
# (4 de 4 num diálogo parecido, 1,5–14 s) e o gemma (429 em todas as tentativas desse dia: fica para quando voltar).
# A lista de modelos gratuitos MUDA — confira.
MODELOS_GRATUITOS = [
    "nvidia/nemotron-3.5-super-vl:free",
    "nvidia/nemotron-3.5-lightning:free",
    "nvidia/nemotron-3-ultra-550b-a55b:free",
    "google/gemma-4-31b-it:free",
]


class MotorIndisponivel(Exception):
    """O motor não pode responder agora — a rota traduz em 503 (o padrão da Aula 14)."""


def chave_openrouter() -> str | None:
    """A chave: do ambiente, ou de uma linha OPENROUTER_API_KEY=… no arquivo .env (que o .gitignore já ignora)."""
    if os.environ.get("OPENROUTER_API_KEY"):
        return os.environ["OPENROUTER_API_KEY"].strip()
    arquivo = BASE / ".env"
    if arquivo.exists():
        for linha in arquivo.read_text(encoding="utf-8").splitlines():
            nome, _, valor = linha.partition("=")
            if nome.strip() == "OPENROUTER_API_KEY" and valor.strip():
                return valor.strip().strip('"').strip("'")
    return None


def responder_api(mensagens: list[dict], modelos: list[str] = MODELOS_GRATUITOS, tentativas: int = 2,
                  timeout: int = 25, pensar: bool = True, aceitar_cortada: bool = True) -> dict:
    """Pergunta ao OpenRouter. A cada 429, espera e tenta de novo; esgotado um modelo, passa ao próximo.
    pensar=False pede ao modelo que não raciocine antes (v17); aceitar_cortada=False trata o texto pela metade
    (finish_reason "length") como falha: tenta o próximo modelo (v17)."""
    corpo = {"messages": mensagens, "temperature": 0, "max_tokens": 1500}   # folga para os que "pensam" antes de responder
    if not pensar:
        corpo["reasoning"] = {"enabled": False}
    chave = chave_openrouter()
    if not chave:
        raise MotorIndisponivel("A API gratuita não está configurada: falta a chave OPENROUTER_API_KEY no "
                                "servidor da API.")
    ocupados = []
    for modelo in modelos:
        espera = 2
        for tentativa in range(1, tentativas + 1):
            relogio = time.perf_counter()
            try:
                r = requests.post(URL_OPENROUTER, headers={"Authorization": f"Bearer {chave}"},
                                  json={"model": modelo, **corpo}, timeout=timeout)
            except requests.exceptions.Timeout:
                ocupados.append(f"{modelo}: sem resposta em {timeout} s")
                break
            if r.status_code == 429:                            # o provedor gratuito está cheio
                ocupados.append(f"{modelo}: 429")
                if tentativa < tentativas:
                    time.sleep(espera)
                    espera *= 2
                continue
            if r.status_code == 401:
                raise MotorIndisponivel("A API gratuita recusou a chave (401). Confira a OPENROUTER_API_KEY.")
            if not r.ok:
                ocupados.append(f"{modelo}: {r.status_code}")
                break
            dados = r.json()
            texto = (dados["choices"][0]["message"].get("content") or "").strip()
            if not texto:                                       # gastou os tokens pensando
                ocupados.append(f"{modelo}: resposta vazia")
                break
            cortada = dados["choices"][0].get("finish_reason") == "length"
            if cortada and not aceitar_cortada:                 # 200, mas parou no meio de uma frase
                ocupados.append(f"{modelo}: resposta cortada")
                break
            uso = dados.get("usage", {})
            return {"resposta": texto, "motor": "api", "modelo": dados.get("model", modelo),
                    "segundos": round(time.perf_counter() - relogio, 1),
                    "tokens_entrada": uso.get("prompt_tokens"), "tokens_saida": uso.get("completion_tokens"),
                    "cortada": cortada, "falhas": ocupados}
    raise MotorIndisponivel("Os modelos gratuitos estão ocupados agora (" + "; ".join(ocupados) + "). Tente em "
                            "instantes — ou use o modelo local.")


def responder_local(mensagens: list[dict], motor, max_novos: int = 200) -> dict:
    """Pergunta ao modelo local — o mesmo objeto Motor que a API carregou no lifespan (src/analisador_llm.py).
    Aqui o modelo ESCREVE (generate): na conversa, a resposta é texto livre, e não uma das seis categorias."""
    import torch

    relogio = time.perf_counter()
    entrada = motor.tokenizador.apply_chat_template(mensagens, add_generation_prompt=True,
                                                    return_tensors="pt", return_dict=True)
    with torch.no_grad():
        saida = motor.modelo.generate(**entrada, max_new_tokens=max_novos, do_sample=False)
    novos = saida[0, entrada["input_ids"].shape[1]:]
    return {"resposta": motor.tokenizador.decode(novos, skip_special_tokens=True).strip(), "motor": "local",
            "modelo": motor.nome, "segundos": round(time.perf_counter() - relogio, 1),
            "tokens_entrada": int(entrada["input_ids"].shape[1]), "tokens_saida": int(novos.shape[0]),
            "cortada": int(novos.shape[0]) >= max_novos}
