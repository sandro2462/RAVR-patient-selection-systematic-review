#!/usr/bin/env python3
"""MANITOBA 1, ravr_selection, Phase E. Writes centres_long.csv (one row per centre and outcome).

Every value below was read on the rendered PDF page named in `image` (phaseE/pdf_pages/), on 2026-11-22,
by one reader (the AI coordinator). Rule of the PI: zero only when the report declares the absence of
the event; otherwise "non riportato" and the centre leaves that outcome. No imputation.
A generic statement ("uneventful course", "no complications") is NOT taken as a declared zero for a
specific event; discharge home of every patient is taken as declared absence of hospital death.

Usage: python faseE_build_centres_long.py [OUTFILE]
"""
import csv
import sys

OUTCOMES = ["operative_mortality", "stroke", "new_permanent_pacemaker",
            "reexploration_for_bleeding", "renal_failure_with_dialysis", "conversion_to_sternotomy"]
NR = "non riportato"
SEEN = "sì"
NOPDF = "non verificato sul PDF"

# centre: (table, country, report, rid, source_id, pdf, n, period, age, risk_score, concomitant, centre_note)
CENTRES = {
    "Morgantown": ("main", "USA", "Jagadeesan 2025 (propensity-matched cohort)", "R0542", "S5129a8ff6cc1",
                   "Propensity match Badhwar.pdf", 144,
                   "RAVR between January 2020 and June 2023 (p. 2)",
                   "69 ± 6.7 years, matched 144 (all 174: 67 ± 9.3), Table 1 p. 6",
                   "STS risk class, matched 144: low 100 (69.4), intermediate 39 (27.1), high 5 (3.5); no mean or median printed (Table 1 p. 6)",
                   "33 (19.0%) of all 174 RAVR, plus root enlargement 23 (13.2%) (p. 4); not printed for the matched 144",
                   "Matched cohort of 144 used: no outcome is printed for all 174. Darehzereshki 2023 not used: outcomes printed only for 19 of 170 patients"),
    "Barcelona": ("main", "Spain", "Sandoval 2025", "R0522", "S472d1f4d06ce", "Spain.pdf", 25,
                  "December 2021 until October 2024 (p. 4)",
                  "66 [58.5–71.8] years, median [IQR] (Table 1 p. 5)",
                  "EuroSCORE II 0.9 [0.76–1.3] %, median [IQR] (Table 1 p. 5); STS not printed",
                  "1 of 25 (transaortic septal myectomy) (p. 4)", ""),
    "Riyadh": ("main", "Saudi Arabia", "Khaliel 2025", "R0546", "S9c825996a6e6", "Saudi Arabia.pdf", 15,
               "between March 2022 and November 2024 (p. 2)",
               "38.6 ± 14.4 years (Table 1 p. 3)",
               "STS score 0.6 (0.4–1.1) %, median (Q1–Q3) (Table 1 p. 3)",
               "5 of 15 (33.3%): mitral repair 1, mitral replacement 3, ascending aortoplasty 1 (Table 2 p. 4)", ""),
    "Chicago": ("main", "USA", "Kitahara 2025 (Ann Cardiothorac Surg)", "R0548", "S3d9788cafb4f", "R0548_oa.pdf", 33,
                "first case 2019, end not stated (submitted January 2025) (p. 2)",
                "mean 71 years (p. 2)", "mean STS score 2.3 (p. 2)",
                "11 of 33: mitral repair 5, endoscopic coronary bypass 2, AF ablation 4 (p. 2)",
                "Totally endoscopic technique with rapid-deployment valve: not the Morgantown technique. Text also states 61 robotic AVR in all"),
    "Rochester": ("main", "USA", "Danesh 2025, abstract ECTSS 2025 CQ35", "", "", "not in the project", 10,
                  "not provided", "not provided", "not provided", "not provided",
                  "Values supplied by the PI; abstract not in the project: not verified on the PDF"),
    # small centres (fewer than 10 patients) and techniques earlier than 2020: sensitivity analysis only
    "Paris": ("small", "France", "Folliguet 2005", "R0032", "S187fadf07676", "Paris.pdf", 5,
              "February to September 2004", "59 years (range 35–82)", "not printed", "not stated",
              "technique earlier than 2020"),
    "London Ontario": ("small", "Canada", "Nagaoka 2020", "R0288", "Sbb38031e6e1f", "Canada.pdf", 2,
                       "May to June 2018", "per case", "per case", "none stated", "technique earlier than 2020; sutureless valve"),
    "Chongqing": ("small", "China", "Sun 2022", "R0371", "Se007dbd3e24e", "China.pdf", 4,
                  "December 2016 to July 2018", "42.8 ± 6.2 years (range 32–49)", "not printed", "not stated",
                  "technique earlier than 2020; totally endoscopic"),
    "Tottori": ("small", "Japan", "Yoshikawa 2023", "R0432", "S1ccd4c37aaad", "Japan 2 cases.pdf", 2,
                "not stated", "per case", "per case", "not stated", ""),
    "Taipei": ("small", "Taiwan", "Wei LY 2025", "R0538", "S672b840da4d4", "Taiwan.pdf", 8,
               "January 2015 to November 2024", "63.2 ± 6.8 years (robotic group, p. 4)", "not extracted",
               "8 of 8 (combined aortic and mitral surgery)",
               "independence from the consortium uncertain (Taipei contributes 9 to Wei 2025); period starts before 2020"),
    "Cleveland": ("small", "USA", "Koprivanac 2026", "R0643", "S83836e2b9cd3", "Cleveland clinic.pdf", 7,
                  "March to July 2025", "66 ± 8 years", "not extracted", "not stated", "transcervical technique"),
    "Philadelphia": ("small", "USA", "Toubat 2026", "R0629", "Scad0a3a67161", "toubat.pdf", 1,
                     "not stated", "single case", "STS 1.6% (p. 3)", "planned PCI on day 1", "single case"),
    "Suita": ("small", "Japan", "Honda 2026", "R0620", "S315ca4228a7e", "R0620_oa.pdf", 1,
              "not stated", "61 years", "not extracted", "none stated", "single case"),
    "Milwaukee": ("small", "USA", "Balkhy 2018", "R0235", "S4351f33fb5a0", "Chicago 4.pdf", 1,
                  "2010", "single case", "not extracted", "none stated", "technique earlier than 2020; stentless valve; single case"),
}

