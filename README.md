# API Genshin Impact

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

- **Python 3.11+**
- **FastAPI** e **Uvicorn**: API e servidor
- **Pydantic** e **pydantic-settings**: validação de dados e configurações
- **SQLAlchemy 2.0 + SQLite**: banco de dados
- **slowapi**: limite de requisições
- **NiceGUI**: interface visual
- **pytest** e **httpx2**: testes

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
| `core` | configurações, erros globais, limite de requisições e utilitários |

Os dados vivem em `app/data/characters.json` (a **fonte da verdade**). Um script gera o banco SQLite a partir dele, e a API consulta o banco.

### Estrutura de pastas

```text
Projeto API Genshin Impact/
├── app/
│   ├── main.py                      # ponto de entrada da API
│   ├── api/
│   │   ├── deps.py                  # injeção de dependências
│   │   └── v1/
│   │       ├── router.py            # agrupa as rotas da v1
│   │       └── endpoints/
│   │           └── characters.py    # rotas de personagens
│   ├── core/
│   │   ├── config.py                # configurações (pydantic-settings)
│   │   ├── exceptions.py            # exceções e handlers globais
│   │   ├── rate_limit.py            # limite de requisições por IP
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
└── requirements.txt
```

---

## Como executar

### Pré-requisitos
- Python 3.11 ou superior
- Git

### 1. Clonar e preparar o ambiente

```bash
git clone https://github.com/Thiagomg94/genshin-api.git
cd <nome-do-repositorio>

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
cp .env.example .env     # no Windows: copy .env.example .env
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

Abra `http://localhost:8080`.

### Variáveis da interface

| Variável | Padrão | Descrição |
|---|---|---|
| `API_BASE_URL` | `http://localhost:8000/api/v1` | Endereço base da API usado pela interface |
| `UI_STORAGE_SECRET` | `dev-only-change-me` | Segredo do cookie da interface. **Defina um valor próprio (longo e aleatório) em produção** |
| `UI_ENV` | development | production desliga reload e abertura do navegador e exige UI_STORAGE_SECRET |
| `UI_HOST` | 127.0.0.1 (dev) / 0.0.0.0 (prod) | Endereço em que a interface escuta |
| `PORT` | 8080 | Porta da interface |

No PowerShell:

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

Os filtros se combinam (E), e os de texto têm no máximo 50 caracteres. Valores inválidos retornam `422`, e um `id` inexistente retorna `404`.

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

```bash
cp .env.example .env        # Windows (PowerShell): Copy-Item .env.example .env
```

| Variável | Padrão | Descrição |
|---|---|---|
| `DATABASE_URL` | opcional (padrão: app/data/characters.db) | Endereço do banco de dados |
| `MAX_TEXT_LENGTH` | `50` | Tamanho máximo dos parâmetros de texto |
| `RATE_LIMIT` | `60/minute` | Limite de requisições por IP (ex.: `10/second`, `1000/hour`) |
| `RATE_LIMIT_ENABLED` | `true` | Liga ou desliga o limite de requisições |
| `APP_NAME` | Genshin Impact API | Nome da aplicação |
| `APP_VERSION` | 0.1.0 | Versão da aplicação |
| `APP_DESCRIPTION` | API que retorna dados de personagens de Genshin Impact |
| `APP_VERSION_API` | /api/v1 | Versão da API |
| `LOG_LEVEL` | `INFO` | `DEBUG`, `INFO`, `WARNING`, `ERROR` ou `CRITICAL` |

Chaves desconhecidas no `.env` são ignoradas, e um teste garante que todo item de `.env.example` corresponde a um campo de configuração.

### Variáveis da interface

A interface lê **variáveis de ambiente do sistema**, não o `.env`.

| Variável | Padrão | Descrição |
|---|---|---|
| `API_BASE_URL` | `http://localhost:8000/api/v1` | Endereço da API |
| `UI_ENV` | `development` | `production` desliga o reload e a abertura do navegador |
| `UI_HOST` | `127.0.0.1` (dev) / `0.0.0.0` (produção) | Interface de rede |
| `PORT` | `8080` | Porta da interface |
| `UI_STORAGE_SECRET` | `dev-only-change-me` (só dev) | Segredo que assina o cookie. **Obrigatório em produção** |
| `LOG_LEVEL` | `INFO` | Nível de log da interface |

Para gerar um segredo aleatório:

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

### Interface

