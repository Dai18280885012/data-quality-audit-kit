"""Audit two tabular datasets with an independently reviewable quality report."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd


def read_table(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, dtype="string", keep_default_na=False)


def normalize_key(series: pd.Series) -> pd.Series:
    return series.astype("string").str.strip().str.upper()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--left", required=True, type=Path)
    parser.add_argument("--right", required=True, type=Path)
    parser.add_argument("--key", required=True)
    parser.add_argument("--output-dir", type=Path, default=Path("output"))
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)

    left, right = read_table(args.left), read_table(args.right)
    if args.key not in left.columns or args.key not in right.columns:
        raise ValueError(f"Key {args.key!r} must exist in both inputs")

    left["_normalized_key"] = normalize_key(left[args.key])
    right["_normalized_key"] = normalize_key(right[args.key])
    left_duplicate = left[left["_normalized_key"].duplicated(keep=False)].copy()
    right_duplicate = right[right["_normalized_key"].duplicated(keep=False)].copy()
    left_unique = left.drop_duplicates("_normalized_key", keep="first")
    right_unique = right.drop_duplicates("_normalized_key", keep="first")
    result = left_unique.merge(right_unique, on="_normalized_key", how="left", indicator=True, suffixes=("_left", "_right"))
    unmatched = result[result["_merge"] == "left_only"].copy()

    left_duplicate.to_csv(args.output_dir / "left_duplicates.csv", index=False, encoding="utf-8-sig")
    right_duplicate.to_csv(args.output_dir / "right_duplicates.csv", index=False, encoding="utf-8-sig")
    unmatched.to_csv(args.output_dir / "unmatched_left_rows.csv", index=False, encoding="utf-8-sig")
    result.to_csv(args.output_dir / "joined_result.csv", index=False, encoding="utf-8-sig")
    report = {"left_rows": len(left), "right_rows": len(right), "left_duplicate_rows": len(left_duplicate),
              "right_duplicate_rows": len(right_duplicate), "matched_rows": int((result["_merge"] == "both").sum()),
              "unmatched_left_rows": len(unmatched), "key": args.key}
    (args.output_dir / "audit_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False))


if __name__ == "__main__":
    main()
