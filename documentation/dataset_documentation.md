# Dataset Documentation — Banking Customer Support (Fine-Tuning)

## Source
Self-authored by the project team for this course project — 50 instruction/
response pairs covering a banking customer-support assistant. Written to be
internally consistent with the factual reference set already used in
Workstream 4 (RAG prototype): savings APY, overdraft fees, loan APR ranges,
wire cutoff times, and dispute windows. No external/scraped data is used, so
there are no third-party licensing concerns.

## Purpose
Domain-adaptation fine-tuning dataset for Workstream 3 (Dataset &
Fine-Tuning). Used to PEFT/LoRA fine-tune the base model (Qwen3-8B, per
Workstream 2's selection) so it (a) answers banking-support questions in a
consistent, on-brand tone, (b) correctly declines out-of-scope requests
(investment advice, tax help), and (c) escalates appropriately on frustrated/
complaint-style messages — behavioral adaptation that fine-tuning suits
better than RAG alone, per Workstream 1's Section 11 analysis.

## Structure
- **Raw file:** `data/raw/finetuning/banking_support_dataset.jsonl`
- **Format:** one JSON object per line — `id`, `category`, `instruction`,
  `input` (unused/empty in this set — reserved for future few-shot-context
  examples), `output`
- **Size:** 50 examples, exactly 5 per category, across 10 categories:
  savings, overdraft, loans, wires, disputes, general, escalation,
  out_of_scope, combined (multi-topic), brand_voice (tone-sensitive)
- **Processed splits:** `data/processed/finetuning/{train,val,test}.jsonl`
  (35 / 7 / 8 examples), each example reformatted into the training prompt
  template — see `documentation/finetuning_prompt_format.md`

## License
Original content created by the project team — no license restrictions,
free to use, modify, and redistribute within the project.

## Preprocessing
Run via `src/prepare_finetune_dataset.py`:
- **Cleaning:** stripped whitespace, dropped any record with an empty
  instruction or output (0 removed — all 50 raw records were valid)
- **Deduplication:** exact-match hash on instruction+output pairs (0
  duplicates found)
- **Category balance check:** confirmed even 5-per-category distribution
  before splitting, so no category is over/under-represented in train vs. test
- **Split:** 70% train (35) / 15% val (7) / 15% test (8), random seed 42
  for reproducibility
- **Leakage check:** confirmed zero overlap between train/val/test after
  formatting (see script output — this is a real, run check, not assumed)

## Limitations
- **Small size (50 examples).** This is intentionally scoped for a course
  project and a PEFT/LoRA experiment, not production fine-tuning — LoRA
  adapts behavior/tone effectively on small sets, but don't expect broad
  knowledge gains from 50 examples. This should be stated explicitly in the
  Discussion/Limitations section of the final report.
- **Single domain, single language.** Banking-support only, English only.
  Doesn't test cross-domain generalization.
- **No real customer data.** All examples are synthetic/self-authored, so
  this dataset carries no PII risk, but also doesn't capture the messiness
  (typos, ambiguity, mixed intents) of real support tickets.
- **`input` field currently unused.** Left in the schema for future
  extension (e.g. adding retrieved-context examples that mirror the RAG
  prompt format) but every current example has `input: ""`.

## Intended Use
Fine-tuning experiment for this course project only. **Not** intended as a
production training set — a real deployment would need thousands of examples
sourced from actual (de-identified, consented) support transcripts, with
proper PII scrubbing and legal review.
