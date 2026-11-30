"""Conexão com o banco de dados via SQLAlchemy (o ORM do projeto)."""
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.core.config import settings

# engine = a "ponte" com o PostgreSQL. pool_pre_ping testa a conexão antes de usar.
engine = create_engine(settings.database_url, pool_pre_ping=True)

# Cada requisição abre uma sessão (uma "conversa" com o banco) e fecha no final.
SessionLocal = sessionmaker(bind=engine, autoflush=False)


class Base(DeclarativeBase):
    """Classe mãe de todos os modelos (tabelas)."""


def get_db():
    """Dependência do FastAPI: entrega uma sessão e garante que ela seja fechada."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
