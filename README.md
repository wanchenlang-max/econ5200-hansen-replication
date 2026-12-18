# Hansen (2015) and the two BAC thresholds

ECON 5200 Midterm Replication Study · **work in progress**

Benjamin Hansen (2015), “Punishment and Deterrence: Evidence from Drunk Driving.” *American Economic Review* 105(4), 1581–1617. [Article](https://doi.org/10.1257/aer.20130189) · [Course starter in Colab](https://colab.research.google.com/github/RyanPiao/econ5200-student-notebooks/blob/main/5200/replication-starter-hansen2015.ipynb) · [Course repository template](https://github.com/RyanPiao/econ5200-replication-template)

**Status.** This is a working project. The independent positioning, direct replication, headline comparison, manual extension inputs and assigned peer audit are pending. No empirical effect is claimed. Current file counts and software tests are not estimates of deterrence.

## Reproduction

Use Python 3.12. Open a terminal at the repository root and install once.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

On Windows use `.venv\Scripts\activate` to activate the environment.

The single reproduction command is

```bash
python reproduce.py
```

This command downloads and verifies the file, then executes notebooks 01 and 02 in order in separate IPython processes. It prints the current Table 1 from `output/headline_table.csv`. A previous copy is moved aside before execution. The draft stops with status 2 when the table or manual inputs are missing. It still writes the input checks and the planning document. Status 1 means an execution error. Only a completed run should be cited as a replication.

**Timing.** The draft took 10.5 seconds in a clean local clone with Python 3.12, including download and both notebook processes but excluding installation and any pending estimates. The final runtime must be measured after the independent notebook and the manual inputs are complete.

## Independent work and first manual check

Keep the independent work in `notebooks/01_positioning_and_replication.ipynb`. The course template for this notebook has not been edited here. Write the notes, code, comparison table and discrepancy log independently. Use the course starter to perform the first Section 3 exercise manually.

After that run, use `python set_up_extensions.py` once to record the original score field, the adjustment fields, the command and its observed result. The command is saved as text. It is never executed. The raw score options are `bac1`, `bac2` or `low_score`. For any renamed or rescaled column, use the name of its corresponding raw field. Supported covariates are `male`, `white`, `acc`, `aged` and `year` entered as numeric columns. A transformed control or restricted sample requires a documented adaptation. Review and commit `settings.json` so a grader needs no interactive input.

Rerun the single command. The generated Word copy is a working document. Transfer only the reviewed extension text and results to your own report. Never overwrite your independent sections. Before release, replace the draft status above with your own claim, table location, estimates, units, gap and investigation. Match every reported number to new output. Confirm the course's requirements for the AI record.

## Data and provenance

The data come from [the versioned Mixtape copy](https://github.com/scunning1975/mixtape/blob/6c8ca0fabf4ccf9c43ed43d6e91aa7fe82224cda/hansen_dwi.dta) of Hansen’s Washington State DUI stop file. There are 214,558 records, 12 columns and 0 missing cells for 1999–2007. These are counts before estimation. Runtime download keeps the provenance visible and avoids redistributing the observations. The verified SHA-256 digest is `08158875811feeac8b4b92604efc1a90f5f2b8181144c2880c0f4fb60743ecd1`.

## What the checks do

Each estimate in Section 3 uses the robust bias-corrected row of rdrobust with a triangular kernel, a bias fit one order higher and HC1 variance. Windows operate on integer thousandths to avoid floating-point comparisons at score boundaries. The count in each window includes scores with positive kernel weight. Confidence intervals are pointwise. Independent-stop inference cannot account for repeated drivers without identifiers. A discrete score still requires an assumption about the shape between observed readings.

| Exercise | What varies | Evidence to inspect |
|---|---|---|
| Two thresholds | Same fixed widths at 0.080 and 0.150 | Whether the two different sanction changes have similar directions and magnitudes |
| Specification grid | Two orders crossed with three estimation widths | Sign and interval stability across overlapping windows |
| Donut | Exclude the three nearest score values at each cutoff | Dependence on rounded readings and the cost of extrapolation |
| Placebo thresholds | 0.050 and 0.110 within regimes | Nearby jumps, with two Holm-adjusted tests |
| Composition | Four unadjusted outcomes | Observable discontinuities, with four Holm-adjusted tests |
| Calendar influence | Omit one stop year per fit | Whether one year drives the pooled estimate |

The grid's linear fit at bandwidth 0.020 is the Section 3 reference only. Verify which exercises go beyond the original paper before choosing the final four or more.

## Files

| Path | Role |
|---|---|
| `requirements.txt`, `.gitignore` | Pinned direct dependencies and exclusions |
| `download_data.py`, `preflight.py` | Versioned download, file verification and descriptive counts |
| `reproduce.py`, `run_notebook.py` | Ordered execution, fresh Python processes and saved notebook outputs |
| `notebooks/01_positioning_and_replication.ipynb` | Unmodified course starter for independent work |
| `notebooks/02_robustness.ipynb` | Extensions, results and draft generation |
| `settings.json`, `set_up_extensions.py` | Manual Section 3 record and one-time entry utility |
| `robustness.py`, `figures.py`, `write_report.py` | Six analyses, interval plots and editable draft |
| `test_extensions.py` | Synthetic checks. Run with `python test_extensions.py`. No empirical outputs are written. |
| `report/replication-report-template.docx` | Original course template. Place the reviewed report PDF in this directory. |
| `output/input_check.txt`, `output/stops_by_year.csv` | Rebuilt file metadata and annual stop counts |
| `output/executed/`, `output/headline_table.csv` | Generated notebook copies and the student’s independent table |
| `output/plan/` | Working plan when the manual inputs are absent |
| `output/section34/` | Six CSV files, three PNG plots and a Word working copy once inputs exist |
| `AUDIT.md`, `ai-appendix.md` | Peer audit procedure and the AI-use record |

## AI disclosure

AI assistance was used for Sections 3–6 in preparing conditional extension tools, conditional interpretation, an audit outline and repository setup. See [the working appendix](ai-appendix.md). The declaration for Sections 1–2, student evaluation and full student-reviewed transcript remain pending. No audit issue has been filed.
