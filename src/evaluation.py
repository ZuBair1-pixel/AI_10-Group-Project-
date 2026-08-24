"""
evaluation.py
=============
Scores raw benchmark outputs (from benchmark.py) against expected answers.

Two scoring modes, both legitimate and both must be labeled as such in the
report (never present one as the other):

1. HUMAN SCORING (default, most rigorous): exports a CSV for a human rater
   to fill in accuracy/relevance/hallucination columns.
2. LLM-AS-JUDGE (optional, faster): uses a separate strong model to score
   responses against expected_answer. Must be documented as "LLM-judged",
   not "measured ground truth", per Section 29 quality rules.

Usage:
    # Step 1: prepare a scoring sheet for a human rater
    python src/evaluation.py prepare --log results/logs/baseline_run.csv \
        --test-cases data/evaluation/test_cases.csv --out results/tables/to_score.csv

    # Step 2 (after human fills in scores): aggregate
    python src/evaluation.py aggregate --scored results/tables/scored.csv \
        --out results/tables/summary.csv
"""

import argparse
import csv
from pathlib import Path

import pandas as pd


def prepare_scoring_sheet(log_path: str, test_cases_path: str, out_path: str):
    log_df = pd.read_csv(log_path)
    tc_df = pd.read_csv(test_cases_path)[["test_id", "expected_answer_key_facts"]]

    merged = log_df.merge(tc_df, on="test_id", how="left")
    merged["accuracy_score"] = ""       # 0-5 scale, rater fills in
    merged["relevance_score"] = ""      # 0-5 scale
    merged["hallucination_present"] = ""  # yes/no
    merged["notes"] = ""

    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    merged.to_csv(out_path, index=False)
    print(f"Scoring sheet ready at {out_path}.")
    print("Have a rater (or run an LLM-judge pass) fill in the 4 blank columns, "
          "then run `aggregate`.")


def aggregate(scored_path: str, out_path: str):
    df = pd.read_csv(scored_path)

    required = ["accuracy_score", "relevance_score", "hallucination_present"]
    missing = [c for c in required if df[c].isna().all()]
    if missing:
        raise ValueError(
            f"Columns {missing} are empty — score the sheet before aggregating. "
            "Never fill these with placeholder/estimated values."
        )

    df["hallucination_flag"] = df["hallucination_present"].str.lower().eq("yes")

    summary = df.groupby(["model", "used_rag"]).agg(
        n=("test_id", "count"),
        mean_accuracy=("accuracy_score", "mean"),
        std_accuracy=("accuracy_score", "std"),
        mean_relevance=("relevance_score", "mean"),
        hallucination_rate=("hallucination_flag", "mean"),
        mean_latency_s=("latency_seconds", "mean"),
        std_latency_s=("latency_seconds", "std"),
        failure_rate=("failed", "mean"),
    ).reset_index()

    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    summary.to_csv(out_path, index=False)
    print(summary.to_string(index=False))
    print(f"\nSaved summary to {out_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)

    prep = sub.add_parser("prepare")
    prep.add_argument("--log", required=True)
    prep.add_argument("--test-cases", required=True)
    prep.add_argument("--out", required=True)

    agg = sub.add_parser("aggregate")
    agg.add_argument("--scored", required=True)
    agg.add_argument("--out", required=True)

    args = parser.parse_args()
    if args.command == "prepare":
        prepare_scoring_sheet(args.log, args.test_cases, args.out)
    elif args.command == "aggregate":
        aggregate(args.scored, args.out)
