"""Step 5 - Evidence map: PRISMA counts, tables and figures used in the paper.
Outputs: results/summary.json, results/tables/*.csv, results/figures/*.png
"""
import csv, json
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "Liberation Serif", "Nimbus Roman", "DejaVu Serif"],
                     "font.size": 8, "axes.spines.top": False, "axes.spines.right": False})
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600"]   # validated categorical slots 1-4
HATCH = ["", "////", "....", "xxxx"]                    # secondary encoding for print
INK, INK2 = "#1f1f1f", "#6b6b6b"

def main():
    log = pd.read_csv("data/screening_log.csv")
    d = pd.read_csv("data/coded_studies.csv")
    stage = log.stage.value_counts().to_dict()
    n_id = len(log); n_dup = stage.get("duplicate", 0); n_scr = n_id - n_dup
    n_auto = stage.get("excluded_screening", 0); n_man = stage.get("excluded_manual", 0)
    n_inc = stage.get("included", 0)
    emp = d[d.contribution == "framework with empirical evaluation"]
    expl_cols = [c for c in d.columns if c.startswith("expl_")]
    any_expl = d[expl_cols].max(axis=1)
    trio = (emp[[c for c in expl_cols if "audit" not in c]].max(axis=1) == 1) & (emp["expl_audit trail/decision log"] == 1) & (emp.explicit_risk_control == 1)
    S = dict(
        records_identified=n_id, duplicates_removed=n_dup, records_screened=n_scr,
        excluded_rule_based=n_auto, excluded_reviewer=n_man, studies_included=n_inc,
        excluded_rule_reasons=log[log.stage == "excluded_screening"].reason.value_counts().to_dict(),
        excluded_reviewer_reasons=log[log.stage == "excluded_manual"].reason.value_counts().to_dict(),
        peer_reviewed=int(d.peer_reviewed.sum()), preprints=int((d.record_type == "preprint").sum()),
        by_year=d.year.value_counts().sort_index().to_dict(),
        share_2025_2026=round(float(d.year.isin([2025, 2026]).mean()) * 100, 1),
        contribution=d.contribution.value_counts().to_dict(),
        domain_primary=d.domain_primary.value_counts().to_dict(),
        architecture=d.architecture.value_counts().to_dict(),
        explanation_share_pct={c[5:]: round(float(d[c].mean()) * 100, 1) for c in expl_cols},
        any_explanation_mechanism_pct=round(float(any_expl.mean()) * 100, 1),
        explicit_risk_control_pct=round(float(d.explicit_risk_control.mean()) * 100, 1),
        human_in_the_loop_pct=round(float(d.human_in_the_loop.mean()) * 100, 1),
        india_or_emerging_n=int(d.india_or_emerging.sum()),
        india_or_emerging_pct=round(float(d.india_or_emerging.mean()) * 100, 1),
        mentions_regulation_pct=round(float(d.mentions_regulation.mean()) * 100, 1),
        empirical_n=len(emp),
        empirical_eval_pct={c[5:]: round(float(emp[c].mean()) * 100, 1) for c in emp.columns if c.startswith("eval_")},
        empirical_explanation_plus_audit_plus_risk_n=int(trio.sum()),
        empirical_explanation_plus_audit_plus_risk_pct=round(float(trio.mean()) * 100, 1),
    )
    json.dump(S, open("results/summary.json", "w"), indent=2)

    # Table: architecture x explanation mechanism (row %)
    rows = []
    for a, g in d.groupby("architecture"):
        r = {"architecture": a, "n": len(g)}
        for c in expl_cols: r[c[5:]] = round(g[c].mean() * 100, 1)
        r["explicit risk control"] = round(g.explicit_risk_control.mean() * 100, 1)
        rows.append(r)
    pd.DataFrame(rows).sort_values("n", ascending=False).to_csv("results/tables/architecture_by_mechanism.csv", index=False)
    pd.crosstab(d.domain_primary, d.architecture, margins=True).to_csv("results/tables/domain_by_architecture.csv")

    prisma_figure(S); evidence_figure(d, S)
    print(json.dumps({k: v for k, v in S.items() if not isinstance(v, dict)}, indent=1))

def box(ax, x, y, w, h, text):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.01,rounding_size=0.015", fc="white", ec=INK, lw=0.8))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=6.3, color=INK)

def arrow(ax, x1, y1, x2, y2):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="-|>", lw=0.8, color=INK))

