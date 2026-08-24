# Project Status — What's Real vs What's Still Pending

## ⚠️ Model selection was updated (Aug 2026)

Workstream 1's actual research document (uploaded by the team) shortlisted a
newer, verified model set — **Qwen3-8B, Gemma 3 4B, Phi-4-mini, and Mistral
Small 3.1** — superseding the earlier Llama 3.2 3B / Phi-3 Mini / Qwen2.5-3B
placeholder set used in this project's first draft. All configs
(`experiments/*/config.yaml`), the fine-tuning script, and the model
registry below now reflect the real Workstream 1 → Workstream 2 handoff.
See `documentation/workstreams/` for the two source documents.

## ✅ Workstream 3 (Dataset & Fine-Tuning) — dataset + preprocessing genuinely run

- **`data/raw/finetuning/banking_support_dataset.jsonl`** — 50 self-authored
  banking customer-support instruction/response pairs, evenly split across
  10 categories (savings, overdraft, loans, wires, disputes, general,
  escalation, out-of-scope, combined, brand-voice).
- **`src/prepare_finetune_dataset.py`** — actually executed. Real output:
  0 duplicates removed, 0 leakage found, 35/7/8 train/val/test split
  (seed 42). This is a genuine run, not a description of what the script
  would do.
- **`experiments/finetuning/config.yaml`** — documented, justified LoRA
  hyperparameters (r=16, alpha=32, 3 epochs, lr=2e-4) ready for Qwen3-8B.
- **`experiments/finetuning/evaluate_finetune.py`** — baseline vs.
  fine-tuned comparison script, ready to run once GPU access is available.
- **`documentation/workstreams/Workstream3_Dataset_FineTuning.docx`** and
  **`Workstream3_Tracker.xlsx`** — full write-up + a working Excel tracker
  (real formulas, zero errors, pre-populated with the actual 8 held-out
  test cases) waiting for baseline/fine-tuned results to be pasted in.
- **Still PENDING (needs GPU + Ollama/HF access):** actually running
  `finetune_qlora.py` and `evaluate_finetune.py` — these require real
  hardware this sandbox doesn't have.

## ✅ Workstream 4 (RAG Prototype) — retrieval genuinely built AND evaluated

- **`data/raw/rag_knowledge_base/`** — 5 self-authored banking-policy
  documents (savings, overdraft, loans, wires, disputes), domain-consistent
  with Workstreams 1 and 3.
- **`rag/rag_pipeline_offline.py`** — a second RAG implementation using
  TF-IDF (scikit-learn) instead of sentence-transformers, built specifically
  because this sandbox has no Hugging Face access (confirmed 403) and the
  primary `src/rag_pipeline.py` needs it to download the embedding model.
  This offline version needs no external downloads and **was actually run**.
- **Real, executed retrieval evaluation:** 22 chunks indexed from the 5
  documents, evaluated against a 20-query hand-labeled test set —
  **genuine result: 0.95 hit-rate@k, stable across k=1/2/3, sub-millisecond
  latency**. Full console output saved in `results/logs/`.
- **Genuine finding, not fabricated:** the one "miss" is the deliberately
  out-of-scope query, which still returned a result at a measurably lower
  similarity score (0.267) than every real hit (0.30-0.67) — a real signal
  that a production system needs a similarity threshold to detect
  out-of-scope questions rather than always returning *something*.
- **`RagConsole_WS4.jsx`** — live LLM-only vs. LLM+RAG console using this
  same knowledge base and retrieval approach, completing the flow with real
  model calls (not simulated).
- **Still open:** running the primary `src/rag_pipeline.py` (neural
  embeddings via sentence-transformers) needs a machine with Hugging Face
  access — the TF-IDF results above are a real, defensible baseline in the
  meantime, not a placeholder.

## ✅ Workstream 5 (Evaluation Dashboard & Final Recommendation Matrix) — aggregation genuinely built

- **`evaluation/build_dashboard_tables.py`** — actually executed. Parses the
  real WS4 retrieval log and real WS3 fine-tuning manifest into
  `results/tables/*.csv` and `results/figures/*.png`. Does not invent
  baseline/prompting/fine-tuning/RAG-vs-non-RAG numbers — those stay
  `PENDING` in `results/tables/model_comparison_specs.csv`, same rule as
  everywhere else in this project.
- **Re-derived finding:** the out-of-scope query's similarity score (0.2674)
  actually falls *inside* the real in-scope hit range (0.2651-0.6740), not
  below it — a more precise (and more cautious) result than the rounded
  "0.267 vs 0.30-0.67" claim in the Workstream 4 section above. See
  `documentation/workstreams/Workstream5_Evaluation_Dashboard.md` §3.
