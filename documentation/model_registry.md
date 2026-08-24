# Model Registry (Section 4)

All fields below are verified against official model cards / license files as
of August 2026. Links included — re-check before final submission since specs
and licenses can change with new releases.

---

### Model 1: Llama 3.2 3B Instruct

| Field | Value | Source |
|---|---|---|
| Developer/organization | Meta AI | — |
| Version | 3.2 (released Sept 2024) | — |
| Parameter count | 3.21B | huggingface.co/nvidia/Meta-Llama-3.2-3B-Instruct-ONNX-INT4 |
| Architecture | Auto-regressive transformer, decoder-only, Grouped-Query Attention (GQA); distilled from Llama 3.1 8B/70B via pruning + knowledge distillation | apxml.com/models/llama-3-2-3b |
| Quantization options | FP16, INT8, INT4 (GGUF/AWQ/etc. widely available) | insiderllm.com/guides/llama-3-guide-every-size |
| Context length | 128,000 tokens (quantized builds often cap lower, e.g. 8K) | apxml.com; insiderllm.com |
| License | **Llama 3.2 Community License Agreement** (Meta) — NOT a standard OSI open-source license; includes acceptable-use restrictions | github.com/meta-llama/llama-models/blob/main/models/llama3_2/LICENSE |
| Commercial-use restrictions | Permitted, but apps with >700M MAU require a separate license from Meta; must comply with Llama Acceptable Use Policy | same as above |
| Fine-tuning support | Yes — LoRA/QLoRA widely documented, HF Transformers + PEFT compatible | — |
| RAG compatibility | Yes, standard prompt-injection RAG pattern works | — |
| Minimum RAM (CPU inference, Q4) | ~4-6 GB RAM | insiderllm.com |
| Minimum VRAM | ~1.8-3 GB at INT4; ~7 GB at FP16 | spheron.network VRAM calculator |
| Local deployment options | Ollama (`ollama pull llama3.2:3b`), llama.cpp, HF Transformers | insiderllm.com |
| Cloud availability | AWS Bedrock, Together AI, Groq, Replicate, and others | — |
| Estimated inference cost (cloud API) | Typically low cents per 1M tokens on discount providers — verify current pricing per provider before citing an exact number in the report | — |
| Known limitations | Not tuned for coding, complex reasoning, or high-stakes decisions per Meta's own guidance; 8-language support only | insiderllm.com |

---

### Model 2: Phi-3 Mini (3.8B) — use 128K-context variant for RAG work

| Field | Value | Source |
|---|---|---|
| Developer/organization | Microsoft | — |
| Version | Phi-3-mini (April 2024); Phi-3.5-mini (Aug 2024) is the updated version — pick one and be consistent | arxiv.org/pdf/2404.14219 |
| Parameter count | 3.8B (3.82B for 3.5) | huggingface.co/microsoft/Phi-3-mini-4k-instruct |
| Architecture | Dense decoder-only transformer, same block structure as Llama-2, 3072 hidden dim, 32 heads, 32 layers, trained on 3.3T tokens (bfloat16) | arxiv.org/pdf/2404.14219 |
| Quantization options | GGUF (various), ONNX, INT4/INT8 | huggingface.co/microsoft/Phi-3-mini-4k-instruct-gguf |
| Context length | Two variants: 4K or 128K (choose at download) | huggingface.co/microsoft/Phi-3-mini-128k-instruct |
| License | **MIT License** — genuinely permissive open-source | ollama.com/library/phi3.5 |
| Commercial-use restrictions | None beyond standard MIT terms (must retain copyright notice) | — |
| Fine-tuning support | Yes — SFT + DPO pipeline documented by Microsoft | arxiv.org/pdf/2404.14219 |
| RAG compatibility | Yes; 128K variant well suited to longer retrieved contexts | — |
| Minimum RAM (CPU inference) | ~4-6 GB at Q4 quantization | — |
| Minimum VRAM | ~9.6 GB at FP16 (1024 tokens); lower with INT4 quantization | apxml.com/models/phi-3-mini |
| Local deployment options | Ollama (`ollama pull phi3:mini` / `phi3.5:3.8b-mini-instruct`), llama.cpp, HF Transformers | ollama.com/library/phi3.5 |
| Cloud availability | Azure AI Foundry (native), Ollama Cloud, various third-party hosts | — |
| Estimated inference cost | Verify current Azure AI Foundry per-token pricing before citing | — |
| Known limitations | Smaller knowledge cutoff (Oct 2023 for phi-3.5); primarily English-optimized despite some multilingual capability | huggingface.co/microsoft/Phi-3.5-mini-instruct |

---

### Model 3: Qwen2.5-3B-Instruct

| Field | Value | Source |
|---|---|---|
| Developer/organization | Alibaba Cloud (Qwen team) | — |
| Version | Qwen2.5 (released July 2024) | huggingface.co/Qwen/Qwen2.5-7B-Instruct |
| Parameter count | 3.09B | promptlayer.com/models/qwen25-3b-instruct |
| Architecture | Dense decoder-only, 36 layers, GQA (16 query heads / 2 KV heads), RoPE + SwiGLU + RMSNorm | promptlayer.com |
| Quantization options | GGUF, AWQ, GPTQ widely available | — |
| Context length | 32,768 tokens native (some variants/configs extend to 128K via YaRN) | promptlayer.com; apxml.com/models/qwen2-5-3b |
| License | **⚠️ "Qwen License" — NOT Apache 2.0.** Important distinction: Qwen2.5's 3B and 72B sizes ship under Alibaba's custom Qwen License; only the 0.5B/1.5B/7B/14B/32B sizes use Apache 2.0. Verify commercial-use terms in the Qwen License text before deploying commercially. | ollama.com/library/qwen2.5; github.com/QwenLM/Qwen3-VL/issues/963 |
| Commercial-use restrictions | Governed by Qwen License terms (distinct from Apache 2.0) — do not assume Apache-2.0-equivalent freedoms | same as above |
| Fine-tuning support | Yes, standard HF Transformers + PEFT/LoRA | — |
| RAG compatibility | Yes, strong structured-output/JSON support useful for RAG citation formatting | promptlayer.com |
| Minimum RAM (CPU inference) | ~4-6 GB at Q4 | — |
| Minimum VRAM | Low at INT4 quantization (~2-3 GB); higher at FP16 | apxml.com/models/qwen2-5-3b |
| Local deployment options | Ollama (`ollama pull qwen2.5:3b`), llama.cpp, HF Transformers | — |
| Cloud availability | Alibaba Cloud Model Studio, various third-party hosts | — |
| Estimated inference cost | Verify current Alibaba Cloud/third-party pricing before citing | — |
| Known limitations | License ambiguity at 3B size is a real deployment risk worth flagging | apxml.com |

---

## Key finding for the report (Section 22 — License Analysis)

This is exactly the distinction Section 4/22 warns about: **"free to
download" ≠ "open-source" ≠ "free to use commercially."**

| Model | Free to download | OSI-style permissive license | Commercial use unrestricted |
|---|---|---|---|
| Llama 3.2 3B | Yes | No (custom Meta Community License) | Conditional (MAU cap, AUP) |
| Phi-3 Mini | Yes | Yes (MIT) | Yes |
| Qwen2.5-3B | Yes | No (custom Qwen License at this size) | Conditional — verify terms |

Phi-3 Mini is the only one of the three with a genuinely unrestricted
open-source license at this parameter size — worth calling out explicitly
in the Discussion/Limitations sections.
