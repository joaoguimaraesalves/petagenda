"""Schemas (Pydantic): formato dos dados que entram e saem da API.

O Pydantic valida tipos e limites automaticamente. Se algo vier errado,
a requisição é recusada antes de chegar à regra de negócio.
"""
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.domain.enums import Perfil, StatusAgendamento


class SaidaBase(BaseModel):
    # Permite criar o schema direto a partir do objeto do banco (ORM).
    model_config = ConfigDict(from_attributes=True)


# ---------- Erro padrão (documentado no Swagger) ----------
class ErroSaida(BaseModel):
    erro: str = Field(examples=["Conflito"])
    mensagem: str = Field(examples=["Já existe um tutor com este CPF."])
    detalhes: list[str] | None = None


# ---------- Autenticação ----------
class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ---------- Usuário ----------
class UsuarioEntrada(BaseModel):
    nome: str = Field(min_length=2, max_length=100)
    email: EmailStr
    senha: str = Field(min_length=6, max_length=72)
    perfil: Perfil = Perfil.RECEPCIONISTA


class UsuarioAtualizacao(BaseModel):
    nome: str = Field(min_length=2, max_length=100)
    email: EmailStr
    senha: str | None = Field(default=None, min_length=6, max_length=72)  # opcional
    perfil: Perfil


class UsuarioSaida(SaidaBase):
    id: int
    nome: str
    email: str
    perfil: Perfil
    # Repare: a senha (nem o hash) nunca sai na resposta.


# ---------- Tutor ----------
class TutorEntrada(BaseModel):
    nome: str = Field(min_length=2, max_length=100)
    cpf: str = Field(examples=["529.982.247-25"])
    telefone: str = Field(min_length=8, max_length=20)
    email: EmailStr | None = None


class TutorSaida(SaidaBase):
    id: int
    nome: str
    cpf: str
    telefone: str
    email: str | None


# ---------- Pet ----------
class PetEntrada(BaseModel):
    nome: str = Field(min_length=1, max_length=60)
    especie: str = Field(min_length=2, max_length=30, examples=["Cachorro"])
    raca: str | None = Field(default=None, max_length=60)
    tutor_id: int


class PetSaida(SaidaBase):
    id: int
    nome: str
    especie: str
    raca: str | None
    tutor_id: int


# ---------- Serviço ----------
class ServicoEntrada(BaseModel):
    nome: str = Field(min_length=2, max_length=60, examples=["Banho"])
    preco: Decimal = Field(gt=0, max_digits=10, decimal_places=2)  # RN06: preço > 0
    duracao_minutos: int = Field(ge=15, le=240)                     # RN06: 15 a 240 min


class ServicoSaida(SaidaBase):
    id: int
    nome: str
    preco: Decimal
    duracao_minutos: int


# ---------- Agendamento ----------
class AgendamentoEntrada(BaseModel):
    pet_id: int
    servico_id: int
    inicio: datetime = Field(examples=["2026-12-05T10:00:00"])
    observacao: str | None = Field(default=None, max_length=255)


class AgendamentoSaida(SaidaBase):
    id: int
    pet_id: int
    servico_id: int
    inicio: datetime
    fim: datetime
    status: StatusAgendamento
    observacao: str | None
