"""
Passo 3 · 🐛 O conferidor — o que o Python vê, e o que não vê (Aula 19 · B4)

O passo 2 contou os fatos. Mas um resumo pode ter o fato e estar errado: o modelo local escreveu "de 80 para 80 dias". Este
passo NÃO chama modelo nenhum: ele lê resumos REAIS, gravados em resumos_salvos.json (o local e a API, nas 10 notícias), e
faz o que o Python consegue fazer:

  1. números do resumo que NÃO estão na notícia;
  2. "de X para Y" que a notícia não sustenta (X igual a Y, ou X e Y nunca juntos num mesmo parágrafo);
  3. para um número, a frase da fonte de onde ele veio — para uma PESSOA olhar.

  QUEM = "modelo_local"   🐛 os erros reais de um modelo pequeno, lendo a notícia inteira
  QUEM = "api_gratuita"   nenhum alarme. Isso quer dizer que está certo? Leia a última seção da saída.

É um alarme, não um juiz: leia o resumo da notícia 13 e veja o que passou em branco ("corresponde a 0,6% do PIB").

Rodar:  python passo03_conferir.py
"""

import json
from pathlib import Path

from _dados import FATOS, NOTICIAS, cobertura, de_onde_veio, numeros, transicoes_suspeitas

QUEM = "modelo_local"         # troque para "api_gratuita"

salvos = json.loads((Path(__file__).parent / "resumos_salvos.json").read_text(encoding="utf-8"))[QUEM]
print(f"Resumos de: {QUEM} — gravados; nenhum modelo é chamado aqui.\n")
alarmes = 0
for numero, fatos in FATOS.items():
    resumo, fonte = salvos[str(numero)], NOTICIAS[numero]["texto"]
    fora = sorted(numeros(resumo) - numeros(fonte))
    transicoes = transicoes_suspeitas(resumo, fonte)
    certos, _ = cobertura(resumo, fatos)
    if fora or transicoes:
        alarmes += 1
        print(f"#{numero:>2} ⚠️  fatos {certos}/4 · números fora do texto: {fora or '—'} · não se sustenta: {transicoes or '—'}")
    else:
        print(f"#{numero:>2} ok  fatos {certos}/4")
print(f"\n{alarmes} de {len(FATOS)} com alarme.\n")

NUMERO_DA_NOTICIA, NUMERO = (13, "0,6")
resumo = salvos[str(NUMERO_DA_NOTICIA)]
print(f"De onde veio o {NUMERO} da notícia {NUMERO_DA_NOTICIA}?")
print(f"   no resumo: {next((f for f in resumo.split('. ') if NUMERO in f), '(este resumo não cita esse número)')}")
print(f"   na fonte:  {de_onde_veio(NUMERO, NOTICIAS[NUMERO_DA_NOTICIA]['texto'])}")
print("\nO número está no texto: o conferidor não dispara. Quem vê que ele mudou de lugar é quem lê a frase de origem.")
