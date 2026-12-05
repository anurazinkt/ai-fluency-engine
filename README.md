# AI Fluency Engine (research prototype)

An adaptive trainer that helps people get better at **spotting errors in AI-generated answers**,
and an experiment that tests whether adaptive practice works better than fixed practice,
including on subjects the learner never practised.

This is a research project, not a product. See the discovery report for why this narrow
direction was chosen.

## Research question

Does practice that adapts to a learner's weakest error types improve their ability to detect
errors in AI output more than the same amount of fixed-order practice, and does the gain
transfer to unpractised subjects?

## Build stages

| Stage | What you build | You learn |
| --- | --- | --- |
| 1 | Item bank format + 30 hand-written items (`data/items.jsonl`) | Data design, JSON, validation |
| 2 | Bayesian Knowledge Tracing from scratch (`src/afe/bkt.py`) | Probability, student models |
| 3 | Item selector: adaptive vs fixed (`src/afe/selector.py`) | Algorithms, experimental control |
| 4 | Command-line trainer that runs a session and logs answers | Python program structure |
| 5 | Scoring: d-prime, over/under-reliance, calibration | Signal detection theory, statistics |
| 6 | Simulated learners to test the selector before real people | Simulation, testing |
| 7 | Simple web interface (FastAPI + plain HTML) | Web basics, only once 1–6 work |

## Layout

```
data/        item bank (JSONL) and its schema
notebooks/   learning notebooks (BKT by hand, analysis)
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
