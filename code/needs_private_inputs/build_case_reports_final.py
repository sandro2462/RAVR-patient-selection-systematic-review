#!/usr/bin/env python3
"""MANITOBA1 ravr_selection: closure of the case-report component (JBI checklist for case reports, 8 items).

Reads (never writes) the two reviewer workbooks, the Supplement V17 (Table S12b), the Manuscript V19 and the
PRISMA/MOOSE checklists from inputs/ and originals/, and writes to out/:
  MANITOBA1_JBI_case_reports_FINAL.xlsx         final item-level appraisal of the 26 case reports
  MANITOBA1_JBI_case_reports_adjudication.xlsx  completeness, comparison matrix, agreement, adjudication log,
                                                verbatim copies of the reviewer sheets, checksums
  manuscript / supplement / checklists with the case-report changes, and exact_text_changes.json
Rerun after the reviewers return their workbooks: completeness, agreement and the comparison matrix are computed
from the files, not typed. No aggregate (per-report) JBI score is computed anywhere.
Run with an interpreter that has openpyxl and python-docx."""
import os
import copy, csv, hashlib, json, os, re, sys
import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
import docx

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG, INP, OUT = (os.path.join(HERE, d) for d in ("originals", "inputs", "out"))
os.makedirs(OUT, exist_ok=True)
DATE = "25 November 2026"
ANS = ("Yes", "No", "Unclear", "Not applicable")
ITEMS = ["demographics", "history and timeline", "condition at presentation", "diagnostic tests and results",
         "intervention", "condition after the intervention", "adverse events", "takeaway lessons"]
REVIEWERS = {"AppraiserA": "MANITOBA1_JBI_case_reports_AppraiserA.xlsx", "Appraiser B": "MANITOBA1_JBI_case_reports_AppraiserB.xlsx"}
md5 = lambda p: hashlib.md5(open(p, "rb").read()).hexdigest()
CHECK = {}

# ------------------------------------------------------------------ 1. reviewer workbooks, read cell by cell
def read_reviewer(fn):
    wb = openpyxl.load_workbook(os.path.join(ORIG, fn), data_only=False)
    ws = wb["JBI case reports"]
    hdr = [c.value for c in ws[1]]
    assert hdr[5:13] == [f"Item {i}" for i in range(1, 9)], hdr
    rows = {}
    for r in ws.iter_rows(min_row=2):
        name = r[0].value
        if not name:
            continue
        vals = []
        for c in r[5:13]:
            v = c.value
            if v is None or (isinstance(v, str) and not v.strip()):
                vals.append("missing")
            elif isinstance(v, str) and v.strip() in ANS:
                vals.append(v.strip())
            else:
                vals.append("invalid: " + repr(v))
        rows[name] = dict(vals=vals, doi=r[4].value, design=r[2].value, patients=r[1].value, source=r[3].value,
                          comment=r[14].value if len(r) > 14 else None)
    return wb, rows

REV = {k: read_reviewer(v) for k, v in REVIEWERS.items()}
names_t, names_j = list(REV["AppraiserA"][1]), list(REV["Appraiser B"][1])
assert names_t == names_j and len(names_t) == 26, "the two workbooks do not list the same 26 reports"
for n in names_t:
    assert REV["AppraiserA"][1][n]["doi"] == REV["Appraiser B"][1][n]["doi"], n
NAMES = names_t

completeness = {}
for k, (_, rows) in REV.items():
    allv = [v for r in rows.values() for v in r["vals"]]
    completeness[k] = {a: allv.count(a) for a in ANS + ("missing",)}
    completeness[k]["invalid"] = sum(v.startswith("invalid") for v in allv)
    completeness[k]["total cells"] = len(allv)
    completeness[k]["completed"] = sum(v in ANS for v in allv)
    completeness[k]["reports fully completed"] = sum(all(v in ANS for v in r["vals"]) for r in rows.values())
CHECK["completeness"] = completeness

pairs, matrix = [], []
for n in NAMES:
    for i in range(8):
        a, b = REV["AppraiserA"][1][n]["vals"][i], REV["Appraiser B"][1][n]["vals"][i]
        both = a in ANS and b in ANS
        agree = (a == b) if both else None
        matrix.append((n, i + 1, a, b, "agree" if agree else ("disagree" if both else "not comparable (missing)")))
        if both:
            pairs.append((n, i + 1, a, b))
