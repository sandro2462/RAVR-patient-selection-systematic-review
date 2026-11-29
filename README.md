# RAVR-patient-selection-systematic-review

Data, code, supplementary tables, figures and checklists supporting the systematic review "Favourable outcomes of robotic aortic valve replacement: surgical technique or patient selection? A systematic review" (prepared for submission to the European Heart Journal; repository version 1.0.0, 29 November 2026). Project name: MANITOBA1.

Objective: to assess whether the favourable outcomes reported after robotic aortic valve replacement can be attributed to the technique or whether the selection of the patients explains them. The analyses are exploratory; no causal interpretation is made.

Authors of the deposit: Aleksander Dokollari, Tarek Kandeel, Nitin Ghorpade (senior author). Corresponding author: Aleksander Dokollari.

Chronology and registration: the research question, eligibility criteria and variables to extract were defined at the outset of the project in August 2026 and formalized in the written protocol (version 0.1, 21 November 2026); the review was registered in PROSPERO (CRD420261583917) after data extraction and initial quantitative synthesis. The protocol, the statistical analysis plan, the retrospective protocol statement and the dated chronology are in `protocol/`; a dated clarification is in `documentation/CHRONOLOGY_CLARIFICATION_2026-11-29.md`.

## What the review found, in numbers that this package reproduces
- 43 publications reported 1066 patients, corresponding to 367 to 425 unique patients (PRISMA 2020: 3326 records, 2049 duplicates, 1277 screened).
- Operative mortality in 245 patients with a predicted risk: 2 deaths against 4.4 expected from the STS predicted risk of mortality (observed to expected ratio 0.46, 95% CI 0.06 to 1.66; Poisson limits). Surgical arms of seven randomized trials: 0.59 (0.49 to 0.71); transcatheter arms: 0.47 (0.38 to 0.58).
- Patients required to show a halving of operative mortality: 2722; a 30% reduction: 8173 (one-sided alpha 0.025, power 0.80, expected mortality 1.0%).

## Contents
| Folder or file | Content |
|---|---|
| `protocol/` | Protocol and statistical analysis plan (version 0.1, 21 November 2026), the retrospective protocol statement (24 November 2026) and `AMENDMENT_HISTORY.md`, the dated chronology of the plan, the amendments and the deviations. The protocol was not registered before the searches. |
| `search/` | Search log and strategies for each database, title and abstract decisions, reports awaiting full text, families of overlapping cohorts, reference checking, citation tracking. |
| `extraction/` | Values extracted from the reports, with page and a short quotation for checking. |
| `reference_populations/` | Arms of the randomized trials used as the reference. |
| `code/` | `reproducibility/` (runs with this deposit only, `run_all.sh`), `needs_private_inputs/` and `figures/`; see `code/README.md`. |
| `results/` | Outputs of the programs. |
| `supplementary_tables/` | Every table of the Supplement as CSV, with `INDEX.csv`. Table S12b is the appraisal of all 26 case reports (208 items, checked against the workbook in `risk_of_bias/`). |
| `figures/` | Figures 1 to 3, the graphical abstract and Supplementary Figures S1 to S3: the seven approved publication PDF files (SHA-256 in `figures/APPROVED_FIGURES_sha256.txt`), with SVG, 600 ppi PNG and TIFF files and the CSV with the values plotted. |
| `checklists/` | PRISMA 2020 and MOOSE checklists, prepared on 29 November 2026 from the final manuscript and Supplementary Material, with section and page references. |
| `risk_of_bias/` | Item-level appraisal of the 26 case reports (Table S12b, as produced with the language model and checked against the full texts), completeness table, retrieval status of three reports, anonymised item-level answers of the two reviewers for the case series and the two comparative reports, and the check of Supplementary Table S11 against those answers. |
| `documentation/` | Mapping of the folder layout, note on the historical protocol documents, record of the final reproducibility run, and the note identifying record R0580 (`Ruiz 2026` in the project files) as Navarro Ruiz C, Martínez García E, Int J Res Med Sci 2026;8(1):66-72. |
| `DATA_DICTIONARY.md` | Columns and codes of every data file. |
| `DATA_LICENSE.md` | Licence of the data files and the exceptions. |
| `CHECKSUMS.sha256` | SHA-256 of every other file: `sha256sum -c CHECKSUMS.sha256`. |

