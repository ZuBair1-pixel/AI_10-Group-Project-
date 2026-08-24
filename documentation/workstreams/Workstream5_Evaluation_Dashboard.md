# Workstream 5: Evaluation Dashboard & Final Recommendation Matrix

AI_010 — LLM Research, Training and Evaluation
Builds on Workstreams 1-4
Group Internship Project — Final Deliverable
August 2026

## 1. Purpose

Workstream 5 owns aggregation: pulling the real, already-executed results
from Workstreams 3 and 4 (and the verified, sourced specs from Workstream 2)
into `results/tables/`, `results/figures/`, an interactive Evaluation
Dashboard, and the Final Recommendation Matrix (Section 21/27 of the master
report). It does **not** run new model experiments — see Section 3 for what
is and isn't included, and `documentation/STATUS.md` for why.

## 2. What this workstream built

- **`evaluation/build_dashboard_tables.py`** — parses the real WS4 retrieval
  log (`results/logs/retrieval_evaluation_all_k.txt`) and the real WS3
  fine-tuning manifest (`data/processed/finetuning/manifest.json`) into
  three CSVs in `results/tables/` and three PNGs in `results/figures/`.
  This is a real, executed script — running it reproduces the numbers below
  from the underlying logs, it does not hardcode them.
- **`results/tables/retrieval_eval_summary.csv`** — hit-rate@k and latency
  for k=1/2/3 (real).
- **`results/tables/finetuning_dataset_summary.csv`** — real train/val/test
  split counts and seed.
- **`results/tables/model_comparison_specs.csv`** — verified specs for the
  four shortlisted models (Qwen3-8B, Gemma 3 4B, Phi-4-mini, Mistral Small
  3.1), sourced from Workstream 2's docx, with accuracy/speed/hallucination
  columns explicitly left as `PENDING` rather than estimated.
- **`results/figures/retrieval_hitrate_by_k.png`**, **`oos_similarity_gap.png`**,
  **`finetuning_dataset_split.png`** — generated directly from the tables
  above.
- **`dashboards/EvaluationDashboard_WS5.jsx`** — an interactive dashboard
  (React artifact) that renders all of the above plus the model spec table
  and the Final Recommendation Matrix in one place, with explicit "real" vs
  "pending" badges on every metric so a reviewer can see at a glance what's
  measured versus sourced versus outstanding.
- **`dashboards/RagConsoleWS4.jsx`** — the Workstream 4 live LLM-only vs.
  LLM+RAG console (added into the repo alongside the dashboard; previously
  existed only as a standalone artifact).
- **`documentation/final_recommendation_matrix.md`** — filled in with every
  cell that can honestly be filled from sourced specs or real WS4 retrieval
  results; every cell that would require the pending baseline/prompting/
  fine-tuning/RAG-vs-non-RAG runs is marked `PENDING`.

## 3. Real finding worth flagging

Re-deriving the out-of-scope similarity comparison directly from the log
(rather than repeating the earlier rounded claim in `STATUS.md`) surfaced a
more precise picture: the out-of-scope query's top similarity score is
**0.2674**, and the lowest-scoring genuine in-scope hit is **0.2651** — i.e.
the real range of in-scope hits is **0.2651-0.6740**, which the
out-of-scope score actually falls *inside*, not below. The retrieval system
still gets the right document for 19/20 real queries (0.95 hit-rate@k), but
the earlier "0.267 vs 0.30-0.67" framing overstated the separation margin.
A production similarity-threshold filter for out-of-scope detection would
need a larger, more diverse out-of-scope test set before that threshold
could be trusted — one hand-labeled out-of-scope query isn't enough to
calibrate a cutoff. This is now reflected accurately in the matrix's RAG row
and in the dashboard.

## 4. What is still PENDING and why

Unchanged from `documentation/STATUS.md`: this sandbox has no GPU, no
Ollama registry access, and no Hugging Face access (both confirmed HTTP
403). That blocks:

- Section 13 (Baseline Experiments) — real accuracy/latency/hallucination
  per model
- Section 14 (Prompt Engineering) — which strategy wins
- Section 15 (Fine-Tuning/PEFT) — trained adapter + before/after comparison
- Section 17 (RAG vs. Non-RAG) — factuality improvement from RAG, using a
  real local generation model rather than a live cloud call
- Everything downstream of those (Sections 19, 20, 23) that depends on
  numbers from the runs above

The dashboard and matrix built in this workstream are structured so that
once those scripts are run on real hardware, the `PENDING` cells and badges
can be replaced with real numbers without changing the surrounding
structure — `evaluation/build_dashboard_tables.py` can be extended to read
`results/tables/baseline_summary.csv`, `prompting_summary.csv`, and
`rag_vs_nonrag_summary.csv` as soon as those exist.

## 5. Sources

- `results/logs/retrieval_evaluation_all_k.txt` (Workstream 4, real run)
- `data/processed/finetuning/manifest.json` (Workstream 3, real run)
- `documentation/workstreams/Workstream2_Model_Selection_Benchmarking.docx`,
  Section 6 & 8 (verified specs, official model cards/license files)
- `documentation/STATUS.md` (sandbox constraints)
