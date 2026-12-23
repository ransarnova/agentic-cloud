import json
from time import perf_counter

from strands import Agent

from agentic_cloud.core.config import get_settings
from agentic_cloud.core.model import create_bedrock_model


def main() -> None:
    settings = get_settings()

    model = create_bedrock_model(settings)

    agent = Agent(
        model=model,
        system_prompt=(
            "You are an AWS cloud engineering assistant. "
            "Provide concise and technically accurate responses."
        ),
        callback_handler=None,
        tools=[],
    )

    prompt = (
        "Explain the difference between AWS Lambda "
        "and Amazon ECS Fargate in three concise points."
    )

    print(f"Model: {settings.bedrock_model_id}")
    print(f"Region: {settings.aws_region}")
    print(f"Prompt: {prompt}")

    start_time = perf_counter()

    result = agent(prompt)

    elapsed_time = perf_counter() - start_time

    print("\n--- Model Response ---")
    print(result)

    print("\n--- Execution Metrics ---")
    print(f"Elapsed time: {elapsed_time:.2f} seconds")
    print(f"Stop reason: {result.stop_reason}")

    print("\n--- Agent Metrics ---")
    print(
        json.dumps(
            result.metrics.get_summary(),
            indent=2,
            default=str,
        )
    )


if __name__ == "__main__":
    main()
