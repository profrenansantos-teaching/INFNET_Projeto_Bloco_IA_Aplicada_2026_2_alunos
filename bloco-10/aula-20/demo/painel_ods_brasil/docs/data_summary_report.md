# Data Summary Report — Painel de Indicadores Sustentáveis do Brasil (v16 · Aula 18)

> Artefato TDSP (Aquisição e Entendimento dos Dados). Atualizado na Aula 2: a amostra manual deu
> lugar à **coleta automática via API do IBGE** (27 UFs).

## Fontes de dados
| # | Fonte | Tipo | Endpoint | Objetivo de uso | Status |
|---|-------|------|----------|-----------------|--------|
| 1 | IBGE — Localidades (estados) | Estruturado (JSON via API) | `/api/v1/localidades/estados` | Sigla, nome e região das 27 UFs | ✅ coletado ao vivo |
| 2 | IBGE — População estimada (tab. 6579, var. 9324) | Estruturado (JSON via API) | `/api/v3/agregados/6579/periodos/-1/variaveis/9324?localidades=N3[all]` | Indicador-base por UF | ✅ coletado ao vivo (2025) |
| 3 | Cache local (`data/sample/ufs_cache.json`) | JSON | arquivo | *Fallback* se a API estiver indisponível | ✅ |
| 4 | IBGE — Saneamento (Censo) | Estruturado (JSON via API) | a definir | Indicador ESG (ODS 6) | 🔜 próxima etapa |

## Pipeline de coleta (Python puro)
`src/data_access.py`: `requests` faz as 2 chamadas → o **JSON (semi-estruturado)** é transformado numa
**lista de dicionários (tabela)**; ids convertidos de texto para inteiro; população para inteiro.
Em caso de falha de rede, cai para o **cache**. A camada de dados é **isolada** da interface (`app.py`).

## Dicionário de dados (saída)
| Coluna | Tipo | Descrição |
|--------|------|-----------|
| `uf` | texto (2) | Sigla da UF |
| `estado` | texto | Nome do estado |
| `regiao` | texto | Grande região |
| `populacao_2025` | inteiro | População residente estimada (2025) |

## Qualidade e observações
- Dados oficiais e públicos; sem dado pessoal (LGPD n/a).
- A resposta da API vem **comprimida (gzip)** — o `requests` descomprime automaticamente.
- Período mais recente da tabela 6579: **2025**.

---

## Fonte 2 — WebScraping (acrescentada na Aula 7 · subcomp. 2.4)

| Item | Valor |
|------|-------|
| Fonte | **Agência Brasil (EBC)** — `agenciabrasil.ebc.com.br` |
| Seções | Meio ambiente · Direitos humanos · Economia |
| Tipo | **Não estruturado** (HTML feito para leitores humanos) — não há API |
| Permissão | `robots.txt` **permite** as seções (verificado com `urllib.robotparser`) |
| Ritmo | `Crawl-delay: 10 s` — **respeitado** pelo coletor |
| Licença | **Creative Commons Atribuição 3.0 Brasil** — reutilizável **com citação** |
| Coleta | `src/coleta_web.py`, executado **à parte** (não pelo app) |
| Volume (02/09/2026) | **15 notícias · 3 seções · 10.182 palavras · 186 s** |
| Saída | `data/processed/noticias.csv` · `noticias_texto.txt` · `coleta_meta.json` |
| Snapshot | `data/raw/*.html` — **não versionado** (conteúdo de terceiros, regenerável) |

### Por que esta fonte, e não outra
Duas candidatas foram descartadas **antes** de qualquer código, e o motivo faz parte do registro:

| Candidata | Resultado | Decisão |
|-----------|-----------|---------|
| Agência IBGE Notícias | **HTTP 403** — o servidor recusou o cliente | descartada |
| ONU News (pt), seção ODS | `robots.txt`: **`Disallow: */news/`** — a URL desejada casa com o padrão | descartada |
| **Agência Brasil (EBC)** | 200 · permitido · licença aberta | **escolhida** |

### Dicionário de dados (`noticias.csv`)
| Coluna | Tipo | Descrição |
|--------|------|-----------|
| `secao` | texto | Seção do site de onde a manchete veio |
| `titulo` | texto | Manchete, já limpa (` `, espaços repetidos) |
| `publicado_em` | texto `dd/mm/aaaa hh:mm` | Data da matéria, extraída da página da notícia |
| `palavras` | inteiro | Tamanho do texto completo (insumo da contagem de palavras) |
| `url` | texto | Link absoluto da matéria |
| `fonte` | texto | Crédito exigido pela licença |

### Pipeline (dois níveis = *web crawling*)
`robots.txt` (posso?) → seção (manchetes + links) → **snapshot** → matéria (data + texto) →
limpeza → CSV/TXT. Guarda: **nunca gravar por cima quando a extração devolve zero linhas**.

