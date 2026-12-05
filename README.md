# AI answer evaluation tool (working title)

A tool that businesses use to check their AI's answers before customers see them. Given a
question, the AI's answer and (optionally) the business's own source documents, it reports
whether the answer is supported, **which claim** is wrong, **what kind** of error it is, and
the passage that contradicts or fails to support it.

## Where it stands in the market

This market is crowded and well funded: Arize, LangSmith, Braintrust, Langfuse, W&B Weave,
Comet Opik, Galileo and Patronus, plus free libraries such as DeepEval, Ragas and TruLens.
Most of them score answers with an AI judge and show dashboards. To be worth using we need
one thing we do measurably better, and we will publish the comparison honestly.

Our bet to test: **claim-level checking with error types and exact error locations**, cheap
enough to run on a laptop GPU, beats a plain AI-judge score at telling businesses what to fix.

## Build stages

| Stage | What you build | You learn |
| --- | --- | --- |
| 1 | Labelled test set across several business domains (support, finance, health info, education): question, source text, AI answer, marked error (`data/items.jsonl`) | Data design, careful labelling |
| 2 | Scoring script: precision, recall, error-span match, per error type | Evaluation metrics |
| 3 | Baseline: one AI-judge prompt that says right or wrong | Model APIs, prompt design |
| 4 | Claim checker: split the answer into claims, check each against the source | Pipelines, retrieval |
| 5 | Run DeepEval and Ragas on the same test set and compare honestly | Benchmarking |
| 6 | Small local model option for the RTX 2060 (6 GB) to cut cost | Running open models, quantisation |
| 7 | Python package + simple API (FastAPI); pilot with 2–3 small businesses | Packaging, customer feedback |

## Layout

```
data/        labelled test set (JSONL) and its schema
src/afe/     the package
tests/       pytest tests
```

## Setup (Windows 11)

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
pytest
```
