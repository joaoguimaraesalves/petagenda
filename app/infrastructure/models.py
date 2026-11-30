"""Modelos ORM: cada classe vira uma tabela no PostgreSQL.

Relacionamentos:
- Tutor 1:N Pet           (um tutor tem vários pets)
- Pet 1:N Agendamento     (um pet tem vários agendamentos)
- Servico 1:N Agendamento (um serviço aparece em vários agendamentos)
"""
from sqlalchemy import Column, DateTime, Enum, ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import relationship

from app.domain.enums import Perfil, StatusAgendamento
from app.infrastructure.database import Base


class Usuario(Base):
    __tablename__ = "usuarios"

    id = Column(Integer, primary_key=True)
    nome = Column(String(100), nullable=False)
    email = Column(String(120), unique=True, nullable=False)  # RN02: e-mail único
    senha_hash = Column(String(100), nullable=False)          # RN01: só o hash da senha
    perfil = Column(Enum(Perfil), nullable=False, default=Perfil.RECEPCIONISTA)


class Tutor(Base):
    __tablename__ = "tutores"

    id = Column(Integer, primary_key=True)
    nome = Column(String(100), nullable=False)
    cpf = Column(String(11), unique=True, nullable=False)  # RN04: CPF único
    telefone = Column(String(20), nullable=False)
    email = Column(String(120))

    # Permite fazer tutor.pets. O cascade apaga os pets junto com o tutor.
    pets = relationship("Pet", back_populates="tutor", cascade="all, delete-orphan")


class Pet(Base):
    __tablename__ = "pets"

    id = Column(Integer, primary_key=True)
    nome = Column(String(60), nullable=False)
    especie = Column(String(30), nullable=False)
    raca = Column(String(60))
    tutor_id = Column(Integer, ForeignKey("tutores.id"), nullable=False)  # RN05

    tutor = relationship("Tutor", back_populates="pets")
    agendamentos = relationship("Agendamento", back_populates="pet", cascade="all, delete-orphan")


class Servico(Base):
    __tablename__ = "servicos"

    id = Column(Integer, primary_key=True)
    nome = Column(String(60), nullable=False)
    preco = Column(Numeric(10, 2), nullable=False)    # Numeric: valor exato, ideal para dinheiro
    duracao_minutos = Column(Integer, nullable=False)

    agendamentos = relationship("Agendamento", back_populates="servico", cascade="all, delete-orphan")


class Agendamento(Base):
    __tablename__ = "agendamentos"

    id = Column(Integer, primary_key=True)
    pet_id = Column(Integer, ForeignKey("pets.id"), nullable=False)
    servico_id = Column(Integer, ForeignKey("servicos.id"), nullable=False)
    inicio = Column(DateTime, nullable=False)
    fim = Column(DateTime, nullable=False)  # calculado: início + duração do serviço
    status = Column(Enum(StatusAgendamento), nullable=False, default=StatusAgendamento.AGENDADO)
    observacao = Column(String(255))

    pet = relationship("Pet", back_populates="agendamentos")
    servico = relationship("Servico", back_populates="agendamentos")
