from sqlalchemy import Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.database import Base


class CharacterRow(Base):
    __tablename__ = "characters"

    id: Mapped[str] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50))
    title: Mapped[str] = mapped_column(String(50))
    vision: Mapped[str] = mapped_column(String(50))
    weapon_type: Mapped[str] = mapped_column(String(50))
    rarity: Mapped[int] = mapped_column(Integer)
    combat_role: Mapped[str] = mapped_column(String(50))
    region: Mapped[str] = mapped_column(String(50))
    constellation: Mapped[str | None] = mapped_column(String(50))
    affiliation: Mapped[str] = mapped_column(String(50))
    description: Mapped[str] = mapped_column(Text)

    # Posição do personagem no json. Banco não garante ordem.
    position: Mapped[int]

    # Colunas auxiliares de busca: texto já sem acento e minúsculas,
    # preenchido no seed com _normalize.
    search_text: Mapped[str]        # nome + títulos normalizados
    role_search: Mapped[str]        # combat_role normalizado
    affiliation_search: Mapped[str] # affiliation normalizada