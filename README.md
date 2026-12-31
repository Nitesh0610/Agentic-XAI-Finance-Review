# Agentic AI for Explainable Financial Decision Support: A Review

Open material for the review paper prepared for **CICTN 2027** (3rd International Conference on Computational Intelligence, Communication Technology and Networking, ABES Engineering College, Ghaziabad; IEEE Xplore).

**Authors:** Nitesh Kaushik, Parveen Singla (Amity University Haryana), Pankaj Kr. Varshney (IITM, GGSIPU)
**Status:** prepared for submission (December 2026)

## What is here

| Path | Contents |
|---|---|
| `PROTOCOL.md` | Research questions, search strings, eligibility rules and coding scheme, fixed before screening |
| `data/raw_openalex.jsonl` | Snapshot of the 867 records returned by the search on 4 Dec 2026 |
| `data/screening_log.csv` | Every record with its screening stage and the reason for exclusion |
| `data/manual_screening.csv` | Title/abstract decisions with reasons |
| `data/coded_studies.csv` | The 344 included studies with all codes |
| `results/summary.json` | Every number quoted in the paper |
| `results/tables/` | Architecture × mechanism and domain × architecture tables |
| `results/figures/` | Fig. 1 (selection flow) and Fig. 2 (evidence map), 300 dpi |
| `results/citation_report.txt` | Share of references from the target venue |
| `paper/references_audit.csv` | Every cited reference with DOI, target-venue (CICTN) flag and verification status |
| `scripts/` | The pipeline (search → screen → code → analyse → citation audit → consistency check) |

## Reproduce

```bash
pip install -r requirements.txt
python scripts/run_all.py            # rebuilds everything from the saved search snapshot
python scripts/run_all.py --refresh  # re-runs the OpenAlex search first (counts will change over time)
```

## Key results

| Measure | Value |
|---|---|
| Records identified / screened / included | 867 / 821 / 344 |
| Included studies from 2025–2026 | 95.1% |
| Trading, portfolio or investment as primary domain | 50.9% |
| Retrieval/evidence grounding reported | 30.8% |
| Audit trail or decision log reported | 21.5% |
| Feature attribution (SHAP/LIME etc.) reported | 7.0% |
| Explicit risk control reported | 21.2% |
| Empirical studies mentioning transaction costs | 3.8% |
| Empirical studies combining explanation + audit trail + explicit risk control | 8 (3.8%) |

Codes come from titles and abstracts, so these shares are lower bounds on what the full papers report.

## Citation

```
N. Kaushik, P. Singla, and P. K. Varshney, "Agentic AI for explainable financial decision support: A review,"
submitted to the 3rd Int. Conf. Computational Intelligence, Communication Technology and Networking (CICTN 2027), Ghaziabad, India, 2027.
```

## License
MIT (code). The bibliographic metadata comes from OpenAlex (CC0).