agreement = []
for i in range(1, 9):
    p = [x for x in pairs if x[1] == i]
    ag = sum(x[2] == x[3] for x in p)
    agreement.append((i, ITEMS[i - 1], len(p), ag, len(p) - ag, f"{100 * ag / len(p):.1f}%" if p else "not computable"))
p_all = len(pairs); ag_all = sum(x[2] == x[3] for x in pairs)
CHECK["paired ratings"] = p_all
CHECK["agreements"] = ag_all
CHECK["reports assessed by both reviewers"] = sum(
    all(REV[k][1][n]["vals"][i] in ANS for k in REV for i in range(8)) for n in NAMES)

# ------------------------------------------------------------------ 2. model appraisal: Table S12b of Supplement V17
SUP = docx.Document(os.path.join(INP, "MANITOBA1_EHJ_Supplement_V17.docx"))
tab = [t for t in SUP.tables if len(t.rows[0].cells) == 9 and t.rows[0].cells[0].text.strip() == "Report"
       and t.rows[0].cells[1].text.strip() == "1"]
assert len(tab) == 1
S12B = tab[0]
v17 = {r.cells[0].text.strip(): [c.text.strip() for c in r.cells[1:]] for r in S12B.rows[1:]}
assert len(v17) == 23 and all(all(v in ANS for v in vals) for vals in v17.values())

# appraisals made on 25 November 2026 on the full text held in the project library (studies/pdf), with evidence
NEW = {
 "Balkhy 2018": dict(file="studies/pdf/S4351f33fb5a0__Chicago_4.pdf (6 pages; DOI 10.1002/rcs.1913 on page 1)",
   vals=["Yes", "Unclear", "Unclear", "Unclear", "Yes", "Yes", "Yes", "Yes"],
   ev=["p. 3: 'The patient is a 72-year-old male'",
       "p. 3: no history beyond the valve lesion, no dates or sequence before the operation (only 'In 2010 ... Milwaukee')",
       "p. 3: 'severe symptomatic aortic insufficiency'; symptoms and functional class not described",
       "p. 3: 'non-dilated aortic root', 'ejection fraction of 45%'; the test used before surgery and a risk score are not stated",
       "pp. 2-3: ports, cannulation, cardioplegia, robotic aortotomy, 3f stentless valve with running 4-0 Prolene, two-layer closure",
       "p. 3: 'discharged from the hospital in 7 days and at latest follow-up (36 months) he is doing well'",
       "p. 3: 'complicated by third-degree heart block, requiring a permanent pacemaker'",
       "pp. 4-5: 'Current issues and challenges for the future'; Conclusion"],
   note="Review article; the appraisal refers to the single totally robotic aortic valve replacement described on page 3 "
        "(the eight partly robotic cases and three fibroelastoma resections carry no patient data for this review)."),
 "Kitahara 2025b": dict(file="studies/pdf/Sddb1736348e6__Chicago_2.pdf (2 pages; DOI 10.1177/15569845241313465 on page 109)",
   vals=["Yes", "Unclear", "Unclear", "Yes", "Yes", "Yes", "Unclear", "Yes"],
   ev=["p. 109: 'Case 1 was a 72-year-old male ... Case 2 was a 66-year-old male'",
       "p. 109: comorbidities listed, but no sequence of events in time before the operation",
       "p. 109: symptoms or functional class at presentation not described",
       "p. 109: severe aortic insufficiency, ejection fraction, STS risk 1.386% (case 1); aortic valve area 0.82, mean gradient 40 mm Hg, STS 1.189% (case 2); LITA flows",
       "pp. 109-110: 'Surgical Technique' (two robotic carts, TECAB first, ports, femoral bypass, Perceval valve, two-layer closure)",
       "p. 109: extubation within 6 h, discharge POD3 and POD2, TTE at 1 month and at 42 months, follow-up 4 and 2 years",
       "p. 109: no complication reported and none explicitly excluded",
       "p. 110: 'Patients with LAD disease ... are ideal candidates'; 'In conclusion ...'"],
   note="Two patients; the appraisal refers to the report."),
 "Toubat 2026": dict(file="studies/pdf/Scad0a3a67161__toubat.pdf (7 pages; DOI 10.1016/j.jaccas.2026.108764 on page 1); same file as studies/inbox/LETTERATURA_3/toubat.pdf",
   vals=["Yes"] * 8,
   ev=["p. 1: 'A 74-year-old man'; p. 3: body surface area 1.83 m2",
       "pp. 1-2: history of presentation and past medical history; p. 2: 'Timeline of Case Events'",
       "pp. 1-2: worsening dyspnea to NYHA class II, exertional chest pain, vital signs, examination",
       "pp. 2-3: TTE (peak 91, mean 62 mm Hg, area 0.7 cm2, LVEF 70%), catheterization, annulus 383 mm2, STS-PROM 1.6%",
       "pp. 4-5: 'Management' (ports, cannulation, cardioplegia, aortotomy, guiding sutures, medium Perceval, closure)",
       "p. 5: 'Outcome and follow-up': discharge POD4, predischarge TTE, visit at 41 days, NYHA class I",
       "p. 5: 7-beat run of nonsustained ventricular tachycardia and transient ST-segment depressions; 'The remainder ... uncomplicated'",
       "p. 2: 'Take-home messages'"],
   note="One patient; robotic aortic valve replacement followed by staged PCI during the same admission."),
}
REVISED = {
 "Honda 2026": dict(file="studies/pdf/S315ca4228a7e__R0620_oa.pdf (5 pages; DOI 10.70352/scrj.cr.26-0336 on page 1)",
   vals=["Yes", "Yes", "Yes", "Yes", "Yes", "Yes", "Unclear", "Yes"],
   ev=["p. 2: 'A 61-year-old man'",
       "p. 2: type B dissection diagnosed '2 months earlier' and managed conservatively, then referral, operation, POD 6 and POD 20",
       "p. 2: 'progressive exertional dyspnea and fatigue'",
       "p. 2: TTE (severe regurgitation, LV end-systolic 44 mm, end-diastolic 63 mm), CT (sternovertebral distance 6.5 cm, annulus 20.8 x 24.6 mm)",
       "pp. 2-3: 'Surgical technique' (ports, cannulation, longitudinal aortotomy, 23-mm Epic Max, COR-KNOT, closure)",
       "p. 2: extubated within 5 h, TTE on POD 6 (LVEF 44%), discharged on POD 20 after prolonged rehabilitation",
       "pp. 1-2: 'without intraoperative complications'; postoperative events neither described nor explicitly excluded",
       "p. 4: 'Conclusions'"],
   note="Appraised on the abstract in V17; the open-access full text had been in the project library since extraction. "
        "Items 2 and 4 change from Unclear to Yes; the other six answers are unchanged."),
}
assert v17["Honda 2026"] != REVISED["Honda 2026"]["vals"]
changed_items = [i + 1 for i in range(8) if v17["Honda 2026"][i] != REVISED["Honda 2026"]["vals"][i]]
assert changed_items == [2, 4], changed_items

