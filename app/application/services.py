"""Casos de uso (camada de aplicação).

Cada serviço coordena um fluxo: recebe os dados da API, aplica as regras do
domínio e usa os repositórios para salvar ou buscar no banco.
"""
from datetime import datetime

from sqlalchemy.orm import Session

from app.application import schemas
from app.core.security import criar_token, gerar_hash_senha, verificar_senha
from app.domain import regras
from app.domain.enums import StatusAgendamento
from app.domain.exceptions import Conflito, NaoAutenticado, NaoEncontrado
from app.infrastructure.models import Agendamento, Pet, Servico, Tutor, Usuario
from app.infrastructure.repositories import (AgendamentoRepositorio, PetRepositorio,
                                             ServicoRepositorio, TutorRepositorio,
                                             UsuarioRepositorio)


def _obter_ou_404(repositorio, id: int, nome: str):
    """Busca pelo id ou levanta NaoEncontrado com mensagem amigável."""
    objeto = repositorio.buscar(id)
    if objeto is None:
        raise NaoEncontrado(f"{nome} com id {id} não encontrado.")
    return objeto


# =====================================================================
class AuthService:
    def __init__(self, db: Session):
        self.usuarios = UsuarioRepositorio(db)

    def login(self, email: str, senha: str) -> str:
        usuario = self.usuarios.buscar_por_email(email)
        # Mesma mensagem para e-mail ou senha errados: não damos pistas a um invasor.
        if usuario is None or not verificar_senha(senha, usuario.senha_hash):
            raise NaoAutenticado("E-mail ou senha inválidos.")
        return criar_token(usuario.id)


# =====================================================================
class UsuarioService:
    def __init__(self, db: Session):
        self.repo = UsuarioRepositorio(db)

    def listar(self):
        return self.repo.listar()

    def buscar(self, id: int):
        return _obter_ou_404(self.repo, id, "Usuário")

    def criar(self, dados: schemas.UsuarioEntrada) -> Usuario:
        self._garantir_email_unico(dados.email)
        usuario = Usuario(nome=dados.nome, email=dados.email, perfil=dados.perfil,
                          senha_hash=gerar_hash_senha(dados.senha))  # RN01
        return self.repo.salvar(usuario)

    def atualizar(self, id: int, dados: schemas.UsuarioAtualizacao) -> Usuario:
        usuario = self.buscar(id)
        self._garantir_email_unico(dados.email, ignorar_id=id)
        usuario.nome, usuario.email, usuario.perfil = dados.nome, dados.email, dados.perfil
        if dados.senha:  # só troca a senha se uma nova foi enviada
            usuario.senha_hash = gerar_hash_senha(dados.senha)
        return self.repo.salvar(usuario)

    def excluir(self, id: int, usuario_logado_id: int) -> None:
        if id == usuario_logado_id:
            raise Conflito("Você não pode excluir o próprio usuário.")
        self.repo.excluir(self.buscar(id))

    def _garantir_email_unico(self, email: str, ignorar_id: int | None = None) -> None:
        existente = self.repo.buscar_por_email(email)
        if existente and existente.id != ignorar_id:
            raise Conflito("Já existe um usuário com este e-mail.")  # RN02


# =====================================================================
class TutorService:
    def __init__(self, db: Session):
        self.repo = TutorRepositorio(db)
        self.agendamentos = AgendamentoRepositorio(db)

    def listar(self):
        return self.repo.listar()

    def buscar(self, id: int):
        return _obter_ou_404(self.repo, id, "Tutor")

    def criar(self, dados: schemas.TutorEntrada) -> Tutor:
        cpf = self._validar_cpf_unico(dados.cpf)
        tutor = Tutor(nome=dados.nome, cpf=cpf, telefone=dados.telefone, email=dados.email)
        return self.repo.salvar(tutor)

    def atualizar(self, id: int, dados: schemas.TutorEntrada) -> Tutor:
        tutor = self.buscar(id)
        tutor.cpf = self._validar_cpf_unico(dados.cpf, ignorar_id=id)
        tutor.nome, tutor.telefone, tutor.email = dados.nome, dados.telefone, dados.email
        return self.repo.salvar(tutor)

    def excluir(self, id: int) -> None:
        tutor = self.buscar(id)
        if self.agendamentos.tutor_tem_futuros(id):  # RN12
            raise Conflito("Tutor possui agendamentos futuros e não pode ser excluído.")
        self.repo.excluir(tutor)

    def _validar_cpf_unico(self, cpf: str, ignorar_id: int | None = None) -> str:
        cpf = regras.validar_cpf(cpf)  # RN04: CPF válido
        existente = self.repo.buscar_por_cpf(cpf)
        if existente and existente.id != ignorar_id:
            raise Conflito("Já existe um tutor com este CPF.")  # RN04: CPF único
        return cpf