```powershell
# PowerShell
$env:UI_ENV = "production"
$env:UI_STORAGE_SECRET = "<segredo aleatório>"
$env:API_BASE_URL = "https://<endereço-da-api>/api/v1"
python ui/main.py
```

```bash
# Linux / macOS
UI_ENV=production UI_STORAGE_SECRET="<segredo>" API_BASE_URL="https://<endereço-da-api>/api/v1" python ui/main.py
```

Em produção, a interface se recusa a iniciar sem `UI_STORAGE_SECRET`.

### HTTPS

A API e a interface não terminam TLS por conta própria. O HTTPS é fornecido pela plataforma de hospedagem (proxy reverso), que repassa as requisições ao Uvicorn por HTTP interno.

## Logs

- Formato: `data/hora NÍVEL módulo: mensagem`, com nível definido por `LOG_LEVEL`.
- A API registra personagem não encontrado (`INFO`) e limite de requisições excedido (`WARNING`, com IP e rota). Erros inesperados (500) são registrados com traceback pelo Uvicorn.
- A interface registra a causa real quando a API não responde (timeout, conexão recusada).
- **Privacidade:** o IP é dado pessoal (LGPD), então só é registrado no evento de segurança do limite de requisições. Segredos e a URL completa do banco nunca vão para os logs.

## CORS

O CORS **não está configurado de propósito**. A interface NiceGUI roda no servidor e chama a API de lá, não pelo navegador, então a política de mesma origem não se aplica. Habilitar CORS sem necessidade só ampliaria a superfície de ataque.

Se um dia um front-end de navegador (React, Vue, página estática) consumir a API diretamente, será preciso adicionar `CORSMiddleware` do FastAPI com a lista **explícita** de origens permitidas, nunca `*` com credenciais.

## Migrações de banco

Não há ferramenta de migração (Alembic) porque **o banco é só leitura e descartável**: o arquivo `app/data/characters.json` é a fonte da verdade, e o SQLite é gerado a partir dele.

- Para mudar dados: edite o JSON e rode `python -m scripts.seed`.
- Para mudar a estrutura: altere `app/db/models.py` e rode `python -m scripts.seed`, que apaga e recria as tabelas.
- O arquivo `.db` não é versionado (`*.db` no `.gitignore`); em produção, o seed roda na montagem da imagem ou antes de iniciar a API.

**Quando adotar Alembic:** se a API passar a receber dados escritos por usuários (cadastro, favoritos, contas), recriar o banco apagaria esses dados. Nesse ponto as migrações versionadas passam a ser necessárias

## Testes

```bash
pytest -v
```
Para rodar os testes, instale também as dependências de desenvolvimento:

```bash
pip install -r requirements-dev.txt
```

Os testes usam um banco SQLite **em memória**, então não tocam no banco real. A suíte cobre as rotas, o repositório e a normalização de texto.

---

## Segurança

- **Dependências:** versões fixadas com `==` em `requirements.txt`, `requirements-dev.txt` e `ui/requirements.txt`.
- **Auditoria:** `pip-audit -r requirements.txt` e `pip-audit -r ui/requirements.txt` não encontraram vulnerabilidades conhecidas.
- **Dependabot:** `.github/dependabot.yml` verifica semanalmente as dependências da API (`/`) e da interface (`/ui`) e abre pull requests de atualização.
- **Entrada:** filtros de texto limitados por `MAX_TEXT_LENGTH`, enumerações validadas pelo Pydantic e busca com escape (`autoescape=True`).
- **Abuso:** limite de requisições por IP em todas as rotas (`RATE_LIMIT`).
- **Segredos:** `.env` fora do Git, `UI_STORAGE_SECRET` obrigatório em produção e nenhum segredo nos logs.
- **Escrita:** a API não tem rotas de escrita; os dados só mudam pelo JSON e pelo seed.

Para auditar manualmente:

```bash
pip install -r requirements-dev.txt
pip-audit -r requirements.txt
pip-audit -r ui/requirements.txt

---

## Status do projeto

- [x] API com filtros, busca, paginação e estatísticas
- [x] Interface NiceGUI com gráficos e tema escuro
- [x] Validação de entrada e limite de requisições
- [x] Banco SQLite com SQLAlchemy
- [x] Dependências fixadas, `pip-audit` e Dependabot
- [x] Variáveis de ambiente, modo produção e logs
- [ ] Publicação online

---

## Licença

Distribuído sob a licença **MIT**. Veja o arquivo [LICENSE](LICENSE) para mais detalhes.

---

## Autor

Desenvolvido por **Thiago**, como projeto de estudo e portfólio.