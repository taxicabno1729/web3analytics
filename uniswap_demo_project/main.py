import os
from dotenv import load_dotenv

# Attempt to import modules from the current project.
# This structure assumes main.py is in the same directory as ingestion.py and processing.py.
try:
    from ingestion import get_graphql_client, fetch_daily_prices, save_data_to_json, DEFAULT_POOL_ID
    from processing import load_price_data_from_json, basic_data_transformation # Conceptual import
except ImportError as e:
    print(f"Error importing project modules: {e}")
    print("This might happen if the script is not run from the 'uniswap_demo_project' directory,")
    print("or if there are issues with the Python path.")
    # In a real project, ensure your PYTHONPATH is set up correctly or use a proper package structure.
    # For this demo, we'll define stubs if imports fail, to allow conceptual execution.
    print("Defining stubs for ingestion and processing modules for conceptual demonstration.")

    DEFAULT_POOL_ID = "0x88e6a0c2ddd26feeb64f039a2c41296fcb3f5640" # WETH/USDC

    def get_graphql_client(api_key: str):
        print("[Stub] get_graphql_client called.")
        if not api_key or api_key == "YOUR_API_KEY_HERE":
            raise ValueError("[Stub] API key not configured.")
        return object() # Return a dummy client

    def fetch_daily_prices(client, pool_id, days=7):
        print(f"[Stub] fetch_daily_prices called for pool {pool_id}, {days} days.")
        # Simulate some data structure
        return [{"date": 1672531200, "token0Price": "1200.5", "token1Price": "0.000833", "volumeUSD": "1000000",
                 "pool": {"token0": {"symbol": "WETH"}, "token1": {"symbol": "USDC"}}}]

    def save_data_to_json(data, filename_prefix):
        print(f"[Stub] save_data_to_json called for {filename_prefix}.json.")

    def load_price_data_from_json(filepath: str):
        print(f"[Stub] load_price_data_from_json called for {filepath}.")
        return []

    def basic_data_transformation(raw_price_data: list):
        print("[Stub] basic_data_transformation called.")
        return []

def run_ingestion_pipeline(days_to_fetch: int = 7, pools_to_query: list = None):
    """
    Runs the data ingestion part of the pipeline.
    """
    print("Starting data ingestion pipeline...")
    load_dotenv() # Load environment variables (e.g., THEGRAPH_API_KEY)
    api_key = os.getenv("THEGRAPH_API_KEY")

    if not api_key or api_key == "YOUR_API_KEY_HERE":
        print("Error: THEGRAPH_API_KEY is not set or is a placeholder.")
        print("Please create or update your .env file in 'uniswap_demo_project'.")
        print("Exiting ingestion.")
        return None # Indicate failure or incomplete setup

    try:
        client = get_graphql_client(api_key)
    except ValueError as ve:
        print(f"Failed to initialize GraphQL client: {ve}")
        return None

    if pools_to_query is None:
        pools_to_query = [DEFAULT_POOL_ID] # Default to WETH/USDC pool

    all_fetched_data = {}
    for pool_id in pools_to_query:
        print(f"\nProcessing pool: {pool_id}")
        price_data = fetch_daily_prices(client, pool_id, days=days_to_fetch)

        if price_data:
            # Determine filename prefix from token symbols if possible
            try:
                token0_sym = price_data[0]['pool']['token0']['symbol'].lower()
                token1_sym = price_data[0]['pool']['token1']['symbol'].lower()
                filename_prefix = f"{token0_sym}_{token1_sym}_daily_prices"
            except (IndexError, KeyError, AttributeError):
                filename_prefix = f"pool_{pool_id.replace('0x', '')[:8]}_daily_prices" # Fallback

            save_data_to_json(price_data, filename_prefix=filename_prefix)
            all_fetched_data[pool_id] = price_data # Store for potential immediate processing
            print(f"Ingestion successful for pool {pool_id}.")
        else:
            print(f"Ingestion failed or no data for pool {pool_id}.")
            all_fetched_data[pool_id] = None

    print("\nData ingestion pipeline finished.")
    return all_fetched_data # Return paths or actual data for processing step

