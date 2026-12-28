import csv
import json
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from model.comparisons import compare, crossing, experiments

ROOT = Path(__file__).resolve().parents[1]
NEW = ROOT / "releases/v1.2.0"


class ComparisonTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cfg = json.loads((ROOT / "assumptions/baseline.json").read_text())
        cls.data = experiments(cls.cfg)
        cls.rows = {(i["package"], i["scenario"]): i for i in cls.data["comparisons"]}

    def test_no_legacy_drift(self):
        for name in ["scenarios.csv", "annual.csv"]:
            self.assertEqual((NEW / name).read_bytes(), (ROOT / "releases/v1.1.0" / name).read_bytes())
        with (NEW / "scenarios.csv").open() as f:
            prev = {i["case"]: i for i in csv.DictReader(f)}
        for package, case in [("reference", "ground_same_uptime"), ("lower_both", "ground_90_cheap_ship")]:
            self.assertAlmostEqual(self.rows[package, "same_start"]["orbit_minus_earth_usd"],
                                   float(prev[case]["advantage_over_build"]), delta=0.01)
        self.assertEqual(self.cfg["mission"]["ground_availability"], 1)

    def test_all_thresholds_and_bounds(self):
        self.assertEqual(len(self.rows), 102)
        self.assertIsNone(crossing(lambda x: x + 3, 0, 1))
        for row in self.data["thresholds"]:
            opts = {k: row[k] for k in ("flight_cost_usd", "spacecraft_ex_compute_usd")}
            self.assertEqual(row["full_load_ground_kwh"], 228110400)
            self.assertAlmostEqual(row["electricity_only_usd_kwh"] * 228110400, opts["flight_cost_usd"])
            for key, target, direction in [("power", "full_project_usd_kwh", 1),
                                            ("ground_availability", "parity_ground_availability", -1)]:
                def gap(dx):
                    return compare(self.cfg, **opts, **{key: row[target]+dx})["orbit_minus_earth_usd"]
                self.assertAlmostEqual(gap(0), 0, delta=.1)
                self.assertLess(gap(-.0001)*direction, 0)
                self.assertGreater(gap(.0001)*direction, 0)

    def test_frontier_full_repricing(self):
        for r in self.data["frontier"]:
            cost = r["max_spacecraft_ex_compute_usd"]
            if cost is None:
                self.assertLess(r["advantage_at_free_spacecraft_usd"], 0)
            else:
                v = compare(self.cfg, flight_cost_usd=r["flight_cost_usd"], spacecraft_ex_compute_usd=cost)
                self.assertAlmostEqual(v["orbit_minus_earth_usd"], 0, delta=0.1)
        self.assertAlmostEqual(self.data["frontier"][20]["max_spacecraft_ex_compute_usd"], 225300, delta=1)

    def test_delays_independent_discount(self):
        for package in ("reference", "lower_fare", "lower_both"):
            base = self.rows[package, "same_start"]
            for n in range(1, 11):
                row = self.rows[package, f"delay_{n}"]
                self.assertEqual(row["orbit_npv_usd"], base["orbit_npv_usd"])
                self.assertAlmostEqual(row["earth_npv_usd"], base["earth_npv_usd"]/1.1**n, delta=0.01)
        self.assertLess(self.rows["lower_fare", "delay_3"]["orbit_minus_earth_usd"], 0)
        self.assertGreater(self.rows["lower_fare", "delay_4"]["orbit_minus_earth_usd"], 0)
        self.assertLess(self.rows["reference", "delay_6"]["orbit_minus_earth_usd"], 0)

    def test_economics_and_lifetime(self):
        for name in ["earth_uptime_95", "area_90"]:
            self.assertLess(self.rows["lower_both", name]["orbit_minus_earth_usd"], 0)
        r = self.rows["lower_both", "price_fall_5"]
        self.assertGreater(r["orbit_minus_earth_usd"], 0)
        self.assertLess(r["orbit_minus_best_alternative_usd"], 0)
        self.assertGreater(self.rows["lower_fare", "life_6"]["orbit_minus_earth_usd"], 0)
        self.assertGreater(self.rows["reference", "life_6"]["peak_it_mw"], 1400)
        with self.assertRaises(ValueError):
            compare(self.cfg, units_per_flight=32)

    def test_figures(self):
        charts = list(NEW.glob("*.svg"))
        self.assertEqual(len(charts), 3)
        for path in charts:
            root = ET.parse(path).getroot()
            self.assertTrue(root.find("{*}title").text)
            self.assertTrue(root.find("{*}desc").text)
