# Final Recommendation Matrix (Section 21/27)

**Status: partially complete.** Per `documentation/STATUS.md`, this sandbox
has no GPU/Ollama/Hugging Face access, so no model has actually been run
end-to-end. Cells below are filled only where they trace to either (a) a
real, executed result in `results/tables/` or `results/logs/`, or (b) a
verified/sourced spec from `documentation/workstreams/Workstream2_Model_
Selection_Benchmarking.docx` (Section 8 sources). Anything that would
require the pending baseline/prompting/fine-tuning/RAG-vs-non-RAG runs is
marked **PENDING** rather than estimated — see Section 29 quality rule and
`src/evaluation.py`, which enforces the same rule in code.

Primary model set under consideration: **Qwen3-8B, Gemma 3 4B, Phi-4-mini**
(hardware-matched trio, Workstream 2 §2), with **Mistral Small 3.1 (24B)**
as a heavier reserved comparison model.

| Use case | Recommended model (current evidence) | Why (evidence) | Hardware req. | Accuracy | Speed | Hallucination | Cost | License | Privacy | Key limitation |
|---|---|---|---|---|---|---|---|---|---|---|
| 1. Low-resource computers | Gemma 3 4B | Lowest VRAM footprint of the three primary models (~2.2GB Q4 vs 4-6GB for the others) — the only one comfortably fits low-end consumer/edge hardware. | ~2.2GB VRAM (Q4), CPU-only feasible | PENDING | PENDING | PENDING | $0 self-hosted | Gemma license (custom, commercial use permitted — review terms) | Local — no data leaves device | License is not OSI-approved; must be reviewed before large-scale commercial use |
| 2. Local deployment | Qwen3-8B (general) / Gemma 3 4B (constrained) | Both run fully offline via Ollama/llama.cpp; Qwen3-8B trades ~3GB more VRAM for larger context (131K) and Apache 2.0 licensing clarity. | 5-6GB (Qwen3-8B) or 2.2GB (Gemma 3 4B) VRAM at Q4 | PENDING | PENDING | PENDING | $0 self-hosted (hardware/electricity only) | Apache 2.0 (Qwen3) or Gemma license | Local — full data control | No measured local throughput yet; pick based on available VRAM |
| 3. Customer support | Not yet determinable | This use case needs the actual baseline benchmark (accuracy/hallucination on the banking test set) to separate the three models — spec sheets alone don't predict support-quality performance. | 2.2-6GB VRAM depending on model | PENDING | PENDING | PENDING | $0 self-hosted | Varies by model | Local — sensitive customer data stays on-prem | **Blocked on `experiments/baseline/config.yaml` run** |
| 4. RAG | TF-IDF retrieval (Workstream 4), generation model TBD | Real, executed result: 0.95 hit-rate@k (k=1-3) on a 20-query banking test set, sub-millisecond retrieval latency (`results/tables/retrieval_eval_summary.csv`). The one miss is the deliberate out-of-scope query — its similarity score (0.267) sits inside, not below, the range of real in-scope hits (0.265-0.674), a weaker separation than a fixed similarity threshold alone can rely on. | Retrieval itself is CPU-only, negligible; the generation model still needs the VRAM figures above | Retrieval: 0.95 hit-rate@k (real) / Generation: PENDING | Retrieval: <1ms avg (real) / Generation: PENDING | PENDING (generation) | $0 (local TF-IDF + self-hosted generation) | Depends on chosen generation model | Local if paired with a local model | Similarity gap between in-scope and out-of-scope queries is real but narrow — needs a tuned threshold, not a fixed cutoff |
| 5. Industry-specific apps | Not yet determinable | Industry framing (HIPAA/PCI-DSS/FERPA/Fair Housing/GDPR) is documented in `industry_analysis.md`, but which model best fits which regulatory constraint needs the accuracy/hallucination data. | Varies by model | PENDING | PENDING | PENDING | $0 self-hosted | Varies by model | Local deployment satisfies most reviewed regulatory frameworks | **Blocked on baseline run** |
| 6. Mobile applications | Gemma 3 4B (tentative) | Smallest VRAM footprint and Google's edge-oriented positioning make it the most plausible fit, but this is a spec-sheet inference, not a measured on-device result. | ~2.2GB VRAM (Q4) | PENDING | PENDING | PENDING | $0 self-hosted | Gemma license (review terms) | Local — best privacy profile for mobile | No on-device benchmark run; treat as a hypothesis to test |
| 7. Website chatbots | Not yet determinable | Needs both the baseline accuracy numbers and a real cost comparison (local hosting vs. cloud API) that hasn't been run. | Varies by model | PENDING | PENDING | PENDING | $0 self-hosted (excl. hardware) vs. cloud API TBD | Varies by model | Depends on deployment (local vs. cloud) | **Blocked on baseline run + cost analysis (Section 23)** |
| 8. Research/experimentation | Qwen3-8B | Largest context window (131K), Apache 2.0 (fully permissive, no MAU/AUP caveats), broadest documented fine-tuning support (SFT/DPO/GRPO) — best fit for iterative research use even before benchmark numbers exist. | 5-6GB VRAM (Q4) | PENDING | PENDING | PENDING | $0 self-hosted | Apache 2.0 | Local | Dense 8B, not the MoE flagship — expect solid, not frontier-level, reasoning |

## What would unblock the remaining rows

Rows 3, 5, 7 (and the Accuracy/Speed/Hallucination columns everywhere) need:

```
python src/benchmark.py --config experiments/baseline/config.yaml   # Section 13
python src/benchmark.py --config experiments/prompting/config.yaml  # Section 14
python experiments/finetuning/evaluate_finetune.py ...              # Section 15
python src/rag_pipeline.py build && python src/benchmark.py --rag-index ...  # Section 17
python src/evaluation.py aggregate ...                              # scores everything above
```

on a machine with Ollama + the four pulled models (`qwen3:8b`, `gemma3:4b`,
`phi4-mini`, `mistral-small3.1:24b` for the comparison-only row) and,
ideally, a CUDA GPU with 6-16GB VRAM depending on the model. See
`documentation/STATUS.md` for the full unblock checklist.

For each row above, do not take the "recommended model" column at face
value alone — the Why/evidence column states plainly which claims are
measured and which are sourced-but-unmeasured, per the project's
no-fabrication rule.
