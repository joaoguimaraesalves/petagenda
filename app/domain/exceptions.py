"""Exceções do domínio.

O domínio só "levanta" o erro com uma mensagem clara. Quem decide qual
código HTTP devolver é a camada de API (app/api/error_handlers.py).
"""


class ErroDeDominio(Exception):
    """Classe base de todos os erros esperados do sistema."""

    def __init__(self, mensagem: str):
        super().__init__(mensagem)
        self.mensagem = mensagem


class RegraDeNegocioViolada(ErroDeDominio):
    """Uma regra de negócio (RN) foi descumprida. Vira HTTP 422."""


class NaoEncontrado(ErroDeDominio):
    """O registro pedido não existe. Vira HTTP 404."""


class Conflito(ErroDeDominio):
    """Dado duplicado ou operação que conflita com outro registro. Vira HTTP 409."""


class NaoAutenticado(ErroDeDominio):
    """Login inválido ou token ausente/vencido. Vira HTTP 401."""


class AcessoNegado(ErroDeDominio):
    """Usuário logado, mas sem permissão para a ação. Vira HTTP 403."""
