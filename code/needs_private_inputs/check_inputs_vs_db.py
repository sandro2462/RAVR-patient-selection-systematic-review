"""Cross-check: every key input used in faseD_analisi.py must be found, as printed, in a quote of database_v2
for the same publication (rid) or trial. Usage: python check_inputs_vs_db.py PATH_TO_database_v2"""
import csv, os, sys, re
R = sys.argv[1]
def load(p):
    with open(p, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))
rows = []
for name in ("preoperative.csv", "anatomy_selection.csv", "technique.csv", "outcomes.csv", "comparators.csv"):
    for r in load(os.path.join(R, name)):
        r["_table"] = name
        rows.append(r)
def norm(s):
    s = s.replace("­", "").replace("\n", " ")
    s = re.sub(r"[\x00-\x1f]", " ", s)
    return re.sub(r"\s+", " ", s)
def find(key, needles):
    """key = rid or trial name; all needles must appear in ONE quote (after whitespace normalisation)."""
    hits = []
    for r in rows:
        if r.get("rid") == key or r.get("trial") == key:
            q = norm(r.get("quote", ""))
            if all(n in q for n in needles):
                hits.append((r["_table"], r.get("page", ""), q[:110]))
    return hits
CHECKS = [
 # robotic consortium cuts
 ("R0349", ["1.6", "0.7%", "10.8", "3.3%"], "first20 PROM 1.6, PROMM 10.8"),
 ("R0349", ["no operative 30-day mortality", "no major morbidity"], "first20 no death, no major morbidity"),
 ("R0381", ["1.5%", "0.7%"], "first50 PROM 1.5"),
 ("R0381", ["10.1%", "3.1%"], "first50 PROMM 10.1"),
 ("R0381", ["no operative or 30-day mortality"], "first50 no death"),
 ("R0381", ["reoperation for bleeding"], "first50 no reoperation for bleeding (major morbidity sentence)"),
 ("R0381", ["101 patients"], "101 non-robotic SAVR"),
 ("R0381", ["43 (42.5%)", "22 (21.8%)"], "reasons 43, 22"),
 ("R0381", ["12 (11.9%)"], "reason 12"),
 ("R0381", ["11 (10.9%)"], "reason 11 (endocarditis / redo)"),
 ("R0381", ["2 (2.0%)"], "reason 2 failed TAVR"),
 ("R0483", ["Predicted risk of mortality (%) 1.7"], "cut212 PROM mean 1.7"),
 ("R0483", ["Predicted risk of major morbidity or mortality (%) 10.7"], "cut212 PROMM mean 10.7"),
 ("R0483", ["Operative mortality 2 (0.9%)"], "cut212 deaths 2"),
 ("R0483", ["Stroke 2 (0.9%)"], "cut212 stroke 2"),
 ("R0483", ["Renal failure requiring dialysis 3 (1.4%)"], "cut212 dialysis 3"),
 ("R0483", ["Prolonged ventilation (>24 h) 10 (4.7%)"], "cut212 ventilation 10"),
 ("R0483", ["Reoperation 16 (7.6%)"], "cut212 reoperation 16"),
 ("R0483", ["all for evacuation of hemothorax"], "cut212 reoperations all for hemothorax"),
 ("R0530", ["Predicted risk of mortality (%) 1.5 (0.7, 2.2)"], "cut300 PROM median"),
 ("R0530", ["Predicted risk of major morbidity or mortality (%) 10.1 (7.1, 16.2)"], "cut300 PROMM median"),
 ("R0530", ["Operative mortality 2 (0.7%)"], "cut300 deaths 2"),
 ("R0530", ["Stroke 3 (1.0%)"], "cut300 stroke 3"),
 ("R0530", ["Renal failure requiring dialysis 5 (1.7%)"], "cut300 dialysis 5"),
 ("R0530", ["Prolonged ventilation (>24 hours) 13 (4.3%)"], "cut300 ventilation 13"),
 ("R0530", ["Reoperation 25 (8.3%)"], "cut300 reoperation 25"),
 ("R0530", ["Age 67 (59, 72)"], "age median and quartiles"),
 ("R0530", ["Unicuspid/bicuspid aortic valve 134 (44.7%)"], "bicuspid 134"),
 ("R0530", ["Severe aortic stenosis 257 (85.7%)"], "severe AS 257"),
 ("R0530", ["68 (22.7%)"], "AR 3+ 68"),
 ("R0530", ["50 (16.7%)"], "AR 4+ 50"),
 ("R0530", ["Valve type (mechanical) 80 (26.67%)"], "mechanical 80"),
 ("R0530", ["Concomitant surgery 51 (17.0%)"], "concomitant 51"),
 ("R0530", ["Death 4 (2.4%)"], "1-year deaths 4"),
 ("R0548", ["33 cases"], "Chicago n 33"),
 ("R0548", ["STS score was 2.3"], "Chicago PROM 2.3"),
 ("R0548", ["No perioperative mortality or stroke"], "Chicago no death"),
 ("R0522", ["Reoperation for bleeding 3 [12]"], "Barcelona reoperation 3"),
 ("R0546", ["six for bleeding"], "Riyadh six for bleeding"),
 # direct comparison
 ("R0542", ["Low 120 (69.0) 200 (43.6) 100 (69.4) 85 (59.0)"], "strata low"),
 ("R0542", ["Intermediate 47 (27.0) 154 (33.6) 39 (27.1) 54 (37.5)"], "strata intermediate"),
 ("R0542", ["High 7 (4.0) 105 (22.8) 5 (3.5) 5 (3.5)"], "strata high"),
 ("R0542", ["1-year mortality 2 (1.3) 18 (12.5)"], "1-year deaths 2 vs 18"),
 ("R0542", ["Of the 18 deaths in the TAVR group, 4 were from cardiac causes"], "4 cardiac deaths"),
 ("R0542", ["Hospital mortality 1 (0.7) 3 (2.1)"], "hospital deaths"),
 ("R0542", ["New stroke 1 (0.7) 6 (4.1)"], "stroke"),
 ("R0542", ["New pacemaker 3 (2.6) 11 (7.6)"], "pacemaker"),
 ("R0542", ["paravalvular leak 1 (0.7) 31 (21.5)"], "PVL 30 days"),
 ("R0542", ["Reoperation was required in 8 RAVR patients (5.6%)"], "reoperation 8"),
 ("R0542", ["Bicuspid aortic valve 82 (47.1) 40 (8.7) <.0001 67 (46.5) 20 (13.9)"], "bicuspid matched"),
 ("R0542", ["Renal failure 3 (1.7) 28 (6.1) .022 2 (1.4) 7 (4.8)"], "renal failure"),
 ("R0542", ["Coronary disease 25 (14.4) 117 (25.5) .003 20 (13.9) 31 (21.5)"], "coronary disease"),
 ("R0542", ["mitral regurgitation 17 (9.8) 96 (20.9) <.0001 10 (7.0) 17 (11.8)"], "MR"),
 ("R0542", ["tricuspid regurgitation 6 (3.5) 37 (8.1) .039 3 (2.1) 8 (5.5)"], "TR"),
 ("R0542", ["preoperative AI 61 (35.3) 71 (15.5) <.0001 41 (28.5) 31 (21.5)"], "AI"),
 ("R0542", ["Male sex 109 (62.6) 239 (52.1) .017 91 (63.2) 80 (55.6)"], "male"),
 ("R0542", ["Hypertension 155 (89.1) 426 (92.8) .127 130 (90.1) 134 (93.1)"], "hypertension"),
 ("R0542", ["Cerebrovascular disease 30 (17.2) 65 (14.2) .162 25 (17.4) 21 (14.6)"], "cerebrovascular"),
 ("R0542", ["Liver disease 9 (5.2) 32 (7.0) .019 6 (4.2) 8 (5.6)"], "liver"),
 ("R0542", ["Vascular disease 35 (20.1) 95 (20.7) .871 30 (20.8) 27 (18.8)"], "vascular"),
 ("R0542", ["NYHA III or IV 105 (60.3) 286 (62.3) .137 85 (59.0) 86 (61.1)"], "NYHA"),
 ("R0542", ["Diabetes 147 (84.5) 341 (74.3) .011 115 (79.8) 109 (75.7)"], "diabetes"),
 ("R0542", ["Age, y 67 ± 9.3 79.4 ± 8.5 <.0001 69 ± 6.7 70 ± 7.5"], "age"),
 # trials
 ("PARTNER3", ["2/496 (0.4) 4/454 (0.9)"], "PARTNER 3 arm sizes 496/454"),
 ("PARTNER3", ["From any cause 0.4% (2) 1.1% (5)", "1.0% (5) 2.5% (11)"], "PARTNER 3 deaths 30d and 1y"),
 ("PARTNER3", ["Cardiac death 0.4% (2) 0.9% (4)", "0.8% (4) 2.0% (9)"], "PARTNER 3 cardiac deaths 1y"),
 ("PARTNER3", ["STS score§ 1.9±0.7 1.9±0.6"], "PARTNER 3 PROM"),
 ("EVOLUT_LR", ["Death from any cause 0.5 1.3", "2.4 3.0"], "Evolut deaths as-treated"),
 ("EVOLUT_LR", ["Death from cardiovascular cause 0.5 1.3", "1.7 2.6"], "Evolut CV deaths"),
 ("EVOLUT_LR", ["STS-PROM — %† 1.9±0.7 1.9±0.7"], "Evolut PROM"),
 ("NOTION2", ["Death from any cause 2.1 1.1 2.0 (0.4–10.7)"], "NOTION-2 1y deaths"),
 ("NOTION2", ["Death from any cause 0.5 1.1 0.5 (0.04 to 5.9)"], "NOTION-2 30d deaths"),
 ("NOTION2", ["Death from cardiovascular cause 2.1 1.1 2.0 (0.4–10.7)"], "NOTION-2 CV deaths"),
 ("NOTION2", ["Bicuspid aortic valve, no. (%) 49 (26.2) 51 (27.9)"], "NOTION-2 arm sizes via bicuspid counts"),
 ("DEDICATE", ["Death from any cause 18 2.6 42 6.2"], "DEDICATE 1y deaths ITT"),
 ("DEDICATE", ["All-cause death 5 0.7 10 1.5"], "DEDICATE 30d deaths ITT"),
 ("DEDICATE", ["Cardiovascular death 14 2.0 30 4.4"], "DEDICATE CV deaths ITT"),
 ("DEDICATE", ["Median STS-PROM score (IQR) — %‡ 1.8 (1.2–2.4) 1.9 (1.2–2.5)"], "DEDICATE PROM median"),
 ("NOTION", ["All-cause death† 3 (2.1) 5 (3.7) 0.43 7 (4.9) 10 (7.5)"], "NOTION deaths"),
 ("NOTION", ["Cardiovascular death† 3 (2.1) 5 (3.7) 0.43 6 (4.3) 10 (7.5)"], "NOTION CV deaths"),
 ("NOTION", ["STS-PROM score, % 2.9", "3.1"], "NOTION PROM"),
 ("SURTAVI", ["Mean — % 4.4±1.5 4.5±1.6"], "SURTAVI PROM"),
 ("PARTNER2A", ["From any cause 39 (3.9) 41 (4.1) 0.78 123 (12.3) 124 (12.9)"], "PARTNER 2A deaths ITT"),
 ("PARTNER2A", ["From cardiac causes 33 (3.3) 32 (3.2) 0.92 70 (7.1) 77 (8.1)"], "PARTNER 2A cardiac deaths ITT"),
 ("PARTNER2A", ["STS risk score‡ 5.8±2.1 5.8±1.9"], "PARTNER 2A PROM"),
 ("COREVALVE_HR", ["All-cause – no. (%) 13 (3.3) 16 (4.5) 0.43 55 (14.2) 67 (19.1)"], "CoreValve deaths"),
 ("COREVALVE_HR", ["Cardiovascular – no. (%) 12 (3.1) 16 (4.5) 0.32 40 (10.4) 44 (12.8)"], "CoreValve CV deaths"),
 ("COREVALVE_HR", ["Mean estimate — % 7.3±3.0 7.5±3.2 7.3±3.0 7.5±3.4"], "CoreValve PROM"),
 ("PARTNER1A", ["From any cause 12 (3.4) 22 (6.5) 0.07 84 (24.2) 89 (26.8)"], "PARTNER 1A deaths ITT"),
 ("PARTNER1A", ["89/351 (25.4) 84/348 (24.1)"], "PARTNER 1A arm sizes 348/351"),
 ("PARTNER1A", ["From cardiac causes 11 (3.2) 10 (3.0) 0.90 47 (14.3) 40 (13.0)"], "PARTNER 1A cardiac deaths ITT"),
]
ok = 0; bad = []
for key, needles, what in CHECKS:
    h = find(key, needles)
    if h: ok += 1
    else: bad.append((key, what, needles))
print(f"checks: {len(CHECKS)}  found in database quotes: {ok}  NOT found: {len(bad)}")
for b in bad: print("  NOT FOUND:", b)
