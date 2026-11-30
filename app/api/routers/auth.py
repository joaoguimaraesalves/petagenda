from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.api.deps import usuario_logado
from app.api.respostas_swagger import erros
from app.application.schemas import Token, UsuarioSaida
from app.application.services import AuthService
from app.infrastructure.database import get_db
from app.infrastructure.models import Usuario

router = APIRouter(prefix="/auth", tags=["Autenticação"])


@router.post("/login", response_model=Token, responses=erros(401, 422))
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    """Recebe e-mail (campo **username**) e senha e devolve um token JWT.

    Use o botão **Authorize** do Swagger com essas mesmas credenciais.
    """
    token = AuthService(db).login(form.username, form.password)
    return Token(access_token=token)


@router.get("/me", response_model=UsuarioSaida, responses=erros(401))
def quem_sou_eu(usuario: Usuario = Depends(usuario_logado)):
    """Devolve os dados do usuário dono do token."""
    return usuario
