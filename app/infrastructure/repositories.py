"""Repositórios: o único lugar que conversa com o banco.

Os serviços pedem dados aos repositórios e não escrevem consultas.
RepositorioBase tem o CRUD comum; cada repositório filho diz qual tabela usa
(atributo "modelo") e acrescenta as consultas específicas dele.
"""
from datetime import datetime

from sqlalchemy.orm import Session

from app.domain.enums import StatusAgendamento
from app.infrastructure.models import Agendamento, Pet, Servico, Tutor, Usuario


class RepositorioBase:
    modelo = None  # cada filho troca pela sua classe (Tutor, Pet, ...)

    def __init__(self, db: Session):
        self.db = db

    def listar(self):
        return self.db.query(self.modelo).order_by(self.modelo.id).all()

    def buscar(self, id: int):
        return self.db.get(self.modelo, id)  # None se não existir

    def salvar(self, objeto):
        self.db.add(objeto)
        self.db.commit()         # grava no banco
        self.db.refresh(objeto)  # recarrega (pega o id gerado)
        return objeto

    def excluir(self, objeto):
        self.db.delete(objeto)
        self.db.commit()


class UsuarioRepositorio(RepositorioBase):
    modelo = Usuario

    def buscar_por_email(self, email: str):
        return self.db.query(Usuario).filter(Usuario.email == email).first()


class TutorRepositorio(RepositorioBase):
    modelo = Tutor

    def buscar_por_cpf(self, cpf: str):
        return self.db.query(Tutor).filter(Tutor.cpf == cpf).first()


class PetRepositorio(RepositorioBase):
    modelo = Pet

    def listar_por_tutor(self, tutor_id: int):
        return self.db.query(Pet).filter(Pet.tutor_id == tutor_id).order_by(Pet.id).all()


class ServicoRepositorio(RepositorioBase):
    modelo = Servico


class AgendamentoRepositorio(RepositorioBase):
    modelo = Agendamento

    def listar(self):
        return self.db.query(Agendamento).order_by(Agendamento.inicio).all()

    def buscar_conflitos(self, inicio: datetime, fim: datetime, ignorar_id: int | None = None):
        """RN09: agendamentos ativos cujo horário cruza com o novo horário.

        Dois horários se cruzam quando um começa antes do outro terminar.
        """
        consulta = self.db.query(Agendamento).filter(
            Agendamento.status == StatusAgendamento.AGENDADO,
            Agendamento.inicio < fim,
            Agendamento.fim > inicio,
        )
        if ignorar_id is not None:  # ao remarcar, o próprio agendamento não conta
            consulta = consulta.filter(Agendamento.id != ignorar_id)
        return consulta.all()

    def _futuros(self):
        """Agendamentos ainda com status AGENDADO e que não aconteceram."""
        return self.db.query(Agendamento).filter(
            Agendamento.status == StatusAgendamento.AGENDADO,
            Agendamento.inicio > datetime.now(),
        )

    # RN12: usados antes de excluir tutor, pet ou serviço
    def tutor_tem_futuros(self, tutor_id: int) -> bool:
        return self._futuros().join(Pet).filter(Pet.tutor_id == tutor_id).count() > 0

    def pet_tem_futuros(self, pet_id: int) -> bool:
        return self._futuros().filter(Agendamento.pet_id == pet_id).count() > 0

    def servico_tem_futuros(self, servico_id: int) -> bool:
        return self._futuros().filter(Agendamento.servico_id == servico_id).count() > 0
