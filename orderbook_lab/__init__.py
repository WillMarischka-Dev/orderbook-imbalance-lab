"""Order book depth, imbalance, microprice analytics, and short-horizon signal lab."""

from .analytics import (
    L2Snapshot,
    depth_within_bps,
    microprice,
    orderbook_imbalance,
    snapshot_metrics,
    run_imbalance_signal_sim,
)
from .data import fetch_binance_depth, generate_synthetic_l2_series

__all__ = [
    "L2Snapshot",
    "depth_within_bps",
    "microprice",
    "orderbook_imbalance",
    "snapshot_metrics",
    "run_imbalance_signal_sim",
    "fetch_binance_depth",
    "generate_synthetic_l2_series",
]
