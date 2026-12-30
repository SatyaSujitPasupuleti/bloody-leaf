#!/usr/bin/env python3
"""Evaluate a recorded Leaf/Books comparison without launching any app."""
import argparse
import json
import math
from pathlib import Path
from statistics import median

import run

BASELINE = Path(__file__).with_name("baseline.json")


def positive(row, key):
    value = row.get(key)
    if type(value) not in (float, int) or not math.isfinite(value) or value <= 0:
        raise ValueError(f"Invalid or missing {key}")
    return value


def evaluate(report, baseline, expected_build=None, every_launch=False):
    """Recompute results from alternating raw trials. Ignore stored verdicts."""
    build = report["versions"]["Leaf"]
    if expected_build is not None and str(build) != expected_build:
        raise ValueError(f"Expected Leaf {expected_build}, recorded Leaf {build}")
    rows = report["samples"]
    if not isinstance(rows, list) or not 6 <= len(rows) <= 40 or len(rows) % 2:
        raise ValueError("Expected 3 to 20 complete pairs")
    leaf = []
    for index, row in enumerate(rows):
        pair = index // 2 + 1
        app = "Leaf" if index % 4 in (0, 3) else "Books"
        if row["app"] != app or row["pair"] != pair or row.get("unreadable", 0):
            raise ValueError(f"Incomplete or mismatched pair {pair}")
        for metric in run.keys:
            if metric in run.limits or metric in row:
                positive(row, metric)
        if min(row["peak_main_mib"], row["attributed_mib"]) < row["main_mib"]:
            raise ValueError(f"Inconsistent memory figures in pair {pair}")
        if app == "Leaf":
            for metric in ("shelf_ms", "book_open_ms", "first_page_count"):
                positive(row, metric)
            if type(row["preloaded"]) is not bool or row["cover_hit"] is not False:
                raise ValueError(f"Expected immediate selection in pair {pair}")
            leaf.append(row)

    reference = baseline["median"]
    for metric in run.limits:
        positive(reference["Leaf"], metric)
    medians = run.median(rows)
    issues = run.check(medians, reference)
    launch = median(row["launch_ms"] for row in leaf)
    misses = [r["pair"] for r in leaf if r["launch_ms"] >= 145]
    if every_launch and misses:
        issues.append("Launch target missed in pairs " + ", ".join(map(str, misses)))
    elif launch >= 145:
        issues.append("Launch target missed")
    if not all(row["preloaded"] for row in leaf):
        issues.append("Reader warmup missed")
    if len({row["first_page_count"] for row in leaf}) != 1:
        issues.append("First chapter pagination changed across trials")
    return {
        "status": "REGRESSION" if issues else "PASS",
        "recorded_build": build,
        "pairs": len(leaf),
        "missed_pairs": misses,
        "slowest_launch_ms": max(row["launch_ms"] for row in leaf),
        "median": medians,
        "book_open_ms": median(row["book_open_ms"] for row in leaf),
        "shelf_ms": median(row["shelf_ms"] for row in leaf),
        "issues": issues,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("recording", type=Path)
    parser.add_argument("--build", help="Reject recordings of any other Leaf version")
    parser.add_argument("--every-launch", action="store_true",
                        help="Require every Leaf launch to be strictly under 145 ms")
    args = parser.parse_args()
    try:
        result = evaluate(json.loads(args.recording.read_text()),
                          json.loads(BASELINE.read_text()), args.build, args.every_launch)
    except (OSError, ValueError, TypeError, KeyError, AttributeError, OverflowError) as exc:
        print(json.dumps({"status": "INCOMPLETE", "error": str(exc)}))
        return 2
    print(json.dumps(result, allow_nan=False))
    return int(bool(result["issues"]))


if __name__ == "__main__":
    raise SystemExit(main())