### Qualidade e observações
- Conteúdo jornalístico, público e sob licença aberta; **sem dado pessoal** (LGPD n/a).
- A estrutura da página é **escolha do dono do site** e pode mudar sem aviso — por isso a coleta
  roda **separada** do app: se o seletor quebrar, o painel continua no ar com a última coleta.
- `?page=1` na Agência Brasil devolve **200 com zero manchetes**: paginação que parece existir e
  não existe. Verificado, e não suposto.

## Fonte 3 — Arquivo enviado pelo usuário (acrescentada na Aula 8 · subcomp. 2.3)

| Item | Valor |
|------|-------|
| Origem | CSV enviado pelo próprio usuário via `st.file_uploader` |
| Tipo | Estruturado (CSV), **entrada NÃO CONFIÁVEL** |
| Colunas obrigatórias | `secao`, `titulo`, `url` |
| Validação | `src/noticias.py :: ler_csv_enviado()` — devolve `(linhas, erro)`, **nunca levanta exceção** |
| Codificações aceitas | `utf-8-sig` → `utf-8` → `latin-1` (nessa ordem: `latin-1` nunca falha) |
| Onde vive | `st.session_state["noticias_enviadas"]` — **privado da sessão**, nunca no cache |
| Procedência | cada linha recebe `origem = "enviado"`; a tabela mostra *coletada* × *enviada* |

> **Nunca cacheado.** `@st.cache_data` é compartilhado entre visitantes: cachear o arquivo de um
> usuário faria o próximo ver o conteúdo do anterior. Não é performance — é vazamento.

## Derivado — contagem de palavras (Aula 8)
`src/analise_texto.py` lê `data/processed/noticias_texto.txt` e produz a frequência de termos
(`collections.Counter`) e as estatísticas básicas pedidas pelo TP2. Medido: **10.439 palavras ·
5.172 fora as palavras vazias · 2.372 de vocabulário distinto**. A lista de **palavras vazias** é
**decisão editorial**, mantida visível no código e revisada olhando o resultado.

---

## Revisão para o TP3 — onde cada fonte aparece (v7 · Aula 9)

A v7 **não acrescentou fonte**: reorganizou o painel em páginas. O registro relevante para o Data
Summary Report é **qual página exibe qual dado** — é o que permite a quem lê o relatório encontrar o
dado no produto, e a quem usa o produto encontrar a origem no relatório.

| Fonte | Página(s) que a exibem | Onde a licença/procedência aparece |
|-------|------------------------|------------------------------------|
| 1–3 · IBGE (API + cache) | 📊 Indicadores · ⭐ Comparador · 🏠 Início (métricas) | legenda "Fonte:" em cada página · ℹ️ Dados e método |
| 2 · Agência Brasil (WebScraping) | 📰 Notícias · 🔤 Palavras | rodapé de Notícias · ℹ️ Dados e método |
| 3 · CSV do usuário | 📰 Notícias (coluna *Origem*) | ℹ️ Dados e método (contagem da sessão) |
| 4 · PRODES/INPE (Selenium, v8) | 🌳 Desmatamento | legenda da página · ℹ️ Dados e método |


---

## Fonte 4 — Página DINÂMICA, coletada com Selenium (acrescentada na Aula 10 · subcomp. 3.2)

| Item | Valor |
|------|-------|
| Fonte | **PRODES/INPE — portal TerraBrasilis**, painel de taxas anuais de desmatamento |
| URL | `terrabrasilis.dpi.inpe.br/app/dashboard/deforestation/biomes/legal_amazon/rates` |
| Tipo | **Dinâmico**: o HTML entregue é uma casca (3.098 bytes; texto visível: "TerraBrasilis"); a tabela é montada pelo JavaScript no navegador |
| Permissão | `robots.txt` do portal **não proíbe** `/app/` (verificado com `urllib.robotparser`); sem `Crawl-delay` |
| Ritmo | **uma** página por coleta (o navegador faz as requisições que a própria página faz) |
| Licença | **Creative Commons Atribuição-CompartilhaIgual 4.0 (CC BY-SA 4.0)** — citar **e** manter a mesma licença no que derivar (inclusive o CSV que o painel deixa baixar) |
| Coleta | `src/coleta_dinamica.py`, **à parte**, com o ambiente de `requirements-coleta.txt` (Selenium + Chrome sem janela) |
| Espera | **explícita**, pela condição do dado: 9 UFs na tabela (esperar pelo elemento `<table>` devolvia 0 linhas) |
| Volume (23/09/2026) | **342 linhas · 9 UFs · 1988–2025 · ~7 s por coleta** (com a abertura do Chrome) |
| Saída | `data/processed/desmatamento_prodes.csv` · `desmatamento_meta.json` |
| Snapshot | `data/raw/prodes_renderizado.html` (o HTML **depois** do JavaScript) — **não versionado** |

