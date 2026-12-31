"""Step 6 - Citation audit: share of references from the target venue (CICTN, IEEE Xplore 2023 and 2025 proceedings).
Inputs : paper/references_audit.csv (written by the manuscript build: one row per cited reference)
Output : results/citation_report.txt
"""
import csv
rows = list(csv.DictReader(open("paper/references_audit.csv", encoding="utf-8")))
n = len(rows); k = sum(r["is_target_venue"] == "Y" for r in rows)
v = all(r["verified"] == "Y" for r in rows)
pct = 100 * k / n
status = "MET" if 40 <= pct <= 45 else "NOT MET"
nums = [r["ref_no"] for r in rows if r["is_target_venue"] == "Y"]
txt = (f"Citation report\n- Total references: {n}\n- From CICTN: {k} (K/N = {pct:.1f}%)  target about 40% -> {status}\n"
       f"- Other references: {n-k}\n- All verified (DOI/publisher metadata): {'Y' if v else 'N'}\n- Venue reference numbers: {', '.join(nums)}\n")
open("results/citation_report.txt", "w").write(txt); print(txt)
