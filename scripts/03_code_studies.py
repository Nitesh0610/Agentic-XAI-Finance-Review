"""Step 4 - Structured coding of included studies (title + abstract).

Each included record is coded with a pre-declared keyword dictionary. Coding reflects what
the title/abstract reports; absence in the abstract does not prove absence in the full text.
Output: data/coded_studies.csv
"""
import csv, json, re

def abstract(inv):
    if not inv: return ""
    return " ".join(w for _, w in sorted((p, w) for w, ps in inv.items() for p in ps))

# Every term must start at a word boundary. Short or ambiguous terms must also end at one.
WHOLE = ["shap","lime","shapley","alpha","etfs?","defi","options","rag","sec","rbi","sebi","bse","nse","nist","dora","mifid","var","auc","f1","gpt","llms?","india","indian","nifty","sensex","fees?"]
def bounded(p):
    if p == "": return p
    for w in ["shap","lime\\b","shapley","alpha","etf","defi","options","\\brag\\b","\\bsec\\b","rbi","sebi","\\bbse\\b","\\bnse\\b","nist","\\bdora\\b","mifid","\\bvar\\b","auc","f1","gpt","llm","india","nifty","sensex","fees"]:
        core = w.replace("\\b", "")
        tail = "(?:-[0-9a-z]+)?" if core == "gpt" else ("s?" if core in ("llm","etf") else ("n?" if core == "india" else ""))
        p = re.sub(r"(?<=[(|])" + re.escape(w) + r"(?=[|)])", lambda m: core + tail + "\\b", p)
    p = p.replace("|invest|", "|invest(?!igat)|").replace("|equit|", "|equit(?:y|ies)\\b|")
    for a, b in (("|crypto|", "|crypto(?!graph)|"), ("|basel|", "|basel\\b|"), ("ai act|", "ai act\\b|"),
                 ("|decision log|", "|decision logs?\\b|"), ("|deliberat|", "|deliberat(?!e\\b|ely)|")):
        p = p.replace(a, b)
    if p.startswith("(") and p.endswith(")"):
        return r"(?<![a-z0-9])(?:" + p[1:-1].replace("|%", "") + ")" + ("|%" if "|%" in p else "")
    return p

def has(p, t): return bool(re.search(bounded(p), t))

