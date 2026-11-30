"""Tratamento centralizado de erros.

Toda exceção vira uma resposta JSON padronizada:
    {"erro": "Conflito", "mensagem": "Já existe um tutor com este CPF."}
Assim o front-end sempre sabe onde encontrar a mensagem para mostrar.
"""
import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError

from app.domain.exceptions import (AcessoNegado, Conflito, ErroDeDominio, NaoAutenticado,
                                   NaoEncontrado, RegraDeNegocioViolada)

log = logging.getLogger("petagenda")

# Qual código HTTP corresponde a cada erro do domínio
STATUS_POR_ERRO = {
    RegraDeNegocioViolada: 422,
    NaoEncontrado: 404,
    Conflito: 409,
    NaoAutenticado: 401,
    AcessoNegado: 403,
}


def _resposta(status: int, erro: str, mensagem: str, detalhes=None) -> JSONResponse:
    corpo = {"erro": erro, "mensagem": mensagem}
    if detalhes:
        corpo["detalhes"] = detalhes
    return JSONResponse(status_code=status, content=corpo)


def _traduzir(erro: dict) -> str:
    """Mensagens do Pydantic em português (as mais comuns). As demais ficam no original."""
    limite = erro.get("ctx", {})
    mensagens = {
        "missing": "campo obrigatório",
        "string_too_short": f"mínimo de {limite.get('min_length')} caracteres",
        "string_too_long": f"máximo de {limite.get('max_length')} caracteres",
        "greater_than": f"deve ser maior que {limite.get('gt')}",
        "greater_than_equal": f"deve ser no mínimo {limite.get('ge')}",
        "less_than_equal": f"deve ser no máximo {limite.get('le')}",
        "int_parsing": "deve ser um número inteiro",
        "decimal_parsing": "deve ser um número",
        "datetime_from_date_parsing": "data e hora inválidas",
        "value_error": "valor inválido (verifique o formato)",
    }
    return mensagens.get(erro["type"], erro["msg"])


def registrar_tratadores(app: FastAPI) -> None:

    @app.exception_handler(ErroDeDominio)
    async def erro_dominio(request: Request, exc: ErroDeDominio):
        status = STATUS_POR_ERRO.get(type(exc), 400)
        resposta = _resposta(status, type(exc).__name__, exc.mensagem)
        if status == 401:
            resposta.headers["WWW-Authenticate"] = "Bearer"
        return resposta

    @app.exception_handler(RequestValidationError)
    async def erro_validacao(request: Request, exc: RequestValidationError):
        # Transforma a lista técnica do Pydantic em algo legível: "campo: problema"
        detalhes = []
        for e in exc.errors():
            campo = ".".join(str(p) for p in e["loc"] if p != "body")
            detalhes.append(f"{campo}: {_traduzir(e)}")
        return _resposta(422, "DadosInvalidos", "Verifique os campos enviados.", detalhes)

    @app.exception_handler(IntegrityError)
    async def erro_integridade(request: Request, exc: IntegrityError):
        # Rede de segurança: o banco recusou (ex.: chave única duplicada).
        return _resposta(409, "Conflito", "Operação viola uma restrição do banco de dados.")

    @app.exception_handler(Exception)
    async def erro_inesperado(request: Request, exc: Exception):
        # Erro não previsto: registra no log completo, mas não expõe detalhes ao usuário.
        log.exception("Erro inesperado em %s %s", request.method, request.url.path)
        return _resposta(500, "ErroInterno", "Ocorreu um erro inesperado. Tente novamente.")
