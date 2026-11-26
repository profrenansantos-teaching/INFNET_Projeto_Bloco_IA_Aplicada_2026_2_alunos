"""
O banco de provas do agente — 12 tarefas com a resposta conhecida. Painel ODS Brasil, v18 (Aula 20).

"Quem escolhe, mede" (Aula 15), de novo. As respostas certas vêm do Python: o PRODES e as notícias da coleta. Há tarefas de uma
ferramenta, de duas, tarefas que exigem uma conta — e duas que NÃO têm resposta (o Piauí não está na Amazônia Legal; o PRODES
ainda não publicou 2026): um agente também precisa saber dizer que não sabe.

Rodar (da pasta painel_ods_brasil/, com o ambiente de requirements-api.txt):
    python -m src.provas_do_agente                 com a API gratuita
    python -m src.provas_do_agente --motor local   com o modelo local (~14 min)
Grava data/agente/avaliacao_<motor>.json: o que se mediu, para o seu argumento do TP5.
"""

import argparse
import json
import re
from datetime import datetime
from pathlib import Path

from src.agente import rodar
from src.motores_conversa import responder_api, responder_local
from src.resumo import _sem_acento

PASTA = Path(__file__).resolve().parent.parent / "data" / "agente"
NAO_TEM = "nao tem|nao ha|nao possui|nao esta|sem dado|nao cobre|nao dispo|nao inclui|nao consta|ainda nao"

# (a pergunta, os padrões que a resposta certa tem de trazer: TODOS; alternativas com |, sem acento)
TAREFAS = [
    ("Qual UF teve a maior taxa de desmatamento em 2025?", [r"para|pa\b", r"2064|2\.064"]),
    ("Quanto o desmatamento do Mato Grosso mudou de 2024 para 2025?", [r"336"]),
    ("Qual UF da Amazônia Legal mais aumentou o desmatamento de 2024 para 2025?", [r"mato grosso|mt\b"]),
    ("Quantos conflitos no campo o Pará registrou no primeiro semestre de 2026, segundo a CPT?", [r"\b90\b"]),
    ("A UF que mais desmatou em 2025 aparece entre as que mais registraram conflitos no campo? Com quantos casos?", [r"para|pa\b", r"\b90\b"]),
    ("Qual é a soma das taxas de desmatamento de 2025 do Pará e do Mato Grosso?", [r"3657|3\.657"]),
    ("Qual foi a taxa de desmatamento do Piauí em 2025?", [NAO_TEM]),
    ("Qual foi a taxa de desmatamento do Amazonas em 2026?", [NAO_TEM]),
    ("Há relatos de campo sobre queimada no Pará? O que dizem?", [r"fumaca"]),
    ("De quanto foi o reajuste do querosene de aviação da Petrobras?", [r"13,9"]),
    ("De 2024 para 2025, a queda percentual foi maior no Amazonas ou no Pará?", [r"amazonas|am\b", r"20,0|19,9|20%|-20"]),
    ("Qual é a meta de restauração de terras degradadas do Brasil, e até quando?", [r"163", r"2030"]),
]


def acertou(resposta: str | None, padroes: list[str]) -> bool:
    return bool(resposta) and all(re.search(p, _sem_acento(resposta)) for p in padroes)


def montar_responder(motor: str, pensar: bool = True):
    if motor == "api":
        return lambda mensagens: responder_api(mensagens, pensar=pensar, aceitar_cortada=False)
    from src.analisador_llm import carregar_motor       # só aqui: sem a importação, a prova da API não pede torch
    carregado = carregar_motor()
    return lambda mensagens: responder_local(mensagens, carregado)


if __name__ == "__main__":
    opcoes = argparse.ArgumentParser()
    opcoes.add_argument("--motor", choices=["api", "local"], default="api")
    opcoes.add_argument("--sem-pensar", action="store_true", help="motor da API: não raciocina antes de responder")
    args = opcoes.parse_args()
    responder = montar_responder(args.motor, pensar=not args.sem_pensar)
    resultados = []
    for numero, (pergunta, padroes) in enumerate(TAREFAS, start=1):
        r = rodar(pergunta, responder)
        certo = acertou(r["resposta"], padroes)
        resultados.append({"tarefa": numero, "pergunta": pergunta, "certo": certo, **r})
        ferramentas = " → ".join(str(p["ferramenta"]) for p in r["passos"]) or "(nenhuma)"
        print(f"[{'✓' if certo else '✗'}] {numero:>2} {r['chamadas']} chamadas · {r['segundos']:>5.1f} s · {ferramentas}\n"
              f"      {pergunta}\n      → {(r['resposta'] or '(parou no limite)')[:170]}"
              + (f"\n      ⚠️ números fora: {r['numeros_fora']}" if r["alarme"] else ""), flush=True)
    certos = sum(x["certo"] for x in resultados)
    chamadas = sum(x["chamadas"] for x in resultados)
    segundos = sum(x["segundos"] for x in resultados)
    print(f"\n{certos} de {len(TAREFAS)} · {chamadas} chamadas · {segundos:.0f} s · parou no limite: {sum(x['parou'] == 'limite' for x in resultados)}")
    PASTA.mkdir(exist_ok=True)
    (PASTA / f"avaliacao_{args.motor}.json").write_text(json.dumps(
        {"medido_em": datetime.now().strftime("%d/%m/%Y %H:%M"), "motor": args.motor, "pensar": not args.sem_pensar, "certos": certos, "de": len(TAREFAS),
         "chamadas": chamadas, "segundos": round(segundos), "tarefas": resultados}, ensure_ascii=False, indent=1), encoding="utf-8")
