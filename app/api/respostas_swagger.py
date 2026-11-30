"""Respostas de erro mostradas no Swagger. Reaproveitadas em todas as rotas: erros(404, 409)."""
from app.application.schemas import ErroSaida


def erros(*codigos: int) -> dict:
    descricoes = {
        401: "Não autenticado (token ausente, inválido ou vencido)",
        403: "Sem permissão (apenas administradores)",
        404: "Registro não encontrado",
        409: "Conflito (dado duplicado, horário ocupado ou vínculo existente)",
        422: "Dados inválidos ou regra de negócio violada",
    }
    return {c: {"model": ErroSaida, "description": descricoes[c]} for c in codigos}
