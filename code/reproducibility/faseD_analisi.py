#!/usr/bin/env python3
"""
MANITOBA 1 - Phase D, version 1.2 (2026-11-22). Robotic aortic valve replacement (RAVR):
are the favourable outcomes attributable to the technique or to patient selection?

Changes from version 1.1 (same day). No input was added or changed: both additions use values
already confirmed on the page images.
  A. Reference populations: the observed/expected ratio of operative mortality is now also
     computed in the TAVI arms of the same trials (arms with a printed mean STS-PROM) and in
     both arms together. Keys: reference_tavi_arms, reference_tavi_pooled,
     reference_tavi_by_risk_stratum, reference_both_arms_pooled, reference_n_patients and the
     quotients of the robotic ratio by each of them.
  B. Direct comparison with TAVI: cardiac death at 1 year. The causes of the two deaths after
     RAVR are not printed, so at most two were cardiac, against four after TAVI. Keys:
     cardiac_death_1y, share_of_difference_in_deaths_that_is_noncardiac.
  C. Re-exploration for bleeding by centre: the originating centre against the other two
     centres that report it (key originating_centre_vs_others), as a cross-check of the
     analysis by centre of Phase E.
  D. The two preliminary figures are written only with the option --preliminary-figures:
     the figures of the manuscript are produced separately, in the house style of the journal.

Changes from version 1.0 (2026-11-21), after the visual verification of all 225 inputs
(phaseD_verification_report_v1.0_2026-11-21.md: no input changed):
  1. PARTNER 1A: mean STS-PROM and age of the two arms filled in (primary paper, table 1,
     page 5). The surgical arm now enters the reference observed/expected ratio, which is
     defined on every surgical arm with a printed mean STS-PROM (seven arms instead of six).
     The six-arm result of version 1.0 is kept as a sensitivity analysis.
  2. Badhwar 2024 prints "1.7 +/- 1.3" in the table and "median 1.7%" in the text. The value
     is used as a mean (primary); a lognormal scenario in which it is a median and a
     tipping-point calculation are added.
  3. New independent cohort: Mayo Clinic, Rochester (Danesh 2025, conference abstract,
     10 patients). Census: 25 eligible publications, 1,047 patients summed, 366 to 407 unique.
  4. World total of procedures claimed by the pioneering group (over 500, October 2026) added
     to the information-size block.
  5. Jagadeesan 2025: facts read on the page images (propensity variables, unmatched TAVI
     cohort, label of the paravalvular-leak rows, denominators implied by printed percentages).
  6. Journal versions of the two figures (Figure_1, Figure_2), without in-figure headline.
No method was changed.

Aggregate-data benchmark analyses. No individual patient data, no pooling of
overlapping cohorts, no causal estimate of a technique effect.

Every input below is a value printed in a source publication and stored in
database_v2 (project MANITOBA1/projects/ravr_selection) with page and quote.
The 225 inputs of version 1.0 were all confirmed on the page images. The script writes
the full list to faseD_input_da_verificare.csv; when the checked list of version 1.0 is
given as third argument, its verification columns are carried over by key.

Usage:
    python faseD_analisi.py OUTDIR [N_INPUT_CHECKS] [CHECKED_CSV_OF_VERSION_1_0] [--preliminary-figures]

Requires: numpy, scipy, matplotlib.
"""
import csv
import json
import math
import os
import sys

import numpy as np
from scipy import stats

# ----------------------------------------------------------------------------
# 1. INPUTS (value, source id, page, what is printed)
# ----------------------------------------------------------------------------
INPUT_LOG = []  # filled by V()


def V(value, src, page, printed, key):
    """Register one input value with its provenance and return the value."""
    INPUT_LOG.append({"key": key, "value": value, "source": src, "page": page,
                      "as_printed": printed, "checked_on_pdf": "no"})
    return value


# --- 1a. Nested reports of the WVU-led consortium (same database, successive cuts)
CUTS = {
    "first20": dict(
        label="First 20 (Morgantown; Badhwar 2021)",
        n=V(20, "R0349 Badhwar 2021", 3, "Twenty consecutive patients", "first20.n"),
        prom_mean=V(1.6, "R0349 Badhwar 2021", 3, "mean predicted risk of mortality was 1.6 +/- 0.7%", "first20.prom_mean"),
        promm_mean=V(10.8, "R0349 Badhwar 2021", 3, "composite mean risk of mortality and major morbidity was 10.8 +/- 3.3%", "first20.promm_mean"),
        deaths=V(0, "R0349 Badhwar 2021", 4, "no operative 30-day mortality", "first20.deaths"),
        stroke=V(0, "R0349 Badhwar 2021", 4, "no major morbidity (renal failure, prolonged ventilation, stroke, reoperation for bleeding, or infection)", "first20.stroke"),
        renal=0, vent=0, reop=0),
    "first50": dict(
        label="First 50 (Morgantown; Wei 2022)",
        n=V(50, "R0381 Wei 2022", 3, "50 consecutive patients", "first50.n"),
        prom_mean=V(1.5, "R0381 Wei 2022", 3, "STS predicted risk of mortality was 1.5% +/- 0.7% (abstract: 1.54%)", "first50.prom_mean"),
        promm_mean=V(10.1, "R0381 Wei 2022", 3, "composite risk of mortality and major morbidity was 10.1% +/- 3.1%", "first50.promm_mean"),
        deaths=V(0, "R0381 Wei 2022", 4, "no operative or 30-day mortality", "first50.deaths"),
        stroke=V(0, "R0381 Wei 2022", 4, "no major morbidity (renal failure, prolonged ventilation, stroke, reoperation for bleeding, or infection)", "first50.stroke"),
        renal=0, vent=0, reop=0),
    "cut212": dict(
        label="212 patients, 4 sites (Badhwar 2024)",
        n=V(212, "R0483 Badhwar 2024", 4, "Table header (n = 212)", "cut212.n"),
        prom_mean=V(1.7, "R0483 Badhwar 2024", 4, "Predicted risk of mortality (%) 1.7 +/- 1.3", "cut212.prom_mean"),
        promm_mean=V(10.7, "R0483 Badhwar 2024", 4, "Predicted risk of major morbidity or mortality (%) 10.7 +/- 6.9", "cut212.promm_mean"),
        deaths=V(2, "R0483 Badhwar 2024", 4, "Operative mortality 2 (0.9%)", "cut212.deaths"),
        stroke=V(2, "R0483 Badhwar 2024", 4, "Stroke 2 (0.9%)", "cut212.stroke"),
        renal=V(3, "R0483 Badhwar 2024", 4, "Renal failure requiring dialysis 3 (1.4%)", "cut212.renal"),
        vent=V(10, "R0483 Badhwar 2024", 4, "Prolonged ventilation (>24 h) 10 (4.7%)", "cut212.vent"),
        reop=V(16, "R0483 Badhwar 2024", 4, "Reoperation 16 (7.6%); text: 7.5%, all for evacuation of hemothorax", "cut212.reop")),
    "cut300": dict(
        label="300 patients, 10 sites (Wei 2025)",
        n=V(300, "R0530 Wei 2025", 5, "Table 1 header (n = 300)", "cut300.n"),
        prom_median=V(1.5, "R0530 Wei 2025", 5, "Predicted risk of mortality (%) 1.5 (0.7, 2.2); text: median 1.6%", "cut300.prom_median"),
        prom_q1=0.7, prom_q3=2.2,
        promm_median=V(10.1, "R0530 Wei 2025", 5, "Predicted risk of major morbidity or mortality (%) 10.1 (7.1, 16.2)", "cut300.promm_median"),
        promm_q1=7.1, promm_q3=16.2,
        deaths=V(2, "R0530 Wei 2025", 6, "Operative mortality 2 (0.7%)", "cut300.deaths"),
        stroke=V(3, "R0530 Wei 2025", 6, "Stroke 3 (1.0%)", "cut300.stroke"),
        renal=V(5, "R0530 Wei 2025", 6, "Renal failure requiring dialysis 5 (1.7%)", "cut300.renal"),
        vent=V(13, "R0530 Wei 2025", 6, "Prolonged ventilation (>24 hours) 13 (4.3%)", "cut300.vent"),
        reop=V(25, "R0530 Wei 2025", 6, "Reoperation 25 (8.3%); text: re-thoracotomy for evacuation of haemothorax", "cut300.reop")),
}

# --- 1b. Profile of the index cohort (Wei 2025, n = 300)
PROFILE = dict(
    n=300,
    age_median=V(67, "R0530 Wei 2025", 5, "Age 67 (59, 72)", "profile.age_median"),
    age_q1=V(59, "R0530 Wei 2025", 5, "Age 67 (59, 72)", "profile.age_q1"),
    age_q3=V(72, "R0530 Wei 2025", 5, "Age 67 (59, 72)", "profile.age_q3"),
    bicuspid=V(134, "R0530 Wei 2025", 5, "Unicuspid/bicuspid aortic valve 134 (44.7%)", "profile.bicuspid"),
    severe_as=V(257, "R0530 Wei 2025", 5, "Severe aortic stenosis 257 (85.7%)", "profile.severe_as"),
    ar3=V(68, "R0530 Wei 2025", 5, "Aortic regurgitation 3+ 68 (22.7%)", "profile.ar3"),
    ar4=V(50, "R0530 Wei 2025", 5, "Aortic regurgitation 4+ 50 (16.7%)", "profile.ar4"),
    mechanical=V(80, "R0530 Wei 2025", 5, "Valve type (mechanical) 80 (26.67%)", "profile.mechanical"),
    concomitant=V(51, "R0530 Wei 2025", 5, "Concomitant surgery 51 (17.0%)", "profile.concomitant"),
    oneyear_deaths=V(4, "R0530 Wei 2025", 6, "1-year outcomes (n = 163): Death 4 (2.4%)", "profile.oneyear_deaths"),
    oneyear_n=V(163, "R0530 Wei 2025", 6, "1-year outcomes (n = 163)", "profile.oneyear_n"),
)
# Morgantown RAVR cohort before matching (Jagadeesan 2025), for the age distribution
MORGANTOWN_AGE = dict(
    mean=V(67.0, "R0542 Jagadeesan 2025", 6, "Age, y 67 +/- 9.3 (unmatched RAVR, n = 174)", "morgantown.age_mean"),
    sd=V(9.3, "R0542 Jagadeesan 2025", 6, "Age, y 67 +/- 9.3 (unmatched RAVR, n = 174)", "morgantown.age_sd"))

# --- 1c. Independent robotic cohort with a printed mean STS-PROM
CHICAGO = dict(
    label="Chicago, 33 patients (Kitahara 2025)",
    n=V(33, "R0548 Kitahara 2025", 2, "we have completed 33 cases", "chicago.n"),
    prom_mean=V(2.3, "R0548 Kitahara 2025", 2, "The mean STS score was 2.3", "chicago.prom_mean"),
    deaths=V(0, "R0548 Kitahara 2025", 2, "No perioperative mortality or stroke was observed", "chicago.deaths"))

# --- 1c-bis. Independent robotic cohort added in version 1.1 (conference abstract; median STS-PROM only)
MY = "Danesh 2025 (ECTSS 2025, abstract CQ35)"
MAYO = dict(
    label="Mayo Clinic, Rochester, 10 patients (Danesh 2025, abstract)",
    n=V(10, MY, "abstract", "10 consecutive patients who underwent RAVR at our institution between September 6, 2023, and May 7, 2025", "mayo.n"),
    prom_median=V(0.7, MY, "abstract", "STS PROM was 0.7% [0.6-0.9]", "mayo.prom_median"),
    prom_q1=0.6, prom_q3=0.9,
    age_median=V(66, MY, "abstract", "The median age was 66 years [54-70]", "mayo.age_median"),
    age_q1=54, age_q3=70,
    female=V(3, MY, "abstract", "30% female (of 10)", "mayo.female"),
    severe_as=V(7, MY, "abstract", "Severe aortic stenosis was present in 70% (of 10)", "mayo.severe_as"),
    ar4=V(4, MY, "abstract", "40% had 4+ aortic regurgitation (of 10)", "mayo.ar4"),
    mechanical=V(7, MY, "abstract", "Mechanical prostheses were implanted in 70% (of 10)", "mayo.mechanical"),
    deaths=V(0, MY, "abstract", "There were no operative mortalities, strokes, or new pacemaker implantations", "mayo.deaths"),
    conversions=V(0, MY, "abstract", "No conversions to sternotomy occurred", "mayo.conversions"))

# --- 1d. Re-exploration for bleeding, by published site report
REOP_SITES = [
    dict(label="Morgantown, first 50 (Wei 2022)", events=0, n=50, nested_in="Morgantown"),
    dict(label="Morgantown, matched cohort (Jagadeesan 2025)",
         events=V(8, "R0542 Jagadeesan 2025", 4, "Reoperation was required in 8 RAVR patients (5.6%) for evacuation of a postoperative hemothorax", "reop.morgantown_matched"),
         n=144, nested_in="Morgantown"),
    dict(label="Barcelona (Sandoval 2025)",
         events=V(3, "R0522 Sandoval 2025", 5, "Reoperation for bleeding 3 [12]", "reop.barcelona"), n=25, nested_in="Barcelona"),
    dict(label="Riyadh (Khaliel 2025)",
         events=V(6, "R0546 Khaliel 2025", 4, "Seven patients (46.7%) underwent reoperation - six for bleeding and one for valve failure", "reop.riyadh"), n=15, nested_in="Riyadh"),
]

# --- 1e. Selection denominators
SELECTION = dict(
    morgantown_ravr=50,
    morgantown_nonrobotic=V(101, "R0381 Wei 2022", 5, "SAVR operations nonrobotically in 101 patients, all of whom met relative exclusion criteria", "selection.morgantown_nonrobotic"),
    morgantown_reasons=[
        ("Concomitant procedures (CABG, ascending aorta)", V(43, "R0381 Wei 2022", 5, "43 (42.5%)", "selection.reason_concomitant")),
        ("Emergency, LVEF < 0.25, severe peripheral vascular disease or planned mechanical support", V(22, "R0381 Wei 2022", 5, "22 (21.8%)", "selection.reason_emergent")),
        ("Planned aortic root operation", V(12, "R0381 Wei 2022", 5, "12 (11.9%)", "selection.reason_root")),
        ("Acute bacterial endocarditis", V(11, "R0381 Wei 2022", 5, "11 (10.9%)", "selection.reason_endocarditis")),
        ("Redo operation", V(11, "R0381 Wei 2022", 5, "11 (10.9%)", "selection.reason_redo")),
        ("Failed TAVR", V(2, "R0381 Wei 2022", 5, "2 (2.0%)", "selection.reason_failed_tavr")),
    ],
    barcelona_ravr=25,
    barcelona_months=V(35, "R0522 Sandoval 2025", 4, "December 2021 to October 2024", "selection.barcelona_months"),
    barcelona_isolated_avr_per_year=V(110, "R0522 Sandoval 2025", 2, "median of 110 isolated AVR ... each year", "selection.barcelona_avr_year"),
    barcelona_tavi_per_year=V(150, "R0522 Sandoval 2025", 2, "mean of 150 TAVR each year", "selection.barcelona_tavi_year"),
)

# --- 1f. Evidence census (Code, census_scenarios.csv)
# version 1.1: the Mayo abstract adds one publication and 10 unique patients to the census of version 1.0
CENSUS_V10 = dict(eligible_publications=24, summed=1037, unique_low=356, unique_high=397)
CENSUS = dict(eligible_publications=CENSUS_V10["eligible_publications"] + 1,
              summed=CENSUS_V10["summed"] + MAYO["n"],
              unique_low=CENSUS_V10["unique_low"] + MAYO["n"],
              unique_high=CENSUS_V10["unique_high"] + MAYO["n"],
              consortium=300, morgantown=217,
              world_total_claimed=V(500, "Darehzereshki 2026, JACC Case Rep 31(40):110554", "1",
                                    "over 500 patients have undergone RAVR at established robotic cardiac programs across the world (since January 2020)",
                                    "census.world_total_claimed"))

