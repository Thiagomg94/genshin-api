"""Limitador de requisições por IP, compartilhado pela aplicação e testes."""
from slowapi import Limiter
from slowapi.util import get_remote_address
from app.core.config import settings
from fastapi import Request
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
import logging


logger = logging.getLogger(__name__)

def rate_limit_handler(request: Request, exc: RateLimitExceeded):
    """Registra o bloqueio por excesso de requisições e devolve uma resposta HTTP 429."""
    logger.warning(
        "Limite de requisições excedido: ip=%s rota=%r limite=%s",
        get_remote_address(request),
        request.url.path,
        exc.detail
    )
    return _rate_limit_exceeded_handler(request, exc)

limiter = Limiter(
    key_func=get_remote_address,
    enabled=settings.rate_limit_enabled,
)

limit_requests = limiter.shared_limit(settings.rate_limit, scope="api")