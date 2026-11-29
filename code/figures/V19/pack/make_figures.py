#!/usr/bin/env python3
"""MANITOBA 1, ravr_selection, Phase F. Manuscript figures 1, 2, 3 and Supplementary Figures S1, S2, S3.
Version 2 (22 November 2026), after the check of the figures of version 1 against the text of draft 3.

Every value drawn is read from:
  phaseD/addendum_1.2b/faseD_figure_data_v2.json  (block "Z_figure_data", written by faseD_figure_data_v2.py from the
      results of version 1.2, from the files of Phase E and from addendum 1.2a)
  phaseF_figures/prisma_other_methods.json  (Supplementary Figure S1: flow of the records found by other methods,
      written in the project from the files of the search; layout of the file in LEGGIMI.md of addendum 1.2b)
No number is typed in this script: only layout (millimetres), colours, symbols and wording.
For each figure: PDF and SVG (vector, text as text), PNG at 600 dpi, and a CSV of the values drawn.
Needs matplotlib and numpy. Arial is loaded from the Windows font folder (nothing is installed).

Changes from version 1 (the helpers and the automatic control are unchanged):
  Figure 1  A: reasons worded as in the text, mark and note for the reasons not among the listed exclusion criteria.
            B: two rows for age, each with its bounds; title of the panel at the top.
            C: second age threshold (2021 guidelines); the two thresholds are explained in the legend of the panel.
  Figure 2  no block "All randomized patients"; band on the interval of all surgical arms; totals drawn as diamonds
            that span the confidence interval; axis up to 5, so that the upper limit of the cohort without deaths is
            inside it; observed deaths printed as a count or with one decimal; labels of Supplementary Table S4.
  Figure 3  C: filled symbols for the trial arms (observed values), separated from the group of the comparison.
  S1        PRISMA 2020 layout in two flows (databases; other methods), with the stages on the left.
  S2        no row for the random-effects model; age and concomitant procedures in one format; note for Morgantown.
  S3        labels of the two reference marks with their numbers; space as thousands separator from 10 000.

Usage: python make_figures.py [OUTDIR] [FIGURE_DATA_V2_JSON] [PRISMA_OTHER_METHODS_JSON]
"""
import csv
import json
import os
import sys
import textwrap

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.lines import Line2D
from matplotlib.patches import Polygon, Rectangle
from matplotlib.text import Text
from matplotlib.textpath import TextPath
from matplotlib.transforms import Affine2D, blended_transform_factory

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
F_D = os.path.join(PROJ, "phaseD", "addendum_1.2b", "faseD_figure_data_v2.json")
F_O = os.path.join(HERE, "prisma_other_methods.json")

RAVR, TAVI, SAVR, GREY = "#17365D", "#23867B", "#D98B32", "#777777"
BLACK, WHITE = "#000000", "#FFFFFF"
COL = {"RAVR": RAVR, "TAVI": TAVI, "SAVR": SAVR}
MRK = {"RAVR": "o", "SAVR": "s", "TAVI": "^", "overall": "D"}
FS, LW, AXW, MS = 8, 1.2, 0.6, 5.5
BAND = dict(color=GREY, alpha=0.18, lw=0)
XLO_3C = -1.0          # V19: lower limit of the x axis of Figure 3C (percentage points)
CHECK_3C = []
B_TEXTS = []           # V19: texts added under a bar in Figure 1B          # V19: (label, mm from the left frame, mm from the right frame, inside) for Figure 3C

FONT_DIR = os.environ.get("ARIAL_DIR") or ("C:/Windows/Fonts" if os.name == "nt" else "/usr/share/fonts/truetype/msttcorefonts")  # folder that holds arial.ttf; set ARIAL_DIR to your own copy
for f in ("arial.ttf", "arialbd.ttf", "ariali.ttf", "arialbi.ttf"):
    p = os.path.join(FONT_DIR, f)
    if os.path.exists(p):
        font_manager.fontManager.addfont(p)
ARIAL = any(f.name == "Arial" for f in font_manager.fontManager.ttflist)
plt.rcParams.update({
    # without Arial the script still runs with Liberation Sans, which has the same widths: for a proof only
    "font.family": "Arial" if ARIAL else "sans-serif", "font.sans-serif": ["Liberation Sans", "Helvetica", "DejaVu Sans"],
    "font.size": FS,
    "axes.labelsize": FS, "xtick.labelsize": FS, "ytick.labelsize": FS, "legend.fontsize": FS,
    "axes.linewidth": AXW, "xtick.major.width": AXW, "ytick.major.width": AXW,
    "xtick.major.size": 3, "ytick.major.size": 3, "lines.linewidth": LW,
    "pdf.fonttype": 42, "svg.fonttype": "none", "figure.facecolor": WHITE, "axes.facecolor": WHITE,
    "savefig.facecolor": WHITE, "axes.unicode_minus": False, "legend.frameon": False,
})


# ---------------------------------------------------------------- helpers
def words(s):
    """House wording: TAVI (never TAVR), coronary bypass in full, simple hyphen in ranges."""
    s = s.replace("TAVR", "TAVI").replace("CABG", "coronary bypass")
    return s.replace("–", "-").replace("−", "-")


def wrap(s, n):
    return "\n".join(textwrap.wrap(s, n, break_long_words=False))


