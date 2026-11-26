# Aula 19 — Material de apoio do aluno
### Quem resume, decide o que fica · PB Etapa 10 · subcompetência 5.2 · **TP5, Opção 2** (já entregue)

> **O que você leva desta aula:** como especificar um resumo, como medir se ele presta e como conferir o que o modelo escreveu. Os passos estão em `../aula-19-20/aula-19-20-step-by-step/`; o projeto completo, na v17 (`demo/painel_ods_brasil/`).
>
> **Antes:** um dos dois motores, como na Etapa 9 — a chave gratuita do OpenRouter (`OPENROUTER_API_KEY` ou um `.env`), ou o Qwen2.5-1.5B baixado (`python -m src.baixar_modelo`). **Nenhuma dependência nova.**

---

## 1. O texto sai bonito. Está certo?

Até aqui, a saída do modelo era curta e conferível: uma categoria, uma resposta sobre fatos calculados. Um resumo é outra coisa: um texto com cara de certo, sobre um texto que **ninguém vai ler** — é para isso que ele existe. A pergunta deixa de ser *"como pedir"* e passa a ser **"como saber"**.

## 2. O prompt é a especificação

```python
INSTRUCOES = ("Você resume notícias para uma gestora pública que tem um minuto para ler. "     # para quem
              "Escreva em português, em no máximo três frases, "                                # em quanto
              "o que aconteceu, quem disse e quanto. "                                          # o quê
              "Use SÓ o que está no texto. Copie os números exatamente como aparecem. "         # de onde
              "Não opine nem acrescente nada.")                                                 # o que não fazer

resposta = responder([{"role": "system", "content": INSTRUCOES},
                      {"role": "user", "content": texto}])
```

Medido: *"Resuma o texto a seguir"* deu, em média, **187 palavras** por notícia (e *"a partir de 1º de abril"*, numa notícia de setembro); com as instruções, **83**, sem nenhum erro lido. É o que o item 1 do TP5 chamava de *"engenharia de prompts"*.

## 3. Antes do modelo, o baseline

**Rotule antes de rodar** (a lição da Aula 15). Escolha alguns textos e escreva o que um resumo fiel não pode perder. E meça o que acontece **sem modelo**:

```python
def primeiras_frases(texto, palavras=60):
    """Notícia põe o mais importante no começo. Sem modelo, sem chave, zero segundo."""
    escolhidas = []
    for frase in re.split(r"(?<=[.!?])\s+", texto.replace("\n", " ")):
        escolhidas.append(frase)
        if sum(len(f.split()) for f in escolhidas) >= palavras:
            break
    return " ".join(escolhidas)
```

| Quem resume (10 notícias, 40 fatos) | Fatos | Palavras | Erros lidos | s/notícia |
|-------------------------------------|----:|--------:|-------------|---------:|
| **ninguém: as primeiras frases** | **29** | 67 | 0 | 0 |
| modelo local, *"Resuma"* | 28 | 142 | *"sete filhos"*, *"21,7%"* | 67 |
| modelo local, com instruções | 26 | 95 | em **6 de 10**: *"de 80 para 80 dias"* | 44 |
| modelo local, com instruções, lendo só 150 palavras | 21 | 50 | em 1 de 10 | 22 |
| API gratuita, *"Resuma"* | 40 | 187 | datas inventadas | 17 |
| API gratuita, com instruções, pensando | 38 | 83 | 0 (1 cortado) | 16 |
| **API gratuita, com instruções, sem pensar** | **36–37** | 60 | 0 | **4–5** |

**Leia a tabela de cima para baixo:** o modelo local, com a notícia inteira, ficou abaixo da primeira frase. *Um modelo só se paga se fizer melhor que o baseline.*

> ⚠️ A contagem diz se o fato **aparece**, não se está **certo**. *"De 80 para 80 dias"* conta como *"80 dias"*.

## 4. O Python confere o que dá; uma pessoa, o resto

```python
def conferir(resumo, fonte):
    fora = sorted(numeros(resumo) - numeros(fonte))        # número que não está no texto
    transicoes = transicoes_suspeitas(resumo, fonte)       # "de X para Y": X = Y, ou nunca juntos num parágrafo
    return {"numeros_fora": fora, "transicoes_suspeitas": transicoes, "alarme": bool(fora or transicoes)}
```

