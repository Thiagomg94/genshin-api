# CLAUDE.md - [API Genshin Impact]
 
## 📝 Descrição Geral
 
- **O que é:** Uma API que retorna ao usuário dados sobre personagens de Genshin Impact, com uma interface visual que a consome.
- **Público-alvo:** Qualquer pessoa que jogue Genshin Impact, sem restrições de idade.
- **Objetivo Atual:** API (sobre SQLite) e interface NiceGUI funcionais, revisadas e com CI no GitHub Actions: limites de entrada e de requisições (com balde próprio para a interface), `/health`, logs seguros, dependências fixadas e auditadas, README final. Agora: publicar online (ver Roteiro).
- **Repositório:** https://github.com/Thiagomg94/genshin-api
 
## 🛠️ Stack & Ambiente
 
- **Backend:** FastAPI
- **Linguagem:** Python 3.14 (usado no desenvolvimento e no CI; versões anteriores não foram testadas)
- **Bibliotecas:** Pydantic, pydantic-settings, Uvicorn, slowapi, SQLAlchemy 2.0 (versões fixadas com `==` em `requirements.txt`)
- **Interface:** NiceGUI 4 (`ui/`), consome a API via `httpx2`
- **Testes:** pytest e httpx2 (em `requirements-dev.txt`, junto com `pip-audit`)
- **CI:** GitHub Actions (`.github/workflows/ci.yml`); **Dependabot** (`.github/dependabot.yml`)
- **Dados:** `app/data/characters.json` (117 personagens) é a fonte da verdade; `app/data/characters.db` (SQLite) é gerado pelo seed e fica fora do Git (`*.db` no `.gitignore`)
 
## 🏗️ Arquitetura
 
Fluxo da requisição: `endpoint → service → repository → banco`. Cada camada só importa da camada de baixo.
 
- `app/api/v1/endpoints/`: rotas HTTP (só recebem parâmetros e devolvem respostas)
- `app/api/deps.py`: injeção de dependências (`get_repository` recebe a sessão do banco via `get_db`; `get_character_service`)
- `app/api/health.py`: rota `GET /health` (fora do prefixo `/api/v1`, sem rate limit de propósito)
- `app/services/`: regras de negócio (paginação, levanta `CharacterNotFoundError`)
- `app/repositories/`: consultas ao SQLite via SQLAlchemy (`search`, `get`, `count`, `filter_options`, `stats`); `search` devolve todos os resultados ordenados por `position` e o serviço pagina
- `app/db/`: `database.py` (engine, `SessionLocal`, `Base`, `get_db`) e `models.py` (`CharacterRow`)
- `app/schemas/`: modelos Pydantic e Enums (`Region`, `Vision`, `WeaponType`)
- `app/core/`: configurações (`config.py`), erros globais (`exceptions.py`), rate limit (`rate_limit.py`), logs (`logging_config.py`) e `text.py` (`normalize_text`)
- `scripts/seed.py`: recria o banco a partir do JSON (`python -m scripts.seed`)
- Rotas da v1 ficam sob `/api/v1`: `GET /characters`, `GET /characters/filters`, `GET /characters/stats`, `GET /characters/{id}` (rotas fixas sempre antes de `/{id}`). A listagem responde `{total, limit, offset, characters}`
- `ui/`: interface NiceGUI, separada da API. Só conversa com ela por HTTP e nunca importa de `app/`
  - `api_client.py`: chamadas assíncronas à API (`fetch_characters`, `fetch_filter_options`, `fetch_stats`); envia `X-API-Key` se `INTERNAL_API_KEY` estiver definida e trata 429 com mensagem própria
  - `components.py`: componentes visuais (`character_card`, `character_detail`)
  - `charts.py`: configurações dos gráficos ECharts (`bar_options`, `donut_options`)
  - `layout.py`: `setup_page()` (tema persistente, largura máxima de 1200 px e cabeçalho compartilhado)
  - `theme.py`: cores por elemento e por raridade
  - `main.py`: páginas (`/` e `/estatisticas`), estado (`SearchState`) e eventos
 