FINAL = {}
for n in NAMES:
    if n in NEW:
        FINAL[n] = NEW[n]["vals"]
    elif n in REVISED:
        FINAL[n] = REVISED[n]["vals"]
    else:
        FINAL[n] = v17[n]
assert len(FINAL) == 26 and all(all(v in ANS for v in x) for x in FINAL.values())

# text basis of each report (file found by DOI on its first page; see MANITOBA1_missing_case_reports_FINAL.md)
LIB = os.environ.get("PDF_LIBRARY", "pdf/")  # folder with the full-text PDFs (not distributed)
X64 = os.environ.get("EXTRA_PDF_FOLDER", "extra_pdfs/")  # private folder, not distributed
BASIS = {
 "Comas 2022": ("full text", LIB + "Sdba4e4ecdb3d__R0389_9551380_render.pdf"),
 "Darehzereshki 2025": ("full text", LIB + "S8aa5fc089520__R0545_oa.pdf"),
 "Pickering 2025": ("full text", LIB + "S2d84949c41c0__R0547_oa.pdf"),
 "Murtaza 2025": ("full text", LIB + "S208cde9198d2__R0558_oa.pdf"),
 "Ehtesham 2025": ("full text", X64 + "C004.pdf"),
 "Balkhy 2018": ("full text", LIB + "S4351f33fb5a0__Chicago_4.pdf"),
 "Kitahara 2025b": ("full text", LIB + "Sddb1736348e6__Chicago_2.pdf"),
 "Guy 2023": ("video abstract (meeting abstract)", "no local copy; journal supplement Innovations 2023;18(2 Suppl):13S"),
 "Toubat 2026": ("full text", LIB + "Scad0a3a67161__toubat.pdf"),
 "Honda 2026": ("full text", LIB + "S315ca4228a7e__R0620_oa.pdf"),
 "Folliguet 2004": ("full text", X64 + "R0028.pdf"), "Balkhy 2020": ("full text", X64 + "R0292.pdf"),
 "Wong 2022": ("full text", X64 + "R393.pdf"), "Ishikawa 2023": ("full text", X64 + "R0433.pdf"),
 "Arai 2024": ("full text", X64 + "R0489.pdf"), "Parkash 2025": ("full text", X64 + "R0552.pdf"),
 "Kitahara 2025c": ("full text", X64 + "R0553.pdf"), "Badhwar 2025a": ("full text", X64 + "R0554.pdf"),
 "Badhwar 2025b": ("full text", X64 + "R0555.pdf"), "Yang 2026": ("full text", X64 + "R0579.pdf (also C003.pdf)"),
 "Morales-Rey 2026": ("full text", X64 + "R0624.pdf"), "Varshney 2026": ("full text", X64 + "R0625.pdf"),
 "Toubat 2026b": ("full text", X64 + "TOUBAT.pdf (journal pre-proof)"), "Benedik 2026": ("full text", X64 + "R0632.pdf"),
 "Badhwar 2022": ("full text (online CTSNet item)", "no local copy; DOI 10.25373/ctsnet.19232997 resolves to figshare item 19232997 (checked 25 Nov 2026), page not readable by automated access"),
 "Grubjesic 2026": ("full text", X64 + "0626.pdf"),
}
assert set(BASIS) == set(NAMES)
n_full = sum(b[0].startswith("full text") for b in BASIS.values())
n_local = sum(not b[1].startswith("no local copy") for b in BASIS.values())
n_abs = sum(not b[0].startswith("full text") for b in BASIS.values())
CHECK["text basis"] = dict(full_text=n_full, abstract=n_abs, local_copy=n_local)
assert (n_full, n_abs, n_local) == (25, 1, 24)

