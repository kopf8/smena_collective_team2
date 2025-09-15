from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Настройки приложения."""

    postgres_user: str = Field(alias="POSTGRES_USER")
    postgres_password: str = Field(alias="POSTGRES_PASSWORD")
    postgres_db: str = Field(alias="POSTGRES_DB")
    postgres_server: str = Field(alias="POSTGRES_SERVER")
    postgres_port: int = Field(alias="POSTGRES_PORT")

    @property
    def database_url(self) -> str:
        """Создание строки подключения к базе данных."""
        return (
            f'postgresql+asyncpg://{self.postgres_user}:{self.postgres_password}@'
            f'{self.postgres_server}:{self.postgres_port}/{self.postgres_db}'
        )

    bot_name: str = Field(alias="BOT_NAME")
    token: str = Field(alias="TOKEN")
    webhook_host: str = Field(alias="WEBHOOK_HOST")
    webhook_path: str = Field(alias="WEBHOOK_PATH")
    web_server_host: str = Field(alias="WEB_SERVER_HOST")
    web_server_port: int = Field(alias="WEB_SERVER_PORT")
    secret_key: str = Field(default="your-secret-key-here", alias="SECRET_KEY")

    first_superuser_first_name: str = Field(
        alias="FIRST_SUPERUSER_FIRST_NAME")
    first_superuser_last_name: str = Field(
        alias="FIRST_SUPERUSER_LAST_NAME")
    first_superuser_middle_name: str = Field(
        alias="FIRST_SUPERUSER_MIDDLE_NAME")
    first_superuser_telegram_id: int = Field(
        default=0, alias="FIRST_SUPERUSER_TELEGRAM_ID")
    first_superuser_role: str = Field(
        default='INTERN', alias="FIRST_SUPERUSER_ROLE")
    first_superuser_email: str = Field(
        alias="FIRST_SUPERUSER_EMAIL")
    first_superuser_phone: str = Field(
        alias="FIRST_SUPERUSER_PHONE")
    first_superuser_additional_info: str = Field(
        default=None, alias="FIRST_SUPERUSER_ADDITIONAL_INFO")
    first_superuser_timezone: int = Field(
        default=0, alias="FIRST_SUPERUSER_TIMEZONE")
    first_superuser_password: str = Field(
        default=None, alias="FIRST_SUPERUSER_PASSWORD")

    model_config = SettingsConfigDict(
        env_file="../infra/.env",
        case_sensitive=False)


settings = Settings()
