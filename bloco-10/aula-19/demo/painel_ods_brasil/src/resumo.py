"""
Resumir textos com um modelo de linguagem — e conferir o que ele escreveu. Painel ODS Brasil, v17 (Aula 19).

O texto vem da coleta da Aula 7: data/processed/noticias_texto.txt, 15 matérias da Agência Brasil (CC BY 3.0 BR),
10 mil palavras. É a Opção 2 do TP5: "sintetizar informações complexas e densas, transformando dados coletados em
resumos claros e acionáveis".

QUEM RESUME, DECIDE O QUE FICA — e responde pelo que escreveu:
  · o BASELINE: as primeiras frases da matéria (o lide), sem modelo nenhum. Medido em 40 fatos de 10 matérias: 29 de
    40, nenhum erro, zero segundo. Um modelo só se paga se fizer melhor do que isso;
  · o PROMPT é a especificação. "Resuma" deu 187 palavras por matéria (e duas datas inventadas: "1º de abril"); com
    instruções (para quem, em quantas frases, o que manter), 83 palavras, 38 dos 40 fatos e nenhum erro lido;
  · o CONFERIDOR: o modelo pode escrever "de 80 para 80 dias" com a cara mais tranquila do mundo. O Python confere o
    que dá para conferir: número que não está no texto e "de X para Y" que o texto não sustenta. É um alarme, não um
    juiz — por isso de_onde_veio() mostra a frase da fonte de cada número, para uma pessoa olhar;
  · 🐛 O CORTADO: a resposta chega com status 200 e para no meio de uma frase (finish_reason = "length"). Quem não olha
    publica "…e 4,14%". Medido: uma das dez matérias, com o modelo gratuito que gastou os 1.500 tokens pensando;
  · O TEXTO LONGO: as 15 matérias de uma vez viram 18 mil tokens de entrada. Medido: dois modelos gratuitos devolveram
    vazio; o terceiro cortou no item 10 — nenhuma notícia de economia. O modelo local levou 6 minutos e citou 4 dos 15
    assuntos. Em partes [Auffarth, p130–131] (uma chamada por matéria, depois juntar), 13 de 15 — em 16 chamadas;
  · QUEM JUNTA, no modelo local, é o Python: pedido para juntar os 15 resumos, o modelo pequeno entrou em repetição
    ("RN, CE, PB, AL, BA, RN, CE…") e citou 0 de 15. O painel calcula — também o boletim.

Este arquivo não fala com modelo nenhum diretamente: recebe `responder`, uma função que manda mensagens a um motor
(src/motores_conversa.py) e devolve a resposta. As funções do conferidor são Python puro: funcionam sem API e sem torch.

Rodar isoladamente (só o que não precisa de modelo):
    python -m src.resumo
"""

import csv
import hashlib
import json
import re
import unicodedata
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
PROCESSED = BASE / "data" / "processed"
ARQ_TEXTO = PROCESSED / "noticias_texto.txt"
ARQ_CSV = PROCESSED / "noticias.csv"
ARQ_RESUMOS = PROCESSED / "resumos.json"

# A especificação do resumo. Testada contra "Resuma o texto a seguir." no banco de provas (ver a Aula 19).
INSTRUCOES = (
    "Você resume notícias para uma gestora pública que tem um minuto para ler. Escreva em português, em no máximo três "
    "frases, o que aconteceu, quem disse e quanto. Use SÓ o que está no texto. Copie os números exatamente como aparecem. "
    "Não opine nem acrescente nada."
)
INSTRUCOES_BOLETIM = (
    "Você escreve o boletim de uma gestora pública. A seguir, os resumos das notícias da semana. Escreva o boletim em "
    "português: uma frase para cada assunto, em até dez frases. Use SÓ o que está nos resumos. Copie os números "
    "exatamente como aparecem."
)

