"""Dependências das rotas: quem está logado e se tem permissão."""
from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.security import ler_token
from app.domain.enums import Perfil
from app.domain.exceptions import AcessoNegado, NaoAutenticado
from app.infrastructure.database import get_db
from app.infrastructure.models import Usuario

# Diz ao FastAPI (e ao Swagger) que o token vem no cabeçalho "Authorization: Bearer ...".
oauth2 = OAuth2PasswordBearer(tokenUrl="/auth/login", auto_error=False)


def usuario_logado(token: str | None = Depends(oauth2), db: Session = Depends(get_db)) -> Usuario:
    """RN01: toda rota que usa esta dependência exige login."""
    if not token:
        raise NaoAutenticado("Faça login para acessar este recurso.")
    usuario_id = ler_token(token)
    usuario = db.get(Usuario, usuario_id) if usuario_id else None
    if usuario is None:
        raise NaoAutenticado("Sessão inválida ou expirada. Faça login novamente.")
    return usuario


def somente_admin(usuario: Usuario = Depends(usuario_logado)) -> Usuario:
    """RN03: libera a rota apenas para o perfil ADMIN."""
    if usuario.perfil != Perfil.ADMIN:
        raise AcessoNegado("Apenas administradores podem realizar esta ação.")
    return usuario
