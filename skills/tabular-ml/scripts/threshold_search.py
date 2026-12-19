"""Minimize binary decision cost over distinct OOF scores and never-act."""

import argparse
import csv
import json
from collections import Counter
from contextlib import nullcontext
from decimal import Decimal, InvalidOperation

from csv_input import number, rows, run


def money(raw):
    try:
        value = Decimal(raw)
    except InvalidOperation as exc:
        raise ValueError("invalid cost") from exc
    if not value.is_finite():
        raise ValueError("costs must be finite")
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("oof")
    for key in ("tp", "fp", "fn", "tn"):
        parser.add_argument("--" + key, required=True, type=money)
    parser.add_argument("--capacity", type=int)
    parser.add_argument(
        "--fixed", type=lambda x: number(x, 0, 1), action="append", default=[]
    )
    parser.add_argument("--curve", help="new CSV path")
    args = parser.parse_args()
    if args.capacity is not None and args.capacity < 0:
        parser.error("capacity must be nonnegative")
    totals, positives = Counter(), Counter()
    for row in rows(args.oof, ["y", "p"]):
        if row["y"] not in ("0", "1"):
            raise ValueError("y must be 0 or 1")
        p = number(row["p"], 0, 1)
        totals[p] += 1
        positives[p] += int(row["y"])
    n, events = sum(totals.values()), sum(positives.values())
    flags = tp = 0

    def evaluate(threshold):
        fp, fn = flags - tp, events - tp
        tn = n - flags - fn
        loss = args.tp * tp + args.fp * fp + args.fn * fn + args.tn * tn
        return {
            "threshold": threshold,
            "flags": flags,
            "tp": tp,
            "fp": fp,
            "fn": fn,
            "tn": tn,
            "total_cost": number(loss),
            "mean_cost": number(loss / n),
            "feasible": args.capacity is None or flags <= args.capacity,
        }, loss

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
            result, loss = evaluate(p)
            if p in requested:
                fixed[p] = result
            if p in totals:
                if stream:
                    writer.writerow(result)
                if result["feasible"] and loss < best_loss:
                    best, best_loss = result, loss
    print(json.dumps({"best": best, "fixed": [fixed[t] for t in args.fixed]}))


if __name__ == "__main__":
    run(main)
