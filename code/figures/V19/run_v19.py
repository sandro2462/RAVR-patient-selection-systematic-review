"""MANITOBA1 ravr_selection, Manuscript V19: final corrections of Figures 1, 2, 3 and of the graphical abstract.
Draws into out/, compares every number with the previous values CSV files, runs the assertions of the prompt
(PROMPT_Code_Figures_V19_FINAL.md, section 5), writes the alt texts and builds 13_Figures_V19_final.zip.
No value is computed here: numbers are read from the data file, the values CSV files and the figures."""
import csv, json, os, re, subprocess, sys, zipfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "pack"))
import make_figures as m
if not m.ARIAL:
    sys.exit("STOP: Arial not found in %s (set ARIAL_DIR), figures not drawn" % m.FONT_DIR)
OUT, PREV = os.path.join(HERE, "out"), os.path.join(HERE, "previous")
os.makedirs(OUT, exist_ok=True)
D = json.load(open(os.path.join(HERE, "pack", "faseD_figure_data_v3.json"), encoding="utf-8"))["Z_figure_data"]
FAIL = []

def need(cond, msg):
    if not cond:
        FAIL.append(msg); print("   FAILED:", msg)

# ---------------------------------------------------------------- draw
prob = m.figure_1(D, OUT) + m.figure_2(D, OUT) + m.figure_3(D, OUT, dpi=600, tiff=False)
need(not prob, "overlap or size check of Figures 1 to 3: %s" % prob)
r = subprocess.run([sys.executable, "-I", "-B", os.path.join(HERE, "ga", "make_ga.py"), OUT, "--require-arial"])
need(r.returncode == 0, "graphical abstract: automatic control failed")

# ---------------------------------------------------------------- 1. values: every number equal to the previous version
def is_num(v):
    try:
        float(v); return True
    except ValueError:
        return False

print("\n== value diff (new against previous values CSV)")
TOTAL_DIFF = 0
for name in ("Figure_1", "Figure_2", "Figure_3", "Graphical_Abstract_EHJ"):
    rd = lambda fn: list(csv.reader(open(fn, newline="", encoding="utf-8")))
    new, old = rd(os.path.join(OUT, name + "_values.csv")), rd(os.path.join(PREV, name + "_values.csv"))
    need(new[0] == old[0], name + ": header differs")
    wording, ndiff, added = [], 0, []
    oi = 0
    for row in new[1:]:
        if oi < len(old) - 1:
            o = old[1 + oi]
            if len(o) == len(row) and all((a == b) if is_num(a) or is_num(b) else True for a, b in zip(o, row)):
                for a, b in zip(o, row):
                    if a != b and not (is_num(a) or is_num(b)):
                        wording.append((a, b))
                oi += 1
                continue
        added.append(row)
    missing = old[1 + oi:]
    ndiff = len(missing)
    # a new row is accepted only if it is the 3.5 of the graphical abstract (drawn in V19, read from the data file)
    for a in added:
        ok = name == "Graphical_Abstract_EHJ" and "three trials that report cardiac death" in a[1]
        if not ok:
            ndiff += 1
    TOTAL_DIFF += ndiff
    print(f"{name}: {len(old) - 1} previous rows, {oi} with every number identical, numeric differences: {ndiff}")
    for a, b in wording:
        print(f"    wording only: {a!r} -> {b!r}")
    for a in added:
        print(f"    row added in V19 (not a change of a previous value): {a}")
    for a in missing:
        print(f"    previous row missing or changed: {a}")
need(TOTAL_DIFF == 0, "value diff is not zero")
alt = D["figure_3"]["for_the_legend_expectation_from_the_three_trials_reporting_cardiac_death"]["noncardiac"]["expected"]
ga_rows = list(csv.reader(open(os.path.join(OUT, "Graphical_Abstract_EHJ_values.csv"), encoding="utf-8")))
need([x for x in ga_rows if "three trials" in x[1]][0][3] == repr(alt) or float([x for x in ga_rows if "three trials" in x[1]][0][3]) == alt,
     "3.5 of the graphical abstract not read from the data file")

# ---------------------------------------------------------------- 2. strings present and absent, em dash
import pymupdf
def texts(name):
    t = open(os.path.join(OUT, name + ".svg"), encoding="utf-8").read()
    svg = " ".join(re.findall(r">([^<]*)</text>", t)) + " " + " ".join(re.findall(r"<!-- ([^>]*) -->", t))
    pdf = pymupdf.open(os.path.join(OUT, name + ".pdf"))[0].get_text()
    return svg, pdf, t
