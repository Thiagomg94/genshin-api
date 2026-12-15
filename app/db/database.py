from collections.abc import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import settings


class Base(DeclarativeBase):
    """"Classe-mãe de todas as tabelas do projeto."""
    pass

engine = create_engine(
    settings.database_url,
    connect_args={"check_same_thread": False})


SessionLocal = sessionmaker(bind=engine, autoflush=False)

def get_db() -> Iterator[Session]:
    """"Dependência do FastAPI: entrega uma sessão por requisição e fecha no fim."""
    with SessionLocal() as db:
        yield db