# item-level frequencies (no per-report score)
freq = [(i + 1, ITEMS[i], *[sum(FINAL[n][i] == a for n in NAMES) for a in ANS]) for i in range(8)]
CHECK["item frequencies (Yes, No, Unclear, NA)"] = {f[1]: f[2:] for f in freq}
yes = {f[1]: f[2] for f in freq}
unclear = {f[1]: f[4] for f in freq}
assert yes["demographics"] == yes["intervention"] == yes["takeaway lessons"] == 25 and yes["adverse events"] == 10, yes
top_unclear = sorted(unclear, key=lambda k: -unclear[k])[:2]
assert set(top_unclear) == {"history and timeline", "adverse events"}, unclear

# ------------------------------------------------------------------ 3. workbooks
HB = Font(bold=True); WRAP = Alignment(wrap_text=True, vertical="top")
FILL = {"Yes": "E2EFDA", "No": "F8CBAD", "Unclear": "FFF2CC", "Not applicable": "EDEDED", "missing": "D9D9D9"}

def sheet(wb, title, header, rows, widths=None):
    ws = wb.create_sheet(title)
    ws.append(header)
    for c in ws[1]:
        c.font = HB; c.alignment = WRAP
    for r in rows:
        ws.append(list(r))
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = WRAP
            if isinstance(c.value, str) and c.value in FILL:
                c.fill = PatternFill("solid", fgColor=FILL[c.value])
    for i, w in enumerate(widths or [], start=1):
        ws.column_dimensions[openpyxl.utils.get_column_letter(i)].width = w
    ws.freeze_panes = "B2"
    return ws

def readme(wb, lines):
    ws = wb.active; ws.title = "README"
    for l in lines:
        ws.append([l])
    ws.column_dimensions["A"].width = 150
    for c in ws["A"]:
        c.alignment = Alignment(wrap_text=True, vertical="top")
    ws["A1"].font = Font(bold=True, size=12)

