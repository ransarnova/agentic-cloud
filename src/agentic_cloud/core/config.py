
from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Centralized application configuration."""

    # Application configuration
    app_name: str = "agentic-cloud"
    app_env: Literal["dev", "qa", "prod"] = "dev"

    resource_prefix: str = Field(
        default="agentic",
        pattern=r"^[a-z][a-z0-9]*$",
        max_length=20,
    )

    # AWS configuration
    aws_region: str = "ap-south-1"

    # Foundation model configuration
    bedrock_model_id: str = "apac.amazon.nova-micro-v1:0"

    bedrock_max_tokens: int = Field(
        default=2048,
        ge=1,
        le=8192,
    )

    bedrock_temperature: float = Field(
        default=0.2,
        ge=0.0,
        le=1.0,
    )

    # Logging configuration
    log_level: Literal[
        "DEBUG",
        "INFO",
        "WARNING",
        "ERROR",
        "CRITICAL",
    ] = "INFO"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
        frozen=True,
    )

    def resource_name(
        self,
        component: str,
        separator: Literal["-", "_"] = "-",
    ) -> str:
        """Generate an environment-specific resource name."""

        if not component or any(
            not part.isascii() or not part.isalnum()
            or part != part.lower()
            for part in component.split("-")
        ):
            raise ValueError(
                "Component must contain lowercase ASCII letters "
                "or digits, optionally separated by hyphens."
            )

        normalized_component = component.replace("-", separator)

        return separator.join(
            (
                self.resource_prefix,
                self.app_env,
                normalized_component,
            )
        )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return cached application settings."""
    return Settings()
