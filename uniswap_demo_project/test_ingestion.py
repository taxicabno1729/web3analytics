import unittest
from datetime import datetime, timedelta

# Since ingestion.py might not be installed and gql might not be available,
# we try to import; if it fails, we might need to define stubs or skip tests.
# For this environment, we assume we're testing the pure Python logic that doesn't need gql installed.
try:
    from .ingestion import build_daily_prices_query
    from gql import gql # Used for comparison in test
except ImportError:
    # This block allows the file to be parsed, but tests might fail or be skipped.
    # In a working environment, this import should succeed.
    print("Warning: Could not import from .ingestion or gql. Test coverage may be limited.")
    # Define a stub if necessary for the test to run without failing at import time
    def build_daily_prices_query(pool_id: str, days: int = 30):
        # This is a simplified stub, actual function is more complex
        return f"query for {pool_id} for {days} days"
    gql = lambda x: x # Dummy gql function


class TestIngestion(unittest.TestCase):

    def test_build_daily_prices_query_structure(self):
        """
        Tests the basic structure of the generated GraphQL query string.
        It doesn't validate perfect GraphQL syntax but checks for key elements.
        """
        pool_id = "0x1234567890abcdef"
        days = 15

        # Calculate expected start_timestamp for comparison (logic copied from ingestion.py)
        expected_start_timestamp = int((datetime.now() - timedelta(days=days)).timestamp())

        # Call the function to get the gql query object
        query_obj = build_daily_prices_query(pool_id, days)

        # Convert the gql query object to a string for assertion
        # The actual build_daily_prices_query returns a gql object,
        # which when printed or stringified, reveals the query.
        # If gql is not available, query_obj might be a string already due to stub.
        if hasattr(query_obj, 'document'): # Check if it's a gql object
            query_str = query_obj.document
        else: # It's likely the stubbed string
            query_str = str(query_obj)

        # Basic checks for presence of key components
        self.assertIn(f"pool: \"{pool_id}\"", query_str)
        self.assertIn(f"first: {days}", query_str)
        self.assertIn("orderBy: date", query_str)
        self.assertIn("orderDirection: desc", query_str)
        self.assertIn("date_gt", query_str) # Check for the timestamp condition
        self.assertIn(str(expected_start_timestamp), query_str) # Check if the timestamp is roughly correct

        self.assertIn("date", query_str)
        self.assertIn("token0Price", query_str)
        self.assertIn("token1Price", query_str)
        self.assertIn("pool {", query_str)
        self.assertIn("token0 {", query_str)
        self.assertIn("symbol", query_str)
        self.assertIn("id", query_str)
        self.assertIn("token1 {", query_str)
        self.assertIn("volumeUSD", query_str)

        # Check that it's a query for poolDayDatas
        self.assertIn("poolDayDatas(", query_str)

    def test_build_daily_prices_query_default_days(self):
        """Tests if the default number of days (30) is used."""
        pool_id = "0xabcdef12345"
        # Call the function to get the gql query object
        query_obj = build_daily_prices_query(pool_id) # Use default days

        if hasattr(query_obj, 'document'):
            query_str = query_obj.document
        else:
            query_str = str(query_obj)

        self.assertIn("first: 30", query_str)
        # Also check for the timestamp condition for 30 days
        expected_start_timestamp_30_days = int((datetime.now() - timedelta(days=30)).timestamp())
        self.assertIn(str(expected_start_timestamp_30_days), query_str)


if __name__ == "__main__":
    # This allows running the tests directly from this file,
    # though usually you'd use `python -m unittest discover`.
    # Note: For direct execution like this to work with relative imports (from .ingestion),
    # you might need to run it as a module from the parent directory:
    # python -m uniswap_demo_project.test_ingestion
    unittest.main()
