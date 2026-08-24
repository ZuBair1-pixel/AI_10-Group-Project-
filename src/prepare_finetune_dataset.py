"""
prepare_finetune_dataset.py
============================
Workstream 3 Step 1-2: Dataset Preparation + Data Processing.

Takes the raw instruction/output pairs in data/raw/finetuning/*.jsonl,
cleans them, checks for duplicates, splits into train/val/test, and
formats each example into the exact prompt template the base model expects
(see documentation/finetuning_prompt_format.md) as a single "text" field
consumable by experiments/finetuning/finetune_qlora.py.

Usage:
    python src/prepare_finetune_dataset.py \
        --in data/raw/finetuning/banking_support_dataset.jsonl \
        --outdir data/processed/finetuning \
        --train 0.7 --val 0.15 --test 0.15 --seed 42
"""

import argparse
import hashlib
import json
from pathlib import Path

from sklearn.model_selection import train_test_split

PROMPT_TEMPLATE = """### Instruction:
{instruction}

### Response:
{output}"""


def load_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def clean_and_dedupe(records):
    n_before = len(records)
    seen = set()
    cleaned = []
    for r in records:
        instr = r.get("instruction", "").strip()
        out = r.get("output", "").strip()
        if not instr or not out:
            continue
        key = hashlib.md5((instr + "||" + out).encode()).hexdigest()
        if key in seen:
            continue
        seen.add(key)
        r["instruction"] = instr
        r["output"] = out
        cleaned.append(r)
    n_after = len(cleaned)
    print(f"Cleaned: {n_before} -> {n_after} records "
          f"({n_before - n_after} removed: empty fields or exact duplicates)")
    return cleaned


def check_category_balance(records):
    counts = {}
    for r in records:
        cat = r.get("category", "uncategorized")
        counts[cat] = counts.get(cat, 0) + 1
    print("Category distribution:")
    for cat, n in sorted(counts.items(), key=lambda x: -x[1]):
        print(f"  {cat}: {n}")
    return counts


def format_for_training(records):
    formatted = []
    for r in records:
        text = PROMPT_TEMPLATE.format(instruction=r["instruction"], output=r["output"])
        formatted.append({"id": r.get("id"), "category": r.get("category"), "text": text})
    return formatted


def split_records(records, train, val, test, seed):
    assert abs(train + val + test - 1.0) < 1e-6, "Splits must sum to 1.0"
    train_r, temp_r = train_test_split(records, train_size=train, random_state=seed)
    rel_val = val / (val + test)
    val_r, test_r = train_test_split(temp_r, train_size=rel_val, random_state=seed)
    return train_r, val_r, test_r


def check_leakage(train_r, test_r):
    train_texts = {r["text"] for r in train_r}
    test_texts = {r["text"] for r in test_r}
    overlap = train_texts & test_texts
    if overlap:
        print(f"⚠️  LEAKAGE: {len(overlap)} identical formatted examples appear in both "
              f"train and test — remove before fine-tuning.")
    else:
        print("No leakage found between train and test sets.")
    return overlap


def write_jsonl(records, path):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps(r) + "\n")


def main(args):
    raw = load_jsonl(args.in_path)
    cleaned = clean_and_dedupe(raw)
    check_category_balance(cleaned)

    train_raw, val_raw, test_raw = split_records(cleaned, args.train, args.val, args.test, args.seed)

    train_fmt = format_for_training(train_raw)
    val_fmt = format_for_training(val_raw)
    test_fmt = format_for_training(test_raw)

    check_leakage(train_fmt, test_fmt)
    check_leakage(train_fmt, val_fmt)

    write_jsonl(train_fmt, Path(args.outdir) / "train.jsonl")
    write_jsonl(val_fmt, Path(args.outdir) / "val.jsonl")
    write_jsonl(test_fmt, Path(args.outdir) / "test.jsonl")

    manifest = {
        "source": args.in_path,
        "total_after_cleaning": len(cleaned),
        "train": len(train_fmt), "val": len(val_fmt), "test": len(test_fmt),
        "split_ratios": {"train": args.train, "val": args.val, "test": args.test},
        "random_seed": args.seed,
        "prompt_template": PROMPT_TEMPLATE,
    }
    with open(Path(args.outdir) / "manifest.json", "w") as f:
        json.dump(manifest, f, indent=2)

    print(f"\nWrote train/val/test JSONL + manifest.json to {args.outdir}")
    print(f"Train: {len(train_fmt)} | Val: {len(val_fmt)} | Test: {len(test_fmt)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--in", dest="in_path", required=True)
    parser.add_argument("--outdir", required=True)
    parser.add_argument("--train", type=float, default=0.7)
    parser.add_argument("--val", type=float, default=0.15)
    parser.add_argument("--test", type=float, default=0.15)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    main(args)
