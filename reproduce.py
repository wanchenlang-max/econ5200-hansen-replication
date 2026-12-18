"""Run both notebooks in order, with a separate Python process for each."""
import os
from pathlib import Path
import subprocess
import sys
import time
import pandas as pd
from preflight import inspect_file
from robustness import settings
from write_report import report

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "output"
HEADLINE = OUTPUT / "headline_table.csv"


def main():
    start = time.monotonic()
    inspect_file()
    if HEADLINE.exists():
        HEADLINE.replace(OUTPUT / "previous_headline.csv")
    config = settings()
    if config is None:
        report(OUTPUT / "plan")
    # A failed cell propagates its traceback and stops execution.
    for name in ("01_positioning_and_replication.ipynb", "02_robustness.ipynb"):
        print(f"Running {name}", flush=True)
        subprocess.run([sys.executable, "run_notebook.py", "notebooks/" + name],
                       cwd=ROOT, check=True, env={**os.environ, "MPLBACKEND": "Agg"})
    print(f"Elapsed time: {time.monotonic()-start:.1f} seconds")
    complete = True
    if config is None:
        print("DRAFT: manual Section 3 inputs pending. No empirical extension results created.")
        complete = False
    if not HEADLINE.exists() or (table := pd.read_csv(HEADLINE, index_col=0)).empty:
        print("DRAFT: notebook 01 has not produced the independent headline comparison yet.")
        complete = False
    else:
        print(table.to_string())
    if not complete:
        print("Incomplete draft. Do not submit this run.")
        sys.exit(2)


if __name__ == "__main__":
    main()
