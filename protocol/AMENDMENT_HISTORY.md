# Chronology of the protocol, the statistical analysis plan and the analyses

This file lists only what is documented in the files of this deposit and in the Supplement (Supplementary Methods 1). Dates are 2026. Nothing here was reconstructed from memory.

| Date | Event | Document |
|---|---|---|
| 21 November | Protocol version 0.1 written before data extraction began: questions, eligibility criteria, sources, screening procedure, unit of analysis, variables to extract. Not registered. | `protocol_v0.1.md` |
| 21 November | First searches (PubMed, Embase, Cochrane CENTRAL, Scopus, Web of Science, Google Scholar, Europe PMC, OpenAlex, Crossref; dates to 21 November). | `search/search_log.json`, `search/search_strategies.pdf` |
| 21 November | Statistical analysis plan version 0.1, written after extraction and before any pooling or model fit. The file states that it was not approved by the principal investigator at the time of writing. It allowed the randomized trials only as a descriptive display, without pooled values, differences or intervals, and only after a protocol amendment. | `SAP_v0.1_2026-11-21.md` |
| 21 November | Phase D version 1.0: 225 inputs, all checked on the page images (no input changed). | `code/reproducibility/faseD_analisi.py` (history in its header) |
| 22 November | Phase D version 1.1: PARTNER 1A added to the reference (seven surgical arms instead of six; reference ratio 0.61 to 0.59, patients required for a halving 2650 to 2720); Badhwar 2024 risk read as a mean, with a sensitivity analysis as a median; Mayo Clinic cohort added; world total of procedures stated by the pioneering group added; Jagadeesan 2025 facts read on the page images. No method changed. | header of `faseD_analisi.py` |
| 22 November | Phase D version 1.2: observed to expected ratio also in the transcatheter arms; cardiac death at 1 year in the comparison with TAVI; re-exploration for bleeding by centre. No input added or changed. | header of `faseD_analisi.py` |
| 22 November | Phase E: analysis by centre, programmed independently of Phase D. | `code/reproducibility/phaseE/` |
| 22 November | Addendum 1.2a, quantities requested by the internal review: expected deaths restricted to the three trials that report cardiac death; break-point calculation; power of the published experience over 366 to 407 patients. | `code/reproducibility/addendum_1.2a/` |
| 23 November | Second search run; later retrieval of 64 candidate reports without full text (60 resolved, 4 still without full text). | `search/awaiting_full_text.csv`, Supplementary Tables S13 to S16 |
| 24 November | Retrospective registration requested (declared as retrospective). | `protocol/retrospective_protocol_OSF_2026-11-24.docx` |
| 25 November | Registration number received: PROSPERO CRD420261583917 (retrospective; to be confirmed against the PROSPERO record before publication). | this deposit |
| 25 November | Case-report appraisal completed by the language model for all 26 reports; the two appraisers returned blank case-report workbooks. | `risk_of_bias/` |

## Deviations from the plan, as declared in the Supplement
- The comparisons of robotic outcomes with predicted risk and with the arms of the randomized trials, the expected deaths, the analysis of causes of death in the published comparison with TAVI, the analysis by centre and the calculation of the number of patients required were specified after extraction and are exploratory.
- The plan allowed the randomized trials only as a descriptive display. The observed to expected ratios, their pooled values and their quotients with intervals therefore go beyond the plan, and the criteria for choosing the trials were formalized after the first analyses.
- Every analysis that was run is reported; P values and confidence intervals are not adjusted for multiplicity.
