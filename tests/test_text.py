from app.core.text import normalize_text

def test_normalize_text():
    """Acentos somem e letras viram minúsculas."""
    assert normalize_text("Anà ÇÃO") == "ana cao"