# --- 1g. Direct comparison RAVR versus TAVI, matched cohorts (Jagadeesan 2025)
J = "R0542 Jagadeesan 2025"
DIRECT = dict(
    n_ravr=144, n_tavi=144,
    strata_ravr=dict(low=V(100, J, 6, "Low 100 (69.4) matched RAVR", "direct.ravr_low"),
                     intermediate=V(39, J, 6, "Intermediate 39 (27.1) matched RAVR", "direct.ravr_int"),
                     high=V(5, J, 6, "High 5 (3.5) matched RAVR", "direct.ravr_high")),
    strata_tavi=dict(low=V(85, J, 6, "Low 85 (59.0) matched TAVR", "direct.tavi_low"),
                     intermediate=V(54, J, 6, "Intermediate 54 (37.5) matched TAVR", "direct.tavi_int"),
                     high=V(5, J, 6, "High 5 (3.5) matched TAVR", "direct.tavi_high")),
    death1y_ravr=V(2, J, 7, "1-year mortality 2 (1.3) [text 1.4%]", "direct.death1y_ravr"),
    death1y_tavi=V(18, J, 7, "1-year mortality 18 (12.5)", "direct.death1y_tavi"),
    cardiac_death1y_tavi=V(4, J, 5, "Of the 18 deaths in the TAVR group, 4 were from cardiac causes (not device related)", "direct.cardiac_death1y_tavi"),
    hosp_death_ravr=V(1, J, 7, "Hospital mortality 1 (0.7)", "direct.hosp_death_ravr"),
    hosp_death_tavi=V(3, J, 7, "Hospital mortality 3 (2.1)", "direct.hosp_death_tavi"),
    stroke_ravr=V(1, J, 7, "New stroke 1 (0.7)", "direct.stroke_ravr"),
    stroke_tavi=V(6, J, 7, "New stroke 6 (4.1)", "direct.stroke_tavi"),
    ppm_ravr=V(3, J, 7, "New pacemaker 3 (2.6) [text 2.1%]", "direct.ppm_ravr"),
    ppm_tavi=V(11, J, 7, "New pacemaker 11 (7.6)", "direct.ppm_tavi"),
    pvl30_tavi=V(31, J, 7, "30-day 2+ paravalvular leak 31 (21.5); grade label to confirm on the PDF", "direct.pvl30_tavi"),
    # version 1.1: facts read on the page images of the same paper (pages 2, 4, 5, 6, 7 of the PDF)
    pvl30_ravr=V(1, J, 7, "30-day 2+ paravalvular leak 1 (0.7)", "direct.pvl30_ravr"),
    pvl1y_ravr=V(2, J, 7, "1-year 2+ paravalvular leak 2 (2.4) [text: 2.3%]", "direct.pvl1y_ravr"),
    pvl1y_tavi=V(47, J, 7, "1-year 2+ paravalvular leak 47 (32.6)", "direct.pvl1y_tavi"),
    pvl1y_pct_ravr_printed=(2.4, 2.3), pvl1y_pct_tavi_printed=(32.6,),
    unmatched_tavi_n_table=V(459, J, 6, "Table 1 header, unmatched TAVR (n = 459)", "direct.unmatched_tavi_n_table"),
    unmatched_tavi_n_text=V(431, J, 2, "all consecutive patients undergoing primary TAVR between January 2017 and December 2020 (n = 431)", "direct.unmatched_tavi_n_text"),
    unmatched_ravr_n=V(174, J, 6, "Table 1 header, unmatched RAVR (n = 174)", "direct.unmatched_ravr_n"),
    unmatched_tavi_age=(V(79.4, J, 6, "Age, y 79.4 +/- 8.5 (unmatched TAVR)", "direct.unmatched_tavi_age"), 8.5),
    unmatched_tavi_low=V(200, J, 6, "STS risk Low 200 (43.6) unmatched TAVR", "direct.unmatched_tavi_low"),
    unmatched_tavi_bicuspid=V(40, J, 6, "Bicuspid aortic valve 40 (8.7) unmatched TAVR", "direct.unmatched_tavi_bicuspid"),
    low_risk_tavi_adoption_year=V(2019, J, 2, "institutional adoption of TAVR for intermediate-risk patients commenced in 2016 and for low-risk patients in 2019", "direct.low_risk_tavi_adoption_year"),
    propensity_variables=("STS predicted risk of mortality", "valve pathology (bicuspid vs tricuspid)"),
    cerebral_protection_tavi=V(56, J, 4, "Of the TAVR patients, 56 (38.9%) underwent cerebral embolic protection", "direct.cerebral_protection_tavi"),
    nyha30_tavi=V(10, J, 7, "30-day NYHA III or IV 10 (9.4) TAVR", "direct.nyha30_tavi"), nyha30_pct_tavi_printed=(9.4,),
    tavi_period=("2017-01", "2020-12"), ravr_period=("2020-01", "2023-06"),
    # Baseline after matching: (label, type, RAVR, TAVI). Binary: counts out of 144.
    baseline_matched=[
        ("Bicuspid valve (matching variable)", "bin", V(67, J, 6, "Bicuspid aortic valve 67 (46.5) vs 20 (13.9)", "direct.bl_bicuspid_ravr"), V(20, J, 6, "Bicuspid aortic valve 67 (46.5) vs 20 (13.9)", "direct.bl_bicuspid_tavi")),
        ("STS risk, low stratum", "bin", 100, 85),
        ("Renal failure", "bin", V(2, J, 6, "Renal failure 2 (1.4) vs 7 (4.8)", "direct.bl_renal_ravr"), V(7, J, 6, "Renal failure 2 (1.4) vs 7 (4.8)", "direct.bl_renal_tavi")),
        ("Coronary disease", "bin", V(20, J, 6, "Coronary disease 20 (13.9) vs 31 (21.5)", "direct.bl_cad_ravr"), V(31, J, 6, "Coronary disease 20 (13.9) vs 31 (21.5)", "direct.bl_cad_tavi")),
        ("Mitral regurgitation > 2+", "bin", V(10, J, 6, ">2+ mitral regurgitation 10 (7.0) vs 17 (11.8)", "direct.bl_mr_ravr"), V(17, J, 6, ">2+ mitral regurgitation 10 (7.0) vs 17 (11.8)", "direct.bl_mr_tavi")),
        ("Tricuspid regurgitation > 2+", "bin", V(3, J, 6, ">2+ tricuspid regurgitation 3 (2.1) vs 8 (5.5)", "direct.bl_tr_ravr"), V(8, J, 6, ">2+ tricuspid regurgitation 3 (2.1) vs 8 (5.5)", "direct.bl_tr_tavi")),
        ("Aortic insufficiency > 2+", "bin", V(41, J, 6, ">2+ preoperative AI 41 (28.5) vs 31 (21.5)", "direct.bl_ai_ravr"), V(31, J, 6, ">2+ preoperative AI 41 (28.5) vs 31 (21.5)", "direct.bl_ai_tavi")),
        ("Male sex", "bin", V(91, J, 6, "Male sex 91 (63.2) vs 80 (55.6)", "direct.bl_male_ravr"), V(80, J, 6, "Male sex 91 (63.2) vs 80 (55.6)", "direct.bl_male_tavi")),
        ("Hypertension", "bin", V(130, J, 6, "Hypertension 130 (90.1) vs 134 (93.1)", "direct.bl_htn_ravr"), V(134, J, 6, "Hypertension 130 (90.1) vs 134 (93.1)", "direct.bl_htn_tavi")),
        ("Cerebrovascular disease", "bin", V(25, J, 6, "Cerebrovascular disease 25 (17.4) vs 21 (14.6)", "direct.bl_cvd_ravr"), V(21, J, 6, "Cerebrovascular disease 25 (17.4) vs 21 (14.6)", "direct.bl_cvd_tavi")),
        ("Liver disease", "bin", V(6, J, 6, "Liver disease 6 (4.2) vs 8 (5.6)", "direct.bl_liver_ravr"), V(8, J, 6, "Liver disease 6 (4.2) vs 8 (5.6)", "direct.bl_liver_tavi")),
        ("Vascular disease", "bin", V(30, J, 6, "Vascular disease 30 (20.8) vs 27 (18.8)", "direct.bl_vasc_ravr"), V(27, J, 6, "Vascular disease 30 (20.8) vs 27 (18.8)", "direct.bl_vasc_tavi")),
        ("Diabetes (as printed; prevalence implausibly high in both groups)", "bin", V(115, J, 6, "Diabetes 115 (79.8) vs 109 (75.7)", "direct.bl_dm_ravr"), V(109, J, 6, "Diabetes 115 (79.8) vs 109 (75.7)", "direct.bl_dm_tavi")),
        ("NYHA class III or IV", "bin", V(85, J, 6, "NYHA III or IV 85 (59.0) vs 86 (61.1)", "direct.bl_nyha_ravr"), V(86, J, 6, "NYHA III or IV 85 (59.0) vs 86 (61.1)", "direct.bl_nyha_tavi")),
        ("Age, years", "cont", (V(69.0, J, 6, "Age, y 69 +/- 6.7 vs 70 +/- 7.5", "direct.bl_age_ravr"), 6.7), (V(70.0, J, 6, "Age, y 69 +/- 6.7 vs 70 +/- 7.5", "direct.bl_age_tavi"), 7.5)),
    ],
)

# --- 1h. Arms of the randomised trials of TAVI versus conventional SAVR (reference populations)
# d30/d1y: all-cause deaths (count, or printed percentage x n when no count is printed)
# c1y: cardiac or cardiovascular deaths at 1 year, as defined by each trial
def pct(p, n):
    return p * n / 100.0


T = []


def trial(name, risk, pop, defn, n_t, n_s, prom_t, prom_s, prom_stat, age_t, age_s,
          d30_t, d30_s, d1y_t, d1y_s, c1y_t, c1y_s, src, pages):
    for arm, n, prom, age, d30, d1y, c1y in (("TAVI", n_t, prom_t, age_t, d30_t, d1y_t, c1y_t),
                                             ("SAVR", n_s, prom_s, age_s, d30_s, d1y_s, c1y_s)):
        T.append(dict(trial=name, risk=risk, arm=arm, population=pop, cause_definition=defn, n=n,
                      prom=prom, prom_stat=prom_stat, age_mean=age[0], age_sd=age[1],
                      d30=d30, d1y=d1y, c1y=c1y))
        what = {"n": "patients in the arm", "prom": f"STS-PROM ({prom_stat})", "d30": "deaths at 30 days",
                "d1y": "deaths at 1 year", "c1y": f"{defn} deaths at 1 year"}
        for k, val in (("n", n), ("prom", prom), ("d30", d30), ("d1y", d1y), ("c1y", c1y)):
            note = "" if val is None or float(val).is_integer() or k == "prom" else " (printed percentage x n: check the percentage)"
            V(None if val is None else round(val, 3), src, pages, f"{name}, {arm} arm, {pop}: {what[k]}{note}",
              f"trial.{name}.{arm}.{k}")


trial("PARTNER 3", "low", "as-treated", "cardiac", 496, 454, 1.9, 1.9, "mean", (73.3, 5.8), (73.6, 6.1),
      2, 5, 5, 11, 4, 9, "PARTNER3 primary + supplement", "5, 42, 48")
trial("Evolut Low Risk", "low", "as-treated", "cardiovascular", 725, 678, 1.9, 1.9, "mean", (74.1, 5.8), (73.6, 5.9),
      pct(0.5, 725), pct(1.3, 678), pct(2.4, 725), pct(3.0, 678), pct(1.7, 725), pct(2.6, 678),
      "EVOLUT_LR primary (percentages only)", "5, 7")
trial("NOTION-2", "low", "intention-to-treat", "cardiovascular", 187, 183, 1.1, 1.1, "median", (71.1, 3.1), (71.0, 3.2),
      pct(0.5, 187), pct(1.1, 183), pct(2.1, 187), pct(1.1, 183), pct(2.1, 187), pct(1.1, 183),
      "NOTION2 primary + supplement (percentages only)", "5, 7, 32")
trial("DEDICATE", "low", "intention-to-treat", "cardiovascular", 701, 713, 1.8, 1.9, "median", (74.3, 4.6), (74.6, 4.2),
      5, 10, 18, 42, 14, 30, "DEDICATE primary + supplement", "5, 7, 35")
trial("NOTION", "low", "as-treated", "cardiovascular", 142, 134, 2.9, 3.1, "mean", (79.2, 4.9), (79.0, 4.7),
      3, 5, 7, 10, 6, 10, "NOTION primary", "4, 6")
trial("SURTAVI", "intermediate", "modified intention-to-treat", "cardiovascular", 864, 796, 4.4, 4.5, "mean", (79.9, 6.2), (79.7, 6.1),
      pct(2.2, 864), pct(1.7, 796), pct(6.7, 864), pct(6.8, 796), pct(4.8, 864), pct(5.5, 796),
      "SURTAVI primary (percentages only)", "5, 7")
trial("PARTNER 2A", "intermediate", "intention-to-treat", "cardiac", 1011, 1021, 5.8, 5.8, "mean", (81.5, 6.7), (81.7, 6.7),
      39, 41, 123, 124, 70, 77, "PARTNER2A primary", "5, 8")
trial("CoreValve High Risk", "high", "as-treated", "cardiovascular", 390, 357, 7.3, 7.5, "mean", (83.1, 7.1), (83.2, 6.4),
      13, 16, 55, 67, 40, 44, "COREVALVE_HR primary + supplement", "5, 29")
trial("PARTNER 1A", "high", "intention-to-treat", "cardiac", 348, 351, 11.8, 11.7, "mean", (83.6, 6.8), (84.5, 6.4),
      12, 22, 84, 89, 47, 40, "PARTNER1A primary", "7, 9")

# Percentages printed by the trials that report no counts (TAVI, SAVR): logged for the visual check
for _name, _src, _vals in (
        ("Evolut Low Risk", "EVOLUT_LR primary, p7 (as-treated)", {"death 30 d": (0.5, 1.3), "death 1 y": (2.4, 3.0), "cardiovascular death 1 y": (1.7, 2.6)}),
        ("NOTION-2", "NOTION2 primary p7 and supplement p32 (intention-to-treat)", {"death 30 d": (0.5, 1.1), "death 1 y": (2.1, 1.1), "cardiovascular death 1 y": (2.1, 1.1)}),
        ("SURTAVI", "SURTAVI primary p7 (modified intention-to-treat)", {"death 30 d": (2.2, 1.7), "death 1 y": (6.7, 6.8), "cardiovascular death 1 y": (4.8, 5.5)})):
    for _what, (_t, _s) in _vals.items():
        V(_t, _src, "", f"{_name}, TAVI arm, {_what}, printed %", f"trialpct.{_name}.TAVI.{_what}")
        V(_s, _src, "", f"{_name}, SAVR arm, {_what}, printed %", f"trialpct.{_name}.SAVR.{_what}")

RISK_ORDER = ["low", "intermediate", "high"]

# One-year all-cause mortality as printed by each trial (Kaplan-Meier or posterior estimate), TAVI then SAVR.
# Used for display; expected counts use events / n.
PRINTED_1Y = {"PARTNER 3": (1.0, 2.5), "Evolut Low Risk": (2.4, 3.0), "NOTION-2": (2.1, 1.1), "DEDICATE": (2.6, 6.2),
              "NOTION": (4.9, 7.5), "SURTAVI": (6.7, 6.8), "PARTNER 2A": (12.3, 12.9),
              "CoreValve High Risk": (14.2, 19.1), "PARTNER 1A": (24.2, 26.8)}

# ----------------------------------------------------------------------------
# 2. STATISTICAL FUNCTIONS
# ----------------------------------------------------------------------------
def pois_ci(o, alpha=0.05):
    """Exact (Garwood) confidence limits for a Poisson count; valid for non-integer o."""
    lo = 0.0 if o <= 0 else stats.chi2.ppf(alpha / 2, 2 * o) / 2
    hi = stats.chi2.ppf(1 - alpha / 2, 2 * (o + 1)) / 2
    return lo, hi


def oe(o, e, alpha=0.05):
    lo, hi = pois_ci(o, alpha)
    return dict(observed=o, expected=e, oe=o / e, lo=lo / e, hi=hi / e)


def oe_ratio(o1, e1, o2, e2, alpha=0.05):
    """Ratio of two O/E ratios with exact conditional limits (binomial on o1 given o1+o2)."""
    ratio = (o1 / e1) / (o2 / e2)
    p_lo = 0.0 if o1 <= 0 else stats.beta.ppf(alpha / 2, o1, o2 + 1)
    p_hi = stats.beta.ppf(1 - alpha / 2, o1 + 1, o2)
    f = e2 / e1
    return dict(ratio=ratio, lo=p_lo / (1 - p_lo) * f, hi=p_hi / (1 - p_hi) * f)


