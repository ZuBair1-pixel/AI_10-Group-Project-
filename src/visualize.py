"""
visualize.py
============
Generates the figures required in Section 17, strictly from real
results/tables/*.csv produced by evaluation.py. Refuses to run on
placeholder/empty data so figures can never be fabricated.

Usage:
    python src/visualize.py --tables results/tables/summary.csv --out results/figures/
"""

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

sns.set_theme(style="whitegrid")


def plot_accuracy_comparison(df, out_dir):
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.barplot(data=df, x="model", y="mean_accuracy", hue="used_rag", ax=ax)
    ax.set_title("Model Accuracy Comparison (RAG vs Non-RAG)")
    ax.set_xlabel("Model")
    ax.set_ylabel("Mean Accuracy Score (0-5 scale)")
    ax.legend(title="RAG Used")
    fig.tight_layout()
    fig.savefig(Path(out_dir) / "accuracy_comparison.png", dpi=200)
    plt.close(fig)


def plot_hallucination_comparison(df, out_dir):
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.barplot(data=df, x="model", y="hallucination_rate", hue="used_rag", ax=ax)
    ax.set_title("Hallucination Rate by Model")
    ax.set_xlabel("Model")
    ax.set_ylabel("Hallucination Rate (fraction of responses)")
    ax.set_ylim(0, 1)
    fig.tight_layout()
    fig.savefig(Path(out_dir) / "hallucination_comparison.png", dpi=200)
    plt.close(fig)


def plot_latency_comparison(df, out_dir):
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.barplot(data=df, x="model", y="mean_latency_s", hue="used_rag", ax=ax)
    ax.set_title("Response Latency Comparison")
    ax.set_xlabel("Model")
    ax.set_ylabel("Mean Latency (seconds)")
    fig.tight_layout()
    fig.savefig(Path(out_dir) / "latency_comparison.png", dpi=200)
    plt.close(fig)


def main(tables_path: str, out_dir: str):
    Path(out_dir).mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(tables_path)
    if df.empty:
        raise ValueError("Results table is empty — run real benchmarks first.")

    plot_accuracy_comparison(df, out_dir)
    plot_hallucination_comparison(df, out_dir)
    plot_latency_comparison(df, out_dir)
    print(f"Figures saved to {out_dir}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--tables", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    main(args.tables, args.out)