## How the data were produced
As reported in the final manuscript and Supplementary Material (Methods, Acknowledgements; Supplementary Methods 3 to 5): the literature search, title and abstract screening and full-text eligibility assessment were performed by two investigators (A.D. and T.K.), with automated screening assistance; data extraction was performed by S.G. with a structured Python-based workflow and language-model assistance, each value stored with its page and a verbatim quotation; Cecilia Tetta and Monique de Jong (CARIM, Maastricht University) checked the extracted values against the original reports, and their corrections were incorporated into the final dataset; they contributed to the critical appraisal of the 15 case series (JBI) and the two comparative reports (ROBINS-I), and to the case-report appraisal; discrepancies between the two assessments were examined against the publications with language-model assistance, keeping the more conservative judgement. AI-assisted tools (Claude, Anthropic) supported screening, extraction and verification, critical appraisal, analytical code, figures and drafting, under the supervision of the investigators.

What the files of this repository document of that work: the automated screening runs (`search/screening/`), the extracted values with page and quotation (`extraction/`), the anonymised item-level answers of the two reviewers for the case series and the comparative reports and the adjudication against those answers (`risk_of_bias/`), and the item-level case-report appraisal of Table S12b as produced with the language model. The repository holds no case-report answers from the two reviewers in file form; their contribution to the case-report appraisal is as stated in the Supplement.

## Software and reproduction of the numerical results
Python 3.13.18 with NumPy 2.5.3, SciPy 1.18.1 and Matplotlib 3.11.2 (`requirements.txt`). The final verification (26 November 2026) was made in a newly created virtual environment with only these packages, on a fresh copy of the repository; the record is in `documentation/REPRODUCIBILITY_RUN_2026-11-26.md`. Earlier verifications with Python 3.11.18, NumPy 2.4.6 and SciPy 1.17.1 gave the same results within the tolerances stated in `code/README.md`.

```
python3 -m venv venv
. venv/bin/activate
pip install -r requirements.txt
cd code/reproducibility
sh run_all.sh
```

`run_all.sh` re-runs the programs in an empty folder and compares each result with the stored one (pooled ratio of the seven surgical arms 0.59, 95% CI 0.49 to 0.71; 2722 and 8173 patients required). Details and the programs that need private inputs are in `code/README.md`.

## Limits
- The unique-patient count is a range (367 to 425): the upper limit includes patients for whom overlap between successive reports could not be excluded.
- The numbers of values revised by the two reviewers are not reported in this package.
- The case-report appraisal file in `risk_of_bias/` is the item-level output produced with the language model; the case-report workbooks returned by the two reviewers in file form hold no answers. The files of the two reviewers are anonymised (Appraiser A and B).
- The counts of Supplementary Table S11 follow the item answers and not the totals typed in the returned workbooks (see `risk_of_bias/Table_S11_verification_from_item_answers.csv`); the item lists coincide with the answers of Appraiser A in 11 of 15 reports and with those of Appraiser B in 1 of 15 (the other lists are the adjudication of the language model against the text of each report; the three rows checked against the original publications on 26 November 2026 are documented in `risk_of_bias/S11_three_discordant_rows_source_check.md`).
- The scripts in `code/figures/V19/` (`run_v19.py`, `pack/make_figures.py`, `ga/make_ga.py`) are the original scripts that produced Figures 1 to 3 and the graphical abstract; their pixel-identical output was verified on 26 November 2026 in an environment with the Arial font (see `code/README.md`). Supplementary Figures S1 to S3 are not reproduced by code in this deposit: their original scripts were not available and no code was reconstructed; the approved static files are provided. Arial is not distributed.
- Record R0580 is labelled `Ruiz 2026` in the screening, extraction and protocol files; it is the article by Navarro Ruiz and Martínez García (2026). The label is kept for continuity; see `documentation/NAVARRO_RUIZ_2026.md`.
- Four reports remain without full text (Supplementary Table S15).
- Verbatim quotations in `extraction/` are short excerpts kept for verification and remain the property of their publishers and are reproduced unaltered, with the punctuation of the source.

## Licence
Code: MIT licence. Data, tables, figures and documents: CC BY 4.0. See `LICENSE` and `DATA_LICENSE.md`.

## How to cite
See `CITATION.cff`. Once the deposit has a DOI, cite the deposit and the article.