J = "S5129a8ff6cc1"; S = "S472d1f4d06ce"; K = "S9c825996a6e6"; C = "S3d9788cafb4f"
# (centre, outcome): (events, definition as printed, page, quote, image, note)
D = {
    ("Morgantown", "operative_mortality"): (1, "Hospital mortality", 7, "Hospital mortality 1 (0.7) 3 (2.1) .314",
        f"{J}_p007_0-0-1-055_150.png", "Text p. 4: 'no difference in in-hospital or 30-day mortality'"),
    ("Morgantown", "stroke"): (1, "New stroke", 7, "New stroke 1 (0.7) 6 (4.1) .056", f"{J}_p007_0-0-1-055_150.png",
        "Text p. 4 prints the TAVR value as 4.2%"),
    ("Morgantown", "new_permanent_pacemaker"): (3, "New pacemaker", 7, "New pacemaker 3 (2.6) 11 (7.6) .028",
        f"{J}_p007_0-0-1-055_150.png",
        "DISCORDANCE: table prints 3 (2.6), text p. 4 prints 3 [2.1%]; 3/144 = 2.1%. Denominator 144 (column header) used"),
    ("Morgantown", "reexploration_for_bleeding"): (8, "Reoperation for evacuation of a postoperative hemothorax", 4,
        "Reoperation was required in 8 RAVR patients (5.6%) for evacuation of a postoperative hemothorax.",
        f"{J}_p004_0-05-1-1_150.png", "Not a row of Table 2; 8/144 = 5.6% confirms the matched denominator"),
    ("Morgantown", "renal_failure_with_dialysis"): (None, "", "", "", f"{J}_p007_0-0-1-055_150.png",
        "Not among the outcomes of Table 2 nor in the text. 'Renal failure' in Table 1 is a baseline characteristic"),
    ("Morgantown", "conversion_to_sternotomy"): (0, "Operative conversion to sternotomy", 4,
        "There were 2 operative conversions to sternotomy in the TAVR group (cardiac arrest and coronary occlusion) and none in the RAVR group.",
        f"{J}_p004_0-05-1-1_150.png", ""),
    ("Barcelona", "operative_mortality"): (0, "Survival at discharge", 5, "Survival at discharge 25 [100]",
        f"{S}_p005_0-05-1-1_150.png", "Text p. 4: 'In-hospital survival was 100%.'"),
    ("Barcelona", "stroke"): (1, "Cerebrovascular accident", 5, "Cerebrovascular accident 1 [4]",
        f"{S}_p005_0-05-1-1_150.png", "Text p. 4: CVA with complete recovery at discharge"),
    ("Barcelona", "new_permanent_pacemaker"): (0, "Permanent pacemaker", 5, "Permanent pacemaker 0",
        f"{S}_p005_0-05-1-1_150.png", ""),
    ("Barcelona", "reexploration_for_bleeding"): (3, "Reoperation for bleeding", 5, "Reoperation for bleeding 3 [12]",
        f"{S}_p005_0-05-1-1_150.png", ""),
    ("Barcelona", "renal_failure_with_dialysis"): (None, "", 5, "Acute kidney injury 2 [8]",
        f"{S}_p005_0-05-1-1_150.png", "Only 'Acute kidney injury 2 [8]' is printed: stage and dialysis not stated"),
    ("Barcelona", "conversion_to_sternotomy"): (0, "Conversion to sternotomy", 5, "Conversion to sternotomy 0",
        f"{S}_p005_0-05-1-1_150.png", ""),
    ("Riyadh", "operative_mortality"): (0, "Hospital mortality", 4,
        "There were no reported cases of new stroke, permanent pacemaker insertion, SSI, myocardial infarction, or hospital mortality.",
        f"{K}_p004_0-0-1-055_150.png", ""),
    ("Riyadh", "stroke"): (0, "New stroke", 4,
        "There were no reported cases of new stroke, permanent pacemaker insertion, SSI, myocardial infarction, or hospital mortality.",
        f"{K}_p004_0-0-1-055_150.png", ""),
    ("Riyadh", "new_permanent_pacemaker"): (0, "Permanent pacemaker insertion", 4,
        "There were no reported cases of new stroke, permanent pacemaker insertion, SSI, myocardial infarction, or hospital mortality.",
        f"{K}_p004_0-0-1-055_150.png", ""),
    ("Riyadh", "reexploration_for_bleeding"): (6, "Reoperation for bleeding", 4,
        "Seven patients (46.7%) underwent reoperation—six for bleeding and one for valve failure.",
        f"{K}_p004_0-0-1-055_150.png", "Table 3 (p. 5) prints only 'Reoperation 7 (46.7)', all causes"),
    ("Riyadh", "renal_failure_with_dialysis"): (3, "AKI requiring temporary dialysis", 4,
        "AKI requiring temporary dialysis occurred in 3 patients (20.0%).", f"{K}_p004_0-0-1-055_150.png", ""),
    ("Riyadh", "conversion_to_sternotomy"): (0, "Conversion to sternotomy", 4,
        "No patient required conversion to sternotomy (Table 2).", f"{K}_p004_0-05-1-1_150.png", ""),
    ("Chicago", "operative_mortality"): (0, "Perioperative mortality", 2, "No perioperative mortality or stroke was observed.",
        f"{C}_p002_0-045-055-1_150.png", ""),
    ("Chicago", "stroke"): (0, "Perioperative stroke", 2, "No perioperative mortality or stroke was observed.",
        f"{C}_p002_0-045-055-1_150.png", ""),
    ("Chicago", "conversion_to_sternotomy"): (0, "Conversion to sternotomy", 2, "There were no conversions to sternotomy.",
        f"{C}_p002_0-045-055-1_150.png", ""),
    ("Rochester", "operative_mortality"): (0, "operative deaths", "", "", "", "value supplied by the PI"),
    ("Rochester", "stroke"): (0, "stroke", "", "", "", "value supplied by the PI"),
    ("Rochester", "new_permanent_pacemaker"): (0, "new pacemaker", "", "", "", "value supplied by the PI"),
    ("Rochester", "conversion_to_sternotomy"): (0, "conversion", "", "", "", "value supplied by the PI"),
    # ---- small centres
    ("Paris", "operative_mortality"): (0, "death", 1, "There were no incisional conversions, death, stokes, or reoperations for bleeding.",
        "S187fadf07676_p001_incisional_conversions.png", "'stokes' as printed"),
    ("Paris", "stroke"): (0, "strokes ('stokes')", 1, "There were no incisional conversions, death, stokes, or reoperations for bleeding.",
        "S187fadf07676_p001_incisional_conversions.png", ""),
    ("Paris", "reexploration_for_bleeding"): (0, "reoperations for bleeding", 1,
        "There were no incisional conversions, death, stokes, or reoperations for bleeding.",
        "S187fadf07676_p001_incisional_conversions.png", ""),
    ("Paris", "conversion_to_sternotomy"): (0, "incisional conversions", 1,
        "There were no incisional conversions, death, stokes, or reoperations for bleeding.",
        "S187fadf07676_p001_incisional_conversions.png", ""),
    ("London Ontario", "operative_mortality"): (0, "both discharged home", 3, "They were discharged home at days 4 and 10 after operation",
        "Sbb38031e6e1f_p003_discharged_home.png", "absence of hospital death taken from discharge home of both patients"),
    ("London Ontario", "conversion_to_sternotomy"): (0, "conversion to sternotomy", 1,
        "There were no major complications during the procedures and no conversion to sternotomy.",
        "Sbb38031e6e1f_p001_no_conversion_to_sternotomy.png", ""),
    ("Chongqing", "operative_mortality"): (0, "mortality", 1, "There was no mortality and no procedure-related morbidity.",
        "Se007dbd3e24e_p001_procedure_related_morbidity.png", ""),
    ("Chongqing", "reexploration_for_bleeding"): (0, "revision for bleeding", 2,
        "No conversions, no revision for bleeding, wound infection, and renal failure occurred.",
        "Se007dbd3e24e_p002_No_conversions.png", "sentence ends on p. 3 (Se007dbd3e24e_p003_occurred.png)"),
    ("Chongqing", "renal_failure_with_dialysis"): (0, "renal failure", 2,
        "No conversions, no revision for bleeding, wound infection, and renal failure occurred.",
        "Se007dbd3e24e_p002_No_conversions.png", "no renal failure declared, hence no dialysis"),
    ("Chongqing", "conversion_to_sternotomy"): (0, "conversions", 2,
        "No conversions, no revision for bleeding, wound infection, and renal failure occurred.",
        "Se007dbd3e24e_p002_No_conversions.png", ""),
    ("Tottori", "operative_mortality"): (0, "both discharged", 1,
        "Both patients had an uneventful postoperative course and were discharged without any adverse events.",
        "S1ccd4c37aaad_p001_uneventful_postoperative_cours.png",
        "'without any adverse events' is generic: not taken as a declared zero for the other outcomes"),
    ("Taipei", "operative_mortality"): (0, "Mortality, robotic procedures", 6, "Mortality 0 (0.0) 0 (0.0) 0 (0.0)",
        "S672b840da4d4_p006_140.png", "robotic column; n = 8 from the text of p. 4"),
    ("Taipei", "conversion_to_sternotomy"): (0, "Conversion, robotic procedures", 6, "Conversion 0 (0.0) 0 (0.0) 0 (0.0)",
        "S672b840da4d4_p006_140.png", "type of conversion not specified in the table"),
    ("Cleveland", "operative_mortality"): (0, "deaths", 1, "There were no deaths.", "S83836e2b9cd3_p001_There_were_no_deaths.png", ""),
    ("Cleveland", "new_permanent_pacemaker"): (1, "postoperative pacemaker for complete heart block", 5,
        "The same patient required postoperative pacemaker implantation for complete heart block.", "S83836e2b9cd3_p005_140.png", ""),
    ("Cleveland", "reexploration_for_bleeding"): (2, "take-back for bleeding exploration", 5,
        "There was 1 conversion to partial sternotomy during a take-back for bleeding exploration after admission to the intensive care unit. [...] One patient was taken back on postoperative day 1 for bleeding concerns and was explored through video-assisted thoracoscopic surgery (VATS), which revealed no bleeding source.",
        "S83836e2b9cd3_p005_140.png",
        "AMBIGUOUS: two different patients were taken back (the report later separates them); one exploration was negative. Counted 2"),
    ("Cleveland", "conversion_to_sternotomy"): (1, "conversion to partial sternotomy (postoperative, during take-back)", 5,
        "There was 1 conversion to partial sternotomy during a take-back for bleeding exploration after admission to the intensive care unit.",
        "S83836e2b9cd3_p005_140.png", "postoperative, partial sternotomy; not an intraoperative conversion"),
    ("Philadelphia", "operative_mortality"): (0, "discharged home", 2, "Discharged home in stable condition",
        "Scad0a3a67161_p002_Discharged_home_in_stable.png", ""),
    ("Suita", "operative_mortality"): (0, "discharged", 1, "The patient was extubated within 5 h and discharged on POD 20.",
        "S315ca4228a7e_p001_discharged_on_POD_20.png", ""),
    ("Milwaukee", "operative_mortality"): (0, "discharged", 3, "The patient was discharged from the hospital in 7 days",
        "S4351f33fb5a0_p003_third.png", ""),
    ("Milwaukee", "new_permanent_pacemaker"): (1, "permanent pacemaker for third-degree heart block", 3,
        "The post-operative course was complicated by third-degree heart block, requiring a permanent pacemaker.",
        "S4351f33fb5a0_p003_third.png", ""),
}

