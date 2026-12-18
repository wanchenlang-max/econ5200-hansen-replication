"""Build a separate editable report copy. Leave the course's Sections 1–2 untouched."""
from pathlib import Path
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH
import pandas as pd

ROOT = Path(__file__).resolve().parent
TEMPLATE = ROOT / "report" / "replication-report-template.docx"
NAVY = "113455"
GRAY = "596875"


def paragraph(doc, text, lead="", *, gap=6, size=11, muted=False):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(gap)
    p.paragraph_format.line_spacing = 1.12
    if lead:
        p.add_run(lead + " ").bold = True
    p.add_run(text)
    for run in p.runs:
        run.font.name = "Calibri"
        run.font.size = Pt(size)
        run.font.color.rgb = RGBColor.from_string(GRAY if muted else "192D3D")
    return p


def section(doc, title, page=False):
    p = doc.add_paragraph(title, style=next(st for st in doc.styles if st.style_id == "Heading1"))
    p.paragraph_format.space_before = Pt(0 if page else 9)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.page_break_before = page
    return p


def sub(doc, title):
    p = doc.add_paragraph(title, style=next(st for st in doc.styles if st.style_id == "Heading2"))
    p.paragraph_format.space_before = Pt(9)
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.keep_with_next = True
    p.runs[0].font.size = Pt(13)
    p.runs[0].font.color.rgb = RGBColor.from_string(NAVY)


def table(doc, headers, rows, widths):
    t = doc.add_table(rows=0, cols=len(headers))
    t.autofit = False
    for col, width in zip(t.columns, widths):
        col.width = Inches(width)
    for i, row in enumerate([headers] + rows):
        cells = t.add_row().cells
        tr = cells[0]._tc.getparent().get_or_add_trPr()
        tr.append(OxmlElement("w:cantSplit"))
        if i == 0:
            tr.append(OxmlElement("w:tblHeader"))
        for j, (cell, val) in enumerate(zip(cells, row)):
            cell.width = Inches(widths[j])
            shade = OxmlElement("w:shd")
            shade.set(qn("w:fill"), NAVY if not i else ("EBF1F5" if i%2 else "F7F9FB"))
            cell._tc.get_or_add_tcPr().append(shade)
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.line_spacing = 1.04
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if j == 0 else WD_ALIGN_PARAGRAPH.RIGHT
            r = p.add_run(str(val))
            r.font.name = "Calibri"
            r.font.size = Pt(10)
            r.bold = not i
            r.font.color.rgb = RGBColor.from_string("FFFFFF" if not i else "163249")


def num(value):
    return f"{value:+.2f}".replace("-", "−")


def interval(row):
    return f"[{num(row.lo)}, {num(row.hi)}]"


def classify(row):
    if row.hi < 0:
        return "a decrease"
    if row.lo > 0:
        return "an increase"
    return "an interval that includes zero"


