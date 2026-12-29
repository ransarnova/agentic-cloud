from time import perf_counter

from agentic_cloud.agents.architecture import ArchitectureAgent

LENDING_REQUIREMENT = """
We are building a lending application for a financial
services company.

Business requirements:

- Customers must authenticate before submitting
  loan applications.
- The application must expose REST APIs.
- Loan application data must be securely stored.
- The system must support high availability.
- Development, QA and production environments
  must be isolated.
- Application logs must be centrally monitored.
- Infrastructure costs must be optimized.
- Infrastructure must be managed using IaC.

Design an appropriate AWS architecture.

Identify missing requirements, document assumptions,
and explain the architectural trade-offs.
"""


def main() -> None:
    agent = ArchitectureAgent()

    print("--- Business Requirement ---")
    print(LENDING_REQUIREMENT)

    start_time = perf_counter()

    recommendation = agent.analyze(LENDING_REQUIREMENT)

    elapsed_time = perf_counter() - start_time

    print("\n--- Architecture Recommendation ---")
    print(recommendation)

    print("\n--- Execution Summary ---")
    print(f"Elapsed time: {elapsed_time:.2f} seconds")


if __name__ == "__main__":
    main()
