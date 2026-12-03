"""Testes das configurações."""
from pathlib import Path

from app.core.config import Settings


def test_env_example_only_uses_known_settings():
    """Toda variável do .env.example deve existir em Settings (senão não faria nada)."""
    example = Path(__file__).resolve().parents[1] / ".env.example"
    keys = {
        line.split("=", 1)[0].strip().lower()
        for line in example.read_text(encoding="utf-8").splitlines()
        # ignora linhas vazias e comentários (inclusive o DATABASE_URL comentado)
        if line.strip() and not line.lstrip().startswith("#") and "=" in line
    }
    assert keys <= set(Settings.model_fields)