meta = {n: REV["AppraiserA"][1][n] for n in NAMES}
wb = openpyxl.Workbook()
readme(wb, [
 "MANITOBA1: JBI critical appraisal checklist for case reports (8 items), final item-level appraisal of the 26 case reports",
 f"Version of {DATE}. Built by build_case_reports_final.py; nothing typed by hand in this workbook.",
 "WHO APPRAISED: the language model (Claude, Anthropic), for all 26 reports. This appraisal has NOT been verified by the two "
 "human appraisers (Appraiser A, Appraiser B): their case-report workbooks were returned blank (0 of 208 items each, "
 "see MANITOBA1_JBI_case_reports_adjudication.xlsx). Do not describe these answers as human or consensus answers.",
 "SOURCE OF THE ANSWERS: 22 reports as published in Supplementary Table S12b of Supplement V17 (unchanged); Honda 2026 "
 "appraised again on the full text (items 2 and 4: Unclear to Yes); Balkhy 2018, Kitahara 2025b and Toubat 2026 appraised "
 "for the first time on the full text held in the project library. Page evidence for these four is in sheet 'Evidence'. "
 "No page-level evidence file exists for the 22 carried over from V17.",
 f"TEXT BASIS: {n_full} on the full text ({n_local} with a local copy; Badhwar 2022 read on the online CTSNet item), "
 f"{n_abs} on a video abstract (Guy 2023).",
 "No aggregate or per-report score is calculated: the item-level answers are the result. Sheet 'Item frequencies' counts "
 "answers per item across reports, as reported in the manuscript.",
 "Items: 1 demographics; 2 history and timeline; 3 condition at presentation; 4 diagnostic tests and results; "
 "5 intervention; 6 condition after the intervention; 7 adverse events; 8 takeaway lessons.",
])
sheet(wb, "Final item-level", ["Report", "DOI", "Design", "Patients", "Source of the report", "Text basis", "Copy used",
      *[f"Item {i}" for i in range(1, 9)], "Appraised by", "Status vs Supplement V17", "Human verification"],
      [(n, meta[n]["doi"], meta[n]["design"], meta[n]["patients"], meta[n]["source"], BASIS[n][0], BASIS[n][1],
        *FINAL[n], "language model",
        "new (full text)" if n in NEW else ("revised: items 2 and 4" if n in REVISED else "unchanged"),
        "not verified (reviewer workbooks blank)") for n in NAMES],
      [18, 30, 18, 12, 18, 18, 45] + [9] * 8 + [14, 18, 22])
sheet(wb, "Item frequencies", ["Item", "Question (short)", "Yes", "No", "Unclear", "Not applicable", "Reports"],
      [(*f, 26) for f in freq], [6, 32, 8, 8, 9, 14, 9])
ev_rows = []
for src in (NEW, REVISED):
    for n, d in src.items():
        for i in range(8):
            ev_rows.append((n, i + 1, ITEMS[i], d["vals"][i], d["ev"][i],
                            v17[n][i] if n in v17 else "not appraised in V17", d["file"], d["note"]))
sheet(wb, "Evidence", ["Report", "Item", "Question (short)", "Answer", "Evidence (page)", "Answer in V17", "File", "Note"],
      ev_rows, [16, 6, 26, 10, 70, 18, 45, 45])
F1 = os.path.join(OUT, "MANITOBA1_JBI_case_reports_FINAL.xlsx")
wb.save(F1)

wa = openpyxl.Workbook()
readme(wa, [
 "MANITOBA1: JBI case reports, human assessments and adjudication (audit trail)",
 f"Version of {DATE}. Computed by build_case_reports_final.py from the two reviewer workbooks, read cell by cell "
 "(values, not cached formulas). The original files are copied unchanged in originals/ with their MD5 checksums.",
 f"RESULT: AppraiserA completed {completeness['AppraiserA']['completed']} of {completeness['AppraiserA']['total cells']} item cells; "
 f"Appraiser B completed {completeness['Appraiser B']['completed']} of {completeness['Appraiser B']['total cells']}. "
 f"Reports assessed by both reviewers: {CHECK['reports assessed by both reviewers']}. Paired ratings: {p_all}. "
 "Agreement, disagreements and percentage agreement cannot be computed, and there is no discrepancy to adjudicate.",
 "The two workbooks are the blank templates created on 24 November 2026 (identical in every cell except the appraiser "
 "name). The workbooks the reviewers returned on 23 to 25 November 2026 (MANITOBA1_RoB_AppraiserA_COMPLETE.xlsx, "
 "MANITOBA1_RoB_AppraiserB_returned.xlsx) cover the 15 case series and the two comparative reports and state that the "
 "case reports were not appraised. No other copy was found on the Desktop, in Downloads, in the project or in e-mail.",
 "WHEN THE FILES COME BACK: replace the two files in originals/ and rerun the script; every sheet below is recomputed. "
 "Discrepancies are then adjudicated against the original report with page and rationale in sheet 'Adjudication log'; "
 "an adjudication made with the language model must not be described as reviewer consensus unless the reviewers approve it.",
])
comp_rows = [(k, *[completeness[k][a] for a in ANS], completeness[k]["missing"], completeness[k]["invalid"],
              completeness[k]["completed"], completeness[k]["total cells"], completeness[k]["reports fully completed"])
             for k in REV]
