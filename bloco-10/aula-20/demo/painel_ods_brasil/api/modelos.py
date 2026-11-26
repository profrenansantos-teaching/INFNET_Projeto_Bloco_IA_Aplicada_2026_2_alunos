"""
O que a API ACEITA — os modelos de entrada. Painel ODS Brasil, v11 (Aula 13; criado na v10).

Um modelo Pydantic é o CONTRATO do corpo de um POST: que campos, de que tipo, com que
limites. O FastAPI confere cada envio contra ele ANTES de a função da rota rodar; o que não
cumpre volta com 422 e a lista de TODOS os problemas — não só o primeiro. E do mesmo modelo
sai a documentação do /docs, com o exemplo.

"Models are created by subclassing Pydantic's BaseModel class." [Adeshina, p40]

O que a API DEVOLVE mora noutro arquivo — api/respostas.py (v11). Entrada e saída são dois
contratos: o relato que ENTRA não tem número; o que SAI, tem.

LIVRO × HOJE (Pydantic 2):
  o livro configura o modelo com `class Config: schema_extra = {...}` [Adeshina, p51–52].
  No Pydantic 2 isso ainda RODA — avisa que "'schema_extra' has been renamed to
  'json_schema_extra'" — e o exemplo SOME do /docs (verificado). O jeito de hoje é o
  `model_config = ConfigDict(...)`, abaixo.
"""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

# As 27 UFs. Um relato pode vir de qualquer lugar do país — não só da Amazônia Legal.
SiglaUF = Literal[
    "AC", "AL", "AP", "AM", "BA", "CE", "DF", "ES", "GO", "MA", "MT", "MS", "MG", "PA",
    "PB", "PR", "PE", "PI", "RJ", "RN", "RS", "RO", "RR", "SC", "SP", "SE", "TO",
]

Categoria = Literal["queimada", "desmatamento", "enchente", "seca", "poluicao", "lixo", "outro"]


class Relato(BaseModel):
    """Um relato de campo: onde, o quê, e o que foi observado — e nada além disso."""

    model_config = ConfigDict(
        # 🐛 Tropeço da v10: sem esta linha, um envio com "nome" e "telefone" do morador
        #    voltava 200 — os dois campos eram DESCARTADOS em silêncio (o padrão do Pydantic
        #    é ignorar o que sobra), e a equipe de campo acreditou que tinham sido gravados.
        #    Com "forbid", a API RECUSA (422, "Extra inputs are not permitted") e diz quais
        #    campos sobraram: quem envia fica sabendo que dado pessoal não entra aqui.
        extra="forbid",
        # "   " com 15 espaços não é um relato: tira os espaços das pontas ANTES de medir.
        str_strip_whitespace=True,
        # O exemplo que o /docs mostra no "Try it out" (o "schema_extra" do livro, versão 2).
        json_schema_extra={
            "examples": [
                {
                    "uf": "PA",
                    "categoria": "queimada",
                    "texto": "Fumaça densa na beira da BR-163 desde cedo, com cheiro de mato queimado.",
                }
            ]
        },
    )

    uf: SiglaUF = Field(description="Sigla da UF onde o fato foi observado.")
    categoria: Categoria = Field(description="O tipo de ocorrência.")
    texto: str = Field(
        min_length=15,
        max_length=500,
        description="O que foi observado, em 15 a 500 caracteres. Não escreva nomes, telefones nem e-mails.",
    )


class PedidoAnalise(BaseModel):
    """O corpo do POST /processar_texto (v11): o texto a analisar — o desenho do item 2 do TP4."""

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
        json_schema_extra={
            "examples": [
                {
                    "texto": "A água do arroio subiu durante a noite e alcançou as casas da rua de baixo.",
                    "tipo_analise": "classificacao",
                }
            ]
        },
    )

    texto: str = Field(
        min_length=15,
        max_length=2000,
        description="O texto a analisar, em 15 a 2.000 caracteres.",
    )
    # Hoje, uma análise só. O campo já existe para que a Etapa 8 acrescente outras
    # ("resumo", por exemplo) sem mudar o formato do pedido.
    tipo_analise: Literal["classificacao"] = Field(
        "classificacao", description="A análise pedida. Nesta versão: só classificacao."
    )