### Por que Selenium — e a rota que NÃO usamos

A aba **Rede** (Network) das ferramentas do navegador mostra que a página baixa um JSON:
`…/files/rates2025.json`, com os valores por **código** de UF (`18278`), traduzidos por um **segundo**
arquivo (`config/loinames/prodes_legal_amazon.json`). É mais rápido que o Selenium — e é a rota que o
TP3 recomenda considerar ("mantendo a simplicidade quando possível").

**Decisão registrada:** coletamos pelo que a página **publica** (a tabela renderizada), porque o JSON é
**interno** ao app do INPE — não documentado, com o **ano no nome do arquivo** (`rates2025`) e
códigos que exigem uma segunda tradução. **Conferência cruzada** (23/09/2026): as duas rotas dão os
**mesmos 342 números** — zero diferenças. Se o seu projeto tiver um JSON assim **estável**, prefira-o.

### Dicionário de dados (`desmatamento_prodes.csv`)
| Coluna | Tipo | Descrição |
|--------|------|-----------|
| `uf` | texto (2) | Sigla da UF (mapeada do nome exibido na página) |
| `estado` | texto | Nome da UF como a página exibe |
| `ano` | inteiro | Ano do PRODES (período agosto–julho que termina neste ano) |
| `area_km2` | real | Taxa anual de desmatamento, em km² ("1.208,00 km²" → `1208.0`) |
| `fonte` | texto | Crédito exigido pela licença |

### Qualidade e observações
- Totais conferidos contra números públicos do PRODES: **2004 = 27.772 km²**, **2023 = 9.064 km²**,
  **2024 = 6.518 km²**; pico da série em **1995 (29.059 km²)**. O último ano é o dado mais recente
  publicado pelo painel na data da coleta.
- **Guarda:** a coleta não grava se vierem menos de 9 UFs, UF desconhecida ou zero linhas — preserva
  a última coleta boa.
- **Sem dado pessoal** (LGPD n/a).

---

## Saída para outros programas — a API do projeto (acrescentada na Aula 11 · subcomp. 3.3–3.4)

A v9 **não acrescenta fonte**: acrescenta uma **saída**. Até aqui o dado só chegava a **pessoas**, pelo
painel. Um programa que quisesse os nossos números teria de raspar o painel — e o painel, para o
`requests`, é uma **casca**: `status 200`, 10.951 bytes, texto visível *"You need to enable JavaScript
to run this app."*, nenhuma tabela (medido em 06/10/2026). Seria o **degrau 4** da escada da Aula 10.
A API é o **degrau 1** que o projeto oferece.

| Item | Valor |
|------|-------|
| Código | `api/main.py` — **FastAPI** |
| Como roda | **à parte**, na máquina de quem a usa: `uvicorn api.main:app --reload` (ambiente de `requirements-api.txt`) |
| De onde lê | dos **mesmos** arquivos de `data/processed/`, com as **mesmas** funções de `src/` que o painel usa — a API não coleta nada |
| Formato | JSON. As rotas de dados devolvem um **envelope**: `fonte`, `licenca`, `coletado_em`, `linhas`, `dados` |
| Documentação | gerada do próprio código: `/docs` (interativa) e `/redoc`; o esquema em `/openapi.json` |
| Licença | a de cada fonte **viaja com o dado** (campo `licenca`): CC BY-SA 4.0 (INPE) exige citar e compartilhar igual; CC BY 3.0 BR (Agência Brasil), citar |

### As rotas (todas GET, nesta versão)

| Rota | Parâmetros | Responde |
|------|------------|----------|
| `/` | — | o que a API serve e onde está a documentação |
| `/fontes` | — | procedência, data da coleta e licença de cada conjunto |
| `/desmatamento` | consulta: `desde` (≥ 1988), `ate` | a taxa anual de todas as UFs, no período |
| `/desmatamento/total` | consulta: `desde`, `ate` | a soma das nove UFs por ano — a taxa da Amazônia Legal |
| `/desmatamento/ranking/{ano}` | caminho: `ano` (inteiro ≥ 1988) | as UFs no ano, da que mais à que menos desmatou |
| `/desmatamento/{uf}` | caminho: `uf` (uma das 9 UFs); consulta: `desde`, `ate` | a série de uma UF |
| `/noticias` | consulta: `secao`, `limite` (1–50) | as notícias da última coleta |

**Exemplo:** `GET /desmatamento/PA?desde=2023` → `{"fonte": "INPE/PRODES — TerraBrasilis", "licenca":
"…(CC BY-SA 4.0)", "coletado_em": "01/10/2026 21:50", "linhas": 3, "dados": [{"uf": "PA", "ano": 2023,
"area_km2": 3299.0, …}, …]}`.

### Decisões registradas

