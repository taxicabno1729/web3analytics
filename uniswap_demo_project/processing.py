import json
from datetime import datetime

# ---
# This is a placeholder module for data processing and modelling.
# In a real system, this module would handle:
#   - Reading data from the storage (e.g., JSON files from 'data/', a database, or a data lake).
#   - Transforming raw data into a structured format suitable for analysis or further use.
#   - Performing calculations (e.g., moving averages, volatility, arbitrage signals).
#   - Data validation and cleaning.
#   - Storing processed data into a data warehouse or analytical database.
# ---

def load_price_data_from_json(filepath: str) -> list | None:
    """Loads price data from a JSON file."""
    try:
        with open(filepath, 'r') as f:
            data = json.load(f)
        print(f"Successfully loaded data from {filepath}")
        return data
    except FileNotFoundError:
        print(f"Error: File not found at {filepath}")
        return None
    except json.JSONDecodeError:
        print(f"Error: Could not decode JSON from {filepath}")
        return None
    except Exception as e:
        print(f"An unexpected error occurred while loading {filepath}: {e}")
        return None

def basic_data_transformation(raw_price_data: list) -> list:
    """
    A simple example of data transformation.
    - Converts timestamp to human-readable date.
    - Potentially flattens nested structures.
    - Calculates a USD price if one token is a stablecoin (e.g., USDC).
    """
    transformed_data = []
    if not raw_price_data:
        return transformed_data

    for entry in raw_price_data:
        try:
            # Basic transformation: convert timestamp, extract key fields
            transformed_entry = {
                "date_timestamp": entry.get("date"),
                "date_readable": datetime.fromtimestamp(int(entry.get("date", 0))).strftime('%Y-%m-%d %H:%M:%S'),
                "pool_id": entry.get("pool", {}).get("id", "N/A"), # Assuming pool ID might be added or is part of filename
                "token0_symbol": entry.get("pool", {}).get("token0", {}).get("symbol", "N/A"),
                "token1_symbol": entry.get("pool", {}).get("token1", {}).get("symbol", "N/A"),
                "price_token0_in_token1": float(entry.get("token0Price", 0.0)),
                "price_token1_in_token0": float(entry.get("token1Price", 0.0)),
                "volume_usd": float(entry.get("volumeUSD", 0.0))
            }

            # Example: If token1 is USDC, then token0Price is effectively the USD price of token0
            if transformed_entry["token1_symbol"] == "USDC":
                transformed_entry["price_token0_in_usd"] = transformed_entry["price_token0_in_token1"]
            elif transformed_entry["token0_symbol"] == "USDC":
                # If token0 is USDC, then token1Price (price of token1 in token0) is USD price of token1
                 transformed_entry["price_token1_in_usd"] = transformed_entry["price_token1_in_token0"]


            # ---
            # Data Modelling Note:
            # This transformed_entry structure is closer to a row in a denormalized analytical table.
            # Normalization would involve separate tables for pools, tokens, and daily price facts,
            # linked by foreign keys (e.g., pool_id, token_id).
            # Example schema discussed in ingestion.py comments:
            #   - daily_prices (date, pool_id, token0_id, token1_id, price_t0_in_t1, price_t1_in_t0, volume_usd)
            #   - tokens (token_id, symbol, name)
            #   - pools (pool_id, token0_id, token1_id)
            # This module would be responsible for shaping data to fit such a model.
            # ---
            transformed_data.append(transformed_entry)
        except (TypeError, ValueError) as e:
            print(f"Skipping entry due to data conversion error: {entry}, error: {e}")
            continue

    return transformed_data

if __name__ == "__main__":
    print("Starting data processing demo...")

    # This is a conceptual demonstration.
    # In a real workflow, this script might be triggered after ingestion.py completes.
    # It would load the most recent JSON file from the 'data/' directory.

    # Example: Manually specify a file to process (replace with actual filename if testing)
    # For this demo, we don't have a file yet, so this part is illustrative.
    example_filepath = "data/weth_usdc_prices_20231027_120000.json" # Placeholder

    print(f"\nAttempting to load data from: {example_filepath} (This is an example path)")
    raw_data = load_price_data_from_json(example_filepath)

    if raw_data:
        print(f"\nPerforming basic transformation on {len(raw_data)} records...")
        processed_data = basic_data_transformation(raw_data)

        if processed_data:
            print(f"\nTransformed data (first 2 records shown):")
            for i, record in enumerate(processed_data[:2]):
                print(f"Record {i+1}: {json.dumps(record, indent=2)}")

            # ---
            # Further Processing Steps (Conceptual):
            # 1. Schema Enforcement: Validate data against a defined schema.
            # 2. Data Cleaning: Handle missing values, outliers (e.g., using statistical methods).
            # 3. Feature Engineering: Calculate new metrics like:
            #    - Moving averages (e.g., 7-day, 30-day).
            #    - Price volatility.
            #    - Spreads between different pools for the same pair (arbitrage indicators).
            # 4. Aggregation: Aggregate data to different time granularities (weekly, monthly) or across pools.
            # 5. Loading to Analytical Storage:
            #    - Insert/update records in a relational database (PostgreSQL, MySQL).
            #    - Append to tables in a data warehouse (BigQuery, Snowflake, Redshift, ClickHouse).
            #    - Write to optimized file formats (Parquet, ORC) in a data lake (S3, HDFS).
            #
            # SQL Processing Example (if data were in SQL):
            #   SELECT
            #     date_readable,
            #     token0_symbol,
            #     token1_symbol,
            #     price_token0_in_usd,
            #     AVG(price_token0_in_usd) OVER (PARTITION BY token0_symbol, token1_symbol ORDER BY date_timestamp ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) as moving_avg_7day
            #   FROM transformed_price_table
            #   WHERE token0_symbol = 'WETH' AND token1_symbol = 'USDC';
            # This query would calculate a 7-day moving average for WETH price in USDC.
            # ---
    else:
        print(f"No raw data loaded from {example_filepath}, so no processing will occur.")
        print("To test this, run ingestion.py first to generate a data file, then update the path above.")

    print("\nData processing demo finished.")
