"""Acesso aos dados dos personagens, consultando o banco SQLite."""
from collections import Counter

from sqlalchemy import func, select
from sqlalchemy.orm import InstrumentedAttribute, Session

from app.core.text import normalize_text
from app.db.models import CharacterRow
from app.schemas.character import (
    Character,
    CharacterStats,
    CountItem,
    FilterOptions,
    Region,
    Vision,
    WeaponType,
)


def _to_character(row: CharacterRow) -> Character:
    """Converte uma linha do banco em um schema de personagem usado pela API."""
    return Character.model_validate(row, from_attributes=True)

def _to_items(counter: Counter, order: list[str]) -> list[CountItem]:
    """Monta a lista na ordem desejada; Counter devolve 0 se faltar a chave."""
    return [CountItem(label=label, count=counter[label]) for label in order]

class CharacterRepository:
    """Consulta os personagens no banco, oferece busca e aplica filtros."""
    def __init__(self, db: Session) -> None:
        self._db = db

    def get(self, character_id: str) -> Character | None:
        """Retorna o personagem pelo id (sem diferenciar maiúsculas) ou None."""
        row = self._db.get(CharacterRow, character_id.lower())
        return _to_character(row) if row else None

    def search(
        self,
        region: Region | None = None,
        vision: Vision | None = None,
        weapon_type: WeaponType | None = None,
        rarity: int | None = None,
        combat_role: str | None = None,
        affiliation: str | None = None,
        q: str | None = None,
    ) -> list[Character]:
        """Filtra personagens. Só aplica os filtros que forem informados.

        Os filtros se combinam (E): region=Inazuma e vision=Cryo
        retorna apenas quem atende aos dois.
        """
        stmt = select(CharacterRow).order_by(CharacterRow.position)

        if region:
            stmt = stmt.where(CharacterRow.region == region.value)
        if vision:
            stmt = stmt.where(CharacterRow.vision == vision.value)
        if weapon_type:
            stmt = stmt.where(CharacterRow.weapon_type == weapon_type.value)
        if rarity:
            stmt = stmt.where(CharacterRow.rarity == rarity)
        if combat_role:
            term = normalize_text(combat_role)
            stmt = stmt.where(CharacterRow.role_search.contains(term, autoescape=True))
        if affiliation:
            term = normalize_text(affiliation)
            stmt = stmt.where(CharacterRow.affiliation_search.contains(term, autoescape=True))
        if q:
            term = normalize_text(q)
            stmt = stmt.where(CharacterRow.search_text.contains(term, autoescape=True))

        return [_to_character(row) for row in self._db.scalars(stmt)]

    def filter_options(self) -> FilterOptions:
        """Calcula os valores que existem nos dados para cada filtro.

        Só entram valores com ao menos um personagem. Região, elemento e arma
        seguem a ordem em que o enum foi declarado (a ordem do jogo).
        """

        def distinct(column: InstrumentedAttribute) -> set:
            """Valores diferentes que existem em uma coluna."""
            return set(self._db.scalars(select(column).distinct()))

        regions = distinct(CharacterRow.region)
        visions = distinct(CharacterRow.vision)
        weapon_types = distinct(CharacterRow.weapon_type)

        roles = {
            role.strip()
            for item in distinct(CharacterRow.combat_role)
            for role in item.split("/")
        }

        return FilterOptions(
            regions=[r for r in Region if r.value in regions],
            visions=[v for v in Vision if v.value in visions],
            weapon_types=[w for w in WeaponType if w.value in weapon_types],
            rarities=sorted(distinct(CharacterRow.rarity)),
            combat_roles=sorted(roles),
        )

    def _count_by(self, column: InstrumentedAttribute) -> Counter:
        """Conta personagens por valor de uma coluna (GROUP BY feito pelo banco)."""
        rows = self._db.execute(select(column, func.count()).group_by(column)).all()
        # str(valor) para a raridade (número) combinar com os rótulos em texto.
        return Counter({str(value): count for value, count in rows})

    def count(self) -> int:
        """"Conta os personagens no banco."""
        return self._db.scalar(select(func.count()).select_from(CharacterRow)) or 0
        
    def stats(self) -> CharacterStats:
        """Conta os personagens por região, elemento, arma e raridade.
        
        Os grupos seguem a ordem dos Enums, e categorias sem nenhum
        personagem aparecem com contagem 0.
        """
        
        return CharacterStats(
            total=self.count(),
            by_region=_to_items(self._count_by(CharacterRow.region), [r.value for r in Region]),
            by_vision=_to_items(self._count_by(CharacterRow.vision), [v.value for v in Vision]),
            by_weapon_type=_to_items(self._count_by(CharacterRow.weapon_type), [w.value for w in WeaponType]),
            by_rarity=_to_items(self._count_by(CharacterRow.rarity), ["4", "5"])
        ) 