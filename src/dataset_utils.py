"""
dataset_utils.py
=================
Implements Section 6 requirements: cleaning, dedup, split, leakage checks.

Usage:
    python src/dataset_utils.py clean --in data/raw/dataset.csv --out data/processed/clean.csv
    python src/dataset_utils.py split --in data/processed/clean.csv --outdir data/processed/
    python src/dataset_utils.py check-leakage --train data/processed/train.csv \
        --test data/processed/test.csv --column text
"""

import argparse
import hashlib
from pathlib import Path

import pandas as pd
from sklearn.model_selection import train_test_split


def clean(in_path: str, out_path: str, text_column: str = "text"):
    df = pd.read_csv(in_path)
    n_before = len(df)

    df = df.dropna(subset=[text_column])
    df[text_column] = df[text_column].astype(str).str.strip()
    df = df[df[text_column].str.len() > 0]

    df["_hash"] = df[text_column].apply(lambda t: hashlib.md5(t.encode()).hexdigest())
    n_dupes = df["_hash"].duplicated().sum()
    df = df.drop_duplicates(subset="_hash").drop(columns="_hash")

    n_after = len(df)
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out_path, index=False)

    print(f"Cleaned {in_path}: {n_before} -> {n_after} rows "
          f"({n_before - n_after - n_dupes} invalid/empty removed, {n_dupes} duplicates removed)")


def split(in_path: str, outdir: str, train=0.7, val=0.15, test=0.15, seed=42):
    assert abs(train + val + test - 1.0) < 1e-6, "Splits must sum to 1.0"
    df = pd.read_csv(in_path)

    train_df, temp_df = train_test_split(df, train_size=train, random_state=seed)
    rel_val = val / (val + test)
    val_df, test_df = train_test_split(temp_df, train_size=rel_val, random_state=seed)

    Path(outdir).mkdir(parents=True, exist_ok=True)
    train_df.to_csv(Path(outdir) / "train.csv", index=False)
    val_df.to_csv(Path(outdir) / "val.csv", index=False)
    test_df.to_csv(Path(outdir) / "test.csv", index=False)

    print(f"Split {len(df)} rows -> train={len(train_df)}, val={len(val_df)}, test={len(test_df)}")
    print(f"Random seed used: {seed} (record this in documentation for reproducibility)")


def check_leakage(train_path: str, test_path: str, column: str = "text"):
    train_texts = set(pd.read_csv(train_path)[column].astype(str).str.strip())
    test_texts = set(pd.read_csv(test_path)[column].astype(str).str.strip())
    overlap = train_texts & test_texts

    if overlap:
        print(f"⚠️  LEAKAGE DETECTED: {len(overlap)} exact-match rows appear in both "
              f"train and test sets. Remove these before evaluating.")
        for row in list(overlap)[:5]:
            print(f"   - {row[:80]}...")
    else:
        print("No exact-match leakage found between train and test sets.")
    return overlap


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)

    c = sub.add_parser("clean")
    c.add_argument("--in", dest="in_path", required=True)
    c.add_argument("--out", required=True)
    c.add_argument("--column", default="text")

    s = sub.add_parser("split")
    s.add_argument("--in", dest="in_path", required=True)
    s.add_argument("--outdir", required=True)

    l = sub.add_parser("check-leakage")
    l.add_argument("--train", required=True)
    l.add_argument("--test", required=True)
    l.add_argument("--column", default="text")

    args = parser.parse_args()
    if args.command == "clean":
        clean(args.in_path, args.out, args.column)
    elif args.command == "split":
        split(args.in_path, args.outdir)
    elif args.command == "check-leakage":
        check_leakage(args.train, args.test, args.column)
