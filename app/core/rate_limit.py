"""Limitador de requisições por IP, compartilhado pela aplicação e testes."""
import logging
import secrets

from fastapi import Request
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address
from starlette.responses import Response

from app.core.config import settings

logger = logging.getLogger(__name__)

# Nome do cabeçalho e do balde exclusivo da interface
INTERNAL_KEY_HEADER = "X-API-Key"
INTERNAL_BUCKET = "internal-ui"

def rate_limit_handler(request: Request, exc: Exception) -> Response:
    """Registra o bloqueio por excesso de requisições e devolve uma resposta HTTP 429."""
    if not isinstance(exc, RateLimitExceeded):
        raise exc
    logger.warning(
        "Limite de requisições excedido: ip=%s rota=%r limite=%s",
        get_remote_address(request),
        request.url.path,
        exc.detail
    )
    return _rate_limit_exceeded_handler(request, exc)

def is_internal_request(request: Request) -> bool:
    """Diz se a requisição veio da interface (cabeçalho com o segredo correto)."""
    expected = settings.internal_api_key
    if not expected:  # sem segredo configurado, ninguém é "interno"
        return False
    sent = request.headers.get(INTERNAL_KEY_HEADER, "")
    # compare_digest compara em tempo constante: não vaza o segredo pelo tempo de resposta.
    # O .encode() é obrigatório: com texto não ASCII no cabeçalho, comparar str
    # levanta TypeError e a API devolveria 500.
    return secrets.compare_digest(sent.encode(), expected.encode())

def rate_limit_key(request: Request) -> str:
    """Define o balde da requisição: o da interface ou o IP do cliente."""
    return INTERNAL_BUCKET if is_internal_request(request) else get_remote_address(request)


def limit_for(key: str) -> str:
    """Escolhe o limite do balde. Lê as settings a cada requisição."""
    return settings.rate_limit_internal if key == INTERNAL_BUCKET else settings.rate_limit

limiter = Limiter(
    key_func=rate_limit_key,
    enabled=settings.rate_limit_enabled,
)

limit_requests = limiter.shared_limit(limit_for, scope="api")