"""Testes do repositório contra um banco SQLite em memória."""
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.db import models  # noqa: F401  (registra a tabela na Base)
from app.db.database import Base
from app.repositories.character_repository import CharacterRepository
from app.schemas.character import Character, Region, Vision, WeaponType
from scripts.seed import to_row


def _make(**overrides) -> Character:
    """Cria um personagem válido, sobrescrevendo apenas os campos desejados."""
    data = {
        "id": "x", "name": "X", "title": "Titulo", "vision": "Pyro",
        "weapon_type": "Sword", "rarity": 4, "combat_role": "Support",
        "region": "Mondstadt", "constellation": None,
        "affiliation": "Teste", "description": "Descrição",
    }
    data.update(overrides)
    return Character.model_validate(data)


CHARACTERS = [
    _make(id="diluc", name="Diluc", title="Proprietário da Adega",
          combat_role="Main DPS", rarity=5),
    _make(id="barbara", name="Barbara", vision="Hydro",
          weapon_type="Catalyst", combat_role="Healer/Support"),
    _make(id="hu-tao", name="Hu Tao", title="100% Taxa", region="Liyue",
          weapon_type="Polearm", rarity=5, combat_role="Main DPS"),
    _make(id="ayaka", name="Kamisato Ayaka", vision="Cryo", region="Inazuma",
          rarity=5, combat_role="Main DPS", affiliation="Clã Kamisato"),
    _make(id="thoma", name="Thoma", region="Inazuma",
          weapon_type="Polearm", combat_role="Support"),
]


@pytest.fixture
def repo():
    """Repositório sobre um banco em memória com os cinco personagens acima."""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,  # mantém um único banco em memória para todas as conexões
    )
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        session.add_all(to_row(c, i) for i, c in enumerate(CHARACTERS))
        session.commit()
        yield CharacterRepository(session)
    engine.dispose()


def _ids(characters: list[Character]) -> list[str]:
    return [c.id for c in characters]


def test_search_without_filters_keeps_json_order(repo):
    assert _ids(repo.search()) == ["diluc", "barbara", "hu-tao", "ayaka", "thoma"]


def test_search_combined_filters(repo):
    result = repo.search(region=Region.INAZUMA, vision=Vision.CRYO)
    assert _ids(result) == ["ayaka"]


def test_search_by_weapon_and_rarity(repo):
    result = repo.search(weapon_type=WeaponType.POLEARM, rarity=5)
    assert _ids(result) == ["hu-tao"]


def test_search_text_ignores_case_and_accents(repo):
    # "proprietario" sem acento acha "Proprietário da Adega" (está no título)
    assert _ids(repo.search(q="PROPRIETARIO")) == ["diluc"]
    assert _ids(repo.search(affiliation="cla")) == ["ayaka"]


def test_search_combat_role_partial_match(repo):
    assert _ids(repo.search(combat_role="healer")) == ["barbara"]


def test_search_treats_sql_wildcards_as_plain_text(repo):
    # "%" digitado não pode virar curinga: só acha quem tem o símbolo no texto
    assert _ids(repo.search(q="%")) == ["hu-tao"]
    assert repo.search(q="_") == []


def test_get_is_case_insensitive_and_returns_none_when_missing(repo):
    assert repo.get("HU-TAO").name == "Hu Tao"
    assert repo.get("inexistente") is None


def test_filter_options_follow_enum_order(repo):
    options = repo.filter_options()
    assert options.regions == [Region.MONDSTADT, Region.LIYUE, Region.INAZUMA]
    assert options.combat_roles == ["Healer", "Main DPS", "Support"]
    assert options.rarities == [4, 5]


def test_stats_counts_and_includes_empty_categories(repo):
    stats = repo.stats()
    assert stats.total == 5
    by_region = {item.label: item.count for item in stats.by_region}
    assert by_region["Inazuma"] == 2
    assert by_region["Snezhnaya"] == 0  # categoria sem personagens aparece com 0
    for group in (stats.by_region, stats.by_vision, stats.by_weapon_type, stats.by_rarity):
        assert sum(item.count for item in group) == stats.total