import unittest
from orderbook_lab import (
    L2Snapshot,
    depth_within_bps,
    generate_synthetic_l2_series,
    microprice,
    orderbook_imbalance,
    run_imbalance_signal_sim,
    snapshot_metrics,
)
from orderbook_lab.cli import run_cli


class TestOrderbookLab(unittest.TestCase):
    def test_microprice_and_imbalance_bounds(self):
        snap = L2Snapshot(
            timestamp_ms=1000,
            symbol="SOLUSDT",
            bids=[(100.0, 30.0), (99.9, 20.0)],
            asks=[(100.2, 10.0), (100.3, 10.0)],
        )
        mp = microprice(snap)
        self.assertGreater(mp, snap.midprice)
        self.assertLess(mp, snap.best_ask)
        imb1 = orderbook_imbalance(snap, 1)
        self.assertAlmostEqual(imb1, 0.5, places=6)
        b, a = depth_within_bps(snap, 50.0)
        self.assertGreater(b, a)

    def test_snapshot_metrics_and_signal_sim(self):
        series = generate_synthetic_l2_series(n_snapshots=250, seed=9)
        m = snapshot_metrics(series[0])
        self.assertGreater(m["spread_bps"], 0.0)
        sim = run_imbalance_signal_sim(series, levels=5, threshold=0.2, horizon=1)
        self.assertGreater(sim["trades"], 0)
        self.assertGreater(sim["ic"], 0.0)
        self.assertGreater(sim["hit_rate"], 0.5)

    def test_cli_offline(self):
        out = run_cli(["--symbol", "SOLUSDT", "--snapshots", "120", "--offline"])
        self.assertIn("Orderbook Imbalance Lab", out)
        self.assertIn("Hit rate", out)


if __name__ == "__main__":
    unittest.main()
