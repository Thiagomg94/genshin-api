# API Genshin Impact

[![CI](https://github.com/Thiagomg94/genshin-api/actions/workflows/ci.yml/badge.svg)](https://github.com/Thiagomg94/genshin-api/actions/workflows/ci.yml)

API REST que retorna informações sobre os personagens de **Genshin Impact**, com filtros, busca, paginação e estatísticas, acompanhada de uma **interface visual** que consome a API.

Desenvolvida em Python com FastAPI, SQLAlchemy (SQLite) e NiceGUI.

> ⚠️ **Projeto de fã, sem fins lucrativos.** Não é afiliado, patrocinado nem endossado pela HoYoverse (COGNOSPHERE). *Genshin Impact* e seus nomes, personagens e demais elementos são marcas e propriedade de seus respectivos donos.

---

## Funcionalidades

**API**
- Listagem de personagens com **filtros combináveis**: região, elemento, tipo de arma, raridade, função de combate e afiliação
- **Busca parcial** por nome ou título, que ignora maiúsculas e acentos
- **Paginação** com total de resultados (`total`, `limit`, `offset`)
- Rota com os **valores disponíveis** para cada filtro
- Rota de **estatísticas** do catálogo (por região, elemento, arma e raridade)
- Busca de um personagem por `id`
- Rota `/health` que verifica se a API consegue ler o banco
- Validação das entradas, limite de tamanho nos textos e **limite de requisições por IP**
- Documentação interativa gerada automaticamente (Swagger e ReDoc)

**Interface visual**
- Cartões com cor por elemento e estrelas de raridade
- Filtros, busca e paginação
- Janela com os detalhes de cada personagem
- Página de **estatísticas com gráficos**
- Tema escuro, que fica salvo entre as páginas

---

## Tecnologias

- **Python 3.14**: versão usada no desenvolvimento e no CI (versões anteriores não foram testadas)
- **FastAPI** e **Uvicorn**: API e servidor
- **Pydantic** e **pydantic-settings**: validação de dados e configurações
- **SQLAlchemy 2.0 + SQLite**: banco de dados
- **slowapi**: limite de requisições
- **NiceGUI**: interface visual
- **pytest** e **httpx2**: testes
- **GitHub Actions**: integração contínua (testes e auditoria de dependências)
- **Dependabot** e **pip-audit**: manutenção e segurança das dependências

---

## Arquitetura

A requisição segue um fluxo em camadas, e cada camada só importa da camada de baixo:

```text
endpoint  →  service  →  repository  →  banco de dados (SQLite)
```

| Camada | Responsabilidade |
|---|---|
| `endpoints` | recebem os parâmetros HTTP e devolvem a resposta |
| `services` | regras de negócio (paginação, erros do domínio) |
| `repositories` | consultas ao banco e filtros |
| `schemas` | modelos Pydantic e Enums |
| `db` | conexão e tabela do banco |
| `core` | configurações, erros globais, logs, limite de requisições e utilitários |

Os dados vivem em `app/data/characters.json` (a **fonte da verdade**). Um script gera o banco SQLite a partir dele, e a API consulta o banco.

### Estrutura de pastas

```text
genshin-api/
├── .github/
│   ├── workflows/
│   │   └── ci.yml                   # CI: testes e auditoria de dependências
│   └── dependabot.yml               # atualizações automáticas de dependências
├── app/
│   ├── main.py                      # ponto de entrada da API
│   ├── api/
│   │   ├── deps.py                  # injeção de dependências
│   │   ├── health.py                # rota /health
│   │   └── v1/
│   │       ├── router.py            # agrupa as rotas da v1
│   │       └── endpoints/
│   │           └── characters.py    # rotas de personagens
│   ├── core/
│   │   ├── config.py                # configurações (pydantic-settings)
│   │   ├── exceptions.py            # exceções e handlers globais
│   │   ├── logging_config.py        # configuração dos logs
│   │   ├── rate_limit.py            # limite de requisições
│   │   └── text.py                  # normalização de texto (sem acentos)
│   ├── data/
│   │   ├── characters.json          # dados dos personagens (fonte da verdade)
│   │   └── characters.db            # banco SQLite (gerado pelo seed, fora do Git)
│   ├── db/
│   │   ├── database.py              # engine, sessão e get_db
│   │   └── models.py                # tabela de personagens
│   ├── repositories/
│   │   └── character_repository.py  # consultas e filtros
│   ├── schemas/
│   │   └── character.py             # modelos Pydantic e Enums
│   └── services/
│       └── character_service.py     # regras de negócio
├── scripts/
│   └── seed.py                      # cria o banco a partir do JSON
├── tests/
│   ├── conftest.py                  # fixtures (banco em memória e client)
│   ├── test_characters.py           # testes das rotas
│   ├── test_config.py               # testes das configurações
│   ├── test_health.py               # testes do /health
│   ├── test_logging.py              # testes dos logs
│   ├── test_rate_limit.py           # testes do limite de requisições
│   ├── test_repository.py           # testes do repositório
│   └── test_text.py                 # testes da normalização de texto
├── ui/
│   ├── main.py                      # páginas e eventos da interface
│   ├── api_client.py                # chamadas assíncronas à API
│   ├── components.py                # cartão e janela de detalhe
│   ├── charts.py                    # configuração dos gráficos
│   ├── layout.py                    # cabeçalho, tema e largura máxima
│   ├── theme.py                     # cores por elemento e raridade
│   └── requirements.txt             # dependências da interface
├── .env.example
├── .gitignore
├── CLAUDE.md
├── LICENSE
├── README.md
├── requirements.txt                 # dependências da API
└── requirements-dev.txt             # testes e auditoria
```

---

## Como executar

### Pré-requisitos
- Python 3.14 (ver a seção Tecnologias)
- Git

### 1. Clonar e preparar o ambiente

```bash
git clone https://github.com/Thiagomg94/genshin-api.git
cd genshin-api

python -m venv .venv

# Windows
.venv\Scripts\activate
# Linux/Mac
source .venv/bin/activate

pip install -r requirements.txt
```

### 2. Configurar o ambiente

Copie o `.env.example` para `.env` e ajuste os valores, se quiser (os padrões já funcionam):

```bash
cp .env.example .env     # no Windows (PowerShell): Copy-Item .env.example .env
```

### 3. Criar o banco de dados

```bash
python -m scripts.seed
```

Esse comando lê `app/data/characters.json` e recria o banco. Rode-o de novo sempre que editar o JSON.

### 4. Subir a API

```bash
uvicorn app.main:app --reload
```

- API: `http://localhost:8000`
- Documentação interativa (Swagger): `http://localhost:8000/docs`
- Documentação alternativa (ReDoc): `http://localhost:8000/redoc`

---

## Interface visual

A interface é uma aplicação separada, que consome a API pelo HTTP. **A API precisa estar no ar antes.**

Em um segundo terminal, com o ambiente virtual ativado:

```bash
pip install -r ui/requirements.txt
python ui/main.py
```

Abra `http://localhost:8080`. As variáveis da interface estão na seção [Configuração](#configuração).

Exemplo no PowerShell, apontando para outra porta da API:

```powershell
$env:API_BASE_URL = "http://localhost:9000/api/v1"
python ui/main.py
```

---

## Endpoints

Todas as rotas da versão 1 ficam sob `/api/v1`.

| Método | Rota | Descrição |
|---|---|---|
| `GET` | `/` | Verifica se a API está no ar |
| `GET` | `/health` | Verifica se a API consegue ler o banco (`200` ou `503`) |
| `GET` | `/api/v1/characters` | Lista personagens (filtros e paginação) |
| `GET` | `/api/v1/characters/filters` | Valores disponíveis para cada filtro |
| `GET` | `/api/v1/characters/stats` | Estatísticas do catálogo |
| `GET` | `/api/v1/characters/{id}` | Busca um personagem pelo `id` |

### Parâmetros de `GET /api/v1/characters`

| Parâmetro | Tipo | Descrição |
|---|---|---|
| `region` | texto | Região (ex.: `Inazuma`). Ignora maiúsculas |
| `vision` | texto | Elemento (ex.: `Cryo`) |
| `weapon_type` | texto | Tipo de arma (ex.: `Polearm`) |
| `rarity` | inteiro | Raridade: `4` ou `5` |
| `combat_role` | texto | Função de combate, busca parcial (ex.: `healer`) |
| `affiliation` | texto | Afiliação, busca parcial |
| `q` | texto | Busca parcial no nome ou no título |
| `limit` | inteiro | Itens por página (padrão 10, máximo 100) |
| `offset` | inteiro | Quantos itens pular (padrão 0) |

Os filtros se combinam (E), e os de texto têm no máximo 50 caracteres (o mesmo vale para o `id`). Valores inválidos retornam `422`, um `id` inexistente retorna `404` e o excesso de requisições retorna `429`.

### Exemplos

```bash
# Personagens de Inazuma do elemento Cryo
curl "http://localhost:8000/api/v1/characters?region=Inazuma&vision=Cryo"

# Busca por nome, com paginação
curl "http://localhost:8000/api/v1/characters?q=kamisato&limit=5&offset=0"

# Um personagem específico
curl "http://localhost:8000/api/v1/characters/hu-tao"

# Estatísticas
curl "http://localhost:8000/api/v1/characters/stats"
```

Formato da listagem (valores ilustrativos):

```json
{
  "total": 117,
  "limit": 10,
  "offset": 0,
  "characters": [
    {
      "id": "exemplo",
      "name": "Nome",
      "title": "Título",
      "vision": "Pyro",
      "weapon_type": "Polearm",
      "rarity": 5,
      "combat_role": "Main DPS",
      "region": "Liyue",
      "constellation": "Nome da constelação",
      "affiliation": "Afiliação",
      "description": "Descrição do personagem."
    }
  ]
}
```

Formato das estatísticas (cada grupo é uma lista na ordem do jogo; categorias sem personagens aparecem com contagem 0):

```json
{
  "total": 117,
  "by_region": [{"label": "Mondstadt", "count": 25}, {"label": "Liyue", "count": 22}],
  "by_vision": [{"label": "Anemo", "count": 19}],
  "by_weapon_type": [{"label": "Sword", "count": 25}],
  "by_rarity": [{"label": "4", "count": 51}, {"label": "5", "count": 66}]
}
```

Formato do `/health`: `{"status": "ok"}` com `200`, ou `{"status": "unavailable"}` com `503` (banco ausente, sem tabelas ou vazio). O motivo detalhado vai só para o log. Essa rota não tem limite de requisições, para a hospedagem poder consultá-la com frequência.

---

## Cadastro de personagens

Os personagens são cadastrados editando `app/data/characters.json`. Depois de qualquer alteração, recrie o banco:

```bash
python -m scripts.seed
```

O seed valida cada personagem antes de tocar no banco: se houver um erro no JSON, o banco anterior continua intacto. A API não tem rotas de escrita.

---

## Configuração

### Variáveis da API

A API lê o arquivo `.env`:

```bash
cp .env.example .env        # Windows (PowerShell): Copy-Item .env.example .env
```

| Variável | Padrão | Descrição |
|---|---|---|
| `APP_NAME` | `Genshin Impact API` | Nome da aplicação |
| `APP_VERSION` | `0.1.0` | Versão da aplicação |
| `APP_DESCRIPTION` | `API que retorna dados de personagens de Genshin Impact.` | Descrição exibida na documentação |
| `APP_VERSION_API` | `/api/v1` | Prefixo das rotas |
| `DATABASE_URL` | `sqlite:///app/data/characters.db` (caminho absoluto calculado) | Endereço do banco de dados (opcional) |
| `MAX_TEXT_LENGTH` | `50` | Tamanho máximo dos parâmetros de texto e do `id` |
| `RATE_LIMIT` | `60/minute` | Limite de requisições por IP (ex.: `10/second`, `1000/hour`) |
| `RATE_LIMIT_INTERNAL` | `600/minute` | Limite do balde da interface (ver [Segurança](#segurança)) |
| `RATE_LIMIT_ENABLED` | `true` | Liga ou desliga o limite de requisições |
| `INTERNAL_API_KEY` | *(vazio)* | Segredo que identifica a interface perante a API. Defina só no `.env` real e na hospedagem, nunca no `.env.example` |
| `LOG_LEVEL` | `INFO` | `DEBUG`, `INFO`, `WARNING`, `ERROR` ou `CRITICAL` |

Chaves desconhecidas no `.env` são ignoradas, e um teste garante que todo item ativo de `.env.example` corresponde a um campo de configuração.

### Variáveis da interface

A interface lê **variáveis de ambiente do sistema**, não o `.env`.

| Variável | Padrão | Descrição |
|---|---|---|
| `API_BASE_URL` | `http://localhost:8000/api/v1` | Endereço da API |
| `INTERNAL_API_KEY` | *(vazio)* | Mesmo valor do `INTERNAL_API_KEY` da API. Sem ele, a interface cai no limite comum por IP |
| `UI_ENV` | `development` | `production` desliga o reload e a abertura do navegador e exige `UI_STORAGE_SECRET` |
| `UI_HOST` | `127.0.0.1` (dev) / `0.0.0.0` (produção) | Interface de rede em que a interface escuta |
| `PORT` | `8080` | Porta da interface |
| `UI_STORAGE_SECRET` | `dev-only-change-me` (só dev) | Segredo que assina o cookie. **Obrigatório em produção** |
| `LOG_LEVEL` | `INFO` | Nível de log da interface |

Para gerar um segredo aleatório (serve para `UI_STORAGE_SECRET` e `INTERNAL_API_KEY`):

```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

---

## Execução em produção

### API

```bash
python -m scripts.seed   # gera o banco a partir do JSON (uma vez, ou após editar o JSON)
uvicorn app.main:app --host 0.0.0.0 --port 8000 --proxy-headers --forwarded-allow-ips="*"
```

- Sem `--reload`: o recarregamento automático é só para desenvolvimento.
- `--proxy-headers` e `--forwarded-allow-ips="*"`: atrás do proxy de uma hospedagem, o Uvicorn só confia no IP real do cliente se for configurado assim. Sem isso, todos os usuários parecem ter o mesmo IP e **dividem o mesmo limite de requisições**. Use `"*"` apenas quando a API só for acessível pelo proxy da plataforma.
- **Use um único worker**: o contador do limite de requisições fica em memória, e vários workers teriam contadores separados.
- Use `/health` como verificação de saúde da plataforma.

### Interface

```powershell
# PowerShell
$env:UI_ENV = "production"
$env:UI_STORAGE_SECRET = "<segredo aleatório>"
$env:INTERNAL_API_KEY = "<mesmo valor definido na API>"
$env:API_BASE_URL = "https://<endereço-da-api>/api/v1"
python ui/main.py
```

```bash
# Linux / macOS
UI_ENV=production UI_STORAGE_SECRET="<segredo>" INTERNAL_API_KEY="<segredo da API>" \
API_BASE_URL="https://<endereço-da-api>/api/v1" python ui/main.py
```

Em produção, a interface se recusa a iniciar sem `UI_STORAGE_SECRET`.

### HTTPS

A API e a interface não terminam TLS por conta própria. O HTTPS é fornecido pela plataforma de hospedagem (proxy reverso), que repassa as requisições ao Uvicorn por HTTP interno.

---

## Logs

- Formato: `data/hora NÍVEL módulo: mensagem`, com nível definido por `LOG_LEVEL`.
- A API registra personagem não encontrado (`INFO`) e limite de requisições excedido (`WARNING`, com IP e rota). Erros inesperados (500) são registrados com traceback pelo Uvicorn.
- A interface registra a causa real quando a API não responde (timeout, conexão recusada) ou responde com erro.
- **Privacidade:** o IP é dado pessoal (LGPD), então só é registrado no evento de segurança do limite de requisições. Segredos, o cabeçalho `X-API-Key` e a URL completa do banco nunca vão para os logs.
- **Injeção de log:** todo valor vindo do usuário (id, caminho da URL) é registrado com `%r`, que escapa quebras de linha e impede que um visitante forje linhas falsas no log. Há teste cobrindo isso.

---

## CORS

O CORS **não está configurado de propósito**. A interface NiceGUI roda no servidor e chama a API de lá, não pelo navegador, então a política de mesma origem não se aplica. Habilitar CORS sem necessidade só ampliaria a superfície de ataque.

Se um dia um front-end de navegador (React, Vue, página estática) consumir a API diretamente, será preciso adicionar `CORSMiddleware` do FastAPI com a lista **explícita** de origens permitidas, nunca `*` com credenciais.

---

## Migrações de banco

Não há ferramenta de migração (Alembic) porque **o banco é só leitura e descartável**: o arquivo `app/data/characters.json` é a fonte da verdade, e o SQLite é gerado a partir dele.

- Para mudar dados: edite o JSON e rode `python -m scripts.seed`.
- Para mudar a estrutura: altere `app/db/models.py` e rode `python -m scripts.seed`, que apaga e recria as tabelas.
- O arquivo `.db` não é versionado (`*.db` no `.gitignore`); em produção, o seed roda na montagem da imagem ou antes de iniciar a API.

**Quando adotar Alembic:** se a API passar a receber dados escritos por usuários (cadastro, favoritos, contas), recriar o banco apagaria esses dados. Nesse ponto as migrações versionadas passam a ser necessárias.

---

## Testes

Para rodar os testes, instale as dependências de desenvolvimento:

```bash
pip install -r requirements-dev.txt
pytest -v
```

Os testes usam um banco SQLite **em memória**, então não tocam no banco real. A suíte cobre as rotas, o repositório, as configurações, o `/health`, os logs (inclusive a tentativa de injeção de log), o limite de requisições e a normalização de texto.

A interface não tem testes automatizados: atualizações das suas dependências são conferidas manualmente.

### Integração contínua

O workflow `.github/workflows/ci.yml` roda a cada push na `main`, a cada pull request e toda segunda-feira:

| Job | O que faz |
|---|---|
| **Testes** | Instala as dependências, valida o JSON e gera o banco (`python -m scripts.seed`) e roda o `pytest` |
| **Auditoria de dependências** | Roda `pip-audit` na API e na interface |

---

## Segurança

- **Dependências:** versões fixadas com `==` em `requirements.txt`, `requirements-dev.txt` e `ui/requirements.txt`.
- **Auditoria:** o CI roda `pip-audit` a cada mudança e toda semana. Nenhuma vulnerabilidade conhecida na API. Na interface, há uma exceção documentada (ver abaixo).
- **Dependabot:** `.github/dependabot.yml` verifica semanalmente as dependências da API (`/`), da interface (`/ui`) e das actions do GitHub, e abre pull requests de atualização (as pequenas são agrupadas).
- **Entrada:** filtros de texto e `id` limitados por `MAX_TEXT_LENGTH`, `limit` entre 1 e 100, `offset` não negativo, enumerações validadas pelo Pydantic e busca com escape (`autoescape=True`).
- **Abuso:** limite de requisições por IP em todas as rotas de dados (`RATE_LIMIT`). Como a interface chama a API pelo servidor, ela se identifica com o cabeçalho `X-API-Key` e usa um balde próprio e maior (`RATE_LIMIT_INTERNAL`); sem a chave certa, vale o limite comum. A comparação da chave é em tempo constante.
- **Logs:** valores do usuário escapados (`%r`), IP só no evento de limite excedido e nenhum segredo registrado.
- **Segredos:** `.env` fora do Git, `UI_STORAGE_SECRET` obrigatório em produção e `INTERNAL_API_KEY` só em variáveis de ambiente.
- **Escrita:** a API não tem rotas de escrita; os dados só mudam pelo JSON e pelo seed.

### Exceção na auditoria da interface: `orjson`

O `orjson 3.13.0`, dependência do NiceGUI, tem 4 avisos (PYSEC-2026-4403, 4404, 4405 e 4406) **sem versão corrigida publicada**, e voltar a uma versão anterior não resolve. A auditoria da interface ignora apenas esses 4 IDs (`--ignore-vuln`), e qualquer outro aviso continua falhando o CI. A API **não usa** o `orjson`. O pacote está listado em `ui/requirements.txt` para o Dependabot avisar quando houver correção. A revisão dessa decisão está registrada na [aba Issues](https://github.com/Thiagomg94/genshin-api/issues) (prazo: 15/01/2027).

Para auditar manualmente:

```bash
pip install -r requirements-dev.txt
pip-audit -r requirements.txt
pip-audit -r ui/requirements.txt --ignore-vuln PYSEC-2026-4403 --ignore-vuln PYSEC-2026-4404 --ignore-vuln PYSEC-2026-4405 --ignore-vuln PYSEC-2026-4406
```

---

## Status do projeto

- [x] API com filtros, busca, paginação e estatísticas
- [x] Interface NiceGUI com gráficos e tema escuro
- [x] Validação de entrada e limite de requisições
- [x] Banco SQLite com SQLAlchemy
- [x] Dependências fixadas, `pip-audit` e Dependabot
- [x] Variáveis de ambiente, modo produção e logs
- [x] `/health` e logs protegidos contra injeção
- [x] Integração contínua (testes e auditoria)
- [ ] Publicação online

---

## Licença

Distribuído sob a licença **MIT**. Veja o arquivo [LICENSE](LICENSE) para mais detalhes.

---

## Autor

Desenvolvido por **Thiago**, como projeto de estudo e portfólio.