import csv
import json
import tempfile
import unittest
from pathlib import Path

from model import capacity_kw, costs, evaluate, replacements, required_c
from model.score import compare

ROOT = Path(__file__).resolve().parents[1]
CFG = json.loads((ROOT / "assumptions/baseline.json").read_text())
RESULT = evaluate(CFG)
ENV = CFG["environments"]["illustration"]


def records(name):
    with (ROOT / name).open(newline="") as fp:
        return list(csv.DictReader(fp))


class TestPhysics(unittest.TestCase):
    def test_ceiling_and_area(self):
        self.assertEqual(RESULT["units_saved"], 2619)
        self.assertEqual(RESULT["area_saved_m2"], 2340)
        for key, d in RESULT["designs"].items():
            p = CFG["designs"][key]["average_kw"]
            self.assertLess((d["units"] - 1) * p, 1e6)
            self.assertGreaterEqual(d["units"] * p, 1e6)
        self.assertEqual(RESULT["designs"]["larger"]["panels"][0]["fleet_t"], 4572)

    def test_energy_balance(self):
        t = required_c(175, 160, ENV)
        self.assertAlmostEqual(t, 64.13, 2)
        self.assertAlmostEqual(capacity_kw(t, t, 160, ENV), 175)
        self.assertAlmostEqual(required_c(175, 160, ENV, 1), required_c(175, 80, ENV))
        self.assertAlmostEqual(capacity_kw(70, 85, 160, ENV), 211.179, 3)
        self.assertAlmostEqual(capacity_kw(60, 75, 160, ENV), 183.885, 3)

    def test_distinct_burst_budgets(self):
        d = RESULT["designs"]["larger"]
        self.assertEqual(d["burst_excess_heat_mj"], 4.5)
        self.assertEqual(d["burst_min_electric_deficit_mj"], 2.4)

    def test_replacement_threshold(self):
        self.assertEqual([r["units_per_flight"] for r in RESULT["replacements"]], [22, 25, 41])
        for r in RESULT["replacements"]:
            factor = 175 * 52 * r["years"] * r["availability"]
            self.assertLess((r["units_per_flight"] - 1) * factor, 1e6)
            self.assertGreaterEqual(r["units_per_flight"] * factor, 1e6)

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            required_c(175, 160, dict(ENV, emissivity=1.1))
        with self.assertRaises(ValueError):
            replacements(175, dict(CFG["fleet"], cases=[dict(years=5, availability=1.1)]))
        with self.assertRaises(ValueError):
            costs(175, dict(CFG["comparison"], pue=0.9))


class TestWork(unittest.TestCase):
    def test_reference(self):
        c = RESULT["costs"]
        self.assertEqual(c["electricity_usd"], 441504)
        self.assertEqual(c["powered"]["equal_work_premium_usd"], -158496)
        self.assertEqual(c["new_build"]["equal_work_premium_usd"], 237004)
        self.assertAlmostEqual(c["new_build"]["scenarios"][1]["net_premium_ceiling_usd"], -146696.4)

    def test_parity(self):
        for common in (1e6, 5e6):
            c = costs(175, dict(CFG["comparison"], common_compute_usd=common))
            self.assertEqual(c["new_build"]["equal_work_premium_usd"], 237004)
            for row in c["new_build"]["scenarios"]:
                self.assertAlmostEqual(
                    (common + 600000 + row["net_premium_ceiling_usd"]) / row["work_ratio"], common + 837004
                )

    def test_scoring(self):
        header = "request_id,sent_ms,elapsed_ms,correct\n"
        with tempfile.TemporaryDirectory() as tmp:
            a, b = Path(tmp) / "a.csv", Path(tmp) / "b.csv"
            a.write_text(header + "a,0,999,1\nb,1,2000,1\nc,2,10,0\n")
            b.write_text(header + "a,0,2001,1\nb,1,2000,1\nc,2,,0\n")
            self.assertEqual(compare(a, b)["work_ratio"], 0.5)
            for data in ("a,0,0,1\n", "a,0,0,1\na,0,0,1\n", "a,0,nan,1\n"):
                b.write_text(header + data)
                with self.assertRaises(ValueError):
                    compare(a, b)


class TestEvidence(unittest.TestCase):
    def test_provenance(self):
        claims = records("evidence/claims.csv")
        ids = {c["id"] for c in claims}
        self.assertEqual(len(ids), len(claims))
        for section in [
            *CFG["designs"].values(),
            *CFG["environments"].values(),
            CFG["thermal"],
            CFG["fleet"],
            CFG["comparison"],
        ]:
            self.assertTrue(set(section["refs"]) <= ids)
        uk = records("evidence/uk.csv")
        self.assertGreaterEqual(len({r["project_id"] for r in uk}), 10)
        for r in uk + claims:
            self.assertTrue(r["url"].startswith("https://"))
            self.assertNotIn(None, r)
            self.assertNotIn(None, r.values())
        for r in uk:
            self.assertIn(r["status"], ("reported", "target"))
        register = records("predictions/register.csv")
        self.assertEqual(len(register), len({r["id"] for r in register}))
        for r in register:
            self.assertLess(r["recorded"], r["deadline"])
