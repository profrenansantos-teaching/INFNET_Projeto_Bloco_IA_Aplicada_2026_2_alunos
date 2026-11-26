"""
O motor dos passos das Aulas 17 e 18 — quem responde. (Não é um passo.)

Uma função só, responder(mensagens), com dois motores por trás — os mesmos do demo (v15):
  "api"    um modelo GRATUITO do OpenRouter (em geral 2–5 s por resposta). Precisa da chave OPENROUTER_API_KEY:
           na variável de ambiente ou num arquivo .env (nesta pasta ou na do demo da Aula 18). Nunca no código.
  "local"  o Qwen2.5-1.5B-Instruct, o modelo da Aula 16, na CPU (~15 s por resposta). Precisa estar baixado:
           cd ../../aula-18/demo/painel_ods_brasil  &&  python -m src.baixar_modelo

MOTOR = None escolhe sozinho: "api" se achar a chave; senão, "local". Troque aqui para forçar um deles.
"""

import os
import time
from pathlib import Path

import requests

MOTOR = None                  # None (automático) · "api" · "local"

AQUI = Path(__file__).resolve().parent
MODELO_LOCAL = "Qwen/Qwen2.5-1.5B-Instruct"
URL_OPENROUTER = "https://openrouter.ai/api/v1/chat/completions"
MODELOS_GRATUITOS = ["nvidia/nemotron-3.5-super-vl:free", "nvidia/nemotron-3.5-lightning:free",
                     "nvidia/nemotron-3-ultra-550b-a55b:free",  # 25/11/2026: no lugar do dots-3-note, que saiu do ar
                     "google/gemma-4-31b-it:free"]              # a lista MUDA: confira em openrouter.ai/models


def chave() -> str | None:
    """A chave do OpenRouter: do ambiente, ou de uma linha OPENROUTER_API_KEY=… num .env."""
    if os.environ.get("OPENROUTER_API_KEY"):
        return os.environ["OPENROUTER_API_KEY"].strip()
    for env in (AQUI / ".env", AQUI.parents[1] / "aula-18" / "demo" / "painel_ods_brasil" / ".env"):
        if env.exists():
            for linha in env.read_text(encoding="utf-8").splitlines():
                nome, _, valor = linha.partition("=")
                if nome.strip() == "OPENROUTER_API_KEY" and valor.strip():
                    return valor.strip().strip('"').strip("'")
    return None


def qual_motor() -> str:
    return MOTOR or ("api" if chave() else "local")


def _api(mensagens: list[dict]) -> dict:
    for modelo in MODELOS_GRATUITOS:
        for tentativa in (1, 2):
            relogio = time.perf_counter()
            r = requests.post(URL_OPENROUTER, headers={"Authorization": f"Bearer {chave()}"}, timeout=60,
                              json={"model": modelo, "messages": mensagens, "temperature": 0, "max_tokens": 1500})
            if r.status_code == 429:                  # o provedor gratuito está cheio: espere e tente de novo
                print(f"   [motor] {modelo}: 429 (ocupado)", flush=True)
                time.sleep(3 * tentativa)
                continue
            r.raise_for_status()
            dados = r.json()
            texto = (dados["choices"][0]["message"].get("content") or "").strip()
            if texto:
                return {"texto": texto, "segundos": time.perf_counter() - relogio, "modelo": dados["model"],
                        "tokens_entrada": dados["usage"]["prompt_tokens"],
                        "tokens_saida": dados["usage"]["completion_tokens"]}     # inclui o que ele "pensou"
            break                                     # resposta vazia: passe ao próximo modelo
    raise RuntimeError("Os modelos gratuitos estão ocupados agora. Tente em instantes, ou use MOTOR = 'local'.")


_LOCAL = {}


def _local(mensagens: list[dict]) -> dict:
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    if not _LOCAL:                                    # carrega UMA vez (a lição da Aula 16)
        relogio = time.perf_counter()
        _LOCAL["tok"] = AutoTokenizer.from_pretrained(MODELO_LOCAL, local_files_only=True)
        _LOCAL["modelo"] = AutoModelForCausalLM.from_pretrained(MODELO_LOCAL, local_files_only=True,
                                                                dtype=torch.float32).eval()
        print(f"   [motor] {MODELO_LOCAL} carregado em {time.perf_counter() - relogio:.1f} s", flush=True)
    tok, modelo = _LOCAL["tok"], _LOCAL["modelo"]
    relogio = time.perf_counter()
    entrada = tok.apply_chat_template(mensagens, add_generation_prompt=True, return_tensors="pt", return_dict=True)
    with torch.no_grad():
        saida = modelo.generate(**entrada, max_new_tokens=200, do_sample=False)
    novos = saida[0, entrada["input_ids"].shape[1]:]
    return {"texto": tok.decode(novos, skip_special_tokens=True).strip(), "segundos": time.perf_counter() - relogio,
            "modelo": MODELO_LOCAL, "tokens_entrada": int(entrada["input_ids"].shape[1]),
            "tokens_saida": int(novos.shape[0])}


def responder(mensagens: list[dict]) -> dict:
    """Manda a lista de mensagens ao motor e devolve {texto, segundos, modelo, tokens_entrada, tokens_saida}.
    O motor não guarda NADA entre uma chamada e outra: tudo o que ele sabe está em `mensagens`."""
    if qual_motor() == "api":
        if not chave():
            raise SystemExit("MOTOR = 'api', mas não achei a chave OPENROUTER_API_KEY (ambiente ou .env). "
                             "Ponha a chave, ou use MOTOR = 'local'.")
        return _api(mensagens)
    return _local(mensagens)
