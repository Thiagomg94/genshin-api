"""Utilitários de texto compartilhados pelas camadas do projeto."""
import unicodedata


def normalize_text(text: str) -> str:
    """Remove acentos e transforma em minúsculas."""
    # NFD separa cada acento da sua letra; depois descartamos os acentos
    # (categoria "Mn" do Unicode), ficando só as letras puras.
    decomposed = unicodedata.normalize("NFD", text.lower())
    return "".join(c for c in decomposed if unicodedata.category(c) != "Mn")