| Pega | Não pega |
|------|----------|
| *"dezesseis das 25 atividades"* (são 13) | *"corresponde a 0,6% do PIB"*: o 0,6 está no texto, mas é de outra frase |
| *"de 80 para 80 dias"*, *"de 711 para 841"* | *"a partir de 1º de abril"*: o 1º está no texto |
| (falso alarme) *"aumento de R$ 23,0 bilhões"*: a conta está certa | *"seguido por Minas Gerais"*: era o Pará |

**É um alarme, não um juiz.** `alarme: false` não quer dizer *"certo"*. Por isso a página mostra, para cada número, **a frase da notícia de onde ele veio** — e o link. **Resumo não substitui a fonte.**

## 5. 🐛 O status 200 que não acabou de escrever

```python
escolha = r.json()["choices"][0]
texto = (escolha["message"].get("content") or "").strip()       # pode vir vazio (Aula 17)
cortada = escolha.get("finish_reason") == "length"              # 🐛 pode vir pela metade
```

Um resumo terminou assim: *"As ações da Petrobras subiram 4,11% (preferenciais) e 4,14%"*. Status 200. Os modelos gratuitos **pensam** antes de escrever, e o pensamento **conta como saída**:

| Resumir uma notícia | Tokens de saída | Tempo | Fatos | Cortados |
|---------------------|---------------:|-----:|-----:|--------:|
| pensando | ~1.100 | ~16 s | 38/40 | 1 de 10 |
| **sem pensar** (`"reasoning": {"enabled": False}`) | **~110** | **~5 s** | 36–37/40 | 0 |

Resumir não pede raciocínio. O *chain of density* do livro [Auffarth, p128] raciocinou até o limite em **29 de 30** pedidos: nada escrito.

## 6. O texto longo: de uma vez, ou em partes?

*"a map-reduce chain can summarize these chunks independently before recombining"* [Auffarth, p130].

```python
resumos = [chamar(INSTRUCOES, n["texto"]) for n in noticias]     # map: uma chamada por notícia
boletim = chamar(JUNTAR, "\n".join(resumos))                     # reduce: uma chamada, sobre os resumos
```

| As 15 notícias (18 mil tokens) | Chamadas | Tempo | Assuntos | |
|--------------------------------|--------:|------:|--------:|---|
| direto, API, pensando | 1 | ~1 min | 4–9/15 | vazio, vazio, cortado: o fim do texto some |
| direto, API, sem pensar | 1 | 6–7 s | 13–14/15 | coube: a janela do gratuito é enorme |
| direto, local | 1 | 6 min | 4/15 | cortado |
| em partes, API, sem pensar | 16 | 70–109 s | 14/15 | cada notícia tem o seu resumo |
| em partes, local | 16 | 17 min | 0/15 | 🐛 *"RN, CE, PB, AL, BA, RN…"*: o modelo pequeno não junta |

**Por que em partes, se o direto coube?** Só coube **neste** modelo; cada resumo se confere com a **sua** fonte; uma notícia nova custa **uma** chamada. Mas *"Start with simpler approaches and move to map-reduce if needed"* [Auffarth, p132]: se o seu texto é pequeno, e você não precisa conferir um a um, **fique com o direto**.

**Quem junta?** Com a API, um modelo. Com o modelo local, **o Python**: os resumos, em ordem, por seção. O painel calcula — também o boletim.

## 7. O caro, à parte; o painel só lê

Dezesseis chamadas não cabem num clique. É a regra da coleta (Aula 7) e do download (Aula 16):

```bash
python -m src.resumir_noticias        # grava data/processed/resumos.json — versionado, como a coleta
```

A página só **lê** o arquivo — e funciona no Community Cloud, sem API e sem modelo. E o lote **não paga duas vezes**: o mesmo texto, com as mesmas instruções e o mesmo motor, é reaproveitado.

> **A sua cota:** numa conta sem créditos no OpenRouter, a documentação fala em **50 pedidos gratuitos por dia** (20 por minuto). Um lote de 15 notícias gasta 16. **Não verificamos**: a conta dos nossos testes tem créditos.

