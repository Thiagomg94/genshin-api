"""Recria o banco SQLite a partir de app/data/characters.json.

Para cadastrar ou alterar personagens, editar o JSON e rodar esse script novamente.
Executar na raiz do projeto: python -m scripts.seed
"""

import json

from app.core.config import settings
from app.core.text import normalize_text
from app.db import models
from app.db.database import Base, SessionLocal, engine
from app.db.models import CharacterRow
from app.schemas.character import Character


def load_characters() -> list[Character]:
    """Lê o JSON e valida cada personagem com o schema Pydantic."""
    with settings.characters_data_path.open(encoding="utf-8") as file:
        raw = json.load(file)
    return [Character(**item) for item in raw]


def to_row(character: Character, position: int) -> CharacterRow:
    """Converte um personagem validado em uma linha da tabela."""
    return CharacterRow(
        id=character.id,
        name=character.name,
        title=character.title,
        # value converte o Enum em texto simples para guardar no banco.
        vision=character.vision.value,
        weapon_type=character.weapon_type.value,
        rarity=character.rarity,
        combat_role=character.combat_role,
        region=character.region.value,
        constellation=character.constellation,
        affiliation=character.affiliation,
        description=character.description,
        position=position,
        # Colunas de busca. O "|" separa nome e título
        # assim a regra continua sendo: o texto está no nome ou no título.
        search_text=normalize_text(f"{character.name}|{character.title}"),
        role_search=normalize_text(character.combat_role),
        affiliation_search=normalize_text(character.affiliation),
    )


def seed() -> None:
    """Apaga a tabela, cria de novo e grava todos os personagens do JSON."""
    # Valida o JSON antes de mexer no banco.
    characters = load_characters()

    # Recria do zero e mantém o banco sempre igual ao JSON.
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)

    # Uma sessão grava tudo de uma vez.
    with SessionLocal() as db:
        db.add_all(to_row(c, i) for i, c in enumerate(characters))
        db.commit()

    print(f"{len(characters)} personagens gravados em {settings.database_url}")



if __name__ == "__main__":
    seed()