# =====================================================================
class PetService:
    def __init__(self, db: Session):
        self.repo = PetRepositorio(db)
        self.tutores = TutorRepositorio(db)
        self.agendamentos = AgendamentoRepositorio(db)

    def listar(self, tutor_id: int | None = None):
        if tutor_id is not None:
            return self.repo.listar_por_tutor(tutor_id)
        return self.repo.listar()

    def buscar(self, id: int):
        return _obter_ou_404(self.repo, id, "Pet")

    def criar(self, dados: schemas.PetEntrada) -> Pet:
        _obter_ou_404(self.tutores, dados.tutor_id, "Tutor")  # RN05: tutor precisa existir
        return self.repo.salvar(Pet(**dados.model_dump()))

    def atualizar(self, id: int, dados: schemas.PetEntrada) -> Pet:
        pet = self.buscar(id)
        _obter_ou_404(self.tutores, dados.tutor_id, "Tutor")  # RN05
        for campo, valor in dados.model_dump().items():
            setattr(pet, campo, valor)
        return self.repo.salvar(pet)

    def excluir(self, id: int) -> None:
        pet = self.buscar(id)
        if self.agendamentos.pet_tem_futuros(id):  # RN12
            raise Conflito("Pet possui agendamentos futuros e não pode ser excluído.")
        self.repo.excluir(pet)


# =====================================================================
class ServicoService:
    """As validações de preço e duração (RN06) ficam no schema ServicoEntrada.
    A restrição a administradores (RN03) fica nas rotas (app/api/routers/servicos.py)."""

    def __init__(self, db: Session):
        self.repo = ServicoRepositorio(db)
        self.agendamentos = AgendamentoRepositorio(db)

    def listar(self):
        return self.repo.listar()

    def buscar(self, id: int):
        return _obter_ou_404(self.repo, id, "Serviço")

    def criar(self, dados: schemas.ServicoEntrada) -> Servico:
        return self.repo.salvar(Servico(**dados.model_dump()))

    def atualizar(self, id: int, dados: schemas.ServicoEntrada) -> Servico:
        servico = self.buscar(id)
        for campo, valor in dados.model_dump().items():
            setattr(servico, campo, valor)
        return self.repo.salvar(servico)

    def excluir(self, id: int) -> None:
        servico = self.buscar(id)
        if self.agendamentos.servico_tem_futuros(id):  # RN12
            raise Conflito("Serviço possui agendamentos futuros e não pode ser excluído.")
        self.repo.excluir(servico)


# =====================================================================
class AgendamentoService:
    def __init__(self, db: Session):
        self.repo = AgendamentoRepositorio(db)
        self.pets = PetRepositorio(db)
        self.servicos = ServicoRepositorio(db)

    def listar(self):
        return self.repo.listar()

    def buscar(self, id: int):
        return _obter_ou_404(self.repo, id, "Agendamento")

    def criar(self, dados: schemas.AgendamentoEntrada) -> Agendamento:
        agendamento = Agendamento(status=StatusAgendamento.AGENDADO)
        self._preencher_e_validar(agendamento, dados)
        return self.repo.salvar(agendamento)

    def atualizar(self, id: int, dados: schemas.AgendamentoEntrada) -> Agendamento:
        """Remarcar: só é permitido enquanto o status for AGENDADO."""
        agendamento = self.buscar(id)
        if agendamento.status != StatusAgendamento.AGENDADO:  # RN10
            raise Conflito("Só é possível alterar agendamentos com status AGENDADO.")
        self._preencher_e_validar(agendamento, dados)
        return self.repo.salvar(agendamento)

    def concluir(self, id: int) -> Agendamento:
        agendamento = self.buscar(id)
        regras.validar_mudanca_status(agendamento.status, StatusAgendamento.CONCLUIDO)  # RN10
        agendamento.status = StatusAgendamento.CONCLUIDO
        return self.repo.salvar(agendamento)

    def cancelar(self, id: int) -> Agendamento:
        agendamento = self.buscar(id)
        regras.validar_mudanca_status(agendamento.status, StatusAgendamento.CANCELADO)  # RN10
        regras.validar_cancelamento(agendamento.inicio, datetime.now())               # RN11
        agendamento.status = StatusAgendamento.CANCELADO
        return self.repo.salvar(agendamento)

    def excluir(self, id: int) -> None:
        self.repo.excluir(self.buscar(id))

    def _preencher_e_validar(self, agendamento: Agendamento,
                             dados: schemas.AgendamentoEntrada) -> None:
        _obter_ou_404(self.pets, dados.pet_id, "Pet")
        servico = _obter_ou_404(self.servicos, dados.servico_id, "Serviço")

        inicio = dados.inicio.replace(tzinfo=None, second=0, microsecond=0)
        fim = regras.calcular_fim(inicio, servico.duracao_minutos)

        regras.validar_horario_agendamento(inicio, fim, datetime.now())  # RN07 e RN08

        conflitos = self.repo.buscar_conflitos(inicio, fim, ignorar_id=agendamento.id)  # RN09
        if conflitos:
            outro = conflitos[0]
            raise Conflito(
                f"Horário já ocupado das {outro.inicio:%H:%M} às {outro.fim:%H:%M}."
            )

        agendamento.pet_id = dados.pet_id
        agendamento.servico_id = dados.servico_id
        agendamento.inicio = inicio
        agendamento.fim = fim
        agendamento.observacao = dados.observacao
