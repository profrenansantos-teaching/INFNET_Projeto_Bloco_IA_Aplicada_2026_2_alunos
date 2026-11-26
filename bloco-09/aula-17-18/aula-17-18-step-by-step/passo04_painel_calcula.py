"""
Passo 4 · 🐛 O painel calcula; o modelo conversa (Aula 17 · B4)

A conversa tem memória (passos 1–3). Mas o que o modelo LÊ sobre os dados?

  FATOS = False   a TABELA do PRODES (quatro anos × nove UFs), como está no CSV — as contas ficam com o modelo
  FATOS = True    os FATOS que o Python calculou: quem mais desmatou em cada ano, a variação de cada UF

🐛 Com a tabela, o modelo local (1,5 bilhão de parâmetros) errou as quatro perguntas — e respondeu com um
   estado que nem está nos dados. Um modelo de linguagem prevê a próxima palavra: ordenar nove números e
   subtrair dois não é o forte dele. É o forte do Python, que o painel já usa nos gráficos (Aula 10).

Rodar:  python passo04_painel_calcula.py        (compare FATOS = False e True; e, se puder, os dois motores)
"""

from _dados import PERGUNTAS, confere, sistema
from _motores import qual_motor, responder

FATOS = False

primeira = sistema(com_fatos=FATOS)
print(f"Motor: {qual_motor()} · FATOS = {FATOS}\n\nO que o modelo lê (a mensagem de sistema):\n{primeira['content']}\n")
mensagens = [primeira]
certos = 0
for pergunta, padroes in PERGUNTAS:
    mensagens.append({"role": "user", "content": pergunta})
    r = responder(mensagens)
    mensagens.append({"role": "assistant", "content": r["texto"]})
    ok = confere(r["texto"], padroes)
    certos += ok
    print(f"[{'✓' if ok else '✗'}] {pergunta}\n    → {r['texto']}\n"
          f"      ({r['segundos']:.1f} s · {r['tokens_saida']} tokens de saída — nos modelos que pensam, inclui o pensamento)\n")
print(f"{certos} de {len(PERGUNTAS)} certas. (O certo: PA 2064 km² · PA 2395 km² · queda de 331 km² · MT: aumento de 336 km².)")
