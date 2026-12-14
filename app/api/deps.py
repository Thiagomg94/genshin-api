"""Dependências injetáveis usadas pelos endpoints."""
from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.repositories.character_repository import CharacterRepository
from app.services.character_service import CharacterService


def get_repository(db: Annotated[Session, Depends(get_db)]) -> CharacterRepository:
    """Cria um repositório por requisição."""
    return CharacterRepository(db)


def get_character_service(
        repo: Annotated[CharacterRepository, Depends(get_repository)],
) -> CharacterService:
    """Monta o serviço de personagens com o repositório da requisição."""
    return CharacterService(repo)