sheet(wa, "Completeness", ["Reviewer", *ANS, "Missing", "Invalid", "Completed cells", "Total cells", "Reports fully completed"],
      comp_rows, [12, 8, 8, 9, 14, 9, 9, 15, 11, 22])
sheet(wa, "Comparison matrix", ["Report", "Item", "Question (short)", "AppraiserA", "Appraiser B", "Comparison", "Language model (not adjudication)"],
      [(m[0], m[1], ITEMS[m[1] - 1], m[2], m[3], m[4], FINAL[m[0]][m[1] - 1]) for m in matrix], [18, 6, 28, 10, 10, 24, 22])
sheet(wa, "Agreement", ["Item", "Question (short)", "Paired ratings", "Agreements", "Disagreements", "Percentage agreement"],
      agreement + [("All", "all items", p_all, ag_all, p_all - ag_all, f"{100 * ag_all / p_all:.1f}%" if p_all else "not computable")],
      [6, 30, 14, 12, 14, 20])
adj = [(m[0], m[1], m[2], m[3], "", "", "", "") for m in matrix if m[4] == "disagree"]
if not adj:
    adj = [("none", "", "", "", "No discrepancy exists: no item was completed by either reviewer.", "", "", "")]
sheet(wa, "Adjudication log", ["Report", "Item", "AppraiserA", "Appraiser B", "Proposed answer", "Evidence (page)", "Rationale", "Decided by"],
      adj, [18, 6, 10, 10, 40, 40, 40, 18])
for k, (wbr, _) in REV.items():
    src = wbr["JBI case reports"]
    ws = wa.create_sheet(f"Original {k}")
    for row in src.iter_rows():
        ws.append([c.value for c in row])
    ws.append([]); ws.append([f"Verbatim copy (values and formulas) of sheet 'JBI case reports' of {REVIEWERS[k]}"])
sheet(wa, "Checksums", ["File", "MD5", "Role"],
      [(f, md5(os.path.join(ORIG, f)), "reviewer original, unchanged") for f in sorted(os.listdir(ORIG)) if f.endswith(".xlsx")] +
      [(f, md5(os.path.join(INP, f)), "input copy, unchanged") for f in sorted(os.listdir(INP))], [48, 36, 30])
F2 = os.path.join(OUT, "MANITOBA1_JBI_case_reports_adjudication.xlsx")
wa.save(F2)

# ------------------------------------------------------------------ 4. text changes (exact, applied inside the runs)
def replace_in_paragraph(p, old, new):
    runs = p.runs
    full = "".join(r.text for r in runs)
    if full.count(old) != 1:
        return False
    s = full.index(old); e = s + len(old)
    pos, first = 0, None
    for r in runs:
        a, b = pos, pos + len(r.text)
        if first is None and a <= s < b or (first is None and s == b == e):
            first = r
            r.text = r.text[: s - a] + new + (r.text[e - a:] if e <= b else "")
        elif first is not None and a < e:
            r.text = r.text[e - a:] if e < b else ""
        pos = b
    return "".join(r.text for r in p.runs) == full[:s] + new + full[e:]

def all_paragraphs(d):
    yield from d.paragraphs
    for t in d.tables:
        for row in t.rows:
            for c in row.cells:
                yield from c.paragraphs

CHANGES = []
def apply(d, label, where, old, new):
    hits = [p for p in all_paragraphs(d) if old in "".join(r.text for r in p.runs)]
    uniq = {id(p._p): p for p in hits}
    assert len(uniq) == 1, f"{label}: old text found in {len(uniq)} paragraphs"
    assert replace_in_paragraph(list(uniq.values())[0], old, new), f"{label}: replacement failed"
    CHANGES.append(dict(id=label, document=where, old=old, new=new))

MAN = docx.Document(os.path.join(INP, "MANITOBA1_EHJ_Manuscript_V19.docx"))
apply(MAN, "M1", "Manuscript, Methods, Risk of bias",
      "The eight-item checklist for case reports was applied by the language model to 23 of the 26 reports (21 on the full text, two on an abstract); three lacked text (Supplementary Table S12b). Confirmation by the two appraisers is pending.",
      "The eight-item checklist for case reports was applied by the language model to all 26 reports (25 on the full text, one on a video abstract; Supplementary Table S12b); the two appraisers have not verified this appraisal.")
