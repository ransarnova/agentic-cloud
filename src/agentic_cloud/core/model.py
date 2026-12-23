from botocore.config import Config
from strands.models import BedrockModel

from agentic_cloud.core.config import Settings, get_settings


def create_bedrock_model(
    settings: Settings | None = None,
) -> BedrockModel:
    """Create a configured Bedrock model for Strands agents."""

    settings = settings if settings is not None else get_settings()

    boto_config = Config(
        connect_timeout=5,
        read_timeout=60,
        retries={
            "mode": "standard",
            "total_max_attempts": 3,
        },
    )

    return BedrockModel(
        model_id=settings.bedrock_model_id,
        region_name=settings.aws_region,
        max_tokens=settings.bedrock_max_tokens,
        temperature=settings.bedrock_temperature,
        boto_client_config=boto_config,
        streaming=True,
    )