def report(out, t=None, s=None):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    d = Document(TEMPLATE)
    old = d.paragraphs
    # The template's title is a grey instruction. Keep the original Table 1 and notes.
    title = old[0].runs[0]
    title.text = "Hansen (2015) and the two BAC thresholds"
    title.font.size = Pt(19)
    title.font.color.rgb = RGBColor.from_string(NAVY)
    title.italic = False
    title.bold = True
    old[1].runs[0].text = "Working draft    /    ECON 5200 Midterm Replication Study    /    [Name and date]"
    old[2].runs[0].text = "https://github.com/wanchenlang-max/econ5200-hansen-replication\nReproduction command   python reproduce.py"
    for run in old[2].runs[1:]:
        run.text = ""
    old[3].runs[0].text = "Incomplete draft. Replace the template instructions and check every result before submission."
    for p in old[12:]:
        p._element.getparent().remove(p._element)
    d.core_properties.title = "Hansen (2015) | ECON 5200 working draft"
    d.core_properties.author = ""
    d.core_properties.last_modified_by = ""
    d.core_properties.comments = ""
    d.tables[0].cell(3,1).paragraphs[0].runs[0].text = (
        "Pending the independent replication and the robustness checks." if t is None else
        "[Give your final assessment after reconciling the checks with Table 1.]")
    section(d, "3. Robustness", True)
    if t is None:
        paragraph(d, "The plan below contains no estimated effects. The results version uses the settings from the first manual Section 3 run.", "Analysis plan.", muted=True)
    else:
        label = ", ".join(s["controls"]) or "none"
        paragraph(d, f"The score field is {s['running']}. Adjustment variables are {label}. Table 1 supplies the independent comparison. The reference estimate here uses a separate bias-corrected procedure.")
    paragraph(d, "A negative estimate means that drivers just above a threshold had a lower recorded rate of repeat stops than drivers just below it. All binary outcomes are in percentage points (pp). Age is in years.")
    paragraph(d, "The calculations use triangular weights and separate local fits on either side. Each point estimate, standard error and 95% interval comes from the same robust bias-corrected row in rdrobust, with HC1 variance estimation. The uncertainty calculations treat stops as independent.", "Inference.")
    sub(d, "3.1  Do the two penalty changes give similar evidence?")
    paragraph(d, "The same local linear procedure is applied at 0.080 and 0.150. The estimation window extends 0.020 BAC units to either side, with a 0.025 window for bias correction. The windows are disjoint. Drivers near the higher threshold face a different change in sanctions.")
    if t is not None:
        a, b = t["margins"].iloc[0], t["margins"].iloc[1]
        table(d, ["Cutoff", "Jump (pp)", "SE", "95% interval", "N left", "N right"],
              [[r.label, num(r.estimate), f"{r.se:.2f}", interval(r), f"{r.n_left:,}", f"{r.n_right:,}"] for r in (a,b)],
              [.78,1.05,.67,1.7,1.12,1.12])
        paragraph(d, f"The first cutoff gives {classify(a)} and the second gives {classify(b)}. The difference in point estimates (higher minus lower) is {num(b.estimate-a.estimate)} pp. This is a descriptive contrast across two groups. A difference in significance alone cannot establish that the effects differ.", "Reading the comparison.")
    else:
        paragraph(d, "Compare the two local effects separately. A difference in significance alone cannot establish that their magnitudes differ.", "Interpretation.")
    sub(d, "3.2  How much do window width and curvature matter?")
    paragraph(d, "At 0.080, crossing three estimation widths (0.012, 0.020 and 0.028) with linear and quadratic fits gives six specifications. The corresponding bias windows are 0.015, 0.025 and 0.035. A narrow window relies more heavily on the few observed scores nearest the threshold.")
    if t is not None:
        grid = t["grid"]
        paragraph(d, f"Estimates span {num(grid.estimate.min())} to {num(grid.estimate.max())} pp. {sum(grid.estimate<0)} of the six point estimates are negative. In {sum(grid.hi<0)} cases the entire 95% interval lies below zero. The same stops appear repeatedly, so these counts describe sensitivity and cannot serve as independent replications.")
        section(d, "3. Robustness (continued)", True)
        d.add_picture(str(out/"windows.png"), width=Inches(6.15))
        paragraph(d, "Figure 1. Bias-corrected jumps and pointwise 95% intervals. The dashed line denotes zero. Here h denotes the estimation bandwidth.", size=10, muted=True)
    else:
        paragraph(d, "Check whether changes affect the sign, the size or mainly the precision of the estimated jump. All six intervals share observations.", "Interpretation.")
    sub(d, "3.3  Do a few rounded readings drive the contrast?")
    paragraph(d, "The donut check removes the cutoff score and the adjacent 0.001 on each side at both thresholds, keeping the outer windows fixed. It trades less dependence on the closest observations for more extrapolation across the gap.")
    if t is not None:
        donutrows = []
        for base, hole in zip(t["margins"].itertuples(), t["donut"].itertuples()):
            donutrows.append([base.label, num(base.estimate), num(hole.estimate), interval(hole), num(hole.estimate-base.estimate)])
        table(d, ["Cutoff", "Full (pp)", "Donut (pp)", "Donut 95% CI", "Shift (pp)"], donutrows, [.85,1.1,1.21,2,1.25])
        a0, a1 = t["margins"].iloc[0], t["donut"].iloc[0]
        msg = ("The lower-cutoff sign survives the deletion." if a0.estimate*a1.estimate>0 else "The lower-cutoff sign is sensitive to the deleted scores.")
        paragraph(d, f"{msg} The donut interval gives {classify(a1)}. With a gap in the score, the fitted intercept depends more on the local shape. A change here cannot on its own establish manipulation.")
    else:
        paragraph(d, "Compare each restricted estimate with its full-window counterpart. A shift may reflect the greater extrapolation distance.", "Interpretation.")
    if t is None:
        section(d, "3. Robustness (continued)", True)
    sub(d, "3.4  Do similar jumps appear at comparison scores?")
    paragraph(d, "Two comparison points, 0.050 and 0.110, use a 0.014 estimation window and a 0.020 bias window. Neither window crosses the two policy cutoffs. A Holm correction accounts for the two tests together.")
    if t is not None:
        def placebo_table(frame):
            def pv(x):
                return "<0.001" if x<.001 else f"{x:.3f}"
            table(d, ["Check", "Unit", "Jump", "95% interval", "Holm p"],
                  [[r.label,r.unit,num(r.estimate),interval(r),pv(r.p_holm)] for r in frame.itertuples()],
                  [1.75,.72,.92,1.98,1.05])
            names = frame.loc[frame.p_holm < .05,"label"].tolist()
            if names:
                paragraph(d, "The following checks flag a discontinuity after adjustment at 5% — " + ", ".join(names) + ". This warrants checking nearby trends or composition before attributing the entire jump to penalties.")
            else:
                paragraph(d, "No adjusted test rejects at 5%. This weakens the specific objection tested here. Small departures remain possible within the reported pointwise intervals.")
        placebo_table(t["placebo"])
        section(d, "3. Robustness (continued)", True)
    else:
        paragraph(d, "A placebo jump would raise concern about local curvature or another threshold. A quiet placebo test has limited power against small deviations.", "Interpretation.")
    sub(d, "3.5  Does the composition of stops change at 0.080?")
    paragraph(d, "Sex, race, age and accident involvement each replace the outcome in a separate unadjusted fit. This avoids controlling for the variable being tested. The four tests form a separate Holm family. Differences in accident involvement can also reflect how drivers came to police attention.")
    if t is not None:
        placebo_table(t["balance"])
    else:
        paragraph(d, "Report age in years, the other differences in percentage points and all adjusted p-values. Balance on these characteristics leaves unobserved differences possible.", "Interpretation.")
    sub(d, "3.6  Could one calendar year explain the finding?")
    paragraph(d, "Each fit drops one calendar year from the sample at 0.080. The score, controls, kernel and both windows stay fixed. The deletion with the largest absolute movement identifies the year with the most influence under this specification.")
    if t is not None:
        years = t["years"]
        moves = years.estimate - a.estimate
        j = moves.abs().idxmax()
        paragraph(d, f"Dropping {int(years.loc[j,'excluded_year'])} moves the estimate by {num(moves[j])} pp. The range is {num(years.estimate.min())} to {num(years.estimate.max())} pp. " + ("No single deletion changes the sign." if (years.estimate*a.estimate>0).all() else "At least one deletion changes the sign or gives zero."))
        d.add_picture(str(out/"years.png"), width=Inches(5.0))
        paragraph(d, "Figure 2. One year omitted per fit. Whiskers show pointwise 95% intervals. Each estimate shares most of its sample with the others.", size=10, muted=True)
        section(d, "4. Does the finding hold?", True)
        same = (grid.estimate*a.estimate>0).all() and (years.estimate*a.estimate>0).all() and a1.estimate*a.estimate>0
        flags = int(sum(t["balance"].p_holm<.05)+sum(t["placebo"].p_holm<.05))
        if a.hi<0 and same and flags==0:
            verdict = "The extensions support a local decrease in recorded repeat stops at 0.080. The size of that decrease depends on how the nearby observations are weighted."
        elif a.hi<0:
            verdict = "The reference fit suggests a decrease at 0.080. The sensitivity checks call for a narrower interpretation of that result."
        elif a.lo>0:
            verdict = "The reference fit points to an increase at 0.080. A deterrence interpretation needs an explanation for that direction."
        else:
            verdict = "The reference interval at 0.080 includes zero. The data under this specification leave the direction of the local response uncertain."
        paragraph(d, verdict, "Provisional assessment.")
        paragraph(d, f"At 0.080 the estimate is {num(a.estimate)} pp (95% CI {interval(a)}). " +
                  ("The sign persists across the window, order, year and donut checks." if same else "The sign does not persist across all the specifications.") +
                  f" The two diagnostic families flag {flags} adjusted tests at the 5% level. At 0.150 the estimate is {num(b.estimate)} pp (95% CI {interval(b)}). That second contrast describes a separate penalty margin.")
        paragraph(d, "The endpoint is a recorded stop. A decline could reflect changes in driving, exposure to enforcement or both. The discrete score also limits what the data reveal about the gap between neighboring readings. The diagnostics help assess the claim with additional tools while leaving the historical study to be judged on the evidence available at the time.")
        paragraph(d, "[Reconcile this assessment with your independently produced Table 1 and your discrepancy log before drawing a final conclusion.]", muted=True)
    else:
        paragraph(d, "A reversal would make a pooled result sensitive to that year. A stable sign can coexist with considerable uncertainty about magnitude.", "Interpretation.")
        section(d, "4. Does the finding hold?")
        paragraph(d, "Pending the independently produced Table 1 and the manual Section 3 run. The final assessment should distinguish the two penalty changes and quantify the uncertainty that remains.", muted=True)
        paragraph(d, "A recorded repeat stop depends on both driving and detection. Stable estimates would still describe drivers near the relevant cutoff. The data contain discrete scores, so estimates across gaps depend on the assumed local shape. Newer inferential tools provide additional checks on the claim.")
    section(d, "5. Peer audit")
    paragraph(d, "[Pending an assigned repository, a clean checkout and a filed GitHub issue. Add the issue URL to the Canvas submission comment.]", muted=True)
    section(d, "6. Repository and data checks", True)
    paragraph(d, "The repository uses the ECON 5200 template. After installing the pinned requirements, run python reproduce.py from the project root. Each notebook runs in a separate IPython process. Notebook 01 owns Table 1. Notebook 02 generates the extension tables and figures from the saved settings.")
    paragraph(d, "The download script retrieves the Stata file from a specific revision of Scott Cunningham’s Mixtape repository. Keeping a download step makes the version traceable and avoids redistributing the observations. The program verifies the SHA-256 digest before reading the data.")
    counts = pd.read_csv(ROOT/"output"/"stops_by_year.csv")
    paragraph(d, f"The file contains {sum(counts.stops):,} stop records across {len(counts)} calendar years. These are file-level counts before any estimation windows are applied.", "Input check.")
    vals = [f"{x:,}" for x in counts.stops]
    table(d, ["Stop year", "Records", "Stop year", "Records", "Stop year", "Records"],
          [[int(counts.year[i+j]) if k==0 else vals[i+j] for j in (0,3,6) for k in (0,1)] for i in range(3)], [1.12,1,1.12,1,1.12,1])
    paragraph(d, "Source file counts are regenerated in output/stops_by_year.csv. A record is a stop. The file does not identify unique drivers for repeated-stop clustering.", muted=True, size=10)
    paragraph(d, "[Record the final clean-clone runtime and confirm the README, Table 1 and generated CSV agree. Complete the P.R.I.M.E. record and verify the independent-work declaration personally.]", muted=True)
    sub(d, "Methods and data for the extensions")
    for ref in [
        "Hansen, B. (2015). Punishment and Deterrence: Evidence from Drunk Driving. American Economic Review, 105(4), 1581–1617. doi.org/10.1257/aer.20130189.",
        "Calonico, S., M. D. Cattaneo and R. Titiunik (2014). Robust Nonparametric Confidence Intervals for Regression-Discontinuity Designs. Econometrica, 82(6), 2295–2326. doi.org/10.3982/ECTA11757.",
        "Kolesár, M. and C. Rothe (2018). Inference in Regression Discontinuity Designs with a Discrete Running Variable. American Economic Review, 108(8), 2277–2304. doi.org/10.1257/aer.20160945.",
        "Noack, C. and C. Rothe. Donut Regression Discontinuity Designs. arXiv:2308.14464."]:
        paragraph(d,ref,size=10,gap=4)
    d.save(out/"Hansen_Working_Draft.docx")


if __name__ == "__main__":
    report(ROOT/"output"/"plan")
