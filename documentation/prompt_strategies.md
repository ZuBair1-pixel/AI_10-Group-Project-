# Prompt Engineering Strategies (Section 9)

Document exact prompt wording for reproducibility. `{query}` is replaced with
each test case's `user_query`.

## 1. Basic instruction
```
{query}
```

## 2. Structured instruction
```
Task: Answer the following question clearly and concisely.
Question: {query}
Answer:
```

## 3. Role/context prompting
```
You are a knowledgeable [INDUSTRY] assistant helping a [TARGET USER].
Answer accurately and flag any uncertainty.

Question: {query}
```

## 4. Few-shot prompting
```
Here are examples of good answers in this domain:

Q: [example question 1]
A: [example answer 1]

Q: [example question 2]
A: [example answer 2]

Now answer:
Q: {query}
A:
```
*(Fill in 2-3 real examples per industry — must be drawn from training/dev
data, never from the evaluation test set, to avoid contaminating the test.)*

## 5. Domain-specific prompting
```
You are answering a question in the [INDUSTRY] domain. Use correct
terminology for this field and mention any relevant regulations or
standards where applicable.

Question: {query}
```

## 6. Constraint-based prompting
```
Answer the following question in under 100 words. If you are not certain
of the answer, explicitly say so rather than guessing.

Question: {query}
```

---

## How to run this experiment

1. For each strategy, generate a version of `test_cases.csv` with `user_query`
   wrapped in that strategy's template (keep everything else identical).
2. Run `python src/benchmark.py --config experiments/prompting/config.yaml`
   once per strategy (point `test_cases_csv` at the wrapped version).
3. Score each run with `evaluation.py` and compare accuracy/relevance/
   hallucination/consistency across strategies in `results/tables/`.