- **O QUE vai no caminho; o COMO, na consulta.** A UF e o ano do ranking identificam **o recurso**
  (caminho); o período e o limite **recortam** a resposta (consulta).
- **Os tipos são a guarda.** `ano: int` e `uf` restrita às 9 UFs fazem o FastAPI recusar com **422** o
  que não serve (`abc`, `1950`, `ZZ`, `pa`) — **antes** de a função rodar. Sem o tipo, `ranking/2024`
  respondia **200 com lista vazia** (o ano chegava como texto). Ver o tropeço no comentário 🐛 de
  `api/main.py`.
- **Caminho fixo antes de caminho com parâmetro.** `/desmatamento/total` é declarada antes de
  `/desmatamento/{uf}` — na ordem inversa, "total" casava com `{uf}` e virava 422.
- **"Não encontrado" ainda responde 200** — um ranking de 2030 devolve `"linhas": 0`. É o
  comportamento do capítulo 2 do livro de referência; responder **404** com `HTTPException` (e
  declarar modelos de resposta) é a **Etapa 7**.
- **Sem dado pessoal** (LGPD n/a) — a API serve só dados públicos já coletados.

---

## Fonte 5 — Relatos de campo, RECEBIDOS pela API (acrescentada na Aula 12 · subcomp. 3.4)

A primeira fonte que **chega** ao projeto em vez de ser coletada por ele: equipes de campo e moradores
enviam relatos pela página **🗣️ Relatos de campo**, que os entrega à API (`POST /relatos`).

| Item | Valor |
|------|-------|
| Entrada | `POST /relatos` com corpo JSON `{uf, categoria, texto}` |
| Validação | modelo **Pydantic** `Relato` (`api/modelos.py`): `uf` ∈ 27 UFs · `categoria` ∈ {queimada, desmatamento, enchente, seca, poluicao, lixo, outro} · `texto` de 15 a 500 caracteres (espaços das pontas removidos) · **nenhum campo extra** (422) |
| Quem grava | **só a API** (`src/relatos.py`, depois de validar). O painel **pede**; não escreve no arquivo |
| Armazenamento | `data/relatos/relatos.csv` — **não versionado** (conteúdo de pessoas; repositório público) |
| Campos gravados | `id` (sequencial), `recebido_em` (data e hora do servidor), `uf`, `categoria`, `texto` |
| Consulta | `GET /relatos?uf=&categoria=&limite=` — do mais recente para o mais antigo |
| Sem a API | a página mostra `data/sample/relatos_exemplo.csv` — **5 exemplos fictícios**, versionados e marcados como tal |
| Licença / termos | conteúdo de quem envia; **não verificado** pelo projeto (a API e a página dizem isso) |

### Privacidade (LGPD) — decisões de desenho

- **Minimização:** o modelo só aceita os três campos. Um envio com `nome` ou `telefone` é **recusado**
  (`extra="forbid"` → 422 *"Extra inputs are not permitted"*). Sem essa configuração, o Pydantic
  **descarta em silêncio** o que sobra e responde 200 — e quem enviou acredita que foi gravado (🐛 tropeço
  da v10, no comentário de `api/modelos.py`).
- **Aviso na entrada:** a página e a descrição da API pedem *"não escreva nomes, telefones nem
  e-mails"*. O texto livre continua podendo conter dado pessoal — por isso o arquivo **não sobe** para o
  GitHub.
- **Sem identificação de quem envia:** a API não grava IP nem usuário no arquivo (o terminal do `uvicorn` mostra o IP de cada pedido no log — ele não é salvo).

### Qualidade e observações

- **Concorrência medida:** sem a trava de `src/relatos.py`, 40 envios simultâneos geraram só **9 números
  distintos** (17 relatos com o nº 3) e, em 120 envios, **3 sumiram**. Com a trava: 40 envios, **40
  números**. A trava vale para **um** processo do servidor; com vários, seria preciso um banco de dados.
- **CSV robusto:** `csv.DictWriter` em modo de acréscimo (`"a"`) — vírgulas, aspas e quebras de linha no
  texto são preservadas (verificado na volta); a coleta anterior nunca é zerada.

---

## Preparação para LLMs — o que o TP4 vai usar (Aula 12)

O que o projeto já tem, e o que um LLM poderia fazer com isso na Etapa 8 (*"POST /processar_texto"*, TP4):

| Dado | Onde | Tipo | Tarefa de LLM candidata |
|------|------|------|-------------------------|
| **Relatos de campo** | `GET /relatos` | texto curto, livre, com UF e categoria | **classificação** (a categoria escolhida bate com o texto?), **sentimento/urgência**, **resumo por UF** |
| **Notícias** (texto completo) | `data/processed/noticias_texto.txt` · `GET /noticias` | texto jornalístico longo | **resumo** automático, **perguntas e respostas** sobre as notícias da semana |
| **Desmatamento** | `GET /desmatamento/…` | série numérica anual | **geração de texto**: um parágrafo que explica a série ("em 2025, o Pará…") a partir dos números |

