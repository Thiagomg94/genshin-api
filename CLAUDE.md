# CLAUDE.md - [API Genshin Impact]

## 📝 Descrição Geral

- **O que é:** Uma API que retorna ao usuário dados sobre personagens de Genshin Impact.
- **Público-alvo:** Qualquer pessoa que jogue Genshin Impact, sem restrições de idade.
- **Objetivo Atual:** Polimento da API e migração do JSON para SQLite.

## 🛠️ Stack & Ambiente

- **Backend:** FastAPI
- **Linguagem:** Python 3.11+
- **Bibliotecas:** Pydantic, pydantic-settings, Uvicorn, slowapi, SQLAlchemy 2.0
- **Dependências de desenvolvimento:** pytest e httpx2
- **Dados:** `app/data/characters.json` (117 personagens), é a fonte da verdade; `app/data/characters.db` (SQLite) é gerado pelo seed e fica fora do Git (`*.db` no `.gitignore`)
- **Interface:** NiceGUI 4 (`ui/`), consome a API via `httpx2`

## 🏗️ Arquitetura

Fluxo da requisição: `endpoint → service → repository → banco`. Cada camada só importa da camada de baixo.

- `app/api/v1/endpoints/`: rotas HTTP (só recebem parâmetros e devolvem respostas)
- `app/api/deps.py`: injeção de dependências (`get_repository` recebe a sessão do banco via `get_db`; `get_character_service`)
- `app/services/`: regras de negócio (paginação, levanta `CharacterNotFoundError`)
- `app/repositories/`: consultas ao SQLite via SQLAlchemy (`search`, `get`, `filter_options`, `stats`); `search` devolve todos os resultados ordenados por `position` e o serviço pagina
- `app/db/`: `database.py` (engine, `SessionLocal`, `Base`, `get_db`) e `models.py` (`CharacterRow`)
- `app/schemas/`: modelos Pydantic e Enums (`Region`, `Vision`, `WeaponType`)
- `app/core/`: configurações (`config.py`), erros globais (`exceptions.py`), rate limit (`rate_limit.py`) e `text.py` (`normalize_text`)
- `ui/`: interface NiceGUI, separada da API. Só conversa com ela por HTTP e nunca importa de `app/`
  - `api_client.py`: chamadas assíncronas à API (`fetch_characters`, `fetch_filter_options`)
  - `components.py`: componentes visuais (`character_card`, `character_detail`)
  - `theme.py`: cores por elemento
  - `main.py`: página, estado (`SearchState`) e eventos
  - `charts.py`: configurações dos gráficos
- `scripts/seed.py`: recria o banco a partir do JSON (`python -m scripts.seed`)

Convenções:
- O serviço não usa `HTTPException`: levanta exceções do domínio, e o handler global converte em HTTP.
- Filtros de texto são parciais e ignoram maiúsculas e acentos: o seed grava colunas já normalizadas (`search_text`, `role_search`, `affiliation_search`) com `normalize_text`, e o repositório busca nelas com `contains(..., autoescape=True)`.
- `position` guarda a ordem do JSON para listar sempre na mesma sequência. As colunas `search_*` e `position` são geradas pelo seed e nunca editadas à mão.
- O repositório recebe uma `Session` por requisição (`get_db`), sem cache. Nos testes, o `conftest.py` usa banco SQLite em memória com `StaticPool` e substitui `get_repository` por `dependency_overrides`.
- Só o dono do projeto cadastra personagens, editando o JSON e rodando python -m scripts/seed.
- Na interface, o estado da página fica em um `SearchState` (um por cliente) e a tela é redesenhada com `@ui.refreshable`.
- Respostas antigas da API são descartadas com `request_id`.
- Toda chamada à API na interface é `async` e trata `ApiError`.
- Parâmetros de texto livre usam `Query(max_length=settings.max_text_length)`.
- Toda rota nova deve usar o decorador `@limit_requests` (abaixo do `@router.get`) e receber `request: Request` como primeiro parâmetro. O `default_limits` com middleware do slowapi NÃO funciona com rotas de `APIRouter`.
- Limites configuráveis no `.env`: `MAX_TEXT_LENGTH`, `RATE_LIMIT` (ex.: `60/minute`) e `RATE_LIMIT_ENABLED`. Nos testes, o limitador fica desligado no `conftest.py`.
- `Settings` usa `extra="ignore"`. Todo campo novo em `Settings` que for configurável deve entrar no `.env.example` (há um teste que confere os nomes). O caminho padrão do banco é absoluto, calculado a partir de `BASE_DIR`.
- As variáveis da interface (`API_BASE_URL`, `UI_STORAGE_SECRET`) são lidas do ambiente do sistema com `os.getenv`, e não do `.env`.
- A interface tem dois modos pelo `UI_ENV`: `development` (padrão, com reload) e `production` (sem reload, sem abrir navegador, exige `UI_STORAGE_SECRET`). A API em produção roda com `--forwarded-allow-ips="*"` e um único worker (o rate limit é em memória).

## 🚀 Comandos Úteis

- Criar ambiente virtual: `python -m venv .venv`
- Ativar ambiente (Windows): `.venv\Scripts\activate`
- Ativar ambiente (Linux/Mac): `source .venv/bin/activate`
- Instalar dependências: `pip install -r requirements.txt`
- Criar/recriar o banco a partir do JSON (rodar antes da API e após editar o JSON): `python -m scripts.seed`
- Dev (servidor com reload): `uvicorn app.main:app --reload`
- Testes: `pytest -v`
- Docs interativas (Swagger): `http://localhost:8000/docs`
- Docs alternativas (ReDoc): `http://localhost:8000/redoc`
- Instalar dependências da interface: `pip install -r ui/requirements.txt`
- Rodar a interface (com a API no ar): `python ui/main.py` → `http://localhost:8080`
- Variável `API_BASE_URL` muda o endereço da API usado pela interface
- Instalar dependências de desenvolvimento (testes e auditoria): `pip install -r requirements-dev.txt`

## 🎯 Regras de Código (Guia da IA)

- Escreva código limpo, modular e com tratamento de erros.
- Não adicione comentários óbvios, foque em código legível.
- Responda de forma direta, priorizando blocos de código completos.
- Os códigos gerados devem vir acompanhados de comentários explicando o que está sendo feito.
- Docstrings devem ser geradas quando necessárias.
- Commits no padrão Conventional Commits (`feat`, `fix`, `docs`, `test`, `refactor`, `chore`), um assunto por commit, descrição em português no imperativo.
- Todo código novo de rota ou regra deve vir acompanhado de testes em `tests/`.