# Fine-Tuning Prompt Format (Workstream 3, Step 3)

## Template used for all training examples

```
### Instruction:
{instruction}

### Response:
{output}
```

This is a minimal Alpaca-style instruction format, chosen for three reasons:

1. **Simplicity** — no system prompt or multi-turn structure needed, since
   every example in this dataset is a single-turn Q&A pair.
2. **Compatibility** — this format is what `experiments/finetuning/finetune_qlora.py`
   expects (a flat `"text"` field per training example) and what
   `src/prepare_finetune_dataset.py` already outputs.
3. **Consistency with base model expectations** — Qwen3-8B, Gemma 3, and
   Phi-4-mini were all instruction-tuned on data using clearly delimited
   instruction/response sections, so this format matches what the base
   model has already learned to expect, which helps the LoRA adapter train
   efficiently on a small (50-example) dataset.

## What is NOT included in this format (and why)

- **No system prompt baked into training examples.** The system prompt
  (e.g. "You are a banking support assistant...") should be applied at
  *inference* time, not memorized into the fine-tuned weights — this keeps
  the adapter reusable if the system prompt is later tuned separately.
- **No retrieved-context field populated.** The `input` field exists in the
  raw dataset schema for future RAG-aware fine-tuning (training the model
  to use injected context well) but is empty in this round — this
  experiment isolates behavioral/tone adaptation from retrieval-grounding,
  which is evaluated separately in the RAG workstream.

## Inference-time system prompt (recommended, not trained into the adapter)

```
You are a banking customer support assistant. Answer accurately and
concisely. If a question is outside your scope (investment advice, tax
advice, legal advice), say so and recommend the appropriate professional.
If the customer seems frustrated, acknowledge it before addressing the issue.
```

Use this same system prompt for both the **baseline** (pre-fine-tuning) and
**fine-tuned** evaluation runs, so any measured difference reflects the LoRA
adaptation itself, not a change in system prompting — this is the same
"keep everything else constant" principle used in the RAG vs. non-RAG
experiment (Workstream 4).