**Já pronto para a integração:** os textos chegam por **rotas da própria API**, em JSON, com fonte e
licença — o LLM da Etapa 8 será **mais uma rota** da mesma aplicação.

---

## O contrato das respostas — o que a API promete devolver (Aula 13 · subcomp. 4.1)

A v11 não acrescenta fonte: declara o **formato** de tudo o que a API devolve (`api/respostas.py`). Até a v10,
o `/docs` mostrava `"string"` como resposta das 9 rotas — quem consumia a API adivinhava os campos.

| Rota | Modelo de resposta | Campos de `dados` |
|------|--------------------|-------------------|
| `/desmatamento` · `/{uf}` | `RespostaDesmatamento` | `uf`, `estado`, `ano`, `area_km2` |
| `/desmatamento/total` | `RespostaTotais` | `ano`, `area_km2` |
| `/desmatamento/ranking/{ano}` | `RespostaRanking` | `uf`, `estado`, `area_km2` |
| `/noticias` | `RespostaNoticias` | `secao`, `titulo`, `publicado_em` (texto `dd/mm/aaaa hh:mm`), `palavras`, `url` |
| `/relatos` (GET) | `RespostaRelatos` | `RelatoGravado`: `id`, `recebido_em`, `uf`, `categoria`, `texto` |
| `/relatos` (POST, **201**) | `RelatoRecebido` | `mensagem` + o relato gravado |
| `/fontes` | lista de `Fonte` | `conjunto`, `site`, `licenca`, `coletado_em`, `aviso` |
| `/processar_texto` | `ResultadoAnalise` | ver abaixo |

### Decisões registradas

- **O envelope continua** (`fonte`, `linhas` e, nos dados coletados, `licenca` e `coletado_em`): a licença
  viaja com o dado (v9). A coluna `fonte` de **cada linha** do CSV **não sai** — repetia o envelope 342 vezes
  (`/desmatamento`: 34.311 → 20.631 bytes, medido).
- **Datas como o dado as tem.** `publicado_em` e `recebido_em` são **texto** `dd/mm/aaaa hh:mm`. Declarar
  `datetime` derrubava a rota com **500** (o Pydantic não lê esse formato) — o tropeço da v11.
- **Entrada ≠ saída.** `Relato` (entrada, `extra="forbid"`) não serve de resposta: a linha gravada tem `id` e
  `recebido_em`. A saída é `RelatoGravado`.
- **201 no envio.** `POST /relatos` responde **201 Created**; as consultas e a análise, 200.

## Análise de texto — `POST /processar_texto` (Aula 13 · TP4, itens 2 e 3)

| Item | Valor |
|------|-------|
| Entrada | `{texto, tipo_analise}` — modelo `PedidoAnalise`: `texto` de 15 a 2.000 caracteres; `tipo_analise` ∈ {`classificacao`}; nenhum campo extra |
| Saída | `ResultadoAnalise`: `tipo_analise`, `texto`, `categoria_sugerida` (ou `null`), `confianca` (0–1), `pistas`, `motor` |
| Motor (provisório) | `src/analisador.py` — **regras de palavras-chave** por categoria (`data/analisador/regras.json`, versionado), sem acento, palavra inteira |
| Desempenho medido | nos 5 relatos de exemplo: **4 acertos**; o da enchente (*"a água do arroio subiu…"*) não tem nenhuma palavra da lista → `null` |
| O que **não** sai | as pontuações de todas as categorias e o texto normalizado (detalhes do motor; um LLM não os teria iguais) |
| Etapa 8 | o motor vira um **modelo LLM local**; a entrada e a saída **não mudam** — o contrato vem antes do motor |

---

## Quando não há dado — o que a API responde (Aula 14 · subcomp. 4.2)

A v12 não acrescenta fonte: registra **o que acontece quando o dado falta**, porque a falta também é
informação — e um `200` vazio, lido por outro programa, vira "zero".

| Situação | Resposta (v12) | Antes (v11) |
|----------|----------------|-------------|
| Ano que o PRODES ainda não publicou (`ranking/2026`) | **404** · *"O PRODES não tem a taxa de 2026: a série vai de 1988 a 2025."* | 200 · `"linhas": 0` — lido como "nenhum desmatamento" |
| Período sem dado (`/desmatamento?desde=2030`) | 200 · `"linhas": 0` (a consulta **recorta**) | igual |
| Relato inexistente (`/relatos/99`) | **404** · *"Não há relato nº 99."* | (a rota não existia) |
| Filtro sem relato (`/relatos?uf=AC`) | 200 · `"linhas": 0` | igual |
| Coleta ausente nesta máquina (`desmatamento_prodes.csv`, `noticias.csv`) | **503** · *"…não foram coletados nesta máquina. Rode a coleta…"* | desmatamento: **500** (`ValueError: min() iterable argument is empty`); notícias: 200 vazio |
| Motor de análise não carregado (`regras.json` ausente ou inválido) | **503** só em `/processar_texto`; o resto no ar | a API **não subia** |
| Arquivo de relatos corrompido (salvo pelo Excel com `;`) | **500** em JSON, com código; o traceback no terminal | 500 em **texto puro** |

