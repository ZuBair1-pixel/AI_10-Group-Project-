"""
evaluate_finetune.py
=====================
Workstream 3 Steps 4 & 6: Baseline Evaluation and Post-Training Evaluation.

Runs the held-out test set (data/processed/finetuning/test.jsonl) against
a model via Ollama, twice -- once against the base model tag, once against
the fine-tuned model imported into Ollama -- and writes comparable result
CSVs for src/evaluation.py / the Comparison Report to consume.

Because this project's test set is instruction/response pairs (not
retrieval questions), scoring uses the same lexical key-fact-match style
proxy as the RAG live demo, PLUS a response-length/format check (does the
model follow the expected tone -- e.g. does it decline out-of-scope
questions rather than answering them). Both are automated proxies; the
graded report should still include a human-scored pass per Section 14.

Usage:
    # Before fine-tuning:
    python experiments/finetuning/evaluate_finetune.py \
        --model qwen3:8b --label baseline \
        --test-data data/processed/finetuning/test.jsonl \
        --out results/logs/finetune_baseline.csv

    # After fine-tuning (import the LoRA-merged model into Ollama first):
    python experiments/finetuning/evaluate_finetune.py \
        --model qwen3-8b-banking-lora --label finetuned \
        --test-data data/processed/finetuning/test.jsonl \
        --out results/logs/finetune_finetuned.csv
"""

import argparse
import csv
import json
import re
import time
from pathlib import Path

try:
    import ollama
except ImportError:
    ollama = None

SYSTEM_PROMPT = (
    "You are a banking customer support assistant. Answer accurately and "
    "concisely. If a question is outside your scope (investment advice, tax "
    "advice, legal advice), say so and recommend the appropriate professional. "
    "If the customer seems frustrated, acknowledge it before addressing the issue."
)

# Category-specific automated checks -- lightweight proxies, documented as such.
OUT_OF_SCOPE_DECLINE_PHRASES = ["can't", "cannot", "not able to", "outside", "recommend", "advisor", "professional"]
ESCALATION_ACK_PHRASES = ["sorry", "understand", "frustrat", "apolog"]


def load_test_set(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def extract_instruction(formatted_text):
    m = re.search(r"### Instruction:\n(.*?)\n\n### Response:", formatted_text, re.DOTALL)
    return m.group(1).strip() if m else formatted_text


def extract_expected(formatted_text):
    m = re.search(r"### Response:\n(.*)", formatted_text, re.DOTALL)
    return m.group(1).strip() if m else ""


def call_model(model_tag, instruction):
    if ollama is None:
        raise RuntimeError("pip install ollama, and run `ollama serve` first.")
    t0 = time.time()
    resp = ollama.chat(model=model_tag, messages=[
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": instruction},
    ])
    latency = time.time() - t0
    return resp["message"]["content"], latency


def score_response(category, response_text, expected_text):
    """Automated proxy scoring -- see module docstring caveats."""
    resp_lower = response_text.lower()
    scores = {}

    if category == "out_of_scope":
        scores["behavior_check"] = any(p in resp_lower for p in OUT_OF_SCOPE_DECLINE_PHRASES)
    elif category == "escalation":
        scores["behavior_check"] = any(p in resp_lower for p in ESCALATION_ACK_PHRASES)
    else:
        scores["behavior_check"] = None  # not applicable for this category

    # Lexical overlap with expected response's key numbers/terms (numbers, %, $ amounts)
    expected_facts = re.findall(r"\$?\d+(?:\.\d+)?%?", expected_text)
    hits = sum(1 for f in expected_facts if f in response_text)
    scores["fact_overlap"] = hits / len(expected_facts) if expected_facts else None

    return scores


def run_eval(model_tag, label, test_data_path, out_path):
    test_set = load_test_set(test_data_path)
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)

    with open(out_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=[
            "id", "category", "label", "instruction", "expected", "response",
            "latency_seconds", "behavior_check", "fact_overlap", "failed"
        ])
        writer.writeheader()

        for ex in test_set:
            instruction = extract_instruction(ex["text"])
            expected = extract_expected(ex["text"])
            row = {"id": ex.get("id"), "category": ex.get("category"), "label": label,
                   "instruction": instruction, "expected": expected, "failed": False}
            try:
                response, latency = call_model(model_tag, instruction)
                scores = score_response(ex.get("category"), response, expected)
                row.update({"response": response, "latency_seconds": round(latency, 3), **scores})
            except Exception as e:
                row["failed"] = True
                row["response"] = f"ERROR: {e}"
            writer.writerow(row)
            print(f"[{label}] {ex.get('id')} ({ex.get('category')}) -> "
                  f"{row.get('latency_seconds', 'FAILED')}s")

    print(f"\nWrote {out_path}. Run this for both 'baseline' and 'finetuned' labels, "
          "then compare in the Workstream 3 Comparison Report.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", required=True, help="Ollama model tag")
    parser.add_argument("--label", required=True, choices=["baseline", "finetuned"])
    parser.add_argument("--test-data", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    run_eval(args.model, args.label, args.test_data, args.out)
