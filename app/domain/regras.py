"""Regras de negócio do PetAgenda.

São funções puras: recebem dados, validam e levantam exceção se algo estiver
errado. Não acessam banco nem HTTP, por isso são fáceis de testar e explicar.
"""
from datetime import datetime, time, timedelta

from app.domain.enums import StatusAgendamento
from app.domain.exceptions import RegraDeNegocioViolada

HORA_ABERTURA = time(8, 0)
HORA_FECHAMENTO = time(18, 0)
DOMINGO = 6  # datetime.weekday(): segunda = 0 ... domingo = 6
ANTECEDENCIA_MINIMA_CANCELAMENTO = timedelta(hours=2)


# ---------- RN04: CPF válido ----------
def limpar_cpf(cpf: str) -> str:
    """Remove pontos, traço e espaços: '123.456.789-09' -> '12345678909'."""
    return "".join(c for c in cpf if c.isdigit())


def cpf_valido(cpf: str) -> bool:
    cpf = limpar_cpf(cpf)
    # Precisa ter 11 dígitos e não pode ser tudo igual (ex.: 111.111.111-11).
    if len(cpf) != 11 or cpf == cpf[0] * 11:
        return False

    # Calcula os dois dígitos verificadores (algoritmo oficial da Receita).
    for posicao in (9, 10):
        soma = sum(int(cpf[i]) * ((posicao + 1) - i) for i in range(posicao))
        digito = (soma * 10) % 11
        if digito == 10:
            digito = 0
        if digito != int(cpf[posicao]):
            return False
    return True


def validar_cpf(cpf: str) -> str:
    """Devolve o CPF só com números ou levanta erro se for inválido."""
    if not cpf_valido(cpf):
        raise RegraDeNegocioViolada("CPF inválido.")
    return limpar_cpf(cpf)


# ---------- RN07 e RN08: data e horário do agendamento ----------
def calcular_fim(inicio: datetime, duracao_minutos: int) -> datetime:
    return inicio + timedelta(minutes=duracao_minutos)


def validar_horario_agendamento(inicio: datetime, fim: datetime, agora: datetime) -> None:
    # RN07 - não agendar no passado
    if inicio <= agora:
        raise RegraDeNegocioViolada("Não é possível agendar em data ou horário no passado.")

    # RN08 - segunda a sábado
    if inicio.weekday() == DOMINGO:
        raise RegraDeNegocioViolada("O pet shop não abre aos domingos.")

    # RN08 - das 8h às 18h, e o serviço precisa terminar até as 18h
    if inicio.time() < HORA_ABERTURA:
        raise RegraDeNegocioViolada("O atendimento começa às 08:00.")
    if fim.date() != inicio.date() or fim.time() > HORA_FECHAMENTO:
        raise RegraDeNegocioViolada("O serviço precisa terminar até as 18:00.")


# ---------- RN09: sobreposição de horários ----------
def horarios_se_sobrepoem(inicio_a: datetime, fim_a: datetime,
                          inicio_b: datetime, fim_b: datetime) -> bool:
    """Dois intervalos se cruzam quando um começa antes do outro terminar.

    Ex.: 10:00-11:00 e 10:30-11:30 se sobrepõem. 10:00-11:00 e 11:00-12:00 não.
    """
    return inicio_a < fim_b and inicio_b < fim_a


# ---------- RN10: mudança de status ----------
TRANSICOES_PERMITIDAS = {
    StatusAgendamento.AGENDADO: {StatusAgendamento.CONCLUIDO, StatusAgendamento.CANCELADO},
    StatusAgendamento.CONCLUIDO: set(),   # status final
    StatusAgendamento.CANCELADO: set(),   # status final
}


def validar_mudanca_status(atual: StatusAgendamento, novo: StatusAgendamento) -> None:
    if novo not in TRANSICOES_PERMITIDAS[atual]:
        raise RegraDeNegocioViolada(
            f"Não é possível mudar o status de {atual.value} para {novo.value}."
        )


# ---------- RN11: antecedência para cancelar ----------
def validar_cancelamento(inicio: datetime, agora: datetime) -> None:
    if inicio - agora < ANTECEDENCIA_MINIMA_CANCELAMENTO:
        raise RegraDeNegocioViolada(
            "O cancelamento só é permitido com pelo menos 2 horas de antecedência."
        )
