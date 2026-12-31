"""Step 1 - Identification: run the pre-declared search string on OpenAlex and save raw records.

Search string (OpenAlex filter syntax):
  title.search:  AGENT block
  title.search:  FINANCE block
  title_and_abstract.search: EXPLAINABILITY block
  publication_year: 2020-2026
Output: data/raw_openalex.jsonl  (one record per line)
"""
import json, os, time, urllib.parse, urllib.request

AGENT = '(agentic OR "LLM agent" OR "LLM agents" OR "multi-agent" OR "AI agent" OR "AI agents" OR "language model agents" OR "autonomous agents")'
FIN = '(financial OR finance OR stock OR trading OR portfolio OR credit OR investment OR fintech OR banking)'
XAI = '(explainable OR explainability OR interpretable OR interpretability OR transparency OR transparent OR auditable OR audit OR rationale OR XAI OR trustworthy)'
FILTER = f"title.search:{AGENT},title.search:{FIN},title_and_abstract.search:{XAI},publication_year:2020-2026"
SELECT = "id,doi,display_name,publication_year,type,primary_location,abstract_inverted_index,authorships,cited_by_count"

def main(out="data/raw_openalex.jsonl"):
    os.makedirs(os.path.dirname(out), exist_ok=True)
    n, page = 0, 1
    hdr = {"User-Agent": "Agentic-XAI-Finance-Review"}
    with open(out, "w", encoding="utf-8") as f:
        while True:
            url = ("https://api.openalex.org/works?filter=" + urllib.parse.quote(FILTER)
                   + f"&select={SELECT}&per-page=200&page={page}")
            d = json.load(urllib.request.urlopen(urllib.request.Request(url, headers=hdr), timeout=60))
            if not d["results"]:
                break
            for w in d["results"]:
                f.write(json.dumps(w) + "\n"); n += 1
            page += 1
            time.sleep(0.3)
    print(f"records identified: {n}")

if __name__ == "__main__":
    main()
