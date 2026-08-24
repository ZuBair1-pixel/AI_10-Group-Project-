"""
benchmark.py
============
Runs the baseline / RAG / fine-tuned evaluation described in Sections 7, 8, 12.

Measures per-response: wall-clock latency, tokens/sec (if available), and
resource usage (RAM, VRAM via GPUtil/psutil). Writes raw outputs to
results/logs/ for later scoring by evaluation.py — this script does NOT
compute accuracy/relevance/hallucination itself, since those require either
human judgment or an LLM-as-judge step (see evaluation.py), and must never
be invented here.

Usage:
    python src/benchmark.py --config experiments/baseline/config.yaml
"""

import argparse
import csv
import json
import time
from pathlib import Path

import psutil
import yaml

try:
    import GPUtil
    HAS_GPU = True
except ImportError:
    HAS_GPU = False

try:
    import ollama
except ImportError:
    ollama = None

from rag_pipeline import retrieve, build_rag_prompt


def snapshot_resources():
    snap = {
        "ram_used_gb": round(psutil.virtual_memory().used / 1e9, 2),
        "cpu_percent": psutil.cpu_percent(interval=0.1),
    }
    if HAS_GPU:
        gpus = GPUtil.getGPUs()
        if gpus:
            snap["vram_used_mb"] = round(gpus[0].memoryUsed, 1)
            snap["gpu_percent"] = round(gpus[0].load * 100, 1)
    return snap


def call_model(model_name: str, prompt: str, backend: str = "ollama"):
    """Single point of contact with the model runtime. Swap backend to
    'transformers' if using a HF-hosted model instead of Ollama."""
    if backend == "ollama":
        if ollama is None:
            raise RuntimeError("pip install ollama, and run `ollama serve` first.")
        t0 = time.time()
        resp = ollama.generate(model=model_name, prompt=prompt)
        latency = time.time() - t0
        return {
            "response_text": resp["response"],
            "latency_seconds": round(latency, 3),
            "eval_count": resp.get("eval_count"),          # tokens generated
            "eval_duration_ns": resp.get("eval_duration"),  # generation time
        }
    raise ValueError(f"Unsupported backend: {backend}")


def load_test_cases(path: str):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def run_benchmark(config_path: str):
    with open(config_path) as f:
        config = yaml.safe_load(f)

    test_cases = load_test_cases(config["test_cases_csv"])
    rag_index = config.get("rag_index")  # None => non-RAG run

    out_path = Path(config["output_log"])
    out_path.parent.mkdir(parents=True, exist_ok=True)

    with open(out_path, "w", newline="", encoding="utf-8") as out_f:
        writer = csv.DictWriter(out_f, fieldnames=[
            "test_id", "industry", "category", "model", "query", "used_rag",
            "response_text", "latency_seconds", "retrieval_time_seconds",
            "eval_count", "ram_used_gb", "vram_used_mb", "gpu_percent", "failed"
        ])
        writer.writeheader()

        for model_name in config["models"]:
            for case in test_cases:
                query = case["user_query"]
                used_rag = False
                retrieval_time = None
                prompt = query

                if rag_index:
                    retrieved = retrieve(rag_index, query, k=config.get("top_k", 4))
                    prompt = build_rag_prompt(query, retrieved)
                    retrieval_time = retrieved["retrieval_time_seconds"]
                    used_rag = True

                row = {
                    "test_id": case["test_id"],
                    "industry": case.get("industry"),
                    "category": case.get("category"),
                    "model": model_name,
                    "query": query,
                    "used_rag": used_rag,
                    "retrieval_time_seconds": retrieval_time,
                    "failed": False,
                }
                try:
                    res = call_model(model_name, prompt, backend=config.get("backend", "ollama"))
                    resources = snapshot_resources()
                    row.update({
                        "response_text": res["response_text"],
                        "latency_seconds": res["latency_seconds"],
                        "eval_count": res.get("eval_count"),
                        **resources,
                    })
                except Exception as e:
                    row["failed"] = True
                    row["response_text"] = f"ERROR: {e}"

                writer.writerow(row)
                print(f"[{model_name}] {case['test_id']} -> {row.get('latency_seconds', 'FAILED')}s")

    print(f"\nDone. Raw results written to {out_path}")
    print("Next: run src/evaluation.py to score accuracy/relevance/hallucination.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", required=True)
    parser.add_argument("--rag-index", default=None, help="Override rag_index in config")
    args = parser.parse_args()

    if args.rag_index:
        with open(args.config) as f:
            cfg = yaml.safe_load(f)
        cfg["rag_index"] = args.rag_index
        tmp_path = "/tmp/_benchmark_config_override.yaml"
        with open(tmp_path, "w") as f:
            yaml.safe_dump(cfg, f)
        run_benchmark(tmp_path)
    else:
        run_benchmark(args.config)