## 8. A rota: um contrato que conta o que não se garante

```python
@router.post("/resumir", response_model=ResultadoResumo)
def resumir_texto(pedido: PedidoResumo):        # def: Aula 16 · 422 fora de 200 a 20.000 caracteres: Aula 12
    ...
```

```json
{"resumo": "O Banco Central ampliou de 30 para 80 dias…", "palavras_fonte": 648, "palavras_resumo": 62, "cortado": false,
 "motor": "api", "modelo": "nvidia/nemotron-3.5-super-vl:free", "segundos": 2.3,
 "numeros_fora": [], "transicoes_suspeitas": [], "alarme": false, "do_cache": false}
```

**O cache mora na memória, de propósito:** *"Cache frequently used queries"* [Caelen, p299] — mas o texto é de quem pediu, e pode ter dado pessoal. A regra de relatos e conversas: **não vai para arquivo**.

## 9. Livro × hoje (cheque a versão — no livro e no copiloto)

| O livro, e o que a IA vai sugerir | Hoje (executado em 06/11/2026) |
|-----------------------------------|--------------------------------|
| `pipeline("summarization", …)` [cf. Auffarth, p117] | Transformers 5: `KeyError: The task summarization has been removed` |
| `from langchain.chains.summarize import load_summarize_chain` [p131] | langchain 1.4: `ModuleNotFoundError` |
| `from langchain.callbacks import get_openai_callback` [p133] | langchain 1.4: `ModuleNotFoundError` |
| `prompt \| modelo \| StrOutputParser()` [p128] | **continua** — ver o passo 6, o caminho LangChain do plano |

## 10. Erros comuns

| Sintoma | Causa | O que fazer |
|---------|-------|-------------|
| O resumo acaba no meio de uma frase | `finish_reason: "length"` | não aceite: outro modelo, ou `reasoning` desligado |
| `TypeError` num resumo: `None` | `content` vazio: ele raciocinou até o limite | confira o vazio; passe ao próximo modelo |
| Vem `**Resumo:**` no começo | o modelo enfeita | *"Escreva só o resumo"*, no prompt |
| `429` | o gratuito está cheio, ou a cota acabou | espere; a lista de modelos; o motor local |
| O boletim do local vira uma lista de siglas | ele não junta | `JUNTA = "python"` |
| Os mesmos resumos, e nada muda | o lote reaproveitou | é o cache: mudou o texto, as instruções ou o motor? |

## 11. A Opção 2 do TP5 — para conferir o que você entregou

| # | O TP5 pedia | Onde ver como se faz |
|--:|------------|----------------------|
| 2 | Opção 2: *"sumarização de grandes volumes de dados textuais"*, sobre os dados coletados | `src/resumo.py` · `src/resumir_noticias.py` |
| 1 | DSR: *"como os dados… foram integrados"*; Charter: *"os dados, o uso de IA e a engenharia de prompts"* | `docs/data_summary_report.md` (Fonte 7) · `docs/project_charter.md` (Aula 19) |
| 3 | o dashboard: os dados, os resultados, a interação em tempo real | `paginas/resumos.py` |
| 4 | a apresentação: *por que confiar?* | **o seu** banco de provas, o seu baseline — e o que o conferidor não vê |
| — | *"modelos locais ou APIs… de maneira eficiente e justificada"* | a sua tabela de quem resume |

O TP5 já foi entregue. Use esta tabela para conferir o que você entregou — e leve o item 4 (*por que confiar?*) para a entrega do **Projeto de Bloco** (30/11–05/12/2026, no calendário discente).

## 12. Fontes

AUFFARTH, B. *Generative AI with LangChain* (Packt, 2023), cap. 4 [I4] · CAELEN, O.; BLETE, M.-A. *Developing Apps with GPT-4 and ChatGPT* (O'Reilly, 2ª ed., 2024), cap. 3 [N3] · documentação do OpenRouter. Os livros usam a OpenAI paga e não medem o resumo: o banco de provas, o baseline e o conferidor são medidas nossas, sobre as notícias da coleta (Agência Brasil, CC BY 3.0 BR).
