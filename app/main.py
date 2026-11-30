"""Ponto de entrada da aplicação: monta a API, as rotas e o front-end."""
from contextlib import asynccontextmanager
from decimal import Decimal
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles

from app.api.error_handlers import registrar_tratadores
from app.api.routers import agendamentos, auth, pets, servicos, tutores, usuarios
from app.core.config import settings
from app.core.security import gerar_hash_senha
from app.domain.enums import Perfil
from app.infrastructure.database import Base, SessionLocal, engine
from app.infrastructure.models import Servico, Usuario


def preparar_banco() -> None:
    """Cria as tabelas (se não existirem) e os dados iniciais."""
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        if db.query(Usuario).count() == 0:
            db.add(Usuario(nome="Administrador", email=settings.admin_email,
                           senha_hash=gerar_hash_senha(settings.admin_senha), perfil=Perfil.ADMIN))
        if db.query(Servico).count() == 0:
            db.add_all([
                Servico(nome="Banho", preco=Decimal("50.00"), duracao_minutos=60),
                Servico(nome="Tosa", preco=Decimal("70.00"), duracao_minutos=90),
                Servico(nome="Consulta veterinária", preco=Decimal("120.00"), duracao_minutos=30),
            ])
        db.commit()


@asynccontextmanager
async def ciclo_de_vida(app: FastAPI):
    preparar_banco()  # roda uma vez, quando a API sobe
    yield


app = FastAPI(
    title="PetAgenda API",
    version="1.0.0",
    description=(
        "API REST do **PetAgenda**, sistema de pet shop com agendamento de serviços.\n\n"
        "**Como testar:** clique em **Authorize**, informe o e-mail no campo *username* "
        "e a senha. Usuário inicial: `admin@petagenda.com` / `admin123`.\n\n"
        "Todos os erros seguem o formato `{\"erro\": ..., \"mensagem\": ...}`."
    ),
    lifespan=ciclo_de_vida,
)

registrar_tratadores(app)

for modulo in (auth, usuarios, tutores, pets, servicos, agendamentos):
    app.include_router(modulo.router)

# Front-end (HTML/JS) servido pela própria API em /app
PASTA_STATIC = Path(__file__).parent / "static"
app.mount("/app", StaticFiles(directory=PASTA_STATIC, html=True), name="frontend")


@app.get("/", include_in_schema=False)
def inicio():
    return RedirectResponse("/app/")
