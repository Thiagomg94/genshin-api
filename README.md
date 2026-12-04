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

## Execução em produção

**API** (um único processo, porque o limite de requisições fica na memória):
```bash
python -m scripts.seed
uvicorn app.main:app --host 0.0.0.0 --port $PORT --proxy-headers --forwarded-allow-ips="*"
```

**Interface:**
```bash
UI_ENV=production UI_STORAGE_SECRET=<valor-aleatorio> API_BASE_URL=https://<endereco-da-api>/api/v1 python ui/main.py
```

`--forwarded-allow-ips="*"` só deve ser usado quando a API fica atrás do proxy da hospedagem, para o limite de requisições enxergar o IP real de cada visitante.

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

## Configuração (`.env`)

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

As variáveis da interface vêm do ambiente do sistema, e não do .env.
---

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

- **Somente leitura:** a API não expõe rotas de escrita
- **Validação de entrada:** Enums e tipos validados pelo Pydantic, com retorno `422` para valores inválidos
- **Textos limitados:** parâmetros de texto livre têm tamanho máximo configurável
- **Paginação limitada:** no máximo 100 itens por requisição
- **Limite de requisições por IP**, configurável, com resposta `429` ao exceder
- **Busca segura:** os caracteres especiais do SQL digitados na busca são tratados como texto comum
- **Segredos fora do código:** configurações vêm de variáveis de ambiente (`.env` e `.nicegui/` ficam fora do Git)
- **Dependências verificadas:** `pip-audit` sem vulnerabilidades conhecidas nas dependências da API e da interface

---

## Status do projeto

- [x] API com filtros, busca parcial e paginação
- [x] Rota de valores disponíveis para os filtros
- [x] Rota de estatísticas
- [x] Testes automatizados
- [x] Interface visual com NiceGUI (cartões, filtros, detalhe, gráficos e tema escuro)
- [x] Limite de tamanho dos textos e limite de requisições por IP
- [x] Migração do JSON para SQLite
- [x] Verificação de vulnerabilidades nas dependências (`pip-audit`) e Dependabot
- [ ] Publicação online (Dockerfile e deploy)

---

## Licença

Distribuído sob a licença **MIT**. Veja o arquivo [LICENSE](LICENSE) para mais detalhes.

---

## Autor

Desenvolvido por **Thiago**, como projeto de estudo e portfólio.