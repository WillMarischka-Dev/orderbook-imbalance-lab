"""Public Binance L2 depth fetcher and synthetic L2 snapshot generator."""

from __future__ import annotations

import time
import numpy as np
import requests
from .analytics import L2Snapshot

BINANCE_DEPTH_URL = "https://data-api.binance.vision/api/v3/depth"


def fetch_binance_depth(symbol: str = "SOLUSDT", limit: int = 50, timeout: int = 15) -> L2Snapshot:
    resp = requests.get(
        BINANCE_DEPTH_URL,
        params={"symbol": symbol.upper(), "limit": limit},
        timeout=timeout,
    )
    resp.raise_for_status()
    payload = resp.json()
    bids = [(float(p), float(q)) for p, q in payload["bids"]]
    asks = [(float(p), float(q)) for p, q in payload["asks"]]
    return L2Snapshot(
        timestamp_ms=int(time.time() * 1000),
        symbol=symbol.upper(),
        bids=bids,
        asks=asks,
    )


def generate_synthetic_l2_series(
    n_snapshots: int = 300,
    levels: int = 20,
    start_price: float = 180.0,
    seed: int = 23,
    symbol: str = "SOLUSDT",
) -> list[L2Snapshot]:
    """Generate a sequence of L2 snapshots with realistic imbalance-to-price-impact dynamics."""
    rng = np.random.default_rng(seed)
    mid = start_price
    tick = start_price * 0.0001  # 1 bps tick
    snaps: list[L2Snapshot] = []
    t0 = 1_760_000_000_000

    for i in range(n_snapshots):
        # Latent order-flow pressure
        pressure = float(rng.normal(0.0, 0.45))
        bid_scale = np.exp(0.7 * pressure)
        ask_scale = np.exp(-0.7 * pressure)

        bids = []
        asks = []
        for lvl in range(levels):
            pb = mid - tick * (0.5 + lvl)
            pa = mid + tick * (0.5 + lvl)
            qb = float(rng.lognormal(2.2, 0.35) * bid_scale * (1.0 + 0.15 * lvl))
            qa = float(rng.lognormal(2.2, 0.35) * ask_scale * (1.0 + 0.15 * lvl))
            bids.append((round(pb, 4), round(qb, 3)))
            asks.append((round(pa, 4), round(qa, 3)))

        snaps.append(L2Snapshot(timestamp_ms=t0 + i * 1000, symbol=symbol, bids=bids, asks=asks))
        # Next midprice responds partially to current book pressure + noise
        mid *= 1.0 + 0.00025 * pressure + float(rng.normal(0.0, 0.0002))

    return snaps
