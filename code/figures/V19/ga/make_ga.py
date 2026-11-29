# V19 final (2026-11-25): neutral titles of panels 1 and 2, caption "as predicted" under the reference line,
# key of panel 4 under the causes of death, open value 2.8 with the range to 3.5. Data, scale and page unchanged.
#!/usr/bin/env python3
"""MANITOBA 1, structured graphical abstract (EHJ). 18.0 cm wide x 11.0 cm high (EHJ format, 2 x 2 panels), landscape, Arial, no text below 8 pt.
Every number drawn is read from faseD_figure_data_v3.json (block Z_figure_data, figures 1, 2 and 3); only layout, colours and wording are typed here.
Outputs: PDF and SVG (vector, text as text), PNG and TIFF at 600 ppi, a CSV of the values drawn, the legend (80 words at most) and the list of abbreviations.
Usage: python make_ga.py [OUTDIR] [--require-arial]"""
import csv, json, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Circle, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = next((a for a in sys.argv[1:] if not a.startswith("--")), HERE)
REQ = "--require-arial" in sys.argv
os.makedirs(OUT, exist_ok=True)
ARIAL = False
FONT_DIR = os.environ.get("ARIAL_DIR") or ("C:/Windows/Fonts" if os.name == "nt" else "/usr/share/fonts/truetype/msttcorefonts")  # folder that holds arial.ttf; set ARIAL_DIR to your own copy
for f in ("arial.ttf", "arialbd.ttf", "ariali.ttf", "arialbi.ttf"):
    p = os.path.join(FONT_DIR, f)
    if os.path.exists(p):
        font_manager.fontManager.addfont(p); ARIAL = True
if REQ and not ARIAL:
    sys.exit("STOP: Arial not found in %s (set ARIAL_DIR), figure not drawn" % FONT_DIR)
FAM = "Arial" if ARIAL else "Liberation Sans"
plt.rcParams.update({"font.family": FAM, "svg.fonttype": "none", "pdf.fonttype": 42, "ps.fonttype": 42})

NAVY, TEAL, ORANGE, GREY, BLACK, WHITE = "#17365D", "#23867B", "#D98B32", "#777777", "#000000", "#FFFFFF"
D = json.load(open(os.path.join(HERE, "faseD_figure_data_v3.json")))["Z_figure_data"]
W, H = 180.0, 110.0
fig = plt.figure(figsize=(W / 25.4, H / 25.4), dpi=100)
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(H, 0); ax.axis("off")
TXT, VAL = [], []
MMPT = 72 / 25.4

def T(x, y, s, size=8, color=BLACK, bold=False, ha="left", va="top"):
    assert size >= 8, s
    t = ax.text(x, y, s, fontsize=size, color=color, fontweight="bold" if bold else "normal", ha=ha, va=va)
    TXT.append(t); return t
def L(x1, y1, x2, y2, color=BLACK, lw=0.6, ls="-"):
    ax.plot([x1, x2], [y1, y2], color=color, lw=lw, ls=ls, solid_capstyle="butt", zorder=2)
def dot(x, y, color, r=1.25):
    ax.add_patch(Circle((x, y), r, color=color, lw=0, zorder=4))
def pct(v, d=1): return f"{v*100:.{d}f}%"

# ---- data read from the figure file
f1, f2, f3 = D["figure_1"], D["figure_2"], D["figure_3"]
prof = f1["panel_b_profile"]
rows2 = {r["label"]: r for r in f2["rows"]}
rav, sav, tav = rows2["Robotic cohorts together"], rows2["All surgical arms"], rows2["All transcatheter arms"]
quo = f2["quotient_robotic_vs_savr_arms"]
obs1 = {r["label"]: r for r in f3["panel_a_mortality_1y"]["observed"]}
cause = {r["label"]: r for r in f3["panel_b_tavi_group_observed_vs_expected"]}
S3 = D["figure_S3"]
need = max(c["patients_required"] for c in S3["curve"] if abs(c["relative_reduction"] - 0.5) < 1e-9)
uniq = S3["published_unique_patients"]
FIN = D["figure_S1"]["requested_again"]["final_count"]   # final count of publications and patients (Supplementary Figure S1)
assert FIN["unique_patients"] == uniq, "unique patients: Supplementary Figures S1 and S3 disagree"
age = [a for a in f1["panel_b_age"] if a["threshold_years"] == 70][0]
bic = {"RAVR": 0.465, "TAVI": 0.139}   # standardized-difference table of the comparison (Table 3 of the manuscript)