def tint(colour, share):
    """Solid light tint of a colour (no transparency): share of the colour on white."""
    c = [int(colour[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(255 - share * (255 - v)):02X}" for v in c)


def new_fig(w_mm, h_mm):
    fig = plt.figure(figsize=(w_mm / 25.4, h_mm / 25.4))
    fig._mm = (w_mm, h_mm)
    fig._tmm = Affine2D().scale(1 / 25.4) + fig.dpi_scale_trans  # millimetres from the lower left corner
    return fig


def ax_mm(fig, left, bottom, width, height):
    w, h = fig._mm
    ax = fig.add_axes([left / w, bottom / h, width / w, height / h])
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    return ax


def xmm(fig, ax):
    """x in millimetres of the figure, y in data units of ax."""
    return blended_transform_factory(fig._tmm, ax.transData)


def letter(fig, x, y, s):
    fig.text(x, y, s, transform=fig._tmm, fontsize=10, fontweight="bold", ha="left", va="top")


def tmm(fig, x, y, s, **kw):
    kw.setdefault("fontsize", FS)
    return fig.text(x, y, s, transform=fig._tmm, **kw)


def light_grid(ax, axis="x"):
    ax.grid(axis=axis, color=GREY, alpha=0.25, lw=0.4)
    ax.set_axisbelow(True)


def check(fig, name):
    """Automatic control: no text under 8 points, none outside the figure, no two texts overlapping."""
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    W, H = fig.bbox.width, fig.bbox.height
    items, out = [], []
    for t in fig.findobj(Text):
        if not t.get_visible() or not t.get_text().strip():
            continue
        if t.get_fontsize() < 7.99:
            out.append(f"font {t.get_fontsize():.1f} pt: {t.get_text()!r}")
        b = t.get_window_extent(r)
        if b.x0 < -0.5 or b.y0 < -0.5 or b.x1 > W + 0.5 or b.y1 > H + 0.5:
            out.append(f"outside the figure: {t.get_text()!r}")
        items.append((t.get_text(), b, t.get_rotation() % 180 != 0))
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            a, b = items[i][1], items[j][1]
            if items[i][2] and items[j][2]:
                continue  # slanted tick labels: their bounding boxes overlap, the glyphs do not (checked by eye)
            if min(a.x1, b.x1) - max(a.x0, b.x0) > 0.6 and min(a.y1, b.y1) - max(a.y0, b.y0) > 0.6:
                out.append(f"overlap: {items[i][0]!r} / {items[j][0]!r}")
    print(f"{name}: {len(items)} texts, {'clean' if not out else str(len(out)) + ' PROBLEMS'}")
    for o in out:
        print("   ", o)
    return out


def save(fig, out, name, rows, dpi=600, tiff=False):
    problems = check(fig, name)
    base = os.path.join(out, name)
    fig.savefig(base + ".pdf")
    fig.savefig(base + ".svg")
    fig.savefig(base + ".png", dpi=dpi)
    if tiff:
        from PIL import Image
        Image.open(base + ".png").convert("RGB").save(base + ".tiff", dpi=(dpi, dpi), compression="tiff_lzw")
    plt.close(fig)
    keys = []
    for r in rows:
        for k in r:
            if k not in keys:
                keys.append(k)
    with open(base + "_values.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)
    return problems


def pct(x, d=1):
    return f"{100 * x:.{d}f}"


def thousands(v):
    """Journal style: a space separates the thousands in numbers of five digits or more (10 000), not in 1000."""
    return f"{v:,}".replace(",", "\u00a0") if v >= 10000 else str(v)


# ---------------------------------------------------------------- Figure 1
def figure_1(D, out):
    F = D["figure_1"]
    fig = new_fig(175, 170)
    rows = []
    top, bot = 157, 99

    # A. surgical aortic valve replacements in the originating centre
    a = F["panel_a_denominator"]
    mark = a["mark_of_a_reason_not_listed"]
    bars = [("Robotic aortic valve replacement", a["ravr"], RAVR, "RAVR", "")]
    bars += [(words(r["reason"]) + ("" if r["among_the_listed_exclusion_criteria"] else mark), r["n"], GREY, "not robotic",
              "" if r["among_the_listed_exclusion_criteria"] else "not among the exclusion criteria listed in the report")
             for r in a["reasons"]]
    bars.sort(key=lambda b: -b[1])
    total = a["ravr"] + a["nonrobotic_savr"]
    letter(fig, 2, 168, "A")
    tmm(fig, 8, 167.6, f"{a['centre']}, {a['period']}:\n{total} surgical aortic valve replacements, "
        f"{a['ravr']} ({pct(a['share_robotic'], 0)}%) robotic", ha="left", va="top", linespacing=1.25)
    ax = ax_mm(fig, 46, bot, 34, top - bot)
    labs = [wrap(b[0], 27) for b in bars]
    nl = [l.count("\n") + 1 for l in labs]
    hgt = [max(n, 1.6) for n in nl]
    ys, y = [], 0.0
    for h in hgt:
        ys.append(y + h / 2)
        y += h + 0.55
    for (lab, n, col, grp, note), l, yy in zip(bars, labs, ys):
        ax.barh(yy, n, height=1.25, color=col, lw=0)
        ax.text(n + 1.2, yy, str(n), va="center", ha="left", color=BLACK)
        rows.append(dict(panel="A", label=lab, group=grp, statistic="patients", value=n, note=note))
    ax.set_yticks(ys)
    ax.set_yticklabels(labs, linespacing=1.1)
    ax.tick_params(axis="y", length=0)
    ax.set_ylim(y - 0.2, -0.4)
    ax.set_xlim(0, max(b[1] for b in bars) * 1.16)
    ax.set_xticks(range(0, max(b[1] for b in bars) + 1, 10))
    ax.set_xlabel("Patients (n)")
    rows.append(dict(panel="A", label="All surgical aortic valve replacements", group="total", statistic="patients",
                     value=total))
    rows.append(dict(panel="A", label="Share robotic", group="RAVR", statistic="proportion",
                     value=a["share_robotic"]))
    rows.append(dict(panel="A", label="Patients with a reason not among the listed exclusion criteria", group="not robotic",
                     statistic="patients", value=a["patients_with_a_reason_not_listed"]))
    tmm(fig, 8, bot - 12.5, a["footnote"], ha="left", va="top")

    # B. profile of the consortium: age (bounds from the median and the quartiles), then the proportions with their intervals
    letter(fig, 90, 168, "B")
    tmm(fig, 96, 167.6, words(F["panel_b_title"]), ha="left", va="top")
    ax = ax_mm(fig, 125, bot, 45, top - bot)
    prof = sorted(F["panel_b_profile"], key=lambda r: -r["p"])
    ages = sorted(F["panel_b_age"], key=lambda r: -r["at_least"])
    labs = [wrap(u["label"], 20) for u in ages] + [wrap(r["label"], 20) for r in prof]
    for i, u in enumerate(ages):
        ax.plot([100 * u["at_least"], 100 * u["at_most"]], [i, i], color=tint(RAVR, 0.35), lw=4.5, solid_capstyle="butt")
        if u["estimate"] is not None:
            ax.plot([100 * u["estimate"]], [i], marker=MRK["RAVR"], ms=MS, mfc=WHITE, mec=RAVR, mew=LW, lw=0, zorder=3)
        # V19: the longer wording of the scenario does not fit on one line inside the panel; the bounds stay above
        # the bar and the scenario in brackets goes just below it, both right-aligned at 100 as before
        main_, sep_, extra_ = u["text"].partition(" (")
        ax.text(100, i - 0.30, main_, ha="right", va="bottom", color=BLACK)
        if sep_:
            B_TEXTS.append(ax.text(100, i + 0.30, "(" + extra_, ha="right", va="top", color=BLACK))
        rows.append(dict(panel="B", label=u["label"], group="RAVR", statistic="proportion, lower bound", value=u["at_least"],
                         n=u["n"]))
        rows.append(dict(panel="B", label=u["label"], group="RAVR", statistic="proportion, upper bound", value=u["at_most"],
                         n=u["n"]))
        if u["estimate"] is not None:
            rows.append(dict(panel="B", label=u["label"], group="RAVR", statistic="proportion, illustrative scenario",
                             value=u["estimate"], n=u["n"]))
    for i, r in enumerate(prof, start=len(ages)):
        ax.plot([100 * r["lo"], 100 * r["hi"]], [i, i], color=RAVR, lw=LW, solid_capstyle="butt")
        ax.plot([100 * r["p"]], [i], marker=MRK["RAVR"], ms=MS, color=RAVR, lw=0)
        rows.append(dict(panel="B", label=r["label"], group="RAVR", statistic="proportion (95% CI)", value=r["p"],
                         lo=r["lo"], hi=r["hi"], events=r["x"], n=r["n"]))
    ax.set_yticks(range(len(labs)))
    ax.set_yticklabels(labs, linespacing=1.1)
    ax.tick_params(axis="y", length=0)
    ax.set_ylim(len(labs) - 0.45, -0.95)
    ax.set_xlim(0, 100)
    ax.set_xticks(range(0, 101, 20))
    ax.set_xlabel("Patients (%)")
    light_grid(ax)
    # V19 control: the texts inside panel B stay inside the axes and clear of every line and marker
    fig.canvas.draw()
    rnd = fig.canvas.get_renderer()
    bb = ax.get_window_extent()
    for t_ in ax.texts:
        tb = t_.get_window_extent(rnd)
        assert tb.x0 > bb.x0 + 1 and tb.x1 <= bb.x1 + 0.5, "Figure 1B: text crosses the frame: " + t_.get_text()
        for ln in ax.lines:
            if ln.get_xdata() is None or len(ln.get_xdata()) == 0 or ln in ax.get_xgridlines():
                continue
            lb = ln.get_window_extent(rnd)
            if lb.width == 0 and lb.height == 0:
                continue
            assert not (tb.x0 < lb.x1 and lb.x0 < tb.x1 and tb.y0 < lb.y1 and lb.y0 < tb.y1), \
                "Figure 1B: text over a line or marker: " + t_.get_text()

    # C. age
    letter(fig, 2, 80, "C")
    ax = ax_mm(fig, 50, 12, 120, 62)
    cohorts = F["panel_c_age"]
    labs = []
    for i, r in enumerate(cohorts):
        g = "RAVR" if r["group"] == "RAVR" else "TAVI"
        ax.plot([r["lo"], r["hi"]], [i, i], color=COL[g], lw=LW, solid_capstyle="butt")
        ax.plot([r["centre"]], [i], marker=MRK[g], ms=MS + (0.5 if g == "TAVI" else 0), color=COL[g], lw=0)
        labs.append(words(r["label"]) + (f" ({r['risk']} risk)" if r.get("risk") else ""))
        rows.append(dict(panel="C", label=labs[-1], group=r["group"], statistic=r["statistic"], value=r["centre"],
                         lo=r["lo"], hi=r["hi"], n=r["n"]))
    dash = {"dashed": (0, (4, 3)), "dotted": (0, (1, 2.2))}
    for g in F["panel_c_guideline_ages"]:
        ax.axvline(g["age"], color=GREY, lw=LW, ls=dash[g["line"]], zorder=0)
        rows.append(dict(panel="C", label=f"Age from which TAVI is recommended, {g['guideline']} ({g['line']} line)",
                         group="guidelines", statistic="years", value=g["age"]))
    ax.set_yticks(range(len(labs)))
    ax.set_yticklabels(labs)
    ax.tick_params(axis="y", length=0)
    ax.set_ylim(len(labs) - 0.4, -0.6)
    ax.set_xlim(40, 95)
    ax.set_xticks(range(40, 96, 5))
    ax.set_xlabel("Age (years)")
    light_grid(ax)
    stat = {}
    for r in cohorts:
        stat.setdefault("RAVR" if r["group"] == "RAVR" else "TAVI", (r["group"], r["statistic"]))
    hd = [Line2D([], [], color=COL[g], marker=MRK[g], ms=MS, lw=LW) for g in stat]
    lb = [wrap(f"{words(v[0])}: {v[1]}", 36) for v in stat.values()]
    for g in F["panel_c_guideline_ages"]:
        hd.append(Line2D([], [], color=GREY, lw=LW, ls=dash[g["line"]]))
        lb.append(wrap(g["legend"], 36))
    ax.legend(hd, lb, loc="lower left", bbox_to_anchor=(0.0, 0.0), handlelength=2.6, borderaxespad=0.6,
              labelspacing=0.7)
    return save(fig, out, "Figure_1", rows)


# ---------------------------------------------------------------- Figure 2
def figure_2(D, out):
    F = D["figure_2"]
    rows = []
    blocks = [("RAVR", "Robotic aortic valve replacement", "RAVR"),
              ("SAVR", "Surgical arms of the randomized trials", "SAVR"),
              ("TAVI", "Transcatheter arms of the same trials", "TAVI")]
    lines, cur = [], None
    for r in F["rows"]:
        b = next(k for k in blocks if r["group"].startswith(k[0]))
        if b is not cur:
            lines.append(("head", b[1]))
            cur = b
        lines.append(("row", r, b[2]))
    n = len(lines)
    PITCH = 5.625                                   # millimetres per line, as in version 1
    H = 21 + PITCH * n + 9
    fig = new_fig(175, H)
    ax = ax_mm(fig, 76, 21, 48, PITCH * n)
    tr = xmm(fig, ax)
    X0, X1 = 0.05, 5.0
    assert F["largest_upper_limit"] <= X1, "an upper confidence limit is outside the axis"
    ax.set_xscale("log")
    ax.set_xlim(X0, X1)
    band = F["band"]                                # 95% CI of all surgical arms: the reference
    ax.axvspan(band["lo"], band["hi"], **BAND, zorder=0)
    ax.axvline(1, color=GREY, lw=LW, ls=(0, (4, 3)), zorder=1)
    xN, xD, xR = 71, 140, 173
    yh = -1.15
    kw = dict(transform=tr, fontweight="bold", va="center")
    ax.text(2, yh, "Cohort or trial", ha="left", **kw)
    ax.text(xN, yh, "Patients", ha="right", **kw)
    ax.text(xD, yh, "Observed/expected\ndeaths", ha="right", linespacing=1.1, **kw)
    ax.text(xR, yh, "O/E (95% CI)", ha="right", **kw)
    for i, ln in enumerate(lines):
        if ln[0] == "head":
            ax.text(2, i, ln[1], transform=tr, ha="left", va="center", fontweight="bold")
            continue
        r, ent = ln[1], ln[2]
        total = r["total"]
        col = COL[ent]
        lo, hi = max(r["lo"], X0), min(r["hi"], X1)
        if total:                                   # diamond that spans the confidence interval
            ax.add_patch(Polygon([(lo, i), (r["oe"], i - 0.30), (hi, i), (r["oe"], i + 0.30)], closed=True, fc=col, ec=col,
                                 lw=0.5, zorder=5))
            drawn = "diamond spanning the 95% CI"
        else:
            ax.plot([lo, hi], [i, i], color=col, lw=LW, solid_capstyle="butt", zorder=3)
            if r["lo"] < X0 or r["observed"] == 0:
                ax.plot([X0], [i], marker="<", ms=MS, color=col, lw=0, clip_on=False, zorder=4)
            if r["observed"] == 0:                  # no death: no point; the upper limit ends with a bar
                ax.plot([hi], [i], marker="|", ms=6.5, mew=LW, color=col, lw=0, zorder=4)
                drawn = "upper limit only, arrow towards zero"
            else:
                ax.plot([r["oe"]], [i], marker=MRK[ent], ms=MS + (0.5 if ent == "TAVI" else 0), color=col, lw=0, zorder=5)
                drawn = "point" + (", lower limit outside the axis (arrow)" if r["lo"] < X0 else "")
        obs = f"{r['observed']:.0f}" if r["observed_is_a_count"] else f"{r['observed']:.1f}"
        ax.text(2 if total else 5, i, words(r["label"]), transform=tr, ha="left", va="center")
        ax.text(xN, i, str(r["n"]), transform=tr, ha="right", va="center")
        ax.text(xD, i, f"{obs}/{r['expected']:.1f}", transform=tr, ha="right", va="center")
        ax.text(xR, i, f"{r['oe']:.2f} ({r['lo']:.2f}-{r['hi']:.2f})", transform=tr, ha="right", va="center")
        rows.append(dict(block=cur_block(lines, i), label=r["label"], group=r["group"], risk=r.get("risk") or "",
                         n=r["n"], observed_deaths=r["observed"], observed_is_a_count=r["observed_is_a_count"],
                         expected_deaths=r["expected"], oe=r["oe"], lo=r["lo"], hi=r["hi"], drawn=drawn))
    rows.append(dict(block="Reference band", label=band["of"], group="band", oe=band["oe"], lo=band["lo"], hi=band["hi"],
                     drawn="shaded band"))
    ax.set_ylim(n - 0.4, -0.6)
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    tk = [0.05, 0.1, 0.25, 0.5, 1, 2, 5]
    ax.set_xticks(tk)
    ax.set_xticklabels([f"{t:g}" for t in tk])
    ax.minorticks_off()
    xc = (76 + 24) / 175.0
    fig.text(xc, 8.5 / H, words(F["x_axis"]).replace(" (", "\n(", 1), ha="center", va="center", linespacing=1.2)
    return save(fig, out, "Figure_2", rows)


def cur_block(lines, i):
    for j in range(i, -1, -1):
        if lines[j][0] == "head":
            return lines[j][1]
    return ""


# ---------------------------------------------------------------- Figure 3
def figure_3(D, out, dpi=600, tiff=False):
    F = D["figure_3"]
    fig = new_fig(175, 95)
    rows = []
    bot, hgt = 25, 59

    # A. one-year mortality: randomized arms by stratum, then the two groups of the comparison
    A = F["panel_a_mortality_1y"]
    letter(fig, 2, 93, "A")
    ax = ax_mm(fig, 13, bot, 46, hgt)
    strata = []
    for r in A["randomized_by_stratum"]:
        if r["risk"] not in strata:
            strata.append(r["risk"])
    off = {"TAVI": -0.17, "SAVR": 0.17}
    for r in A["randomized_by_stratum"]:
        x = strata.index(r["risk"]) + off[r["arm"]]
        ax.plot([x], [100 * r["p"]], marker=MRK[r["arm"]], ms=MS + (0.5 if r["arm"] == "TAVI" else 0),
                color=COL[r["arm"]], lw=0)
        rows.append(dict(panel="A", label=f"{r['risk'].capitalize()} risk, {r['arm']} arms", group=r["arm"],
                         statistic="randomized, mortality at 1 year", value=r["p"], n=r["n"],
                         trials="; ".join(r["trials"])))
    gap = len(strata) + 0.55
    xs = {o["group"]: gap + i for i, o in enumerate(A["observed"])}
    ax.axvline(len(strata) - 0.22, color=GREY, lw=AXW)
    for o in A["observed"]:
        x, g = xs[o["group"]] - 0.17, o["group"]
        ax.plot([x, x], [100 * o["lo"], 100 * o["hi"]], color=COL[g], lw=LW, solid_capstyle="butt")
        ax.plot([x], [100 * o["p"]], marker=MRK[g], ms=MS + (0.5 if g == "TAVI" else 0), color=COL[g], lw=0)
        rows.append(dict(panel="A", label=o["label"], group=g, statistic="observed, mortality at 1 year (95% CI)",
                         value=o["p"], lo=o["lo"], hi=o["hi"], events=o["x"], n=o["n"]))
    for e in A["expected"]:
        x, g = xs[e["group"]] + 0.17, e["group"]
        ax.plot([x], [100 * e["p"]], marker=MRK[g], ms=MS + (0.5 if g == "TAVI" else 0), mfc=WHITE, mec=COL[g],
                mew=LW, lw=0)
        rows.append(dict(panel="A", label=words(e["label"]), group=g, statistic="expected, mortality at 1 year",
                         value=e["p"], expected_deaths=e["deaths"]))
    ax.set_xticks(list(range(len(strata))) + [xs[o["group"]] for o in A["observed"]])
    ax.set_xticklabels([f"{s.capitalize()} risk" for s in strata] + [o["label"] for o in A["observed"]],
                       rotation=40, ha="right", rotation_mode="anchor")
    ax.set_xlim(-0.55, gap + len(A["observed"]) - 0.45)
    ax.set_ylim(0, 25)
    ax.set_yticks(range(0, 26, 5))
    ax.set_ylabel("All-cause mortality at 1 year (%)")
    light_grid(ax, "y")
    hd = [Line2D([], [], color=COL[g], marker=MRK[g], ms=MS, lw=0) for g in ("TAVI", "SAVR", "RAVR")]
    ax.legend(hd, ["TAVI", "SAVR", "RAVR"], loc="upper left", borderaxespad=0.2, handletextpad=0.2,
              labelspacing=0.35, borderpad=0.2)
    ax.text(0.03, 0.70, "Filled: observed\nHollow: expected", transform=ax.transAxes, ha="left", va="top",
            linespacing=1.25)

    # B. TAVI group of the comparison: deaths observed and expected by cause
    letter(fig, 63, 93, "B")
    ax = ax_mm(fig, 73, bot, 34, hgt)
    B = [r for r in F["panel_b_tavi_group_observed_vs_expected"] if r["label"] in ("Cardiac death", "Non-cardiac death")]
    w = 0.34
    # the source does not classify these deaths as non-cardiac: it does not attribute them to cardiac causes
    LAB_B = {"Cardiac death": ("Cardiac death", "Cardiac\ndeath"),
             "Non-cardiac death": ("Not attributed to cardiac causes", "Not attributed\nto cardiac\ncauses")}
    for i, r in enumerate(B):
        ax.bar(i - w / 2 - 0.02, r["observed"], width=w, color=TAVI, edgecolor=TAVI, lw=LW)
        ax.bar(i + w / 2 + 0.02, r["expected"], width=w, color=WHITE, edgecolor=TAVI, lw=LW)
        ax.text(i, max(r["observed"], r["expected"]) + 0.5, f"O/E {r['oe']:.2f}\n({r['lo']:.2f}-{r['hi']:.2f})",
                ha="center", va="bottom", linespacing=1.15)
        rows.append(dict(panel="B", label=LAB_B[r["label"]][0], group="TAVI", statistic="deaths at 1 year, observed",
                         value=r["observed"]))
        rows.append(dict(panel="B", label=LAB_B[r["label"]][0], group="TAVI", statistic="deaths at 1 year, expected",
                         value=r["expected"]))
        rows.append(dict(panel="B", label=LAB_B[r["label"]][0], group="TAVI", statistic="observed/expected (95% CI)",
                         value=r["oe"], lo=r["lo"], hi=r["hi"]))
    ax.set_xticks(range(len(B)))
    ax.set_xticklabels([LAB_B[r["label"]][1] for r in B], linespacing=1.1)
    ax.set_xlim(-0.6, len(B) - 0.4)
    top = max(max(r["observed"], r["expected"]) for r in B)
    ax.set_ylim(0, np.ceil(top * 1.45 / 5) * 5)
    ax.set_ylabel("Deaths at 1 year")
    ax.set_xlabel("TAVI group of the comparison", labelpad=5)
    hd = [Rectangle((0, 0), 1, 1, fc=TAVI, ec=TAVI, lw=LW), Rectangle((0, 0), 1, 1, fc=WHITE, ec=TAVI, lw=LW)]
    ax.legend(hd, ["Observed", "Expected"], loc="upper left", borderaxespad=0.2, handlelength=1.2,
              handleheight=0.8, labelspacing=0.35, borderpad=0.2)

    # C. mortality not attributed to cardiac causes at one year
    letter(fig, 111, 93, "C")
    ax = ax_mm(fig, 141, bot, 30, hgt)
    C = F["panel_c_noncardiac_mortality_1y"]
    labs = []
    for i, r in enumerate(C):
        obs = "risk" not in r                      # the group of the comparison; the others are arms of randomized trials
        ax.plot([100 * r["lo"], 100 * r["hi"]], [i, i], color=TAVI, lw=LW, solid_capstyle="butt")
        ax.plot([100 * r["p"]], [i], marker=MRK["TAVI"], ms=MS + 0.5, mfc=TAVI, mec=TAVI, mew=LW, lw=0, zorder=3,
                clip_on=False)                      # all are observed values: filled (hollow is kept for expected values)
        lab = words(r["label"])
        lab = wrap(lab, 16) if obs else lab.replace(", ", ",\n") + f"\n({r['risk']} risk)"
        labs.append(lab)
        rows.append(dict(panel="C", label=r["label"], group=r["group"], risk=r.get("risk", ""),
                         statistic="mortality not attributed to cardiac causes at 1 year (95% CI)", value=r["p"], lo=r["lo"], hi=r["hi"],
                         events=r["x"], n=r["n"]))
    ax.set_yticks(range(len(labs)))
    ax.set_yticklabels(labs, linespacing=1.1)
    ax.tick_params(axis="y", length=0)
    ax.tick_params(axis="y", pad=7)
    ax.set_ylim(len(labs) - 0.45, -0.55)
    xmax = np.ceil(100 * max(r["hi"] for r in C) / 5) * 5
    # V19: lower limit below 0 so that the PARTNER 3 marker (0.2%) is not clipped by the frame; ticks unchanged
    ax.set_xlim(XLO_3C, xmax)
    ax.set_xticks(np.arange(0, xmax + 1, 5))
    ax.set_xlabel("Mortality not attributed\nto cardiac causes\nat 1 year (%)", linespacing=1.2)
    light_grid(ax)
    n_obs = sum(1 for r in C if "risk" not in r)
    ax.axhline(n_obs - 0.5, color=GREY, lw=AXW, ls=(0, (3, 3)))   # the comparison above, the randomized trials below
    # V19 control: every marker and its interval lies inside the axes of panel C, clear of the frame
    fig.canvas.draw()
    bb = ax.get_window_extent()
    px_mm = fig.dpi / 25.4
    half = ((MS + 0.5) + LW) / 2 * fig.dpi / 72          # half the marker size plus half the edge, in pixels
    margin = 0.2 * px_mm                                  # at least 0.2 mm from the frame (spine half-width included)
    spine = AXW / 2 * fig.dpi / 72
    for i, r in enumerate(C):
        cx, cy = ax.transData.transform((100 * r["p"], i))
        lx, _ = ax.transData.transform((100 * r["lo"], i)); hx, _ = ax.transData.transform((100 * r["hi"], i))
        x0_, x1_ = min(cx - half, lx), max(cx + half, hx)
        ok = x0_ > bb.x0 + spine + margin and x1_ < bb.x1 - margin and cy - half > bb.y0 and cy + half < bb.y1
        CHECK_3C.append((r["label"], round((x0_ - bb.x0) / px_mm, 2), round((bb.x1 - x1_) / px_mm, 2), ok))
        assert ok, "Figure 3C: marker or interval touches the frame: " + r["label"]
    return save(fig, out, "Figure_3", rows, dpi=dpi, tiff=tiff)


# ---------------------------------------------------------------- Supplementary Figure S1
def figure_S1(D, O, out, dpi=600, tiff=False):
    """PRISMA 2020 flow diagram with two flows: databases (left) and other methods (right).
    D: block figure_S1 of the figure data. O: prisma_other_methods.json, written in the project from the files of the search."""
    F = D["figure_S1"]
    c = F["counts_from_the_search"]
    idn, scr, ft = c["identification"], c["screening"], c["full_text"]

    # ---- the flow of the other methods must close, and must agree with the counts of the data file
    o_id = sum(r["n"] for r in O["records_identified"])
    o_ns = sum(r["n"] for r in O["records_excluded_before_retrieval"])
    o_ex = sum(r["n"] for r in O["reports_excluded"])
    assert o_id - o_ns == O["reports_sought"], "other methods: identified - excluded before retrieval != sought"
    assert O["reports_sought"] - O["reports_not_retrieved"] == O["reports_assessed"], "other methods: sought - not retrieved != assessed"
    assert O["reports_assessed"] - o_ex == O["publications_included"], "other methods: assessed - excluded != included"
    assert O["publications_included"] == F["meeting_abstracts_added"], "other methods: included != publications added in the data file"
    assert ft["included_publications"] + O["publications_included"] == F["eligible_publications"], "included: the two flows do not add up"

    # ---- final version: reports without full text, requested again after the analyses; final count
    RA = F["requested_again"]
    cc, rs, fin = RA["candidates_composition"], RA["resolved_composition"], RA["final_count"]
    n_excl = sum(ft["excluded_on_full_text"].values())
    assert cc["not_retrieved"] + cc["systematic_reviews"] + cc["from_reference_lists_and_citations"] == \
        RA["candidates_without_full_text"], "requested again: 58 + 2 + 4 != 64"
    assert rs["single_patient_reports"] + rs["not_eligible_after_full_text"] + rs["excluded_on_title_and_abstract"] + \
        rs["duplicate_of_an_included_report"] == RA["resolved"], "requested again: 17 + 28 + 14 + 1 != 60"
    assert RA["resolved"] + RA["still_without_full_text"] == RA["candidates_without_full_text"], "requested again: 60 + 4 != 64"
    assert fin["publications_of_the_first_selection"] + fin["further_single_patient_reports"] == fin["publications"], \
        "final count: 27 + 16 != 43"
    assert fin["patients_of_the_first_selection"] + fin["patients_added"] == fin["patients_reported"], \
        "final count: 1049 + 17 != 1066"
    assert fin["unique_patients_upper_first_selection"] + fin["patients_added"] == fin["unique_patients"][1], \
        "final count: 408 + 17 != 425"
    assert rs["single_patient_reports_already_included"] + fin["further_single_patient_reports"] == \
        rs["single_patient_reports"], "requested again: 1 + 16 != 17"
    assert ft["reports_sought"] == ft["not_retrieved"] + ft["duplicate_publications_(preprint_of_included_record)"] + \
        ft["assessed_on_full_text"], "full text: 113 != 58 + 4 + 51"
    assert ft["assessed_on_full_text"] == n_excl + ft["eligibility_unclear"] + ft["included_publications"], \
        "full text: 51 != 21 + 4 + 26"
    assert ft["included_publications"] + F["meeting_abstracts_added"] == F["eligible_publications"], "included: 26 + 1 != 27"
    # the final count must rest on the numbers of the flow
    assert cc["not_retrieved"] == ft["not_retrieved"] and fin["publications_of_the_first_selection"] == F["eligible_publications"]
    assert fin["patients_of_the_first_selection"] == F["patients_summed_over_publications"]
    assert [fin["unique_patients"][0], fin["unique_patients_upper_first_selection"]] == F["unique_patients"]
    assert fin["patients_added"] == rs["single_patient_reports"]

    W = 175
    LH, PAD = 3.55, 2.2
    BW = 60                                         # width of the new block (from SX to short of the other-methods line)
    MX, MW, SX, SW, OX, OW, PX, PW = 7, 44, 55, 38, 98, 41, 143, 30
    GAP = 9.0
    FP = font_manager.FontProperties(family=plt.rcParams["font.family"], size=FS)

    def tw(txt):                                    # width of a text in millimetres (leading spaces included)
        t_ = txt.lstrip("\u00a0 ")
        ink = TextPath((0, 0), t_, size=FS, prop=FP).get_extents().width * 25.4 / 72 if t_ else 0.0
        return ink + (len(txt) - len(t_)) * SPACE

    SPACE = (TextPath((0, 0), "n n", size=FS, prop=FP).get_extents().width
             - TextPath((0, 0), "nn", size=FS, prop=FP).get_extents().width) * 25.4 / 72

    def nfmt(v):
        return f"(n = {v})"               # no-break spaces: the count is never split over two lines

    def fit(paragraphs, w):
        """Wrap each paragraph to the inner width of a box. A paragraph is a text, or (text, True) for an indented line."""
        out = []
        for par in paragraphs:
            txt, ind = (par, False) if isinstance(par, str) else par
            lead = "   " if ind else ""
            line = ""
            for word in txt.split(" "):
                trial = (line + " " + word) if line else word
                if line and tw(lead + trial) > w - 2 * PAD:
                    out.append(lead + line)
                    line = word
                else:
                    line = trial
            out.append(lead + line)
        return "\n".join(out)

    def height(txt):
        return (txt.count("\n") + 1) * LH + 2 * PAD

    def layout(H):
        fig = new_fig(W, H)
        ax = fig.add_axes([0, 0, 1, 1])
        ax.set_xlim(0, W)
        ax.set_ylim(0, H)
        ax.axis("off")
        rows, boxes = [], []

        def box(x, ytop, w, txt, h=None, ec=BLACK, lw=AXW, align="left"):
            h = h or height(txt)
            ax.add_patch(Rectangle((x, ytop - h), w, h, fc=WHITE, ec=ec, lw=lw))
            if align == "center":
                t = ax.text(x + w / 2, ytop - h / 2, txt, ha="center", va="center", linespacing=1.25)
            else:
                t = ax.text(x + PAD, ytop - h / 2, txt, ha="left", va="center", linespacing=1.25)
            boxes.append((t, x, ytop - h, w, h))
            return (x, ytop - h, w, h)

        def arrow(x0, y0, x1, y1):
            ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                        arrowprops=dict(arrowstyle="-|>", lw=AXW, color=BLACK, shrinkA=0, shrinkB=0, mutation_scale=7))

        def rec(label, v, box_name, flow):
            rows.append(dict(flow=flow, box=box_name, label=label, value=v))

        def row(ytop, x, w, main_txt, sx, sw, sides, align="center"):
            """A main box with its side boxes (records or reports that leave the flow), joined by arrows."""
            hs = [height(s_) for s_ in sides]
            need = sum(hs) + 3 * (len(sides) - 1) if sides else 0
            h = max(height(main_txt), need)
            b = box(x, ytop, w, main_txt, h=h, align=align)
            yy = ytop - (h - need) / 2
            for s_, hh in zip(sides, hs):
                box(sx, yy, sw, s_)
                arrow(x + w, yy - hh / 2, sx, yy - hh / 2)
                yy -= hh + 3
            return b

        def down(b_from, ytop, x):
            arrow(x, b_from[1], x, ytop)

        DB, OM = "databases", "other methods"
        xm, xo = MX + MW / 2, OX + OW / 2
        y = H - 3
        ax.text((MX + SX + SW) / 2, y, "Identification of studies via databases", ha="center", va="top", fontweight="bold")
        ax.text((OX + PX + PW) / 2, y, "Identification of studies via other methods", ha="center", va="top", fontweight="bold")
        y -= 6.5

        # ---------------- row 1: identification
        srcs = [(k, v) for k, v in idn.items() if isinstance(v, int) and k not in ("records_before_deduplication",
                                                                                  "duplicates_removed")]
        par = [f"Records identified {nfmt(idn['records_before_deduplication'])}"]
        for k, v in srcs:
            par.append((f"{k}: {v}", True))
            rec(k, v, "Records identified", DB)
        rec("Records before deduplication", idn["records_before_deduplication"], "Records identified", DB)
        b1 = row(y, MX, MW, fit(par, MW), SX, SW, [fit([f"Duplicate records removed {nfmt(idn['duplicates_removed'])}"], SW)],
                 align="left")
        rec("Duplicate records removed", idn["duplicates_removed"], "Duplicates removed", DB)
        for k, v in idn["other_sources"].items():   # kept in the file of the values; drawn through prisma_other_methods.json
            rec(k, v, "Other sources as counted in prisma_counts.json (not drawn as such)", DB)

        par = [f"Records identified {nfmt(o_id)}"]
        for r in O["records_identified"]:
            par.append((f"{r['source']} {nfmt(r['n'])}", True))
            rec(r["source"], r["n"], "Records identified", OM)
        rec("Records identified by other methods", o_id, "Records identified", OM)
        sides = []
        if o_ns:
            par_s = [f"Records excluded before retrieval {nfmt(o_ns)}"]
            for r in O["records_excluded_before_retrieval"]:
                par_s.append((f"{r['reason']} {nfmt(r['n'])}", True))
                rec(r["reason"], r["n"], "Records excluded before retrieval", OM)
            rec("Records excluded before retrieval", o_ns, "Records excluded before retrieval", OM)
            sides.append(fit(par_s, PW))
        o1 = row(y, OX, OW, fit(par, OW), PX, PW, sides, align="left")

        # ---------------- row 2: screening (databases only)
        y2 = b1[1] - GAP
        down(b1, y2, xm)
        kept = scr["systematic_reviews_kept_for_reference_checking"]
        b2 = row(y2, MX, MW, fit([f"Records screened {nfmt(scr['records_screened'])}"], MW), SX, SW,
                 [fit([f"Records excluded on title and abstract {nfmt(scr['excluded_on_title_abstract'])}",
                       (f"of which systematic reviews kept to check their reference lists {nfmt(kept)}", True)], SW)])
        rec("Records screened", scr["records_screened"], "Records screened", DB)
        rec("Records excluded on title and abstract", scr["excluded_on_title_abstract"], "Records excluded", DB)
        rec("of which systematic reviews kept to check their reference lists", kept, "Records excluded", DB)

        # ---------------- row 3: retrieval
        y3 = b2[1] - GAP
        down(b2, y3, xm)
        dup = ft["duplicate_publications_(preprint_of_included_record)"]
        b3 = row(y3, MX, MW, fit([f"Reports sought for retrieval {nfmt(ft['reports_sought'])}"], MW), SX, SW,
                 [fit([f"Not retrieved in the first search {nfmt(ft['not_retrieved'])}"], SW),
                  fit([f"Duplicate reports of an included study {nfmt(dup)}"], SW)])
        nr = boxes[-2]                              # the box "Not retrieved in the first search": (text, x, ybottom, w, h)
        rec("Reports sought for retrieval", ft["reports_sought"], "Reports sought", DB)
        rec("Not retrieved in the first search", ft["not_retrieved"], "Reports not retrieved", DB)
        rec("Duplicate reports of an included study", dup, "Duplicate publications", DB)
        assert o1[1] > y3 + 2, "the first box of the other methods reaches the row of the retrieval"
        down(o1, y3, xo)
        sides = [fit([f"Reports not retrieved {nfmt(O['reports_not_retrieved'])}"], PW)] if O["reports_not_retrieved"] else []
        o3 = row(y3, OX, OW, fit([f"Reports sought for retrieval {nfmt(O['reports_sought'])}"], OW), PX, PW, sides)
        rec("Reports sought for retrieval", O["reports_sought"], "Reports sought", OM)
        rec("Reports not retrieved", O["reports_not_retrieved"], "Reports not retrieved", OM)

        # ---------------- row 4: eligibility
        y4 = min(b3[1], o3[1]) - GAP
        down(b3, y4, xm)
        rn = {"not_AVR": "Not aortic valve replacement", "not_robotic": "Not robotic",
              "no_original_patients": "No original patients", "other": "Other"}
        ex = ft["excluded_on_full_text"]
        n_ex = sum(ex.values())
        par = [f"Reports excluded {nfmt(n_ex)}"]
        rec("Reports excluded on full text (sum of the reasons)", n_ex, "Reports excluded", DB)
        for k, v in ex.items():
            par.append((f"{rn.get(k, k)} {nfmt(v)}", True))
            rec(rn.get(k, k), v, "Reports excluded", DB)
        b4 = row(y4, MX, MW, fit([f"Reports assessed on full text {nfmt(ft['assessed_on_full_text'])}"], MW), SX, SW,
                 [fit(par, SW), fit([f"Eligibility unclear {nfmt(ft['eligibility_unclear'])}"], SW)])
        rec("Reports assessed on full text", ft["assessed_on_full_text"], "Reports assessed", DB)
        rec("Eligibility unclear", ft["eligibility_unclear"], "Eligibility unclear", DB)
        down(o3, y4, xo)
        sides = []
        if o_ex:
            par_s = [f"Reports excluded {nfmt(o_ex)}"]
            for r in O["reports_excluded"]:
                par_s.append((f"{r['reason']} {nfmt(r['n'])}", True))
                rec(r["reason"], r["n"], "Reports excluded", OM)
            sides.append(fit(par_s, PW))
        o4 = row(y4, OX, OW, fit([f"Reports assessed {nfmt(O['reports_assessed'])}"], OW), PX, PW, sides)
        rec("Reports assessed", O["reports_assessed"], "Reports assessed", OM)
        rec("Reports excluded (sum of the reasons)", o_ex, "Reports excluded", OM)

        # ---------------- row 5: included from the databases
        y5 = b4[1] - GAP
        down(b4, y5, xm)
        b5 = box(MX, y5, MW, fit([f"Publications included from the databases {nfmt(ft['included_publications'])}"], MW),
                 align="center")
        rec("Publications included from the databases", ft["included_publications"], "Included from the databases", DB)

        # ---------------- version 4: reports without full text, requested again after the analyses
        FPB = font_manager.FontProperties(family=plt.rcParams["font.family"], size=FS, weight="bold")
        title, line = [], ""
        for word in RA["title"].split(" "):
            trial = (line + " " + word) if line else word
            if line and TextPath((0, 0), trial, size=FS, prop=FPB).get_extents().width * 25.4 / 72 > BW - 2 * PAD:
                title.append(line)
                line = word
            else:
                line = trial
        title = "\n".join(title + [line])
        def tn(key):                                # name of a table, never split between "Table" and its number
            return RA[key].replace("Table S", "Table\u00a0S")
        body = fit([f"Candidate reports without full text {nfmt(RA['candidates_without_full_text'])}: {cc['not_retrieved']} not "
                    f"retrieved, {cc['systematic_reviews']} systematic reviews, "
                    f"{cc['from_reference_lists_and_citations']} candidates from reference lists and citations",
                    f"Resolved {nfmt(RA['resolved'])}",
                    (f"Reports of one patient each (n\u00a0=\u00a0{rs['single_patient_reports']}; {tn('table_single_patient_reports')}); "
                     f"one of them, {RA['single_patient_report_already_included']}, was already among the "
                     f"{fin['publications_of_the_first_selection']} publications", True),
                    (f"Not eligible after reading the full text (n\u00a0=\u00a0{rs['not_eligible_after_full_text']}; "
                     f"{tn('table_not_eligible')})", True),
                    (f"Excluded by the authors on title and abstract without full text "
                     f"(n\u00a0=\u00a0{rs['excluded_on_title_and_abstract']}; {tn('table_excluded_on_title_and_abstract')})", True),
                    (f"Duplicate of an included report (n\u00a0=\u00a0{rs['duplicate_of_an_included_report']}; "
                     f"{RA['duplicate_report']})", True),
                    f"Still without full text (n\u00a0=\u00a0{RA['still_without_full_text']}; "
                    f"{tn('table_still_without_full_text')})"], BW)
        t1 = ax.text(SX + PAD, y5 - PAD, title, ha="left", va="top", linespacing=1.25, fontweight="bold")
        t2 = ax.text(SX + PAD, y5 - PAD, body, ha="left", va="top", linespacing=1.25)
        rr = fig.canvas.get_renderer()                # measured heights: title, a small space, body
        h1 = t1.get_window_extent(rr).height * 25.4 / fig.dpi
        h2 = t2.get_window_extent(rr).height * 25.4 / fig.dpi
        t2.set_y(y5 - PAD - h1 - 2.0)
        hq = 2 * PAD + h1 + 2.0 + h2
        ax.add_patch(Rectangle((SX, y5 - hq), BW, hq, fc=WHITE, ec=BLACK, lw=AXW))
        boxes.append((t1, SX, y5 - hq, BW, hq))
        boxes.append((t2, SX, y5 - hq, BW, hq))
        xch = (SX + SW + OX) / 2                    # channel between the side boxes and the flow of the other methods
        assert SX + BW > xch + 2, "the new block does not reach the channel of its arrow"
        ynr = nr[2] + nr[4] / 2
        ax.plot([nr[1] + nr[3], xch, xch], [ynr, ynr, y5 + 2], color=BLACK, lw=AXW, solid_capstyle="butt",
                solid_joinstyle="miter")
        arrow(xch, y5 + 5, xch, y5)
        RQ = "Requested again after the analyses"
        rec("Candidate reports without full text", RA["candidates_without_full_text"], RQ, DB)
        rec("of which not retrieved in the first search", cc["not_retrieved"], RQ, DB)
        rec("of which systematic reviews", cc["systematic_reviews"], RQ, DB)
        rec("of which candidates from reference lists and citations", cc["from_reference_lists_and_citations"], RQ, DB)
        rec("Resolved", RA["resolved"], RQ, DB)
        rec(f"Reports of one patient each ({RA['table_single_patient_reports']})", rs["single_patient_reports"], RQ, DB)
        rec(f"of which already among the publications of the first selection ({RA['single_patient_report_already_included']})",
            rs["single_patient_reports_already_included"], RQ, DB)
        rec(f"Not eligible after reading the full text ({RA['table_not_eligible']})", rs["not_eligible_after_full_text"], RQ, DB)
        rec(f"Excluded by the authors on title and abstract without full text ({RA['table_excluded_on_title_and_abstract']})",
            rs["excluded_on_title_and_abstract"], RQ, DB)
        rec(f"Duplicate of an included report ({RA['duplicate_report']})", rs["duplicate_of_an_included_report"], RQ, DB)
        rec(f"Still without full text ({RA['table_still_without_full_text']})", RA["still_without_full_text"], RQ, DB)

        # ---------------- row 6: all publications included; the other methods join here
        y6 = min(b5[1] - GAP, y5 - hq - 3.0)        # below the new block, with room for the label of the joining arrow
        down(b5, y6, xm)
        b6 = box(MX, y6, MW, fit([f"Publications included {nfmt(F['eligible_publications'])}"], MW), align="center")
        ym = b6[1] + b6[3] / 2
        ax.plot([xo, xo], [o4[1], ym], color=BLACK, lw=AXW, solid_capstyle="butt")
        arrow(xo, ym, MX + MW, ym)
        ax.text(SX, ym + 1.2, f"Publications included from other methods {nfmt(O['publications_included'])}", ha="left",
                va="bottom")
        rec("Publications included from other methods", O["publications_included"], "Included from other methods", OM)
        rec("Publications included", F["eligible_publications"], "Publications included", "both")

        # ---------------- row 7: final count (wide box)
        y7 = b6[1] - GAP
        down(b6, y7, xm)
        up = fin["unique_patients"]
        FW = OX + OW - MX                          # wide box: the second line of the count stays on one line
        b7 = box(MX, y7, FW, fit([f"{fin['publications']} publications ({fin['publications_of_the_first_selection']} of the first "
                                  f"selection and {fin['further_single_patient_reports']} further reports of one patient each),",
                                  f"{fin['patients_reported']} patients reported ({fin['patients_of_the_first_selection']}\u00a0+\u00a0"
                                  f"{fin['patients_added']}), {up[0]} to {up[1]} unique patients (upper limit "
                                  f"{fin['unique_patients_upper_first_selection']}\u00a0+\u00a0{fin['patients_added']})",
                                  f"{RA['single_patient_report_already_included']} is in both lists and counts once."], FW),
                 ec=RAVR, lw=1.5)
        rec("Publications", fin["publications"], "Final count", "both")
        rec("of which of the first selection", fin["publications_of_the_first_selection"], "Final count", "both")
        rec("of which further reports of one patient each", fin["further_single_patient_reports"], "Final count", "both")
        rec("Patients reported", fin["patients_reported"], "Final count", "both")
        rec("of which in the publications of the first selection", fin["patients_of_the_first_selection"], "Final count", "both")
        rec("of which in the reports of one patient each", fin["patients_added"], "Final count", "both")
        rec("Unique patients, lower count", up[0], "Final count", "both")
        rec("Unique patients, upper count", up[1], "Final count", "both")
        rec("Unique patients, upper count of the first selection", fin["unique_patients_upper_first_selection"],
            "Final count", "both")

        # ---------------- the three stages, on the left
        for name, top_, bot_ in (("Identification", b1[1] + b1[3], b1[1]), ("Screening", b2[1] + b2[3], b4[1]),
                                 ("Included", b5[1] + b5[3], b7[1])):
            ax.plot([5.2, 5.2], [bot_, top_], color=GREY, lw=AXW, solid_capstyle="butt")
            ax.text(2.6, (top_ + bot_) / 2, name, rotation=90, ha="center", va="center", fontweight="bold")
        return fig, rows, boxes, b7[1]

    fig, rows, boxes, ybot = layout(260)            # first pass: only to measure the height
    plt.close(fig)
    fig, rows, boxes, ybot = layout(260 - ybot + 3)
    problems = []
    fig.canvas.draw()
    rnd = fig.canvas.get_renderer()
    mm = fig.dpi / 25.4
    for t, x, yb, w, h in boxes:                    # every text inside its box
        e = t.get_window_extent(rnd)
        if e.x0 < x * mm + 0.5 or e.x1 > (x + w) * mm - 0.5 or e.y0 < yb * mm + 0.5 or e.y1 > (yb + h) * mm - 0.5:
            problems.append(f"text outside its box: {t.get_text()!r}")
    for pr in problems:
        print("   ", pr)
    return problems + save(fig, out, "Supplementary_Figure_S1", rows, dpi=dpi, tiff=tiff)


# ---------------------------------------------------------------- Supplementary Figure S2
def figure_S2(D, out):
    F = D["figure_S2"]
    L = F["rows"]
    n = len(L)
    n_centres = sum(1 for r in L if r["kind"] == "centre")
    PITCH = 9.5
    H = 22 + PITCH * n + 12
    fig = new_fig(175, H)
    rows = []
    ax = ax_mm(fig, 116, 22, 34, PITCH * n)
    tr = xmm(fig, ax)
    xC, xE, xA, xP, xR = 2, 46, 55, 88, 174
    kw = dict(transform=tr, fontweight="bold", va="center")
    yh = -0.95
    ax.text(xC, yh, "Centre", ha="left", **kw)
    ax.text(xE, yh, "Events/n", ha="center", **kw)
    ax.text(xA, yh, "Age (years)", ha="left", **kw)
    ax.text(xP, yh, "Concomitant\nprocedures", ha="left", linespacing=1.1, **kw)
    ax.text(xR, yh, "% (95% CI)", ha="right", **kw)
    for k, r in enumerate(L):
        centre = r["kind"] == "centre"
        col = RAVR if centre else GREY
        if centre:
            ax.plot([100 * r["lo"], 100 * r["hi"]], [k, k], color=col, lw=LW, solid_capstyle="butt")
            ax.plot([100 * r["p"]], [k], marker=MRK["RAVR"], ms=MS, color=col, lw=0, zorder=3)
        else:                                       # reference total: diamond that spans the confidence interval, as in Figure 2
            ax.add_patch(Polygon([(100 * r["lo"], k), (100 * r["p"], k - 0.22), (100 * r["hi"], k), (100 * r["p"], k + 0.22)],
                                 closed=True, fc=col, ec=col, lw=0.5, zorder=3))
        ax.text(xC, k, wrap(r["label"], 30), transform=tr, ha="left", va="center", linespacing=1.1)
        ax.text(xE, k, f"{r['x']}/{r['n']}", transform=tr, ha="center", va="center")
        ax.text(xA, k, r["age"]["text"], transform=tr, ha="left", va="center")
        ax.text(xP, k, r["concomitant"]["text"], transform=tr, ha="left", va="center")
        ax.text(xR, k, f"{pct(r['p'])} ({pct(r['lo'])}-{pct(r['hi'])})", transform=tr, ha="right", va="center")
        rows.append(dict(label=r["label"], kind=r["kind"], report=r["report"], events=r["x"], n=r["n"], proportion=r["p"],
                         lo=r["lo"], hi=r["hi"], interval=r["interval"], age=r["age"]["text"],
                         age_statistic=r["age"]["statistic"], concomitant_procedures=r["concomitant"]["text"],
                         concomitant_events=r["concomitant"]["x"], concomitant_n=r["concomitant"]["n"]))
    rows.append(dict(label="Homogeneity among the centres (Fisher-Freeman-Halton exact test)", kind="P value",
                     proportion=F["homogeneity_three_centres_exact_p"]))
    ax.axhline(n_centres - 0.5, color=GREY, lw=AXW, ls=(0, (3, 3)))
    ax.set_ylim(n - 0.45, -0.55)
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.set_xlim(0, 70)
    ax.set_xticks(range(0, 71, 10))
    ax.set_xlabel("Re-exploration for bleeding (%)")
    light_grid(ax)
    tmm(fig, xC, 7.5, F["footnote"], ha="left", va="center")
    return save(fig, out, "Supplementary_Figure_S2", rows)


# ---------------------------------------------------------------- Supplementary Figure S3
def figure_S3(D, out, dpi=600, tiff=False):
    F = D["figure_S3"]
    fig = new_fig(120, 90)
    rows = []
    ax = ax_mm(fig, 17, 13, 99, 73)
    cur = F["curve"]
    x = [100 * c["relative_reduction"] for c in cur]
    y = [c["patients_required"] for c in cur]
    lo, hi = F["published_unique_patients"]
    wt = F["world_total_stated"]
    ax.set_yscale("log")
    ax.axhspan(lo, hi, **BAND, zorder=0)
    ax.axhline(wt, color=GREY, lw=LW, ls=(0, (4, 3)), zorder=1)
    ax.plot(x, y, color=RAVR, lw=LW, marker=MRK["RAVR"], ms=MS, zorder=3)
    lab_pts = {}
    for c in cur:
        rows.append(dict(label="Patients required", relative_reduction=c["relative_reduction"],
                         value=c["patients_required"]))
        if any(abs(c["relative_reduction"] - t) < 1e-9 for t in (0.3, 0.5)):
            lab_pts[round(100 * c["relative_reduction"])] = ax.annotate(
                thousands(c["patients_required"]), (100 * c["relative_reduction"], c["patients_required"]),
                xytext=(4, 4), textcoords="offset points", ha="left", va="bottom", color=RAVR)
    t_wt = ax.annotate(F["label_world_total"], (min(x), wt), xytext=(0, 2.5), textcoords="offset points",
                       ha="left", va="bottom", color=GREY)
    t_pb = ax.annotate(F["label_published"], (min(x), lo), xytext=(0, -2.5), textcoords="offset points",
                       ha="left", va="top", color=GREY)
    rows.append(dict(label="Unique patients published, lower count", value=lo))
    rows.append(dict(label="Unique patients published, upper count", value=hi))
    rows.append(dict(label="Procedures stated to have been performed worldwide", value=wt))
    rows.append(dict(label="Mortality expected with conventional surgery",
                     value=F["mortality_expected_with_conventional_surgery"]))
    rows.append(dict(label="One-sided alpha", value=F["one_sided_alpha"]))
    rows.append(dict(label="Power", value=F["power"]))
    ax.set_xlim(min(x) - 2, max(x) + 2)
    ax.set_xticks(x[::2])
    d0 = np.floor(np.log10(min(lo, min(y)) * 0.6))
    tk = [t for d in range(int(d0), int(np.ceil(np.log10(max(y)))) + 1) for t in (10 ** d, 2 * 10 ** d, 5 * 10 ** d)
          if min(lo, min(y)) * 0.6 <= t <= max(y) * 1.25]
    ax.set_ylim(min(lo, min(y)) * 0.6, max(y) * 1.25)
    ax.set_yticks(tk)
    ax.set_yticklabels([thousands(int(t)) for t in tk])
    ax.minorticks_off()
    ax.set_xlabel("Relative reduction in operative mortality (%)")
    ax.set_ylabel("Patients required")
    light_grid(ax, "both")
    # ---- final version: the band is read back from the axes, and the two labels must be clear of the curve
    band = [p_ for p_ in ax.patches if p_.get_zorder() == 0]
    assert len(band) == 1, "Supplementary Figure S3: one grey band expected"
    ys = band[0].get_path().vertices[:, 1] if not hasattr(band[0], "get_height") else \
        np.array([band[0].get_y(), band[0].get_y() + band[0].get_height()])
    assert (float(ys.min()), float(ys.max())) == (367.0, 425.0), f"band drawn from {ys.min()} to {ys.max()}, not 367 to 425"
    assert lab_pts[30].get_text() == "8173" and lab_pts[50].get_text() == "2722", "labels of the points at 30% and 50%"
    assert "367 to 425" in t_pb.get_text() and "408" not in t_pb.get_text(), "label of the band"
    fig.canvas.draw()
    rnd = fig.canvas.get_renderer()
    pts = ax.transData.transform(np.column_stack([x, y]))
    dense = np.vstack([np.linspace(pts[i], pts[i + 1], 200) for i in range(len(pts) - 1)])
    for t_ in (t_wt, t_pb):
        b = t_.get_window_extent(rnd).expanded(1.02, 1.3)
        assert not np.any((dense[:, 0] > b.x0) & (dense[:, 0] < b.x1) & (dense[:, 1] > b.y0) & (dense[:, 1] < b.y1)), \
            "a label overlaps the curve: " + t_.get_text()
    return save(fig, out, "Supplementary_Figure_S3", rows, dpi=dpi, tiff=tiff)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else HERE
    f_d = sys.argv[2] if len(sys.argv) > 2 else F_D
    f_o = sys.argv[3] if len(sys.argv) > 3 else F_O
    with open(f_d, encoding="utf-8") as f:
        J = json.load(f)
    D = J["Z_figure_data"]
    O = None
    if os.path.exists(f_o):
        with open(f_o, encoding="utf-8") as f:
            O = json.load(f)
    print("figure data:", J["version"], "| Arial:", ARIAL)
    if not ARIAL:
        print("WARNING: Arial not found. This is a proof with a font of the same widths: the final files need Arial.")
    problems = []
    problems += figure_1(D, out)
    problems += figure_2(D, out)
    problems += figure_3(D, out)
    if O is None:                                   # the other five figures do not wait for the flow of the other methods
        print(f"Supplementary_Figure_S1: NOT DRAWN, {f_o} is missing")
        problems.append("Supplementary Figure S1 not drawn: prisma_other_methods.json is missing")
    else:
        problems += figure_S1(D, O, out)
    problems += figure_S2(D, out)
    problems += figure_S3(D, out)
    print("automatic control:", "clean" if not problems else f"{len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