def prisma_figure(S):
    fig, ax = plt.subplots(figsize=(3.5, 3.3)); ax.axis("off"); ax.set_xlim(0, 1); ax.set_ylim(0, 1)
    L, W, H = 0.02, 0.50, 0.15
    box(ax, L, 0.82, W, H, f"Records identified in OpenAlex\n(2020-2026)\nn = {S['records_identified']}")
    box(ax, L, 0.57, W, H, f"Records screened after\nde-duplication\nn = {S['records_screened']}")
    box(ax, L, 0.32, W, H, f"Records passing rule-based\nscreening, read by reviewer\nn = {S['records_screened']-S['excluded_rule_based']}")
    box(ax, L, 0.04, W, H + 0.03, f"Studies included in the\nevidence map\nn = {S['studies_included']}\n{S['peer_reviewed']} published, {S['preprints']} preprints")
    R, RW = 0.58, 0.40
    box(ax, R, 0.82, RW, H, f"Duplicates removed\nn = {S['duplicates_removed']}")
    box(ax, R, 0.57, RW, H, f"Excluded by pre-declared\nrules (type, no abstract,\nnon-financial sense)\nn = {S['excluded_rule_based']}")
    box(ax, R, 0.32, RW, H, f"Excluded on title/abstract\n(out of scope)\nn = {S['excluded_reviewer']}")
    for y in (0.82, 0.57, 0.32): arrow(ax, L + W / 2, y, L + W / 2, y - 0.10)
    arrow(ax, L + W / 2, 0.32, L + W / 2, 0.22)
    for y in (0.895, 0.645, 0.395): arrow(ax, L + W, y, R, y)
    fig.savefig("results/figures/fig1_prisma.png", dpi=300, bbox_inches="tight"); plt.close(fig)

def evidence_figure(d, S):
    order = ["LLM multi-agent", "single LLM agent", "RL agent(s)", "tool-based or unspecified agent"]
    years = list(range(int(d.year.min()), 2027))
    ct = pd.crosstab(d.year, d.architecture).reindex(index=years, columns=order, fill_value=0)
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(3.5, 4.4), gridspec_kw=dict(height_ratios=[1, 1.15], hspace=0.55))
    bottom = [0] * len(years)
    for i, a in enumerate(order):
        vals = ct[a].tolist()
        a1.bar([str(y) for y in years], vals, bottom=bottom, color=SERIES[i], hatch=HATCH[i], edgecolor="white", lw=0.8, label=a, width=0.62)
        bottom = [b + v for b, v in zip(bottom, vals)]
    for x, t in zip([str(y) for y in years], bottom): a1.text(x, t + 4, str(t), ha="center", fontsize=6.5, color=INK)
    a1.set_ylabel("Included studies", color=INK2); a1.set_ylim(0, max(bottom) * 1.18)
    a1.legend(fontsize=6, frameon=False, loc="upper left", ncol=1)
    a1.set_title("(a) Included studies by year and agent architecture\n(2026: searched up to 4 Dec 2026)", fontsize=7.5, color=INK)
    a1.grid(axis="y", color="#e6e6e6", lw=0.5); a1.set_axisbelow(True)
    items = [(k, v, "all studies") for k, v in S["explanation_share_pct"].items()]
    items += [("explicit risk control", S["explicit_risk_control_pct"], "all studies"),
              ("human-in-the-loop", S["human_in_the_loop_pct"], "all studies")]
    items += [(k + " *", v, "empirical") for k, v in S["empirical_eval_pct"].items()]
    labels = [i[0] for i in items][::-1]; vals = [i[1] for i in items][::-1]
    cols = [SERIES[0] if i[2] == "all studies" else SERIES[1] for i in items][::-1]
    hat = ["" if i[2] == "all studies" else "////" for i in items][::-1]
    a2.barh(labels, vals, color=cols, hatch=hat, edgecolor="white", lw=0.8, height=0.62)
    for y, v in enumerate(vals): a2.text(v + 0.8, y, f"{v:.1f}%", va="center", fontsize=6.5, color=INK)
    a2.set_xlim(0, max(vals) * 1.25); a2.tick_params(axis="y", labelsize=6.5); a2.set_xlabel("Share of studies (%)", color=INK2)
    a2.set_title(f"(b) Reported in title/abstract (n = {len(d)}; * empirical subset, n = {S['empirical_n']})", fontsize=7.5, color=INK)
    a2.grid(axis="x", color="#e6e6e6", lw=0.5); a2.set_axisbelow(True)
    fig.savefig("results/figures/fig2_evidence_map.png", dpi=300, bbox_inches="tight"); plt.close(fig)

if __name__ == "__main__":
    main()
