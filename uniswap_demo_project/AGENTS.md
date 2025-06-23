# Agent Guidance for Uniswap Data Ingestion Demo

This document provides guidance for AI agents working on this project. The primary goal of this project is to demonstrate proficiency in several key areas related to blockchain data platforms, as requested by the user.

## User-Defined Proficiencies to Demonstrate:

The user wants to highlight proficiency in the following areas:

1.  **Design and develop distributed systems in a principled way and take part in high impact architectural decisions.**
2.  **Engage in stimulating technical challenges in topics such as distributed systems, very large databases, SQL processing, data modelling, or systems performance.**
3.  **Assume ownership of components within our blockchain data platform such as data ingestion and decoding.**

## How This Project Demonstrates These Proficiencies:

This project, while simple in its current implementation, is structured and documented to showcase thinking aligned with these proficiencies. The demonstration is primarily through:

1.  **Code Structure and Modularity:**
    *   **`ingestion.py`**: Represents a typical data ingestion component.
    *   **`processing.py`**: Represents a data transformation/modelling component.
    *   **`main.py`**: Acts as a basic orchestrator.
    *   This separation allows for clear **ownership** of components. The `main.py` file's comments explicitly discuss how different teams/individuals would own these modules.

2.  **Embedded Design Notes (Critical for Demonstration):**
    *   **`ingestion.py`**: Contains comments under `if __name__ == "__main__":` that discuss:
        *   How this script would fit into a scheduled, robust, and monitored **distributed ingestion system** (e.g., using Airflow, Kafka).
        *   Considerations for scalability.
    *   **`processing.py`**: Contains comments that discuss:
        *   **Data modelling**: Moving from raw JSON to structured relational schemas (conceptual `daily_prices`, `tokens`, `pools` tables).
        *   **SQL processing**: Example SQL queries (e.g., for moving averages) that would be used if data were in a SQL database. This touches upon challenges in **very large databases** (partitioning, indexing needs implicitly).
        *   Further processing steps like cleaning, feature engineering, and loading to analytical stores.
    *   **`main.py`**: Contains extensive comments under `if __name__ == "__main__":` about:
        *   Production-level **orchestration** (Airflow, Prefect, etc.) for a distributed pipeline.
        *   Dependency management, parameterization, monitoring, alerting, and error handling in such a system.
        *   Reinforces the concept of **component ownership**.
    *   These comments are designed to show architectural thinking and engagement with topics like distributed systems, data modelling, SQL processing, and performance.

3.  **`README.md`:**
    *   Explains the project setup and how to run it.
    *   Highlights that design considerations are a key part of the demo.

4.  **Focus on "Principled Way":**
    *   The discussion of modularity, clear interfaces (even if simple), configuration management (via `.env`), and considerations for error handling, logging, and monitoring (in comments) points towards a principled approach to system design.

5.  **Addressing "Systems Performance":**
    *   Comments in `ingestion.py` touch upon batching, asynchronous operations, efficient serialization, and database write optimizations as performance considerations.

## Current Limitations & Agent Notes:

*   **Dependency Installation:** The agent development environment faced persistent errors with `run_in_bash_session` when trying to `pip install` dependencies (specifically `gql` and its own sub-dependencies), often citing "Argument list too long" or issues with `sudo` or file tracking even with `.gitignore`.
    *   **Action for Agent:** The code is written *as if* dependencies are installed. The `main.py` includes stubs for imported functions to allow conceptual execution if imports fail. When running or testing, assume these dependencies *should* be present in a standard Python environment. Do not get stuck on the `pip install` step if the environment continues to show issues; focus on the code logic and the explanatory power of the comments.
*   **API Key:** The project uses a placeholder for `THEGRAPH_API_KEY`. Actual execution against the Uniswap subgraph requires a valid key. The `README.md` instructs the user on how to obtain and set this.
*   **Error Handling:** Basic error handling is in place (e.g., `try-except` blocks for API calls and file operations). Production systems would require more sophisticated retry mechanisms, dead-letter queues, and alerting. This is alluded to in the comments.
*   **Testing:** No formal unit or integration tests are included in this phase to keep the initial scope focused on the core demonstration. In a real project, tests would be essential for each module. If extending, add tests.

## Future Agent Work (If Requested):

*   Implement more complex data transformations in `processing.py`.
*   Store data in a simple SQLite database to more concretely demonstrate SQL processing.
*   Add unit tests.
*   Expand the list of tokens/pools to ingest.

By focusing on the explanations embedded in the code and documentation, this project aims to satisfy the user's requirements for demonstrating high-level design and architectural thinking relevant to blockchain data platforms.