def wilson(x, n, alpha=0.05):
    z = stats.norm.ppf(1 - alpha / 2)
    p = x / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return dict(x=x, n=n, p=p, lo=max(0.0, centre - half), hi=min(1.0, centre + half))


def smd_bin(x1, n1, x2, n2):
    p1, p2 = x1 / n1, x2 / n2
    return (p1 - p2) / math.sqrt((p1 * (1 - p1) + p2 * (1 - p2)) / 2)


def smd_cont(m1, s1, m2, s2):
    return (m1 - m2) / math.sqrt((s1 * s1 + s2 * s2) / 2)


def normal_overlap(m1, s1, m2, s2):
    """Overlapping coefficient of two normal densities (numerical integration)."""
    lo = min(m1 - 8 * s1, m2 - 8 * s2)
    hi = max(m1 + 8 * s1, m2 + 8 * s2)
    x = np.linspace(lo, hi, 200001)
    y = np.minimum(stats.norm.pdf(x, m1, s1), stats.norm.pdf(x, m2, s2))
    return float(np.sum((y[1:] + y[:-1]) / 2 * np.diff(x)))


def fisher_freeman_halton_rx2(events, totals):
    """Exact test of homogeneity of proportions in an r x 2 table (complete enumeration)."""
    events, totals = list(events), list(totals)
    k, tot_events, tot_n = len(events), sum(events), sum(totals)

    def logp(xs):
        return sum(math.lgamma(n + 1) - math.lgamma(x + 1) - math.lgamma(n - x + 1) for x, n in zip(xs, totals)) \
            - (math.lgamma(tot_n + 1) - math.lgamma(tot_events + 1) - math.lgamma(tot_n - tot_events + 1))

    p_obs = logp(events)
    p_val = 0.0

    def rec(i, remaining, acc):
        nonlocal p_val
        if i == k - 1:
            if 0 <= remaining <= totals[i]:
                lp = logp(acc + [remaining])
                if lp <= p_obs + 1e-9:
                    p_val += math.exp(lp)
            return
        for x in range(0, min(totals[i], remaining) + 1):
            rec(i + 1, remaining - x, acc + [x])

    rec(0, tot_events, [])
    return min(1.0, p_val)


def implied_denominators(events, printed_pcts, n_max=144):
    """Denominators n (events <= n <= n_max) for which events / n rounds to one of the printed percentages."""
    out = []
    for n in range(max(1, events), n_max + 1):
        p = 100.0 * events / n
        if any(abs(round(p + 1e-9, 1) - q) < 1e-9 for q in printed_pcts):
            out.append(n)
    return out


def binom_cond_p(o1, e1, o2, e2):
    """One-sided exact conditional P(X <= o1) for H0: equal O/E in the two groups."""
    n = int(round(o1 + o2))
    return float(stats.binom.cdf(int(round(o1)), n, e1 / (e1 + e2)))


def poisson_sample_size(rate0, rate1, alpha_one_sided=0.025, power=0.80, n_max=200000):
    """Smallest n for an exact one-sample Poisson test of rate1 < rate0 that reaches the power
    and keeps it for the following 250 patients (the exact power curve is saw-toothed)."""
    def pw(n):
        lam0, lam1 = n * rate0, n * rate1
        c = int(stats.poisson.ppf(alpha_one_sided, lam0))
        while c >= 0 and stats.poisson.cdf(c, lam0) > alpha_one_sided:
            c -= 1
        return 0.0 if c < 0 else float(stats.poisson.cdf(c, lam1))
    n = 50
    while n < n_max:
        if pw(n) >= power and all(pw(m) >= power for m in range(n, n + 250, 10)):
            return n
        n += 10
    return None


def mantel_haenszel_rr(rows):
    """rows: (events_1, n_1, events_2, n_2). Returns MH risk ratio (group 1 / group 2) and 95% CI
    (Greenland-Robins variance)."""
    num = sum(a * n2 / (n1 + n2) for a, n1, c, n2 in rows)
    den = sum(c * n1 / (n1 + n2) for a, n1, c, n2 in rows)
    rr = num / den
    p = sum(((a + c) * n1 * n2 - a * c * (n1 + n2)) / (n1 + n2) ** 2 for a, n1, c, n2 in rows)
    se = math.sqrt(p / (num * den))
    return dict(rr=rr, lo=rr * math.exp(-1.96 * se), hi=rr * math.exp(1.96 * se))