- **`dashboards/EvaluationDashboard_WS5.jsx`** — interactive dashboard
  rendering the real WS3/WS4 results, the verified WS2 model specs, and the
  Final Recommendation Matrix, with explicit real-vs-PENDING badges per
  metric.
- **`dashboards/RagConsoleWS4.jsx`** — the Workstream 4 live console, now
  checked into the repo alongside the dashboard.
- **`documentation/final_recommendation_matrix.md`** — filled with every
  cell that's honestly derivable from sourced specs or real retrieval
  results; experimental cells (accuracy/speed/hallucination for actual
  model runs) remain `PENDING`.
- **Still PENDING (needs GPU + Ollama/HF access):** everything downstream of
  Sections 13/14/15/17 — see the table below, unchanged.

## ✅ Workstream 1 & 2 — real sourced content (safe to submit as-is)

- **`documentation/workstreams/Workstream1_LLM_Industry_Research.docx`** —
  the team's completed industry research and model landscape survey.
- **`documentation/workstreams/Workstream2_Model_Selection_Benchmarking.docx`** —
  finalized model selection (built directly from WS1's shortlist),
  independently verified specs/licenses for each model, benchmarking
  methodology, and comparison-table templates ready for real results.
- **`documentation/model_registry.md`** — kept for the original 2024-era
  model set; superseded by the Workstream 2 docx above for this project's
  actual submission. Left in place for reference only.
- **`documentation/industry_analysis.md`** — full 15-field analysis for all
  5 industries (Healthcare, Banking, Education, Customer Support, Real
  Estate), grounded in real regulatory frameworks (HIPAA, PCI-DSS, FERPA,
  Fair Housing Act, GDPR/CCPA). This is domain reasoning/analysis, which is
  legitimate to write in full — it's not standing in for experimental data.
- **All code** in `src/` and `experiments/` — real, runnable, syntax-checked,
  and updated to reference `qwen3:8b`, `gemma3:4b`, `phi4-mini` as the
  Ollama model tags for the primary benchmarking set.

## ⛔ Cannot be done in this sandboxed environment — needs to run on your hardware

This environment has **no access to huggingface.co or Ollama's model
registry, and no GPU** (verified: both return HTTP 403, `nvidia-smi` not
found). That means I cannot download or run Llama/Phi/Qwen here, so none of
the following can be produced honestly right now:

| Section | What's missing | How to get it |
|---|---|---|
| 7 — Baseline Experiments | Real accuracy/latency/hallucination numbers | Run `python src/benchmark.py --config experiments/baseline/config.yaml` on a machine with Ollama installed |
| 9 — Prompt Engineering | Which strategy wins | Same script, once per strategy config |
| 10 — Fine-Tuning/PEFT | Trained adapter + before/after comparison | Dataset and config are ready — run `python experiments/finetuning/evaluate_finetune.py --label baseline ...` then `finetune_qlora.py` then `--label finetuned` on a CUDA GPU (~8-10GB VRAM for Qwen3-8B QLoRA) |
| 12/17 — RAG vs Non-RAG | Retrieval quality, factuality improvement | `src/rag_pipeline.py build` then re-run benchmark with `--rag-index` |
| 19-21 — Results, statistics, figures | Everything downstream of the above | `src/evaluation.py` then `src/visualize.py`; for fine-tuning specifically, paste CSVs into `Workstream3_Tracker.xlsx` |

**I will not fill these with invented numbers.** Section 29 of the master
prompt explicitly forbids this ("Never fabricate experimental results...
Never present estimated values as measured values"), and doing so would
make the whole report worthless if a grader spot-checks any number.

## Fastest path to real numbers

1. Install Ollama on your own laptop or a free Colab GPU runtime.
2. `pip install -r requirements.txt`
3. `ollama pull qwen3:8b && ollama pull gemma3:4b && ollama pull phi4-mini`
4. Add 3-5 real domain documents per industry to `data/raw/` (public sources:
   CDC patient-education pages, FDIC consumer banking guides, university
   syllabi, a company's public return policy, public MLS listing exports —
   pick sources you can legally use and document their license)
5. Expand `data/evaluation/test_cases.csv` from the 3 worked examples to a
   real set (aim for the 8 categories × 5 industries in Section 13 —
   30-50 test cases is a reasonable scope for a course project)
6. Run the quick-start commands in `README.md` in order
7. Come back and I can help you write the Results/Discussion/Statistical
   Analysis sections once you paste in or upload the actual output CSVs —
   at that point I can compute real means/std devs and generate real figures
   from your real data.
