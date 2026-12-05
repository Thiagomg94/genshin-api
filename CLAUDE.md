# CLAUDE.md - [API Genshin Impact]

## 📝 Descrição Geral

- **O que é:** Uma API que retorna ao usuário dados sobre personagens de Genshin Impact, com uma interface visual que a consome.
- **Público-alvo:** Qualquer pessoa que jogue Genshin Impact, sem restrições de idade.
- **Objetivo Atual:** API (sobre SQLite) e interface NiceGUI funcionais, com limites de entrada e de requisições, layout compartilhado, dependências fixadas, variáveis de ambiente, modo produção e logs. Agora: documentar decisões no README (CORS e migrações), concluir `pip-audit`/Dependabot e publicar online (ver Roteiro).

## 🛠️ Stack & Ambiente

- **Backend:** FastAPI
- **Linguagem:** Python 3.11+
- **Bibliotecas:** Pydantic, pydantic-settings, Uvicorn, slowapi, SQLAlchemy 2.0 (versões fixadas com `==` em `requirements.txt`)
- **Interface:** NiceGUI 4 (`ui/`), consome a API via `httpx2`
- **Testes:** pytest e httpx2 (em `requirements-dev.txt`, junto com `pip-audit`)
- **Dados:** `app/data/characters.json` (117 personagens) é a fonte da verdade; `app/data/characters.db` (SQLite) é gerado pelo seed e fica fora do Git (`*.db` no `.gitignore`)

## 🏗️ Arquitetura

Fluxo da requisição: `endpoint → service → repository → banco`. Cada camada só importa da camada de baixo.

- `app/api/v1/endpoints/`: rotas HTTP (só recebem parâmetros e devolvem respostas)
- `app/api/deps.py`: injeção de dependências (`get_repository` recebe a sessão do banco via `get_db`; `get_character_service`)
- `app/services/`: regras de negócio (paginação, levanta `CharacterNotFoundError`)
- `app/repositories/`: consultas ao SQLite via SQLAlchemy (`search`, `get`, `filter_options`, `stats`); `search` devolve todos os resultados ordenados por `position` e o serviço pagina
- `app/db/`: `database.py` (engine, `SessionLocal`, `Base`, `get_db`) e `models.py` (`CharacterRow`)
- `app/schemas/`: modelos Pydantic e Enums (`Region`, `Vision`, `WeaponType`)
- `app/core/`: configurações (`config.py`), erros globais (`exceptions.py`), rate limit (`rate_limit.py`), logs (`logging_config.py`) e `text.py` (`normalize_text`)
- `scripts/seed.py`: recria o banco a partir do JSON (`python -m scripts.seed`)
- Rotas da v1 ficam sob `/api/v1`: `GET /characters`, `GET /characters/filters`, `GET /characters/stats`, `GET /characters/{id}` (rotas fixas sempre antes de `/{id}`). A listagem responde `{total, limit, offset, characters}`
- `ui/`: interface NiceGUI, separada da API. Só conversa com ela por HTTP e nunca importa de `app/`
  - `api_client.py`: chamadas assíncronas à API (`fetch_characters`, `fetch_filter_options`, `fetch_stats`)
  - `components.py`: componentes visuais (`character_card`, `character_detail`)
  - `charts.py`: configurações dos gráficos ECharts (`bar_options`, `donut_options`)
  - `layout.py`: `setup_page()` (tema persistente, largura máxima de 1200 px e cabeçalho compartilhado)
  - `theme.py`: cores por elemento e por raridade
  - `main.py`: páginas (`/` e `/estatisticas`), estado (`SearchState`) e eventos