def run_processing_pipeline(ingested_data_map: dict):
    """
    Conceptually runs the data processing part of the pipeline.
    For this demo, it will just acknowledge the data.
    """
    print("\nStarting data processing pipeline (conceptual)...")
    if not ingested_data_map:
        print("No data from ingestion to process.")
        return

    for pool_id, data_list in ingested_data_map.items():
        if data_list:
            print(f"Processing data for pool: {pool_id} ({len(data_list)} records)")
            # In a real scenario, you might pass file paths or the data itself
            # For example, if save_data_to_json returned the filepath:
            # raw_data = load_price_data_from_json(filepath_from_ingestion)
            # transformed = basic_data_transformation(raw_data)
            # print(f"Transformed data (first record): {transformed[0] if transformed else 'N/A'}")

            # Using the data directly for this demo:
            transformed = basic_data_transformation(data_list) # Uses the stub or actual function
            if transformed:
                 print(f"  Successfully transformed {len(transformed)} records for pool {pool_id}.")
            else:
                 print(f"  No data transformed for pool {pool_id}.")
        else:
            print(f"No data ingested for pool: {pool_id}, skipping processing.")

    print("Data processing pipeline (conceptual) finished.")

if __name__ == "__main__":
    print("=============================================")
    print(" Uniswap Data Platform Demo - Main Orchestrator ")
    print("=============================================")

    # ---
    # Orchestration and Ownership Note:
    # This main.py script acts as a simple, manual orchestrator.
    # In a production blockchain data platform, this orchestration would be more sophisticated:
    # - Automated Scheduling: Using tools like Apache Airflow, Prefect, Dagster, or cron jobs.
    #   Each step (ingest_pool_A, process_pool_A, aggregate_all) could be a task in a DAG.
    # - Dependency Management: Ensuring processing runs only after successful ingestion for that data source.
    # - Parameterization: Running the pipeline for different date ranges, lists of tokens/pools, etc.,
    #   often driven by configuration files or a control database.
    # - Monitoring & Alerting: Integrated logging, metrics dashboards (e.g., Grafana), and alerts (e.g., PagerDuty)
    #   for pipeline failures or data quality issues.
    # - Error Handling & Retries: Robust mechanisms for retrying failed tasks with backoff,
    #   and strategies for handling partial failures (e.g., one pool fails, others succeed).
    # - Configuration Management: Storing API keys, database credentials, pool lists, etc., securely
    #   (e.g., HashiCorp Vault, AWS Secrets Manager, environment variables in CI/CD).
    #
    # "Ownership of components":
    #   - The `ingestion` module owner is responsible for its reliability, data accuracy from source, and API interactions.
    #   - The `processing` module owner is responsible for transformations, data quality checks, and business logic.
    #   - The `main` (or orchestration layer) owner is responsible for the end-to-end pipeline health and efficiency.
    #   This clear separation of concerns is key in distributed systems and larger platforms.
    # ---

    # Define parameters for the pipeline run
    DAYS_OF_DATA_TO_FETCH = 3 # Fetch a small amount for demo

    # Example: Query multiple pools if desired
    # POOLS_TO_QUERY = [
    #     "0x88e6a0c2ddd26feeb64f039a2c41296fcb3f5640", # WETH/USDC 0.3%
    #     "0xCBCdF9626bC03E24f779434178A73a0B4bad62eD"  # WBTC/WETH 0.3% (example, verify ID)
    # ]
    POOLS_TO_QUERY = [DEFAULT_POOL_ID]


    # 1. Run Ingestion
    # In a real system, this might return status or paths to ingested data.
    ingested_data_results = run_ingestion_pipeline(
        days_to_fetch=DAYS_OF_DATA_TO_FETCH,
        pools_to_query=POOLS_TO_QUERY
    )

    # 2. Run Processing (Conceptual)
    if ingested_data_results: # Only run processing if ingestion seemed to produce something
        run_processing_pipeline(ingested_data_results)
    else:
        print("\nSkipping processing step as ingestion did not return data.")

    print("\n=============================================")
    print(" Demo Finished ")
    print("=============================================")
