"""Tests for the pure analysis helpers extracted from the notebooks."""

import json
from pathlib import Path

import pandas as pd

from src.analysis import (
    aggregate_transfers_by_address,
    find_block_timestamp,
    liquidity_usd_value,
    parse_transfer_events,
)

ROOT = Path(__file__).resolve().parents[1]


def test_find_block_timestamp_reference_block():
    ts = find_block_timestamp(17351837)
    assert str(ts.date()) == "2023-05-27"


def test_find_block_timestamp_advances_with_blocks():
    # 7200 blocks at 12 s each = 1 day.
    later = find_block_timestamp(17351837 + 7200)
    earlier = find_block_timestamp(17351837)
    assert (later - earlier).total_seconds() == 7200 * 12


def test_parse_transfer_events_scales_by_decimals():
    events = [
        {
            "args": {"_from": "0xAAA", "_to": "0xBBB", "_value": 2 * 10**18},
            "transactionHash": b"\xab\xcd",
            "blockHash": b"\xef\x01",
            "blockNumber": 17351837,
        }
    ]
    df = parse_transfer_events(events, decimals=18)
    assert df.loc[0, "from_address"] == "0xAAA"
    assert df.loc[0, "to_address"] == "0xBBB"
    assert df.loc[0, "value"] == 2.0
    assert df.loc[0, "transactionHash"] == "abcd"
    assert df.loc[0, "blockHash"] == "ef01"
    assert str(df.loc[0, "blockDate"]) == "2023-05-27"


def test_parse_transfer_events_empty():
    df = parse_transfer_events([], decimals=18)
    assert df.empty


def test_aggregate_transfers_by_address():
    transfers = pd.DataFrame(
        {
            "from_address": ["0xA", "0xA", "0xB"],
            "to_address": ["0xB", "0xC", "0xC"],
            "value": [10.0, 5.0, 2.0],
        }
    )
    agg = aggregate_transfers_by_address(transfers)
    rows = agg.set_index("address")
    assert rows.loc["0xA", "value_sent"] == 15.0
    assert rows.loc["0xA", "value_received"] == 0.0
    assert rows.loc["0xA", "balance"] == -15.0
    assert rows.loc["0xB", "value_received"] == 10.0
    assert rows.loc["0xB", "balance"] == 8.0


def test_liquidity_usd_value():
    result = liquidity_usd_value(
        reserve0_raw=2 * 10**18,
        reserve1_raw=1000 * 10**6,
        decimals0=18,
        decimals1=6,
        price0_usd=2000,
        price1_usd=1,
    )
    assert result["reserve0"] == 2.0
    assert result["reserve1"] == 1000.0
    assert result["token0_usd"] == 4000.0
    assert result["token1_usd"] == 1000.0
    assert result["total_usd"] == 5000.0


def test_notebooks_are_valid_json():
    notebooks = sorted(ROOT.glob("*.ipynb"))
    assert notebooks, "expected notebooks at repo root"
    for path in notebooks:
        nb = json.loads(path.read_text())
        assert nb["nbformat"] == 4
        assert isinstance(nb["cells"], list)
