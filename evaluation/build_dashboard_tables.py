"""
build_dashboard_tables.py
==========================
Workstream 5 (Evaluation) — builds results/tables/*.csv and results/figures/*.png
strictly from data that was ACTUALLY produced by earlier workstreams:

  - results/logs/retrieval_evaluation_all_k.txt   (Workstream 4, real TF-IDF run)
  - data/processed/finetuning/manifest.json       (Workstream 3, real split)
  - documentation/workstreams/Workstream2_*.docx  (verified model specs — not
    measured experimental data, cited as sourced/documented facts)

This script does NOT invent baseline/prompting/fine-tuning/RAG-vs-non-RAG
accuracy numbers. Those experiments need GPU + Ollama/HF access this sandbox
does not have (see documentation/STATUS.md). Running this script only
formats real numbers that already exist on disk into results/tables/ and
results/figures/, per Section 29's "never fabricate" rule.

Usage:
    python evaluation/build_dashboard_tables.py
"""

import json
import re
from pathlib import Path

import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "results" / "tables"
FIGURES = ROOT / "results" / "figures"
TABLES.mkdir(parents=True, exist_ok=True)
FIGURES.mkdir(parents=True, exist_ok=True)


def parse_retrieval_log():
    """Parse the real, already-executed WS4 retrieval evaluation log."""
    log_path = ROOT / "results" / "logs" / "retrieval_evaluation_all_k.txt"
    text = log_path.read_text()
    blocks = re.findall(r"=== k=(\d+) ===\n(\{.*?\})", text, re.DOTALL)
    rows = []
    for k, json_blob in blocks:
        d = json.loads(json_blob)
        rows.append(d)
    df = pd.DataFrame(rows)

    # Pull out the one out-of-scope query's similarity score vs the range of
    # genuine in-scope hits, for k=1 (numbers don't change by k for this query).
    k1_block = text.split("=== k=1 ===")[1].split("=== k=2 ===")[0]
    scores = [float(x) for x in re.findall(r"top_score=([\d.]+)", k1_block)]
    oos_score = float(re.search(r'\[MISS\].*?top_score=([\d.]+)', k1_block).group(1))
    hit_scores = [s for s in scores if s != oos_score]

    return df, oos_score, min(hit_scores), max(hit_scores)


def parse_finetuning_manifest():
    manifest = json.loads((ROOT / "data" / "processed" / "finetuning" / "manifest.json").read_text())
    return manifest


def write_model_spec_table():
    """Verified (documented, sourced) specs from Workstream 2 — NOT measured
    experimental results. Source: documentation/workstreams/
    Workstream2_Model_Selection_Benchmarking.docx, Section 6 comparison table."""
    rows = [
        {"model": "Qwen3-8B", "params": "8.2B", "context_len": "131K",
         "license": "Apache 2.0", "commercial_use": "Unrestricted",
         "approx_vram_q4_gb": "5-6", "finetune_support": "Yes (SFT/DPO/GRPO)",
         "rag_support": "Yes", "local_deploy": "Ollama/llama.cpp/vLLM",
         "measured_accuracy": "PENDING", "measured_speed": "PENDING",
         "measured_hallucination_rate": "PENDING"},
        {"model": "Gemma 3 4B", "params": "4B", "context_len": "128K",
         "license": "Gemma license (custom, commercial use permitted)",
         "commercial_use": "Permitted (review terms)",
         "approx_vram_q4_gb": "2.2", "finetune_support": "Yes (PEFT)",
         "rag_support": "Yes", "local_deploy": "Ollama/LM Studio",
         "measured_accuracy": "PENDING", "measured_speed": "PENDING",
         "measured_hallucination_rate": "PENDING"},
        {"model": "Phi-4-mini (3.8B)", "params": "3.8B", "context_len": "128K",
         "license": "MIT", "commercial_use": "Unrestricted",
         "approx_vram_q4_gb": "<4", "finetune_support": "Yes (SFT/DPO)",
         "rag_support": "Yes", "local_deploy": "Ollama/llama.cpp",
         "measured_accuracy": "PENDING", "measured_speed": "PENDING",
         "measured_hallucination_rate": "PENDING"},
        {"model": "Mistral Small 3.1 (24B)", "params": "24B", "context_len": "128K",
         "license": "Apache 2.0", "commercial_use": "Unrestricted",
         "approx_vram_q4_gb": "14-16", "finetune_support": "Not benchmarked (comparison-only)",
         "rag_support": "Yes (per vendor docs)", "local_deploy": "Ollama/vLLM",
         "measured_accuracy": "PENDING", "measured_speed": "PENDING",
         "measured_hallucination_rate": "PENDING"},
    ]
    df = pd.DataFrame(rows)
    df.to_csv(TABLES / "model_comparison_specs.csv", index=False)
    return df