Convenções:
- O serviço não usa `HTTPException`: levanta exceções do domínio, e o handler global converte em HTTP.
- Filtros de texto são parciais e ignoram maiúsculas e acentos: o seed grava colunas já normalizadas (`search_text`, `role_search`, `affiliation_search`) com `normalize_text`, e o repositório busca nelas com `contains(..., autoescape=True)`.
- `position` guarda a ordem do JSON para listar sempre na mesma sequência. As colunas `search_*` e `position` são geradas pelo seed e nunca editadas à mão.
- Só o dono do projeto cadastra personagens, editando o JSON e rodando `python -m scripts.seed` (sem endpoints de escrita). Se um dia houver escrita, proteger com API key via `Depends`.
- O repositório recebe uma `Session` por requisição (`get_db`), sem cache. Nos testes, o `conftest.py` usa banco SQLite em memória com `StaticPool` e substitui `get_repository` por `dependency_overrides`.
- Na interface, o estado da página fica em um `SearchState` (um por cliente) e a tela é redesenhada com `@ui.refreshable`.
- Respostas antigas da API são descartadas com `request_id`.
- Toda chamada à API na interface é `async` e trata `ApiError`.
- Toda página da interface começa chamando `setup_page()`. O tema escuro fica em `app.storage.user` (exige `storage_secret` no `ui.run`, lido de `UI_STORAGE_SECRET`; o padrão `dev-only-change-me` serve só em desenvolvimento). A pasta `.nicegui/` fica no `.gitignore`.
- Segurança está no servidor: validar e limitar entradas na API, nunca confiar na interface.
- Parâmetros de texto livre usam `Query(max_length=settings.max_text_length)`.
- Toda rota nova deve usar o decorador `@limit_requests` (abaixo do `@router.get`) e receber `request: Request` como primeiro parâmetro. O `default_limits` com middleware do slowapi NÃO funciona com rotas de `APIRouter`.
- Configuração: `Settings` usa `extra="ignore"` e todo campo precisa de anotação de tipo. Todo item de `.env.example` deve ser um campo de `Settings` (há teste-guarda em `tests/test_config.py`). `.env` fica fora do Git.
- Variáveis da API (`.env`): `APP_NAME`, `APP_VERSION`, `APP_DESCRIPTION`, `APP_VERSION_API`, `DATABASE_URL` (opcional), `MAX_TEXT_LENGTH`, `RATE_LIMIT`, `RATE_LIMIT_ENABLED`, `LOG_LEVEL`. Nos testes, o limitador fica desligado no `conftest.py` (que também chama `limiter.reset()`).
- Variáveis da interface (ambiente do sistema, não do `.env`): `API_BASE_URL`, `UI_ENV` (`production` desliga reload e abertura do navegador e exige `UI_STORAGE_SECRET`), `UI_HOST`, `PORT`, `UI_STORAGE_SECRET`, `LOG_LEVEL`.
- Produção da API: `uvicorn app.main:app --host 0.0.0.0 --port $PORT --proxy-headers --forwarded-allow-ips="*"` e um único worker (o contador do rate limit fica em memória). Sem `--forwarded-allow-ips`, atrás do proxy da hospedagem todos os usuários dividem o mesmo limite.
- Logs: `setup_logging(settings.log_level)` é chamado em `app/main.py` antes de criar o app. Cada módulo usa `logging.getLogger(__name__)` e `%s` nos argumentos. 404 vai em INFO e rate limit em WARNING (`rate_limit_handler`, único lugar que registra IP, por causa da LGPD). Nunca registrar segredos nem a URL completa do banco. Não criar handler genérico de 500: o Uvicorn já registra o traceback. Na interface, `api_client._get` registra a causa real antes de levantar `ApiError`. Testes de log usam `caplog`.
- CORS: não configurado de propósito, pois a interface NiceGUI chama a API pelo servidor (não pelo navegador). Se um front-end de navegador consumir a API direto, adicionar `CORSMiddleware` com origens explícitas.
- Migrações: sem Alembic. O banco é recriado por `python -m scripts.seed` a partir do JSON (que é a fonte da verdade). Se um dia houver dados escritos pela API, adotar Alembic.

## 🗺️ Roteiro (ordem combinada)

- [x] Passos 0–14: API completa (filtros, busca, paginação, `/filters`, testes)
- [x] Passo 15: interface NiceGUI (cartões, filtros, paginação, detalhe, tema escuro)
- [x] Passo 16: rota `/stats` e página `/estatisticas` com gráficos
- [x] Passo 17: limitar tamanho de `q`, `combat_role` e `affiliation` (com testes)
- [x] Passo 18: rate limiting com `slowapi`, limite configurável em `settings`
- [x] Passo 19: polimento do layout (largura máxima, cabeçalho compartilhado, tema escuro persistente entre páginas)
- [x] Passo 20: migração do JSON para SQLite com SQLAlchemy 2.0 (JSON continua sendo a fonte; seed gera o banco)
- [x] Passo 21: `pip-audit` (sem vulnerabilidades) e `.github/dependabot.yml` (conferir a aba Dependabot no GitHub)
- [x] Passo 22: checklist de produção (planilha `requisitos_api.xlsx`, é um guia): dependências fixadas, variáveis de ambiente, Uvicorn/modo produção, logs
- [ ] Passo 23: README: decisão de CORS, estratégia de migrações, execução em produção, tabela de variáveis, seção "Segurança" (pip-audit e Dependabot)
- [ ] Passo 24: publicação online (Dockerfile que roda o seed, hospedagem, HTTPS pela plataforma, API e interface como serviços separados, `UI_STORAGE_SECRET` aleatório, atenção ao tempo de cold start vs. timeout de 10 s do `api_client`)

## 🚀 Comandos Úteis

- Criar ambiente virtual: `python -m venv .venv`
- Ativar ambiente (Windows): `.venv\Scripts\activate`
- Ativar ambiente (Linux/Mac): `source .venv/bin/activate`
- Instalar dependências: `pip install -r requirements.txt` (desenvolvimento e testes: `pip install -r requirements-dev.txt`)
- Criar/recriar o banco a partir do JSON (rodar antes da API e após editar o JSON): `python -m scripts.seed`
- Dev (servidor com reload): `uvicorn app.main:app --reload`
- Testes: `pytest -v`
- Auditar dependências: `pip-audit -r requirements.txt` e `pip-audit -r ui/requirements.txt`
- Docs interativas (Swagger): `http://localhost:8000/docs`
- Docs alternativas (ReDoc): `http://localhost:8000/redoc`
- Instalar dependências da interface: `pip install -r ui/requirements.txt`
- Rodar a interface (com a API no ar): `python ui/main.py` → `http://localhost:8080`

## 🎯 Regras de Código (Guia da IA)

- Escreva código limpo, modular e com tratamento de erros.
- Não adicione comentários óbvios, foque em código legível.
- Responda de forma direta, priorizando blocos de código completos.
- Os códigos gerados devem vir acompanhados de comentários explicando o que está sendo feito.
- Docstrings devem ser geradas quando necessárias.
- Commits no padrão Conventional Commits (`feat`, `fix`, `docs`, `test`, `refactor`, `chore`), um assunto por commit, descrição em português no imperativo.
- Todo código novo de rota ou regra deve vir acompanhado de testes em `tests/`.