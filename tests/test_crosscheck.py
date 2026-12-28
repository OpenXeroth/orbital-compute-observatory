"""Independent reconstruction for the published 2035 baseline, no model imports."""

import csv
import unittest
from pathlib import Path


def reconstruct(decline):
    orbital, ground = -1e9, 0
    for q in range(48):
        batches = range(max(0, q - 16), min(32, q))
        n = len(batches)
        alive = sum(403 * 0.98 * 0.98 ** ((q - t - 1) / 4) for t in batches)
        gross = alive * 0.9 * 500 * 0.8 * 7884000 * 0.00015 * (1 - decline) ** (q // 4)
        ship_opex = alive * 25000 + (403 * 0.98 * 30000 if q >= 16 else 0)
        plant = 1977500 * 0.1 / (1 - 1.1 ** (-20))
        ground_opex = (n * 403 * 0.98 * 0.9 * (50000 + plant) + alive * 0.9 * 110376) / 4

        def discounted(capital, buy_now, expense, gross=gross, n=n, q=q):
            net = gross - expense
            tax = max(0, (net - n * capital / 16) * 0.21)
            return (net - tax) / (1.1 ** ((q + 1) / 4)) - capital * buy_now / (1.1 ** (q / 4))

        orbital += discounted(1.6705e9, q < 32, ship_opex)
        ground += discounted(403 * 0.98 * 0.9 * 3e6, 1 <= q <= 32, ground_opex)
    return orbital, ground


class IndependentCheck(unittest.TestCase):
    def test_nine_price_paths(self):
        file = Path(__file__).resolve().parents[1] / "releases/v1.1.0/scenarios.csv"
        with file.open(newline="") as fp:
            rows = [r for r in csv.DictReader(fp) if r["case"].startswith("price_")]
        self.assertEqual(len(rows), 9)
        for r in rows:
            a, b = reconstruct(float(r["annual_decline"]))
            self.assertAlmostEqual(a, float(r["project_npv"]), delta=0.01)
            self.assertAlmostEqual(b, float(r["ground_npv"]), delta=0.01)