def main():
    retrieval_df, oos_score, hit_min, hit_max = parse_retrieval_log()
    retrieval_df.to_csv(TABLES / "retrieval_eval_summary.csv", index=False)

    manifest = parse_finetuning_manifest()
    pd.DataFrame([manifest]).drop(columns=["split_ratios", "prompt_template"]).to_csv(
        TABLES / "finetuning_dataset_summary.csv", index=False
    )

    spec_df = write_model_spec_table()

    # Figure 1: hit-rate@k is flat at 0.95 across k=1..3 (real result)
    fig, ax = plt.subplots(figsize=(5, 3.2))
    ax.bar(retrieval_df["k"].astype(str), retrieval_df["hit_rate_at_k"], color="#34d399")
    ax.set_ylim(0, 1.05)
    ax.set_xlabel("k")
    ax.set_ylabel("Hit-rate@k")
    ax.set_title("TF-IDF Retrieval: Hit-rate@k (20-query test set, real run)")
    for i, v in enumerate(retrieval_df["hit_rate_at_k"]):
        ax.text(i, v + 0.02, f"{v:.2f}", ha="center", fontsize=9)
    fig.tight_layout()
    fig.savefig(FIGURES / "retrieval_hitrate_by_k.png", dpi=150)
    plt.close(fig)

    # Figure 2: in-scope vs out-of-scope similarity separation (real scores)
    fig, ax = plt.subplots(figsize=(5, 3.2))
    ax.bar(["Out-of-scope\n(the 1 miss)", "In-scope hits\n(min)", "In-scope hits\n(max)"],
           [oos_score, hit_min, hit_max], color=["#f87171", "#34d399", "#34d399"])
    ax.set_ylabel("Top similarity score")
    ax.set_title("Real signal: out-of-scope query scores lower")
    fig.tight_layout()
    fig.savefig(FIGURES / "oos_similarity_gap.png", dpi=150)
    plt.close(fig)

    # Figure 3: dataset split (real, from manifest)
    fig, ax = plt.subplots(figsize=(4, 4))
    ax.pie([manifest["train"], manifest["val"], manifest["test"]],
           labels=[f"train ({manifest['train']})", f"val ({manifest['val']})", f"test ({manifest['test']})"],
           colors=["#34d399", "#fbbf24", "#60a5fa"], autopct="%1.0f%%", startangle=90)
    ax.set_title(f"Fine-tuning dataset split (n={manifest['total_after_cleaning']}, seed={manifest['random_seed']})")
    fig.tight_layout()
    fig.savefig(FIGURES / "finetuning_dataset_split.png", dpi=150)
    plt.close(fig)

    print("Wrote real-data tables to results/tables/:")
    print(" - retrieval_eval_summary.csv")
    print(" - finetuning_dataset_summary.csv")
    print(" - model_comparison_specs.csv (verified specs; PENDING columns marked, not filled)")
    print("Wrote figures to results/figures/:")
    print(" - retrieval_hitrate_by_k.png")
    print(" - oos_similarity_gap.png")
    print(" - finetuning_dataset_split.png")
    print(f"\nOut-of-scope similarity: {oos_score:.4f} vs in-scope range [{hit_min:.4f}, {hit_max:.4f}]")


if __name__ == "__main__":
    main()
