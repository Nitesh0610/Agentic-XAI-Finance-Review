"""Regenerate every number, table and figure of the paper.
   python scripts/run_all.py            # uses the saved search snapshot (data/raw_openalex.jsonl)
   python scripts/run_all.py --refresh  # re-runs the OpenAlex search first (results will change over time)
"""
import subprocess, sys
steps = (["scripts/01_search_openalex.py"] if "--refresh" in sys.argv else []) + [
    "scripts/02_screen.py", "scripts/03_code_studies.py", "scripts/04_analyse.py",
    "scripts/05_citation_report.py", "scripts/06_verify_numbers.py"]
for s in steps:
    print(f"\n=== {s} ==="); subprocess.run([sys.executable, s], check=True)
