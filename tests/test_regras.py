"""Testes unitários das regras de negócio (camada de domínio, sem banco)."""
from datetime import datetime

import pytest

from app.domain import regras
from app.domain.enums import StatusAgendamento
from app.domain.exceptions import RegraDeNegocioViolada

# Uma segunda-feira qualquer, às 09:00, usada como "agora" nos testes.
AGORA = datetime(2026, 12, 7, 9, 0)


def test_cpf_valido_e_invalido():  # RN04
    assert regras.cpf_valido("529.982.247-25") is True
    assert regras.cpf_valido("529.982.247-24") is False  # dígito verificador errado
    assert regras.cpf_valido("111.111.111-11") is False  # todos os dígitos iguais
    assert regras.cpf_valido("123") is False


def test_nao_permite_agendar_no_passado():  # RN07
    inicio = datetime(2026, 12, 7, 8, 0)  # uma hora antes de AGORA
    with pytest.raises(RegraDeNegocioViolada, match="passado"):
        regras.validar_horario_agendamento(inicio, regras.calcular_fim(inicio, 60), AGORA)


def test_nao_permite_agendar_no_domingo():  # RN08
    inicio = datetime(2026, 12, 13, 10, 0)  # domingo
    with pytest.raises(RegraDeNegocioViolada, match="domingos"):
        regras.validar_horario_agendamento(inicio, regras.calcular_fim(inicio, 60), AGORA)


def test_servico_precisa_terminar_ate_18h():  # RN08
    inicio = datetime(2026, 12, 7, 17, 30)
    fim = regras.calcular_fim(inicio, 60)  # terminaria 18:30
    with pytest.raises(RegraDeNegocioViolada, match="18:00"):
        regras.validar_horario_agendamento(inicio, fim, AGORA)


def test_deteccao_de_sobreposicao():  # RN09
    dez, onze, meio_dia = (datetime(2026, 12, 7, h, 0) for h in (10, 11, 12))
    dez_e_meia = datetime(2026, 12, 7, 10, 30)
    assert regras.horarios_se_sobrepoem(dez, onze, dez_e_meia, meio_dia) is True
    assert regras.horarios_se_sobrepoem(dez, onze, onze, meio_dia) is False  # encostar não é cruzar


def test_status_final_nao_pode_mudar():  # RN10
    with pytest.raises(RegraDeNegocioViolada):
        regras.validar_mudanca_status(StatusAgendamento.CONCLUIDO, StatusAgendamento.CANCELADO)
    # E a transição permitida não levanta erro:
    regras.validar_mudanca_status(StatusAgendamento.AGENDADO, StatusAgendamento.CANCELADO)


def test_cancelamento_exige_2_horas_de_antecedencia():  # RN11
    with pytest.raises(RegraDeNegocioViolada, match="2 horas"):
        regras.validar_cancelamento(datetime(2026, 12, 7, 10, 0), AGORA)  # falta 1h
    regras.validar_cancelamento(datetime(2026, 12, 7, 11, 0), AGORA)       # faltam 2h: ok
