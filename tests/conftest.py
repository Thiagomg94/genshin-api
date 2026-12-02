"""Fixtures compartilhadas pelos testes."""
import pytest
from fastapi.testclient import TestClient

from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.api.deps import get_repository
from app.main import app
from app.repositories.character_repository import CharacterRepository
from app.schemas.character import Character
from app.core.rate_limit import limiter
from app.db import models
from app.db.database import Base
from scripts.seed import to_row

def make_character(**overrides) -> Character:
    """Cria um personagem de teste."""
    data = {
        "id": "x",
        "name": "X",
        "title": "Título",
        "vision": "Pyro",
        "weapon_type": "Sword",
        "rarity": 4,
        "combat_role": "Support",
        "region": "Mondstadt",
        "constellation": None,
        "affiliation": "Teste",
        "description": "Descrição de teste",
    }
    data.update(overrides)
    return Character(**data)

@pytest.fixture
def client():
    """Cria um cliente de teste com SQLite em memória no lugar do banco real."""
    limiter.enabled = False # demais testes não devem ser afetados pelo limite
    
    characters = [
            make_character(id="diluc", name="Diluc", weapon_type="Claymore", rarity=5,
                           combat_role="Main DPS", affiliation="Adega Dawn"),
            make_character(id="barbara", name="Barbara", vision="Hydro",
                           weapon_type="Catalyst", combat_role="Healer/Support"),
            make_character(id="hu-tao", name="Hu Tao", weapon_type="Polearm",
                           rarity=5, region="Liyue", combat_role="Main DPS"),
            make_character(id="ayaka", name="Kamisato Ayaka", vision="Cryo",
                           rarity=5, region="Inazuma", combat_role="Main DPS", affiliation="Clã Kamisato"),
            make_character(id="thoma", name="Thoma", weapon_type="Polearm",
                           region="Inazuma", affiliation="Clã Kamisato"),
        ]
    
    # Banco de dados em memória, descartado ao fim do teste
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)

    with Session(bind=engine) as session:
        session.add_all(to_row(c, i) for i, c in enumerate(characters))
        session.commit()
        repo = CharacterRepository(session)

        # Quando o endpoint chamar get_repository, ele receberá o repositório de teste
        app.dependency_overrides[get_repository] = lambda: repo
        yield TestClient(app)
        # Troca após o teste para não afetar outros testes que usem get_repository
        app.dependency_overrides.clear()

    engine.dispose()
