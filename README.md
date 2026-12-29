# Orderbook Imbalance Lab

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![License: MIT](https://img.shields.io/badge/License-MIT-10B981.svg)

Order book depth, imbalance, and microprice analytics from public L2 snapshots with a simulated short-horizon signal test.

## Features

- Computes top-of-book microprice and microprice edge (bps), bid-ask spread, top-k volume imbalance (`Top1`, `Top5`, `Top10`), and USD depth within `+/-10 bps` and `+/-25 bps`.
- Runs a simulated short-horizon imbalance signal test reporting Information Coefficient (IC), hit rate, gross bps/trade, and net bps after round-trip fees.
- Fetches live public Binance L2 order book snapshots (`api/v3/depth`) with zero keys.
- Includes a synthetic L2 snapshot generator modeling order-flow pressure and short-term price impact.

## Install

```bash
git clone https://github.com/WillMarischka-Dev/orderbook-imbalance-lab.git
cd orderbook-imbalance-lab
pip install -r requirements.txt
```

## Quickstart

Run with live public market data (no API keys required):

```bash
python3 -m orderbook_lab --symbol SOLUSDT --snapshots 300
```

Run offline with deterministic synthetic data:

```bash
python3 -m orderbook_lab --symbol SOLUSDT --snapshots 300 --offline
```

Run the test suite:

```bash
python3 -m unittest discover -s tests -v
```

## Example Output

```text
=== Orderbook Imbalance Lab | SOLUSDT (synthetic) ===
Midprice       : 180.2551   Microprice : 180.2557 (+0.03 bps)
Spread         : 1.00 bps
Imbalance      : Top1 +0.066 | Top5 +0.381 | Top10 +0.303
Depth (+/-10bp): Bid $40,535 | Ask $21,714
Depth (+/-25bp): Bid $111,878 | Ask $57,138

--- Simulated Short-Horizon Signal Test (300 L2 snapshots) ---
Trades         : 135   IC: +0.449   Hit rate: 76.3%
Avg gross/trade: +1.33 bps   Avg net (2bp fee): -0.67 bps
Total net PnL  : -90.9 bps
```

## Project Structure

```text
orderbook-imbalance-lab/
├── orderbook_lab/
│   ├── __init__.py
│   ├── __main__.py
│   ├── analytics.py    # Microprice, depth, imbalance & signal simulator
│   ├── cli.py          # Snapshot metrics + signal simulation report
│   └── data.py         # Public Binance L2 depth + synthetic L2 series
├── tests/
│   └── test_orderbook.py
├── requirements.txt
└── LICENSE
```

## How It Works

Top-k order book imbalance `I_k = (V_bid - V_ask) / (V_bid + V_ask)` captures short-term liquidity skew, while the volume-weighted microprice tilts toward the thinner side of the spread. The built-in simulator evaluates whether thresholded imbalance predicts subsequent midprice changes net of round-trip trading fees.

## Disclaimer

Educational/research software. Not financial advice.
