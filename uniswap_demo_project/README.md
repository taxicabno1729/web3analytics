# Uniswap v3 Daily Token Price Ingestion Demo

This project demonstrates a basic pipeline for ingesting daily token price data from the Uniswap v3 subgraph using its GraphQL API. It is designed to showcase an understanding of data ingestion, processing, and considerations for building components within a larger blockchain data platform.

## Project Purpose

The primary goal is to illustrate proficiency in areas such as:
- Data ingestion from external APIs (GraphQL).
- Basic data processing and transformation.
- Design considerations for distributed systems, data modeling, SQL processing, and systems performance.
- Component ownership within a data platform.

This project fetches daily price data for specified Uniswap v3 pools (e.g., WETH/USDC) and saves it to JSON files. It also includes conceptual placeholders and extensive comments discussing how these components would evolve in a production environment.

## Modules

- **`ingestion.py`**: Handles connecting to the Uniswap v3 GraphQL API, fetching daily price and volume data for specified pools, and saving it locally.
- **`processing.py`**: Placeholder for transforming raw ingested data, performing calculations, and preparing it for analytical use. Contains examples and notes on data modeling.
- **`main.py`**: Orchestrates the ingestion and conceptual processing steps. Contains notes on how this orchestration would be managed in a production data pipeline.
- **`.env.example`**: Template for the `.env` file needed to store the API key.

## Setup

1.  **Python Environment**:
    *   Ensure you have Python 3.8+ installed.
    *   It's recommended to use a virtual environment:
        ```bash
        python3 -m venv venv
        source venv/bin/activate  # On Windows: venv\Scripts\activate
        ```

2.  **Install Dependencies**:
    *   The necessary Python packages are `python-dotenv` and `gql[requests]`.
    *   Install them using pip:
        ```bash
        pip install python-dotenv "gql[requests]"
        ```
    *   *(Note: The development environment for the agent creating this code had issues with `pip install`. If you encounter similar issues, ensure your local pip and Python setup are correct.)*

3.  **API Key for The Graph**:
    *   This project requires an API key to access The Graph's hosted service, which Uniswap uses for its subgraphs.
    *   Go to [The Graph Studio](https://thegraph.com/studio/) to sign up or log in.
    *   Create an API key.
    *   Create a file named `.env` in the `uniswap_demo_project` directory by copying `.env.example`:
        ```bash
        cp .env.example .env
        ```
    *   Open the `.env` file and replace `"YOUR_API_KEY_HERE"` with your actual API key from The Graph.
        ```
        THEGRAPH_API_KEY="your_actual_graph_api_key"
        ```

## How to Run

1.  Ensure your virtual environment is activated and the `.env` file is correctly set up with your API key.
2.  Navigate to the `uniswap_demo_project` directory.
3.  Run the main application:
    ```bash
    python main.py
    ```
    This will:
    - Trigger the ingestion process for the default pool (WETH/USDC) for a small number of recent days (configurable in `main.py`).
    - Save the fetched data into a JSON file in a `data/` subdirectory (which will be created if it doesn't exist).
    - Conceptually run the processing steps, printing information to the console.

## Output

- Raw ingested data will be saved as JSON files in the `uniswap_demo_project/data/` directory.
- The console will show logs from the ingestion and processing steps, including any fetched data (or stubbed data if API calls are not made).

## Key Design Considerations (Detailed in Code and AGENTS.md)

This project emphasizes not just the code itself but the design thinking behind it, particularly relevant for complex data platforms:
- **Modularity**: Separation of ingestion, processing, and orchestration logic.
- **Scalability**: Notes on how components could be scaled (e.g., distributed task queues).
- **Data Modelling**: Discussion of relational schemas vs. raw data.
- **Performance**: Considerations for efficient data handling.
- **Ownership**: Clear responsibilities for different parts of a data pipeline.

Refer to the comments within the Python files (`ingestion.py`, `processing.py`, `main.py`) and the `AGENTS.md` file for more detailed discussions on these aspects.
