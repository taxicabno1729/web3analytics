import unittest
import time
from datetime import datetime

try:
    from .processing import basic_data_transformation
except ImportError:
    print("Warning: Could not import from .processing. Test coverage may be limited.")
    def basic_data_transformation(raw_price_data: list): # Stub
        return [{"error": "stub function called"}] if raw_price_data else []

class TestProcessing(unittest.TestCase):

    def test_basic_data_transformation_empty_input(self):
        """Tests transformation with empty input list."""
        self.assertEqual(basic_data_transformation([]), [])

    def test_basic_data_transformation_valid_data(self):
        """Tests transformation with a sample valid data entry."""
        raw_data = [
            {
                "date": str(int(time.time())), # Current timestamp as string
                "token0Price": "1500.50",
                "token1Price": "0.00066644",
                "pool": {
                    "id": "0xpool123",
                    "token0": {"symbol": "WETH", "id": "0xtoken0"},
                    "token1": {"symbol": "USDC", "id": "0xtoken1"}
                },
                "volumeUSD": "2500000.75"
            }
        ]

        transformed = basic_data_transformation(raw_data)
        self.assertEqual(len(transformed), 1)

        entry = transformed[0]
        self.assertEqual(entry["pool_id"], "0xpool123")
        self.assertEqual(entry["token0_symbol"], "WETH")
        self.assertEqual(entry["token1_symbol"], "USDC")
        self.assertAlmostEqual(entry["price_token0_in_token1"], 1500.50)
        self.assertAlmostEqual(entry["price_token1_in_token0"], 0.00066644)
        self.assertAlmostEqual(entry["volume_usd"], 2500000.75)

        # Check derived USD price (since token1 is USDC)
        self.assertIn("price_token0_in_usd", entry)
        self.assertAlmostEqual(entry["price_token0_in_usd"], 1500.50)

        # Check date conversion
        self.assertEqual(entry["date_timestamp"], raw_data[0]["date"])
        expected_readable_date = datetime.fromtimestamp(int(raw_data[0]["date"])).strftime('%Y-%m-%d %H:%M:%S')
        self.assertEqual(entry["date_readable"], expected_readable_date)

    def test_basic_data_transformation_token0_is_usdc(self):
        """Tests transformation when token0 is USDC."""
        raw_data = [
            {
                "date": str(int(time.time())),
                "token0Price": "1.001", # Price of USDC in WETH (should be ~1/WETH_PRICE)
                "token1Price": "1600.0", # Price of WETH in USDC
                "pool": {
                    "id": "0xpool456",
                    "token0": {"symbol": "USDC", "id": "0xtoken1"}, # Swapped order
                    "token1": {"symbol": "WETH", "id": "0xtoken0"}
                },
                "volumeUSD": "3000000"
            }
        ]
        transformed = basic_data_transformation(raw_data)
        self.assertEqual(len(transformed), 1)
        entry = transformed[0]

        self.assertEqual(entry["token0_symbol"], "USDC")
        self.assertEqual(entry["token1_symbol"], "WETH")

        # Check derived USD price for token1 (WETH)
        self.assertIn("price_token1_in_usd", entry)
        self.assertAlmostEqual(entry["price_token1_in_usd"], 1600.0)
        self.assertNotIn("price_token0_in_usd", entry) # token0 is USDC itself

    def test_basic_data_transformation_missing_fields(self):
        """Tests robustness to some missing fields (should skip or use defaults)."""
        raw_data = [
            {
                "date": str(int(time.time())),
                # token0Price is missing
                "token1Price": "0.0007",
                "pool": {
                    # "id": "0xpool789", # pool.id is missing
                    "token0": {"symbol": "LINK"}, # token0.id is missing
                    "token1": {"symbol": "ETH"}   # token1.id is missing
                }
                # volumeUSD is missing
            }
        ]
        transformed = basic_data_transformation(raw_data)
        self.assertEqual(len(transformed), 1)
        entry = transformed[0]

        self.assertEqual(entry["pool_id"], "N/A") # Default for missing pool id
        self.assertEqual(entry["token0_symbol"], "LINK")
        self.assertEqual(entry["token1_symbol"], "ETH")
        self.assertAlmostEqual(entry["price_token0_in_token1"], 0.0) # Default for missing price
        self.assertAlmostEqual(entry["price_token1_in_token0"], 0.0007)
        self.assertAlmostEqual(entry["volume_usd"], 0.0) # Default for missing volume

    def test_basic_data_transformation_invalid_numeric_fields(self):
        """Tests handling of non-numeric values where numbers are expected."""
        raw_data = [
            {
                "date": str(int(time.time())),
                "token0Price": "not-a-number",
                "token1Price": "0.0008",
                "pool": {"token0": {"symbol": "A"}, "token1": {"symbol": "B"}},
                "volumeUSD": "very-high"
            }
        ]
        # The current implementation uses float() which will raise ValueError,
        # and the processing function is set to skip entries with conversion errors.
        transformed = basic_data_transformation(raw_data)
        self.assertEqual(len(transformed), 0) # Entry should be skipped

    def test_basic_data_transformation_malformed_pool_data(self):
        """Tests handling of malformed pool data."""
        raw_data = [
            {
                "date": str(int(time.time())),
                "token0Price": "100",
                "token1Price": "0.01",
                "pool": None, # Malformed: pool is None
                "volumeUSD": "1000"
            }
        ]
        transformed = basic_data_transformation(raw_data)
        # This should also lead to an error during access like entry.get("pool", {}).get("token0", {})
        # and thus the entry should be skipped.
        self.assertEqual(len(transformed), 0)

        raw_data_2 = [
            {
                "date": str(int(time.time())),
                "token0Price": "100",
                "token1Price": "0.01",
                "pool": { # Pool exists, but token0/token1 might be missing
                    "token0": None, # Malformed
                    "token1": {"symbol": "SOME"}
                },
                "volumeUSD": "1000"
            }
        ]
        transformed_2 = basic_data_transformation(raw_data_2)
        self.assertEqual(len(transformed_2), 1) # Should process with N/A for symbol
        self.assertEqual(transformed_2[0]["token0_symbol"], "N/A")
        self.assertEqual(transformed_2[0]["token1_symbol"], "SOME")


if __name__ == "__main__":
    # python -m uniswap_demo_project.test_processing
    unittest.main()
