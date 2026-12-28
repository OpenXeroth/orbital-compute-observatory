import argparse
import csv
import io
import json
from pathlib import Path

from . import evaluate

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "assumptions/baseline.json"


def normalise(x):
    if isinstance(x, dict):
        return {k: normalise(v) for k, v in x.items()}
    if isinstance(x, list):
        return [normalise(v) for v in x]
    if isinstance(x, float):
        return round(x, 2 if abs(x) >= 100000 else 6)
    return x


def table(rows):
    if not rows:
        return ""
    buf = io.StringIO()
    names = list(dict.fromkeys(k for row in rows for k in row))
    writer = csv.DictWriter(buf, fieldnames=names, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue()


def article_report(r):
    lines = [
        "## Article comparison · 90% uptime on both sides unless varied", "",
        "The first section uses equal availability. The historical pricing tables below use 100% on Earth. "
        "All comparisons use the 2035 decision date, constant 2026 US dollars and a 10% real discount rate. "
        "Positive differences favour orbit. Neither build is attractive if both net present values are negative.", "",
        "[All comparisons](comparisons.csv) · [Thresholds](thresholds.csv) · [Manufacturing limits](frontier.csv)", "",
        "Flight | Satellite excluding compute | Change | Orbit NPV ($bn) | Earth NPV ($bn) | Difference ($bn)",
        "---:|---:|---|---:|---:|---:",
    ]
    for v in r["comparisons"]:
        if v["scenario"] in {"same_start", "earth_uptime_95", "price_fall_5", "power_10", "area_90",
                             "delay_5", "life_6", "half_sold", "half_billed_length"}:
            lines.append(f"${v['flight_cost_usd']/1e6:.0f}m | ${v['spacecraft_ex_compute_usd']/1e3:.0f}k | "
                         + v["scenario"].replace("_", " ") + " | "
                         + " | ".join(f"{v[k]/1e9:.2f}" for k in ("orbit_npv_usd", "earth_npv_usd", "orbit_minus_earth_usd")))
    row = r["thresholds"][0]
    cap = r["frontier"][20]["max_spacecraft_ex_compute_usd"]
    lines.extend([
        "", "## How to read the figures", "",
        "![Site reuse on Earth and replacement in orbit](01-infrastructure.svg)", "",
        f"At full load {row['full_load_ground_kwh']:,.0f} kWh covers one flight’s equivalent computers for four years. "
        f"At {row['electricity_only_usd_kwh']*100:.1f} US cents/kWh the gross bill equals a $20m flight. "
        f"Both investments have the same NPV at {row['full_project_usd_kwh']*100:.1f} cents with $500k per spacecraft.", "",
        "![Investment parity by flight and spacecraft cost](02-costs.svg)", "",
        f"At $10m per flight the maximum non-compute cost at parity is ${cap:,.0f} per satellite. "
        "A blank ceiling means Earth wins even with free non-compute hardware.", "",
        "![Effect of shifting the entire terrestrial investment](03-timing.svg)", "",
        "Delay shifts all ground purchases and receipts. Buyers wait and technology stays unchanged. "
        "The dates in the UK register supply context only.", "",
    ])
    return lines


def report(r):
    a = r["mission"]
    p = a["physical"]
    lines = [
        f"# Orbital Compute Observatory v{r['version']} · {r['as_of']}",
        "",
        "[Method](../../METHOD.md) · [Assumptions](../../assumptions/baseline.json) · [CSV sensitivity runs](scenarios.csv) · [Annual cash flows](annual.csv)",
        "",
    ]
    if "comparisons" in r:
        lines.extend(article_report(r))
    lines += [
        "## Capacity test",
        "",
        "Beginning-of-life bounds for the selected target at constant availability, with equal flights and no attrition. Cargo excludes the dispenser. The fit check includes it.",
        "",
        "Effective area | IT kW | Units per flight | Cargo t | Fits known limits",
        "---:|---:|---:|---:|---",
    ]
    for row in p["no_attrition_bounds"]:
        cargo = row["cargo_kg"]
        lines.append(
            f"{row['effective_area']:.0%} | {row['usable_kw']:.2f} | {row['units']} | {cargo / 1000 if cargo else '—'} | {row['fits_known_limits']}"
        )
    if p["blocking"]:
        return "\n".join(lines + ["", "Blocked by " + ", ".join(p["blocking"]) + "\n"])
    v = a["selected"]
    lines += [
        "",
        f"The selected manifest weighs {p['manifest_kg'] / 1000:g} tonnes including flight hardware. Packing remains unverified. With commissioning and losses the fleet peaks at **{a['peak_mw']:.1f} MW**. "
        + (
            "It misses the target."
            if a["target_first_quarter"] is None
            else f"Target reached in quarter {a['target_first_quarter']}."
        ),
        "",
        f"The programme launches {a['launched_tonnes']:,.0f} tonnes of spacecraft. Gross investment including development is ${v['total_invested'] / 1e9:.2f}bn. Peak cumulative funding need before financing is ${v['peak_funding'] / 1e9:.2f}bn.",
        "",
        "## Legacy reference · 100% ground availability",
        "",
        "All money below in billions of constant US dollars. NOPAT is after-tax operating profit. NPV is measured at programme start. These scenarios assume full demand for the specified billable share, no terminal multiple and a fixed deployment commitment.",
        "",
        "Annual fall in selling price | Year 5 revenue | Year 5 NOPAT | Orbit NPV | Ground NPV | Orbit less best of ground or no build",
        "---:|---:|---:|---:|---:|---:",
    ]
    for row in r["scenarios"]:
        if row["case"].startswith("price_"):
            lines.append(
                f"{row['annual_decline']:.0%} | "
                + " | ".join(
                    f"{row[k] / 1e9:,.2f}"
                    for k in ("year5_benefit", "year5_nopat", "project_npv", "ground_npv", "incremental_vs_best")
                )
            )
    b = a["break_even"]
    if b["max_annual_decline"] is not None:
        lines += [
            "",
            f"Zero orbital NPV at an annual realised price fall of **{b['max_annual_decline']:.2%}**. At flat prices the service needs ${b['flat_usd_per_million_answers']:.2f} per million accepted answers or {b['min_flat_utilisation']:.1%} utilisation at the assumed price. This is a project hurdle, with no assurance the ground comparison is beaten.",
        ]
    else:
        lines += ["", "Even flat prices do not cover the cost of capital."]
    lines += [
        "",
        "## Falling terrestrial costs",
        "",
        "The following rows reduce the cost of each successive ground build by the configured annual rate. Pass-through is the fraction of that annual percentage fall reflected in retail prices.",
        "",
        "Pass-through | Annual price decline | Orbit NPV | Ground NPV | Difference",
        "---:|---:|---:|---:|---:",
    ]
    for row in r["scenarios"]:
        if row["case"].startswith("cost_transfer_"):
            lines.append(
                f"{row['case'].split('_')[-1]}% | {row['annual_decline']:.1%} | {row['project_npv'] / 1e9:.2f} | {row['ground_npv'] / 1e9:.2f} | {row['advantage_over_build'] / 1e9:.2f}"
            )
    lines += [
        "",
        "All figures are conditional on the unverified mission and customer assumptions. The model does not predict SpaceX earnings or stock value. See the [critical review](../../REVIEW.md).",
    ]
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description="Run the orbital compute comparison offline")
    parser.add_argument("--config", type=Path, default=BASE)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--write", action="store_true")
    args = parser.parse_args()
    if (args.check or args.write) and args.config != BASE:
        parser.error("Only the baseline has published snapshots")
    cfg = json.loads(args.config.read_text())
    r = normalise(evaluate(cfg))
    if r.get("version") == "1.2.0" and not r["mission"]["physical"]["blocking"]:
        from .comparisons import experiments
        extra = experiments(cfg)
        r.update(normalise(extra))
    raw = json.dumps(r, indent=2, allow_nan=False) + "\n"
    if not (args.write or args.check):
        print(raw, end="")
        return
    outputs = {
        "results.json": raw,
        "report.md": report(r),
        "scenarios.csv": table(r["scenarios"]),
        "annual.csv": table(r["mission"].get("selected", {}).get("years", [])),
    }
    if "comparisons" in r:
        from .figures import figures
        outputs.update({name + ".csv": table(r[name]) for name in extra})
        outputs.update(figures(r))
    dest = ROOT / "releases" / ("v" + r["version"])
    if args.write:
        dest.mkdir(parents=True, exist_ok=True)
    for name, contents in outputs.items():
        path = dest / name
        if args.write:
            path.write_text(contents)
        elif not path.exists() or path.read_text() != contents:
            raise SystemExit(f"Missing or stale snapshot: {name}")
    print("Wrote" if args.write else "Verified", dest.name)


if __name__ == "__main__":
    main()
