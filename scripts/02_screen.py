"""Steps 2-3 - De-duplication and rule-based title/abstract screening.

Inputs : data/raw_openalex.jsonl, data/manual_screening.csv (reviewer decisions on records
         that pass the automatic rules; columns: openalex_id, decision, reason)
Outputs: data/screening_log.csv  (every record with its stage and reason)
         data/included_candidates.csv (records that pass automatic rules; used for manual screening)
"""
import csv, json, re, os

KEEP_TYPES = {"article", "preprint", "conference-paper", "book-chapter", "review"}
AI_TERMS = r"(learning|llm|language model|neural|artificial intelligence|\bai\b|reinforcement|gpt|transformer|intelligent|machine|generative|deep)"
FIN_TERMS = r"(financ|stock|equit|trading|trader|portfolio|credit|loan|invest|fintech|bank|asset|market|fraud|insur|crypto|bitcoin|wealth|accounting|audit|tax|lending|hedge|fund)"
OFF_DOMAIN = r"(electricity|energy trading|power market|microgrid|smart grid|peer-to-peer energy|carbon emission trading|spectrum trading|edge computing|vehicular|supply chain)"

def abstract(inv):
    if not inv: return ""
    pos = sorted((p, w) for w, ps in inv.items() for p in ps)
    return " ".join(w for _, w in pos)

def norm(t): return re.sub(r"[^a-z0-9]", "", (t or "").lower())

def main():
    R = [json.loads(l) for l in open("data/raw_openalex.jsonl", encoding="utf-8")]
    seen_doi, seen_title, log, cand = set(), set(), [], []
    for r in R:
        title = r.get("display_name") or ""; ab = abstract(r.get("abstract_inverted_index"))
        text = (title + " " + ab).lower()
        doi = (r.get("doi") or "").lower(); nt = norm(title)
        venue = ((r.get("primary_location") or {}).get("source") or {}).get("display_name") or ""
        row = dict(openalex_id=r["id"], doi=doi, year=r["publication_year"], type=r["type"], venue=venue, title=title)
        if (doi and doi in seen_doi) or nt in seen_title:
            row.update(stage="duplicate", reason="duplicate DOI or title")
        else:
            seen_doi.add(doi) if doi else None; seen_title.add(nt)
            if r["type"] not in KEEP_TYPES:
                row.update(stage="excluded_screening", reason=f"ineligible record type ({r['type']})")
            elif not ab:
                row.update(stage="excluded_screening", reason="no abstract available for screening")
            elif not re.search(AI_TERMS, text):
                row.update(stage="excluded_screening", reason="no AI/ML component")
            elif not re.search(FIN_TERMS, title.lower()):
                row.update(stage="excluded_screening", reason="finance term not used in a financial sense")
            elif re.search(OFF_DOMAIN, text) and not re.search(r"(stock|portfolio|credit risk|bank)", text):
                row.update(stage="excluded_screening", reason="non-financial trading/market domain")
            elif "credit assignment" in text and not re.search(r"(stock|portfolio|bank|loan|financ)", text):
                row.update(stage="excluded_screening", reason="'credit' used in RL credit-assignment sense")
            else:
                row.update(stage="candidate", reason="passed automatic rules")
                cand.append(dict(row, abstract=ab))
        log.append(row)
    # manual title/abstract decisions
    manual = {}
    if os.path.exists("data/manual_screening.csv"):
        for m in csv.DictReader(open("data/manual_screening.csv", encoding="utf-8")):
            manual[m["openalex_id"]] = m
    for row in log:
        if row["stage"] == "candidate" and row["openalex_id"] in manual:
            m = manual[row["openalex_id"]]
            row["stage"] = "included" if m["decision"] == "include" else "excluded_manual"
            row["reason"] = m["reason"]
    with open("data/screening_log.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(log[0].keys())); w.writeheader(); w.writerows(log)
    with open("data/included_candidates.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(cand[0].keys())); w.writeheader(); w.writerows(cand)
    from collections import Counter
    print(Counter(r["stage"] for r in log))

if __name__ == "__main__":
    main()