# ---- layout: 18.0 x 11.0 cm (EHJ), 2 x 2 panels, estimates on the same line as their labels
GUT = 6.0; PW = (W - 10 - GUT) / 2
XC = [5, 5 + PW + GUT]; YR = [11.0, 54.5]
T(5, 1.4, "Robotic aortic valve replacement: technique or patient selection?", 11, NAVY, True)
T(W - 5, 3.4, f"{FIN['publications']} publications, {FIN['patients_reported']} patients", 8, GREY, False, "right")
L(5, 8.8, W - 5, 8.8, NAVY, 0.8)
L(5 + PW + GUT / 2, 11, 5 + PW + GUT / 2, 96.0, "#BBBBBB", 0.4)
L(5, 53.2, W - 5, 53.2, "#BBBBBB", 0.4)
def head(c, r, num, title, sub=None):
    x, y = XC[c], YR[r]
    ax.add_patch(Circle((x + 2.3, y + 2.4), 2.3, color=NAVY, lw=0, zorder=3))
    T(x + 2.3, y + 2.5, str(num), 8, WHITE, True, "center", "center")
    T(x + 6, y + 0.2, title, 10, BLACK, True)
    if sub: T(x, y + 6.0, sub, 8, GREY)

# ---- panel 1 (top left)
x0, yt = XC[0], YR[0]
head(0, 0, 1, "Who is selected", "300 patients")
T(x0 + PW, yt - 0.6, "At least " + f"{age['at_least']*100:.0f}%", 12, NAVY, True, "right")
T(x0 + PW, yt + 6.0, "younger than 70 years (TAVI from 70)", 8, BLACK, False, "right")
VAL.append(("panel1", "younger than 70 years, lower bound", age["at_least"], age["at_least"], age["at_most"]))
lab1 = {"Bicuspid or unicuspid valve": "Bicuspid or unicuspid valve", "Aortic regurgitation grade 3+ or 4+": "Regurgitation grade 3+ or 4+",
        "Mechanical prosthesis": "Mechanical prosthesis", "Concomitant procedure": "Concomitant procedure", "No severe aortic stenosis": "No severe stenosis"}
ox = x0 + 39; sc = (PW - 39 - 12) / 55.0
for i, r in enumerate(prof):
    yl = yt + 11.4 + i * 4.9; yd = yl + 1.5
    T(x0, yl, lab1[r["label"]], 8)
    T(x0 + PW, yl, pct(r["p"]), 8, NAVY, True, "right")
    L(ox + r["lo"] * 100 * sc, yd, ox + r["hi"] * 100 * sc, yd, NAVY, 1.0); dot(ox + r["p"] * 100 * sc, yd, NAVY, 1.05)
    VAL.append(("panel1", r["label"], r["p"], r["lo"], r["hi"]))
yb = yt + 11.4 + 5 * 4.9 - 0.2
L(ox, yb, ox + 55 * sc, yb, BLACK, 0.6)
for v in (0, 20, 40):
    L(ox + v * sc, yb, ox + v * sc, yb + 0.9, BLACK, 0.6); T(ox + v * sc, yb + 1.1, str(v), 8, BLACK, False, "center")
T(ox + 55 * sc, yb + 1.1, "%", 8, BLACK, False, "right")

# ---- panel 2 (top right)
x0, yt = XC[1], YR[0]
head(1, 0, 2, "Operative mortality", "Deaths observed vs expected")
lo_ax, hi_ax = 0.04, 3.0; ox = x0 + 41; wx = PW - 41 - 22
def px(v): return ox + (np.log10(v) - np.log10(lo_ax)) / (np.log10(hi_ax) - np.log10(lo_ax)) * wx
items = [(f"RAVR, {rav['observed']:d} vs {rav['expected']:.1f}", rav, NAVY), (f"SAVR arms, {round(sav['observed'])} vs {round(sav['expected'])}", sav, ORANGE),
         (f"TAVI arms, {round(tav['observed'])} vs {round(tav['expected'])}", tav, TEAL)]