apply(MAN, "M2", "Manuscript, Results, Risk of bias",
      "Among the 23 case reports, demographics, intervention and lessons were clearly described in 22 each, and adverse events in eight (Supplementary Table S12b).",
      "Among the 26 case reports, demographics, intervention and lessons were clearly described in 25 each, and adverse events in 10 (Supplementary Table S12b).")
apply(MAN, "M3", "Manuscript, Discussion, Strengths and limitations",
      "adverse events were described in only eight of 23 case reports",
      "adverse events were described in only 10 of 26 case reports")
apply(MAN, "M4", "Manuscript, Acknowledgements",
      "The appraisal of the case reports was made by the language model and awaits their confirmation.",
      "The case reports were appraised by the language model only, and the two appraisers have not verified this appraisal.")

apply(SUP, "S1", "Supplement, Supplementary Methods (extraction and checking, division of the work)",
      "the appraisal of the case reports was made by the language model and awaits their confirmation.",
      "the case reports were appraised by the language model only, and the two reviewers have not verified this appraisal.")
apply(SUP, "S2", "Supplement, Supplementary Methods (risk of bias)",
      "The JBI checklist for case reports (8 items) was applied to 23 of the 26 eligible case reports by the language model, from the full text for 21 reports and from the abstract for two (Guy 2023; Honda 2026) (Supplementary Table S12b); confirmation by the two appraisers and appraisal of the other three reports, for which no text was available (Balkhy 2018; Kitahara 2025b; Toubat 2026), are pending.",
      "The JBI checklist for case reports (8 items) was applied to all 26 eligible case reports by the language model, from the full text for 25 reports and from the video abstract for one (Guy 2023) (Supplementary Table S12b). The full texts of Balkhy 2018, Kitahara 2025b, Toubat 2026 and Honda 2026 had been held in the project library since the extraction; these four were appraised on the full text on 25 November 2026. The two appraisers did not appraise the case reports, and the appraisal by the language model has not been verified by them.")
apply(SUP, "S3", "Supplement, title of Supplementary Table S12b",
      "Appraisal of 23 case reports with the Joanna Briggs Institute checklist for case reports (item level)",
      "Appraisal of 26 case reports with the Joanna Briggs Institute checklist for case reports (item level)")
apply(SUP, "S4", "Supplement, footnote of Supplementary Table S12b",
      "except Guy 2023 (video abstract) and Honda 2026 (abstract), which were appraised on the abstract and could not be rated higher than the abstract allows;",
      "except Guy 2023 (video abstract), which was appraised on the abstract and could not be rated higher than the abstract allows;")
apply(SUP, "S5", "Supplement, footnote of Supplementary Table S12b",
      "Confirmation by the two appraisers is pending. The other three eligible case reports (Balkhy 2018, Kitahara 2025b, Toubat 2026) are not yet appraised.",
      "Balkhy 2018, Kitahara 2025b and Toubat 2026 were appraised on the full text on 25 November 2026, and Honda 2026 was appraised again on the full text (items 2 and 4 changed from Unclear to Yes); for Balkhy 2018 the appraisal refers to the one totally robotic aortic valve replacement described, and Kitahara 2025b describes two patients. The appraisal has not been verified by the two appraisers.")

# Table S12b rows: Honda 2026 revised, three rows added (cloned from an existing row, so the format is kept)
def set_row(row, vals):
    for c, v in zip(row.cells, vals):
        p = c.paragraphs[0]
        p.runs[0].text = v
        for r in p.runs[1:]:
            r.text = ""
hon = [r for r in S12B.rows[1:] if r.cells[0].text.strip() == "Honda 2026"][0]
before = [c.text.strip() for c in hon.cells]
set_row(hon, ["Honda 2026", *REVISED["Honda 2026"]["vals"]])
CHANGES.append(dict(id="S6", document="Supplement, Supplementary Table S12b, row Honda 2026",
                    old=" | ".join(before), new=" | ".join(["Honda 2026", *REVISED["Honda 2026"]["vals"]])))
last = S12B.rows[-1]._tr
for n in ("Balkhy 2018", "Kitahara 2025b", "Toubat 2026"):
    tr = copy.deepcopy(last)
    last.addnext(tr); last = tr
    set_row(S12B.rows[-1], [n, *NEW[n]["vals"]])
    CHANGES.append(dict(id="S7", document="Supplement, Supplementary Table S12b, row added at the end",
                        old="(none)", new=" | ".join([n, *NEW[n]["vals"]])))
