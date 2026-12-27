# web3analytics

Notebooks and small helper code to query an Ethereum node with Web3.py and
parse on-chain data for analysis.

## Contents

- `Token Transfers Analysis.ipynb` — query ERC-20 `Transfer` events for a token
  contract, estimate block dates and aggregate per-address sent/received/balance
- `Uniswap_Liquidity_Analysis.ipynb` — read a Uniswap pair's reserves and value
  them in USD using price feeds
- `Finding_Vanity_Addresses.ipynb` — demo of splitting vanity addresses into
  readable words with `wordninja`
- `src/analysis.py` — pure helper functions extracted from the notebooks
  (block timestamp estimation, transfer parsing/aggregation, liquidity valuation)
- `tests/` — pytest suite for those helpers and notebook JSON validity

## Setup

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # then export INFURA_API_KEY (and INFURA_URL / UNISWAP_PAIR_ADDRESS)
jupyter notebook
```

The notebooks need an Infura endpoint for live on-chain queries. Set
`INFURA_API_KEY` in your environment (see `.env.example`); no key is committed.
`Uniswap_Liquidity_Analysis.ipynb` also reads `UNISWAP_PAIR_ADDRESS`.

## Tests

```bash
pytest -q
```

The tests run offline: they exercise the pure analysis helpers and check the
notebooks are valid JSON. Live node calls are not part of the test suite.

## Notes

- Block timestamps are estimates using an average 12 s block time and block
  `17351837` (2023-05-27 17:19:47 UTC) as the reference point.
- Notebooks are exploratory code; the reusable logic lives in `src/analysis.py`.

## License

Apache-2.0 — see [LICENSE](LICENSE). Copyright notice in [NOTICE](NOTICE).