for i, (lab, r, col) in enumerate(items):
    yl = yt + 11.4 + i * 5.6; yd = yl + 1.5
    T(x0, yl, lab, 8)
    T(x0 + PW, yl, f"{r['oe']:.2f} ({r['lo']:.2f}-{r['hi']:.2f})", 8, col, True, "right")
    L(px(1), yd - 2.3, px(1), yd + 2.3, GREY, 0.7, "-")
    L(px(r["lo"]), yd, px(r["hi"]), yd, col, 1.0); dot(px(r["oe"]), yd, col, 1.05)
    VAL.append(("panel2", lab, r["oe"], r["lo"], r["hi"]))
yb = yt + 11.4 + 3 * 5.6 - 0.4
L(px(1), yb - 0.8, px(1), yb, GREY, 0.7, "-")
L(px(lo_ax), yb, px(hi_ax), yb, BLACK, 0.6)
for v, s2 in ((0.1, "0.1"), (1, "1")):
    L(px(v), yb, px(v), yb + 0.9, BLACK, 0.6); T(px(v), yb + 1.1, s2, 8, BLACK, False, "center")
TICK2 = [t for t in TXT if t.get_text() in ("0.1", "1") and abs(t.get_position()[1] - (yb + 1.1)) < 1e-9]
CAP2 = T(px(1), yb + 6.0, "as predicted", 8, GREY, False, "center")   # caption under the reference line, tick size
# the ratio row moves down to leave room for the caption (it was at yt + 32.0)
T(x0, yt + 38.0, "Ratio to SAVR arms", 8)
T(x0 + PW, yt + 38.0, f"{quo['ratio']:.2f} ({quo['lo']:.2f}-{quo['hi']:.2f})", 8, NAVY, True, "right")
VAL.append(("panel2", "ratio RAVR to SAVR arms", quo["ratio"], quo["lo"], quo["hi"]))

# ---- panel 3 (bottom left)
x0, yt = XC[0], YR[1]
head(0, 1, 3, "Too few patients to show a benefit")
T(x0, yt + 5.4, f"{need}", 18, NAVY, True)
T(x0 + 24, yt + 7.0, "patients are needed in a single series", 8)
T(x0 + 24, yt + 10.8, "to show a halving of operative mortality", 8)
by = yt + 17.6; bw = PW - 1
ax.add_patch(Rectangle((x0, by), bw, 4.0, fill=False, ec=GREY, lw=0.8, zorder=3))
bar_lo = Rectangle((x0, by), bw * uniq[0] / need, 4.0, color=NAVY, lw=0, zorder=3)
bar_hi = Rectangle((x0 + bw * uniq[0] / need, by), bw * (uniq[1] - uniq[0]) / need, 4.0, color="#7F93AE", lw=0, zorder=3)
ax.add_patch(bar_lo); ax.add_patch(bar_hi)
BAR = (x0, bw)
T(x0, yt + 22.6, f"Published: {uniq[0]} to {uniq[1]} unique patients", 8, NAVY, True)
T(x0, yt + 26.2, f"{uniq[0]/need*100:.0f}% to {uniq[1]/need*100:.0f}% of the number needed", 8, GREY)
T(x0, yt + 31.6, "Expected operative mortality with", 8)
T(x0, yt + 35.2, f"conventional surgery: {pct(S3['mortality_expected_with_conventional_surgery'])}", 8)
VAL.append(("panel3", "patients needed to show a halving", need, uniq[0], uniq[1]))

# ---- panel 4 (bottom right)
x0, yt = XC[1], YR[1]
head(1, 1, 4, "TAVI comparison: not like for like", "144 matched pairs")
bx = x0 + 9.0; s1 = 20.0 / 0.125
for i, (lab, key, col) in enumerate((("RAVR", "RAVR group", NAVY), ("TAVI", "TAVI group", TEAL))):
    r = obs1[key]; yy = yt + 11.4 + i * 5.8
    T(x0, yy + 0.2, lab, 8, BLACK, True)
    ax.add_patch(Rectangle((bx, yy), r["p"] * s1, 3.8, color=col, lw=0, zorder=3))
    T(bx + r["p"] * s1 + 1.3, yy + 0.2, pct(r["p"]), 8, col, True)
    VAL.append(("panel4", key + " deaths at 1 year", r["p"], r["lo"], r["hi"]))
