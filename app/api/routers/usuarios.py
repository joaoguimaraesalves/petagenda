from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import somente_admin
from app.api.respostas_swagger import erros
from app.application.schemas import UsuarioAtualizacao, UsuarioEntrada, UsuarioSaida
from app.application.services import UsuarioService
from app.infrastructure.database import get_db
from app.infrastructure.models import Usuario

# RN03: todas as rotas de usuários são exclusivas do administrador.
router = APIRouter(prefix="/usuarios", tags=["Usuários (admin)"],
                   responses=erros(401, 403))


@router.get("", response_model=list[UsuarioSaida])
def listar(db: Session = Depends(get_db), _: Usuario = Depends(somente_admin)):
    return UsuarioService(db).listar()


@router.get("/{id}", response_model=UsuarioSaida, responses=erros(404))
def buscar(id: int, db: Session = Depends(get_db), _: Usuario = Depends(somente_admin)):
    return UsuarioService(db).buscar(id)


@router.post("", response_model=UsuarioSaida, status_code=status.HTTP_201_CREATED,
             responses=erros(409, 422))
def criar(dados: UsuarioEntrada, db: Session = Depends(get_db),
          _: Usuario = Depends(somente_admin)):
    return UsuarioService(db).criar(dados)


@router.put("/{id}", response_model=UsuarioSaida, responses=erros(404, 409, 422))
def atualizar(id: int, dados: UsuarioAtualizacao, db: Session = Depends(get_db),
              _: Usuario = Depends(somente_admin)):
    return UsuarioService(db).atualizar(id, dados)


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT, responses=erros(404, 409))
def excluir(id: int, db: Session = Depends(get_db), admin: Usuario = Depends(somente_admin)):
    UsuarioService(db).excluir(id, usuario_logado_id=admin.id)
