import os
import json
import time
from datetime import datetime, timedelta
from gql import gql, Client
from gql.transport.requests import RequestsHTTPTransport
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

THEGRAPH_API_KEY = os.getenv("THEGRAPH_API_KEY")
UNISWAP_V3_SUBGRAPH_URL_TEMPLATE = "https://gateway.thegraph.com/api/{api_key}/subgraphs/id/5zvR82QoaXYFyDEKLZ9t6v9adgnptxYpKpSbxtgVENFV"

# Example Pool ID (WETH/USDC 0.3% on Mainnet)
# Find more pool IDs on sites like https://info.uniswap.org/#/pools
DEFAULT_POOL_ID = "0x88e6a0c2ddd26feeb64f039a2c41296fcb3f5640"

def get_graphql_client(api_key: str) -> Client:
    """Initializes and returns a GraphQL client."""
    if not api_key or api_key == "YOUR_API_KEY_HERE":
        raise ValueError("API key for The Graph not configured. Please set THEGRAPH_API_KEY in your .env file.")

    url = UNISWAP_V3_SUBGRAPH_URL_TEMPLATE.format(api_key=api_key)
    transport = RequestsHTTPTransport(
        url=url,
        verify=True,
        retries=3,
    )
    return Client(transport=transport, fetch_schema_from_transport=False) # Schema is large, fetch as needed or trust it.

def build_daily_prices_query(pool_id: str, days: int = 30) -> str:
    """Builds the GraphQL query string for daily token prices for a given pool."""
    # Calculate the timestamp for `days` ago
    # Subgraph uses Unix timestamps (seconds)
    start_timestamp = int((datetime.now() - timedelta(days=days)).timestamp())

    # Query for poolDayDatas
    # token0Price is price of token0 in terms of token1
    # token1Price is price of token1 in terms of token0
    # We also fetch token symbols for clarity
    query = gql(f"""
    {{
      poolDayDatas(
        first: {days},
        orderBy: date,
        orderDirection: desc,  # Get the most recent days first
        where: {{
          pool: "{pool_id}",
          date_gt: {start_timestamp}
        }}
      ) {{
        date
        token0Price
        token1Price
        pool {{
          token0 {{
            symbol
            id
          }}
          token1 {{
            symbol
            id
          }}
        }}
        volumeUSD
      }}
    }}
    """)
    return query

def fetch_daily_prices(client: Client, pool_id: str, days: int = 30) -> list | None:
    """Fetches daily prices for a given pool_id and number of days."""
    query = build_daily_prices_query(pool_id, days)
    try:
        print(f"Fetching daily prices for pool: {pool_id} for the last {days} days...")
        response = client.execute(query)
        if response and "poolDayDatas" in response:
            return response["poolDayDatas"]
        else:
            print("No data found or unexpected response format.")
            return None
    except Exception as e:
        print(f"Error fetching data for pool {pool_id}: {e}")
        # In a real system, you might want to raise the error or handle specific exceptions
        return None

def save_data_to_json(data: list, filename_prefix: str = "token_prices") -> None:
    """Saves the fetched data to a JSON file."""
    if not data:
        print("No data to save.")
        return

    # Create a unique filename with a timestamp
    timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{filename_prefix}_{timestamp_str}.json"

    # Store in a 'data' subdirectory
    data_dir = "data"
    if not os.path.exists(data_dir):
        os.makedirs(data_dir)

    filepath = os.path.join(data_dir, filename)

    try:
        with open(filepath, "w") as f:
            json.dump(data, f, indent=2)
        print(f"Data saved to {filepath}")
    except IOError as e:
        print(f"Error saving data to JSON: {e}")

