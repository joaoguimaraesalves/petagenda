"""Segurança: hash de senha (bcrypt) e token de acesso (JWT).

RN01 - a senha nunca é salva em texto puro, apenas o hash.
"""
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt

from app.core.config import settings


def gerar_hash_senha(senha: str) -> str:
    # gensalt() cria um "sal" aleatório: duas senhas iguais geram hashes diferentes.
    return bcrypt.hashpw(senha.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verificar_senha(senha: str, senha_hash: str) -> bool:
    # O bcrypt refaz o hash com o mesmo sal e compara. Não existe "descriptografar".
    return bcrypt.checkpw(senha.encode("utf-8"), senha_hash.encode("utf-8"))


def criar_token(usuario_id: int) -> str:
    expira_em = datetime.now(timezone.utc) + timedelta(minutes=settings.jwt_expira_minutos)
    # "sub" (subject) = quem é o dono do token; "exp" = quando ele vence.
    dados = {"sub": str(usuario_id), "exp": expira_em}
    return jwt.encode(dados, settings.jwt_secret, algorithm=settings.jwt_algoritmo)


def ler_token(token: str) -> int | None:
    """Devolve o id do usuário, ou None se o token for inválido ou estiver vencido."""
    try:
        dados = jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_algoritmo])
        return int(dados["sub"])
    except (jwt.PyJWTError, KeyError, ValueError):
        return None
