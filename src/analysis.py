"""Pure helpers shared by the web3analytics notebooks.

The notebooks talk to an Ethereum node via Web3.py; the calculations they
perform (block-time estimation, transfer parsing/aggregation and liquidity
valuation) are separated here so they can be unit-tested offline.
"""

from __future__ import annotations

import pandas as pd

# Reference block used in the Token Transfers notebook:
# block 17351837 -> 2023-05-27 17:19:47 UTC (1685207987)
REFERENCE_BLOCK = 17351837
REFERENCE_TIMESTAMP = 1685207987
AVG_BLOCK_TIME_SECONDS = 12


def find_block_timestamp(block_number: int) -> pd.Timestamp:
    """Estimate a block's date from the average 12s block time.

    Mirrors the notebook's ``find_block_timestamp``: exact timestamps would
    require one node request per block, so the average block time is used.
    """
    seconds = AVG_BLOCK_TIME_SECONDS * (block_number - REFERENCE_BLOCK) + REFERENCE_TIMESTAMP
    return pd.to_datetime(seconds, unit="s")


def parse_transfer_events(events: list[dict], decimals: int) -> pd.DataFrame:
    """Turn raw Web3 Transfer log dicts into a clean DataFrame.

    Each event is expected to look like a Web3 AttributeDict with an
    ``args`` mapping holding ``_from``, ``_to`` and ``_value``.
    """
    rows = []
    for event in events:
        args = event.get("args", {})
        from_addr = args.get("_from")
        to_addr = args.get("_to")
        value = int(args.get("_value", 0)) / (10 ** decimals) if args.get("_value") is not None else None
        tx_hash = event.get("transactionHash")
        block_hash = event.get("blockHash")
        block_number = event.get("blockNumber")
        rows.append(
            {
                "from_address": from_addr,
                "to_address": to_addr,
                "value": value,
                "transactionHash": tx_hash.hex() if isinstance(tx_hash, (bytes, bytearray)) else tx_hash,
                "blockHash": block_hash.hex() if isinstance(block_hash, (bytes, bytearray)) else block_hash,
                "blockNumber": block_number,
                "blockDate": find_block_timestamp(block_number).date() if block_number is not None else None,
            }
        )
    return pd.DataFrame(rows)


def aggregate_transfers_by_address(transfers: pd.DataFrame) -> pd.DataFrame:
    """Aggregate token transfers into per-address sent/received/balance totals."""
    sent = (
        transfers.groupby("from_address")["value"]
        .sum()
        .reset_index()
        .rename(columns={"from_address": "address", "value": "value_sent"})
    )
    received = (
        transfers.groupby("to_address")["value"]
        .sum()
        .reset_index()
        .rename(columns={"to_address": "address", "value": "value_received"})
    )
    merged = pd.merge(sent, received, how="outer", on="address").fillna(0)
    merged["balance"] = merged["value_received"] - merged["value_sent"]
    return merged


def liquidity_usd_value(
    reserve0_raw: int,
    reserve1_raw: int,
    decimals0: int,
    decimals1: int,
    price0_usd: float,
    price1_usd: float,
) -> dict:
    """Convert raw reserves to token amounts and USD value."""
    reserve0 = reserve0_raw / (10 ** decimals0)
    reserve1 = reserve1_raw / (10 ** decimals1)
    token0_usd = reserve0 * price0_usd
    token1_usd = reserve1 * price1_usd
    return {
        "reserve0": reserve0,
        "reserve1": reserve1,
        "token0_usd": token0_usd,
        "token1_usd": token1_usd,
        "total_usd": token0_usd + token1_usd,
    }
