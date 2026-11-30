from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import somente_admin, usuario_logado
from app.api.respostas_swagger import erros
from app.application.schemas import ServicoEntrada, ServicoSaida
from app.application.services import ServicoService
from app.infrastructure.database import get_db

router = APIRouter(prefix="/servicos", tags=["Serviços"], responses=erros(401))


# Consultar: qualquer usuário logado
@router.get("", response_model=list[ServicoSaida], dependencies=[Depends(usuario_logado)])
def listar(db: Session = Depends(get_db)):
    return ServicoService(db).listar()


@router.get("/{id}", response_model=ServicoSaida, responses=erros(404),
            dependencies=[Depends(usuario_logado)])
def buscar(id: int, db: Session = Depends(get_db)):
    return ServicoService(db).buscar(id)


# Criar, alterar e excluir: somente ADMIN (RN03)
@router.post("", response_model=ServicoSaida, status_code=status.HTTP_201_CREATED,
             responses=erros(403, 422), dependencies=[Depends(somente_admin)])
def criar(dados: ServicoEntrada, db: Session = Depends(get_db)):
    """Preço maior que zero e duração de 15 a 240 minutos (RN06)."""
    return ServicoService(db).criar(dados)


@router.put("/{id}", response_model=ServicoSaida, responses=erros(403, 404, 422),
            dependencies=[Depends(somente_admin)])
def atualizar(id: int, dados: ServicoEntrada, db: Session = Depends(get_db)):
    return ServicoService(db).atualizar(id, dados)


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT,
               responses=erros(403, 404, 409), dependencies=[Depends(somente_admin)])
def excluir(id: int, db: Session = Depends(get_db)):
    """Bloqueado se houver agendamentos futuros para o serviço (RN12)."""
    ServicoService(db).excluir(id)
