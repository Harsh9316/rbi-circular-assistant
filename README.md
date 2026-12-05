# RBI Circular Assistant

RAG plus a tool-using agent over RBI lending directions, with citations, evals and failure tests.
Not legal or compliance advice.

## What is built
- **Ingestion:** PDF/txt -> numbered-paragraph chunks labelled `para N`, each prefixed with its chapter and
  sub-heading -> embeddings -> vector store (ChromaDB with its default local embedding model; an in-memory
  store for tests).
- **Agent loop** (hand-written, no framework): tool use, hard step limit, token budget, argument validation,
  tool errors returned to the model instead of crashing, JSONL logging of every event.
- **Tools:** `search_circulars`, `get_circular_section`, and `check_loan_case`, a deterministic rule check
  where every limit cites the document and paragraph it came from.
- **UI:** Streamlit chat with citations and a view of the agent's steps.

## Corpus (download into `data/circulars/`; see the README there. PDFs are not committed)
| File | Document |
|---|---|
| `hfc_directions_2025.pdf` | Housing Finance Companies Directions, 2025 (updated as on Oct 1, 2026) |
| `nbfc_credit_facilities_2025.pdf` | NBFC Credit Facilities Directions, 2025 |
| `digital_lending_2025.pdf` | Digital Lending Directions, 2025 |
| `nbfc_registration_scale_based_2025.pdf` | NBFC Registration, Exemptions and Scale Based Regulation, 2025 |

580 chunks in total. Check rbi.org.in for the current version of each before relying on any figure.
`data/sample/` holds synthetic fixtures used only by the tests, not real RBI text.

## Status
- [x] Scaffold, agent loop and offline tests (31 passing)
- [x] Real circulars ingested; section labels are `para N` with chapter and heading context
- [x] Retrieval eval: 26 questions in `evals/questions.json` (see results below)
- [x] Rules in `rbi_assistant/rules.py` rebuilt from the real paragraphs, with source citations and
      tests that fail if a cited paragraph stops containing the figures used
- [x] Streamlit app starts and loads
- [x] Open-model client (any OpenAI-compatible API, e.g. Groq free tier) added; offline-tested adapter
- [ ] **Not done: live runs against any model.** No end-to-end answer has been generated yet, so answer
      quality, citation accuracy and the live failure tests below are untested.
- [ ] Live failure tests (prompt injection, malformed model output, runaway loop) and a write-up of
      what actually broke and how it was fixed. Write that only after it has happened.
- [ ] Answer-quality eval (are the cited paragraphs correct and the claims supported by them?)

## Retrieval results (local embeddings only, no LLM)
| Measure | Score |
|---|---|
| hit@4 | 0.92 (24 of 26) |
| hit@1 | 0.62 |
| MRR | 0.74 |

Caveats:
- I wrote the questions after reading the paragraphs, so the score is probably optimistic. Add questions
  phrased the way a real user would ask.
- A few expected answers are debatable (more than one paragraph can answer the same question). The eval
  accepts several acceptable paragraphs where the rule is repeated across documents.
- Known weaknesses: neighbouring paragraphs outrank the right one (e.g. gold-loan LTV table vs the next
  paragraph), and the large preamble chunk of the Digital Lending directions shows up for unrelated queries.
- Many HFC paragraphs are only cross-references ("HFCs shall comply with paragraph 104 of the Credit
  Facilities Directions"); the agent does not follow these yet.

## Rules (`check_loan_case`)
| Product | Rule | Source |
|---|---|---|
| Individual housing loan (HFC) | Max LTV 90% to Rs 30 lakh, 80% to Rs 75 lakh, 75% above | HFC para 58 |
| Gold consumption loan | Max LTV 85% to Rs 2.5 lakh, 80% to Rs 5 lakh, 75% above | Credit Facilities para 43 |
| Microfinance loan | Repayments at most 50% of monthly household income | Credit Facilities para 55 |
| Loan against listed shares | LTV 50%, only for NBFCs with assets of Rs 100 crore or more | Credit Facilities para 106 |
| IPO financing | Rs 1 crore per borrower | Credit Facilities para 104 |

Each rule applies only to its own product. The tool checks only these rules, not full eligibility.
Read the cited paragraphs yourself before relying on any number.

## Run
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
# Default provider is Claude (needs ANTHROPIC_API_KEY). To use an open model through an OpenAI-compatible API:
export RBI_PROVIDER=openai_compat GROQ_API_KEY=...   # RBI_BASE_URL / RBI_MODEL / RBI_API_KEY_ENV override defaults
python -m rbi_assistant.ingest data/circulars     # first run downloads a ~80 MB embedding model
streamlit run app.py
pytest -q
python -m evals.retrieval_eval evals/questions.json 4
python -m scripts.live_check 8                  # live questions + injection check -> live_check_report.md
```

## Failure modes covered by offline tests
Infinite tool loop, token budget, malformed / unknown / wrongly typed tool arguments, tool crash or
timeout, empty retrieval, prompt-injection text arriving only as tool output (the test proves the text
arrives as data; whether the model obeys it is a live test and is not done yet).