# ----------------------------------------------------------------------------
# 3. ANALYSES
# ----------------------------------------------------------------------------
def run():
    R = {}

    # ---- A. Operative mortality: observed versus expected from STS-PROM
    A = {}
    c20, c50, c212, c300 = CUTS["first20"], CUTS["first50"], CUTS["cut212"], CUTS["cut300"]
    e212 = c212["n"] * c212["prom_mean"] / 100
    e50 = c50["n"] * c50["prom_mean"] / 100
    e20 = c20["n"] * c20["prom_mean"] / 100
    e_chi = CHICAGO["n"] * CHICAGO["prom_mean"] / 100
    A["robotic"] = {
        "cut212": oe(c212["deaths"], e212),
        "cut212_plus_chicago": oe(c212["deaths"] + CHICAGO["deaths"], e212 + e_chi),
        "first20": oe(c20["deaths"], e20),
        "first50": oe(c50["deaths"], e50),
        "patients_51_to_212": oe(c212["deaths"] - c50["deaths"], e212 - e50),
        "chicago": oe(CHICAGO["deaths"], e_chi),
        # the 300-patient report prints the median only: two scenarios for the unknown mean
        "cut300_if_mean_equals_cut212_mean": oe(c300["deaths"], c300["n"] * c212["prom_mean"] / 100),
        "cut300_if_mean_equals_quartile_average": oe(
            c300["deaths"], c300["n"] * ((c300["prom_q1"] + c300["prom_median"] + c300["prom_q3"]) / 3) / 100),
    }
    ref_rows = []
    for t in T:
        if t["arm"] == "SAVR" and t["prom_stat"] == "mean":
            e = t["n"] * t["prom"] / 100
            r = oe(t["d30"], e)
            r.update(trial=t["trial"], risk=t["risk"], n=t["n"], prom_mean=t["prom"])
            ref_rows.append(r)
    A["reference_savr_arms"] = ref_rows
    o_ref = sum(r["observed"] for r in ref_rows)
    e_ref = sum(r["expected"] for r in ref_rows)
    A["reference_pooled"] = oe(o_ref, e_ref)
    low = [r for r in ref_rows if r["risk"] == "low" and r["trial"] != "NOTION"]
    A["reference_pooled_low_risk_contemporary"] = oe(sum(r["observed"] for r in low), sum(r["expected"] for r in low))
    # sensitivity: low-risk trials that print the median STS only (median used in place of the mean)
    med = [t for t in T if t["arm"] == "SAVR" and t["prom_stat"] == "median"]
    o_med = sum(t["d30"] for t in med) + sum(r["observed"] for r in low)
    e_med = sum(t["n"] * t["prom"] / 100 for t in med) + sum(r["expected"] for r in low)
    A["reference_pooled_low_risk_incl_median_only_trials"] = oe(o_med, e_med)
    rob = A["robotic"]["cut212_plus_chicago"]
    A["ratio_robotic_vs_reference"] = oe_ratio(rob["observed"], rob["expected"], o_ref, e_ref)
    # ---- version 1.1 additions (same method)
    A["reference_n_arms"] = len(ref_rows)
    A["reference_by_risk_stratum"] = {}
    for risk in RISK_ORDER:
        rr_ = [r for r in ref_rows if r["risk"] == risk]
        A["reference_by_risk_stratum"][risk] = dict(
            trials=[r["trial"] for r in rr_], **oe(sum(r["observed"] for r in rr_), sum(r["expected"] for r in rr_)))
    six = [r for r in ref_rows if r["trial"] != "PARTNER 1A"]
    o6, e6 = sum(r["observed"] for r in six), sum(r["expected"] for r in six)
    A["reference_pooled_without_partner_1a"] = oe(o6, e6)
    A["ratio_robotic_vs_reference_without_partner_1a"] = oe_ratio(rob["observed"], rob["expected"], o6, e6)
    A["ratio_cut212_vs_reference"] = oe_ratio(c212["deaths"], e212, o_ref, e_ref)
    # Mayo prints the median STS-PROM only: the median is used in place of the mean (sensitivity)
    e_mayo = MAYO["n"] * MAYO["prom_median"] / 100
    A["robotic"]["mayo_median_in_place_of_mean"] = oe(MAYO["deaths"], e_mayo)
    A["robotic"]["cut212_plus_chicago_plus_mayo_median_in_place_of_mean"] = oe(
        c212["deaths"] + CHICAGO["deaths"] + MAYO["deaths"], e212 + e_chi + e_mayo)
    # Badhwar 2024: "1.7 +/- 1.3" in the table, "median 1.7%" in the text. If 1.7 were the median of a lognormal
    # distribution with standard deviation 1.3, the mean would be median * sqrt(w), w = (1 + sqrt(1 + 4 (sd/median)^2)) / 2
    sd212 = V(1.3, "R0483 Badhwar 2024", 4, "Predicted risk of mortality (%) 1.7 +/- 1.3 (table); text p3: median 1.7%", "cut212.prom_sd")
    w_ = (1 + math.sqrt(1 + 4 * (sd212 / c212["prom_mean"]) ** 2)) / 2
    mean_if_median = c212["prom_mean"] * math.sqrt(w_)
    sc = oe(c212["deaths"], c212["n"] * mean_if_median / 100)
    sc["mean_assumed"] = mean_if_median
    A["robotic"]["cut212_if_printed_value_is_a_median_lognormal"] = sc
    hi2 = pois_ci(c212["deaths"])[1]
    A["tipping_point_cut212"] = dict(
        upper_poisson_limit_for_observed_deaths=hi2,
        mean_prom_needed_for_upper_limit_below_1=100 * hi2 / c212["n"],
        mean_prom_needed_for_upper_limit_below_reference=100 * hi2 / A["reference_pooled"]["oe"] / c212["n"],
        third_quartile_of_prom_in_cut300=c300["prom_q3"])
    # ---- version 1.2 additions (same method): the TAVI arms of the same trials, and both arms together.
    # The STS-PROM predicts mortality after surgery; in the TAVI arms it measures how far the patients
    # selected for a trial fall below the risk predicted for them, whatever the treatment received.
    tavi_rows = []
    for t in T:
        if t["arm"] == "TAVI" and t["prom_stat"] == "mean":
            e = t["n"] * t["prom"] / 100
            r = oe(t["d30"], e)
            r.update(trial=t["trial"], risk=t["risk"], n=t["n"], prom_mean=t["prom"])
            tavi_rows.append(r)
    A["reference_tavi_arms"] = tavi_rows
    o_tav = sum(r["observed"] for r in tavi_rows)
    e_tav = sum(r["expected"] for r in tavi_rows)
    A["reference_tavi_pooled"] = oe(o_tav, e_tav)
    A["reference_tavi_by_risk_stratum"] = {}
    for risk in RISK_ORDER:
        rr_ = [r for r in tavi_rows if r["risk"] == risk]
        A["reference_tavi_by_risk_stratum"][risk] = dict(
            trials=[r["trial"] for r in rr_], **oe(sum(r["observed"] for r in rr_), sum(r["expected"] for r in rr_)))
    A["reference_both_arms_pooled"] = oe(o_ref + o_tav, e_ref + e_tav)
    A["reference_n_patients"] = dict(savr=sum(r["n"] for r in ref_rows), tavi=sum(r["n"] for r in tavi_rows),
                                     both=sum(r["n"] for r in ref_rows) + sum(r["n"] for r in tavi_rows))
    A["ratio_robotic_vs_reference_tavi"] = oe_ratio(rob["observed"], rob["expected"], o_tav, e_tav)
    A["ratio_robotic_vs_reference_both_arms"] = oe_ratio(rob["observed"], rob["expected"], o_ref + o_tav, e_ref + e_tav)
    A["ratio_reference_tavi_vs_reference_savr"] = oe_ratio(o_tav, e_tav, o_ref, e_ref)
    A["robotic_n_patients"] = c212["n"] + CHICAGO["n"]
    R["A_operative_mortality"] = A

    # ---- B. Major morbidity or mortality: observed versus expected from the STS composite (PROMM)
    def comp(c):
        parts = [c["deaths"], c["stroke"], c["renal"], c["vent"], c["reop"]]
        return max(parts), sum(parts)

    B = {}
    eB212 = c212["n"] * c212["promm_mean"] / 100
    eB50 = c50["n"] * c50["promm_mean"] / 100
    eB20 = c20["n"] * c20["promm_mean"] / 100
    lo212, hi212 = comp(c212)
    lo50, hi50 = comp(c50)
    B["cut212"] = dict(expected=eB212, lower_bound=oe(lo212, eB212), upper_bound=oe(hi212, eB212))
    B["first20"] = dict(expected=eB20, lower_bound=oe(0, eB20), upper_bound=oe(0, eB20))
    B["first50"] = dict(expected=eB50, lower_bound=oe(lo50, eB50), upper_bound=oe(hi50, eB50))
    B["patients_51_to_212"] = dict(expected=eB212 - eB50,
                                   lower_bound=oe(lo212 - lo50, eB212 - eB50),
                                   upper_bound=oe(hi212 - hi50, eB212 - eB50))
    lo300, hi300 = comp(c300)
    B["cut300_if_mean_equals_cut212_mean"] = dict(
        expected=c300["n"] * c212["promm_mean"] / 100,
        lower_bound=oe(lo300, c300["n"] * c212["promm_mean"] / 100),
        upper_bound=oe(hi300, c300["n"] * c212["promm_mean"] / 100))
    # change between the first 50 and the following 162, at the same predicted risk
    B["first50_vs_next162_one_sided_p"] = dict(
        with_lower_bound_of_events=binom_cond_p(hi50, eB50, lo212 - lo50, eB212 - eB50),
        with_upper_bound_of_events=binom_cond_p(hi50, eB50, hi212 - hi50, eB212 - eB50))
    B["components_cut212"] = dict(deaths=c212["deaths"], stroke=c212["stroke"], dialysis=c212["renal"],
                                  prolonged_ventilation=c212["vent"], reoperation=c212["reop"])
    R["B_composite"] = B

    # ---- C. Re-exploration for bleeding by phase and site
    C = {}
    C["consortium_by_phase"] = [
        dict(label="Patients 1 to 50", **wilson(c50["reop"], c50["n"])),
        dict(label="Patients 51 to 212", **wilson(c212["reop"] - c50["reop"], c212["n"] - c50["n"])),
        dict(label="Patients 213 to 300", **wilson(c300["reop"] - c212["reop"], c300["n"] - c212["n"])),
        dict(label="All 300", **wilson(c300["reop"], c300["n"])),
    ]
    C["by_site_report"] = [dict(label=s["label"], **wilson(s["events"], s["n"])) for s in REOP_SITES]
    three = [s for s in REOP_SITES if "first 50" not in s["label"]]
    C["heterogeneity_three_sites_exact_p"] = fisher_freeman_halton_rx2([s["events"] for s in three], [s["n"] for s in three])
    # ---- version 1.2: the originating centre against the other two centres that report the outcome
    # (cross-check of the analysis by centre of Phase E, which was run independently in the project environment)
    orig = [s for s in three if "Morgantown" in s["label"]]
    assert len(orig) == 1
    oth = [s for s in three if "Morgantown" not in s["label"]]
    xo, no_ = sum(s["events"] for s in oth), sum(s["n"] for s in oth)
    C["originating_centre_vs_others"] = dict(
        originating=wilson(orig[0]["events"], orig[0]["n"]), others=wilson(xo, no_),
        rr_others_vs_originating=mantel_haenszel_rr([(xo, no_, orig[0]["events"], orig[0]["n"])]),
        fisher_p=float(stats.fisher_exact([[xo, no_ - xo], [orig[0]["events"], orig[0]["n"] - orig[0]["events"]]])[1]),
        all_three=wilson(xo + orig[0]["events"], no_ + orig[0]["n"]))
    R["C_reoperation_for_bleeding"] = C

    # ---- D. Overlap of the index cohort with the population in which TAVI is recommended
    P = PROFILE
    D = {}
    n = P["n"]
    D["bicuspid"] = wilson(P["bicuspid"], n)
    D["not_severe_stenosis"] = wilson(n - P["severe_as"], n)
    D["regurgitation_3plus_or_4plus"] = wilson(P["ar3"] + P["ar4"], n)
    D["mechanical_prosthesis"] = wilson(P["mechanical"], n)
    D["concomitant_procedure"] = wilson(P["concomitant"], n)
    # age >= 70: hard bounds from the printed quartiles, and linear interpolation between them
    p70_interp = 0.50 - 0.25 * (70 - P["age_median"]) / (P["age_q3"] - P["age_median"])
    p65_interp = 0.25 + 0.25 * (65 - P["age_q1"]) / (P["age_median"] - P["age_q1"])
    D["age_70_or_more"] = dict(hard_upper_bound=0.50, interpolated=p70_interp,
                               morgantown_normal_approx=float(1 - stats.norm.cdf(70, MORGANTOWN_AGE["mean"], MORGANTOWN_AGE["sd"])))
    D["age_under_65"] = dict(interpolated=p65_interp,
                             morgantown_normal_approx=float(stats.norm.cdf(65, MORGANTOWN_AGE["mean"], MORGANTOWN_AGE["sd"])))
    tric = 1 - P["bicuspid"] / n
    D["age_70_or_more_and_tricuspid"] = dict(
        hard_upper_bound=min(0.50, tric), interpolated_upper_bound=min(p70_interp, tric),
        lower_bound=max(0.0, p70_interp + tric - 1))
    D["outside_class_I_tavi_population"] = dict(
        hard_lower_bound=max(0.50, P["bicuspid"] / n), interpolated_lower_bound=max(1 - p70_interp, P["bicuspid"] / n))
    trial_age = []
    for t in T:
        if t["arm"] == "TAVI" and t["risk"] == "low" and t["age_mean"] is not None:
            trial_age.append(dict(trial=t["trial"], age_mean=t["age_mean"], age_sd=t["age_sd"],
                                  share_70_or_more=float(1 - stats.norm.cdf(70, t["age_mean"], t["age_sd"])),
                                  age_overlap_with_morgantown_ravr=normal_overlap(
                                      MORGANTOWN_AGE["mean"], MORGANTOWN_AGE["sd"], t["age_mean"], t["age_sd"])))
    D["low_risk_trial_tavi_arms_age"] = trial_age
    # version 1.1: the independent Mayo cohort (conference abstract)
    D["mayo"] = dict(n=MAYO["n"], age_median=MAYO["age_median"], age_q1=MAYO["age_q1"], age_q3=MAYO["age_q3"],
                     prom_median=MAYO["prom_median"], prom_q1=MAYO["prom_q1"], prom_q3=MAYO["prom_q3"],
                     mechanical_prosthesis=wilson(MAYO["mechanical"], MAYO["n"]),
                     regurgitation_4plus=wilson(MAYO["ar4"], MAYO["n"]),
                     not_severe_stenosis=wilson(MAYO["n"] - MAYO["severe_as"], MAYO["n"]))
    R["D_overlap"] = D

    # ---- E. Benchmark of the direct comparison (matched cohorts) against randomised arms
    E = {}
    bl = []
    for label, kind, a, b in DIRECT["baseline_matched"]:
        if kind == "bin":
            s = smd_bin(a, DIRECT["n_ravr"], b, DIRECT["n_tavi"])
            bl.append(dict(variable=label, ravr=f"{a}/{DIRECT['n_ravr']}", tavi=f"{b}/{DIRECT['n_tavi']}", smd=s))
        else:
            s = smd_cont(a[0], a[1], b[0], b[1])
            bl.append(dict(variable=label, ravr=f"{a[0]} ({a[1]})", tavi=f"{b[0]} ({b[1]})", smd=s))
    bl.sort(key=lambda r: -abs(r["smd"]))
    E["standardised_differences_after_matching"] = bl
    E["n_covariates"] = len(bl)
    E["n_abs_smd_above_0_10"] = sum(1 for r in bl if abs(r["smd"]) > 0.10)
    E["n_abs_smd_clearly_above_0_10"] = sum(1 for r in bl if abs(r["smd"]) > 0.105)
    E["n_abs_smd_0_15_or_more"] = sum(1 for r in bl if abs(r["smd"]) >= 0.15)

    # pooled 1-year mortality of randomised arms by risk class
    pooled = {}
    for arm in ("TAVI", "SAVR"):
        for risk in RISK_ORDER:
            rows = [t for t in T if t["arm"] == arm and t["risk"] == risk]
            nn = sum(t["n"] for t in rows)
            d = sum(t["d1y"] for t in rows)
            c = sum(t["c1y"] for t in rows)
            pooled[(arm, risk)] = dict(arm=arm, risk=risk, n=nn, deaths=d, cardiac=c,
                                       all_cause=d / nn, cardiac_rate=c / nn, noncardiac_rate=(d - c) / nn,
                                       noncardiac_share=(d - c) / d, trials=[t["trial"] for t in rows])
    E["pooled_randomised_1y"] = [pooled[k] for k in pooled]

    def expected(strata, arm, field):
        return sum(strata[r] * pooled[(arm, r)][field] for r in RISK_ORDER)

    st, sr = DIRECT["strata_tavi"], DIRECT["strata_ravr"]
    o_t, o_r = DIRECT["death1y_tavi"], DIRECT["death1y_ravr"]
    c_t = DIRECT["cardiac_death1y_tavi"]
    E["tavi_arm_all_cause"] = oe(o_t, expected(st, "TAVI", "all_cause"))
    E["tavi_arm_cardiac"] = oe(c_t, expected(st, "TAVI", "cardiac_rate"))
    E["tavi_arm_noncardiac"] = oe(o_t - c_t, expected(st, "TAVI", "noncardiac_rate"))
    E["ravr_arm_all_cause_vs_randomised_savr"] = oe(o_r, expected(sr, "SAVR", "all_cause"))
    # sensitivity: every patient below 8% treated as trial low risk (cut-off between low and intermediate not printed)
    st2 = dict(low=st["low"] + st["intermediate"], intermediate=0, high=st["high"])
    E["tavi_arm_all_cause_if_all_below_8pct_are_low_risk"] = oe(o_t, expected(st2, "TAVI", "all_cause"))
    E["tavi_arm_noncardiac_if_all_below_8pct_are_low_risk"] = oe(o_t - c_t, expected(st2, "TAVI", "noncardiac_rate"))
    E["tavi_arm_noncardiac_share"] = wilson(o_t - c_t, o_t)
    E["tavi_arm_rates"] = dict(all_cause=o_t / DIRECT["n_tavi"], cardiac=c_t / DIRECT["n_tavi"],
                               noncardiac=(o_t - c_t) / DIRECT["n_tavi"])
    # like-for-like definition (trials reporting "cardiac" death)
    E["noncardiac_1y_rate_in_trials_reporting_cardiac_death"] = [
        dict(trial=t["trial"], risk=t["risk"], noncardiac_rate=(t["d1y"] - t["c1y"]) / t["n"],
             noncardiac_share=(t["d1y"] - t["c1y"]) / t["d1y"])
        for t in T if t["arm"] == "TAVI" and t["cause_definition"] == "cardiac"]
    # observed risk ratio and what it implies when chained with randomised TAVI versus SAVR
    a, b, n1, n2 = o_r, o_t, DIRECT["n_ravr"], DIRECT["n_tavi"]
    rr = (a / n1) / (b / n2)
    se = math.sqrt(1 / a - 1 / n1 + 1 / b - 1 / n2)
    E["observed_rr_ravr_vs_tavi_1y"] = dict(rr=rr, lo=rr * math.exp(-1.96 * se), hi=rr * math.exp(1.96 * se))
    # ---- version 1.2: cardiac death at 1 year. The causes of the two deaths after RAVR are not printed:
    # at most two were cardiac (least favourable case for the argument), at least none.
    card = mantel_haenszel_rr([(o_r, n1, c_t, n2)])
    E["cardiac_death_1y"] = dict(
        ravr_at_most=o_r, ravr_at_least=0, tavi=c_t, n_ravr=n1, n_tavi=n2,
        rr_if_both_ravr_deaths_cardiac=card,
        fisher_p_if_both_ravr_deaths_cardiac=float(stats.fisher_exact([[o_r, n1 - o_r], [c_t, n2 - c_t]])[1]),
        fisher_p_if_no_ravr_death_cardiac=float(stats.fisher_exact([[0, n1], [c_t, n2 - c_t]])[1]),
        noncardiac_tavi=o_t - c_t, noncardiac_ravr_at_least=0, noncardiac_ravr_at_most=o_r)
    diff = o_t - o_r
    E["share_of_difference_in_deaths_that_is_noncardiac"] = dict(
        difference_in_deaths=diff, low=((o_t - c_t) - o_r) / diff, high=(o_t - c_t) / diff)
    mh_rows = []
    for i in range(0, len(T), 2):
        if T[i]["risk"] == "low":
            mh_rows.append((T[i]["d1y"], T[i]["n"], T[i + 1]["d1y"], T[i + 1]["n"]))
    E["randomised_rr_tavi_vs_savr_1y_low_risk"] = mantel_haenszel_rr(mh_rows)
    exp_ratio = expected(st, "TAVI", "all_cause") / DIRECT["n_tavi"] / (expected(sr, "SAVR", "all_cause") / DIRECT["n_ravr"])
    E["expected_rr_tavi_arm_vs_ravr_arm_from_randomised_evidence"] = exp_ratio
    E["implied_rr_ravr_vs_conventional_savr"] = dict(
        with_strata_mix=rr * exp_ratio, with_low_risk_trials_only=rr * E["randomised_rr_tavi_vs_savr_1y_low_risk"]["rr"])
    # consortium 1-year mortality with a defined denominator
    E["consortium_1y"] = wilson(PROFILE["oneyear_deaths"], PROFILE["oneyear_n"])
    # ... against randomised conventional SAVR, if every patient were low risk (smallest possible expected count)
    E["consortium_1y_vs_randomised_savr_low_risk"] = oe(
        PROFILE["oneyear_deaths"], PROFILE["oneyear_n"] * pooled[("SAVR", "low")]["all_cause"])
    sr2 = dict(low=sr["low"] + sr["intermediate"], intermediate=0, high=sr["high"])
    E["ravr_arm_all_cause_if_all_below_8pct_are_low_risk"] = oe(o_r, expected(sr2, "SAVR", "all_cause"))
    E["range_1y_mortality_low_risk_arms"] = dict(
        tavi=[min(t["d1y"] / t["n"] for t in T if t["risk"] == "low" and t["arm"] == "TAVI"),
              max(t["d1y"] / t["n"] for t in T if t["risk"] == "low" and t["arm"] == "TAVI")],
        savr=[min(t["d1y"] / t["n"] for t in T if t["risk"] == "low" and t["arm"] == "SAVR"),
              max(t["d1y"] / t["n"] for t in T if t["risk"] == "low" and t["arm"] == "SAVR")])
    E["randomised_arms_1y"] = [dict(trial=t["trial"], risk=t["risk"], arm=t["arm"], n=t["n"], all_cause=t["d1y"] / t["n"],
                                    cardiac=t["c1y"] / t["n"], noncardiac=(t["d1y"] - t["c1y"]) / t["n"],
                                    cause_definition=t["cause_definition"], age_mean=t["age_mean"]) for t in T]
    # other outcomes of the TAVI comparator against the range of randomised TAVI arms (30 days)
    E["tavi_arm_other_outcomes"] = dict(
        stroke=wilson(DIRECT["stroke_tavi"], DIRECT["n_tavi"]),
        pacemaker=wilson(DIRECT["ppm_tavi"], DIRECT["n_tavi"]),
        paravalvular_leak_30d=wilson(DIRECT["pvl30_tavi"], DIRECT["n_tavi"]))
    # ---- version 1.1 additions: facts read on the page images
    E["propensity_variables_declared"] = list(DIRECT["propensity_variables"])
    E["matched_tavi_share_of_unmatched"] = dict(
        with_n_of_table=DIRECT["n_tavi"] / DIRECT["unmatched_tavi_n_table"],
        with_n_of_text=DIRECT["n_tavi"] / DIRECT["unmatched_tavi_n_text"])
    E["unmatched_tavi"] = dict(n_table=DIRECT["unmatched_tavi_n_table"], n_text=DIRECT["unmatched_tavi_n_text"],
                               age_mean=DIRECT["unmatched_tavi_age"][0], age_sd=DIRECT["unmatched_tavi_age"][1],
                               low_sts_risk=wilson(DIRECT["unmatched_tavi_low"], DIRECT["unmatched_tavi_n_table"]),
                               bicuspid=wilson(DIRECT["unmatched_tavi_bicuspid"], DIRECT["unmatched_tavi_n_table"]))
    E["low_risk_tavi_adoption_year"] = DIRECT["low_risk_tavi_adoption_year"]
    E["tavi_period"], E["ravr_period"] = list(DIRECT["tavi_period"]), list(DIRECT["ravr_period"])
    # denominators implied by the printed percentages (a deduction, not a printed datum)
    d_r = implied_denominators(DIRECT["pvl1y_ravr"], DIRECT["pvl1y_pct_ravr_printed"])
    d_t = implied_denominators(DIRECT["pvl1y_tavi"], DIRECT["pvl1y_pct_tavi_printed"])
    d_n = implied_denominators(DIRECT["nyha30_tavi"], DIRECT["nyha30_pct_tavi_printed"])
    E["implied_denominators"] = dict(
        echo_1y_ravr=[min(d_r), max(d_r)], echo_1y_tavi=[min(d_t), max(d_t)], nyha_30d_tavi=[min(d_n), max(d_n)],
        echo_1y_ravr_share_of_arm=[min(d_r) / DIRECT["n_ravr"], max(d_r) / DIRECT["n_ravr"]])
    E["paravalvular_leak_2plus_or_more"] = dict(
        d30_tavi=wilson(DIRECT["pvl30_tavi"], DIRECT["n_tavi"]), d30_ravr=wilson(DIRECT["pvl30_ravr"], DIRECT["n_ravr"]),
        y1_tavi=wilson(DIRECT["pvl1y_tavi"], DIRECT["n_tavi"]))
    # absolute risks at 1 year (the journal asks for absolute as well as relative measures)
    E["absolute_1y_mortality"] = dict(ravr=wilson(o_r, DIRECT["n_ravr"]), tavi=wilson(o_t, DIRECT["n_tavi"]),
                                      difference=o_t / DIRECT["n_tavi"] - o_r / DIRECT["n_ravr"])
    E["expected_1y_deaths"] = dict(tavi_arm_from_randomised_tavi=expected(st, "TAVI", "all_cause"),
                                   ravr_arm_from_randomised_savr=expected(sr, "SAVR", "all_cause"),
                                   ravr_arm_from_randomised_tavi=expected(sr, "TAVI", "all_cause"))
    E["n_randomised_patients"] = dict(total=sum(t["n"] for t in T), tavi=sum(t["n"] for t in T if t["arm"] == "TAVI"),
                                      savr=sum(t["n"] for t in T if t["arm"] == "SAVR"))
    R["E_direct_comparison_benchmark"] = E

    # ---- F. Selection denominators
    S = SELECTION
    F = {}
    tot = S["morgantown_ravr"] + S["morgantown_nonrobotic"]
    F["morgantown_first_13_months"] = dict(
        ravr=S["morgantown_ravr"], nonrobotic_savr=S["morgantown_nonrobotic"], share_robotic=S["morgantown_ravr"] / tot,
        reasons=[dict(reason=r, n=k, share=k / S["morgantown_nonrobotic"]) for r, k in S["morgantown_reasons"]],
        reasons_sum=sum(k for _, k in S["morgantown_reasons"]))
    yrs = S["barcelona_months"] / 12
    iso = S["barcelona_isolated_avr_per_year"] * yrs
    tavi = S["barcelona_tavi_per_year"] * yrs
    F["barcelona"] = dict(ravr=S["barcelona_ravr"], years=yrs, isolated_avr=iso, tavi=tavi,
                          share_of_isolated_surgical_avr=S["barcelona_ravr"] / iso,
                          share_of_isolated_avr_plus_tavi=S["barcelona_ravr"] / (iso + tavi))
    R["F_selection_denominators"] = F

    # ---- G. Evidence base
    Cn = CENSUS
    R["G_evidence_base"] = dict(
        patients_summed_over_publications=Cn["summed"], unique_patients_low=Cn["unique_low"], unique_patients_high=Cn["unique_high"],
        multiplicity_high=Cn["summed"] / Cn["unique_low"], multiplicity_low=Cn["summed"] / Cn["unique_high"],
        share_one_report_high=Cn["consortium"] / Cn["unique_low"], share_one_report_low=Cn["consortium"] / Cn["unique_high"],
        share_one_centre_high=Cn["morgantown"] / Cn["unique_low"], share_one_centre_low=Cn["morgantown"] / Cn["unique_high"],
        eligible_publications=Cn["eligible_publications"], world_total_claimed=Cn["world_total_claimed"],
        share_of_world_total_published_low=Cn["unique_low"] / Cn["world_total_claimed"],
        share_of_world_total_published_high=Cn["unique_high"] / Cn["world_total_claimed"],
        version_1_0=dict(CENSUS_V10))

    # ---- H. Information size
    H = {}
    rate0 = c212["prom_mean"] / 100 * A["reference_pooled"]["oe"]   # mortality expected with conventional SAVR at this risk
    H["mortality_rate_expected_with_conventional_savr"] = rate0
    H["patients_to_detect_halving_of_mortality"] = poisson_sample_size(rate0, 0.5 * rate0)
    H["patients_to_detect_30pct_reduction_of_mortality"] = poisson_sample_size(rate0, 0.7 * rate0)
    rate0c = c212["promm_mean"] / 100
    H["patients_to_detect_25pct_reduction_of_composite"] = poisson_sample_size(rate0c, 0.75 * rate0c)
    H["published_unique_patients"] = (Cn["unique_low"], Cn["unique_high"])
    H["patients_with_printed_mean_predicted_risk"] = c212["n"] + CHICAGO["n"]
    # ---- version 1.1 additions
    need, needc = H["patients_to_detect_halving_of_mortality"], H["patients_to_detect_25pct_reduction_of_composite"]
    H["published_share_of_required_for_halving"] = (Cn["unique_low"] / need, Cn["unique_high"] / need)
    H["world_total_claimed"] = Cn["world_total_claimed"]
    H["world_share_of_required_for_halving"] = Cn["world_total_claimed"] / need
    H["published_share_of_required_for_composite"] = (Cn["unique_low"] / needc, Cn["unique_high"] / needc)
    H["world_share_of_required_for_composite"] = Cn["world_total_claimed"] / needc
    rate0b = c212["prom_mean"] / 100 * A["reference_pooled_without_partner_1a"]["oe"]
    H["sensitivity_without_partner_1a"] = dict(
        mortality_rate_expected_with_conventional_savr=rate0b,
        patients_to_detect_halving_of_mortality=poisson_sample_size(rate0b, 0.5 * rate0b),
        patients_to_detect_30pct_reduction_of_mortality=poisson_sample_size(rate0b, 0.7 * rate0b))
    # power of the published and of the worldwide experience for a halving of mortality (exact one-sample Poisson test)
    def power_at(n, r0, r1, alpha=0.025):
        lam0, lam1 = n * r0, n * r1
        c = int(stats.poisson.ppf(alpha, lam0))
        while c >= 0 and stats.poisson.cdf(c, lam0) > alpha:
            c -= 1
        return 0.0 if c < 0 else float(stats.poisson.cdf(c, lam1))
    H["power_for_halving_of_mortality"] = dict(
        published_low=power_at(Cn["unique_low"], rate0, 0.5 * rate0), published_high=power_at(Cn["unique_high"], rate0, 0.5 * rate0),
        world_total_claimed=power_at(Cn["world_total_claimed"], rate0, 0.5 * rate0))
    R["H_information_size"] = H

    # ---- Z. version 1.2: tidy data for the figures of the manuscript. Nothing here is a new estimate, except the
    # sample-size curve of Supplementary Figure S3, which repeats the calculation of block H on a grid.
    Z = {}
    mo = F["morgantown_first_13_months"]
    Z["figure_1"] = dict(
        title="Patients selected for robotic aortic valve replacement",
        panel_a_denominator=dict(centre="Morgantown", period="January 2020 to February 2021", ravr=mo["ravr"],
                                 nonrobotic_savr=mo["nonrobotic_savr"], share_robotic=mo["share_robotic"], reasons=mo["reasons"]),
        panel_b_profile=[
            dict(label="Bicuspid or unicuspid valve", **D["bicuspid"]),
            dict(label="Aortic regurgitation grade 3+ or 4+", **D["regurgitation_3plus_or_4plus"]),
            dict(label="Mechanical prosthesis", **D["mechanical_prosthesis"]),
            dict(label="Concomitant procedure", **D["concomitant_procedure"]),
            dict(label="No severe aortic stenosis", **D["not_severe_stenosis"])],
        panel_b_age_under_70=dict(label="Aged under 70 years", at_least=1 - D["age_70_or_more"]["hard_upper_bound"],
                                  interpolated=1 - D["age_70_or_more"]["interpolated"], n=PROFILE["n"]),
        panel_b_source="International consortium, 300 patients (Wei 2025)",
        panel_c_age=(
            [dict(label="RAVR, international consortium", group="RAVR", n=PROFILE["n"], statistic="median (interquartile range)",
                  centre=PROFILE["age_median"], lo=PROFILE["age_q1"], hi=PROFILE["age_q3"]),
             dict(label="RAVR, Rochester", group="RAVR", n=MAYO["n"], statistic="median (interquartile range)",
                  centre=MAYO["age_median"], lo=MAYO["age_q1"], hi=MAYO["age_q3"])]
            + [dict(label=t["trial"], group="TAVI arm of a randomized trial", risk=t["risk"], n=t["n"],
                    statistic="mean (plus or minus one standard deviation)", centre=t["age_mean"],
                    lo=t["age_mean"] - t["age_sd"], hi=t["age_mean"] + t["age_sd"])
               for t in sorted([t for t in T if t["arm"] == "TAVI"], key=lambda t: t["age_mean"])]),
        age_from_which_guidelines_recommend_tavi=70)

    def frow(label, group, d, n, risk=None):
        return dict(label=label, group=group, risk=risk, n=n, observed=d["observed"], expected=d["expected"],
                    oe=d["oe"], lo=d["lo"], hi=d["hi"])
    npat = A["reference_n_patients"]
    Z["figure_2"] = dict(
        title="Observed and expected operative mortality",
        x_axis="Observed/expected operative mortality (expected from the STS predicted risk of mortality)",
        rows=([frow("International consortium (Badhwar 2024)", "RAVR", A["robotic"]["cut212"], c212["n"]),
               frow("Chicago (Kitahara 2025)", "RAVR", A["robotic"]["chicago"], CHICAGO["n"]),
               frow("RAVR, both cohorts", "RAVR pooled", A["robotic"]["cut212_plus_chicago"], A["robotic_n_patients"])]
              + [frow(r["trial"], "SAVR arm", r, r["n"], r["risk"]) for r in ref_rows]
              + [frow("SAVR arms pooled", "SAVR pooled", A["reference_pooled"], npat["savr"])]
              + [frow(r["trial"], "TAVI arm", r, r["n"], r["risk"]) for r in tavi_rows]
              + [frow("TAVI arms pooled", "TAVI pooled", A["reference_tavi_pooled"], npat["tavi"]),
                 frow("All randomized patients", "Both arms pooled", A["reference_both_arms_pooled"], npat["both"])]),
        quotient_robotic_vs_savr_arms=A["ratio_robotic_vs_reference"],
        quotient_robotic_vs_all_randomized=A["ratio_robotic_vs_reference_both_arms"])

    nt, nr = DIRECT["n_tavi"], DIRECT["n_ravr"]
    am = E["absolute_1y_mortality"]
    exp1y = E["expected_1y_deaths"]
    Z["figure_3"] = dict(
        title="The comparison of RAVR with TAVI set against the randomized trials",
        panel_a_mortality_1y=dict(
            observed=[dict(label="RAVR group", group="RAVR", **am["ravr"]), dict(label="TAVI group", group="TAVI", **am["tavi"])],
            expected=[dict(label="RAVR group, expected from randomized SAVR arms", group="RAVR", deaths=exp1y["ravr_arm_from_randomised_savr"],
                           p=exp1y["ravr_arm_from_randomised_savr"] / nr),
                      dict(label="TAVI group, expected from randomized TAVI arms", group="TAVI", deaths=exp1y["tavi_arm_from_randomised_tavi"],
                           p=exp1y["tavi_arm_from_randomised_tavi"] / nt)],
            randomized_by_stratum=[dict(arm=q["arm"], risk=q["risk"], n=q["n"], p=q["all_cause"], trials=q["trials"])
                                   for q in E["pooled_randomised_1y"]],
            observed_rr_ravr_vs_tavi=E["observed_rr_ravr_vs_tavi_1y"]),
        panel_b_tavi_group_observed_vs_expected=[
            dict(label="Cardiac death", **E["tavi_arm_cardiac"]),
            dict(label="Non-cardiac death", **E["tavi_arm_noncardiac"]),
            dict(label="Death from any cause", **E["tavi_arm_all_cause"])],
        panel_c_noncardiac_mortality_1y=(
            [dict(label="TAVI group of the comparison", group="TAVI group", **wilson(o_t - c_t, nt))]
            + [dict(label=t["trial"] + ", TAVI arm", group="TAVI arm of a randomized trial", risk=t["risk"],
                    **wilson(t["d1y"] - t["c1y"], t["n"]))
               for t in T if t["arm"] == "TAVI" and t["cause_definition"] == "cardiac"]),
        cardiac_death_1y=E["cardiac_death_1y"])

    pr = {}
    here = os.path.dirname(os.path.abspath(__file__))
    if os.path.exists(os.path.join(here, "prisma_counts.json")):
        with open(os.path.join(here, "prisma_counts.json"), encoding="utf-8") as f:
            pr = json.load(f)
    Z["figure_S1"] = dict(
        title="Flow of the records and count of unique patients",
        counts_from_the_search=pr,
        meeting_abstracts_added=1,
        eligible_publications=Cn["eligible_publications"],
        patients_summed_over_publications=Cn["summed"],
        unique_patients=[Cn["unique_low"], Cn["unique_high"]],
        note="counts_from_the_search is the content of prisma_counts.json (24 publications); the meeting abstract "
             "(Danesh 2025) is added to give 25. Reports not retrieved are to be updated before submission.")
    Z["figure_S2"] = dict(
        title="Outcomes by centre",
        source="faseE_risultati.json and centres_long.csv of Phase E (analysis by centre run in the project environment)",
        cross_check_reexploration=C["originating_centre_vs_others"],
        heterogeneity_three_centres_exact_p=C["heterogeneity_three_sites_exact_p"])
    grid = [0.20, 0.25, 0.30, 0.35, 0.40, 0.45, 0.50, 0.55, 0.60, 0.65, 0.70]
    Z["figure_S3"] = dict(
        title="Patients required to detect a reduction in operative mortality",
        mortality_expected_with_conventional_surgery=rate0, one_sided_alpha=0.025, power=0.80,
        curve=[dict(relative_reduction=g, patients_required=poisson_sample_size(rate0, (1 - g) * rate0)) for g in grid],
        published_unique_patients=[Cn["unique_low"], Cn["unique_high"]],
        world_total_claimed=Cn["world_total_claimed"],
        power_for_halving=H["power_for_halving_of_mortality"])
    R["Z_figure_data"] = Z
    return R


