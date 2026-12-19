"""Validate binary predictions against an ordered reference key."""

import argparse
import json

from csv_input import number, rows, run


def identifiers(records, key):
    seen = {}
    for row in records:
        identifier = row[key]
        if not identifier.strip() or identifier in seen:
            raise ValueError(f"blank or duplicate ID at record {len(seen) + 1}")
        seen[identifier] = None
    return list(seen)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("expected")
    parser.add_argument("predictions")
    parser.add_argument("--id", required=True)
    parser.add_argument("--prob", required=True)
    parser.add_argument("--flag")
    parser.add_argument("--threshold", type=lambda x: number(x, 0, 1))
    parser.add_argument("--unordered", action="store_true")
    args = parser.parse_args()
    if bool(args.flag) != (args.threshold is not None):
        parser.error("provide --flag and --threshold together")
    columns = [args.id, args.prob] + ([args.flag] if args.flag else [])
    if len(set(columns)) != len(columns) or not all(columns):
        parser.error("column names must be distinct and nonempty")
    expected = identifiers(rows(args.expected, [args.id]), args.id)
    records = list(rows(args.predictions, columns, exact=True))
    actual = identifiers(records, args.id)
    if set(expected) != set(actual):
        raise ValueError("prediction ID set differs from expected IDs")
    if not args.unordered and expected != actual:
        raise ValueError("prediction order differs from reference")
    flags = 0
    for i, row in enumerate(records, 1):
        p = number(row[args.prob], 0, 1)
        if args.flag:
            action = int(p >= args.threshold)
            if row[args.flag] != str(action):
                raise ValueError(f"flag mismatch at record {i}")
            flags += action
    print(json.dumps({"rows": len(actual), "flags": flags if args.flag else None}))


if __name__ == "__main__":
    run(main)