ALLT = {}
for name in ("Figure_1", "Figure_2", "Figure_3", "Graphical_Abstract_EHJ"):
    svg, pdf, raw = texts(name)
    ALLT[name] = (svg + " " + pdf.replace("\n", " "), raw)
joined = " ".join(v[0] for v in ALLT.values())
print("\n== strings")
for s_ in ("65% in an illustrative scenario", "Kitahara 2025a", "Who is selected", "Operative mortality"):
    where = [k for k, v in ALLT.items() if s_ in re.sub(r"\s+", " ", v[0])]
    print(f"present  {s_!r}: {where}"); need(where, "missing: " + s_)
for s_ in ("by estimate", "Chicago (Kitahara 2025)", "Mostly surgical candidates", "Mortality as in selected surgery"):
    where = [k for k, v in ALLT.items() if s_ in v[0] or s_ in v[1]]
    csvhit = [f for f in os.listdir(OUT) if f.endswith((".csv", ".txt")) and s_ in open(os.path.join(OUT, f), encoding="utf-8").read()]
    print(f"absent   {s_!r}: figures {where or 'none'}, csv/txt {csvhit or 'none'}"); need(not where and not csvhit, "still present: " + s_)
# the 65% label is split over two lines in Figure 1B: the PDF text keeps the two lines next to each other
need("(65% in an illustrative scenario)" in ALLT["Figure_1"][0], "Figure 1B: scenario text")
for must in ("43 publications, 1066 patients", "2722", "Published: 367 to 425 unique patients", "13% to 16% of the number needed"):
    need(must in ALLT["Graphical_Abstract_EHJ"][0], "graphical abstract lacks " + must)
for never in ("Key Question", "Key Finding", "Take-home"):
    need(never not in ALLT["Graphical_Abstract_EHJ"][0], "graphical abstract contains " + never)
need("Outcomes after RAVR are compatible with those of selected surgical patients;" in ALLT["Graphical_Abstract_EHJ"][0]
     and "the advantage over TAVI cannot be separated from differences between the patients." in ALLT["Graphical_Abstract_EHJ"][0],
     "banner text changed")

# ---------------------------------------------------------------- 3. Figure 3C: markers and intervals inside the axes
print("\n== Figure 3C (mm from the left frame, mm from the right frame, inside)")
for c in m.CHECK_3C:
    print("  ", c[0], float(c[1]), float(c[2]), bool(c[3]))
need(len(m.CHECK_3C) == 4 and all(c[3] for c in m.CHECK_3C), "Figure 3C: a marker or interval touches the frame")
# the same in the PNG: no teal pixel on or just left of the frame of panel C (axes at 141 mm from the left, 25 to 84 mm up)
from PIL import Image
import numpy as np
im = np.asarray(Image.open(os.path.join(OUT, "Figure_3.png")).convert("RGB")).astype(int)
dpmm = 600 / 25.4; Hpx = im.shape[0]
x_sp = int(round(141 * dpmm)); y0, y1 = int(Hpx - 84 * dpmm), int(Hpx - 25 * dpmm)
cols = im[y0:y1, x_sp - 8:x_sp + 3]
teal = (abs(cols[..., 0] - 0x23) < 40) & (abs(cols[..., 1] - 0x86) < 40) & (abs(cols[..., 2] - 0x7B) < 40)
print("   PNG: teal pixels within 0.13 mm of the left frame of panel C:", int(teal.sum()))
need(int(teal.sum()) == 0, "Figure 3C PNG: a marker touches the frame")
print("   x axis of panel C:", m.XLO_3C, "to", int(np.ceil(100 * max(r["hi"] for r in D["figure_3"]["panel_c_noncardiac_mortality_1y"]) / 5) * 5),
      "| PARTNER 3 drawn at", 100 * [r for r in D["figure_3"]["panel_c_noncardiac_mortality_1y"] if r["label"].startswith("PARTNER 3")][0]["p"])

# ---------------------------------------------------------------- 4. em dash, legend, alt texts
leg = open(os.path.join(HERE, "ga", "legend_V19.txt"), encoding="utf-8").read().strip()
WORDS = len(leg.split())
print("\n== legend of the graphical abstract: %d words (cap 80)" % WORDS)
need(WORDS <= 80, "legend has %d words, over 80" % WORDS)

