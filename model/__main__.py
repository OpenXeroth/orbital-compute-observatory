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


def report(r):
    a = r["mission"]
    p = a["physical"]
    lines = [
        f"# Orbital Compute Observatory v{r['version']} · {r['as_of']}",
        "",
        "[Method](../../METHOD.md) · [Assumptions](../../assumptions/baseline.json) · [CSV sensitivity runs](scenarios.csv) · [Annual cash flows](annual.csv)",
        "",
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
        "## Sales sensitivity",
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
    r = normalise(evaluate(json.loads(args.config.read_text())))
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
