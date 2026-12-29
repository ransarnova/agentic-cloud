from unittest.mock import Mock, patch

import pytest

from agentic_cloud.agents.architecture import (
    ArchitectureAgent,
    create_architecture_agent,
)
from agentic_cloud.core.config import Settings
from agentic_cloud.prompts.architecture import (
    ARCHITECTURE_SYSTEM_PROMPT,
)

AGENT_PATH = "agentic_cloud.agents.architecture.Agent"

MODEL_PATH = "agentic_cloud.agents.architecture.create_bedrock_model"

FACTORY_PATH = "agentic_cloud.agents.architecture.create_architecture_agent"


def test_create_architecture_agent():
    settings = Settings(_env_file=None)

    with (
        patch(MODEL_PATH) as mock_model,
        patch(AGENT_PATH) as mock_agent,
    ):
        result = create_architecture_agent(settings)

        mock_model.assert_called_once_with(settings)

        mock_agent.assert_called_once_with(
            model=mock_model.return_value,
            system_prompt=ARCHITECTURE_SYSTEM_PROMPT,
            tools=[],
            callback_handler=None,
        )

        assert result is mock_agent.return_value


@pytest.fixture
def architecture_agent():
    with patch(FACTORY_PATH) as factory:
        mock_agent = factory.return_value

        result = Mock()
        result.stop_reason = "end_turn"
        result.__str__ = Mock(return_value="Recommended AWS architecture.")

        mock_agent.return_value = result

        yield ArchitectureAgent(), mock_agent


def test_analyze_requirement(architecture_agent):
    agent, mock_agent = architecture_agent

    response = agent.analyze("Design a lending application.")

    assert response == "Recommended AWS architecture."

    mock_agent.assert_called_once_with("Design a lending application.")


def test_requirement_is_trimmed(architecture_agent):
    agent, mock_agent = architecture_agent

    agent.analyze("  Design an AWS application.  ")

    mock_agent.assert_called_once_with("Design an AWS application.")


@pytest.mark.parametrize("requirement", ["", " ", "\n\t"])
def test_empty_requirement(architecture_agent, requirement):
    agent, mock_agent = architecture_agent

    with pytest.raises(ValueError, match="cannot be empty"):
        agent.analyze(requirement)

    mock_agent.assert_not_called()


@pytest.mark.parametrize("requirement", [None, 123, []])
def test_invalid_requirement_type(
    architecture_agent,
    requirement,
):
    agent, mock_agent = architecture_agent

    with pytest.raises(TypeError, match="must be a string"):
        agent.analyze(requirement)

    mock_agent.assert_not_called()


def test_requirement_length_limit(architecture_agent):
    agent, mock_agent = architecture_agent

    with pytest.raises(ValueError, match="maximum allowed"):
        agent.analyze("a" * 12001)

    mock_agent.assert_not_called()


def test_requirement_at_length_limit(architecture_agent):
    agent, mock_agent = architecture_agent

    agent.analyze("a" * 12000)

    mock_agent.assert_called_once_with("a" * 12000)


@pytest.mark.parametrize(
    "stop_reason",
    [
        "max_tokens",
        "guardrail_intervened",
        "content_filtered",
        "tool_use",
    ],
)
def test_unexpected_stop_reason(
    architecture_agent,
    stop_reason,
):
    agent, mock_agent = architecture_agent

    mock_agent.return_value.stop_reason = stop_reason

    with pytest.raises(
        RuntimeError,
        match="Unexpected stop reason",
    ):
        agent.analyze("Design an AWS application.")


def test_model_failure_propagates(architecture_agent):
    agent, mock_agent = architecture_agent

    mock_agent.side_effect = RuntimeError("Model unavailable")

    with pytest.raises(RuntimeError, match="Model unavailable"):
        agent.analyze("Design an AWS application.")


def test_agent_instances_are_independent():
    with patch(FACTORY_PATH) as factory:
        first = Mock()
        second = Mock()

        factory.side_effect = [first, second]

        agent1 = ArchitectureAgent()
        agent2 = ArchitectureAgent()

        assert agent1._agent is not agent2._agent
        assert factory.call_count == 2