### Decisões registradas

- **Identificar × recortar decide o 404** (o critério da Aula 11): o caminho identifica um recurso — se ele não
  existe, 404; a consulta recorta uma coleção — vazia é uma resposta válida.
- **503 é "falta algo no servidor"**, não "o pedido está errado": quem resolve é quem roda a API (rodar a coleta,
  restaurar as regras). A mensagem diz o que fazer.
- **O relato repetido é um 409, não um 422**: o corpo cumpre o modelo; quem conflita é o **estado** (um relato
  igual há menos de 10 minutos). A regra mora em `src/relatos.py` (`RelatoRepetido`); a rota a traduz em HTTP.
- **O traceback nunca sai da API.** O 500 leva uma frase e um código; o mesmo código, no terminal, leva à rota e
  ao erro.

## O banco de provas — os dados que avaliam o modelo (Aula 15 · subcomp. 4.3)

| Item | Valor |
|------|-------|
| Arquivo | `data/analisador/banco_de_provas.csv` — `id`, `categoria`, `texto` (versionado) |
| Linhas | **30** relatos, **5 por categoria** (queimada, desmatamento, enchente, seca, poluicao, lixo) |
| Procedência | **fictícios**, escritos pela equipe; os nº 1–5 são os textos de `data/sample/relatos_exemplo.csv`, sem o prefixo "(exemplo fictício)" |
| Desenho | em cada categoria, cerca de metade usa as palavras que as regras conhecem e metade não (como o *arroio*) — para medir o que o modelo acrescenta |
| Rótulo | um por relato, dado por uma pessoa — alguns são ambíguos (nº 25: a chaminé, poluição ou queimada? nº 30: entulho no mangue, lixo ou desmatamento?) |
| Uso | só **avaliar** (a bancada); nenhum modelo é treinado com ele |

### Decisões registradas

- **Avaliar no nosso dado, não num ranking.** Os rankings do Hub medem outras tarefas, em inglês; o que importa é
  classificar relatos em português nestas seis categorias.
- **O banco de provas é pequeno — e isso está dito.** 30 relatos: cada erro vale 3,3 pontos. Serve para separar 13 de
  27; não para separar 18 de 20. Quando houver relatos reais, rotula-se uma amostra e o banco cresce.
- **O que a bancada mediu é dado do projeto.** `data/analisador/avaliacao.json` é versionado: a escolha pode ser
  conferida e refeita (`python -m src.bancada …`).

## O que sai da análise — e o que ela NÃO garante (Aula 16 · subcomp. 4.4)

A partir da v14, `categoria_sugerida` e `confianca` vêm de um **modelo de linguagem**, não de regras. Para quem usa
esses campos como dado:

| Campo | O que é | O que não é |
|-------|---------|-------------|
| `categoria_sugerida` | a categoria mais provável **para o modelo**, entre as seis — nunca `null` | um rótulo verificado: no banco de provas, 3 de 30 estão errados |
| `confianca` | a probabilidade que o modelo dá a essa categoria, entre as seis | a chance de acerto: o modelo errou o nº 2 com confiança 1,0 |
| `motor` | o nome do modelo no Hugging Face | — guarde-o junto: análises de motores diferentes não são comparáveis |

### Decisões registradas

- **O modelo não escreve; ele aposta.** Pontuamos as seis categorias (uma passada) em vez de ler o que ele escreveria:
  a resposta é sempre uma das seis, e a confiança é um número de verdade.
- **A sugestão não substitui a categoria declarada.** O relato continua sendo gravado com a categoria que quem o
  enviou escolheu (`POST /relatos`); a análise é uma segunda opinião, para conferir.

## A conversa — o que o modelo recebe dos dados (Aula 17 · subcomp. 5.1)

O TP5 pede que a IA use **os dados coletados**. Na v15, a página 💬 Conversa e a rota `POST /conversar` respondem
perguntas sobre o **desmatamento (Fonte 4, INPE/PRODES)** — e o modelo não lê a tabela: lê **frases que o painel
calculou** a partir dela.

