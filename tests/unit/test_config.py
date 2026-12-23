import pytest
from pydantic import ValidationError

from agentic_cloud.core.config import Settings, get_settings


@pytest.fixture(autouse=True)
def isolate_settings(monkeypatch):
    """Isolate tests from local application configuration."""

    import os

    field_names = set(Settings.model_fields)

    for name in list(os.environ):
        if name.lower() in field_names:
            monkeypatch.delenv(name, raising=False)

    monkeypatch.setenv("APP_ENV", "dev")

    get_settings.cache_clear()

    yield

    get_settings.cache_clear()


def test_default_settings():
    settings = Settings(_env_file=None)

    assert settings.app_name == "agentic-cloud"
    assert settings.app_env == "dev"
    assert settings.resource_prefix == "agentic"
    assert settings.aws_region == "ap-south-1"
    assert settings.bedrock_max_tokens == 2048
    assert settings.bedrock_temperature == 0.2


def test_environment_override(monkeypatch):
    monkeypatch.setenv("APP_ENV", "qa")
    monkeypatch.setenv("BEDROCK_MAX_TOKENS", "1024")

    settings = Settings(_env_file=None)

    assert settings.app_env == "qa"
    assert settings.bedrock_max_tokens == 1024


def test_invalid_environment():
    with pytest.raises(ValidationError):
        Settings(
            app_env="invalid",
            _env_file=None,
        )


@pytest.mark.parametrize("temperature", [-0.1, 1.1])
def test_invalid_temperature(temperature):
    with pytest.raises(ValidationError):
        Settings(
            bedrock_temperature=temperature,
            _env_file=None,
        )


@pytest.mark.parametrize("max_tokens", [0, -1, 8193])
def test_invalid_max_tokens(max_tokens):
    with pytest.raises(ValidationError):
        Settings(
            bedrock_max_tokens=max_tokens,
            _env_file=None,
        )


def test_invalid_log_level():
    with pytest.raises(ValidationError):
        Settings(
            log_level="INVALID",
            _env_file=None,
        )


def test_invalid_resource_prefix():
    with pytest.raises(ValidationError):
        Settings(
            resource_prefix="Invalid Prefix",
            _env_file=None,
        )


def test_resource_name():
    settings = Settings(_env_file=None)

    assert settings.resource_name("gateway") == ("agentic-dev-gateway")


def test_resource_name_with_underscore():
    settings = Settings(_env_file=None)

    assert (
        settings.resource_name(
            "architect",
            separator="_",
        )
        == "agentic_dev_architect"
    )


def test_production_resource_name():
    settings = Settings(
        app_env="prod",
        _env_file=None,
    )

    assert settings.resource_name("gateway") == ("agentic-prod-gateway")


def test_multiword_component():
    settings = Settings(_env_file=None)

    assert (
        settings.resource_name(
            "deployment-workflow",
            separator="_",
        )
        == "agentic_dev_deployment_workflow"
    )


@pytest.mark.parametrize(
    "component",
    ["", "Invalid Name", "../gateway", "a--b"],
)
def test_invalid_component(component):
    settings = Settings(_env_file=None)

    with pytest.raises(ValueError):
        settings.resource_name(component)


def test_settings_immutable():
    settings = Settings(_env_file=None)

    with pytest.raises(ValidationError):
        settings.app_env = "prod"


def test_settings_cache(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)

    first = get_settings()
    second = get_settings()

    assert first is second
