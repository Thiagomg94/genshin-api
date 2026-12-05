"""Testes dos logs de eventos (404 e rate limit)."""
import logging
from app.core.rate_limit import limiter
from app.core.config import settings


def test_404_gera_log_info(client, caplog):
    # caplog captura os logs emitidos durante o teste
    with caplog.at_level(logging.INFO):
        response = client.get("/api/v1/characters/id-inexistente")

    assert response.status_code == 404
    assert "Personagem não encontrado: id-inexistente" in caplog.text

def test_429_gera_log_warning(client, caplog):
    """Passando do limite configurado a API devolve 429."""
    allowed = int(settings.rate_limit.split("/")[0])

    limiter.reset() # zera o contador global do slowapi
    limiter.enabled = True # ligado só nesse teste
    with caplog.at_level(logging.WARNING):
        try:
            statuses = [
                client.get("/api/v1/characters").status_code
                for _ in range(allowed + 1)
            ]
        finally:
            limiter.enabled = False # garante o desligamento mesmo se o teste falhar

    assert statuses[:allowed] == [200] * allowed # as primeiras passam
    assert statuses[-1] == 429                   # a seguinte é bloqueada
    assert "Limite de requisições excedido" in caplog.text