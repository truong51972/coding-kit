"""Reserve a baseline and select distinct binary screening candidates."""

import argparse
import csv
import math
import sys
from dataclasses import dataclass
from itertools import groupby

from csv_input import number, rows, run


@dataclass(frozen=True)
class Candidate:
    id: str
    auc_cv: float
    cost: float
    features: int
    sd: float | None


def frontier(ordered):
    best = math.inf
    for _, group in groupby(ordered, key=lambda c: c.auc_cv):
        first = next(group)
        if first.cost < best:
            best = first.cost
            yield first
            for candidate in group:
                if candidate.cost == best:
                    yield candidate


def main():
    roles = ["auc", "cost", "stable", "simple", "pareto"]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("screen")
    parser.add_argument("--baseline", required=True)
    parser.add_argument("--tolerance", type=lambda x: number(x, 0, 1), required=True)
    parser.add_argument("--roles", choices=roles, nargs="+", default=roles)
    args = parser.parse_args()
    if len(set(args.roles)) != len(args.roles):
        parser.error("duplicate roles")
    candidates = {}
    for row in rows(args.screen, ["id", "auc_cv", "cost", "features"]):
        key = row["id"]
        size = int(row["features"])
        if not key.strip() or key in candidates or size <= 0:
            raise ValueError("expected unique nonblank IDs and positive feature counts")
        sd = number(row.get("sd", ""), 0) if "stable" in args.roles else None
        candidates[key] = Candidate(
            key, number(row["auc_cv"], 0, 1), number(row["cost"]), size, sd
        )
    if args.baseline not in candidates:
        parser.error("baseline missing from screen")
    ordered = sorted(
        candidates.values(), key=lambda c: (-c.auc_cv, c.cost, c.features, c.id)
    )
    near = [c for c in ordered if c.auc_cv >= ordered[0].auc_cv - args.tolerance]
    front = list(frontier(ordered))
    high, low = front[0], front[-1]

    def distance(c):
        return math.hypot(
            (high.auc_cv - c.auc_cv) / (high.auc_cv - low.auc_cv or 1),
            (c.cost - low.cost) / (high.cost - low.cost or 1),
        )

    pools = {
        "auc": (ordered, lambda c: 0),
        "cost": (ordered, lambda c: c.cost),
        "simple": (near, lambda c: c.features),
        "stable": (near, lambda c: c.sd),
        "pareto": (front, distance),
    }
    writer = csv.writer(sys.stdout)
    writer.writerow(["role", "id", "auc_cv", "cost", "features", "sd"])
    selected = set()
    for role in ["baseline", *args.roles]:
        if role == "baseline":
            c = candidates[args.baseline]
        else:
            pool, score = pools[role]
            c = min((x for x in pool if x.id not in selected), key=score, default=None)
            if c is None:
                print(
                    f"skipped {role}: no distinct eligible candidate", file=sys.stderr
                )
                continue
        selected.add(c.id)
        writer.writerow([role, c.id, c.auc_cv, c.cost, c.features, c.sd])


if __name__ == "__main__":
    run(main)
