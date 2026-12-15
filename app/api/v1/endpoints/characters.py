"""Rotas de busca dos personagens."""
from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query, Request

from app.api.deps import get_character_service
from app.core.config import settings
from app.core.rate_limit import limit_requests
from app.schemas.character import (
    Character,
    CharacterPage,
    CharacterStats,
    FilterOptions,
    Region,
    Vision,
    WeaponType,
)
from app.services.character_service import CharacterService

router = APIRouter(prefix="/characters", tags=["Personagens"])


@router.get("", response_model=CharacterPage)
@limit_requests
def list_characters(
    request: Request,
    service: Annotated[CharacterService, Depends(get_character_service)],
    region: Region | None = None,
    vision: Vision | None = None,
    weapon_type: WeaponType | None = None,
    rarity: int | None = Query(None, ge=4, le=5),
    combat_role: str | None = Query(None, max_length=settings.max_text_length, description="Busca parcial. Ex.: healer"),
    affiliation: str | None = Query(None, max_length=settings.max_text_length, description="Busca parcial. Ex.: favonius"),
    q: str | None = Query(None, max_length=settings.max_text_length, description="Busca parcial no nome ou título"),
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0),
):
    """Lista personagens. Os filtros são opcionais e combinam entre si."""
    return service.list_characters(
        region=region,
        vision=vision,
        weapon_type=weapon_type,
        rarity=rarity,
        combat_role=combat_role,
        affiliation=affiliation,
        q=q,
        limit=limit,
        offset=offset,
    )

@router.get("/filters", response_model=FilterOptions)
@limit_requests
def get_filters(
    request: Request,
    service: Annotated[CharacterService, Depends(get_character_service)],
):
    """Lista os valores disponíveis para cada filtro."""
    return service.get_filter_options()

@router.get("/stats", response_model=CharacterStats)
@limit_requests
def get_stats(
    request: Request,
    service: Annotated[CharacterService, Depends(get_character_service)],
) -> CharacterStats:
    return service.get_stats()

@router.get("/{character_id}", response_model=Character)
@limit_requests
def get_character(
    request: Request,
    character_id: Annotated[str, Path(max_length=settings.max_text_length)],
    service: Annotated[CharacterService, Depends(get_character_service)],
):
    """Busca um personagem pelo id. Retorna 404 se não existir."""
    return service.get_character(character_id)
    