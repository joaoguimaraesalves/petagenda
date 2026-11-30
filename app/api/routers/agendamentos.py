from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import usuario_logado
from app.api.respostas_swagger import erros
from app.application.schemas import AgendamentoEntrada, AgendamentoSaida
from app.application.services import AgendamentoService
from app.infrastructure.database import get_db

router = APIRouter(prefix="/agendamentos", tags=["Agendamentos"],
                   dependencies=[Depends(usuario_logado)], responses=erros(401))


@router.get("", response_model=list[AgendamentoSaida])
def listar(db: Session = Depends(get_db)):
    """Lista os agendamentos em ordem de data."""
    return AgendamentoService(db).listar()


@router.get("/{id}", response_model=AgendamentoSaida, responses=erros(404))
def buscar(id: int, db: Session = Depends(get_db)):
    return AgendamentoService(db).buscar(id)


@router.post("", response_model=AgendamentoSaida, status_code=status.HTTP_201_CREATED,
             responses=erros(404, 409, 422))
def criar(dados: AgendamentoEntrada, db: Session = Depends(get_db)):
    """Cria um agendamento com status AGENDADO.

    Valida: não pode ser no passado (RN07), precisa estar no horário de
    funcionamento (RN08) e não pode cruzar com outro agendamento (RN09).
    """
    return AgendamentoService(db).criar(dados)


@router.put("/{id}", response_model=AgendamentoSaida, responses=erros(404, 409, 422))
def atualizar(id: int, dados: AgendamentoEntrada, db: Session = Depends(get_db)):
    """Remarca o agendamento (só se o status ainda for AGENDADO)."""
    return AgendamentoService(db).atualizar(id, dados)


@router.patch("/{id}/concluir", response_model=AgendamentoSaida, responses=erros(404, 422))
def concluir(id: int, db: Session = Depends(get_db)):
    """AGENDADO → CONCLUIDO (RN10)."""
    return AgendamentoService(db).concluir(id)


@router.patch("/{id}/cancelar", response_model=AgendamentoSaida, responses=erros(404, 422))
def cancelar(id: int, db: Session = Depends(get_db)):
    """AGENDADO → CANCELADO, com no mínimo 2 horas de antecedência (RN10 e RN11)."""
    return AgendamentoService(db).cancelar(id)


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT, responses=erros(404))
def excluir(id: int, db: Session = Depends(get_db)):
    """Remove o registro (para lançamentos feitos por engano)."""
    AgendamentoService(db).excluir(id)
