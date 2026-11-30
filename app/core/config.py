"""Configurações da aplicação.

Os valores vêm de variáveis de ambiente (arquivo .env). Assim nenhuma senha
fica escrita no código que vai para o GitHub.
"""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Endereço de conexão do banco. No Docker aponta para o container "db".
    database_url: str = "postgresql+psycopg://petagenda:petagenda@localhost:5432/petagenda"

    # Chave usada para assinar o token JWT. Em produção deve ser longa e secreta.
    jwt_secret: str = "chave-de-desenvolvimento-troque-no-arquivo-env"
    jwt_algoritmo: str = "HS256"
    jwt_expira_minutos: int = 60

    # Usuário administrador criado automaticamente na primeira execução.
    admin_email: str = "admin@petagenda.com"
    admin_senha: str = "admin123"

    model_config = SettingsConfigDict(env_file=".env")


settings = Settings()