# ----------------------------------------------------------------------------
# 4. FIGURES
# ----------------------------------------------------------------------------
INK, INK2, MUTED, GRID, AXIS, SURFACE = "#0b0b0b", "#52514e", "#898781", "#e1e0d9", "#c3c2b7", "#fcfcfb"
C_TAVI, C_SAVR, C_RAVR = "#2a78d6", "#eb6834", "#1baf7a"
LBL = dict(facecolor=SURFACE, edgecolor="none", pad=1.6)


def _style():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    have = {f.name for f in font_manager.fontManager.ttflist}
    fam = next((f for f in ("Inter", "Helvetica Neue", "Arial", "DejaVu Sans") if f in have), "sans-serif")
    plt.rcParams.update({
        "font.family": fam, "font.size": 9.5, "text.color": INK, "axes.labelcolor": INK2,
        "axes.edgecolor": AXIS, "xtick.color": MUTED, "ytick.color": INK2, "figure.facecolor": SURFACE,
        "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE, "axes.spines.top": False,
        "axes.spines.right": False, "axes.spines.left": False, "axes.linewidth": 0.8,
        "xtick.major.width": 0.8, "ytick.major.width": 0, "svg.fonttype": "none"})
    return plt


def figure_benchmark(R, outdir, journal=False):
    """One-year all-cause mortality: each randomised trial (TAVI and SAVR arm) and the robotic cohorts.
    journal=True: no in-figure headline, Oxford spelling, file name Figure_1."""
    plt = _style()
    from matplotlib.lines import Line2D
    rows = []  # (kind, label, values)
    rz = "Randomized" if journal else "Randomised"
    group_titles = {"low": f"{rz} trials, low risk", "intermediate": f"{rz} trials, intermediate risk",
                    "high": f"{rz} trials, high risk"}
    for risk in RISK_ORDER:
        rows.append(("header", group_titles[risk], None))
        names = []
        for t in T:
            if t["risk"] == risk and t["trial"] not in names:
                names.append(t["trial"])
        names.sort(key=lambda nm: PRINTED_1Y[nm][0])
        for nm in names:
            rows.append(("trial", nm, PRINTED_1Y[nm]))
    rows.append(("header", "Robotic AVR, observational", None))
    c1 = R["E_direct_comparison_benchmark"]["consortium_1y"]
    rows.append(("consortium", "International consortium (4 of 163)", (100 * c1["p"],)))
    rows.append(("matched", "Matched comparison (144 vs 144)",
                 (100 * DIRECT["death1y_ravr"] / DIRECT["n_ravr"], 100 * DIRECT["death1y_tavi"] / DIRECT["n_tavi"])))

    if journal:
        fig, ax = plt.subplots(figsize=(9.2, 5.75), dpi=300)
        fig.subplots_adjust(left=0.335, right=0.965, top=0.905, bottom=0.12)
    else:
        fig, ax = plt.subplots(figsize=(9.2, 6.5), dpi=200)
        fig.subplots_adjust(left=0.335, right=0.965, top=0.80, bottom=0.105)
    y, ypos = 0.0, []
    for kind, label, vals in rows:
        y -= 1.3 if kind == "header" and ypos else 1.0
        ypos.append(y)
    xmax, dodge = 30, 0.15
    for (kind, label, vals), yy in zip(rows, ypos):
        if kind == "header":
            ax.text(-0.515, yy, label, transform=ax.get_yaxis_transform(), ha="left", va="center",
                    fontsize=9.5, fontweight="semibold", color=INK)
            continue
        ax.plot([0, xmax], [yy, yy], color=GRID, lw=0.6, zorder=1)
        ax.text(-0.49, yy, label, transform=ax.get_yaxis_transform(), ha="left", va="center", fontsize=9.3, color=INK2)
        if kind == "trial":
            tv, sv = vals
            ax.plot([tv, sv], [yy, yy], color=AXIS, lw=2, zorder=2, solid_capstyle="round")
            ax.scatter([sv], [yy - dodge], s=60, color=C_SAVR, edgecolor=SURFACE, linewidth=1.6, zorder=3)
            ax.scatter([tv], [yy + dodge], s=60, color=C_TAVI, edgecolor=SURFACE, linewidth=1.6, zorder=4)
            if label == "PARTNER 2A":
                ax.text(max(tv, sv) + 0.8, yy, f"TAVI {tv:.1f}%", va="center", ha="left", fontsize=9.3, color=INK2,
                        bbox=LBL)
        elif kind == "consortium":
            ax.scatter([vals[0]], [yy], s=84, marker="D", color=C_RAVR, edgecolor=SURFACE, linewidth=1.6, zorder=4)
            ax.text(vals[0] + 0.8, yy, f"{vals[0]:.1f}%", va="center", ha="left", fontsize=9.3, color=INK, bbox=LBL)
        else:
            rv, tv = vals
            ax.plot([rv, tv], [yy, yy], color=INK2, lw=2, zorder=2, solid_capstyle="round")
            ax.scatter([rv], [yy], s=84, marker="D", color=C_RAVR, edgecolor=SURFACE, linewidth=1.6, zorder=4)
            ax.scatter([tv], [yy], s=60, color=C_TAVI, edgecolor=SURFACE, linewidth=1.6, zorder=4)
            ax.text(rv, yy - 0.62, f"{rv:.1f}%", va="center", ha="center", fontsize=9.3, color=INK)
            ax.text(tv + 0.8, yy, f"{tv:.1f}%  (18 deaths, 14 of them non-cardiac)", va="center", ha="left",
                    fontsize=9.3, color=INK, bbox=LBL)
    ax.set_xlim(0, xmax)
    ax.set_ylim(min(ypos) - 1.15, -0.3)
    ax.set_yticks([])
    ax.set_xticks(range(0, xmax + 1, 5))
    ax.set_xticklabels([f"{v}%" for v in range(0, xmax + 1, 5)])
    ax.set_xlabel("All-cause mortality at 1 year")
    ax.tick_params(axis="x", length=3)
    handles = [Line2D([], [], marker="o", ls="", ms=8, mfc=C_TAVI, mec=SURFACE, mew=1.4, label="TAVI"),
               Line2D([], [], marker="o", ls="", ms=8, mfc=C_SAVR, mec=SURFACE, mew=1.4, label="Conventional surgical AVR"),
               Line2D([], [], marker="D", ls="", ms=8, mfc=C_RAVR, mec=SURFACE, mew=1.4, label="Robotic AVR")]
    fig.legend(handles=handles, loc="upper left", bbox_to_anchor=(0.022, 0.995 if journal else 0.87), ncol=3, frameon=False,
               fontsize=9.3, handletextpad=0.3, columnspacing=1.6, labelcolor=INK2)
    if not journal:
        fig.text(0.03, 0.95, "The TAVI comparator of the only matched study died at the rate of an intermediate-risk trial",
                 fontsize=12, fontweight="semibold", color=INK, ha="left", va="center")
        fig.text(0.03, 0.91, "One-year all-cause mortality in each arm of nine randomised trials and in the robotic cohorts",
                 fontsize=9.5, color=INK2, ha="left", va="center")
    name = "Figure_1" if journal else "fig1_benchmark_mortalita_1_anno"
    for ext in ("png", "svg"):
        fig.savefig(os.path.join(outdir, f"{name}.{ext}"))
    plt.close(fig)


