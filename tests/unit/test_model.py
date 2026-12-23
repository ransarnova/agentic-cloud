from unittest.mock import patch

from agentic_cloud.core.config import Settings
from agentic_cloud.core.model import create_bedrock_model

MODEL_PATH = "agentic_cloud.core.model.BedrockModel"


def test_create_bedrock_model():
    settings = Settings(_env_file=None)

    with patch(MODEL_PATH) as mock_model:
        result = create_bedrock_model(settings)

        assert result is mock_model.return_value
        mock_model.assert_called_once()

        kwargs = mock_model.call_args.kwargs

        assert kwargs["model_id"] == settings.bedrock_model_id
        assert kwargs["region_name"] == settings.aws_region
        assert kwargs["max_tokens"] == settings.bedrock_max_tokens
        assert kwargs["temperature"] == settings.bedrock_temperature
        assert kwargs["streaming"] is True


def test_custom_model_configuration():
    settings = Settings(
        aws_region="ap-southeast-1",
        bedrock_model_id="amazon.nova-micro-v1:0",
        bedrock_max_tokens=512,
        bedrock_temperature=0.1,
        _env_file=None,
    )

    with patch(MODEL_PATH) as mock_model:
        create_bedrock_model(settings)

        kwargs = mock_model.call_args.kwargs

        assert kwargs["region_name"] == "ap-southeast-1"
        assert kwargs["model_id"] == "amazon.nova-micro-v1:0"
        assert kwargs["max_tokens"] == 512
        assert kwargs["temperature"] == 0.1


def test_boto_client_configuration():
    settings = Settings(_env_file=None)

    with patch(MODEL_PATH) as mock_model:
        create_bedrock_model(settings)

        config = mock_model.call_args.kwargs["boto_client_config"]

        assert config.connect_timeout == 5
        assert config.read_timeout == 60
        assert config.retries["mode"] == "standard"
        assert config.retries["total_max_attempts"] == 3


def test_default_settings_used():
    settings = Settings(_env_file=None)

    with (
        patch(
            "agentic_cloud.core.model.get_settings",
            return_value=settings,
        ) as mock_settings,
        patch(MODEL_PATH) as mock_model,
    ):
        result = create_bedrock_model()

        mock_settings.assert_called_once_with()
        mock_model.assert_called_once()

        assert result is mock_model.return_value
