from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import usuario_logado
from app.api.respostas_swagger import erros
from app.application.schemas import PetEntrada, PetSaida
from app.application.services import PetService
from app.infrastructure.database import get_db

router = APIRouter(prefix="/pets", tags=["Pets"],
                   dependencies=[Depends(usuario_logado)], responses=erros(401))


@router.get("", response_model=list[PetSaida])
def listar(db: Session = Depends(get_db)):
    return PetService(db).listar()


@router.get("/{id}", response_model=PetSaida, responses=erros(404))
def buscar(id: int, db: Session = Depends(get_db)):
    return PetService(db).buscar(id)


@router.post("", response_model=PetSaida, status_code=status.HTTP_201_CREATED,
             responses=erros(404, 422))
def criar(dados: PetEntrada, db: Session = Depends(get_db)):
    """Cadastra um pet. O tutor informado precisa existir (RN05)."""
    return PetService(db).criar(dados)


@router.put("/{id}", response_model=PetSaida, responses=erros(404, 422))
def atualizar(id: int, dados: PetEntrada, db: Session = Depends(get_db)):
    return PetService(db).atualizar(id, dados)


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT, responses=erros(404, 409))
def excluir(id: int, db: Session = Depends(get_db)):
    """Bloqueado se o pet tiver agendamentos futuros (RN12)."""
    PetService(db).excluir(id)