if __name__ == "__main__":
    print("Starting Uniswap v3 daily price ingestion demo...")

    if not THEGRAPH_API_KEY or THEGRAPH_API_KEY == "YOUR_API_KEY_HERE":
        print("THEGRAPH_API_KEY is not set or is still the placeholder.")
        print("Please create a .env file with your actual API key from The Graph.")
        print("Example .env file content:")
        print("THEGRAPH_API_KEY=\"your_actual_key\"")
        print("\nExiting. No API calls will be made without a key.")
    else:
        try:
            client = get_graphql_client(THEGRAPH_API_KEY)

            # Example: Fetch data for the default WETH/USDC pool
            pool_id_to_query = DEFAULT_POOL_ID
            # For demonstration, let's fetch for the last 7 days
            price_data = fetch_daily_prices(client, pool_id_to_query, days=7)

            if price_data:
                print(f"\nFetched {len(price_data)} days of data for pool {pool_id_to_query}:")
                for day_data in price_data:
                    date_str = datetime.fromtimestamp(int(day_data['date'])).strftime('%Y-%m-%d')
                    token0 = day_data['pool']['token0']['symbol']
                    token1 = day_data['pool']['token1']['symbol']
                    print(
                        f"  Date: {date_str}, "
                        f"{token0} Price: {float(day_data['token0Price']):.4f} {token1}, "
                        f"{token1} Price: {float(day_data['token1Price']):.6f} {token0}, "
                        f"Volume USD: {float(day_data['volumeUSD']):.2f}"
                    )

                # Save the data
                save_data_to_json(price_data, filename_prefix=f"{token0.lower()}_{token1.lower()}_prices")

            else:
                print(f"Could not retrieve price data for pool {pool_id_to_query}.")

            # ---
            # Design Note for "Distributed Systems" and "Ownership":
            # In a production system, this ingestion would be:
            # 1. Scheduled (e.g., daily cron job, Airflow DAG).
            # 2. Parameterized (list of pool IDs from config or database).
            # 3. Robust (better error handling, retries with backoff for API calls).
            # 4. Monitored (logging, alerts on failures).
            # 5. Data Storage: Instead of JSON, data would go to a staging area (e.g., S3 bucket)
            #    or directly into a database (e.g., PostgreSQL, ClickHouse, BigQuery)
            #    perhaps via a message queue (Kafka, RabbitMQ) for decoupling.
            # 6. Scalability: If ingesting for many pools, tasks could be distributed across multiple workers.
            # ---

            # ---
            # Design Note for "Large Databases, SQL Processing, Data Modelling":
            # The raw data (like `poolDayDatas`) is a good starting point.
            # Data Modelling:
            #   - A `daily_prices` table might have columns: `pool_id, token0_id, token1_id, date, price_t0_in_t1, price_t1_in_t0, volume_usd`.
            #   - A `tokens` table: `token_id (address), symbol, name, decimals`.
            #   - A `pools` table: `pool_id (address), token0_id, token1_id, fee_tier`.
            # SQL Processing:
            #   - Queries could then join these tables to get prices for specific tokens against USD (by joining through a stablecoin pool),
            #     calculate moving averages, volatility, arbitrage opportunities, etc.
            #   - Example: `SELECT date, price_t0_in_t1 FROM daily_prices WHERE token0_id = 'WETH_ADDRESS' AND token1_id = 'USDC_ADDRESS';`
            # Large Databases:
            #   - For "very large databases," considerations include partitioning (e.g., by date or pool_id), indexing strategies,
            #     choice of database (columnar for analytics vs. row-based for transactional), and query optimization.
            # ---

            # ---
            # Design Note for "Systems Performance":
            # - Batching API requests (if supported by API, though GraphQL usually handles this by design for single queries).
            # - Asynchronous requests for multiple pools simultaneously.
            # - Efficient data serialization (e.g., Parquet instead of JSON for large datasets).
            # - Optimizing database writes (batch inserts, appropriate indexing).
            # - Caching frequently accessed, non-volatile data.
            # ---

        except ValueError as ve:
            print(f"Configuration error: {ve}")
        except Exception as e:
            print(f"An unexpected error occurred: {e}")

    print("\nIngestion demo finished.")