Convenções:
- O serviço não usa `HTTPException`: levanta exceções do domínio, e o handler global converte em HTTP.
- Dependências do FastAPI usam `Annotated`: `db: Annotated[Session, Depends(get_db)]`. Nunca `Depends(...)` dentro do corpo da função, nem como valor padrão (o aviso B008 do Ruff é falso positivo, mas `Annotated` é o padrão do projeto). Em parâmetros com `Annotated` e sem padrão, a ordem importa: eles vêm antes dos parâmetros com valor padrão.
- Handlers de exceção recebem `exc: Exception` e confirmam o tipo com `isinstance` (`if not isinstance(exc, X): raise exc`), para casar com o contrato do Starlette e satisfazer o verificador de tipos.
- Filtros de texto são parciais e ignoram maiúsculas e acentos: o seed grava colunas já normalizadas (`search_text`, `role_search`, `affiliation_search`) com `normalize_text`, e o repositório busca nelas com `contains(..., autoescape=True)`.
- `position` guarda a ordem do JSON para listar sempre na mesma sequência. As colunas `search_*` e `position` são geradas pelo seed e nunca editadas à mão.
- Só o dono do projeto cadastra personagens, editando o JSON e rodando `python -m scripts.seed` (sem endpoints de escrita). Se um dia houver escrita, proteger com API key via `Depends`.
- O repositório recebe uma `Session` por requisição (`get_db`), sem cache. Nos testes, o `conftest.py` usa banco SQLite em memória com `StaticPool` e substitui `get_repository` por `dependency_overrides`. Como os testes substituem `get_repository`, conferir também subindo a API de verdade após mexer em `deps.py`.
- Na interface, o estado da página fica em um `SearchState` (um por cliente) e a tela é redesenhada com `@ui.refreshable`.
- Respostas antigas da API são descartadas com `request_id`.
- Toda chamada à API na interface é `async` e trata `ApiError`.
- Toda página da interface começa chamando `setup_page()`. O tema escuro fica em `app.storage.user` (exige `storage_secret` no `ui.run`, lido de `UI_STORAGE_SECRET`; o padrão `dev-only-change-me` serve só em desenvolvimento). A pasta `.nicegui/` fica no `.gitignore`.
- Segurança está no servidor: validar e limitar entradas na API, nunca confiar na interface.
- Todo texto vindo do usuário tem tamanho máximo: `Query(max_length=settings.max_text_length)` nos filtros e `Path(max_length=settings.max_text_length)` no `character_id`. `limit` tem `ge=1, le=100`, `offset` `ge=0`, `rarity` `ge=4, le=5`.
- Toda rota nova da API deve usar o decorador `@limit_requests` (abaixo do `@router.get`) e receber `request: Request` como primeiro parâmetro. A única exceção é `/health` (a hospedagem a consulta com frequência). O `default_limits` com middleware do slowapi NÃO funciona com rotas de `APIRouter`.
- Rate limit por balde: a chave é o IP (`get_remote_address`), exceto quando o cabeçalho `X-API-Key` traz o segredo `INTERNAL_API_KEY` (comparado com `secrets.compare_digest` sobre bytes, porque comparar `str` não ASCII levanta `TypeError`). Nesse caso o balde é `internal-ui` com limite `RATE_LIMIT_INTERNAL`. Motivo: a interface chama a API pelo servidor, e sem isso todos os visitantes da UI dividiriam o limite de um IP só. O limite é escolhido por `limit_for(key)`, que lê `settings` a cada requisição (permite `monkeypatch` nos testes).
- Configuração: `Settings` usa `extra="ignore"` e todo campo precisa de anotação de tipo. Todo item ativo de `.env.example` deve ser um campo de `Settings` (há teste-guarda em `tests/test_config.py`; linhas comentadas são ignoradas). `.env` fica fora do Git.
- Variáveis da API (`.env`): `APP_NAME`, `APP_VERSION`, `APP_DESCRIPTION`, `APP_VERSION_API`, `DATABASE_URL` (opcional), `MAX_TEXT_LENGTH`, `RATE_LIMIT`, `RATE_LIMIT_INTERNAL`, `RATE_LIMIT_ENABLED`, `INTERNAL_API_KEY` (segredo; só no `.env` real e na hospedagem), `LOG_LEVEL`. Nos testes, o limitador fica desligado no `conftest.py` (que também chama `limiter.reset()`); testes de limite ligam `limiter.enabled` dentro de `try/finally`.
- Variáveis da interface (ambiente do sistema, não do `.env`): `API_BASE_URL`, `INTERNAL_API_KEY` (mesmo valor da API), `UI_ENV` (`production` desliga reload e abertura do navegador e exige `UI_STORAGE_SECRET`), `UI_HOST`, `PORT`, `UI_STORAGE_SECRET`, `LOG_LEVEL`.
- Produção da API: `uvicorn app.main:app --host 0.0.0.0 --port $PORT --proxy-headers --forwarded-allow-ips="*"` e um único worker (o contador do rate limit fica em memória). Sem `--forwarded-allow-ips`, atrás do proxy da hospedagem todos os usuários dividem o mesmo limite. Só usar `"*"` se a API for acessível apenas pelo proxy da plataforma (senão `X-Forwarded-For` pode ser forjado).
- Health check: `GET /health` devolve 200 `{"status":"ok"}` ou 503 `{"status":"unavailable"}` (banco ausente, sem tabelas ou vazio). O motivo vai só para o log, nunca para a resposta.
- Logs: `setup_logging(settings.log_level)` é chamado em `app/main.py` antes de criar o app. Cada módulo usa `logging.getLogger(__name__)` e argumentos separados (não f-string). **Todo valor vindo do usuário (id, caminho da URL, parâmetros) vai com `%r`, nunca `%s`**, para impedir injeção de log por quebra de linha (`%0A`); há teste que prova isso. 404 vai em INFO e rate limit em WARNING (`rate_limit_handler`, único lugar que registra IP, por causa da LGPD). Nunca registrar segredos, o cabeçalho `X-API-Key` nem a URL completa do banco. Não criar handler genérico de 500: o Uvicorn já registra o traceback. Na interface, `api_client._get` registra a causa real antes de levantar `ApiError`. Testes de log usam `caplog`.
- CI (`.github/workflows/ci.yml`): roda em push na `main`, em todo pull request e toda segunda-feira (12:00 UTC). Job **Testes** (instala `requirements-dev.txt`, roda `python -m scripts.seed` para validar o JSON e `python -m pytest -q`) e job **Auditoria de dependências** (`pip-audit` na API e na interface). Os testes não cobrem a interface: atualizações de `nicegui` e `httpx2` em `ui/` exigem teste manual antes do merge. Mudanças vão por branch e pull request, com os dois checks verdes e Squash and merge. Opções de linha de comando longas se escrevem coladas (`--ignore-vuln`, sem espaço após `--`).
- Dependabot (`.github/dependabot.yml`): três entradas (`pip` em `/`, `pip` em `/ui` e `github-actions` em `/`), semanais, com `open-pull-requests-limit: 10` e agrupamento de minor/patch nas entradas `pip`. O limite padrão é 5 PRs por entrada; quando estoura, a tarefa falha e ele ignora `@dependabot rebase`/`recreate`. A entrada `/` às vezes abre PRs duplicados das mesmas linhas de `ui/requirements.txt` (causa não identificada): fechar o duplicado depois de integrar o da `/ui`. Linhas de dependência pertencem a um arquivo só: `orjson` e `nicegui` só em `ui/requirements.txt`, nunca nos arquivos da raiz.
- Exceção na auditoria da interface: `orjson 3.13.0` (dependência do NiceGUI) tem 4 avisos sem versão corrigida (PYSEC-2026-4403 a 4406). O CI os ignora com `--ignore-vuln` (só esses IDs), `orjson==3.13.0` está listado em `ui/requirements.txt` para o Dependabot avisar de correção, e há uma issue de revisão com prazo de 15/01/2027. A API não usa `orjson`. Ao sair correção ou ao trocar o NiceGUI, remover os `--ignore-vuln` do `ci.yml`.
- CORS: não configurado de propósito, pois a interface NiceGUI chama a API pelo servidor (não pelo navegador). Se um front-end de navegador consumir a API direto, adicionar `CORSMiddleware` com origens explícitas.
- Migrações: sem Alembic. O banco é recriado por `python -m scripts.seed` a partir do JSON (que é a fonte da verdade). Se um dia houver dados escritos pela API, adotar Alembic.
- Decisões conscientes: a paginação acontece em Python depois de carregar todos os resultados (117 personagens); `/docs` e `/` ficam públicos e sem rate limit; os visitantes da UI dividem o balde `internal-ui`.
- Projeto de fã: o README traz o aviso de que não é afiliado à HoYoverse.
 
