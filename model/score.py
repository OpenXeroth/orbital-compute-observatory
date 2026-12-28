"""Count on-time correct responses in paired, client-side request logs."""

import argparse
import csv
import json
import math
from pathlib import Path

DEADLINE_MS = 2000


def read(path):
    with path.open(newline="", encoding="utf-8") as stream:
        rows = csv.DictReader(stream)
        if rows.fieldnames != ["request_id", "sent_ms", "elapsed_ms", "correct"]:
            raise ValueError("Expected request_id,sent_ms,elapsed_ms,correct")
        schedule = {}
        accepted = 0
        for row in rows:
            key = row["request_id"]
            if not key or key in schedule or None in row:
                raise ValueError(f"Invalid or duplicate ID: {key}")
            sent = int(row["sent_ms"])
            if sent < 0 or row["correct"] not in ("0", "1"):
                raise ValueError(f"Invalid request: {key}")
            schedule[key] = sent
            elapsed = row["elapsed_ms"]
            if elapsed == "" and row["correct"] == "0":
                continue
            ms = float(elapsed)
            if not math.isfinite(ms) or ms < 0:
                raise ValueError(f"Invalid duration: {key}")
            accepted += int(row["correct"] == "1" and ms <= DEADLINE_MS)
    return schedule, accepted


def compare(ground, orbit):
    schedule, g = read(ground)
    paired, o = read(orbit)
    if schedule != paired:
        raise ValueError("Unmatched request IDs or send schedules")
    if not g:
        raise ValueError("Ground denominator is zero")
    return dict(offered_per_system=len(schedule), ground_accepted=g, orbit_accepted=o, work_ratio=o / g)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ground", type=Path)
    parser.add_argument("orbit", type=Path)
    args = parser.parse_args()
    print(json.dumps(compare(args.ground, args.orbit), indent=2))
