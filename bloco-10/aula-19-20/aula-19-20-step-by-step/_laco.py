"""
O laço do agente dos passos da Aula 20, com as proteções, e o banco de 12 tarefas. (Não é um passo.)

O passo 2 mostra o laço na sua forma mais curta; o passo 4 mostra por que cada proteção daqui existe. O demo (src/agente.py) é este.
"""

import json
import re

from _ferramentas import FERRAMENTAS_V2, sem_acento

INSTRUCOES = """Você é o agente do Painel ODS Brasil. Você responde perguntas usando FERRAMENTAS, uma de cada vez.

Ferramentas:
{descricoes}

A cada passo, responda SÓ com um objeto JSON, sem nenhum texto fora dele. Para usar uma ferramenta:
{{"pensamento": "o que falta descobrir", "ferramenta": "nome", "argumentos": {{"nome_do_argumento": "valor"}}}}
Quando já souber a resposta:
{{"pensamento": "por que já sei", "resposta": "a resposta final, em português, em até três frases"}}

Regras: use SÓ números que vieram das ferramentas; não faça contas de cabeça: use calcular. Se as ferramentas não trouxerem o dado, responda que o painel não tem esse dado."""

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
    return bool(resposta) and all(re.search(p, sem_acento(resposta)) for p in padroes)


def interpretar(texto: str) -> dict | None:
    """O PRIMEIRO objeto JSON do texto. Modelos cercam o JSON com crases e prosa; o modelo local escreve vários seguidos."""
    inicio = texto.find("{")
    if inicio < 0:
        return None
    try:
        acao, _ = json.JSONDecoder().raw_decode(texto[inicio:])
    except json.JSONDecodeError:
        return None
    return acao if isinstance(acao, dict) else None


def executar(acao: dict, ferramentas: dict) -> str:
    """O Python executa — só o que está na lista. O erro não derruba o laço: volta como observação."""
    nome = acao.get("ferramenta")
    if nome not in ferramentas:
        return f"ERRO: a ferramenta {nome!r} não existe. As que existem: {', '.join(ferramentas)}."
    try:
        return ferramentas[nome][0](**(acao.get("argumentos") or {}))
    except (TypeError, ValueError) as falha:
        return f"ERRO ao chamar {nome}: {falha}. {ferramentas[nome][1]}"


def rodar(pergunta: str, responder, ferramentas: dict = FERRAMENTAS_V2, limite: int = 6, mostrar: bool = True, instrucoes: str = INSTRUCOES) -> dict:
    """O laço, com as proteções: o limite, o erro que vira observação, a repetição. `responder(mensagens)` devolve {"texto", "segundos"}."""
    descricoes = "\n".join(f"- {d}" for _, d in ferramentas.values())
    mensagens = [{"role": "system", "content": instrucoes.format(descricoes=descricoes)}, {"role": "user", "content": pergunta}]
    ja_pedidos, chamadas, segundos = {}, 0, 0.0
    for numero in range(1, limite + 1):
        r = responder(mensagens)
        chamadas += 1
        segundos += r["segundos"]
        acao = interpretar(r["texto"])
        if acao is not None and acao.get("resposta"):
            if mostrar:
                print(f"   {numero}. RESPOSTA ({r['segundos']:.1f} s): {acao['resposta']}", flush=True)
            return {"resposta": str(acao["resposta"]), "parou": "resposta", "chamadas": chamadas, "segundos": segundos}
        if acao is None:
            observacao, rotulo = "ERRO: a sua resposta não é um objeto JSON válido. Responda SÓ com o JSON.", "(não é JSON)"
        else:
            rotulo = f"{acao.get('ferramenta')} {acao.get('argumentos') or ''}"
            chave = json.dumps([acao.get("ferramenta"), acao.get("argumentos")], sort_keys=True, ensure_ascii=False)
            if chave in ja_pedidos:
                observacao = f"Você já pediu isto, e a resposta foi: {ja_pedidos[chave][:300]} Responda agora, ou use outra ferramenta."
            else:
                observacao = ja_pedidos[chave] = executar(acao, ferramentas)
        if mostrar:
            print(f"   {numero}. {rotulo} ({r['segundos']:.1f} s) → {observacao[:170]}", flush=True)
        mensagens.append({"role": "assistant", "content": r["texto"]})
        mensagens.append({"role": "user", "content": f"Observação: {observacao}"})
    if mostrar:
        print(f"   parou no limite de {limite} passos, sem resposta.", flush=True)
    return {"resposta": None, "parou": "limite", "chamadas": chamadas, "segundos": segundos}