CONTRIB = [  # first match wins
    ("review/survey", r"\b(review|survey|systematization|scoping|overview|literature)\b"),
    ("benchmark/evaluation", r"(benchmark|\bbench\b|stress test|evaluating|evaluation framework|auditing llm|measurement boundaries)"),
]
EMPIRICAL = r"(accuracy|sharpe|annuali[sz]ed return|cumulative return|f1|auc|precision|recall|outperform|backtest|experiment|dataset|evaluated on|case study|empirical|improv\w* by|%)"
DOMAIN = [  # multi-label; primary = first match
    ("trading/portfolio/investment", r"(trading|trader|portfolio|stock|equit|alpha|asset allocation|crypto|bitcoin|invest|market prediction|options|etf|defi)"),
    ("credit/lending", r"(credit scor|credit risk|credit rating|credit decision|lending|loan|underwrit|creditworth)"),
    ("fraud/AML/financial crime", r"(fraud|money laundering|\baml\b|financial crime|pump-and-dump|anomal)"),
    ("compliance/audit/regulatory", r"(complian|regulat|auditing|audit agent|internal control|sarbanes|supervis)"),
    ("financial analysis/QA/reporting", r"(question answering|\bqa\b|financial analy|financial report|statement|disclosure|filing|research agent|fundamental)"),
    ("advisory/personal finance", r"(advis|personal finance|wealth|financial planning|financial guidance|customer)"),
]
ARCH = [
    ("LLM multi-agent", r"(multi-agent|multiagent|multi agent|agents? (team|crew|swarm)|debate|orchestrat)", r"(llm|large language model|language model|gpt|generative ai|genai|claude|deepseek|llama|qwen)"),
    ("RL agent(s)", r"(reinforcement learning|\bdrl\b|\bmarl\b|\bdqn\b|\bppo\b|q-learning|deep q-network)", None),
    ("single LLM agent", r"(llm|large language model|language model|gpt|generative ai|genai)", None),
]
EXPL = {
    "feature attribution (SHAP/LIME etc.)": r"(shap|lime\b|shapley|feature importance|feature attribution|integrated gradients|saliency|attribution)",
    "natural-language rationale": r"(rationale|natural[- ]language explanation|chain[- ]of[- ]thought|reasoning trace|explanations? generat|human-readable|narrative|justif)",
    "retrieval/evidence grounding": r"(retriev|\brag\b|citation|provenance|evidence retrieval|evidence-based|evidence chain|supporting evidence|evidence-driven|knowledge graph|grounded|grounding)",
    "debate/critique/consensus": r"(debate|consensus|deliberat|\bcritics?\b|critique|self-reflect|reflection|reflective)",
    "symbolic/rule-based logic": r"(neuro-symbolic|neurosymbolic|symbolic|rule-based|argumentation|formal verification|theorem|ontology|deterministic)",
    "audit trail/decision log": r"(audit trail|audit log|decision log|traceab|lineage|immutable|ledger|blockchain|logging|observability|provenance)",
}
RISK = r"(value-at-risk|\bvar\b|drawdown|stop-loss|risk limit|risk budget|guardrail|risk control|risk-aware|risk-gated|risk management|position limit|kill switch|circuit breaker)"
HITL = r"(human-in-the-loop|human oversight|human approval|human review|meaningful human control|escalat)"
EVAL = {
    "transaction costs": r"(transaction cost|slippage|fees|commission)",
    "out-of-sample/backtest": r"(walk-forward|out-of-sample|rolling window|backtest|hold-out|point-in-time)",
    "statistical testing": r"(p-value|statistically significant|significance test|bootstrap|diebold|t-test|wilcoxon)",
    "explanation quality measured": r"(faithfulness|fidelity|explanation quality|user study|human evaluation|interpretability score|explanation consistency)",
    "uncertainty/calibration": r"(calibrat|uncertainty|conformal|confidence interval|prediction interval)",
}
INDIA = r"(emerging market|emerging econom|india|nifty|sensex|\bnse\b|\bbse\b|rbi|sebi)"
REG = r"(eu ai act|ai act|sebi|\bsec\b|gdpr|basel|\bdora\b|mifid|nist|regulator)"
PEER = {"article", "conference-paper", "book-chapter", "review"}

def main():
    raw = {json.loads(l)["id"]: json.loads(l) for l in open("data/raw_openalex.jsonl", encoding="utf-8")}
    log = [r for r in csv.DictReader(open("data/screening_log.csv", encoding="utf-8")) if r["stage"] == "included"]
    out = []
    for r in log:
        w = raw[r["openalex_id"]]
        t = (w["display_name"] + " . " + abstract(w.get("abstract_inverted_index"))).lower()
        row = dict(openalex_id=r["openalex_id"], doi=r["doi"], year=r["year"], record_type=r["type"],
                   peer_reviewed=int(r["type"] in PEER), venue=r["venue"], title=w["display_name"])
        c = next((n for n, p in CONTRIB if has(p, w["display_name"].lower())), None)
        if c is None:
            c = "framework with empirical evaluation" if has(EMPIRICAL, t) else "conceptual/governance framework"
        row["contribution"] = c
        doms = [n for n, p in DOMAIN if has(p, t)]
        row["domain_primary"] = doms[0] if doms else "general financial services"
        row["domains_all"] = ";".join(doms)
        arch = "tool-based or unspecified agent"
        for n, p, q in ARCH:
            if has(p, t) and (q is None or has(q, t)):
                arch = n; break
        row["architecture"] = arch
        for n, p in EXPL.items(): row["expl_" + n] = int(has(p, t))
        row["explicit_risk_control"] = int(has(RISK, t))
        row["human_in_the_loop"] = int(has(HITL, t))
        for n, p in EVAL.items(): row["eval_" + n] = int(has(p, t))
        row["india_or_emerging"] = int(has(INDIA, t))
        row["mentions_regulation"] = int(has(REG, t))
        out.append(row)
    with open("data/coded_studies.csv", "w", newline="", encoding="utf-8") as f:
        wr = csv.DictWriter(f, fieldnames=list(out[0].keys())); wr.writeheader(); wr.writerows(out)
    print(f"coded {len(out)} studies")

if __name__ == "__main__":
    main()