rows_now = {r.cells[0].text.strip(): [c.text.strip() for c in r.cells[1:]] for r in S12B.rows[1:]}
assert rows_now == FINAL, "Table S12b differs from the final appraisal"

# checklists
def xl_change(fn, sheetname, cell, old, new, label):
    wbx = openpyxl.load_workbook(os.path.join(INP, fn))
    ws = wbx[sheetname] if sheetname else wbx.active
    assert ws[cell].value == old, (label, ws[cell].value)
    ws[cell].value = new
    CHANGES.append(dict(id=label, document=f"{fn}, {ws.title}, cell {cell}", old=old, new=new))
    return wbx
P = "MANITOBA1_PRISMA2020_checklist_V19.xlsx"
wbp = openpyxl.load_workbook(os.path.join(INP, P)); wsp = wbp["PRISMA 2020 checklist"]
for cell, new, label in (
    ("D13", "Reported for case series and comparative reports (two non-author appraisers); case reports appraised by the language model (all 26: 25 on the full text, one on a video abstract); not verified by the appraisers", "C1"),
    ("D26", "Reported for case series and comparative reports; case reports in Supplement Table S12b (26 of 26, appraised by the language model)", "C2")):
    CHANGES.append(dict(id=label, document=f"{P}, PRISMA 2020 checklist, cell {cell}", old=wsp[cell].value, new=new))
    wsp[cell].value = new
wbm = xl_change("MANITOBA1_MOOSE_checklist.xlsx", None, "D20",
                "Two non-author appraisers; JBI checklists and ROBINS-I; no blinding; no stratification or regression on quality",
                "Two non-author appraisers (JBI checklist for case series, ROBINS-I); case reports appraised by the language model with the JBI checklist for case reports, not verified by the appraisers; no blinding; no stratification or regression on quality",
                "C3")

MAN.save(os.path.join(OUT, "MANITOBA1_EHJ_Manuscript_V19_case_reports.docx"))
SUP.save(os.path.join(OUT, "MANITOBA1_EHJ_Supplement_V17_case_reports.docx"))
wbp.save(os.path.join(OUT, "MANITOBA1_PRISMA2020_checklist_V19_case_reports.xlsx"))
wbm.save(os.path.join(OUT, "MANITOBA1_MOOSE_checklist_case_reports.xlsx"))

# ------------------------------------------------------------------ 5. controls on the written files
def text_of(path):
    d = docx.Document(path)
    return "\n".join("".join(r.text for r in p.runs) for p in all_paragraphs(d))
mt = text_of(os.path.join(OUT, "MANITOBA1_EHJ_Manuscript_V19_case_reports.docx"))
st = text_of(os.path.join(OUT, "MANITOBA1_EHJ_Supplement_V17_case_reports.docx"))
for t, name in ((mt, "manuscript"), (st, "supplement")):
    for never in ("23 of the 26", "three lacked text", "awaits their confirmation", "are not yet appraised",
                  "no text was available", "Confirmation by the two appraisers is pending", "eight of 23", "—"):
        assert never not in t, f"{name}: still contains {never!r}"
old_m = text_of(os.path.join(INP, "MANITOBA1_EHJ_Manuscript_V19.docx"))
old_s = text_of(os.path.join(INP, "MANITOBA1_EHJ_Supplement_V17.docx"))
import difflib
def changed_paragraphs(a, b):
    return sum(1 for x in difflib.ndiff(a.split("\n"), b.split("\n")) if x.startswith("+ "))
CHECK["manuscript paragraphs changed"] = changed_paragraphs(old_m, mt)
CHECK["supplement paragraphs changed (incl. table cells)"] = changed_paragraphs(old_s, st)
wc = lambda s: len(re.sub(r"\([^)]*\)", " ", s).split())
CHECK["manuscript word change (changed passages, parentheses excluded)"] = sum(
    wc(c["new"]) - wc(c["old"]) for c in CHANGES if c["id"] in ("M1", "M2", "M3"))
json.dump(dict(changes=CHANGES, checks=CHECK), open(os.path.join(OUT, "exact_text_changes.json"), "w", encoding="utf-8"),
          indent=1, ensure_ascii=False, default=str)
print(json.dumps(CHECK, indent=1, default=str))
print("changes:", len(CHANGES))
