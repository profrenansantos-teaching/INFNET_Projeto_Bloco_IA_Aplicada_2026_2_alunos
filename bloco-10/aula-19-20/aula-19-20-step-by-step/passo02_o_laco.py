"""
Passo 2 · O laço: o modelo pede, o Python executa (Aula 20 · B3)

"The model can't call the function itself" [Caelen, p138]. Um agente é um laço de poucas linhas [Caelen, p424; Auffarth, p75]:

    1. o modelo lê a pergunta e as ferramentas, e responde com um JSON: qual ferramenta, com quais argumentos — ou a resposta;
    2. o PYTHON executa;
    3. o resultado volta como uma mensagem ("Observação: …"), e tudo recomeça.

É a lista de mensagens da Aula 17: o modelo não lembra de nada; a cada volta, ele relê tudo. Sem biblioteca nenhuma: o laço está
inteiro aqui embaixo. (Este é o laço NU, sem proteção. O passo 4 mostra o que acontece quando o modelo foge do combinado.)

Previsão: quantas chamadas ao modelo esta pergunta custa? E quais ferramentas ele escolhe?

Rodar:  python passo02_o_laco.py
"""

import json

from _ferramentas import FERRAMENTAS_V2 as FERRAMENTAS
from _laco import INSTRUCOES, interpretar
from _motores import qual_motor, responder

PERGUNTA = "A UF que mais desmatou em 2025 aparece entre as que mais registraram conflitos no campo? Com quantos casos?"

descricoes = "\n".join(f"- {d}" for _, d in FERRAMENTAS.values())
mensagens = [{"role": "system", "content": INSTRUCOES.format(descricoes=descricoes)}, {"role": "user", "content": PERGUNTA}]

print(f"Motor: {qual_motor()}\nPergunta: {PERGUNTA}\n")
for chamada in range(1, 7):                                  # o limite, por enquanto, só para não rodar para sempre
    r = responder(mensagens)                                 # 1. o modelo decide
    acao = interpretar(r["texto"])
    print(f"--- chamada {chamada} · {r['tokens_entrada']} tokens de entrada · {r['segundos']:.1f} s")
    print(f"o modelo escreveu: {json.dumps(acao, ensure_ascii=False)[:230]}")
    if acao.get("resposta"):
        print(f"\nRESPOSTA: {acao['resposta']}\n\n{chamada} chamadas ao modelo · {chamada - 1} ferramentas executadas pelo Python.")
        break
    funcao = FERRAMENTAS[acao["ferramenta"]][0]
    observacao = funcao(**acao["argumentos"])                # 2. o PYTHON executa
    print(f"o Python executou {acao['ferramenta']}({acao['argumentos']}) → {observacao[:230]}\n")
    mensagens.append({"role": "assistant", "content": r["texto"]})
    mensagens.append({"role": "user", "content": f"Observação: {observacao}"})   # 3. o resultado volta, e recomeça