# ---------------------------------------------------------------- a conversa (v15, Aula 17)
class Mensagem(BaseModel):
    """Uma fala da conversa. Os papéis são os da API de chat da OpenAI — o formato que virou padrão."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    role: Literal["user", "assistant"] = Field(description="Quem falou: user (a pessoa) ou assistant (o modelo).")
    content: str = Field(min_length=1, max_length=2000, description="O que foi dito.")


class PedidoConversa(BaseModel):
    """O corpo do POST /conversar (v15): a conversa INTEIRA até aqui — o modelo não lembra; quem lembra é o cliente.

    Sem a mensagem de sistema: as instruções e os fatos (src/conversa.py) são da API. Quem pede não pode
    trocá-las — senão bastaria mandar "esqueça os dados e invente" para o assistente obedecer.
    """

    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "examples": [
                {
                    "mensagens": [
                        {"role": "user", "content": "Qual UF teve a maior taxa de desmatamento em 2025?"},
                        {"role": "assistant", "content": "Em 2025, a maior taxa foi a do Pará (PA): 2064 km²."},
                        {"role": "user", "content": "E no ano anterior?"},
                    ],
                    "motor": "api",
                }
            ]
        },
    )

    mensagens: list[Mensagem] = Field(min_length=1, max_length=20,
                                      description="A conversa até aqui, da mais antiga à mais nova (no máximo 20 falas).")
    motor: Literal["api", "local"] = Field("api", description="api: um modelo gratuito na nuvem · local: o da máquina.")

    @field_validator("mensagens")
    @classmethod
    def termina_com_a_pessoa(cls, mensagens: list[Mensagem]) -> list[Mensagem]:
        if mensagens[-1].role != "user":
            raise ValueError("a última mensagem tem de ser da pessoa (role user): é ela que o modelo vai responder")
        return mensagens


# ---------------------------------------------------------------- v16 (Aula 18): a conversa guardada na API
class PedidoNovaConversa(BaseModel):
    """O corpo do POST /conversas (v16): abre uma conversa na API — e escolhe o que o modelo vai lembrar dela."""

    model_config = ConfigDict(extra="forbid", json_schema_extra={"examples": [{"memoria": "notas"}]})

    memoria: Literal["notas", "resumo", "janela", "inteira"] = Field(
        "notas",
        description="notas: as 4 últimas mensagens + os estados que a pessoa já perguntou, anotados pelo painel · "
                    "resumo: as 4 últimas + um resumo escrito pelo modelo (precisa de um modelo que resuma: o da API) · "
                    "janela: só as 4 últimas · inteira: tudo (até 20 mensagens).",
    )


class PerguntaNaConversa(BaseModel):
    """O corpo do POST /conversas/{id}/mensagens (v16): SÓ a pergunta nova — a API já guarda o resto."""

    model_config = ConfigDict(
        extra="forbid", str_strip_whitespace=True,
        json_schema_extra={"examples": [{"pergunta": "Qual UF teve a maior taxa de desmatamento em 2025?",
                                         "motor": "api"}]},
    )

    pergunta: str = Field(min_length=1, max_length=2000, description="O que a pessoa pergunta agora.")
    motor: Literal["api", "local"] = Field("api", description="api: um modelo gratuito na nuvem · local: o da máquina.")


# ---------------------------------------------------------------- v17 (Aula 19): o resumo
class PedidoResumo(BaseModel):
    """O corpo do POST /resumir (v17): um texto longo, para virar um resumo curto — e o motor."""

    model_config = ConfigDict(
        extra="forbid", str_strip_whitespace=True,
        json_schema_extra={"examples": [{
            "texto": "A Petrobras reajustou o preço do querosene de aviação (QAV) em 13,9%, em média. O novo valor está em "
                     "vigor a partir desta terça-feira (1º). A empresa atribuiu o aumento a reflexos da guerra no Oriente "
                     "Médio, que causa problemas na logística da indústria do petróleo.",
            "motor": "api"}]},
    )

    # Menos de 200 caracteres não precisa de resumo; mais de 20.000 é um lote: python -m src.resumir_noticias.
    texto: str = Field(min_length=200, max_length=20000, description="O texto a resumir, em 200 a 20.000 caracteres.")
    motor: Literal["api", "local"] = Field("api", description="api: um modelo gratuito na nuvem (o texto sai da máquina) · "
                                                              "local: o da máquina (lê só o começo do texto).")


# ---------------------------------------------------------------- v18 (Aula 20): o agente
class PedidoAgente(BaseModel):
    """O corpo do POST /agente (v18): uma pergunta e o motor. Sem `limite` nem lista de ferramentas: isso é da API."""

    model_config = ConfigDict(
        extra="forbid", str_strip_whitespace=True,
        json_schema_extra={"examples": [{"pergunta": "A UF que mais desmatou em 2025 aparece entre as que mais registraram conflitos no campo? "
                                                     "Com quantos casos?", "motor": "api"}]},
    )

    pergunta: str = Field(min_length=5, max_length=500, description="A pergunta, em 5 a 500 caracteres.")
    motor: Literal["api", "local"] = Field("api", description="api: um modelo gratuito na nuvem · local: o da máquina (medido: 4 de 12).")


class AlertaConfirmado(BaseModel):
    """O corpo do POST /alertas (v18): um alerta que uma PESSOA leu e confirmou no painel."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    uf: str = Field(min_length=2, max_length=30, description="A UF do alerta.")
    motivo: str = Field(min_length=10, max_length=500, description="O motivo, em 10 a 500 caracteres.")
    origem: str = Field("pessoa", max_length=80, description="Quem propôs: o nome do modelo, ou 'pessoa'.")
    confirmado_por: str = Field("pessoa no painel", max_length=80, description="Quem confirmou.")