NUMWORD = {6: "six", 7: "seven", 8: "eight", 9: "nine"}


def figure_oe(R, outdir, journal=False):
    """Observed/expected ratios: conventional SAVR arms (calibration of STS-PROM) and robotic cohorts.
    journal=True: no in-figure headline, file name Figure_2."""
    plt = _style()
    A, B = R["A_operative_mortality"], R["B_composite"]
    rows = [("header", "Conventional surgery in trials: death at 30 days", None)]
    order = {"low": 0, "intermediate": 1, "high": 2}
    for r in sorted(A["reference_savr_arms"], key=lambda r: (order[r["risk"]], r["trial"])):
        rows.append(("ref", f"{r['trial']} ({r['risk']} risk)", r))
    rows.append(("refpool", f"All {NUMWORD.get(len(A['reference_savr_arms']), len(A['reference_savr_arms']))} arms pooled",
                 A["reference_pooled"]))
    rows.append(("header", "Robotic AVR: operative death", None))
    rows.append(("rob", "Consortium, 212 patients (2 deaths, 3.6 expected)", A["robotic"]["cut212"]))
    rows.append(("rob", "Consortium 212 plus Chicago 33", A["robotic"]["cut212_plus_chicago"]))
    rows.append(("header", "Robotic AVR: major morbidity or mortality", None))
    rows.append(("bound", "First 50 patients (0 events, 5.05 expected)", B["first50"]))
    rows.append(("bound", "Patients 51 to 212 (16 to 33 events, 17.6 expected)", B["patients_51_to_212"]))
    rows.append(("bound", "All 212 patients (16 to 33 events, 22.7 expected)", B["cut212"]))

    if journal:
        fig, ax = plt.subplots(figsize=(9.6, 5.6), dpi=300)
        fig.subplots_adjust(left=0.445, right=0.755, top=0.985, bottom=0.115)
    else:
        fig, ax = plt.subplots(figsize=(9.6, 6.3), dpi=200)
        fig.subplots_adjust(left=0.445, right=0.755, top=0.80, bottom=0.11)
    y, ypos = 0.0, []
    for kind, label, val in rows:
        y -= 1.35 if kind == "header" and ypos else 1.0
        ypos.append(y)
    xmax = 3.0
    for gx in (0.5, 1.5, 2, 2.5, 3):
        ax.axvline(gx, color=GRID, lw=0.6, zorder=0)
    ax.axvline(1.0, color=INK2, lw=0.9, zorder=1)
    for (kind, label, v), yy in zip(rows, ypos):
        if kind == "header":
            ax.text(-1.38, yy, label, transform=ax.get_yaxis_transform(), ha="left", va="center",
                    fontsize=9.5, fontweight="semibold", color=INK)
            continue
        ax.text(-1.335, yy, label, transform=ax.get_yaxis_transform(), ha="left", va="center", fontsize=9.3, color=INK2)
        if kind in ("ref", "refpool", "rob"):
            col = C_SAVR if kind != "rob" else C_RAVR
            mk = "D" if kind == "rob" else ("s" if kind == "refpool" else "o")
            ax.plot([v["lo"], min(v["hi"], xmax)], [yy, yy], color=col, lw=2, zorder=2, solid_capstyle="round")
            ax.scatter([v["oe"]], [yy], s=84 if kind != "ref" else 60, marker=mk, color=col, edgecolor=SURFACE,
                       linewidth=1.6, zorder=3)
            txt = f"{v['oe']:.2f} ({v['lo']:.2f} to {v['hi']:.2f})"
        else:
            lo_b, hi_b = v["lower_bound"], v["upper_bound"]
            ax.plot([lo_b["lo"], min(hi_b["hi"], xmax)], [yy, yy], color=C_RAVR, lw=2, zorder=2, solid_capstyle="round")
            if hi_b["oe"] > lo_b["oe"]:
                ax.plot([lo_b["oe"], hi_b["oe"]], [yy, yy], color=C_RAVR, lw=7, zorder=3, solid_capstyle="butt")
                txt = f"{lo_b['oe']:.2f} to {hi_b['oe']:.2f} ({lo_b['lo']:.2f} to {hi_b['hi']:.2f})"
            else:
                ax.scatter([lo_b["oe"]], [yy], s=84, marker="D", color=C_RAVR, edgecolor=SURFACE, linewidth=1.6, zorder=3,
                           clip_on=False)
                txt = f"{lo_b['oe']:.2f} ({lo_b['lo']:.2f} to {hi_b['hi']:.2f})"
        ax.text(1.05, yy, txt, transform=ax.get_yaxis_transform(), ha="left", va="center", fontsize=9.3, color=INK)
    ax.text(1.05, 0.45, "O/E (95% CI)", transform=ax.get_yaxis_transform(), ha="left", va="center",
            fontsize=9.0, color=MUTED)
    ax.set_xlim(0, xmax)
    ax.set_ylim(min(ypos) - 0.8, 0.9)
    ax.set_yticks([])
    ax.set_xticks([0, 0.5, 1, 1.5, 2, 2.5, 3])
    ax.set_xticklabels(["0", "0.5", "1", "1.5", "2", "2.5", "3"])
    ax.set_xlabel("Observed / expected events")
    ax.tick_params(axis="x", length=3)
    if not journal:
        fig.text(0.03, 0.958, "Robotic AVR: deaths in line with predicted risk, major complications not below it",
                 fontsize=12, fontweight="semibold", color=INK, ha="left", va="center")
        fig.text(0.03, 0.893, "Observed events divided by the events predicted by each cohort's own STS scores "
                 "(predicted mortality for death, composite score for\nmajor morbidity or mortality). "
                 "Thick bar: range allowed by the printed components, which may overlap in the same patient.",
                 fontsize=9.3, color=INK2, ha="left", va="center", linespacing=1.45)
    name = "Figure_2" if journal else "fig2_osservato_atteso"
    for ext in ("png", "svg"):
        fig.savefig(os.path.join(outdir, f"{name}.{ext}"))
    plt.close(fig)


# ----------------------------------------------------------------------------
# 4b. REPORT (Italian)
# ----------------------------------------------------------------------------
# --- 30-day outcomes of the randomised TAVI arms, used only to place the matched TAVI arm (percentages as printed)
TAVI_ARM_30D = {
    "stroke": {"PARTNER 3": 0.6, "Evolut Low Risk": 3.4, "NOTION-2": 2.7, "DEDICATE": 1.7, "NOTION": 1.4,
               "SURTAVI": 3.4, "PARTNER 2A": 5.5, "CoreValve High Risk": 4.9},
    "pacemaker": {"PARTNER 3": 6.5, "Evolut Low Risk": 17.4, "NOTION-2": 12.8, "DEDICATE": 8.3, "NOTION": 34.1,
                  "SURTAVI": 25.9, "PARTNER 2A": 8.5, "CoreValve High Risk": 19.8, "PARTNER 1A": 3.8},
    "moderate_or_greater_leak": {"NOTION-2": 4.7, "DEDICATE (all aortic regurgitation, in hospital)": 1.7,
                                 "PARTNER 1A": 12.2},
}
for _k, _d in TAVI_ARM_30D.items():
    for _t, _v in _d.items():
        V(_v, "trial arm, as printed", "see database_v2 comparators.csv", f"TAVI arm, 30 days, {_k}: {_t}", f"tavi30d.{_k}.{_t}")


def it(x, nd=2):
    return f"{x:.{nd}f}".replace(".", ",")


def pc(x, nd=1):
    return it(100 * x, nd) + "%"


def oe_txt(d, nd=2):
    return f"{it(d['oe'], nd)} ({it(d['lo'], nd)}-{it(d['hi'], nd)})"


def oe_in(d, nd=2):
    return f"O/E {it(d['oe'], nd)}; IC 95% {it(d['lo'], nd)}-{it(d['hi'], nd)}"


def n_it(n):
    return f"{int(n):,}".replace(",", ".")


RISK_IT = {"low": "basso", "intermediate": "intermedio", "high": "alto"}


