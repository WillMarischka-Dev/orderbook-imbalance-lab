"""CLI for orderbook-imbalance-lab."""

from __future__ import annotations

import argparse
from .analytics import run_imbalance_signal_sim, snapshot_metrics
from .data import fetch_binance_depth, generate_synthetic_l2_series


def run_cli(argv: list[str] | None = None) -> str:
    parser = argparse.ArgumentParser(description="Order book imbalance and microprice lab.")
    parser.add_argument("--symbol", default="SOLUSDT", help="Binance spot symbol")
    parser.add_argument("--snapshots", type=int, default=300, help="Simulated L2 series length")
    parser.add_argument("--offline", action="store_true", help="Skip live Binance L2 snapshot")
    args = parser.parse_args(argv)

    series = generate_synthetic_l2_series(n_snapshots=args.snapshots, symbol=args.symbol)
    if args.offline:
        snap = series[-1]
        src = "synthetic"
    else:
        try:
            snap = fetch_binance_depth(args.symbol, limit=50)
            src = "binance-public"
        except Exception:
            snap = series[-1]
            src = "synthetic-fallback"

    m = snapshot_metrics(snap)
    sim = run_imbalance_signal_sim(series, levels=5, threshold=0.25, horizon=1, fee_bps_roundtrip=2.0)

    lines = [
        f"=== Orderbook Imbalance Lab | {args.symbol} ({src}) ===",
        f"Midprice       : {m['midprice']:,.4f}   Microprice : {m['microprice']:,.4f} ({m['micro_edge_bps']:+.2f} bps)",
        f"Spread         : {m['spread_bps']:.2f} bps",
        f"Imbalance      : Top1 {m['imb_top1']:+.3f} | Top5 {m['imb_top5']:+.3f} | Top10 {m['imb_top10']:+.3f}",
        f"Depth (+/-10bp): Bid ${m['bid_depth_10bps_usd']:,.0f} | Ask ${m['ask_depth_10bps_usd']:,.0f}",
        f"Depth (+/-25bp): Bid ${m['bid_depth_25bps_usd']:,.0f} | Ask ${m['ask_depth_25bps_usd']:,.0f}",
        "",
        f"--- Simulated Short-Horizon Signal Test ({int(sim['snapshots'])} L2 snapshots) ---",
        f"Trades         : {int(sim['trades'])}   IC: {sim['ic']:+.3f}   Hit rate: {sim['hit_rate']*100:.1f}%",
        f"Avg gross/trade: {sim['avg_gross_bps']:+.2f} bps   Avg net (2bp fee): {sim['avg_net_bps']:+.2f} bps",
        f"Total net PnL  : {sim['total_net_bps']:+.1f} bps",
    ]
    out = "\n".join(lines)
    print(out)
    return out
