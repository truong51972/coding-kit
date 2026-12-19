"""Shared strict CSV input for the command-line helpers."""

import csv
import math


def rows(path, columns, *, exact=False):
    with open(path, encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        header = next(reader, [])
        if (
            len(set(header)) != len(header)
            or not set(columns) <= set(header)
            or (exact and header != columns)
        ):
            raise ValueError(f"{path}: invalid header, expected {columns}")
        count = 0
        for values in reader:
            if len(values) != len(header):
                raise ValueError(f"{path}:{reader.line_num}: invalid column count")
            count += 1
            yield dict(zip(header, values))
        if not count:
            raise ValueError(f"{path}: empty dataset")


def number(raw, low=-math.inf, high=math.inf):
    value = float(raw)
    if not math.isfinite(value) or not low <= value <= high:
        raise ValueError(f"expected finite number in [{low}, {high}], got {raw!r}")
    return value


def run(main):
    try:
        main()
    except (ValueError, OSError, csv.Error, ArithmeticError) as error:
        raise SystemExit(str(error)) from error
