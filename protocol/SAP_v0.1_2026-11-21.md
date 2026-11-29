# Statistical Analysis Plan v0.1

**Review.** Who Actually Undergoes Robotic Aortic Valve Replacement? Patient Selection, Clinical Profiles, and Generalizability: A Systematic Review and Quantitative Evidence Synthesis (MANITOBA 1, project `ravr_selection`; target European Heart Journal).

| Field | Value |
|---|---|
| SAP version and date | v0.1, 2026-11-21 |
| Based on protocol version | `projects/ravr_selection/protocol_v0.1.md` (working, not yet approved or registered) |
| Prepared by | Senior Meta-analysis Biostatistician, committee member 10 (an AI specialist role, not a human professional) |
| Approved by PI (date) | NOT APPROVED. Pending. |
| Written before or after extraction | After extraction and after the coordinator's dossier printed the index cohort and the direct comparison as published. Written before any pooling, summary estimate, standardised difference or model fit. |
| Status of Phase D | Not authorised. Nothing in this document is a result. |

**What was done to write this plan (this session, read-only).** The dossier `reports/committee_dossier_phaseAB_2026-11-21.md` and `protocol_v0.1.md` were read in full. `extraction/output/studies.csv` (49 rows), `baseline_long.csv` (579 records), `selection.csv` (190), `comparison.csv` (32), `variable_availability.csv` (44 rows), `census/cohort_families.csv` (28 rows) and the header and status columns of `<project folder>/extraction/output/extraction_long.csv` were inspected with `<project path>` (3.11.18, standard library `csv` and `collections` only). Only counts of records, cohorts and patients and listings of printed values were produced. No pooled or summary estimate, no standardised difference and no confidence interval was computed. Nothing was installed. `pip index versions` was queried for scipy, matplotlib and pytest (read-only, no installation).

**Honesty statement about blinding.** The plan is not blind to the data: the extraction tables and the dossier show the printed values. The safeguard is therefore not blinding but rules fixed here before any synthesis, thresholds that do not depend on results, and the obligation to report every analysis listed, whatever it shows.

---

## 0. The data structure that governs everything

1. One report (Wei 2025, 10-site consortium, n=300) carries 300 of the 356 non-duplicated patients (84% as stated in the dossier), and 217 of those 300 come from one centre (Morgantown).
2. The other nine independent cohorts hold 56 patients: one series of 33 (Chicago, means without SD, no sex distribution), one of 7, one of 5, one of 4, two of 2 and three single cases. A further cohort of 8 (Taipei, combined aortic and mitral) is of uncertain independence.
3. The consortium prints medians and IQR for continuous variables and gives no site-level baseline data. Site-level data exist only through separate, overlapping reports: WVU (Jagadeesan 2025, n=174), Barcelona (Sandoval 2025, n=25), Riyadh (Khaliel 2025, n=15).
4. There is one direct comparison (RAVR versus TAVI, one centre, non-contemporaneous periods), no eligible baseline comparison with conventional SAVR, and one selection denominator (WVU, first 50 RAVR and 101 non-robotic SAVR).

Consequence: this is, quantitatively, the description of one consortium cohort with a small and heterogeneous periphery. Most of the PI's list of "when appropriate" analyses is not appropriate, and this plan says so item by item. A random-effects model cannot create independent information that the literature does not contain.

---

## 1. Objectives and estimands

Associations from aggregate data are never given a causal reading. No claim of superiority or inferiority of RAVR.

### Q1. Who is operated (description)

- **Target population.** Patients reported in the located literature as having undergone RAVR. This is a published population, not the population of all RAVR patients and not the population of RAVR candidates.
- **Estimand 1a (primary, per variable).** The distribution of each preoperative characteristic within each independent cohort of 5 or more patients, as printed (count and proportion, or mean and SD, or median and IQR), with a within-cohort confidence interval where the printed statistic allows one.
- **Estimand 1b (secondary, two variables only).** For age and sex, at centre level (analysis set B, section 2): the mean of the between-centre distribution of the centre-level parameter, and the between-centre dispersion (tau and 95% prediction interval). This describes "the average published programme and how much programmes differ". It is not "the average RAVR patient".
- **Can be estimated.** Cohort-level proportions and central values; between-centre spread for age and sex.
- **Cannot be estimated.** A patient-level distribution across cohorts (no individual data in the series); joint distributions of characteristics (for example young and bicuspid and low risk); any anatomical profile (annulus, root, chest wall, access vessels are quantified in 5 patients or fewer); the profile of all RAVR patients worldwide (unpublished programmes are unobserved).

### Q2. Difference from TAVI and from conventional SAVR (direct comparisons only)

- **Estimand 2a.** Within Jagadeesan 2025 (WVU): the standardised difference and the absolute difference of each printed baseline characteristic between the RAVR group (n=174, January 2020 to June 2023) and the TAVI group (January 2017 to December 2020), unmatched; the same after the authors' matching (144 versus 144) as a description of the matched subset.
- **Can be estimated.** Sixteen characteristics in one centre (15 single characteristics plus the three-level STS risk category).
- **Cannot be estimated.** A generalisable RAVR versus TAVI profile difference (one centre, one heart team, different calendar periods, the RAVR cohort nested in the consortium); any difference from conventional SAVR (no eligible baseline comparison); adjusted differences (no joint distributions).

### Q3. Factors associated with selection for the robotic strategy

- **The causal or predictive estimand** (probability of being selected for RAVR given patient characteristics, among candidates for aortic valve intervention) **is not estimable.** It needs a defined candidate population with individual characteristics for selected and non-selected patients. No report provides it.
- **What is available instead.** (i) Estimand 2a read as a marginal, unadjusted contrast between two treated groups from different periods; (ii) estimand 3a: the frequency with which each stated exclusion criterion appears across independent programmes (descriptive count); (iii) estimand 3b: at WVU, the distribution of the printed reasons for non-robotic surgery among 101 SAVR patients (descriptive count).
- **Cannot be estimated.** Multivariable or independent associations; the relative weight of each factor; the effect of any factor on selection; selection among patients who were sent to TAVI or not treated.

### Q4. How far selection limits generalisability

- **Estimand 4a (descriptive counts).** Concentration of the evidence base by consortium, centre, country and period.
- **Estimand 4b (estimand with uncertainty, one centre).** RAVR as a proportion of all surgical AVR at WVU during the period of the first 50 RAVR cases.
- **Estimand 4c (descriptive counts).** Reporting completeness per variable.
- **Estimand 4d (optional, PI decision, section 5.3).** Descriptive benchmarking of the index cohort against prespecified external reference populations.
- **Cannot be estimated.** The proportion of the aortic valve disease population that would be eligible for RAVR; transportability of published RAVR outcomes to an unselected population (no outcome model, no individual data, no reference population with the same variable definitions). The honest product of Q4 is a documented set of reasons why generalisability is not established, not a number measuring it.

---

## 2. Unit of analysis and handling of overlap

### 2.1 Units

- **Independent cohort (cohort family).** The unit of the census and of analysis set A. Defined in `census/cohort_families.csv`.
- **Centre-level cohort.** The unit of analysis set B. A single operating centre with its own baseline table.
- **Consortium aggregate.** Wei 2025 (n=300). One unit in set A; absent from set B.

### 2.2 Analysis sets (fixed before analysis)

**Set A (primary; independent cohorts).** Ten core cohorts, 356 patients: Wei 2025 (300), Kitahara 2025 (33), Koprivanac 2026 (7), Folliguet 2005 (5), Sun 2022 (4), Nagaoka 2020 (2), Yoshikawa 2023 (2), Balkhy 2018 (1), Toubat 2026 (1), Honda 2026 (1). The Taipei cohort (Wei LY 2025, n=8) is shown in every table with a flag "independence uncertain, combined aortic and mitral surgery" and is counted only in the sensitivity analysis S1. `variable_availability.csv` counts it (11 cohorts, 364 patients); this plan reports those counts as they are in the file and names Taipei where it contributes.

**Set B (secondary; centres).** One row per centre with its own baseline data, the consortium aggregate removed to avoid double counting:

| Centre | Representing report | n | Role in family register |
|---|---|---|---|
| WVU Morgantown | Jagadeesan 2025, unmatched RAVR group | 174 | nested |
| Barcelona | Sandoval 2025 | 25 | partly nested |
| Riyadh | Khaliel 2025 | 15 | partly nested |
| Chicago | Kitahara 2025 (rapid deployment) | 33 | index |
| Taipei NTUH | Wei LY 2025 | 8 | independence uncertain |
| Cleveland | Koprivanac 2026 | 7 | index |
| Paris | Folliguet 2005 | 5 | index |
| Chongqing | Sun 2022 | 4 | index (fewer than 5: listing only) |

