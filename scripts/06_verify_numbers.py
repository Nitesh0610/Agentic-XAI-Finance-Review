"""Step 7 - Consistency check: recompute the figures quoted in the paper from coded_studies.csv."""
import pandas as pd
d = pd.read_csv("data/coded_studies.csv")
e = d[d.contribution == "framework with empirical evaluation"]
t = e[e.domain_primary == "trading/portfolio/investment"]
pct = lambda f, c: round(100 * f[c].mean(), 1)
checks = {
    "studies included": (len(d), 344),
    "empirical studies": (len(e), 209),
    "trading share %": (round(100 * (d.domain_primary == "trading/portfolio/investment").mean(), 1), 50.9),
    "empirical trading studies": (len(t), 104),
    "...of which mention costs": (int(t["eval_transaction costs"].sum()), 8),
    "transaction costs %": (pct(e, "eval_transaction costs"), 3.8),
    "feature attribution %": (pct(d, "expl_feature attribution (SHAP/LIME etc.)"), 7.0),
    "retrieval grounding %": (pct(d, "expl_retrieval/evidence grounding"), 30.8),
    "audit trail %": (pct(d, "expl_audit trail/decision log"), 21.5),
    "regulation %": (pct(d, "mentions_regulation"), 37.8),
}
ok = True
for k, (a, b) in checks.items():
    flag = "OK" if a == b else "MISMATCH"; ok &= a == b
    print(f"{flag:8s} {k}: computed {a} vs reported {b}")
raise SystemExit(0 if ok else 1)
