"""Optimize binary cost or F1 over distinct OOF scores and never-act."""

import argparse
import csv
import json
from collections import Counter
from contextlib import nullcontext
from fractions import Fraction

from csv_input import number, rows, run


def decimal_fraction(raw):
    number(raw)
    return Fraction(raw)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("oof")
    parser.add_argument("--objective", choices=["cost", "f1"], default="cost")
    parser.add_argument(
        "--weight", help="sample weight column (auto-detect weight or sample_weight)"
    )
    keys = ("tp", "fp", "fn", "tn")
    for key in keys:
        parser.add_argument("--" + key, type=decimal_fraction)
    parser.add_argument("--capacity", type=int)
    parser.add_argument(
        "--fixed", type=lambda x: number(x, 0, 1), action="append", default=[]
    )
    parser.add_argument("--curve", help="new CSV path")
    args = parser.parse_args()
    if args.capacity is not None and args.capacity < 0:
        parser.error("capacity must be nonnegative")
    costs = [getattr(args, key) for key in keys]
    if any(c is None for c in costs) and (
        args.objective == "cost" or any(c is not None for c in costs)
    ):
        parser.error("supply all four costs or omit all for F1")
    weight = args.weight
    if weight in ("y", "p", ""):
        parser.error("choose a separate weight column")
    totals, positives = Counter(), Counter()
    pos, neg = Counter(), Counter()
    for row in rows(args.oof, ["y", "p"]):
        if row["y"] not in ("0", "1"):
            raise ValueError("y must be 0 or 1")
        p = number(row["p"], 0, 1)
        if weight is None:
            names = {"weight", "sample_weight"}.intersection(row)
            if len(names) > 1:
                parser.error("specify --weight for ambiguous columns")
            weight = next(iter(names), None)
        if weight and weight not in row:
            parser.error("missing weight column")
        w = decimal_fraction(row[weight]) if weight else 1
        if w < 0:
            raise ValueError("negative sample weight")
        (pos if row["y"] == "1" else neg)[p] += w
        totals[p] += 1
        positives[p] += int(row["y"])
    n = sum(totals.values())
    events = sum(positives.values())
    events_w, negatives_w = sum(pos.values()), sum(neg.values())
    mass = events_w + negatives_w
    if not mass:
        parser.error("weight sum must be positive")
    flags = tp = tp_w = fp_w = 0

    def evaluate(threshold):
        fp, fn = flags - tp, events - tp
        tn = n - flags - fn
        cells = (tp_w, fp_w, events_w - tp_w, negatives_w - fp_w)
        denom = events_w + tp_w + fp_w
        f1 = Fraction(2 * tp_w, denom) if denom else Fraction(0)
        loss = (
            sum(c * v for c, v in zip(costs, cells)) if costs[0] is not None else None
        )
        return {
            "threshold": threshold,
            "flags": flags,
            "tp": tp,
            "fp": fp,
            "fn": fn,
            "tn": tn,
            "f1": 2 * tp / (events + flags) if events + flags else 0,
            "weighted_f1": number(f1),
            "total_cost": number(loss) if loss is not None else None,
            "mean_cost": number(loss / mass) if loss is not None else None,
            "feasible": args.capacity is None or flags <= args.capacity,
        }, -f1 if args.objective == "f1" else loss

    best, best_loss = evaluate(None)
    fixed = {}
    with (
        open(args.curve, "x", newline="", encoding="utf-8")
        if args.curve
        else nullcontext()
    ) as stream:
        if stream:
            writer = csv.DictWriter(stream, fieldnames=list(best))
            writer.writeheader()
            writer.writerow(best)
        requested = set(args.fixed)
        for p in sorted(set(totals) | requested, reverse=True):
            flags += totals[p]
            tp += positives[p]
            tp_w += pos[p]
            fp_w += neg[p]
            result, loss = evaluate(p)
            if p in requested:
                fixed[p] = result
            if p in totals:
                if stream:
                    writer.writerow(result)
                if result["feasible"] and loss < best_loss:
                    best, best_loss = result, loss
    print(
        json.dumps(
            {
                "objective": args.objective,
                "weight": weight,
                "best": best,
                "fixed": [fixed[t] for t in args.fixed],
            }
        )
    )


if __name__ == "__main__":
    run(main)