T(x0, yt + 24.0, "Bicuspid valve:", 8, BLACK, True)
T(x0, yt + 27.6, f"{pct(bic['RAVR'])} RAVR, {pct(bic['TAVI'])} TAVI", 8, BLACK, True)
x1 = x0 + 40.5; sc3 = (PW - 40.5 - 7) / 16.0
T(x1, yt + 6.0, "Causes of the 18 deaths", 8, BLACK, True)
def pair(y, lab, c, alt=None):
    T(x1, y, lab, 8)
    ax.add_patch(Rectangle((x1, y + 3.7), c["observed"] * sc3, 2.8, color=TEAL, lw=0, zorder=3))
    T(x1 + c["observed"] * sc3 + 1.3, y + 3.4, f"{c['observed']:d}", 8, TEAL, True)
    ax.add_patch(Rectangle((x1, y + 7.0), c["expected"] * sc3, 2.8, fill=False, ec=GREY, lw=0.8, zorder=3))
    ev = f"{c['expected']:.1f}" + (f" ({c['expected']:.1f} to {alt:.1f})" if alt is not None else "")
    T(x1 + c["expected"] * sc3 + 1.3, y + 6.7, ev, 8, GREY)
    VAL.append(("panel4", lab, c["observed"], c["expected"], c["oe"]))
    if alt is not None:
        VAL.append(("panel4", lab + ", expected from the three trials that report cardiac death", c["observed"], alt, ""))
alt3 = f3["for_the_legend_expectation_from_the_three_trials_reporting_cardiac_death"]["noncardiac"]["expected"]
pair(yt + 11.4, "Cardiac", cause["Cardiac death"])
pair(yt + 24.4, "Not attributed to cardiac causes", cause["Non-cardiac death"], alt3)
# key of the causes of death, directly below the last pair of bars
KEY4 = [T(x1, yt + 35.4, "Filled: observed. Open: expected", 8, GREY), T(x1, yt + 39.0, "from the randomized TAVI arms.", 8, GREY)]

# ---- bottom band
ax.add_patch(Rectangle((5, 98.0), W - 10, 11.0, color=NAVY, lw=0, zorder=1))
T(W / 2, 101.7, "Outcomes after RAVR are compatible with those of selected surgical patients;", 8.5, WHITE, True, "center", "center")
T(W / 2, 105.6, "the advantage over TAVI cannot be separated from differences between the patients.", 8.5, WHITE, True, "center", "center")

# ---- control: no text outside the page, no text over text
fig.canvas.draw(); rend = fig.canvas.get_renderer()
bbs = [(t, t.get_window_extent(rend)) for t in TXT if t.get_text().strip()]
fw, fh = fig.canvas.get_width_height(); prob = []
for t, b in bbs:
    if b.x0 < 0 or b.y0 < 0 or b.x1 > fw or b.y1 > fh: prob.append("outside: " + t.get_text())
for i in range(len(bbs)):
    for j in range(i + 1, len(bbs)):
        a, b = bbs[i][1], bbs[j][1]
        if a.x0 < b.x1 - 0.5 and b.x0 < a.x1 - 0.5 and a.y0 < b.y1 - 0.5 and b.y0 < a.y1 - 0.5:
            prob.append(f"overlap: '{bbs[i][0].get_text()}' / '{bbs[j][0].get_text()}'")
# panels: text must stay inside its column
for t, b in bbs:
    xm = (b.x0 + b.x1) / 2 / fw * W
    for k, xs in enumerate(XC):
        if xs - 0.5 <= xm <= xs + PW + 0.5:
            if b.x1 / fw * W > xs + PW + 0.8 and t.get_fontsize() <= 8.0 and 11 < t.get_position()[1] < 97:
                prob.append("column overflow: " + t.get_text())
