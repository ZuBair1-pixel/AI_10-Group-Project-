# Repo Map & Workstream Ownership

| Folder | Purpose | Owner (workstream, Section 25) |
|---|---|---|
| `data/raw/` | Untouched source documents/datasets | 3 (Dataset & Fine-Tuning) |
| `data/processed/` | Cleaned/split data, RAG vector index | 3, 4 |
| `data/evaluation/` | `test_cases.csv` — shared eval set | 5 (Evaluation) — but everyone contributes cases |
| `models/` | Fine-tuned model weights/adapters (gitignore large files) | 3 |
| `experiments/baseline/` | Config + results for baseline runs | 2 (Model Comparison) |
| `experiments/prompting/` | Prompt strategy configs | 2 |
| `experiments/finetuning/` | QLoRA training script + logs | 3 |
| `experiments/rag/` | RAG experiment config | 4 (RAG Prototype) |
| `rag/` | (reserved) RAG-specific assets, e.g. source docs for KB | 4 |
| `src/` | All shared, reusable code | 2, 3, 4 jointly maintain |
| `evaluation/` | `build_dashboard_tables.py` — builds results/tables & results/figures from real WS3/WS4 logs | 5 |
| `notebooks/` | Exploratory analysis, figure drafts | 5 |
| `results/tables/` | Aggregated CSV outputs (retrieval eval, dataset summary, model specs) | 5 |
| `results/figures/` | PNG figures for report/presentation | 5 |
| `dashboards/` | `EvaluationDashboard_WS5.jsx`, `RagConsoleWS4.jsx` — interactive React consoles | 4, 5 |
| `results/logs/` | Raw per-response benchmark logs | 2 |
| `documentation/` | Industry analysis, model registry, report, recommendation matrix | 1 (Research), 5 (Documentation) |

**Everyone** contributes to `data/evaluation/test_cases.csv` (their industry's
test cases) and reviews `documentation/final_report.md` before submission —
these are integration points, not single-owner files (per Section 25 note
that these are ownership areas, not silos).