# consortium report: reference total only, never a row of the analysis
W = "Sa08e195555dd"
CONSORTIUM = dict(report="Wei 2025 (10 centres)", rid="R0530", source_id=W, pdf="Multinational.pdf", n=300,
    period="between January 2020 and July 2024 (p. 3)", age="67 (59, 72) years, median [25th, 75th] (Table 1 p. 5)",
    risk="STS predicted risk of mortality 1.5 (0.7, 2.2) %, median (Table 1 p. 5); text p. 4 prints 1.6%",
    concomitant="51 (17.0%) (Table 2 p. 5); root enlargement 30 (10.0%)",
    sites="with own report: Morgantown 217, Barcelona 22, Riyadh 13. WITHOUT own data: Houston 14, Madison 11, Taipei 9, Sao Paulo 6, Prague 3, Sydney 3, Boston 2 (p. 3)",
    rows={
        "operative_mortality": (2, "Operative mortality", 6, "Operative mortality 2 (0.7%)", f"{W}_p006_0-0-1-06_150.png", "text p. 4: 'two 30-day operative mortalities (0.7%)'"),
        "stroke": (3, "Stroke", 6, "Stroke 3 (1.0%)", f"{W}_p006_0-0-1-06_150.png", ""),
        "new_permanent_pacemaker": (7, "Permanent pacemaker", 6, "Permanent pacemaker 7 (2.3%)", f"{W}_p006_0-0-1-06_150.png",
            "DISCORDANCE: table 7 (2.3%); text p. 4 '2.6% (7/300)'; discussion p. 5 '2.8%'. 7/300 = 2.3%"),
        "reexploration_for_bleeding": (25, "Reoperation (re-thoracotomy for evacuation of haemothorax)", 6, "Reoperation 25 (8.3%)",
            f"{W}_p006_0-0-1-06_150.png", "text p. 4: 'no 30-day valve-related reoperations, but 8.3% required re-thoracotomy for evacuation of haemothorax'"),
        "renal_failure_with_dialysis": (5, "Renal failure requiring dialysis", 6, "Renal failure requiring dialysis 5 (1.7%)", f"{W}_p006_0-0-1-06_150.png", ""),
        "conversion_to_sternotomy": (0, "Conversion to sternotomy", 5, "Conversion to sternotomy 0 (0%)", f"{W}_p005_150.png", ""),
    })

