"""Ponto de entrada da aplicação FastAPI.
Executar com: uvicorn app.main:app --reload"""

import logging

from fastapi import FastAPI
from slowapi.errors import RateLimitExceeded
from sqlalchemy.engine import make_url

from app.api.v1.router import api_router
from app.core.config import settings
from app.core.exceptions import register_exception_handlers
from app.core.logging_config import setup_logging
from app.core.rate_limit import limiter, rate_limit_handler

setup_logging(settings.log_level)
logger = logging.getLogger(__name__)

app = FastAPI(
    title=settings.app_name,
    description=settings.app_description,
    version=settings.app_version,
) 

register_exception_handlers(app)

# slowapi procura o limitador em app.state.limiter.
app.state.limiter = limiter
# Quando o limite é excedido, responde 429 em vez de executar a rota.
app.add_exception_handler(RateLimitExceeded, rate_limit_handler)

# Todas as rotas da v1 ficam sob /api/v1.
app.include_router(api_router, prefix=settings.app_version_api)

# Log de inicialização da aplicação e detalhes do banco de dados.
logger.info(
    "API iniciada: versão=%s banco=%s nível_log=%s",
    settings.app_version,
    make_url(settings.database_url).get_backend_name(),
    settings.log_level,
)

@app.get("/", tags=["Status"])
def read_root():
    """Health check: confirma que a API está no ar."""
    return {"status": "ok", "docs": "/docs"}