## 🗺️ Roteiro (ordem combinada)
 
- [x] Passos 0–14: API completa (filtros, busca, paginação, `/filters`, testes)
- [x] Passo 15: interface NiceGUI (cartões, filtros, paginação, detalhe, tema escuro)
- [x] Passo 16: rota `/stats` e página `/estatisticas` com gráficos
- [x] Passo 17: limitar tamanho de `q`, `combat_role` e `affiliation` (com testes)
- [x] Passo 18: rate limiting com `slowapi`, limite configurável em `settings`
- [x] Passo 19: polimento do layout (largura máxima, cabeçalho compartilhado, tema escuro persistente entre páginas)
- [x] Passo 20: migração do JSON para SQLite com SQLAlchemy 2.0 (JSON continua sendo a fonte; seed gera o banco)
- [x] Passo 21: `pip-audit` e `.github/dependabot.yml`
- [x] Passo 22: checklist de produção (planilha `requisitos_api.xlsx`, é um guia): dependências fixadas, variáveis de ambiente, Uvicorn/modo produção, logs
- [x] Passo 23: revisão pré-publicação: log injection (`%r`), balde de rate limit da interface (`X-API-Key`), tratamento de 429 na UI, `/health`, `limit_requests` no `/stats`, `Path(max_length)` no id, `Annotated` nas dependências, tipos dos handlers
- [x] Passo 24: CI no GitHub Actions, exceção documentada do `orjson`, Dependabot com limite maior e agrupamento, fila de PRs de dependências atualizada
- [x] Passo 25: README final (variáveis, `/health`, produção, CORS, migrações, CI, segurança, aviso de projeto de fãs)
- [ ] Passo 26: publicação online (Dockerfile que roda o seed, `.dockerignore`, usuário sem root, um worker, Python 3.14; hospedagem com HTTPS pela plataforma; API e interface como serviços separados; `UI_STORAGE_SECRET` e `INTERNAL_API_KEY` aleatórios nos dois serviços; `/health` como verificação da plataforma; auto-deploy esperando o CI verde; atenção ao cold start vs. timeout de 10 s do `api_client` e 15 s das páginas; `UI_ENV` comparado com `.lower()`)
- Pendências menores: padronizar a linha `sqlalchemy== 2.1.9` em `requirements.txt` (`SQLAlchemy==2.1.9`); trocar o link genérico da issue do `orjson` no README pelo número da issue
 