FIELDS = ["table", "centre", "country", "report", "rid", "source_id", "pdf_file", "n_centre", "outcome", "status",
          "events", "denominator", "definition_as_printed", "page", "quote", "image_checked", "checked_on_pdf", "note",
          "period_as_printed", "age_as_printed", "risk_score_as_printed", "concomitant_as_printed", "centre_note"]


def rows():
    out = []
    for centre, (table, country, report, rid, sid, pdf, n, period, age, risk, conc, cnote) in CENTRES.items():
        for o in OUTCOMES:
            ev, defn, page, quote, image, note = D.get((centre, o), (None, "", "", "", "", ""))
            verified = NOPDF if centre == "Rochester" else SEEN
            if ev is None:
                status, events, den = NR, "", ""
                if not note:
                    note = "outcome not named in the report"
                if centre == "Rochester":
                    note = "not among the values supplied by the PI"
            else:
                status, events, den = "riportato", ev, n
            out.append(dict(table=table, centre=centre, country=country, report=report, rid=rid, source_id=sid, pdf_file=pdf,
                            n_centre=n, outcome=o, status=status, events=events, denominator=den, definition_as_printed=defn,
                            page=page, quote=quote, image_checked=("phaseE/pdf_pages/" + image) if image else "",
                            checked_on_pdf=verified, note=note, period_as_printed=period, age_as_printed=age,
                            risk_score_as_printed=risk, concomitant_as_printed=conc, centre_note=cnote))
    c = CONSORTIUM
    for o in OUTCOMES:
        ev, defn, page, quote, image, note = c["rows"][o]
        out.append(dict(table="consortium_reference", centre="Consortium total (not a centre)", country="10 centres", report=c["report"],
                        rid=c["rid"], source_id=c["source_id"], pdf_file=c["pdf"], n_centre=c["n"], outcome=o, status="riportato",
                        events=ev, denominator=c["n"], definition_as_printed=defn, page=page, quote=quote,
                        image_checked="phaseE/pdf_pages/" + image, checked_on_pdf=SEEN, note=note, period_as_printed=c["period"],
                        age_as_printed=c["age"], risk_score_as_printed=c["risk"], concomitant_as_printed=c["concomitant"],
                        centre_note="Reference total only; includes the patients of Morgantown, Barcelona and Riyadh. Sites " + c["sites"]))
    return out


if __name__ == "__main__":
    fn = sys.argv[1] if len(sys.argv) > 1 else "centres_long.csv"
    with open(fn, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows())
    print(fn, len(rows()), "rows")