ALT_SRC = "MANITOBA1_EHJ_Manuscript_V19.docx"
ALT = {
 "Figure 1": "Three panels. A: bar chart; of 151 surgical aortic valve replacements, 50 were robotic and 101 were not, most often because of concomitant coronary or aortic surgery (43) or an emergency or high-risk condition (22). B: dot plot; at least 50% of robotic patients were younger than 70 years, 45% had a bicuspid or unicuspid valve, 39% regurgitation of grade 3+ or 4+, 27% a mechanical prosthesis, 17% a concomitant procedure and 14% no severe stenosis. C: robotic cohorts have median ages of 66 and 67 years, below the 70-year line; the TAVI arms of the trials have mean ages from 71.1 to 83.6 years.",
 "Figure 2": "Forest plot on a logarithmic axis. Robotic cohorts: observed to expected ratio 0.46, interval 0.06-1.66. Surgical arms of the randomized trials: between 0.38 and 1.20, together 0.59 (0.49-0.71). Transcatheter arms: between 0.21 and 0.73, together 0.47 (0.38-0.58). The robotic interval contains the values of the surgical and of the transcatheter arms.",
 "Figure 3": "Three panels. A: 1-year mortality in randomized arms rises from about 2% to 4% at low risk to about 19% to 22% at high risk; the robotic group is at 1.4% against 6.2% expected, and the TAVI group at 12.5% against 5.6% expected. B: in the TAVI group cardiac deaths were four against 5.3 expected and deaths not attributed to cardiac causes 14 against 2.8 expected (3.5 with the three trials that report cardiac death). C: mortality not attributed to cardiac causes was 9.7% in the TAVI group against 0.2%, 5.2% and 10.6% in the low-risk, intermediate-risk and high-risk trials.",
}
# alt text of the graphical abstract: new in V19 (none existed); every number is taken from its values CSV
g = {row[1]: row for row in ga_rows[1:]}
P = lambda v, d=1: f"{100 * float(v):.{d}f}%"
F2 = lambda v: f"{float(v):.2f}"
p1 = [g[k] for k in ("Bicuspid or unicuspid valve", "Aortic regurgitation grade 3+ or 4+", "Mechanical prosthesis",
                     "Concomitant procedure", "No severe aortic stenosis")]
k2 = [k for k in g if k.startswith(("RAVR,", "SAVR arms,", "TAVI arms,"))]
c4, n4 = g["Cardiac"], g["Not attributed to cardiac causes"]
n4b = [r_ for r_ in ga_rows[1:] if "three trials" in r_[1]][0]
need_, lo3, hi3 = g["patients needed to show a halving"][2:5]
ALT["Graphical abstract"] = (
 f"Four panels and a closing statement. 1, Who is selected: at least {P(g['younger than 70 years, lower bound'][2], 0)} of 300 consortium patients "
 f"were younger than 70 years; {P(p1[0][2])} had a bicuspid or unicuspid valve, {P(p1[1][2])} regurgitation of grade 3+ or 4+, "
 f"{P(p1[2][2])} a mechanical prosthesis, {P(p1[3][2])} a concomitant procedure and {P(p1[4][2])} no severe stenosis. "
 f"2, Operative mortality: ratio of observed to expected deaths {F2(g[k2[0]][2])} ({F2(g[k2[0]][3])}-{F2(g[k2[0]][4])}) after RAVR, "
 f"{F2(g[k2[1]][2])} ({F2(g[k2[1]][3])}-{F2(g[k2[1]][4])}) in the surgical arms and {F2(g[k2[2]][2])} ({F2(g[k2[2]][3])}-{F2(g[k2[2]][4])}) "
 f"in the transcatheter arms of randomized trials; ratio of RAVR to the surgical arms {F2(g['ratio RAVR to SAVR arms'][2])} "
 f"({F2(g['ratio RAVR to SAVR arms'][3])}-{F2(g['ratio RAVR to SAVR arms'][4])}). "
 f"3: {need_} patients would be needed in a single series to show a halving of operative mortality; {lo3} to {hi3} unique patients "
 f"have been published, 13% to 16% of that number. "
 f"4: in 144 matched pairs, mortality at 1 year was {P(g['RAVR group deaths at 1 year'][2])} after RAVR and "
 f"{P(g['TAVI group deaths at 1 year'][2])} after TAVI; of the 18 deaths after TAVI, {c4[2]} were cardiac against "
 f"{float(c4[3]):.1f} expected and {n4[2]} were not attributed to cardiac causes against {float(n4[3]):.1f} to {float(n4b[3]):.1f} expected. "
 "The closing statement reads: outcomes after RAVR are compatible with those of selected surgical patients; "
 "the advantage over TAVI cannot be separated from differences between the patients.")
