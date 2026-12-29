"""L2 order book microstructure metrics and short-horizon imbalance simulation."""

from __future__ import annotations

from dataclasses import dataclass
import numpy as np
import pandas as pd


@dataclass(frozen=True)
class L2Snapshot:
    timestamp_ms: int
    symbol: str
    bids: list[tuple[float, float]]  # [(price, qty), ...] descending
    asks: list[tuple[float, float]]  # [(price, qty), ...] ascending

    @property
    def best_bid(self) -> float:
        return self.bids[0][0]

    @property
    def best_ask(self) -> float:
        return self.asks[0][0]

    @property
    def midprice(self) -> float:
        return 0.5 * (self.best_bid + self.best_ask)

    @property
    def spread_bps(self) -> float:
        return ((self.best_ask - self.best_bid) / self.midprice) * 10000.0


def microprice(snap: L2Snapshot) -> float:
    """Volume-weighted top-of-book microprice."""
    pb, qb = snap.bids[0]
    pa, qa = snap.asks[0]
    denom = qb + qa
    if denom <= 0:
        return snap.midprice
    return (pb * qa + pa * qb) / denom


def orderbook_imbalance(snap: L2Snapshot, levels: int = 5) -> float:
    """Normalized top-k order book imbalance in [-1, 1]."""
    bid_vol = sum(q for _, q in snap.bids[:levels])
    ask_vol = sum(q for _, q in snap.asks[:levels])
    denom = bid_vol + ask_vol
    if denom <= 0:
        return 0.0
    return (bid_vol - ask_vol) / denom


def depth_within_bps(snap: L2Snapshot, bps: float = 25.0) -> tuple[float, float]:
    """Total bid and ask quote notional within +/- bps of midprice."""
    mid = snap.midprice
    bid_floor = mid * (1.0 - bps / 10000.0)
    ask_ceil = mid * (1.0 + bps / 10000.0)
    bid_notional = sum(p * q for p, q in snap.bids if p >= bid_floor)
    ask_notional = sum(p * q for p, q in snap.asks if p <= ask_ceil)
    return bid_notional, ask_notional


def snapshot_metrics(snap: L2Snapshot) -> dict[str, float]:
    """Compute a complete dictionary of microstructure metrics for one L2 snapshot."""
    mp = microprice(snap)
    mid = snap.midprice
    b10, a10 = depth_within_bps(snap, 10.0)
    b25, a25 = depth_within_bps(snap, 25.0)
    return {
        "midprice": mid,
        "microprice": mp,
        "micro_edge_bps": ((mp - mid) / mid) * 10000.0,
        "spread_bps": snap.spread_bps,
        "imb_top1": orderbook_imbalance(snap, 1),
        "imb_top5": orderbook_imbalance(snap, 5),
        "imb_top10": orderbook_imbalance(snap, 10),
        "bid_depth_10bps_usd": b10,
        "ask_depth_10bps_usd": a10,
        "bid_depth_25bps_usd": b25,
        "ask_depth_25bps_usd": a25,
    }


def run_imbalance_signal_sim(
    snapshots: list[L2Snapshot],
    levels: int = 5,
    threshold: float = 0.25,
    horizon: int = 1,
    fee_bps_roundtrip: float = 2.0,
) -> dict[str, float]:
    """Evaluate a short-horizon imbalance signal across sequential L2 snapshots."""
    if len(snapshots) <= horizon + 1:
        raise ValueError("Need more snapshots than horizon + 1")

    mids = np.array([s.midprice for s in snapshots], dtype=float)
    imbs = np.array([orderbook_imbalance(s, levels) for s in snapshots], dtype=float)
    fwd_ret_bps = ((mids[horizon:] - mids[:-horizon]) / mids[:-horizon]) * 10000.0
    sig_imb = imbs[:-horizon]

    corr = float(np.corrcoef(sig_imb, fwd_ret_bps)[0, 1]) if np.std(sig_imb) > 0 else 0.0
    positions = np.where(sig_imb >= threshold, 1.0, np.where(sig_imb <= -threshold, -1.0, 0.0))
    active = positions != 0.0
    n_trades = int(active.sum())
    if n_trades == 0:
        return {
            "snapshots": float(len(snapshots)),
            "trades": 0.0,
            "ic": corr,
            "hit_rate": 0.0,
            "avg_gross_bps": 0.0,
            "avg_net_bps": 0.0,
            "total_net_bps": 0.0,
        }

    gross_bps = positions[active] * fwd_ret_bps[active]
    net_bps = gross_bps - fee_bps_roundtrip
    hit_rate = float((gross_bps > 0).mean())
    return {
        "snapshots": float(len(snapshots)),
        "trades": float(n_trades),
        "ic": corr,
        "hit_rate": hit_rate,
        "avg_gross_bps": float(gross_bps.mean()),
        "avg_net_bps": float(net_bps.mean()),
        "total_net_bps": float(net_bps.sum()),
    }