Seven centres with 5 or more patients, 267 patients. Set B is not a superset of set A: it loses the consortium patients of sites with no separate report (Houston 14, Madison 11, Sao Paulo 6, Prague 3, Sydney 3, Boston 2, and the consortium's Taipei 9 if they are not the Wei LY patients) and the Morgantown patients operated after June 2023, and it gains at least 3 Barcelona and 2 Riyadh patients operated after the consortium cut. In set B, overlap between centres is nil by construction; overlap of Taipei with the consortium is irrelevant because the consortium is not in the set.

Sets A and B are never combined, and no patient total is formed by adding a site report to the consortium report.

### 2.3 Which report represents a family, per variable

1. The index report of the family represents it for every variable it reports (Wei 2025 for F01, Kitahara 2025 series for F02).
2. If the index report does not report the variable, the largest nested report that does is used as a **nested proxy**: shown in descriptive tables with its own n and period, flagged, never pooled with other cohorts in set A and never counted as additional patients. Order for F01: Jagadeesan 2025 (174), then Badhwar 2024 (212, four sites), then Wei 2022 (50), then Badhwar 2021 (20).
3. In set B, WVU is represented by Jagadeesan 2025 (largest single-centre report, widest variable set). For a variable absent from Jagadeesan 2025, Wei 2022 (n=50) is the WVU proxy, flagged. Badhwar 2024 is multi-site and never represents a centre.
4. Within a publication, the whole-cohort unmatched data are used; matched data are used only in the direct comparison (section 5.1). Subgroup data (for example the 19 root enlargements of Darehzereshki 2023) are narrative only.
5. When a publication prints two values for the same quantity (table versus text), the table value is primary, the other is recorded as a discrepancy and used in a sensitivity analysis if it would change a result.
6. Publications of unclear eligibility (Ruiz 2026, AlJamal 2025, Balkhy 2022, Raikar 2025) are in no primary analysis. Ruiz 2026 enters sensitivity analysis S3 only if the PI rules it eligible.
7. Case reports that cannot be shown to be new patients (Comas 2022, Pickering 2025, Murtaza 2025, Pereda 2022, Kitahara 2025 case report, Darehzereshki 2025 vignette) are not counted and not listed as additional patients. Their selection statements are used in section 6.3 under their programme.

### 2.4 No subtraction of nested aggregates as an estimate

Site or period-specific values will not be derived by subtracting one report from another (for example consortium minus Morgantown, or the 300-patient cut minus the 212-patient cut): periods and site lists do not nest exactly and continuous variables are medians. Differencing of printed counts between nested cuts is permitted only as a **diagnostic of source consistency** (section 3.4), is labelled as such, and is never reported as an estimate.

### 2.5 Cohort size tiers (fixed)

- **Tier 1, series of 5 or more patients:** contribute cohort-level estimates with intervals.
- **Tier 2, fewer than 5 patients (Sun 4, Nagaoka 2, Yoshikawa 2, Balkhy 1, Toubat 1, Honda 1; 11 patients):** counted in the census, in the concentration counts and in reporting completeness; their preoperative data are presented patient by patient in a case-listing table (the values are published individual values, not reconstructed). They contribute no cohort-level estimate, no interval and no weight to any pooled model. Reason: a single case or a 2 to 4 patient report is selected for publication by novelty, has no sampling frame, and a "proportion" or "mean" from it estimates nothing. The threshold of 5 is a convention fixed here before analysis; the series of exactly 5 (Paris) and 7 (Cleveland) remain very imprecise and are examined by leave-one-out.
- A single descriptive sensitivity tally (S13) adds tier 2 patients to show that they cannot move the picture; it carries no interval.

---

## 3. Planned analysis for every variable

### 3.1 Rules that apply to all rows

- **Pooling rule.** A random-effects synthesis is run only if at least 5 tier 1 cohorts of the same analysis set report the variable with a common definition and a usable statistic (count and denominator; or mean and SD). With 2 to 4 such cohorts: per-cohort estimates and intervals in one table or forest-type display, no pooled estimate, no diamond. With 1: that cohort's estimate and interval, labelled "single cohort". The threshold is fixed here and is not relaxed after seeing results.
- **Outcome of the rule on the present data.** In set A no variable reaches 5 tier 1 cohorts with a usable statistic (maximum: age with Wei 2025 median and IQR, Kitahara mean without SD, Koprivanac, Folliguet, and Taipei if admitted). In set B, age and sex reach it. Aortic regurgitation as the operated lesion reaches it only if a common definition is certified (section 3.3, row 3).
- **Medians and IQR.** Reported as printed. No conversion to mean and SD in any primary analysis. The index cohort prints medians because the authors judged the distributions non-normal, and for STS score, gradient and LVEF a normal-theory conversion would be wrong. One conversion is allowed, in sensitivity analysis S8 only: Barcelona age (median and IQR, n=25) by the quantile-based estimators of Luo 2018 (mean) and Wan 2014 (SD), which assume an approximately normal underlying distribution; the assumption is checked with the quartile skewness (q1 + q3 - 2 median) / (q3 - q1), the conversion is abandoned if its absolute value exceeds 0.2, and the result is labelled "converted". No other variable is converted.
- **Means without SD** (Kitahara 2025: age, STS score). Displayed; not pooled; no SD is imputed or borrowed.
- **Individual values in series** (Koprivanac 7, Sun 4). The cohort mean and SD recomputed from the printed individual values are used only to cross-check the printed summary; a mismatch is reported as a data problem.
- **Definitions.** A variable is synthesised only within one definition. Definition groups are fixed in `analysis/ravr_selection/config/definitions.csv` before Phase D by the clinical members and approved by the PI; the biostatistician does not decide clinical equivalence.
- **Counts.** Column "k / N" below is "independent cohorts reporting / patients in those cohorts" exactly as in `variable_availability.csv` (11 cohorts, 364 patients, Taipei included). These counts mark that the variable is mentioned for the cohort; the "usable data" column states what is actually analysable, which is often less.

Plan codes: **RE** random-effects synthesis; **CI-table** per-cohort estimates with intervals, no pooling; **Single** one cohort with its interval; **Table** values as printed, no interval; **Listing** patient-by-patient table; **Narrative** text only; **Completeness** enters only the reporting-completeness analysis (section 6.4).

### 3.2 Table of planned analyses (all 44 rows of `variable_availability.csv`)

| # | Domain / variable | k / N (file) | Usable data, set A | Set B centres (n at least 5) with usable data | Plan | Reason |
|---|---|---|---|---|---|---|
| 1 | demography / age | 11 / 364 | Wei 300 median and IQR; Kitahara 33 mean, no SD; Koprivanac 7 and Folliguet 5 mean and SD; Taipei 8 mean and SD; 12 individual values in tier 2 | 7 centres, 267 patients; mean and SD in 5 (WVU, Riyadh, Taipei, Cleveland, Paris; 209 patients); Barcelona median and IQR; Chicago mean only | Set A: CI-table plus Listing. Set B: **RE on centre means (k=5)**, secondary; S8 adds Barcelona converted | Only variable with wide coverage; set A fails the pooling rule; set B meets it |
| 2 | demography / sex | 11 / 364 | Counts in Wei 300, Koprivanac 7, Folliguet 5, Taipei 8; Kitahara gives sex for one vignette patient only, so the series of 33 does not report sex; individual values in tier 2 | 6 centres, 234 patients (WVU, Barcelona, Riyadh, Taipei, Cleveland, Paris) | Set A: CI-table plus Listing. Set B: **RE on proportion male (k=6)**, secondary | As row 1 |
| 3 | cardiac_status / valve_lesion | 10 / 356 | Wei 300 (severe stenosis count; regurgitation by grade); Kitahara 33 (stenosis 20, insufficiency 13); Koprivanac 7; Folliguet 5; tier 2 individual | Barcelona, Riyadh, Chicago, Cleveland, Paris give the operated lesion; WVU gives only "more than 2+ regurgitation" (Jagadeesan) or "pure AI" in the first 50 (Wei 2022) | CI-table by definition group. **Conditional RE** on "regurgitation as the isolated or predominant operated lesion" only if the clinical members certify a common definition for at least 5 centres before Phase D; otherwise no pooling | Definitions differ (severity grade versus operated lesion); largest centre not harmonisable without a nested early proxy |
| 4 | cardiac_status / lvef | 8 / 353 | Wei 300 median and IQR; Taipei 0 of 8 below 50%; Koprivanac 7 individual values and "1 not normal"; 5 single patients; Kitahara vignette "preserved" only (series not reported) | Barcelona median and IQR; Riyadh categories; WVU median and IQR | Table (continuous as printed) and CI-table for "LVEF below 50%" where printed; Listing | Medians, mixed thresholds, mixed units (fraction and percent: unit harmonised by rule, value unchanged) |
| 5 | anatomy / annulus_root_dimensions | 4 / 5 | Individual values in 4 single patients; one qualitative statement | none | Listing; Narrative; Completeness | Quantified in 5 patients; the absence is the finding |
| 6 | anatomy / bicuspid_valve | 4 / 310 | Wei 300 (unicuspid or bicuspid); Koprivanac 7 (text 4 of 7, table suggests 5); 3 individual | WVU, Barcelona, Cleveland (k=3) | CI-table; no pooling | k below 5 |
| 7 | cardiac_status / nyha | 4 / 311 | Wei 300 (classes I to IV); Taipei 8 (I to II versus III to IV); 3 individual | WVU, Barcelona, Riyadh, Taipei as class III or IV (k=4) | CI-table for class III or IV; full class distribution for Wei 2025 | k below 5 |
| 8 | cardiac_status / unmapped | 4 / 13 | Individual and qualitative items (symptoms, septal defect, individual LVEF of Koprivanac) | n/a | Listing; Koprivanac LVEF values moved to row 4 by a harmonisation-rule amendment (not by hand) | Not a variable |
| 9 | demography / bsa | 4 / 15 | Taipei mean and SD; Sun 4 and 3 single patients individual | none | Table; Listing | 15 patients |
| 10 | anatomy / ascending_aorta | 3 / 5 | Individual values, 5 patients | none | Listing; Narrative; Completeness | As row 5 |
| 11 | anatomy / chest_wall_thoracic_anatomy | 3 / 5 | Individual values, 5 patients | none | Listing; Narrative; Completeness | As row 5 |
| 12 | cardiac_status / valve_gradient_area | 3 / 303 | Wei 300 median and IQR (mean or peak gradient not specified); 3 patients individual | Barcelona median and IQR | Table; Listing | Medians; definition not printed in the index cohort |
| 13 | comorbidity / coronary_disease | 3 / 309 | Wei 300; Taipei 8; one case | WVU, Taipei; Barcelona prints "ischaemic cardiomyopathy" (different construct) | CI-table; no pooling | k below 5; the variable is itself an exclusion criterion in several programmes (cross-read with section 6.3) |
| 14 | demography / bmi | 3 / 309 | Wei 300 median and IQR; Koprivanac 7 mean (SD on the following page, to be verified) and individual values; Nagaoka 2 individual | Riyadh mean and SD; WVU only in early cuts (Wei 2022, Badhwar 2021) | Table; Listing | Medians; k below 5 |
| 15 | operative_risk / sts_prom | 3 / 334 | Wei 300 median and IQR (1.5 in table, 1.6 in text); Kitahara 33 mean, no SD; one case | Riyadh median and IQR; WVU mean and SD only in early cuts | Table; no pooling; no conversion | Skewed variable, medians, missing SD; score version not stated |
| 16 | other / unmapped | 3 / 13 | Body image and anxiety or depression scores (Sun, 4 patients); medications (Taipei) | n/a | Listing; Narrative | Not baseline clinical profile in the sense of Q1 |
| 17 | anatomy / calcification | 2 / 3 | Individual, 3 patients | none | Listing; Narrative; Completeness | As row 5 |
| 18 | cardiac_status / mitral_tricuspid_regurgitation | 2 / 301 | Wei 300 (moderate or greater); one case | WVU (more than 2+) | Single (Wei 2025), with WVU proxy shown separately | Thresholds differ between the consortium and its main site |
| 19 | comorbidity / cerebrovascular_disease | 2 / 308 | Wei 300 (cerebrovascular accident); Taipei 8 (stroke history) | WVU (cerebrovascular disease), Barcelona, Riyadh, Taipei | CI-table by definition; no pooling | k below 5 within a definition |
| 20 | comorbidity / hypertension | 2 / 301 | Wei 300; one case | WVU, Barcelona, Riyadh (k=3) | CI-table; no pooling | k below 5 |
| 21 | comorbidity / peripheral_vascular_disease | 2 / 308 | Wei 300 (peripheral artery disease); Taipei 8 ("mild") | WVU prints "vascular disease" (broader); Riyadh | CI-table by definition; no pooling | Definitions differ; also an exclusion criterion |
| 22 | comorbidity / renal_disease | 2 / 308 | Wei 300 (end-stage renal disease); Taipei 8 (chronic kidney disease) | WVU (renal failure), Barcelona (chronic kidney disease, creatinine), Riyadh | CI-table by definition; no pooling | Three different constructs |
| 23 | comorbidity / unmapped | 2 / 9 | Qualitative, individual | n/a | Listing | Not a variable |
| 24 | demography / height | 2 / 6 | Sun 4, Nagaoka 2 individual | Barcelona median and IQR | Listing | 6 patients |
| 25 | demography / weight | 2 / 6 | As row 24 | Barcelona median and IQR | Listing | 6 patients |
| 26 | cardiac_status / lv_dimensions | 1 / 1 | One case | Riyadh mean and SD | Listing | One patient |
| 27 | cardiac_status / prior_cardiac_surgery | 1 / 33 | Kitahara 33 (4 redo) | none; stated exclusion at WVU and Barcelona | Single (Chicago) and cross-read with exclusion criteria | The variable is mostly defined by exclusion, not by reporting |
| 28 | cardiac_status / urgency | 1 / 1 | One case | WVU early proxy (Wei 2022) | Narrative; Completeness | Not reported by any series in set A |
| 29 | comorbidity / atrial_fibrillation | 1 / 300 | Wei 300 | Riyadh; WVU early cuts | Single | One cohort |
| 30 | comorbidity / chronic_lung_disease | 1 / 8 | Taipei 8 (0 of 8) | Riyadh (0 of 15); WVU early cuts | Table with nested proxies; Completeness | Absent from the index cohort |
| 31 | comorbidity / diabetes | 1 / 300 | Wei 300, as printed | WVU, Barcelona, Riyadh (k=3) | Table as printed, **flagged "source value of doubtful validity"**; no pooling; see 3.4 | Implausible and inconsistent values in the consortium family |
| 32 | comorbidity / dyslipidaemia | 1 / 1 | One case | Barcelona | Listing; Completeness | One patient |
| 33 | comorbidity / pacemaker | 1 / 300 | Wei 300 | none | Single | One cohort |
| 34 | comorbidity / smoking | 1 / 8 | Taipei 8 | none | Table; Completeness | 8 patients, uncertain cohort |
| 35 | demography / race | 1 / 300 | Wei 300 (white) | none | Single, with the note that the category is reported across sites in seven countries | One cohort; ethnicity otherwise unreported |
| 36 | operative_risk / euroscore_ii | 1 / 8 | Taipei 8 (mean 8.2, flagged) | Barcelona median and IQR | Table, flagged; no synthesis | Two centres with values an order of magnitude apart; possible different score or unit |
| 37 | operative_risk / sts_morbidity_mortality | 1 / 300 | Wei 300 median and IQR | none (early WVU cuts mean and SD) | Single, as printed | One cohort |
| 38 | operative_risk / unmapped | 1 / 1 | Qualitative | n/a | Listing | Not a variable |
| 39 | cardiac_status / heart_failure | 0 / 0 | none | Riyadh; early WVU cuts | Table of nested proxies; Completeness | Reported by no independent cohort |
| 40 | cardiac_status / pulmonary_hypertension | 0 / 0 | none | Riyadh; early WVU cuts | As row 39 | As row 39 |
| 41 | comorbidity / liver_disease | 0 / 0 | none | WVU | As row 39; used in the direct comparison | As row 39 |
| 42 | comorbidity / sleep_apnoea | 0 / 0 | none | none (two individual patients in nested reports) | Completeness only | As row 39 |
| 43 | operative_risk / frailty | 0 / 0 | none | early WVU cuts (1 patient each) | Narrative; Completeness | As row 39; frailty is never measured with an instrument |
| 44 | operative_risk / sts_risk_category | 0 / 0 | none | WVU | Table of nested proxy; used in the direct comparison | As row 39 |

Summary of the table: RE synthesis for 2 variables (age, sex) at centre level, conditionally for a third (operated lesion); per-cohort interval tables for 9; single-cohort intervals for 6; tables as printed, listings or narrative for the rest.

### 3.3 Intervals attached to non-pooled values

- Proportion in one cohort: Wilson score interval (primary display) and Clopper-Pearson exact interval (supplement). Both are shown for cohorts under 30 because they differ visibly there.
- Mean in one cohort: t interval from mean, SD and n, only when n is 5 or more and SD is printed.
- Median: no interval is derived from a printed median and IQR (it would need distributional assumptions). The median and IQR are printed as they are.
- These intervals express sampling variability within a consecutive series. They do not express selection or publication uncertainty, and the manuscript must say so.

### 3.4 Implausible or inconsistent source values (rule: report, flag, never correct)

General rule. The printed value is kept in the frozen data. Nothing is altered, imputed or dropped on the biostatistician's authority. Each problem gets a row in `analysis/ravr_selection/config/data_flags.csv` (record_id, problem, rule applied, PI decision, date). Three outcomes are possible: (a) used as printed; (b) used as printed and flagged in every table and figure where it appears; (c) withheld from synthesis (still shown) pending author reply or PI ruling. A consistency check (does n/N reproduce the printed percentage; do categories sum to N) is run automatically on every count in Phase D and its failures are listed.

| Problem | Records | Rule proposed |
|---|---|---|
| Diabetes in the consortium family: 61.3% (Wei 2025, 184 of 300), 77.4% (Badhwar 2024, 164 of 212), 84.5% (Jagadeesan 2025, 147 of 174; TAVI 74.3%), against 20% in the Barcelona and Riyadh site reports | batch5-106, batch4-057, batch4-131, batch4-132, batch2-036, batch5-141 | Outcome (b) for display and (c) for any synthesis or headline. Each value is internally consistent, so this is a source problem (coding or definition), not an extraction error. Diagnostic allowed: differencing of counts between nested cuts and between consortium and site reports, reported only as evidence on the source problem. Diabetes is excluded from any summary statement about the "typical" profile and, in the direct comparison, its standardised difference is shown with a flag and omitted from any summary across variables. PI to authorise a query to the corresponding author. |
| TAVI denominator in Jagadeesan 2025: 431 in abstract and Methods, 459 in the Table 1 header; printed percentages and the STS strata (200 + 154 + 105) fit 459 | `studies.csv` R0542 `n_tavi` = 431; `baseline_long.csv` group_n = 459 | Primary: n = 459 with the printed counts (the only denominator consistent with the table). Sensitivity S11: printed percentages with n = 431. Reported as an unresolved source inconsistency. Note that `studies.csv` and `baseline_long.csv` currently disagree; the extraction owner should record which is authoritative. |
| STS predicted mortality in Wei 2025: 1.5 (0.7 to 2.2) in Table 1, 1.6 in text and abstract | batch5-129 and the Table 1 record | Table value primary (rule 2.3.5); text value in a footnote. |
| Wei 2025 text "moderate or worse aortic regurgitation 44.7%": equals the unicuspid or bicuspid percentage; grade rows give a different total | batch5-130 | Outcome (c): not used; grade rows of Table 1 used. |
| Folliguet 2005 age: SD read from a damaged glyph ("59G20"); range upper limit 81 in Methods, 82 in abstract | batch2-004, batch2-005 | Not analysable until the page is visually checked and the check recorded. Until then Paris age is displayed as "mean 59, SD unverified" and is excluded from the age synthesis (which would then have k=4 and, by the pooling rule, would not be run). |
| Koprivanac 2026 bicuspid: text 4 of 7, table row reads as 5 of 7; BMI SD printed on the following page | batch2-108, batch2-113, batch2-103 | Text value primary, flagged; visual check requested. |
| Kitahara 2025: age and STS score as means without SD; sex and LVEF only for one vignette patient; unit of STS score not printed; relation of the 33 to the 61 robotic AVR not stated | batch5-172, batch5-173 | Displayed; not pooled; `variable_availability.csv` overstates sex and LVEF coverage by 32 patients and this is corrected in the completeness analysis by counting cohort-level reporting separately from vignette reporting. |
| Taipei EuroSCORE II mean 8.2 (SD 4.8) in an elective series, versus Barcelona median 0.9 | batch1-113, batch2-051 | Outcome (b); no synthesis. |
| Jagadeesan 2025 RAVR LVEF median: 0.55 in the unmatched 174 and 0.60 in the matched 144 subset; text versus table bicuspid percentage in matched TAVI (13.8 versus 13.9) | batch4-161, batch4-163 | Used as printed; noted. |
| Tricuspid regurgitation: 25.6% "moderate or greater" in the consortium versus 3.5% "more than 2+" at its main site; vascular disease 20.1% at WVU versus peripheral artery disease 5.3% in the consortium | batch5-118, batch4-179, batch4-149, batch5-107 | Treated as different definitions; never combined. |
| Dossier section 3.1 states previous cardiac surgery "6 cohorts, 53 patients"; `variable_availability.csv` gives 1 cohort, 33 patients | availability row `prior_cardiac_surgery` | The file is used. The coordinator should reconcile the dossier. |
| Second-assessor corrections not yet applied in the files (one `table_unreadable` state; four `n` field corrections in `selection.csv`) | batch2-113 and four selection records | The extraction owner applies them and freezes a new version; the pipeline refuses to run on a file whose hash differs from the frozen manifest. |

---

## 4. Models, heterogeneity, intervals, small-sample behaviour

### 4.1 Proportions (sex in set B; operated lesion if certified)

- **Model.** Binomial-normal random-intercept logistic model: events in centre i are Binomial(n_i, p_i), logit(p_i) = mu + u_i, u_i Normal(0, tau squared). Maximum likelihood with adaptive Gauss-Hermite quadrature (at least 21 nodes; result checked for stability against 41 nodes).
- **Why.** Exact binomial likelihood: no continuity correction, valid for centres of 5 to 15 patients and for 0 or 100% cells, no variance-stabilising back-transformation. The Freeman-Tukey double arcsine is not used (its back-transformation is unstable when sample sizes differ by two orders of magnitude, as here).
- **Reported.** Back-transformed mu with 95% CI from the profile likelihood; tau on the logit scale with profile-likelihood CI; 95% prediction interval for a new centre on the probability scale, mu plus or minus t(k-2) times the square root of (tau squared + SE(mu) squared).
- **Sensitivity model (S7).** Logit transformation with inverse-variance weights, REML tau squared and Hartung-Knapp-Sidik-Jonkman interval, with a 0.5 correction only for cohorts with a zero cell.

### 4.2 Continuous variables (age in set B)

- **Model.** Normal-normal random-effects model on centre means with within-centre variance SD squared / n; REML estimate of tau squared; Hartung-Knapp-Sidik-Jonkman CI with t(k-1), never narrower than the corresponding Wald interval (the wider of the two is reported).
- **Reported.** Mean of centre means with 95% CI; tau in years with Q-profile CI; 95% prediction interval with t(k-2).
- **Assumption checks.** Approximate normality of centre means is not testable with k=5; within-centre SD from n=5 or 7 is itself very imprecise, which makes the weights uncertain. Both points are stated as limitations and addressed by leave-one-out and by an unweighted description (median and range of centre means) reported next to the model.

### 4.3 Heterogeneity

- Primary measures: tau on the analysis scale and the prediction interval. With single-arm data these, not I squared, carry the information.
- I squared and Q are reported for completeness with their intervals and are not interpreted and not used to choose a model: for single-arm proportions and means I squared approaches 100% whenever one cohort is large, whatever the clinical importance of the spread.
- The model is random-effects by design (centres differ in indication, region and technique); no switch to a common-effect model on the basis of a test.

### 4.4 Small-sample behaviour, stated plainly

- With k of 5 to 7, tau squared is poorly estimated; maximum likelihood tends to underestimate it; the prediction interval will be wide and its nominal coverage is not guaranteed. The prediction interval is reported with that sentence attached, and only when k is 5 or more.
- One centre (WVU, n=174) has 65% of set B patients, yet under large heterogeneity the random-effects weights become nearly equal, so that centres of 5 to 8 patients weigh almost as much as WVU. The estimand is therefore the average programme. Both readings (programme-level model; patient-dominant index cohort) are presented side by side and neither is called "the" pooled value.
- A simulation on **synthetic** data (labelled synthetic in file names and contents, fixed seed) with the same k and the same centre sizes documents the coverage of the CI and prediction interval for the two models before they are applied to real data.
- Any pooled result whose conclusion changes when a single centre is removed is labelled fragile in the tables.

### 4.5 What will not be done, and why

| Not done | Reason |
|---|---|
| Random-effects pooling across independent cohorts (set A) for any variable | Fewer than 5 tier 1 cohorts with a usable statistic; 84% of patients in one cohort; the "pooled" value would be either the consortium value or an average of case reports |
| Crude summation of events over all cohorts with a binomial interval as a headline | Ignores clustering and selection of small reports; allowed only as the unlabelled-interval tally S13 |
| Pooling of medians, or conversion of medians to means for STS score, LVEF, gradient, BMI | Skewed or bounded variables; conversion assumptions not defensible; index cohort chose medians |
| Imputation of missing SD, missing denominators or unreported variables | No prespecified basis; would manufacture precision |
| Reconstruction of individual patient data from aggregates, or simulation of pseudo-patients | Individual data do not exist; PI instruction |
| One-stage model combining published individual values with aggregates | 11 tier 2 patients cannot inform a model and are a novelty-selected sample |
| Funnel plots, Egger test, trim and fill | Not meaningful for single-arm baseline data; k below 10 |
| Bayesian hierarchical model with informative priors on tau | Result would be driven by the prior with k of 5 to 7; not proportionate. A weakly informative Bayesian sensitivity analysis is deliberately not proposed |
| Machine learning, clustering of cohorts, composite "selection scores" | No data to support them; PI instruction |
| Tests of difference between sets, eras or techniques | No valid sampling model; multiplicity; see section 7 |
| Synthesis of postoperative outcomes | Outside the PI's questions and this plan |

---

## 5. Direct comparisons

### 5.1 RAVR versus TAVI (Jagadeesan 2025, one study) (prespecified)

- **Data.** Printed aggregates, unmatched (RAVR 174, TAVI 459 by the table) and matched (144 versus 144): 15 characteristics and the three-level STS risk category.
- **Standardised difference.** Binary: (p1 - p2) / sqrt((p1(1 - p1) + p2(1 - p2)) / 2). Continuous with mean and SD (age): (m1 - m2) / sqrt((s1 squared + s2 squared) / 2). Three-level STS risk category: the multinomial standardised difference of Yang and Dalton (Mahalanobis form). Sign convention: positive means higher in RAVR.
- **Median and IQR variable (LVEF).** No standardised difference. Medians and IQR printed side by side.
- **Uncertainty.** 95% CI of each standardised difference by large-sample (delta method) variance, validated on synthetic data against a parametric bootstrap with fixed seed. Alongside: absolute difference in proportions with Newcombe hybrid score interval, and difference in mean age with Welch interval.
- **Presentation.** One table and one dot plot of all 16 characteristics, ordered by domain and not by size of difference, unmatched and matched. The conventional 0.10 mark is drawn as a reading aid, not as a test. The authors' P values (`comparison.csv`) are tabulated for transparency and not reused. No correction for multiplicity is applied because no hypothesis is tested; all 16 are reported.
- **Matched data.** The matched standardised differences describe how similar the authors' matched subsets are; intervals ignore the pairing (pair-level data are not available) and are labelled approximate. The count 144 of 174 RAVR patients retained is reported as a description of overlap between the two treated populations at that centre.
- **Cross-check.** The paper's own standardised-difference figure (Figure 3, not yet read) is compared with the computed values once the figure has been visually verified.
- **Mandatory wording constraints for the writer.** One centre; the TAVI group was treated from 2017 to 2020 and the RAVR group from 2020 to 2023, so differences mix selection with secular change in TAVI indications; patients sent to conventional SAVR or not treated are absent; the RAVR group is part of the consortium cohort and is not independent corroboration of it; diabetes is flagged; the denominator inconsistency (431 or 459) is unresolved. "Associated with receiving RAVR rather than TAVI at one centre", never "predictor of" or "determinant of" selection.
- **Not done.** Odds ratios for "selection" from the 2 by 2 margins are not reported: the two groups are sampled by treatment in different periods, so an odds ratio would invite a selection-probability reading that the design cannot support, and it adds no information to the standardised and absolute differences.

### 5.2 RAVR versus conventional SAVR

- **No eligible study gives baseline characteristics of a conventional SAVR group next to a RAVR group.** Nothing can be estimated, and the manuscript should state this as a finding.
- Wei LY 2025 (Taipei): 8 robotic versus 59 non-robotic endoscopic combined aortic and mitral operations. The protocol admits non-robotic minimally invasive surgery as a comparator, but the cohort is double-valve surgery, has 8 robotic patients and uncertain independence. Plan: one descriptive side-by-side table as printed; no standardised differences, no intervals, no inference (with n=8 a standardised difference is noise). Labelled exploratory.
- Wei 2022 (WVU): the 101 non-robotic SAVR patients are described only by reason for not having RAVR. Used in sections 6.2 and 6.3, not as a baseline comparison.
- Ruiz 2026 (55 "robot-assisted", 62 sternotomy, 58 mini-thoracotomy, 61 TAVI; only age, sex, BMI, EuroSCORE II and STS score extracted): eligibility unclear. Excluded from all primary analyses. If the PI rules it eligible, it enters as S3 with the same methods as 5.1 and with its internal inconsistencies listed.

### 5.3 External reference populations (trial data held in `<project folder>/extraction/output/`)

**What is held.** Ten randomised trials of TAVI versus conventional SAVR (PARTNER 1A, PARTNER 2A, PARTNER 3, CoreValve High Risk, SURTAVI, Evolut Low Risk, NOTION, NOTION-2, DEDICATE, UK TAVI) with baseline rows. No registry data are held, contrary to the wording of the dossier. In `extraction_long.csv` all 6430 records have `human_visual_verification = not_verified` and 5501 carry `validation = WARNING`.

**Position.** Benchmarking against these populations is not a comparison in the sense of protocol question 2 ("direct comparisons only") and must not be presented as one. It can serve question 4 as a **descriptive contextual display**, and only under all of the following safeguards. Without them it should be omitted. It requires a protocol amendment approved by the PI before Phase D.

1. **Prespecification before any side-by-side view.** Reference populations fixed in the amendment: primary reference, the surgical arms of the low-risk trials (PARTNER 3, Evolut Low Risk, NOTION-2, DEDICATE), chosen because the consortium's printed surgical risk is low; secondary, the surgical arms of intermediate-risk and all-risk trials; TAVI arms shown only as a second panel. The list is closed; no reference is added or removed after results are seen.
2. **Closed variable list with matching definitions.** Candidates: age, sex, BMI, STS predicted mortality, NYHA class III or IV, atrial fibrillation, previous pacemaker, coronary disease. A variable is displayed only if the clinical members certify equivalent definitions. Excluded in advance: diabetes (source problem), bicuspid valve (most trials excluded bicuspid anatomy, so the contrast would be an artefact of trial eligibility), LVEF (medians versus means), renal and vascular disease (definitions).
3. **Display only.** Each population on its own row with its own statistic as printed (median and IQR for RAVR next to mean and SD for trials, not converted). No pooled reference value, no difference, no standardised difference, no CI of a difference, no P value, no test.
4. **Labelling.** Every panel states that trial participants were selected by trial eligibility criteria and anatomical screening, were enrolled in other years and countries, and are not the population of all SAVR or TAVI patients; that the display cannot separate selection for RAVR from differences in era, geography, referral and definitions; and that it supports no statement about relative outcomes.
5. **Verification.** Only rows whose page has a recorded visual verification are used (working rule of this role). At present none qualifies.
6. **Placement.** Supplement, labelled "descriptive context, not a comparison, added by protocol amendment".

**Better reference, not available.** National surgical registries of isolated SAVR would be the appropriate reference for "all patients undergoing SAVR". They are not held, were not part of the search, and adding them needs a prespecified, documented search. PI decision (section 10.2).

---

## 6. Quantifying selection and generalisability

Which items are estimands with uncertainty and which are descriptive counts is stated for each.

### 6.1 Concentration of the evidence (descriptive counts; no confidence intervals)

- The census is an enumeration of the located literature, not a sample from a population of reports, so sampling intervals have no meaning. Uncertainty is expressed as **bounds under stated scenarios**.
- Counts and shares of non-duplicated patients by: consortium versus non-consortium; centre (the consortium split by its printed site contributions); country; period of surgery (before 2020 versus 2020 onward; cohorts with no stated period shown separately); cohort size tier; technique family (lateral mini-thoracotomy as in the consortium; totally endoscopic; transcervical; early-generation systems), as classified by the surgical members.
- Indices: share of the largest unit, share of the three largest units, and the Herfindahl-Hirschman index of centre shares, each given as a descriptive index with the scenario range.
- Scenarios: core count (356); plus the 5 unidentifiable additional patients of Barcelona and Riyadh; plus Taipei 8; Chicago as 61 instead of 33; plus Ruiz 55 if admitted; plus the full texts not retrieved (58 reports; 16 judged likely eligible from abstracts, nearly all single cases) using patient numbers printed in abstracts where available and stating how many have none.
- Stated limit: the scenarios bound what is published and located. They say nothing about unpublished RAVR activity.

### 6.2 Selection denominator

- **Estimand with uncertainty (one centre, one period).** WVU, January 2020 to February 2021: RAVR patients (50) as a proportion of all surgical AVR (50 plus 101 non-robotic SAVR), with a Wilson interval and Clopper-Pearson interval.
- **Mismatch with the PI's wording.** The PI asked for RAVR as a share of all **isolated** AVR. The 101 non-robotic SAVR patients include concomitant procedures (43), root operations (12) and other non-isolated or non-elective cases; the report does not give the number of isolated AVR. The share among isolated AVR is therefore **not estimable** from the publication. What is estimable is the share among all surgical AVR, which is a different quantity. TAVI patients of the same period are not in the denominator either, so nothing can be said about the share of all aortic valve interventions.
- **Descriptive counts.** Distribution of the printed reasons for non-robotic surgery among the 101 (six categories, summing to 101). The categories are as printed and may not be mutually exclusive in the clinical sense.
- **Other denominators found, none usable as a selection denominator.** Chicago 33 rapid-deployment cases and a statement of 61 robotic AVR (relation not stated); WVU 19 root enlargements among 170; Taipei "patients excluded were managed by sternotomy, number not reported"; Balkhy 2022, 1103 robotic cardiac cases with no AVR count. These are tabulated as "denominator information reported", yes or no, per programme: this table (how many programmes report any screened or assessed-but-not-operated number) is itself a descriptive result.
- No pooling: one programme.

### 6.3 Synthesis of selection criteria (descriptive counts)

- **Unit.** The programme (centre or consortium), not the publication. Statements from several publications of one programme are merged; a criterion counts once per programme. Programmes of unclear eligibility are shown separately.
- **Coding.** Each of the 190 records in `selection.csv` is assigned by two clinical members independently to a closed codebook fixed before coding (`config/selection_codebook.csv`): previous cardiac surgery; previous right thoracotomy or pleural adhesions; previous TAVI; need for coronary revascularisation; other concomitant procedure; reduced LVEF (with the printed threshold); peripheral vascular disease or cannulation limits; emergency or urgent status; active endocarditis; ascending aortic dilatation (threshold); aortic or root calcification; valve calcification; small annulus (threshold); chest-wall or thoracic deformity or chest dimensions; lung disease or intolerance of single-lung ventilation or apnoea; body habitus; age limit; learning-curve restriction to isolated or simple cases; other. Agreement is reported (raw agreement and kappa).
- **Strength of statement** recorded separately: formal criterion in Methods; stated in limitations or discussion; "ideal candidate" opinion; general contraindication statement.
- **Output.** A programme by criterion matrix and, for each criterion, the number of programmes stating it over (i) programmes with any explicit selection statement and (ii) all programmes. Counts and simple fractions only; no intervals (the programmes are not a sample and number about ten); no weighting by patients, except one line stating how many of the 356 patients come from programmes with at least one formal exclusion criterion, and how many from reports with none stated.
- **Stated limit.** "No exclusion criteria stated" (the consortium report) is absence of reporting, not absence of selection; the nested WVU and Barcelona reports show criteria that the consortium report does not print. The table reports both levels.
- Preoperative screening (CT angiography, heart-team assessment) and conversions are tabulated the same way. Conversion counts are not pooled.

### 6.4 Reporting completeness per variable (descriptive counts)

- For each of the variables of section 3.2 and for a prespecified list of **selection-relevant variables expected a priori** (to be fixed by the clinical members before Phase D; proposed: annulus size, root and ascending aortic dimensions, valve and aortic calcification, chest-wall anatomy, femoral or iliac access, lung function, frailty, previous cardiac surgery, urgency, LVEF, coronary disease, renal function): number of publications, of independent cohorts, of tier 1 cohorts, and of patients in cohorts that report it (a) at all, (b) at cohort level in a usable statistic, (c) with a definition.
- Level (b) is computed by the pipeline from `baseline_long.csv` (cohort label and statistic), not taken from `variable_availability.csv`, because the file counts a cohort as reporting when only a vignette patient is described (section 3.4, Kitahara).
- Displayed as a heat map (variable by cohort) and a table. Counts and percentages; no intervals; no completeness "score" combining variables.

---

## 7. Meta-regression, subgroups, hierarchical models

| Analysis asked | Data support | Decision |
|---|---|---|
| Meta-regression on clinical characteristics | No outcome is synthesised in this review; a regression of one baseline characteristic on another across cohorts would be ecological and has at most 7 centres | **Not done** |
| Meta-regression on period | Set A: all cohorts with 5 or more patients except Paris (2004) were operated from about 2019 onward; pre-2020 experience is 5 + 4 + 2 + 1 patients. Set B: 7 centres, 6 in the same era | **Not done.** Period is a column of the descriptive tables and a stratum of the concentration counts |
| Meta-regression on centre | Centre is the unit; no within-centre replication | **Not applicable** |
| Meta-regression on technique | Lateral mini-thoracotomy: consortium sites; totally endoscopic: Chicago (33); transcervical: Cleveland (7); early systems: Paris (5), Chongqing (4). Technique is completely aliased with centre and nearly with era | **Not done.** Technique is a descriptive stratum |
| Any meta-regression at all | Usual minimum of about 10 units per covariate; available: 5 to 7 centres for two variables | **Not done; the data do not support any** |
| Prespecified subgroups | Listed in section 10.1 | **Descriptive strata only**: tables repeated by stratum, no pooled subgroup estimates, no test of subgroup difference, no interaction |
| Hierarchical model (patients within centres within consortium) | One consortium; no patient-level data; no site-level data inside the consortium report | **Not identifiable. Not done** |
| Multivariable model of selection | No joint distributions; one comparative study | **Not identifiable. Not done** |
| Three-level model for multiple reports of one family | Nested reports are cumulative cuts of the same patients, not exchangeable replicates | **Not done**; handled by the representation rule (2.3) |
| Within-family time trend (Badhwar 2021, Wei 2022, Badhwar 2024, Wei 2025 as cumulative cuts of 20, 50, 212, 300) | Four overlapping cuts of one programme | **Descriptive table only**, labelled exploratory: values as printed by cut. No trend test, no differencing as an estimate (2.4). It addresses the authors' own statement of an "initial bias of case selection" |

---

## 8. Sensitivity analyses, quality appraisal, certainty

### 8.1 Sensitivity analyses (all prespecified; all reported)

| ID | What is changed | Applies to | Purpose |
|---|---|---|---|
| S1 | Taipei cohort counted as independent (11 cohorts, 364) or not (10, 356) | Census, concentration, set A tables | Overlap of uncertain cohorts |
| S2 | Add the 5 unidentifiable Barcelona and Riyadh patients; Chicago as 61 instead of 33 | Census, concentration | Bounds on the non-duplicated count |
| S3 | Add Ruiz 2026 (only if ruled eligible by the PI) | Census, concentration, age display, direct comparison | Unclear eligibility |
| S4 | WVU represented by Wei 2022 (n=50) instead of Jagadeesan 2025 (n=174) | Set B syntheses | Choice of representing report |
| S5 | Set A (consortium as one unit) and set B (centres) presented side by side | Age, sex, lesion, NYHA, bicuspid, hypertension | Multicentre aggregate versus sites |
| S6 | Leave one centre out, in turn; and exclusion of WVU | Set B syntheses | Influence; fragility label |
| S7 | Alternative model (logit inverse-variance REML with Hartung-Knapp for proportions; DerSimonian-Laird with Wald interval for means) | Set B syntheses | Model dependence |
| S8 | Barcelona age converted from median and IQR and added | Age synthesis | Handling of medians |
| S9 | Restrict to series stating consecutive enrolment; restrict to series meeting the appraisal criteria of 8.2 fixed in advance | Set A and set B tables and syntheses | Reporting quality and risk of bias |
| S10 | Strict versus broad definition groups (lesion; renal; vascular; coronary) | Per-cohort tables | Definitions |
| S11 | TAVI n = 431 with printed percentages instead of 459 | Direct comparison | Source inconsistency |
| S12 | Scenarios for full texts not retrieved | Census, concentration | Incomplete retrieval |
| S13 | Tally over all published patients including tier 2, without interval | Sex, lesion | Shows the weight of small reports |
| S14 | Exclude cohorts with concomitant valve surgery as the indication (Taipei) and the 2004 to 2010 experience (Paris, Balkhy 2018) | Tables and set B syntheses | Clinical and era homogeneity |

If S6, S4 or S9 leaves fewer than 5 centres, the reduced synthesis is not run and the table says "not estimable (k below 5)"; that outcome is itself reported as evidence of fragility.

### 8.2 Risk of bias and reporting quality

- **Instrument proposed.** JBI Critical Appraisal Checklist for Case Series (10 items) for series of 5 or more patients, and the JBI Checklist for Case Reports for single cases and reports of fewer than 5. Reason: the JBI case-series items address exactly what matters for a descriptive question (clear inclusion criteria, consecutive and complete inclusion, clear reporting of demographics and clinical information, of site and period). Tools built for intervention effects (ROBINS-I, Newcastle-Ottawa for cohorts) or for causal inference in case reports (Murad 2018 causality domains) do not fit a review of baseline characteristics. For Jagadeesan 2025 the comparison is appraised with the JBI case-series tool for each arm plus the review-specific items below; ROBINS-I is not applied because no intervention effect is estimated.
- **Review-specific reporting items** (yes, no, unclear; fixed before appraisal): consecutive enrolment stated; inclusion criteria stated; exclusion criteria stated; number of patients assessed and not operated robotically reported; period stated; overlap with other reports declared by the authors; baseline variables defined; missing data reported (note: `missing_reported` is "not reported" for all 579 baseline records); conflicts of interest and industry or proctor relationships declared.
- **Who judges.** Two reviewers other than the biostatistician. The biostatistician uses the judgements as specified and does not assign them.
- **Use in the analysis.** No quality score and no quality weighting. Item-level table; S9 restricts to series with consecutive enrolment stated and inclusion criteria stated.
- **Reporting bias across studies.** Not testable statistically. Addressed by the retrieval scenarios (S12), by the list of databases not searched (Embase, CENTRAL, Scopus, Web of Science) and by the count of trial registrations.

### 8.3 Certainty statement

- GRADE is built for intervention effects and, with adaptation, for prognosis and baseline risk. A formal GRADE table would suggest more than these data support. Proposal: a structured **certainty statement per principal finding** using the adapted domains (risk of bias and reporting quality; inconsistency between centres; imprecision; indirectness, meaning distance between the published population and the population the question is about; reporting and publication bias), written by the methodological members with statistical inputs from this plan: number of independent cohorts and patients, share from the largest unit, prediction interval where estimated, fragility labels.
- Expected inputs, stated in advance so that they are not softened later: almost every quantitative finding rests on one consortium cohort; indirectness is serious for any statement about patients "who might benefit"; imprecision is serious outside the consortium. The ratings themselves are not the biostatistician's to assign.
- Reporting guideline: PRISMA 2020, with the SWiM items for the parts synthesised without meta-analysis.

---

## 9. Reproducibility

### 9.1 Pipeline (Python only; no manual step)

- Inputs: the frozen CSV files of `projects/ravr_selection/extraction/output/` and `census/`, read-only, identified by SHA-256 in `analysis/ravr_selection/config/input_manifest.json`. The pipeline stops if a hash differs. The freeze is declared by the PI after the second-assessor corrections are applied.
- All analysis choices (sets, representing reports, tiers, definition groups, flags, thresholds) live in versioned configuration files written before Phase D, not in code branches.
- One command regenerates every table and figure:
  `<project path> -m ravr_selection.run_all --config analysis/ravr_selection/config/sap_v0.1.yaml`
- Outputs are versioned and never overwritten (`analysis/ravr_selection/output/<run_id>/`, `figures/ravr_selection/<run_id>/`). Each run appends a row to an analysis log with the columns of `analysis/analysis_log_template.csv` (input hashes, package versions, SAP version, prespecified or exploratory, deviation, PI approval).
- Seeds: fixed (20261121) for the synthetic-data simulations and the bootstrap validation; the real-data estimates are deterministic.
- Every reported number is written by the pipeline to a machine-readable results file from which the manuscript tables are generated; no number is typed by hand.

### 9.2 Packages

| Package | Version to pin | Status | Purpose |
|---|---|---|---|
| Python | 3.11.18 | installed (verified this session) | interpreter |
| numpy | 2.4.6 | installed (verified this session) | arrays, Gauss-Hermite nodes |
| PyYAML | 6.0.4 | installed | configuration |
| tabulate | 0.10.0 | installed | table output |
| scipy | 1.17.1 | **not installed**; latest on the package index when queried on 2026-11-21 | optimisation, distributions (t, chi-square, binomial), profile likelihood |
| matplotlib | 3.11.2 | **not installed**; latest on the index on 2026-11-21 | figures |
| pytest | 9.2.0 | **not installed**; latest on the index on 2026-11-21 | validation tests |

- Nothing was installed for this plan. Installation of scipy, matplotlib and pytest into the MANITOBA1 environment needs approval; compatibility of the pinned versions with numpy 2.4.6 is confirmed at installation and the resolved set (with transitive dependencies) is written to a project lock file, not to the shared `requirements-lock.txt` without the coordinator's agreement.
- Deliberately not used: pandas (the standard `csv` module suffices for files of this size), statsmodels, and any meta-analysis package. The routines needed are few (two random-effects models, score and exact intervals, standardised differences) and are written in the repository and validated, which keeps the dependency list short and the code inspectable.

### 9.3 Validation of the routines before any real data are analysed

1. **Closed-form checks.** Wilson, Clopper-Pearson and Newcombe intervals and t intervals against hand-computed cases and against `scipy.stats`.
2. **Published reference results.** REML and DerSimonian-Laird estimates, Hartung-Knapp intervals, Q-profile intervals for tau squared and prediction intervals against results printed in the methodological literature for public teaching datasets (for example the BCG vaccine trials dataset analysed in Viechtbauer 2010, Journal of Statistical Software, and in the Cochrane Handbook worked examples); the binomial-normal model against a published worked example of the exact-likelihood approach (Stijnen, Hamza and Ozdemir 2010, Statistics in Medicine). Reference values are transcribed from the sources at the time the tests are written, with page citation, and stored in `tests/reference/`. No reference value is quoted in this plan because none was looked up in this session.
3. **Synthetic-data recovery and coverage.** Simulated cohorts with known mu and tau and the real configuration of sizes (labelled synthetic), checking bias and interval coverage; quadrature stability.
4. **Independent replication (PI decision).** An independent run of the two syntheses in R (metafor) outside the Python pipeline by another role would be the strongest check. It needs an R installation outside the MANITOBA1 environment, which this role may not create or modify.
5. Tests run in continuous integration; a failing test blocks the pipeline.

### 9.4 Repository layout (GitHub, archived on Zenodo at submission)

```
ravr-selection/
  README.md            how to reproduce; what is and is not included
  LICENSE              code licence (PI decision); data licence separate
  CITATION.cff
  environment.yml, requirements-lock.txt
  protocol/            protocol and amendments, SAP versions, deviations log
  data/frozen/         studies.csv, baseline_long.csv, selection.csv,
                       comparison.csv, variable_availability.csv,
                       cohort_families.csv, census and PRISMA counts,
                       input_manifest.json (SHA-256), data dictionary
  config/              sap yaml, definitions.csv, selection_codebook.csv,
                       data_flags.csv, reference_populations.csv
  src/ravr_selection/  io, checks, intervals, meta (two models), smd,
                       concentration, completeness, selection, figures, run_all
  tests/               unit tests, reference/, synthetic/ (labelled synthetic)
  output/              tables and results files per run_id
  figures/             per run_id
  search/              search strings, dates, counts, screening decisions
```

A tagged release is deposited on Zenodo with a DOI; the manuscript cites the tag and the DOI. The DOI is created at deposit and none is stated here.

### 9.5 What cannot be redistributed

- Publisher PDFs, supplementary files and any page images (`fulltext/`, reader databases, SQLite full-text index).
- Extracted full text beyond short quotations. The `quote` columns hold verbatim sentences from copyrighted articles: short quotations for verification are normally acceptable, but the PI should decide whether the public files keep them or keep only page references, and whether bulk verbatim table rows are trimmed.
- Abstract text obtained from bibliographic databases, where their terms restrict redistribution (identifiers and links are kept).
- Local paths, logs and anything identifying the user or the workstation.
- The external trial extraction (`<project folder>/extraction/output/`) belongs to another project and is unverified; it is not redistributed with this repository unless the benchmarking of 5.3 is approved, and then only the verified rows used.

---

## 10. Analysable subgroups and comparisons; decisions for the PI

### 10.1 Analysable subgroups and comparisons

Counts are of cohorts and patients available, not results. "Tier 1" means series of 5 or more patients.

| Subgroup or comparison | Units available | Patients | What is possible | Status |
|---|---|---|---|---|
| All independent cohorts (set A core) | 10 cohorts, 4 tier 1 | 356 (345 in tier 1) | Per-cohort tables, listings, census | Prespecified, descriptive |
| Set A plus Taipei | 11 cohorts, 5 tier 1 | 364 | As above (S1) | Prespecified sensitivity |
| Consortium aggregate alone | 1 | 300 | Single-cohort estimates with intervals for all printed variables | Prespecified |
| Non-consortium independent cohorts | 9 (3 tier 1) | 56 (45 in tier 1) | Per-cohort tables; no pooling | Prespecified, descriptive |
| Centres (set B), any variable | 7 tier 1 centres | 267 | Tables by centre | Prespecified, secondary |
| Centres, age with mean and SD | 5 | 209 | Random-effects synthesis | Prespecified, secondary; fragile by construction |
| Centres, sex | 6 | 234 | Random-effects synthesis | Prespecified, secondary; fragile by construction |
| Centres, operated lesion (regurgitation) | 5 without WVU (85 patients); 6 with the WVU early proxy (135) | 85 or 135 | Synthesis only if definition certified | Prespecified, conditional |
| Centres, NYHA III or IV | 4 | 222 | Per-centre intervals; no pooling | Prespecified, descriptive |
| Centres, bicuspid valve | 3 | 206 | Per-centre intervals; no pooling | Prespecified, descriptive |
| Centres, hypertension; diabetes | 3 each | 214 each | Per-centre table (diabetes flagged) | Prespecified, descriptive |
| Consortium-technique centres versus others | consortium sites versus Chicago, Cleveland, Paris, Chongqing | 300 versus 49 in set A terms | Descriptive strata; no test | Prespecified, descriptive |
| Era: surgery before 2020 versus 2020 onward | before 2020: Paris 5, Chongqing 4, Nagaoka 2, Balkhy 1 | 12 versus the rest (Chicago straddles 2019; undated cases shown apart) | Descriptive strata; no test | Prespecified, descriptive |
| Region (North America, Europe, Asia and Middle East, other) | by consortium site counts and single centres | from printed site counts | Concentration counts only (no baseline by region inside the consortium) | Prespecified, descriptive |
| Cohort size tier | tier 1: 4 cohorts; tier 2: 6 | 345 versus 11 | Listing versus tables | Prespecified |
| Stenosis versus regurgitation patients | none (no cohort reports baseline by lesion) | 0 | Not analysable | Not answerable |
| Bicuspid versus tricuspid patients | none | 0 | Not analysable | Not answerable |
| Isolated versus concomitant RAVR | none with baseline by group | 0 | Not analysable | Not answerable |
| RAVR versus TAVI, unmatched | 1 study, 1 centre | 174 versus 459 (431 by text) | Standardised and absolute differences, 16 characteristics | Prespecified |
| RAVR versus TAVI, matched | same study | 144 versus 144 | Description of matched subsets | Prespecified, descriptive |
| RAVR versus non-robotic endoscopic double-valve surgery | 1 study (Taipei) | 8 versus 59 | Side-by-side table as printed | Exploratory |
| RAVR versus conventional SAVR, baseline | 0 eligible studies | 0 | Nothing | Not answerable |
| RAVR versus sternotomy, mini-thoracotomy, TAVI (Ruiz 2026) | 1 study, eligibility unclear | 55 versus 62, 58, 61 | Only if ruled eligible (S3) | Pending PI |
| Selection denominator | 1 centre, 1 period | 50 of 151 surgical AVR | One proportion with interval; reasons for the 101 | Prespecified |
| Exclusion-criteria matrix | programmes with any explicit selection statement (to be counted after coding; about ten programmes) | n/a | Frequencies across programmes | Prespecified, descriptive |
| Within-consortium cumulative cuts | 4 reports (20, 50, 212, 300) | overlapping | Table by cut as printed | Exploratory |
| External reference populations | 10 trials held, 0 verified rows | n/a | Contextual display under the safeguards of 5.3 | Not in protocol; pending PI |

### 10.2 Decisions that only the PI can take

1. Approve the protocol (still v0.1, unregistered) and this SAP before Phase D, and decide on registration. Analyses run before approval cannot be called prespecified.
2. Declare the data freeze after the second-assessor corrections are applied, and rule which TAVI denominator `studies.csv` should carry (431 or 459).
3. Accept or change the structure: set A primary and descriptive, set B secondary with random-effects synthesis for age and sex only; the pooling threshold of 5 tier 1 cohorts; the tier threshold of 5 patients.
4. Taipei cohort (Wei LY 2025): independent or not; and whether combined aortic and mitral surgery belongs in the description of RAVR patients at all.
5. Ruiz 2026: eligible, ineligible, or author query. Likewise AlJamal 2025, Balkhy 2022, Raikar 2025.
6. Chicago: count 33 or 61; author query on the relation between the two.
7. Diabetes values of the consortium family: authorise an author query; confirm that they are displayed with a flag and withheld from synthesis and from summary statements.
8. Authorise visual verification of the pages behind the flagged records (Folliguet age SD, Koprivanac bicuspid and BMI SD, Jagadeesan Table 1 header and Figure 3), without which those values are not analysable.
9. Definition certification by the clinical members, before Phase D: operated lesion (enables or blocks the conditional synthesis); NYHA; renal, vascular, cerebrovascular and coronary definition groups; the a priori list of selection-relevant variables for the completeness analysis; the technique classification.
10. External benchmarking (5.3): approve a protocol amendment with the closed lists and safeguards, or drop it. If kept, authorise verification of the trial rows used. Decide whether a registry reference is worth a new prespecified search.
11. Wording of the selection denominator: accept "share of all surgical AVR at one centre" in place of "share of isolated AVR", which is not estimable.
12. Risk-of-bias instrument (JBI checklists plus review-specific items) and the form of the certainty statement (structured statement rather than a GRADE table).
13. Whether to attempt retrieval of the 58 full texts not obtained before Phase D (16 judged likely eligible), since the census and concentration results depend on it, and whether access to Embase can be arranged.
14. Approve installation of scipy 1.17.1, matplotlib 3.11.2 and pytest 9.2.0 in the MANITOBA1 environment; decide on an independent R replication.
15. Public release: code and data licences; whether verbatim quotations stay in the public data files.
16. Title and framing. The phrase "Quantitative Evidence Synthesis" promises more than two centre-level syntheses of age and sex. The statistical content supports "systematic review with structured quantitative description". This is a scientific framing decision and is the PI's.

---

## 11. Multiplicity and interpretation

- No hypothesis test is planned anywhere in this review. Intervals are descriptive.
- Primary content: census and concentration (6.1), index-cohort description and per-cohort tables (3), selection-criteria matrix (6.3), reporting completeness (6.4), the single direct comparison (5.1). Secondary: set B syntheses. Exploratory: items so labelled.
- Every analysis in this plan is reported whatever its result; analyses not run because a rule was not met are reported as not estimable, with the rule.
- Language: "reported", "printed", "associated with", "differs from". Not "predicts", "determines", "explains", "effect of".

## 12. Deviations

Any departure from this plan is recorded in the analysis log (date, reason, PI approval) and in the manuscript. Analyses added after results are seen are labelled exploratory.

## 13. Not done in preparing this plan

- No analysis, pooled estimate, interval or standardised difference was computed.
- The original PDFs were not opened; the plan relies on the extraction files and the dossier.
- `selection.csv` records were read but not coded.
- The external trial extraction was inspected only for its list of studies, variables and verification status.
- Reference values for validating the routines were not looked up.
- No package was installed and no script was written.
