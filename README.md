# High Court citation checker (working title)

A free tool that checks every Indian High Court case cited in an AI-written legal draft and
flags citations that do not exist, point to the wrong court or year, or name the wrong parties.

## Why

Indian courts keep receiving AI-invented judgments. The Supreme Court and the Madhya Pradesh
and Bombay High Courts have criticised or fined parties for fake citations. Existing checkers
either cover only the Supreme Court (the open-source project Ruchi) or are paid (Manupatra's
Citation Verifier). Most AI-cited cases in day-to-day practice are High Court cases.

## How people will use it (hook-style)

It plugs into the tools lawyers already use, without changing the AI:

| Plug-in point | When it runs | What it does |
| --- | --- | --- |
| Browser extension on ChatGPT, Claude, Gemini | After the AI shows an answer | Highlights each cited case: found, not found, or mismatch |
| Paste-a-draft web page | When a lawyer pastes a draft | Lists every citation with a verdict and a link to the real judgment |
| Python API / HTTP endpoint | Called by other legal AI apps before replying | Returns per-citation verdicts as JSON |

Modes: `off`, `lite` (does the case exist?), `full` (also checks party names, court, bench,
year and, later, whether the quoted paragraph is really in the judgment).

## First data source

[Indian High Court Judgments](https://registry.opendata.aws/indian-high-court-judgments/) on AWS
Open Data: about 17.8 million judgments from 25 High Courts, CC-BY-4.0, free to download with
`--no-sign-request`. Its metadata (Parquet) has the case title (for example
`WP/28/2024 of A Vs B`), judge, decision date and CNR number. One year of one court is about
45 MB.

Attribution: data from the Indian High Court Judgments dataset (CC-BY-4.0).

## Build stages

| Stage | What you build | You learn |
| --- | --- | --- |
| 1 | Download one court and a few years of metadata; explore it in a notebook | Parquet, pandas, data cleaning |
| 2 | Citation finder: pull case citations out of a draft (regex first) | Regular expressions, parsing |
| 3 | Lookup: match a citation to the metadata (case number, year, party names) | Search, fuzzy matching, SQLite |
| 4 | Test set: 100 real citations + 100 fake ones; measure precision and recall | Evaluation |
| 5 | HTTP API (FastAPI) and paste-a-draft page | Web basics |
| 6 | Browser extension that checks AI answers on ChatGPT and Claude | JavaScript, extensions |
| 7 | Add more High Courts; then paragraph checks using the judgment PDFs | Scaling, PDF text extraction |
| 8 | Pilot with 3–5 lawyers or law students; publish results | User research, honest reporting |

## Setup (Windows 11)

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
pytest
```
