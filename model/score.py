"""Stream complete, ordered OCO-QA-1 client logs against a shared schedule."""

import argparse
import csv
import json
import math
from pathlib import Path

DEADLINE_MS = 2000
RATES = (10, 100, 1000)
DAY = 86400


def read(path, rate, duration_s, kwh=None):
    if kwh is not None and (not math.isfinite(kwh) or kwh <= 0):
        raise ValueError("Energy must be positive and finite")
    histogram = [0] * (DEADLINE_MS + 2)
    expected = rate * duration_s
    with path.open(newline="", encoding="utf-8") as stream:
        rows = csv.DictReader(stream)
        if rows.fieldnames != ["request_id", "sent_ms", "elapsed_ms", "correct"]:
            raise ValueError("Expected request_id,sent_ms,elapsed_ms,correct")
        count = accepted = correct = late = missing = 0
        for i, row in enumerate(rows):
            if (
                None in row
                or None in row.values()
                or row["request_id"] != str(i)
                or row["sent_ms"] != str(i * 1000 // rate)
                or i >= expected
                or row["correct"] not in ("0", "1")
            ):
                raise ValueError(f"Unmatched request or schedule at index {i}")
            count += 1
            if not row["elapsed_ms"] and row["correct"] == "0":
                missing += 1
                continue
            ms = float(row["elapsed_ms"])
            if not math.isfinite(ms) or ms < 0:
                raise ValueError(f"Invalid response time at index {i}")
            histogram[min(math.ceil(ms), DEADLINE_MS + 1)] += 1
            late += ms > DEADLINE_MS
            correct += row["correct"] == "1"
            accepted += row["correct"] == "1" and ms <= DEADLINE_MS
    if count != expected:
        raise ValueError(f"Incomplete schedule, got {count} of {expected}")
    # Rounded up to the nearest millisecond. Report overflows separately.
    rank = math.ceil(0.99 * (expected - missing))
    p99 = None
    if rank:
        for ms, n in enumerate(histogram):
            rank -= n
            if rank <= 0:
                p99 = ms if ms <= DEADLINE_MS else ">2000"
                break
    return dict(
        response_p99_ms=p99,
        wh_per_accepted=1000 * kwh / accepted if accepted and kwh is not None else None,
        accepted=accepted,
        accepted_per_second=accepted / duration_s,
        correct=correct,
        late=late,
        missing=missing,
        acceptance_fraction=accepted / expected,
    )


def compare(ground, orbit, rate=100, duration_s=DAY, ground_kwh=None, orbit_kwh=None):
    if rate not in RATES or type(duration_s) is not int or duration_s <= 0:
        raise ValueError("Invalid rate or duration")
    g = read(ground, rate, duration_s, ground_kwh)
    o = read(orbit, rate, duration_s, orbit_kwh)
    if not g["accepted"]:
        raise ValueError("Ground denominator is zero")
    return dict(
        rate=rate,
        duration_s=duration_s,
        offered_per_system=rate * duration_s,
        ground=g,
        orbit=o,
        work_ratio=o["accepted"] / g["accepted"],
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ground", type=Path)
    parser.add_argument("orbit", type=Path)
    parser.add_argument("--rate", type=int, choices=RATES, required=True)
    parser.add_argument("--ground-kwh", type=float)
    parser.add_argument("--orbit-kwh", type=float)
    args = parser.parse_args()
    print(
        json.dumps(
            compare(args.ground, args.orbit, args.rate, ground_kwh=args.ground_kwh, orbit_kwh=args.orbit_kwh), indent=2
        )
    )
