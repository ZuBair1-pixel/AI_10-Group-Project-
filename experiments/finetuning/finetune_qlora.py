"""
finetune_qlora.py
==================
Stage C of Section 10: parameter-efficient fine-tuning using QLoRA.

Base model is passed via --base-model (e.g. Qwen/Qwen3-8B or
microsoft/Phi-4-mini-instruct per Workstream 2's model selection —
see documentation/workstreams/Workstream2_Model_Selection_Benchmarking.docx).

This is a REAL, runnable script — not a stub — but requires a CUDA GPU with
enough VRAM for the chosen base model. Document actual hardware used and
training time in documentation/finetuning_log.md — do not estimate these
numbers.

Usage:
    python experiments/finetuning/finetune_qlora.py \
        --base-model Qwen/Qwen3-8B \
        --train-data data/processed/train.jsonl \
        --output-dir models/finetuned/qwen3-8b-domain-lora \
        --epochs 3 --batch-size 4 --lr 2e-4
"""

import argparse
import json
import time

import torch
from datasets import load_dataset
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    BitsAndBytesConfig,
    Trainer,
    TrainingArguments,
    DataCollatorForLanguageModeling,
)


def main(args):
    bnb_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_compute_dtype=torch.bfloat16,
        bnb_4bit_use_double_quant=True,
    )

    tokenizer = AutoTokenizer.from_pretrained(args.base_model)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    model = AutoModelForCausalLM.from_pretrained(
        args.base_model, quantization_config=bnb_config, device_map="auto"
    )
    model = prepare_model_for_kbit_training(model)

    lora_config = LoraConfig(
        r=args.lora_r,
        lora_alpha=args.lora_alpha,
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj"],
        lora_dropout=0.05,
        bias="none",
        task_type="CAUSAL_LM",
    )
    model = get_peft_model(model, lora_config)
    trainable_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
    total_params = sum(p.numel() for p in model.parameters())
    print(f"Trainable params: {trainable_params:,} / {total_params:,} "
          f"({100 * trainable_params / total_params:.3f}%)")

    dataset = load_dataset("json", data_files=args.train_data, split="train")

    def tokenize_fn(example):
        return tokenizer(example["text"], truncation=True, max_length=512, padding="max_length")

    tokenized = dataset.map(tokenize_fn, batched=True, remove_columns=dataset.column_names)

    training_args = TrainingArguments(
        output_dir=args.output_dir,
        num_train_epochs=args.epochs,
        per_device_train_batch_size=args.batch_size,
        learning_rate=args.lr,
        logging_steps=10,
        save_strategy="epoch",
        bf16=True,
        report_to="none",
    )

    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=tokenized,
        data_collator=DataCollatorForLanguageModeling(tokenizer, mlm=False),
    )

    t0 = time.time()
    trainer.train()
    training_time = time.time() - t0

    model.save_pretrained(args.output_dir)
    tokenizer.save_pretrained(args.output_dir)

    log = {
        "base_model": args.base_model,
        "lora_r": args.lora_r,
        "lora_alpha": args.lora_alpha,
        "epochs": args.epochs,
        "batch_size": args.batch_size,
        "learning_rate": args.lr,
        "trainable_params": trainable_params,
        "total_params": total_params,
        "trainable_pct": round(100 * trainable_params / total_params, 4),
        "training_time_seconds": round(training_time, 1),
    }
    with open(f"{args.output_dir}/training_log.json", "w") as f:
        json.dump(log, f, indent=2)
    print(json.dumps(log, indent=2))
    print("\nRecord this log (plus your actual GPU model) in "
          "documentation/finetuning_log.md — do not estimate training time.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-model", required=True)
    parser.add_argument("--train-data", required=True, help="JSONL with a 'text' field")
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--epochs", type=int, default=3)
    parser.add_argument("--batch-size", type=int, default=4)
    parser.add_argument("--lr", type=float, default=2e-4)
    parser.add_argument("--lora-r", type=int, default=16)
    parser.add_argument("--lora-alpha", type=int, default=32)
    args = parser.parse_args()
    main(args)
