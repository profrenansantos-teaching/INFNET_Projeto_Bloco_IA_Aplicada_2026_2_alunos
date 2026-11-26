"""
Passo 1 · 🐛 Sem ferramentas: os fatos no prompt (Aula 20 · B3)

A conversa da Aula 17 respondia com os fatos que o painel calculou, na mensagem de sistema. Funciona para o que está lá. E o resto?
Doze tarefas, com a resposta conhecida: desmatamento, conflitos no campo (nas notícias), relatos, uma soma, e duas que não têm
resposta (o Piauí não está na Amazônia Legal; o PRODES ainda não publicou 2026).

Previsão: quantas de 12? Quais erra?

Rodar:  python passo01_sem_ferramentas.py     (12 chamadas: ~1 min na API · ~3 min no modelo local)
"""

import time

from _ferramentas import ranking, maiores_variacoes, variacao
from _laco import TAREFAS, acertou
from _motores import qual_motor, responder

FATOS = "\n".join([f"- Ranking de 2025: {ranking(2025)}.", f"- Ranking de 2024: {ranking(2024)}.",
                   f"- Variação de 2024 para 2025: {maiores_variacoes(2025)}."])
SISTEMA = ("Você é o assistente do Painel ODS Brasil. Responda em português, em no máximo duas frases, usando SÓ os fatos abaixo "
           "(INPE/PRODES). Não faça contas: os números já estão calculados. Se a resposta não estiver nos fatos, diga que o painel "
           f"não tem esse dado.\n{FATOS}")

print(f"Motor: {qual_motor()} · uma chamada por pergunta · a mensagem de sistema tem {len(SISTEMA.split())} palavras\n")
certos, relogio = 0, time.perf_counter()
for numero, (pergunta, padroes) in enumerate(TAREFAS, start=1):
    r = responder([{"role": "system", "content": SISTEMA}, {"role": "user", "content": pergunta}])
    ok = acertou(r["texto"], padroes)
    certos += ok
    print(f"[{'✓' if ok else '✗'}] {numero:>2} {pergunta[:62]:<62} → {r['texto'][:90]}", flush=True)
print(f"\n{certos} de {len(TAREFAS)} · {len(TAREFAS)} chamadas · {time.perf_counter() - relogio:.0f} s")
print("Não adianta pôr tudo no prompt: as notícias são 18 mil tokens, a cada pergunta. E se o modelo pudesse PEDIR o que precisa?")
_ = variacao  # (a mesma função, a seguir, vira uma ferramenta)
