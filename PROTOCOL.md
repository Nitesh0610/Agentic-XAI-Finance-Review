# Review protocol

Fixed before screening. The scripts in `scripts/` implement each step exactly as written here.

## Research questions
- **RQ1.** Which application domains and agent architectures dominate research on agentic AI for financial decision support, and how fast is the field growing?
- **RQ2.** Which mechanisms do these systems use to make decisions explainable and auditable, and how often do they bound risk explicitly?
- **RQ3.** How rigorously are explanations, risk and economic outcomes evaluated?

## Source and search (step 1, `01_search_openalex.py`)
- Database: OpenAlex (aggregates Crossref, PubMed, arXiv and institutional repositories). Search run on 4 December 2026.
- Years: 2020–2026.
- Query (OpenAlex filter syntax):
  - `title.search`: `agentic OR "LLM agent" OR "LLM agents" OR "multi-agent" OR "AI agent" OR "AI agents" OR "language model agents" OR "autonomous agents"`
  - `title.search`: `financial OR finance OR stock OR trading OR portfolio OR credit OR investment OR fintech OR banking`
  - `title_and_abstract.search`: `explainable OR explainability OR interpretable OR interpretability OR transparency OR transparent OR auditable OR audit OR rationale OR XAI OR trustworthy`
- The raw snapshot used in the paper is saved in `data/raw_openalex.jsonl` (867 records). Re-running the search returns a different set as OpenAlex grows.

## Eligibility (steps 2–3, `02_screen.py` + `data/manual_screening.csv`)
**Include:** an AI agent (LLM-based, multi-agent, reinforcement-learning or tool-using) that supports a financial decision: trading, portfolio management, investment research or advice, credit, fraud or financial-crime detection, compliance or audit, or financial analysis. The record must have an abstract. Allowed types: journal article, conference paper, book chapter, review, preprint.

**Exclude (rule-based):** duplicates (DOI or normalised title); ineligible record types (theses, datasets, software, reports, etc.); no abstract; no AI component; finance term not used in a financial sense; non-financial trading domains (energy, spectrum, etc.); "credit" used in the RL credit-assignment sense.

**Exclude (title/abstract reading):** non-financial or IT-engineering context; payment or commerce infrastructure for agents; human banking agents; agent-based market simulation without decision support; adoption or perception surveys; legal or economic theory; back-office process automation. Each decision and its reason are stored in `data/manual_screening.csv`.

## Coding (step 4, `03_code_studies.py`)
Coding uses the title and abstract and a fixed keyword dictionary (see the script). Fields:
- contribution type: review/survey, benchmark/evaluation, framework with empirical evaluation, conceptual/governance framework
- primary domain and all domains
- architecture: LLM multi-agent, single LLM agent, RL agent(s), tool-based or unspecified agent
- explanation mechanisms (multi-label): feature attribution, natural-language rationale, retrieval/evidence grounding, debate/critique/consensus, symbolic/rule-based logic, audit trail/decision log
- explicit risk control; human-in-the-loop
- evaluation practices: transaction costs, out-of-sample/backtest, statistical testing, explanation quality, uncertainty/calibration
- India or emerging market mentioned; regulation mentioned

The codes record what abstracts report, so the shares are lower bounds on what the full papers contain.

## Analysis (steps 5–7)
`04_analyse.py` produces `results/summary.json`, the tables and the figures. `05_citation_report.py` computes the share of references from the target venue. `06_verify_numbers.py` recomputes the numbers quoted in the paper.


## Amendment (December 2026)
Coding terms must begin at a word boundary; short or ambiguous terms must match as whole words; known false matches (investigate, cryptography, baseline, deliberately) are excluded.