| O que vai ao modelo, a cada pergunta | De onde vem | Tamanho |
|--------------------------------------|-------------|---------|
| **Mensagem de sistema** — as instruções (responder só com os fatos, não fazer contas, usar a conversa) | `src/conversa.py` (`INSTRUCOES`) | 1 parágrafo |
| **Os fatos** — os dois últimos anos da série: a UF que mais desmatou em cada ano (e a segunda); para cada UF, a área nos dois anos e a variação (km² e %) | `src/conversa.py` (`fatos_desmatamento`), com as funções de `src/desmatamento.py` (Aula 10) | 11 linhas; com as instruções, ~620 tokens |
| **A conversa** — as perguntas da pessoa e as respostas do assistente, em ordem | o cliente (no painel, o `st.session_state`) | até 20 mensagens, de até 2.000 caracteres cada |

Os fatos podem ser conferidos sem modelo nenhum: `python -m src.conversa` ou `GET /conversar/fatos`.

### Para onde vão os dados — e o que isso pede

| Motor | Para onde vai a conversa | Cuidado |
|-------|--------------------------|---------|
| `local` | para lugar nenhum: o modelo roda na máquina da API | — |
| `api` | para o **OpenRouter** e o provedor do modelo escolhido — **terceiros** | os fatos são públicos (PRODES, CC BY-SA 4.0); **o que a pessoa escreve, não necessariamente**: a página não deve receber dado pessoal (a regra dos relatos, Aula 12) |

### Decisões registradas

- **O painel calcula; o modelo conversa.** Com a tabela crua no prompt, o modelo local errou as quatro perguntas do
  diálogo de teste (inventou uma UF que nem está nos dados); com os fatos já calculados, acertou as quatro. Contas
  são do Python — que já as fazia para os gráficos.
- **Só os dois últimos anos.** O diálogo do projeto pergunta pelo ano mais recente e o anterior; a série inteira
  (1988 a 2025: 342 linhas) aumentaria a entrada — e o tempo de cada resposta — sem servir a pergunta. Fora dos fatos, as
  instruções mandam dizer que o painel não tem o dado.
- **A conversa não é gravada (v15).** Ela mora na sessão do navegador e some quando a aba fecha. Guardar conversas é
  guardar texto livre de pessoas: quando a Aula 18 passar a guardá-las, valem as regras dos relatos (não versionar).

## Fonte 6 — As conversas, GUARDADAS pela API (Aula 18 · subcomp. 5.1)

A partir da v16, a API **grava** as conversas: o que as pessoas perguntam ao assistente e o que ele responde.
É um conjunto de dados novo — e, como os relatos (Fonte 5), **escrito por pessoas**.

| Item | Valor |
|------|-------|
| Onde | `data/conversas/{id}.json` — um arquivo por conversa (**não versionado**: `.gitignore`) |
| Quem cria | `POST /conversas` (abre) e `POST /conversas/{id}/mensagens` (cada pergunta e resposta) |
| O que guarda | o id (`uuid4`), a memória escolhida, a data de criação (UTC), as mensagens (`role`, `content`; nas respostas, também o modelo, os segundos, os tokens lidos e quantas mensagens o modelo leu) e, na memória de resumo, o resumo |
| Quem lê | quem tem o id: `GET /conversas/{id}` — e a página 💬 Conversa, pelo endereço (`?conversa=…`) |
| Quem apaga | quem tem o id: `DELETE /conversas/{id}` (204) — o botão 🗑️ da página |

### O que a pessoa vê × o que o modelo lê

*"The conversation shown to the user does not have to match what is sent to the LLM."* [Caelen, p284]. A pessoa vê a
conversa **inteira**; o modelo lê o que a **memória** da conversa manda:

| Memória | O que vai ao modelo, além das instruções e dos fatos (Aula 17) | No diálogo de teste (10 turnos, motor da API) |
|---------|------------------------------------------------------------------|-----------------------------------------------|
| **notas** (padrão) | as 4 últimas mensagens + os estados que a pessoa já perguntou, na ordem — **anotados pelo Python** | 10/10 · ~740–780 tokens por pergunta · nenhuma chamada a mais |
| **resumo** | as 4 últimas + um resumo do que saiu delas, **escrito pelo modelo** | 9 ou 10/10 (varia) · ~810–930 tokens · uma chamada a mais a cada 2 trocas (+17 a 81 s nos 10 turnos, em quatro rodadas) |
| **janela** | só as 4 últimas | 9/10 (esquece o 1º estado perguntado) · ~720–750 tokens |
| **inteira** | tudo (até 20 mensagens; depois, 409) | 10/10 · 632 → 1.088 tokens, crescendo a cada pergunta |

### Decisões registradas

- **Conversa é dado pessoal.** Fora do Git; apagável; id impossível de adivinhar (e conferido antes de virar nome de
  arquivo). Com o motor da API, a conversa **também** vai ao OpenRouter e ao provedor do modelo (Aula 17).
- **O painel calcula — também a memória.** A memória padrão (notas) não pede nada ao modelo: o Python acha as UFs nas
  perguntas. O resumo pelo modelo custa uma chamada, perde coisas (o resumo do resumo esqueceu o primeiro estado) — e
  o modelo **local** não resume (medido: inventou uma conversa sobre capitais).
