#!/usr/bin/env python3
"""Merge multiple district extraction CSV files into one workbook-friendly CSV."""

from __future__ import annotations

import argparse
from pathlib import Path
import pandas as pd


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("inputs", nargs="+", type=Path)
    parser.add_argument("-o", "--output", type=Path, default=Path("merged_primary_math.csv"))
    args = parser.parse_args()

    frames = []
    for path in args.inputs:
        df = pd.read_csv(path, dtype=str, encoding="utf-8-sig")
        df["source_file"] = path.name
        frames.append(df)
    merged = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()
    merged.to_csv(args.output, index=False, encoding="utf-8-sig")
    print(f"Wrote {len(merged)} rows to {args.output}")

if __name__ == "__main__":
    main()
