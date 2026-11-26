"""
O que a API PROMETE devolver — os modelos de resposta. Painel ODS Brasil, v11 (Aula 13).

api/modelos.py diz o que a API ACEITA (a entrada, Aula 12). Este arquivo diz o que ela
DEVOLVE. São dois contratos, e por isso moram em dois arquivos: um assunto, um arquivo.

"Response models serve as templates for returning data from an API route path."
[Adeshina, p60]

O QUE O response_model FAZ COM O QUE A FUNÇÃO DEVOLVE (verificado, FastAPI 0.142):
  · FILTRA — só os campos declarados saem; o resto fica no servidor. A função pode
    calcular o que quiser; a resposta é a vitrine, não o estoque;
  · CONFERE — se o que a função devolve não cumpre o modelo, a rota responde 500
    (ResponseValidationError no terminal). Quem quebrou a promessa foi a API, não o
    cliente: por isso 500, e não 422;
  · DOCUMENTA — o /docs deixa de mostrar "string" e passa a mostrar o formato exato.

🐛 Dois tropeços reais da v11:
  · o GET /relatos usou primeiro o modelo de ENTRADA (Relato, com extra="forbid") como
    resposta. As linhas gravadas têm "id" e "recebido_em", que a entrada proíbe — e a
    rota passou a responder 500. Entrada e saída são contratos diferentes: Relato entra,
    RelatoGravado sai;
  · "publicado_em" foi declarado primeiro como datetime. O CSV da coleta grava
    "02/09/2026 08:16" — que não é uma data que o Pydantic reconheça — e a rota
    /noticias inteira passou a responder 500. Prometa só o que o seu dado cumpre: aqui,
    texto no formato dd/mm/aaaa hh:mm.
"""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from api.modelos import Categoria, SiglaUF

UfAmazonia = Literal["AC", "AM", "AP", "MA", "MT", "PA", "RO", "RR", "TO"]


# ---------------------------------------------------------------- os envelopes (v9)
class Envelope(BaseModel):
    """O que toda resposta de consulta traz: de onde vem e quantas linhas tem."""

    fonte: str = Field(description="De onde vêm os dados.")
    linhas: int = Field(description="Quantos itens há em `dados`.")


class EnvelopeColeta(Envelope):
    """Os dados que o projeto COLETOU: a licença viaja com o dado (v9)."""

    licenca: str = Field(description="A licença da fonte — cite-a ao reutilizar.")
    coletado_em: str = Field(description="Quando a coleta rodou: dd/mm/aaaa hh:mm.")


# ---------------------------------------------------------------- desmatamento
class LinhaDesmatamento(BaseModel):
    uf: UfAmazonia
    estado: str
    ano: int
    area_km2: float = Field(description="Taxa anual de desmatamento, em km².")


class TotalAno(BaseModel):
    ano: int
    area_km2: float = Field(description="Soma das nove UFs da Amazônia Legal, em km².")


class PosicaoRanking(BaseModel):
    uf: UfAmazonia
    estado: str
    area_km2: float


class RespostaDesmatamento(EnvelopeColeta):
    dados: list[LinhaDesmatamento]


class RespostaTotais(EnvelopeColeta):
    dados: list[TotalAno]


class RespostaRanking(EnvelopeColeta):
    dados: list[PosicaoRanking]


# ---------------------------------------------------------------- notícias
class Noticia(BaseModel):
    secao: str
    titulo: str
    # 🐛 Era `publicado_em: datetime`. O CSV grava "02/09/2026 08:16" e a rota inteira
    #    respondia 500. A promessa é a do dado: texto, neste formato.
    publicado_em: str = Field(description="Data e hora de publicação: dd/mm/aaaa hh:mm.")
    palavras: int = Field(description="Tamanho do texto da notícia, em palavras.")
    url: str


class RespostaNoticias(EnvelopeColeta):
    dados: list[Noticia]


# ---------------------------------------------------------------- relatos (v10)
class RelatoGravado(BaseModel):
    """Um relato como a API o GUARDOU — a entrada (Relato) mais o número e a hora."""

    id: int = Field(description="Número do relato, dado pela API.")
    recebido_em: str = Field(description="Quando a API o recebeu: dd/mm/aaaa hh:mm.")
    uf: SiglaUF
    categoria: Categoria
    texto: str


class RelatoRecebido(BaseModel):
    """A resposta do POST /relatos (201)."""

    mensagem: str
    relato: RelatoGravado


class RespostaRelatos(Envelope):
    aviso: str = Field(description="Conteúdo enviado por pessoas, não verificado pelo projeto.")
    dados: list[RelatoGravado]


# ---------------------------------------------------------------- sobre a API
class Apresentacao(BaseModel):
    api: str
    versao: str
    documentacao: str
    rotas: list[str]


