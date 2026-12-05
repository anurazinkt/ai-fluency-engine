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

## How businesses use it: a drop-in hook layer

Like a Claude Code plugin with hooks, the checker never changes the business's AI model. It
plugs in at set moments and adds checks:

| Hook | When it runs | What it does |
| --- | --- | --- |
| `on_start` | App or session starts | Loads mode and settings; loads the business's source documents |
| `before_reply` | AI has written an answer, before the user sees it | Checks each claim; in `block` setting, stops or flags a bad answer |
| `after_reply` | After the answer is sent | Scores it in the background and logs it, adding no delay |
| `on_tool_call` | An AI agent calls a tool or sub-agent | Checks the result the agent got back before it acts on it |

**Modes:** `off` (does nothing), `lite` (fast check of key facts only), `full` (every claim
against the sources). The default mode is read in this order:

1. The `AFE_MODE` environment variable
2. A config file `afe.config.json`, field `defaultMode`
3. Otherwise `lite`

A business can switch modes per request, for example `full` for medical answers and `lite`
for small talk.

**Ways to plug in (first versions):**

1. A Python wrapper around the OpenAI and Anthropic client libraries: one extra line of code.
2. A callback for LangChain/LangGraph agents.
3. Hooks for Claude Code and the Claude Agent SDK, built the same way as plugins like ponytail.

Honest note: guardrail layers already exist (Guardrails AI, NVIDIA NeMo Guardrails, W&B Weave
scorers). Our difference has to be the claim-level error report, not the hook idea itself.

## Build stages

| Stage | What you build | You learn |
| --- | --- | --- |
| 1 | Labelled test set across several business domains (support, finance, health info, education): question, source text, AI answer, marked error (`data/items.jsonl`) | Data design, careful labelling |
| 2 | Scoring script: precision, recall, error-span match, per error type | Evaluation metrics |
| 3 | Baseline: one AI-judge prompt that says right or wrong | Model APIs, prompt design |
| 4 | Claim checker: split the answer into claims, check each against the source | Pipelines, retrieval |
| 5 | Run DeepEval and Ragas on the same test set and compare honestly | Benchmarking |
| 6 | Small local model option for the RTX 2060 (6 GB) to cut cost | Running open models, quantisation |
| 7 | Hook layer: modes, config, `before_reply` / `after_reply` / `on_tool_call`, Python wrapper | Software design, packaging |
| 8 | LangChain callback and a Claude Code plugin; pilot with 2–3 small businesses | Integrations, customer feedback |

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