# ---------------------------------------------------------------- as matérias
def _sem_acento(texto: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", texto.lower()) if unicodedata.category(c) != "Mn")


def carregar_materias(arq_texto: Path = ARQ_TEXTO, arq_csv: Path = ARQ_CSV) -> list[dict]:
    """As matérias inteiras: id (a ordem do arquivo), título, texto e, do CSV da coleta, seção, data e endereço.
    O arquivo de texto separa as matérias com uma linha "# título". Sem a coleta, devolve [] — a página avisa."""
    if not arq_texto.exists():
        return []
    dados = {}
    if arq_csv.exists():
        with arq_csv.open(encoding="utf-8", newline="") as arquivo:
            dados = {" ".join(l["titulo"].split()): l for l in csv.DictReader(arquivo)}
    materias = []
    for numero, parte in enumerate(re.split(r"(?m)^# ", arq_texto.read_text(encoding="utf-8"))[1:], start=1):
        titulo, _, corpo = parte.partition("\n")
        titulo = " ".join(titulo.split())
        linha = dados.get(titulo, {})
        materias.append({"id": numero, "titulo": titulo, "texto": corpo.strip(), "palavras": len(corpo.split()),
                         "secao": linha.get("secao", ""), "publicado_em": linha.get("publicado_em", ""),
                         "url": linha.get("url", ""), "fonte": linha.get("fonte", "")})
    return materias


def primeiras_frases(texto: str, palavras: int = 60) -> str:
    """O BASELINE: as primeiras frases até completar `palavras`. Notícia põe o mais importante no começo. Sem modelo."""
    escolhidas = []
    for frase in re.split(r"(?<=[.!?])\s+", texto.replace("\n", " ")):
        escolhidas.append(frase)
        if sum(len(f.split()) for f in escolhidas) >= palavras:
            break
    return " ".join(escolhidas)


# ---------------------------------------------------------------- o conferidor (Python puro)
POR_EXTENSO = {"dois": "2", "duas": "2", "tres": "3", "quatro": "4", "cinco": "5", "seis": "6", "sete": "7", "oito": "8",
               "nove": "9", "dez": "10", "onze": "11", "doze": "12", "treze": "13", "quatorze": "14", "catorze": "14",
               "quinze": "15", "dezesseis": "16", "dezessete": "17", "dezoito": "18", "dezenove": "19", "vinte": "20"}


def numeros(texto: str) -> set[str]:
    """Os números de um texto, numa forma só: 1.395 → 1395 · 133,8 → 133,8 · 26.7 → 26,7 · seis → 6.
    "um/uma" ficam de fora (quase nunca são quantidade), e o "1." de uma lista numerada também."""
    limpo = re.sub(r"(?m)^\s*\d{1,2}[.)]\s", " ", texto)            # a numeração de uma lista não é um dado
    achados = set()
    for bruto in re.findall(r"\d[\d.,]*\d|\d", limpo):
        if re.fullmatch(r"\d{1,3}(\.\d{3})+(,\d+)?", bruto):         # 1.395 · 179.722,48
            bruto = bruto.replace(".", "")
        elif re.fullmatch(r"\d+\.\d{1,2}", bruto):                   # 26.7: o decimal escrito à inglesa
            bruto = bruto.replace(".", ",")
        achados.add(bruto)
    for palavra in re.findall(r"[a-z]+", _sem_acento(limpo)):
        if palavra in POR_EXTENSO:
            achados.add(POR_EXTENSO[palavra])
    return achados


def _paragrafos(fonte: str) -> list[str]:
    return [p for p in fonte.splitlines() if p.strip()]


def transicoes_suspeitas(resumo: str, fonte: str) -> list[str]:
    """Os "de X para Y" do resumo que o texto não sustenta: X igual a Y, ou X e Y nunca juntos num mesmo parágrafo.
    🐛 Pega os erros reais do modelo local: "de 80 para 80 dias", "de 711 para 841", "de 100 para 109"."""
    suspeitas = []
    for velho, novo in re.findall(r"\bde\s+(?:R\$\s*)?(\d[\d.,]*\d|\d)%?\s+para\s+(?:R\$\s*)?(\d[\d.,]*\d|\d)", resumo):
        a, b = next(iter(numeros(velho)), velho), next(iter(numeros(novo)), novo)
        juntos = any({a, b} <= numeros(p) for p in _paragrafos(fonte))
        if a == b or not juntos:
            suspeitas.append(f"de {velho} para {novo}")
    return suspeitas


def conferir(resumo: str, fonte: str) -> dict:
    """O que o Python consegue conferir num resumo. É um ALARME, não um juiz:
    · NÃO pega o número certo no lugar errado ("corresponde a 0,6% do PIB": o 0,6 está no texto, em outra frase);
    · dispara numa conta certa que o texto não traz ("aumento de 23,0 bilhões": 133,8 − 110,8).
    Por isso a página mostra também de_onde_veio()."""
    fora = sorted(numeros(resumo) - numeros(fonte))
    transicoes = transicoes_suspeitas(resumo, fonte)
    return {"numeros_fora": fora, "transicoes_suspeitas": transicoes, "alarme": bool(fora or transicoes)}


def de_onde_veio(resumo: str, fonte: str) -> list[dict]:
    """Para cada número do resumo, a primeira frase da fonte que o traz (ou None). Para uma PESSOA conferir."""
    frases = re.split(r"(?<=[.!?])\s+", fonte.replace("\n", " "))
    return [{"numero": n, "frase": next((f for f in frases if n in numeros(f)), None)}
            for n in sorted(numeros(resumo), key=lambda x: (len(x), x))]


# ---------------------------------------------------------------- resumir (com um motor)
def chave_do_resumo(texto: str, motor: str) -> str:
    """O mesmo texto, com as mesmas instruções e o mesmo motor, é o mesmo resumo: não se paga duas vezes."""
    return hashlib.sha256(f"{motor}\n{INSTRUCOES}\n{texto}".encode("utf-8")).hexdigest()[:32]


def resumir(texto: str, responder, instrucoes: str = INSTRUCOES) -> dict:
    """Uma chamada ao modelo + a conferência. `responder(mensagens)` devolve o que os motores devolvem."""
    r = responder([{"role": "system", "content": instrucoes}, {"role": "user", "content": texto}])
    resumo = r["resposta"]
    return {"resumo": resumo, "palavras_resumo": len(resumo.split()), "palavras_fonte": len(texto.split()),
            "cortado": bool(r.get("cortada")), "motor": r["motor"], "modelo": r["modelo"], "segundos": r["segundos"],
            "tokens_entrada": r["tokens_entrada"], "tokens_saida": r["tokens_saida"], **conferir(resumo, texto)}


def boletim_pelo_python(resumos: list[dict]) -> str:
    """Quem junta é o Python: os resumos, por seção. O modelo local não junta (medido: entrou em repetição, 0 de 15)."""
    secoes: dict[str, list[dict]] = {}
    for r in resumos:
        secoes.setdefault(r.get("secao") or "Outras", []).append(r)
    blocos = []
    for secao, itens in secoes.items():
        blocos.append(f"{secao}\n" + "\n".join(f"- {r['titulo']}: {r['resumo']}" for r in itens))
    return "\n\n".join(blocos)


def boletim_pelo_modelo(resumos: list[dict], responder) -> dict:
    """A etapa "reduce" [Auffarth, p130]: uma chamada a mais, sobre os resumos — não sobre os textos."""
    juntos = "\n".join(f"- {r['titulo']}: {r['resumo']}" for r in resumos)
    return responder([{"role": "system", "content": INSTRUCOES_BOLETIM}, {"role": "user", "content": juntos}])


def carregar_resumos(caminho: Path = ARQ_RESUMOS) -> dict:
    """O que o lote gravou (python -m src.resumir_noticias). Sem o arquivo, {} — a página avisa."""
    if not caminho.exists():
        return {}
    return json.loads(caminho.read_text(encoding="utf-8"))


if __name__ == "__main__":
    materias = carregar_materias()
    print(f"{len(materias)} matérias · {sum(m['palavras'] for m in materias)} palavras")
    for m in materias[:3]:
        print(f"\n#{m['id']} [{m['secao']}] {m['titulo']}\n   lide: {primeiras_frases(m['texto'])[:160]}…")
    exemplo = "A nova regra amplia o prazo de 80 para 80 dias, e o aumento foi de 23,0 bilhões."
    print("\nconferir:", conferir(exemplo, materias[14]["texto"]) if len(materias) > 14 else "(sem a coleta)")
