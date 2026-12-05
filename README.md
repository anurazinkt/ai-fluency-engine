# AI answer checker for education (working title)

A service that checks AI-generated answers to school questions before students see them.
Given a question and an AI answer, it says whether the answer is correct, **where** the error is,
**what kind** of error it is, and which trusted source (NCERT textbook) shows the right answer.

Customers: edtech apps, coaching institutes and schools in India that use AI to answer students.

## Why this niche

General AI evaluation for businesses is crowded and well funded (Arize, LangSmith, Braintrust,
Langfuse, W&B Weave, Galileo, Patronus, plus free tools such as DeepEval, Ragas and TruLens).
We do not compete there. We focus on one domain where:

- there is a trusted source to check against (NCERT/CBSE textbooks),
- a wrong answer harms a student, and
- we can label data ourselves and measure accuracy honestly.

## Research question

How accurately can an automatic checker find errors in AI answers to school questions, by error
type and language, and does checking against the textbook beat an AI judge on its own?

## Build stages

| Stage | What you build | You learn |
| --- | --- | --- |
| 1 | Labelled test set: questions + AI answers with marked errors (`data/items.jsonl`) | Data design, careful labelling |
| 2 | Scoring script: precision, recall, error-span match, per error type | Evaluation metrics |
| 3 | Baseline checker: an LLM judge with a fixed prompt | Using model APIs, prompt design |
| 4 | Textbook-grounded checker: search NCERT chapters, then judge with the found passage | Retrieval, embeddings |
| 5 | Compare checkers on the test set; write up results | Experiments, honest reporting |
| 6 | Add one Indian language to the test set and re-run | Multilingual evaluation |
| 7 | Simple API (FastAPI) a business could call; pilot with 1–2 teachers or edtech teams | Web services, customer feedback |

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