## 🚀 Comandos Úteis
 
- Criar ambiente virtual: `python -m venv .venv`
- Ativar ambiente (Windows): `.venv\Scripts\activate`
- Ativar ambiente (Linux/Mac): `source .venv/bin/activate`
- Instalar dependências: `pip install -r requirements.txt` (desenvolvimento e testes: `pip install -r requirements-dev.txt`)
- Criar/recriar o banco a partir do JSON (rodar antes da API e após editar o JSON): `python -m scripts.seed`
- Dev (servidor com reload): `uvicorn app.main:app --reload`
- Testes: `pytest -v`
- Auditar dependências: `pip-audit -r requirements.txt` e `pip-audit -r ui/requirements.txt --ignore-vuln PYSEC-2026-4403 --ignore-vuln PYSEC-2026-4404 --ignore-vuln PYSEC-2026-4405 --ignore-vuln PYSEC-2026-4406`
- Gerar segredo aleatório: `python -c "import secrets; print(secrets.token_urlsafe(32))"`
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
- Commits no padrão Conventional Commits (`feat`, `fix`, `docs`, `test`, `refactor`, `chore`, `ci`), um assunto por commit, descrição em português no imperativo.
- Todo código novo de rota ou regra deve vir acompanhado de testes em `tests/`.
- Testes de segurança devem ser vistos falhando antes da correção (um teste que nunca falhou pode estar passando por vazio).
- Alterações vão por branch e pull request (criar a branch antes de editar), nunca direto na `main`.