class Fonte(BaseModel):
    """Um conjunto de dados: o mesmo formato para os três, seja qual for o JSON da coleta."""

    conjunto: str
    site: str | None = Field(None, description="De onde o conjunto vem (ausente nos relatos).")
    licenca: str | None = Field(None, description="Licença da fonte (ausente nos relatos).")
    coletado_em: str | None = Field(None, description="Data da coleta: dd/mm/aaaa hh:mm.")
    aviso: str | None = Field(None, description="Ressalva sobre o conjunto, quando houver.")


# ---------------------------------------------------------------- análise de texto (TP4)
class ResultadoAnalise(BaseModel):
    """A resposta do POST /processar_texto — o formato que o TP4 pede (item 3).

    O CONTRATO VEIO ANTES DO MOTOR (Aula 13): nas v11–v13 quem analisava era um conjunto de
    regras (src/analisador.py); na v14, um modelo de linguagem local (src/analisador_llm.py).
    Nenhum campo mudou — e quem já usava a rota não mudou nada. O que mudou foi o que cada
    campo PASSA A DIZER: `pistas` agora vem vazia (um modelo não aponta palavras), e
    `categoria_sugerida` não é mais null (o modelo sempre aposta numa das categorias).
    """

    # O exemplo que o /docs mostra na resposta 200 — o mesmo recurso do modelo de entrada (Aula 12).
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "tipo_analise": "classificacao",
                    "texto": "A água do arroio subiu durante a noite e alcançou as casas da rua de baixo.",
                    "categoria_sugerida": "enchente",
                    "confianca": 1.0,
                    "pistas": [],
                    "motor": "Qwen/Qwen2.5-1.5B-Instruct",
                }
            ]
        }
    )

    tipo_analise: Literal["classificacao"] = Field(description="A análise feita.")
    texto: str = Field(description="O texto analisado (sem os espaços das pontas).")
    categoria_sugerida: Categoria | None = Field(
        description="A categoria mais provável. O modelo sempre sugere uma; null só vinha do motor "
                    "de regras, quando ele não achava pista."
    )
    confianca: float = Field(
        ge=0, le=1,
        description="De 0 a 1: quanto o motor aposta na sugestão. NÃO é a chance de acerto — o modelo "
                    "já errou com confiança 1.",
    )
    pistas: list[str] = Field(
        description="As palavras do texto que levaram à sugestão — o motor de regras as apontava; o "
                    "modelo de linguagem, não (lista vazia)."
    )
    motor: str = Field(description="Quem analisou: o nome do modelo no Hugging Face (ou as regras, até a v13).")


# ---------------------------------------------------------------- a conversa (v15, Aula 17)
class RespostaConversa(BaseModel):
    """A resposta do POST /conversar: o que o modelo disse — e quanto custou dizer."""

    resposta: str = Field(description="A resposta do assistente.")
    motor: Literal["api", "local"] = Field(description="Quem respondeu: a API gratuita ou o modelo local.")
    modelo: str = Field(description="O nome do modelo que respondeu.")
    segundos: float = Field(description="Quanto o modelo levou para responder.")
    tokens_entrada: int | None = Field(description="O tamanho da conversa enviada (cresce a cada turno: é a memória).")
    tokens_saida: int | None = Field(description="O tamanho da resposta (nos modelos que 'pensam', inclui o raciocínio).")


class FatosConversa(BaseModel):
    """O que o assistente sabe: os fatos que o painel calculou (GET /conversar/fatos)."""

    fatos: str = Field(description="Uma linha por fato — vão, com as instruções, no início de toda conversa.")


# ---------------------------------------------------------------- v16 (Aula 18): a conversa guardada na API
class MensagemGuardada(BaseModel):
    """Uma fala guardada. As respostas trazem também quanto custaram — a pessoa vê; o modelo, não."""

    role: Literal["user", "assistant"]
    content: str
    modelo: str | None = Field(None, description="Quem respondeu (só nas falas do assistente).")
    segundos: float | None = None
    tokens_entrada: int | None = Field(None, description="Quanto o modelo leu para responder esta fala.")
    mensagens_lidas: int | None = Field(None, description="Quantas mensagens o modelo leu (com a de sistema).")


class ConversaGuardada(BaseModel):
    """Uma conversa que mora na API (POST /conversas, GET /conversas/{id})."""

    id: str = Field(description="O número da conversa — 32 caracteres; quem o tem, lê a conversa.")
    memoria: Literal["notas", "resumo", "janela", "inteira"]
    criada_em: str
    mensagens: list[MensagemGuardada] = Field(description="Tudo o que foi dito — o que a PESSOA vê.")
    resumo: str = Field(description="Na memória de resumo: o que o modelo lê no lugar das mensagens antigas.")
    notas: list[str] = Field([], description="Na memória de notas: os estados que a pessoa já perguntou, na ordem — "
                                             "o que o painel anota para o modelo ler.")