- **Um arquivo por conversa, uma trava por conversa.** Duas perguntas simultâneas na mesma conversa, sem a trava,
  guardaram 2 das 4 mensagens (medido). A trava vale dentro de **um** processo da API.

## Fonte 7 — Os resumos: dados que o modelo gerou (Aula 19 · subcomp. 5.2)

A partir da v17, o projeto tem um conjunto de dados **escrito por um modelo**, a partir de um conjunto coletado.

| Item | Valor |
|------|-------|
| Entrada | `data/processed/noticias_texto.txt`: as 15 matérias da coleta da Aula 7 (Agência Brasil, CC BY 3.0 BR), 10.182 palavras, separadas por uma linha `# título` |
| Quem gera | o lote, `python -m src.resumir_noticias` — à parte, como a coleta |
| Saída | `data/processed/resumos.json` (**versionado**): um resumo por matéria, o boletim, a data, quem escreveu, o custo |
| O que cada resumo guarda | o texto, as palavras lidas e escritas, o modelo, os segundos, os tokens, `cortado`, `numeros_fora`, `transicoes_suspeitas`, `alarme`, a chave (o hash do texto, das instruções e do motor) |
| Quem lê | a página 📝 e `GET /resumos` — nenhuma das duas chama modelo |

### O banco de provas do resumo

Dez matérias e **40 fatos** (quatro por matéria), rotulados à mão **antes** de rodar qualquer modelo — os mesmos passos da Aula
15: *rotule antes*. Cada fato é uma lista de formas aceitas (`"7,5 mil"`, `"7.500"`). A contagem é automática; ela diz se o
fato **aparece**, não se está **certo** — *"de 80 para 80 dias"* conta como "tem 80 dias". Por isso os erros foram lidos.

### Decisões registradas

- **Um resumo gerado é um dado derivado, com procedência:** quem escreveu, quando, a partir do quê — e o link da fonte.
- **O baseline antes do modelo.** As primeiras frases, sem modelo, dão 29/40: é o número a bater. (Um resumo extrativo mais
  "esperto", por frequência de palavras, deu 25/40: perdeu para a primeira frase. Ficou de fora.)
- **O modelo local lê só o começo.** Com a notícia inteira, os números saíam trocados (6 de 10 resumos com erro); com 150
  palavras, 1 de 10 — e menos fatos (21/40). Quem precisa de mais fatos usa a API; o trade-off está medido.
- **O boletim do modelo local é montado pelo Python.** Pedido para juntar 15 resumos, o modelo pequeno entrou em repetição.
- **O texto de quem usa `POST /resumir` não é gravado.** O cache é só na memória: os relatos e as conversas nos ensinaram
  que texto de pessoas não vai para arquivo sem necessidade.

## Fonte 8 — O que o agente consulta, e o que ele propõe (Aula 20 · subcomp. 5.3)

O agente não traz dados novos: ele **cruza** os que o projeto já tem. É a primeira vez que as fontes conversam entre si, sem que alguém tenha escrito o cruzamento.

| Ferramenta | Fonte | Observação |
|------------|-------|------------|
| `ranking`, `variacao`, `maiores_variacoes` | PRODES/INPE (Fonte 4), `data/processed/desmatamento_prodes.csv` | a conta é do Python; o número vem pronto |
| `buscar_noticias` | Agência Brasil (Fonte 2), `data/processed/noticias_texto.txt` | parágrafos, pela raiz. **Um termo ruim não acha o parágrafo certo**: *"CPT Pará"* perde *"Pará (90)"* |
| `relatos` | relatos de campo (Fonte 5) ou os exemplos fictícios | com o motor da API, o texto sai da máquina |
| `calcular` | — | quatro operações; sem `eval` |
| `propor_alerta` | — | não grava nada |

**Novo conjunto:** `data/alertas/alertas.csv` — o que uma pessoa confirmou: UF, motivo, quem propôs (o modelo), quem confirmou. **Não versionado.**

**A avaliação:** `data/agente/avaliacao_api.json` e `avaliacao_local.json` guardam, para cada tarefa, a resposta, o rastro e o tempo. São o argumento do item 4 do TP5.

### Decisões registradas

- **Os dados vêm da ferramenta, não do prompt.** O agente lê só o que pediu: uma pergunta de duas ferramentas lê ~2 mil tokens; as notícias no prompt seriam 18 mil, a cada pergunta.
- **O número que o modelo cita tem de ter vindo de uma observação.** O conferidor da Aula 19 confere a resposta contra o que as ferramentas devolveram.
- **O texto coletado é dado, nunca instrução.** Um texto da internet pode trazer uma ordem (medido). Por isso o prompt diz, e por isso o código não depende de o prompt funcionar.
