import argparse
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
    return round(x, 6) if isinstance(x, float) else x


def report(r):
    c = r["costs"]
    lines = [
        f"# Model results · {r['as_of']}",
        "",
        "Scenario calculations only. See the [method](../../METHOD.md) and [inputs](../../assumptions/baseline.json) at the same tag.",
        "",
        "## Fleet and thermal bounds",
        "",
        "Design | Units | Panel m² | Average wall °C, illustration | Continuous peak °C, illustration",
        "---|---:|---:|---:|---:",
    ]
    for name, d in r["designs"].items():
        lines.append(
            f"{name} | {d['units']:,} | {d['total_panel_m2']:,} | {d['average_wall_c']['illustration']:.2f} | {d['continuous_peak_wall_c']:.2f}"
        )
    lines += [
        "",
        "## Larger design in steady replacement",
        "",
        "Life in years | Availability | Units per flight | Gross kg per unit ceiling",
        "---:|---:|---:|---:",
    ]
    for row in r["replacements"]:
        lines.append(
            f"{row['years']} | {row['availability']:.0%} | {row['units_per_flight']} | {row['kg_per_unit_ceiling']:,.1f}"
        )
    lines += [
        "",
        "## Maximum net orbital premium after launch, USD",
        "",
        "Negative values require savings elsewhere. Positive values are budgets for remaining differences.",
        "",
        "Orbit / ground accepted work | Powered site | New build",
        "---:|---:|---:",
    ]
    for a, b in zip(c["powered"]["scenarios"], c["new_build"]["scenarios"], strict=True):
        lines.append(
            f"{a['work_ratio']:.0%} | {a['net_premium_ceiling_usd']:,.2f} | {b['net_premium_ceiling_usd']:,.2f}"
        )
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
    outputs = {"results.json": json.dumps(r, indent=2, allow_nan=False) + "\n", "report.md": report(r)}
    if not (args.write or args.check):
        print(outputs["results.json"], end="")
        return
    dest = ROOT / "releases" / r["as_of"]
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