class RespostaNaConversa(RespostaConversa):
    """A resposta do POST /conversas/{id}/mensagens: a da v15 — e o que a memória mandou ao modelo."""

    mensagens_na_conversa: int = Field(description="Quantas mensagens a conversa tem agora (o que a pessoa vê).")
    mensagens_lidas: int = Field(description="Quantas o modelo leu desta vez, com a de sistema (o que a memória mandou).")
    segundos_resumo: float | None = Field(None, description="Se a memória de resumo resumiu agora: quanto levou.")


# ---------------------------------------------------------------- v17 (Aula 19): o resumo
class ConferenciaDoResumo(BaseModel):
    """O que o Python conferiu num resumo (src/resumo.py). É um alarme, não um juiz."""

    numeros_fora: list[str] = Field(description="Números do resumo que não estão no texto.")
    transicoes_suspeitas: list[str] = Field(description='"de X para Y" que o texto não sustenta (X igual a Y, ou nunca juntos).')
    alarme: bool = Field(description="True se há algo acima — confira. False NÃO garante que o resumo está certo.")


class ResultadoResumo(ConferenciaDoResumo):
    """A resposta do POST /resumir (v17)."""

    resumo: str = Field(description="O resumo, escrito por um modelo de linguagem.")
    palavras_fonte: int = Field(description="Quantas palavras o modelo leu.")
    palavras_resumo: int
    cortado: bool = Field(description="True se o modelo parou no limite de tamanho: o resumo pode estar pela metade.")
    motor: Literal["api", "local"]
    modelo: str = Field(description="Quem escreveu.")
    segundos: float
    tokens_entrada: int | None = None
    tokens_saida: int | None = None
    do_cache: bool = Field(description="True se este texto já tinha sido resumido: nenhum modelo foi chamado.")


class ResumoDaColeta(ConferenciaDoResumo):
    """O resumo de uma notícia da coleta, gravado em lote (python -m src.resumir_noticias)."""

    id: int
    titulo: str
    secao: str
    publicado_em: str
    url: str
    resumo: str
    palavras_fonte: int
    palavras_resumo: int
    cortado: bool
    modelo: str


class ResumosDaColeta(BaseModel):
    """A resposta do GET /resumos (v17): os resumos da última rodada do lote e o boletim."""

    gerado_em: str
    motor: str
    aviso: str = Field(description="Quem escreveu e o que isso significa.")
    fonte: str
    licenca: str
    linhas: int
    boletim: str = Field(description="As notícias da semana, numa leitura só.")
    dados: list[ResumoDaColeta]


# ---------------------------------------------------------------- v18 (Aula 20): o agente
class PassoDoAgente(BaseModel):
    """Um passo do laço: o que o modelo pediu e o que recebeu. É isto que torna o agente auditável."""

    numero: int
    ferramenta: str | None = Field(description="A ferramenta pedida. null: o modelo não escreveu um JSON válido.")
    argumentos: dict | None
    observacao: str = Field(description="O que a ferramenta devolveu, ou o erro contado ao modelo.")
    segundos: float


class PropostaDoAgente(BaseModel):
    uf: str
    motivo: str


class RespostaAgente(BaseModel):
    """A resposta do POST /agente (v18): a resposta e como se chegou a ela."""

    resposta: str | None = Field(description="A resposta final. null: o agente parou no limite de passos.")
    parou: Literal["resposta", "limite"] = Field(description="Como o laço terminou.")
    passos: list[PassoDoAgente] = Field(description="O rastro: cada ferramenta pedida, cada observação.")
    propostas: list[PropostaDoAgente] = Field(description="Alertas que o agente propõe. NÃO foram gravados: uma pessoa confirma em POST /alertas.")
    chamadas: int = Field(description="Quantas chamadas ao modelo a resposta custou.")
    segundos: float
    tokens_entrada: int | None = Field(None, description="Os tokens lidos pelo modelo, somando todos os passos.")
    modelo: str = Field(description="Quem decidiu e escreveu.")
    numeros_fora: list[str] = Field(description="Números da resposta que não vieram de nenhuma ferramenta.")
    alarme: bool = Field(description="True: confira. False NÃO garante que a resposta está certa.")


class AlertaGravado(BaseModel):
    id: int
    criado_em: str
    uf: str
    motivo: str
    origem: str
    confirmado_por: str


class ListaDeAlertas(BaseModel):
    linhas: int
    dados: list[AlertaGravado]