need("13% to 16%" in ALLT["Graphical_Abstract_EHJ"][0], "13% to 16% not in the figure")
with open(os.path.join(OUT, "alt_texts_Figures_1_3_and_Graphical_Abstract_V19.txt"), "w", encoding="utf-8") as f:
    f.write("ALT TEXTS, Manuscript V19 (25 November 2026)\n\n")
    f.write(f"Figures 1 and 2: as in {ALT_SRC}, unchanged. Figure 3: as in {ALT_SRC}, with the expectation from the three trials "
            "that report cardiac death added in panel B. Graphical abstract: new (none existed); numbers read from "
            "Graphical_Abstract_EHJ_values.csv; to be checked by the PI.\n\n")
    for k, v in ALT.items():
        f.write(f"{k.upper()}\nAlt text\n{v}\n\n")

EM = 0
for fn in os.listdir(OUT):
    if fn.endswith((".csv", ".svg", ".txt")):
        EM += open(os.path.join(OUT, fn), encoding="utf-8").read().count("—")
    if fn.endswith(".pdf"):
        EM += pymupdf.open(os.path.join(OUT, fn))[0].get_text().count("—")
EM += sum(v.count("—") for v in ALT.values()) + leg.count("—")
print("\n== em dash count:", EM); need(EM == 0, "em dash found")

# ---------------------------------------------------------------- 5. fonts, sizes, resolution
print("\n== fonts, sizes, resolution")
for name in ("Figure_1", "Figure_2", "Figure_3", "Graphical_Abstract_EHJ"):
    d = pymupdf.open(os.path.join(OUT, name + ".pdf")); pg = d[0]
    fonts = [(f_[3].split("+")[-1], f_[1], bool(d.extract_font(f_[0])[3])) for f_ in pg.get_fonts(full=True)]
    need(all(f_[2] for f_ in fonts) and all(f_[1] in ("ttf", "TrueType") for f_ in fonts), name + ": a font is not embedded as TrueType")
    svg = ALLT[name][1]; ntext = svg.count("<text"); need(ntext > 0 and "<path id=\"DejaVu" not in svg, name + ": SVG text not as text")
    im_ = Image.open(os.path.join(OUT, name + ".png"))
    dpi = tuple(round(x_) for x_ in im_.info.get("dpi", (0, 0))); need(dpi == (600, 600), name + ": PNG not at 600 ppi")
    line = (f"{name}: PDF {pg.rect.width * 25.4 / 72:.1f} x {pg.rect.height * 25.4 / 72:.1f} mm, fonts {sorted(set(fonts))}; "
            f"SVG {ntext} text elements; PNG {im_.size[0]} x {im_.size[1]} px at {dpi[0]} ppi")
    if name.startswith("Graphical"):
        ti = Image.open(os.path.join(OUT, name + ".tiff"))
        tdpi = tuple(round(x_) for x_ in ti.info.get("dpi", (0, 0))); need(tdpi == (600, 600), "GA TIFF not at 600 ppi")
        line += f"; TIFF {ti.size[0]} x {ti.size[1]} px at {tdpi[0]} ppi"
    print(line)

# ---------------------------------------------------------------- zip
if FAIL:
    print("\nASSERTIONS FAILED (%d):" % len(FAIL)); [print("  ", f_) for f_ in FAIL]
    sys.exit(1)
ZIP = os.path.join(HERE, "13_Figures_V19_final.zip")
keep = [f_ for f_ in sorted(os.listdir(OUT)) if f_.endswith((".pdf", ".svg", ".png", "_values.csv", ".txt"))
        or f_ == "Graphical_Abstract_EHJ.tiff"]
with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
    for f_ in keep:
        z.write(os.path.join(OUT, f_), f_)
print("\nALL ASSERTIONS PASSED; zip:", ZIP, "|", len(keep), "files")
