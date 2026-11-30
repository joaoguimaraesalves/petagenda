"""Configuração comum dos testes.

Os testes usam um banco SQLite temporário, então rodam sem precisar do Docker.
O ORM (SQLAlchemy) é o mesmo: só muda o endereço do banco.
"""
import os
import tempfile
from datetime import datetime, timedelta

# Precisa ser definido ANTES de importar a aplicação (o engine é criado no import).
os.environ["DATABASE_URL"] = f"sqlite:///{tempfile.gettempdir()}/petagenda_teste.db"

import pytest
from fastapi.testclient import TestClient

from app.infrastructure.database import Base, engine
from app.main import app


@pytest.fixture
def client():
    """Banco zerado a cada teste. O 'with' dispara o startup (tabelas + admin)."""
    Base.metadata.drop_all(bind=engine)
    with TestClient(app) as c:
        yield c


def fazer_login(client, email="admin@petagenda.com", senha="admin123") -> dict:
    resposta = client.post("/auth/login", data={"username": email, "password": senha})
    return {"Authorization": f"Bearer {resposta.json()['access_token']}"}


@pytest.fixture
def admin(client) -> dict:
    """Cabeçalho de autorização do administrador."""
    return fazer_login(client)


def proximo_dia_util(hora: int = 10) -> datetime:
    """Amanhã (ou depois de amanhã, se cair no domingo) no horário pedido."""
    dia = datetime.now() + timedelta(days=1)
    if dia.weekday() == 6:
        dia += timedelta(days=1)
    return dia.replace(hour=hora, minute=0, second=0, microsecond=0)


def criar_tutor_e_pet(client, headers) -> tuple[int, int]:
    tutor = client.post("/tutores", headers=headers, json={
        "nome": "Maria Souza", "cpf": "529.982.247-25", "telefone": "61999990000"}).json()
    pet = client.post("/pets", headers=headers, json={
        "nome": "Thor", "especie": "Cachorro", "tutor_id": tutor["id"]}).json()
    return tutor["id"], pet["id"]