def write_report_it(R, outdir, n_checks=None):
    A, B, C, D = R["A_operative_mortality"], R["B_composite"], R["C_reoperation_for_bleeding"], R["D_overlap"]
    E, F, G, H = R["E_direct_comparison_benchmark"], R["F_selection_denominators"], R["G_evidence_base"], R["H_information_size"]
    c50, c212, c300 = CUTS["first50"], CUTS["cut212"], CUTS["cut300"]
    L = []
    w = L.append
    w("# MANITOBA 1. Fase D, risultati (versione 1.2)")
    w("")
    w("**Domanda (invariata):** Are the Favorable Outcomes of Robotic Aortic Valve Replacement Attributable to the "
      "Surgical Technique or to Patient Selection?")
    w("")
    w("**Data:** 22 novembre 2026 (versione 1.0: 21 novembre). **Analisi:** `faseD_analisi.py`, riproducibile. **Dati:** `database_v2` "
      "della riconciliazione v1.0.")
    w("")
    w("**Stato dei valori.** Ogni valore chiave usato qui è stato ritrovato alla lettera nelle citazioni di "
      "`database_v2`" + (f" ({n_checks} controlli su {n_checks})" if n_checks else "") + ". I 225 valori della versione 1.0 sono "
      "stati tutti confermati a vista sulle pagine dei PDF (rapporto di verifica del 21 novembre 2026) e nessuno è cambiato. "
      "I valori aggiunti nella versione 1.1 sono marcati nell'elenco `faseD_input_da_verificare.csv`.")
    w("")
    w("**Che cosa non è.** Non è una stima causale dell'effetto della tecnica. Non è una metanalisi tra coorti "
      f"robotiche: un solo lavoro fornisce dal {pc(G['share_one_report_low'], 0)} all'{pc(G['share_one_report_high'], 0)} "
      "dei pazienti. I bracci dei trial sono popolazioni di riferimento, non controlli.")
    w("")
    # ------------------------------------------------------------------ 1
    w("## 1. Sintesi")
    w("")
    r212, rall, ref = A["robotic"]["cut212"], A["robotic"]["cut212_plus_chicago"], A["reference_pooled"]
    ratio = A["ratio_robotic_vs_reference"]
    w(f"1. **La mortalità operatoria è quella che il rischio fa attendere.** Nel taglio del consorzio con rischio medio "
      f"stampato ({c212['n']} pazienti, STS-PROM medio {it(c212['prom_mean'], 1)}%) i decessi sono {r212['observed']} contro "
      f"{it(r212['expected'], 1)} attesi: O/E {oe_txt(r212)}. Con l'unica altra coorte che stampa il rischio medio (Chicago, "
      f"{CHICAGO['n']} pazienti) O/E {oe_txt(rall)}. Nei bracci di chirurgia convenzionale di sette trial randomizzati lo stesso "
      f"rapporto è {oe_txt(ref)}. Rapporto tra i due: {it(ratio['ratio'])} ({it(ratio['lo'])}-{it(ratio['hi'])}). Nessuna "
      "differenza è dimostrabile e i dati non ne escludono una in nessuna direzione.")
    b212, b50, bnx = B["cut212"], B["first50"], B["patients_51_to_212"]
    pv = B["first50_vs_next162_one_sided_p"]
    w(f"2. **Le complicanze maggiori non sono meno del predetto, tranne nei primi 50 casi.** Lo score composito STS "
      f"(morbilità maggiore o mortalità) è in media {it(c212['promm_mean'], 1)}% nei {c212['n']} pazienti: attesi "
      f"{it(b212['expected'], 1)} pazienti con evento. I componenti stampati corrispondono a un numero di pazienti compreso tra "
      f"{b212['lower_bound']['observed']} e {b212['upper_bound']['observed']}: O/E tra {it(b212['lower_bound']['oe'])} e "
      f"{it(b212['upper_bound']['oe'])}. Nei primi {c50['n']} pazienti gli eventi sono 0 contro {it(b50['expected'], 2)} attesi "
      f"(limite superiore dell'O/E {it(b50['upper_bound']['hi'])}). Nei {c212['n'] - c50['n']} successivi sono tra "
      f"{bnx['lower_bound']['observed']} e {bnx['upper_bound']['observed']} contro {it(bnx['expected'], 1)} attesi: O/E tra "
      f"{it(bnx['lower_bound']['oe'])} e {it(bnx['upper_bound']['oe'])}. A rischio predetto quasi uguale "
      f"({it(c50['promm_mean'], 1)}% e {it(100 * bnx['expected'] / (c212['n'] - c50['n']), 1)}%) e a tecnica dichiarata uguale il "
      f"rapporto è salito (p a una coda tra {it(pv['with_upper_bound_of_events'], 4)} e {it(pv['with_lower_bound_of_events'], 3)}).")
    ta, tc, tn = E["tavi_arm_all_cause"], E["tavi_arm_cardiac"], E["tavi_arm_noncardiac"]
    rates = E["tavi_arm_rates"]
    lf = {r["trial"]: r for r in E["noncardiac_1y_rate_in_trials_reporting_cardiac_death"]}
    bl = E["standardised_differences_after_matching"]
    w(f"3. **Il braccio TAVI dell'unico confronto diretto non supera la prova dei trial randomizzati.** La sua mortalità a "
      f"1 anno è {pc(rates['all_cause'])} ({DIRECT['death1y_tavi']}/{DIRECT['n_tavi']}). Dai bracci TAVI randomizzati, con la "
      f"stessa composizione per strati di rischio STS, erano attesi {it(ta['expected'], 1)} decessi: O/E {oe_txt(ta)}. "
      f"L'eccesso è tutto non cardiaco: decessi cardiaci {tc['observed']} contro {it(tc['expected'], 1)} attesi "
      f"({oe_in(tc)}), non cardiaci {tn['observed']} contro {it(tn['expected'], 1)} attesi ({oe_in(tn)}). La mortalità non "
      f"cardiaca a 1 anno del braccio ({pc(rates['noncardiac'])}) è quella del trial ad alto rischio PARTNER 1A "
      f"({pc(lf['PARTNER 1A']['noncardiac_rate'])}), non quella del trial a basso rischio PARTNER 3 "
      f"({pc(lf['PARTNER 3']['noncardiac_rate'])}). Dopo l'appaiamento la bicuspidia, che era variabile di appaiamento, resta "
      f"46,5% contro 13,9% (differenza standardizzata {it(bl[0]['smd'])}) e {E['n_abs_smd_clearly_above_0_10']} covariate su "
      f"{E['n_covariates']} superano 0,10.")
    w(f"4. **Chi viene operato con il robot è in larga parte fuori dalla popolazione TAVI.** Nei {PROFILE['n']} pazienti del "
      f"consorzio: valvola bicuspide o unicuspide {pc(D['bicuspid']['p'])}, protesi meccanica {pc(D['mechanical_prosthesis']['p'])}, "
      f"rigurgito 3+ o 4+ {pc(D['regurgitation_3plus_or_4plus']['p'])}, procedure concomitanti {pc(D['concomitant_procedure']['p'])}. "
      f"I pazienti di almeno 70 anni sono al massimo il 50% (mediana 67) e circa il {pc(D['age_70_or_more']['interpolated'], 0)} "
      f"per interpolazione. Quindi almeno metà, e circa due terzi per interpolazione, sta fuori dalla popolazione a cui la TAVI è "
      "raccomandata in classe I (almeno 70 anni e valvola tricuspide).")
    w(f"5. **L'informazione pubblicata non basta per dimostrare un effetto della tecnica.** Per riconoscere un dimezzamento "
      f"della mortalità operatoria rispetto alla chirurgia convenzionale a pari rischio servono circa "
      f"{n_it(H['patients_to_detect_halving_of_mortality'])} pazienti. I pazienti pubblicati non duplicati sono tra "
      f"{G['unique_patients_low']} e {G['unique_patients_high']} ({n_it(G['patients_summed_over_publications'])} se si sommano "
      f"le pubblicazioni, cioè da {it(G['multiplicity_low'], 1)} a {it(G['multiplicity_high'], 1)} volte gli stessi pazienti).")
    w("")
    w("**Lettura.** Nessun vantaggio attribuibile alla tecnica è dimostrabile con l'evidenza pubblicata. Ogni vantaggio "
      "apparente coincide con una selezione documentata: criteri di esclusione dichiarati, casi iniziali più favorevoli a pari "
      "score, comparatore TAVI con mortalità non cardiaca da alto rischio. Un costo specifico della tecnica è invece "
      f"misurabile: reintervento per emotorace {pc(C['consortium_by_phase'][3]['p'])} "
      f"({C['consortium_by_phase'][3]['x']}/{C['consortium_by_phase'][3]['n']}).")
    w("")
    # ------------------------------------------------------------------ 2
    w("## 2. Mortalità operatoria osservata e attesa")
    w("")
    w("Attesi = n × STS-PROM medio. La somma dei rischi individuali è n volte la loro media: il calcolo è esatto solo con "
      "la media, non con la mediana. Intervalli di confidenza esatti di Poisson sul numero osservato.")
    w("")
    w("| Coorte robotica | n | STS-PROM medio | Decessi | Attesi | O/E (IC 95%) |")
    w("|---|---|---|---|---|---|")
    rows = [("Consorzio, taglio a 212 (Badhwar 2024)", 212, it(c212["prom_mean"], 1) + "%", r212),
            ("Chicago (Kitahara 2025)", CHICAGO["n"], it(CHICAGO["prom_mean"], 1) + "%", A["robotic"]["chicago"]),
            ("Taglio a 212 più Chicago", 245, "", rall),
            ("Primi 50 (Wei 2022), annidati nei 212", 50, it(c50["prom_mean"], 1) + "%", A["robotic"]["first50"]),
            ("Pazienti da 51 a 212, per differenza", 162, "", A["robotic"]["patients_51_to_212"]),
            ("Taglio a 300 (Wei 2025), se la media fosse 1,7%", 300, "mediana 1,5%", A["robotic"]["cut300_if_mean_equals_cut212_mean"]),
            ("Taglio a 300, se la media fosse la media dei quartili", 300, "mediana 1,5%",
             A["robotic"]["cut300_if_mean_equals_quartile_average"])]
    for lab, n, pm, r in rows:
        w(f"| {lab} | {n} | {pm} | {it(r['observed'], 0)} | {it(r['expected'], 2)} | {oe_txt(r)} |")
    w("")
    w("| Braccio SAVR convenzionale | Rischio | n | STS-PROM medio | Decessi a 30 giorni | Attesi | O/E (IC 95%) |")
    w("|---|---|---|---|---|---|---|")
    for r in A["reference_savr_arms"]:
        w(f"| {r['trial']} | {RISK_IT[r['risk']]} | {r['n']} | {it(r['prom_mean'], 1)}% | {it(r['observed'], 1)} | "
          f"{it(r['expected'], 1)} | {oe_txt(r)} |")
    w(f"| **Sette bracci insieme** | | | | {it(ref['observed'], 1)} | {it(ref['expected'], 1)} | **{oe_txt(ref)}** |")
    ref6 = A["reference_pooled_without_partner_1a"]
    w(f"| Senza PARTNER 1A (versione 1.0, sei bracci) | | | | {it(ref6['observed'], 1)} | {it(ref6['expected'], 1)} | {oe_txt(ref6)} |")
    lowc, lowm = A["reference_pooled_low_risk_contemporary"], A["reference_pooled_low_risk_incl_median_only_trials"]
    w(f"| PARTNER 3 ed Evolut Low Risk | basso | | | {it(lowc['observed'], 1)} | {it(lowc['expected'], 1)} | {oe_txt(lowc)} |")
    w(f"| Come sopra più NOTION-2 e DEDICATE (mediana al posto della media) | basso | | | {it(lowm['observed'], 1)} | "
      f"{it(lowm['expected'], 1)} | {oe_txt(lowm)} |")
    w("")
    w("Dove il trial stampa solo la percentuale, i decessi sono percentuale × n. Dalla versione 1.1 entra anche PARTNER 1A "
      "(STS-PROM medio 11,7% nel braccio chirurgico, tabella 1 del lavoro).")
    w("")
    # ------------------------------------------------------------------ 3
    w("## 3. Morbilità maggiore o mortalità osservata e attesa")
    w("")
    w("Attesi = n × score composito STS medio (rischio predetto di mortalità o morbilità maggiore). Il numero di pazienti con "
      "almeno un evento non è stampato. È compreso tra il componente più frequente (minimo) e la somma dei componenti (massimo): "
      "decessi, ictus, dialisi, ventilazione oltre 24 ore, reintervento.")
    w("")
    w("| Taglio | n | Score composito medio | Attesi | Pazienti con evento | O/E | IC 95% agli estremi |")
    w("|---|---|---|---|---|---|---|")
    brow = [("Primi 20 (Badhwar 2021)", 20, it(CUTS['first20']['promm_mean'], 1) + "%", B["first20"]),
            ("Primi 50 (Wei 2022)", 50, it(c50["promm_mean"], 1) + "%", b50),
            ("Pazienti da 51 a 212, per differenza", 162, it(100 * bnx["expected"] / 162, 1) + "%", bnx),
            ("Tutti i 212 (Badhwar 2024)", 212, it(c212["promm_mean"], 1) + "%", b212),
            ("Tutti i 300 (Wei 2025), se la media fosse 10,7%", 300, "mediana 10,1%", B["cut300_if_mean_equals_cut212_mean"])]
    for lab, n, sc, b in brow:
        lo, hi = b["lower_bound"], b["upper_bound"]
        if lo["observed"] == hi["observed"]:
            ev, oo = f"{lo['observed']}", it(lo["oe"])
        else:
            ev, oo = f"da {lo['observed']} a {hi['observed']}", f"da {it(lo['oe'])} a {it(hi['oe'])}"
        w(f"| {lab} | {n} | {sc} | {it(b['expected'], 1)} | {ev} | {oo} | {it(lo['lo'])}-{it(hi['hi'])} |")
    cc = B["components_cut212"]
    w("")
    w(f"Componenti nei 212: decessi {cc['deaths']}, ictus {cc['stroke']}, dialisi {cc['dialysis']}, ventilazione prolungata "
      f"{cc['prolonged_ventilation']}, reintervento {cc['reoperation']}. Nei primi 50 il lavoro dichiara nessun decesso e nessuna "
      "morbilità maggiore. La dialisi è una definizione più stretta dell'insufficienza renale dello score: il conteggio osservato "
      "è quindi prudente.")
    w("")
    # ------------------------------------------------------------------ 4
    w("## 4. Reintervento per sanguinamento, per fase e per sede")
    w("")
    w("| Fase del consorzio | Eventi / n | Frequenza (IC 95%) |")
    w("|---|---|---|")
    for r in C["consortium_by_phase"]:
        lab = {"Patients 1 to 50": "Pazienti da 1 a 50", "Patients 51 to 212": "Pazienti da 51 a 212",
               "Patients 213 to 300": "Pazienti da 213 a 300", "All 300": "Tutti i 300"}[r["label"]]
        w(f"| {lab} | {r['x']}/{r['n']} | {pc(r['p'])} ({pc(r['lo'])}-{pc(r['hi'])}) |")
    w("")
    w("| Sede (lavoro di sede) | Eventi / n | Frequenza (IC 95%) |")
    w("|---|---|---|")
    site_it = {"Morgantown, first 50 (Wei 2022)": "Morgantown, primi 50 (Wei 2022)",
               "Morgantown, matched cohort (Jagadeesan 2025)": "Morgantown, coorte appaiata (Jagadeesan 2025)",
               "Barcelona (Sandoval 2025)": "Barcellona (Sandoval 2025)", "Riyadh (Khaliel 2025)": "Riyadh (Khaliel 2025)"}
    for r in C["by_site_report"]:
        w(f"| {site_it[r['label']]} | {r['x']}/{r['n']} | {pc(r['p'])} ({pc(r['lo'])}-{pc(r['hi'])}) |")
    w("")
    w(f"Eterogeneità tra le tre sedi con lavoro proprio (Morgantown appaiata, Barcellona, Riyadh): p esatto "
      f"{it(C['heterogeneity_three_sites_exact_p'], 4)}. Le sedi sono dentro il consorzio e non si sommano ad esso. "
      "Gli incrementi tra tagli presuppongono che ogni taglio contenga il precedente.")
    w("")
    # ------------------------------------------------------------------ 5
    w("## 5. Il confronto diretto con la TAVI messo alla prova sui trial randomizzati")
    w("")
    w("Jagadeesan 2025: 144 RAVR (gennaio 2020-giugno 2023) contro 144 TAVI (gennaio 2017-dicembre 2020), un centro. "
      "Percorso dichiarato: prima RAVR, poi SAVR convenzionale, poi TAVI. I due periodi sono stati scelti di proposito. "
      "Fragilità non misurata. Secondo la lettura di Code, il lavoro dichiara che la TAVI a basso rischio è stata adottata nel "
      "centro solo nel 2019: la frase va confermata sul PDF (pagina 2).")
    w("")
    w("### 5.1 Bilanciamento dopo l'appaiamento")
    w("")
    w("| Covariata | RAVR | TAVI | Differenza standardizzata |")
    w("|---|---|---|---|")
    it_lab = {"Bicuspid valve (matching variable)": "Valvola bicuspide (variabile di appaiamento)",
              "STS risk, low stratum": "Strato STS basso", "Renal failure": "Insufficienza renale",
              "Coronary disease": "Coronaropatia", "Mitral regurgitation > 2+": "Rigurgito mitralico oltre 2+",
              "Tricuspid regurgitation > 2+": "Rigurgito tricuspidale oltre 2+",
              "Aortic insufficiency > 2+": "Insufficienza aortica oltre 2+", "Male sex": "Sesso maschile",
              "Hypertension": "Ipertensione", "Cerebrovascular disease": "Malattia cerebrovascolare",
              "Liver disease": "Epatopatia", "Vascular disease": "Vasculopatia",
              "NYHA class III or IV": "Classe NYHA III o IV", "Age, years": "Età, anni",
              "Diabetes (as printed; prevalence implausibly high in both groups)":
                  "Diabete (come stampato; prevalenza implausibile nei due gruppi)"}
    for r in bl:
        w(f"| {it_lab.get(r['variable'], r['variable'])} | {r['ravr'].replace('.', ',')} | {r['tavi'].replace('.', ',')} | "
          f"{it(r['smd'])} |")
    w("")
    w(f"Sopra 0,10 in valore assoluto: {E['n_abs_smd_clearly_above_0_10']} su {E['n_covariates']} (altre due sono a 0,10). "
      f"Pari o sopra 0,15: {E['n_abs_smd_0_15_or_more']} su {E['n_covariates']}. La frazione di eiezione è stampata solo come "
      "mediana.")
    w("")
    w("### 5.2 Mortalità a 1 anno dei bracci randomizzati")
    w("")
    w("| Rischio | Braccio | n | Mortalità a 1 anno | Cardiaca o cardiovascolare | Non cardiaca | Quota non cardiaca |")
    w("|---|---|---|---|---|---|---|")
    for r in E["pooled_randomised_1y"]:
        w(f"| {RISK_IT[r['risk']]} | {r['arm']} | {n_it(r['n'])} | {pc(r['all_cause'])} | {pc(r['cardiac_rate'])} | "
          f"{pc(r['noncardiac_rate'])} | {pc(r['noncardiac_share'], 0)} |")
    w("")
    w("Basso: PARTNER 3, Evolut Low Risk, NOTION-2, DEDICATE, NOTION. Intermedio: SURTAVI, PARTNER 2A. Alto: CoreValve High "
      "Risk, PARTNER 1A. Frequenze = eventi / n dei bracci sommati.")
    w("")
    w("### 5.3 Osservato e atteso nei due bracci appaiati")
    w("")
    w("Attesi = somma, sugli strati STS stampati (basso, intermedio, alto), di pazienti dello strato × mortalità dei bracci "
      "randomizzati di quello strato.")
    w("")
    w("| Braccio appaiato | Esito a 1 anno | Osservati | Attesi | O/E (IC 95%) |")
    w("|---|---|---|---|---|")
    ra = E["ravr_arm_all_cause_vs_randomised_savr"]
    for lab, es, r in (("TAVI (85 basso, 54 intermedio, 5 alto)", "morte per ogni causa", ta),
                       ("TAVI", "morte cardiaca", tc), ("TAVI", "morte non cardiaca", tn),
                       ("RAVR (100 basso, 39 intermedio, 5 alto), contro bracci SAVR", "morte per ogni causa", ra)):
        w(f"| {lab} | {es} | {r['observed']} | {it(r['expected'], 1)} | {oe_txt(r)} |")
    s1, s2 = E["tavi_arm_all_cause_if_all_below_8pct_are_low_risk"], E["tavi_arm_noncardiac_if_all_below_8pct_are_low_risk"]
    w("")
    w("La soglia tra strato basso e intermedio non è stampata nel lavoro (l'abstract definisce basso-intermedio come STS "
      "sotto 8%). La tabella usa la lettura più favorevole al confronto pubblicato (intermedio = trial a rischio intermedio). "
      f"Se tutti i pazienti sotto 8% fossero a basso rischio, l'O/E del braccio TAVI sarebbe {oe_txt(s1)} per ogni causa e "
      f"{oe_txt(s2, 1)} per la morte non cardiaca.")
    w("")
    w("### 5.4 Causa di morte a definizione uguale")
    w("")
    sh = E["tavi_arm_noncardiac_share"]
    w(f"Nel braccio TAVI appaiato {sh['x']} decessi su {sh['n']} sono non cardiaci: {pc(sh['p'], 0)} "
      f"(IC 95% {pc(sh['lo'], 0)}-{pc(sh['hi'], 0)}). Nei trial che stampano la morte cardiaca:")
    w("")
    w("| Braccio TAVI | Rischio | Mortalità non cardiaca a 1 anno | Quota non cardiaca dei decessi |")
    w("|---|---|---|---|")
    for r in E["noncardiac_1y_rate_in_trials_reporting_cardiac_death"]:
        w(f"| {r['trial']} | {RISK_IT[r['risk']]} | {pc(r['noncardiac_rate'])} | {pc(r['noncardiac_share'], 0)} |")
    w(f"| **Confronto appaiato (Jagadeesan 2025)** | dichiarato basso-intermedio | **{pc(rates['noncardiac'])}** | "
      f"**{pc(sh['p'], 0)}** |")
    w("")
    w("### 5.5 Che cosa implicherebbe il risultato preso alla lettera")
    w("")
    orr, rrr, imp = E["observed_rr_ravr_vs_tavi_1y"], E["randomised_rr_tavi_vs_savr_1y_low_risk"], E["implied_rr_ravr_vs_conventional_savr"]
    w(f"Rischio relativo osservato di morte a 1 anno, RAVR contro TAVI: {it(orr['rr'])} ({it(orr['lo'])}-{it(orr['hi'])}). "
      f"Nei trial randomizzati a basso rischio, TAVI contro SAVR convenzionale: {it(rrr['rr'])} ({it(rrr['lo'])}-{it(rrr['hi'])}), "
      f"Mantel-Haenszel. Con la composizione per strati dei due bracci, l'evidenza randomizzata fa attendere un rapporto TAVI "
      f"contro chirurgia di {it(E['expected_rr_tavi_arm_vs_ravr_arm_from_randomised_evidence'])}. Per accettare il risultato "
      f"pubblicato, la via robotica dovrebbe ridurre la mortalità a 1 anno della stessa operazione di circa il "
      f"{pc(1 - imp['with_strata_mix'], 0)} (rischio relativo implicito {it(imp['with_strata_mix'])}; {it(imp['with_low_risk_trials_only'])} "
      "usando solo i trial a basso rischio).")
    w("")
    w("### 5.6 Il braccio robotico e gli altri esiti")
    w("")
    c1, c1oe, ra2 = E["consortium_1y"], E["consortium_1y_vs_randomised_savr_low_risk"], E["ravr_arm_all_cause_if_all_below_8pct_are_low_risk"]
    rg = E["range_1y_mortality_low_risk_arms"]
    oth = E["tavi_arm_other_outcomes"]
    st30, pm30, lk30 = TAVI_ARM_30D["stroke"], TAVI_ARM_30D["pacemaker"], TAVI_ARM_30D["moderate_or_greater_leak"]
    w(f"- Il braccio RAVR appaiato sta sotto l'atteso: O/E {oe_txt(ra)} contro i bracci SAVR randomizzati ({oe_txt(ra2)} se tutti "
      "i pazienti sotto 8% fossero a basso rischio). È una proporzione grezza (2/144) e la completezza del follow-up a 1 anno non "
      f"è dichiarata. Con il denominatore dichiarato del consorzio ({c1['x']} decessi su {c1['n']} pazienti con follow-up completo, "
      f"{pc(c1['p'])}) l'O/E contro i bracci SAVR a basso rischio è {oe_txt(c1oe)}.")
    w(f"- Le due stime robotiche (1,4% e {pc(c1['p'])}) cadono dentro l'intervallo dei bracci randomizzati a basso rischio: TAVI da "
      f"{pc(rg['tavi'][0])} a {pc(rg['tavi'][1])}, SAVR da {pc(rg['savr'][0])} a {pc(rg['savr'][1])}. I pazienti robotici sono più "
      "giovani di quelli dei trial (età mediana 67 nel consorzio e media 69 nel braccio appaiato, contro medie da 71 a 79 nei "
      "bracci dei trial a basso rischio). Età, follow-up incompleto, selezione e "
      "tecnica non sono separabili: questo scarto non è attribuibile.")
    w(f"- Ictus e pacemaker del braccio TAVI appaiato sono dentro l'intervallo dei bracci TAVI randomizzati: ictus "
      f"{pc(oth['stroke']['p'])} (trial da {it(min(st30.values()), 1)}% a {it(max(st30.values()), 1)}%), pacemaker "
      f"{pc(oth['pacemaker']['p'])} (trial da {it(min(pm30.values()), 1)}% a {it(max(pm30.values()), 1)}%).")
    w(f"- Il leak paravalvolare a 30 giorni del braccio TAVI appaiato è {pc(oth['paravalvular_leak_30d']['p'])}. Nei bracci TAVI "
      f"con il dato estratto il leak almeno moderato va da {it(min(lk30.values()), 1)}% a {it(max(lk30.values()), 1)}%. Il grado "
      "della riga va confermato sul PDF prima di usare questo confronto.")
    w("")
    # ------------------------------------------------------------------ 6
    w("## 6. Chi viene operato: sovrapposizione con la popolazione TAVI")
    w("")
    w("Coorte indice: consorzio, 300 pazienti (Wei 2025). Raccomandazione di classe I per la TAVI (ESC/EACTS 2025): almeno 70 "
      "anni e valvola tricuspide.")
    w("")
    w("| Caratteristica | n/300 | Frequenza (IC 95%) |")
    w("|---|---|---|")
    for lab, k in (("Valvola bicuspide o unicuspide", "bicuspid"), ("Rigurgito aortico 3+ o 4+", "regurgitation_3plus_or_4plus"),
                   ("Protesi meccanica", "mechanical_prosthesis"), ("Procedure concomitanti", "concomitant_procedure"),
                   ("Senza stenosi severa", "not_severe_stenosis")):
        r = D[k]
        w(f"| {lab} | {r['x']}/{r['n']} | {pc(r['p'])} ({pc(r['lo'])}-{pc(r['hi'])}) |")
    a70, a65 = D["age_70_or_more"], D["age_under_65"]
    w("")
    w(f"- Età: mediana 67 (59-72). Al massimo il 50% ha almeno 70 anni (limite certo, dalla mediana). Per interpolazione lineare "
      f"tra mediana e terzo quartile: {pc(a70['interpolated'], 0)}. Dalla coorte di Morgantown (media 67, DS 9,3; normale): "
      f"{pc(a70['morgantown_normal_approx'], 0)}. Sotto i 65 anni: {pc(a65['interpolated'], 0)} per interpolazione, "
      f"{pc(a65['morgantown_normal_approx'], 0)} dalla normale.")
    o = D["outside_class_I_tavi_population"]
    w(f"- Fuori dalla popolazione di classe I (meno di 70 anni oppure bicuspide): almeno {pc(o['hard_lower_bound'], 0)} (limite "
      f"certo), almeno {pc(o['interpolated_lower_bound'], 0)} per interpolazione. La distribuzione congiunta di età e morfologia non "
      "è stampata: sono limiti, non stime.")
    w("- Nei bracci TAVI dei trial a basso rischio (normale, da media e DS stampate):")
    w("")
    w("| Trial | Età media (DS) | Almeno 70 anni | Sovrapposizione delle età con la coorte robotica di Morgantown |")
    w("|---|---|---|---|")
    for r in D["low_risk_trial_tavi_arms_age"]:
        w(f"| {r['trial']} | {it(r['age_mean'], 1)} ({it(r['age_sd'], 1)}) | {pc(r['share_70_or_more'], 0)} | "
          f"{it(r['age_overlap_with_morgantown_ravr'])} |")
    w("")
    # ------------------------------------------------------------------ 7
    w("## 7. Denominatori di selezione")
    w("")
    m, bc = F["morgantown_first_13_months"], F["barcelona"]
    w(f"- **Morgantown, primi 13 mesi (Wei 2022).** {m['ravr']} RAVR e {m['nonrobotic_savr']} SAVR non robotiche: il "
      f"{pc(m['share_robotic'])} delle sostituzioni chirurgiche è stato robotico. Motivi dichiarati per le {m['nonrobotic_savr']}:")
    w("")
    w("| Motivo | n | Quota |")
    w("|---|---|---|")
    rs_it = {"Concomitant procedures (CABG, ascending aorta)": "Procedure concomitanti (bypass, aorta ascendente)",
             "Emergency, LVEF < 0.25, severe peripheral vascular disease or planned mechanical support":
                 "Urgenza, frazione di eiezione sotto 0,25, vasculopatia periferica severa o supporto meccanico previsto",
             "Planned aortic root operation": "Chirurgia della radice prevista",
             "Acute bacterial endocarditis": "Endocardite batterica acuta", "Redo operation": "Reintervento",
             "Failed TAVR": "TAVI fallita"}
    for r in m["reasons"]:
        w(f"| {rs_it[r['reason']]} | {r['n']} | {pc(r['share'])} |")
    w("")
    w(f"- **Barcellona (Sandoval 2025).** {bc['ravr']} RAVR in 35 mesi, a fronte di circa 110 sostituzioni isolate e 150 TAVI "
      f"all'anno: la via robotica è il {pc(bc['share_of_isolated_surgical_avr'])} delle sostituzioni chirurgiche isolate e il "
      f"{pc(bc['share_of_isolated_avr_plus_tavi'])} di sostituzioni isolate più TAVI.")
    w("- I pazienti avviati alla TAVI non compaiono in nessun denominatore di Morgantown. I pazienti valutati e rifiutati per la "
      "via robotica non sono pubblicati da nessun centro.")
    w("")
    # ------------------------------------------------------------------ 8
    w("## 8. Base di evidenza e dimensione dell'informazione")
    w("")
    w(f"- Pazienti sommando le pubblicazioni: {n_it(G['patients_summed_over_publications'])}. Non duplicati: tra "
      f"{G['unique_patients_low']} e {G['unique_patients_high']}. Un lavoro ne fornisce dal {pc(G['share_one_report_low'], 0)} "
      f"all'{pc(G['share_one_report_high'], 0)}, un centro dal {pc(G['share_one_centre_low'], 0)} al "
      f"{pc(G['share_one_centre_high'], 0)}. Secondo la lettura di Code la concentrazione è già stata pubblicata (Leung 2026): non "
      "è un risultato nuovo.")
    w(f"- Mortalità attesa con chirurgia convenzionale al rischio delle coorti robotiche: "
      f"{pc(H['mortality_rate_expected_with_conventional_savr'], 2)} (STS-PROM medio 1,7% × O/E di riferimento {it(ref['oe'])}).")
    w(f"- Pazienti necessari (test esatto di Poisson a un campione, alfa 0,025 a una coda, potenza 80%): "
      f"{n_it(H['patients_to_detect_halving_of_mortality'])} per un dimezzamento della mortalità, "
      f"{n_it(H['patients_to_detect_30pct_reduction_of_mortality'])} per una riduzione del 30%, "
      f"{n_it(H['patients_to_detect_25pct_reduction_of_composite'])} per una riduzione del 25% del composito. Pazienti con "
      f"rischio medio stampato: {H['patients_with_printed_mean_predicted_risk']}.")
    w("")
    # ------------------------------------------------------------------ 9
    w("## 9. Limiti")
    w("")
    for t in (
        "Il controllo a vista dei valori sui PDF è stato fatto da un solo lettore.",
        "Le analisi sono state definite dopo l'estrazione. Va dichiarato nel protocollo e nel manoscritto.",
        "I tagli del consorzio sono annidati. Gli incrementi sono ottenuti per differenza.",
        "I primi lavori potrebbero aver definito il reintervento in modo diverso dai successivi (evacuazione di emotorace non "
        "contata come reintervento per sanguinamento). Il risultato sui 212 pazienti non dipende da questo.",
        "Il numero di pazienti con almeno un evento del composito è noto solo come intervallo.",
        "STS-PROM e score composito sono quelli calcolati dagli autori. Versione del modello non dichiarata. Il 17% dei "
        "pazienti ha procedure concomitanti.",
        "Il lavoro dei 300 stampa mediane, non medie.",
        "La morte è definita cardiaca nel lavoro appaiato e nei trial PARTNER, cardiovascolare negli altri trial. Il confronto a "
        "definizione uguale è nella sezione 5.4.",
        "Le proporzioni a 1 anno del lavoro appaiato sono grezze, senza censura.",
        "I bracci dei trial hanno età maggiore, esclusione quasi completa delle bicuspidi ed eventi aggiudicati.",
        "Ricerca incompleta: Embase non interrogato, 58 testi non letti, di cui 16 probabilmente eleggibili.",
    ):
        w(f"- {t}")
    w("")
    # ------------------------------------------------------------------ 10
    w("## 10. Che cosa serve per chiudere")
    w("")
    w("1. Fatto: i 225 valori della versione 1.0 sono stati confermati sulle pagine (rapporto di verifica del 21 novembre 2026).")
    w("2. Dal lavoro appaiato (PDF): soglie degli strati STS, variabili del propensity, grado del leak, completezza del "
      "follow-up a 1 anno, frase completa sulle cause dei 18 decessi TAVI, causa dei 2 decessi RAVR, frase sull'adozione della "
      "TAVI a basso rischio nel centro.")
    w("3. Dagli autori del consorzio: media di STS-PROM e dello score composito nei 300, numero di pazienti con almeno un evento "
      "del composito, eventi per sede, completezza del follow-up.")
    w("4. Fatto nella versione 1.1: PARTNER 1A (STS-PROM medio ed età) e numerosità dei bracci, verificate sulle pagine.")
    w("5. Embase e i testi completi di priorità A.")
    w("")
    w("## File")
    w("")
    w("- `faseD_analisi.py`: tutte le analisi e le figure.")
    w("- `faseD_risultati.json`: tutti i risultati numerici.")
    w("- `faseD_input_da_verificare.csv`: ogni valore usato, con fonte e pagina.")
    w("- `check_inputs_vs_db.py`: ritrova i valori chiave nelle citazioni di `database_v2`.")
    w("- `fig1_benchmark_mortalita_1_anno` e `fig2_osservato_atteso` (PNG e SVG).")
    with open(os.path.join(outdir, "MANITOBA1_faseD_risultati_preliminari.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")


# ----------------------------------------------------------------------------
# 5. OUTPUT
# ----------------------------------------------------------------------------
def main():
    outdir = sys.argv[1] if len(sys.argv) > 1 else "faseD_output"
    os.makedirs(outdir, exist_ok=True)
    R = run()
    with open(os.path.join(outdir, "faseD_risultati.json"), "w", encoding="utf-8") as f:
        json.dump(R, f, indent=1, default=lambda o: list(o) if isinstance(o, tuple) else str(o))
    with open(os.path.join(outdir, "faseD_input_da_verificare.csv"), "w", newline="", encoding="utf-8") as f:
        checked = {}
        if len(sys.argv) > 3 and os.path.exists(sys.argv[3]):
            with open(sys.argv[3], newline="", encoding="utf-8") as g:
                checked = {r["key"]: r for r in csv.DictReader(g)}
        new_status = {
            "mayo.": ("abstract text supplied by the PI on 2026-11-22; not a PDF page", "ECTSS 2025 abstract CQ35"),
            "census.world_total_claimed": ("read on the publisher page on 2026-11-21; PDF not held", ""),
            "direct.": ("sì (page image read on 2026-11-22)", "Propensity match Badhwar.pdf"),
            "cut212.prom_sd": ("sì (same cell as cut212.prom_mean)", "Multinational 2.pdf p4"),
            "trial.PARTNER 1A.": ("sì (verification report of 2026-11-21, point 4d)", "Partner 1A high risk.pdf p5"),
        }
        w = csv.DictWriter(f, fieldnames=["key", "value", "source", "page", "as_printed", "checked_on_pdf",
                                          "pdf_file_and_page_seen", "note", "in_version_1_0"])
        w.writeheader()
        seen = set()
        for row in INPUT_LOG:
            if row["key"] in seen or row["value"] is None:
                continue
            seen.add(row["key"])
            out = dict(row, pdf_file_and_page_seen="", note="", in_version_1_0="no")
            c = checked.get(row["key"])
            if c is not None and str(c["value"]) == str(row["value"]):
                out.update(checked_on_pdf=c["checked_on_pdf"], pdf_file_and_page_seen=c.get("pdf_file_and_page_seen", ""),
                           note=c.get("note", ""), in_version_1_0="yes")
            else:
                for prefix, (status, where) in new_status.items():
                    if row["key"].startswith(prefix):
                        out.update(checked_on_pdf=status, pdf_file_and_page_seen=where)
                        break
            w.writerow(out)
    if "--preliminary-figures" in sys.argv:
        figure_benchmark(R, outdir)
        figure_oe(R, outdir)
        figure_benchmark(R, outdir, journal=True)
        figure_oe(R, outdir, journal=True)
    n_checks = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].isdigit() else None
    write_report_it(R, outdir, n_checks)
    print(f"Written to {outdir}: report, faseD_risultati.json, faseD_input_da_verificare.csv (version 1.2)")
    return R


if __name__ == "__main__":
    main()
