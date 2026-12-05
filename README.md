# High Court Citation Checker

Catches invented Indian High Court case citations in AI-written legal drafts.

Paste a draft, or click a button inside ChatGPT, Claude or Gemini. Every High Court case
cited is checked against official court records, and each citation gets a verdict:

| Verdict | Meaning |
| --- | --- |
| **Verified** | The case exists and the party names match |
| **Case number found** | The case number exists; no party names were given to compare |
| **Party names do not match** | The number exists, but for different parties: likely a wrong or invented citation |
| **Not found** | No such case in the records: likely invented |
| **Check by hand** | Outside what the records cover |

![The web page checking a draft](docs/web-page.png)

## Why this exists

Indian courts keep receiving judgments that never existed, made up by AI tools. The Supreme
Court and the Bombay and Madhya Pradesh High Courts have criticised or fined parties for fake
citations. Existing checkers either cover only the Supreme Court or are paid. Most cases cited
in day-to-day practice are High Court cases.

## How well it works

On a test set built from the court records (500 real citations, 500 invented case numbers and
497 real numbers paired with the wrong parties, written in four citation styles):

| | Result |
| --- | --- |
| Invented or wrong citations caught | **96.7%** |
| Real citations wrongly flagged | **0.0%** |

Run it yourself with `python scripts/evaluate.py`. These numbers come from generated
sentences, so real AI drafts with unusual citation styles will do worse. A test on real
AI-written drafts is the next step.

## What it covers today

- **Court:** Bombay High Court, including its benches at Mumbai, Nagpur, Aurangabad, Goa and Kolhapur.
- **Years:** cases with an order or judgment decided from 2018 to 2025 (about 1.2 million orders, 567,000 cases).
- **Citation styles:** case numbers such as `Writ Petition No. 7550 of 2024`, `W.P. No. 7550/2024`,
  `WP/7550/2024` or `Cri. Bail Application No. 12 of 2023`, with or without party names.
  In full mode, party-name citations such as `A v. B (2024) Bom HC` are also searched.
- **Not yet:** law-report citations (`2019 SCC OnLine Bom 1234`, `AIR 2015 Bom 45`), other High
  Courts, and checking that a quoted paragraph is really in the judgment.

Any High Court in the dataset can be added with one command (see below); only the case-type
names are tuned for Bombay so far.

## Quick start

You need Python 3.10 or newer. On Windows, use PowerShell.

```bash
git clone https://github.com/anurazinkt/ai-fluency-engine.git
cd ai-fluency-engine
python -m venv .venv
.venv\Scripts\activate          # Windows. On macOS/Linux: source .venv/bin/activate
pip install -e .
```

Build the index. This downloads about 310 MB of public court records and takes a few minutes.
No account is needed.

```bash
hccheck build --court 27_1 --years 2018-2025
```

Check a file:

```bash
hccheck check examples/draft.txt
```

```
[OK  ] Writ Petition No. 2874 of 2024
        Case found and the party names match.
[FAKE?] W.P. No. 99999 of 2024
        No order in this case was found in Bombay High Court decisions from 2018 to 2025. Possibly invented.
[WARN] Writ Petition No. 2874 of 2024
        4 cases have this number (in different benches), but none is between the cited parties.
```

Start the web page and API, then open http://127.0.0.1:8000:

```bash
hccheck serve
```

## Plug-ins

The checker plugs into the tools people already use, without changing the AI:

| Plug-in | How |
| --- | --- |
| Browser extension | A "Check citations" button on ChatGPT, Claude and Gemini, and a right-click "Check High Court citations" on any selected text |
| Web page | Paste a draft at `/` |
| HTTP API | `POST /v1/check` with `{"text": "...", "mode": "lite"}`; other legal AI apps can call it before showing an answer |
| Command line | `hccheck check draft.txt --json` |

### Install the browser extension (Chrome or Edge)

1. Start the checker: `hccheck serve`
2. Open `chrome://extensions` and turn on **Developer mode**
3. Click **Load unpacked** and choose the `extension` folder
4. Open ChatGPT, Claude or Gemini and click **Check citations** (bottom right)

To use a hosted checker instead of your own computer, open the extension's popup and enter its address.

### Modes

| Mode | What it checks |
| --- | --- |
| `off` | Nothing |
| `lite` | Case-number citations (default) |
| `full` | Also citations given only by party names |

The default comes from the `HCCHECK_MODE` environment variable, then `defaultMode` in a
`hccheck.config.json` file in the current folder, then `lite`. Each request can override it.

### API example

```bash
curl -X POST http://127.0.0.1:8000/v1/check -H "Content-Type: application/json" \
  -d '{"text": "Reliance is placed on W.P. No. 99999 of 2024.", "mode": "lite"}'
```

## How it works

1. **Find:** regular expressions find case citations in the text (`src/hccheck/extract.py`).
2. **Split:** each citation becomes a case type, number and year, plus nearby party names.
3. **Look up:** the case is searched in a local SQLite index of court records (`src/hccheck/index.py`).
4. **Compare:** party names are compared word by word, ignoring words such as "State" or
   "Others" and allowing shortened names (`src/hccheck/names.py`). The same number can belong to
   different cases in different benches, so every match is compared.
5. **Verdict:** see the table at the top (`src/hccheck/checker.py`).

## Adding another High Court

```bash
hccheck build --court 7_26 --years 2018-2025
```

Court codes are listed in the dataset's
[repository](https://github.com/vanga/indian-high-court-judgments). Case-type names such as
"Writ Petition" map to the court's own codes in `src/hccheck/extract.py`; other courts may use
different codes.

## Development

```bash
pip install -e ".[dev]"
pytest
```

## Limits

- A "not found" verdict means the case is not in the records this tool covers. Cases decided
  before 2018, still pending, or missing from the dataset will also show as not found. Always
  confirm on the court's own website before relying on a result.
- This is not legal advice.

## Data and licence

Court records: [Indian High Court Judgments](https://registry.opendata.aws/indian-high-court-judgments/)
on the AWS Open Data Registry, licensed CC-BY-4.0. The data is downloaded when you run
`hccheck build` and is not stored in this repository.

Code: MIT licence, see [LICENSE](LICENSE).
