# Item format

One item per line in `data/items.jsonl`.

| Field | Type | Meaning |
| --- | --- | --- |
| `id` | string | Unique id, e.g. `phy-001` |
| `domain` | string | `customer_support`, `finance`, `health_info`, `education`, `legal_info`, `general` |
| `source_text` | string or null | The business's source passage the answer should be based on; `null` if the check uses general knowledge |
| `question` | string | The question a person asked the AI |
| `ai_answer` | string | The AI's answer shown to the learner |
| `has_error` | bool | `true` if the answer contains one error |
| `error_type` | string or null | One of `invented_fact`, `fake_citation`, `faulty_reasoning`, `calculation`, `outdated`, `omission`; `null` when `has_error` is false |
| `error_span` | string or null | The exact wrong words inside `ai_answer` |
| `explanation` | string | What is wrong (or why it is right) and how to check |
| `source` | string | Where the correct fact can be verified |
| `reviewed_by` | list of strings | Initials of the two people who checked the item |

Rules: about 60% of items have an error, 40% are fully correct. Each error item has exactly one error.
