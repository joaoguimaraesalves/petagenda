from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import usuario_logado
from app.api.respostas_swagger import erros
from app.application.schemas import PetSaida, TutorEntrada, TutorSaida
from app.application.services import PetService, TutorService
from app.infrastructure.database import get_db

# dependencies=[...] aplica o login (RN01) a todas as rotas deste arquivo.
router = APIRouter(prefix="/tutores", tags=["Tutores"],
                   dependencies=[Depends(usuario_logado)], responses=erros(401))


@router.get("", response_model=list[TutorSaida])
def listar(db: Session = Depends(get_db)):
    return TutorService(db).listar()


@router.get("/{id}", response_model=TutorSaida, responses=erros(404))
def buscar(id: int, db: Session = Depends(get_db)):
    return TutorService(db).buscar(id)


@router.get("/{id}/pets", response_model=list[PetSaida], responses=erros(404))
def listar_pets(id: int, db: Session = Depends(get_db)):
    """Lista os pets de um tutor."""
    TutorService(db).buscar(id)  # garante 404 se o tutor não existir
    return PetService(db).listar(tutor_id=id)


@router.post("", response_model=TutorSaida, status_code=status.HTTP_201_CREATED,
             responses=erros(409, 422))
def criar(dados: TutorEntrada, db: Session = Depends(get_db)):
    """Cadastra um tutor. O CPF precisa ser válido e único (RN04)."""
    return TutorService(db).criar(dados)


@router.put("/{id}", response_model=TutorSaida, responses=erros(404, 409, 422))
def atualizar(id: int, dados: TutorEntrada, db: Session = Depends(get_db)):
    return TutorService(db).atualizar(id, dados)


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT, responses=erros(404, 409))
def excluir(id: int, db: Session = Depends(get_db)):
    """Exclui o tutor e seus pets. Bloqueado se houver agendamentos futuros (RN12)."""
    TutorService(db).excluir(id)