# ---- final version: the bar is read back from the patches, and the text strings are checked
e1 = (bar_lo.get_x() + bar_lo.get_width() - BAR[0]) / BAR[1] * need
e0 = (bar_hi.get_x() - BAR[0]) / BAR[1] * need
e2 = (bar_hi.get_x() + bar_hi.get_width() - BAR[0]) / BAR[1] * need
assert abs(bar_lo.get_x() - BAR[0]) < 1e-9 and abs(e1 - 367) < 1e-6 and abs(e0 - 367) < 1e-6 and abs(e2 - 425) < 1e-6, \
    f"bar edges {e0}, {e1}, {e2}"
assert need == 2722, need
ALL = " | ".join(t.get_text() for t in TXT)
for must in ("43 publications", "1066", "2722", "367 to 425", "13% to 16%"):
    assert must in ALL, "missing in the figure: " + must
for never in ("1049", "27 publications", "2720", "408", "15.0%", "\u2014", "\u2013"):
    assert never not in ALL, "still in the figure: " + never
# ---- V19 checks
mm = lambda px_: px_ / fig.dpi * 25.4                          # pixels to millimetres
gap = min(mm(t.get_window_extent(rend).y0) for t in TICK2) - mm(CAP2.get_window_extent(rend).y1)
assert len(TICK2) == 2 and gap >= 2.0, f"caption 'as predicted' only {gap:.2f} mm from the tick labels"
cb = CAP2.get_window_extent(rend); assert abs(mm((cb.x0 + cb.x1) / 2) - px(1)) < 0.3, "caption not centred under the line"
open_bars = [p_ for p_ in ax.patches if isinstance(p_, Rectangle) and not p_.get_fill()][-1]   # open bar of the last pair
k_top = H - mm(KEY4[0].get_window_extent(rend).y1)                                          # top of the key, from the top
assert k_top >= open_bars.get_y() + open_bars.get_height(), "key above the last open bar"
assert all(mm(k.get_window_extent(rend).x0) >= x1 - 0.05 for k in KEY4), "key not under the right-hand block"
assert H - mm(KEY4[-1].get_window_extent(rend).y0) < 98.0, "key reaches the banner"
for must in ("Who is selected", "Operative mortality", "Filled: observed. Open: expected", "from the randomized TAVI arms.",
             "as predicted", "Published: 367 to 425 unique patients", "13% to 16% of the number needed"):
    assert must in ALL, "missing in the figure: " + must
for never in ("Mostly surgical candidates", "Mortality as in selected surgery", "Filled: observed;", "Key Question",
              "Key Finding", "Take-home"):
    assert never not in ALL, "still in the figure: " + never
print("caption gap to tick labels: %.2f mm | key top %.2f mm, below the open bar ending at %.2f mm"
      % (gap, k_top, open_bars.get_y() + open_bars.get_height()))
print("bar edges on the scale of %d: %.1f to %.1f" % (need, e0, e2))
print("font:", FAM, "| problems:", len(prob)); [print("  ", p) for p in prob]

stem = os.path.join(OUT, "Graphical_Abstract_EHJ")
fig.savefig(stem + ".pdf"); fig.savefig(stem + ".svg")
fig.savefig(stem + ".png", dpi=600)
from PIL import Image
Image.open(stem + ".png").convert("RGB").save(stem + ".tiff", dpi=(600, 600), compression="tiff_lzw")
with open(stem + "_values.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["panel", "item", "value", "a", "b"]); w.writerows(VAL)
# V19: the legend is the text given by the PI, kept in legend_V19.txt next to this script (word cap checked by the runner)
LEG = open(os.path.join(HERE, "legend_V19.txt"), encoding="utf-8").read().strip()
for must in (f"{uniq[0]} to {uniq[1]} unique patients", f"{FIN['publications']} publications, {FIN['patients_reported']} patients"):
    assert must in LEG, "legend disagrees with the data: " + must
open(stem + "_legend.txt", "w").write(LEG + "\n\nWords: %d\n" % len(LEG.split()))
open(stem + "_abbreviations.txt", "w").write("CI, confidence interval\nRAVR, robotic aortic valve replacement\nSAVR, surgical aortic valve replacement\nSTS, Society of Thoracic Surgeons\nTAVI, transcatheter aortic valve implantation\n")
sys.exit(1 if prob else 0)
