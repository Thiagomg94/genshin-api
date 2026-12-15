"""Testes do balde de limite exclusivo da interface."""
from app.core.config import settings
from app.core.rate_limit import limiter

URL = "/api/v1/characters"
SEGREDO = "segredo-de-teste"


def _ligar_limites(monkeypatch):
    """Configura limites pequenos e uma chave de teste."""
    monkeypatch.setattr(settings, "internal_api_key", SEGREDO)
    monkeypatch.setattr(settings, "rate_limit", "2/minute")
    monkeypatch.setattr(settings, "rate_limit_internal", "5/minute")
    limiter.reset()         # contador zerado
    limiter.enabled = True  # ligado só durante o teste


def test_interface_tem_balde_proprio_e_maior(client, monkeypatch):
    _ligar_limites(monkeypatch)
    try:
        externo = [client.get(URL).status_code for _ in range(3)]
        interno = [
            client.get(URL, headers={"X-API-Key": SEGREDO}).status_code
            for _ in range(6)
        ]
    finally:
        limiter.enabled = False

    assert externo == [200, 200, 429]       # visitante comum: limite 2
    assert interno == [200] * 5 + [429]     # interface: limite 5, balde separado


def test_chave_errada_cai_no_limite_comum(client, monkeypatch):
    _ligar_limites(monkeypatch)
    try:
        codigos = [
            client.get(URL, headers={"X-API-Key": "errada"}).status_code
            for _ in range(3)
        ]
    finally:
        limiter.enabled = False

    assert codigos == [200, 200, 429]       # chave errada = visitante comum


def test_cabecalho_nao_ascii_nao_quebra(client, monkeypatch):
    _ligar_limites(monkeypatch)
    try:
        # bytes latin-1 com acento: sem .encode() no compare_digest isso daria 500
        resposta = client.get(URL, headers={"X-API-Key": "açaí".encode("latin-1")})
    finally:
        limiter.enabled = False

    assert resposta.status_code == 200


def test_stats_tem_limite_de_requisicoes(client, monkeypatch):
    monkeypatch.setattr(settings, "rate_limit", "2/minute")
    limiter.reset()
    limiter.enabled = True
    try:
        codigos = [client.get("/api/v1/characters/stats").status_code for _ in range(3)]
    finally:
        limiter.enabled = False

    assert codigos == [200, 200, 429]   # a terceira é bloqueada