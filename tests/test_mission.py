import json
import unittest
from pathlib import Path

from model import evaluate
from model.mission import cohorts, ground, integrated, limits, physical, value
from model.scenarios import sweep

BASE = Path(__file__).resolve().parents[1] / "assumptions/baseline.json"


def case(**settings):
    cfg = json.loads(BASE.read_text())
    cfg["mission"].update(settings)
    return cfg


class FlightTests(unittest.TestCase):
    def test_limits(self):
        outcome = physical(case())
        self.assertIsNone(outcome["volume_limit"])
        self.assertFalse(outcome["packing_verified"])
        self.assertEqual(outcome["manifest_kg"], 98000)
        self.assertEqual([r["units"] for r in outcome["no_attrition_bounds"]], [31, 32, 34, 36])
        self.assertAlmostEqual(limits(case(effective_area=0.85))["usable_kw"], 151.72826, 4)
        self.assertLess(limits(case(effective_area=0.85), 4)["usable_kw"], 151)

    def test_blocked_has_no_project_value(self):
        for c, flag in [
            (case(units_per_flight=32), "mass"),
            (case(usable_volume_m3=300, stowed_m3=10), "volume"),
            (case(bus_kw=205), "no live capacity"),
        ]:
            r = evaluate(c)
            self.assertIn(flag, r["mission"]["physical"]["blocking"])
            self.assertNotIn("selected", r["mission"])
            self.assertEqual(r["scenarios"], [])

    def test_solar_shortfall_flows_through(self):
        c = case()
        c["designs"]["larger"]["solar_kw"] = 170
        mission = integrated(c)
        self.assertAlmostEqual(mission["physical"]["begin"]["usable_kw"], 151.5)
        self.assertLess(mission["peak_mw"], 850)
        self.assertLess(mission["selected"]["project_npv"], 0)

    def test_replacement_and_commissioning(self):
        data = case(entry_probability=1, annual_attrition=0)
        rows = cohorts(data)
        self.assertEqual(len(rows), 48)
        self.assertEqual(rows[0]["mw"], 0)
        self.assertAlmostEqual(rows[1]["mw"], 13 * 31 * 0.9 * 0.175)
        self.assertAlmostEqual(rows[16]["mw"], 4 * 52 * 31 * 0.9 * 0.175)
        self.assertAlmostEqual(rows[17]["mw"], rows[16]["mw"])
        self.assertAlmostEqual(rows[-1]["mw"], rows[1]["mw"])
        self.assertEqual(integrated(data)["target_first_quarter"], 17)
        self.assertIsNone(integrated(case())["target_first_quarter"])

    def test_invalid(self):
        for cfg in (
            case(availability=1.1),
            case(annual_attrition=-0.1),
            case(effective_area=1.1),
            case(service_years=3),
            case(discount_rate=float("nan")),
            case(stowed_m3=25),
        ):
            with self.assertRaises(ValueError):
                physical(cfg)


class FinanceTests(unittest.TestCase):
    def test_recovery(self):
        self.assertAlmostEqual(ground(case())["launch_only_allowance_usd"]["0.9"], 77545.83, 2)
        self.assertAlmostEqual(ground(case(discount_rate=0))["launch_only_allowance_usd"]["0.9"], -146696.40)

    def test_cash_reconciles(self):
        c = case(discount_rate=0, displaced_margin_per_flight_usd=10000)
        v = value(c, cohorts(c), detail=True)
        for side, pv in [("", "project_npv"), ("ground_", "ground_npv")]:
            self.assertAlmostEqual(sum(y[side + "free_cash_flow"] for y in v["years"]), v[pv], delta=0.01)
            self.assertAlmostEqual(sum(y[side + "depreciation"] - y[side + "capex"] for y in v["years"]), 0, delta=0.01)

    def test_single_cohort_hand_calculation(self):
        c = case(
            tax_rate=0,
            service_years=1,
            commission_quarters=0,
            deployment_years=1,
            entry_probability=1,
            annual_attrition=0,
            units_per_flight=1,
            availability=1,
            utilisation=1,
        )
        c["comparison"]["years"] = 1
        c["fleet"]["launches_year"] = 1
        # One flight at Q4 opening, four operating receipts including disposal.
        gross = 500 * 8760 * 3600 * 0.00015
        calc = (
            -1e9
            - 23.5e6 / (1.1**0.75)
            + sum((gross - 1e5) / 4 / 1.1 ** (t / 4) for t in range(4, 8))
            - 30000 / 1.1**1.75
        )
        self.assertAlmostEqual(value(c, cohorts(c))["project_npv"], calc, delta=0.01)

    def test_price_threshold_and_demand(self):
        c = case()
        r = integrated(c)
        self.assertAlmostEqual(r["selected"]["project_npv"] / 1e9, 2.4958, 4)
        b = r["break_even"]
        self.assertAlmostEqual(value(c, cohorts(c), b["max_annual_decline"])["project_npv"], 0, delta=0.1)
        d = case(utilisation=b["min_flat_utilisation"])
        self.assertAlmostEqual(value(d, cohorts(d))["project_npv"], 0, delta=2)
        self.assertIsNone(integrated(case(utilisation=0.50))["break_even"]["max_annual_decline"])

    def test_consistent_counterfactual(self):
        by = {r["case"]: r for r in sweep(case())}
        self.assertEqual(by["cost_transfer_0"]["project_npv"], by["price_0"]["project_npv"])
        self.assertGreater(by["cost_transfer_0"]["ground_npv"], by["price_0"]["ground_npv"])
        self.assertEqual(by["cost_transfer_25"]["project_npv"], by["price_5"]["project_npv"])
        self.assertAlmostEqual(
            by["ground_2_years_later"]["ground_npv"], by["price_0"]["ground_npv"] / 1.1**2, delta=0.01
        )
        self.assertEqual(by["price_20"]["incremental_vs_best"], by["price_20"]["project_npv"])
        self.assertAlmostEqual(
            by["price_0"]["project_pv_reference_year"], by["price_0"]["project_npv"] / 1.1**9, delta=0.01
        )
        self.assertEqual(by["price_20"]["project_npv"], by["buy_instead"]["project_npv"])
        self.assertGreater(by["ground_90_cheap_ship"]["advantage_over_build"], 0)
        self.assertLess(by["both_faster"]["advantage_over_build"], 0)
        self.assertAlmostEqual(by["both_faster"]["max_annual_decline"], 0.120247, 5)
        self.assertAlmostEqual(by["joint_upside"]["incremental_vs_best"] / 1e9, 0.951359, 5)
        self.assertIsNone(by["thermal_85"]["max_annual_decline"])
