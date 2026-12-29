from strands import Agent

from agentic_cloud.core.config import Settings
from agentic_cloud.core.model import create_bedrock_model
from agentic_cloud.prompts.architecture import (
    ARCHITECTURE_SYSTEM_PROMPT,
)


def create_architecture_agent(
    settings: Settings | None = None,
) -> Agent:
    """Create an AWS Architecture Agent."""

    model = create_bedrock_model(settings)

    return Agent(
        model=model,
        system_prompt=ARCHITECTURE_SYSTEM_PROMPT,
        tools=[],
        callback_handler=None,
    )


class ArchitectureAgent:
    """Application interface for architecture recommendations."""

    def __init__(
        self,
        settings: Settings | None = None,
    ) -> None:
        self._agent = create_architecture_agent(settings)

    def analyze(self, requirement: str) -> str:
        """Analyze a requirement and return a recommendation."""

        if not isinstance(requirement, str):
            raise TypeError("Requirement must be a string.")

        requirement = requirement.strip()

        if not requirement:
            raise ValueError("Requirement cannot be empty.")

        if len(requirement) > 12000:
            raise ValueError("Requirement exceeds the maximum allowed length.")

        result = self._agent(requirement)

        if result.stop_reason != "end_turn":
            raise RuntimeError(f"Unexpected stop reason: {result.stop_reason}")

        return str(result)
