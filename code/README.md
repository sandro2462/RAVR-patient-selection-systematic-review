# Code

## code/reproducibility/ (runs with the files of this deposit only)
```
cd code/reproducibility
sh run_all.sh
```
Python 3.13 with the packages in `requirements.txt`. The script re-runs, in an empty folder `_rerun/`, and compares with the stored results:
- `check2.py`: independent program for the pooled observed to expected ratio of the seven surgical trial arms (0.59, 95% CI 0.49 to 0.71) and the leave-one-trial-out results. Compared with `results/check2_results.json` (tolerance 1e-12).
- `poisson_check.py`: patients required (2722 for a halving of operative mortality, 8173 for a 30% reduction) and power over 366 to 425 patients. Printed on the screen.
- `faseD_analisi.py` (with `prisma_counts.json`, the first-search counts that the program reads; the final counts are in Supplementary Figure S1): all inputs are values printed in the reports and typed in the program. Compared with `results/faseD_risultati.json` (tolerance 1e-9).
- `phaseE/faseE_analisi_per_centro.py` (input `centres_long.csv`): analysis by centre. Numbers agree with the stored file to 1e-6; the optimiser of the random-effects sensitivity analysis differs from the stored file in the seventh decimal. The only change to this file is the path used to find `faseD_analisi.py`.
- `addendum_1.2a/faseD_addendum_v1_2a.py`: the quantities of the internal review (expected deaths restricted to three trials; break-point; power over 366 to 407 patients).

Run on 25 November 2026 on a clean copy of this folder: all comparisons agreed. Final run on 26 November 2026 in a newly created virtual environment (Python 3.13.18, NumPy 2.5.3, SciPy 1.18.1, Matplotlib 3.11.2) on a fresh copy of the repository: all comparisons agreed (`documentation/REPRODUCIBILITY_RUN_2026-11-26.md`).

## code/needs_private_inputs/ (not reproducible from this deposit)
- `check_inputs_vs_db.py` cross-checks every input of `faseD_analisi.py` against the extraction database of the project (`database_v2`), which is not distributed. Its result (all inputs found) is described in Supplementary Methods.
- `build_case_reports_final.py` builds the files in `risk_of_bias/` from the full-text PDFs of the reports, the two appraisers' workbooks and the Word files of the manuscript, none of which are distributed. Set `PDF_LIBRARY` and `EXTRA_PDF_FOLDER` to your own copies. Requirements in `requirements-private-inputs.txt`.

## code/figures/
`V19/` holds the scripts that produced the final files of Figures 1 to 3 and of the graphical abstract in `figures/` (Manuscript V19):
- `run_v19.py`: draws the four figures into `out/`, compares every plotted number with the values of the previous version (`previous/*_values.csv`; numeric differences must be zero), checks the required texts, Figure 3C, fonts, size and 600 ppi, writes the alt texts and a zip of the outputs.
- `pack/make_figures.py` (Figures 1 to 3) and `ga/make_ga.py` (graphical abstract), with their inputs `faseD_figure_data_v3.json`, `prisma_other_methods.json` and `ga/legend_V19.txt`.

```
cd code/figures/V19
ARIAL_DIR=/path/to/folder/with/arial.ttf python3 -B run_v19.py
```
Requirements in `requirements-figures.txt` (Arial is not distributed). The only changes from the project copy are the folder of the Arial font (environment variable `ARIAL_DIR` instead of a fixed path) and the matching error messages.

Check of 26 November 2026, run in an empty folder: all assertions passed; the PNG and TIFF files are identical pixel by pixel (and byte by byte) to those in `figures/`; the CSV and text files are identical byte by byte; the PDF files are identical apart from the creation date, and the SVG files apart from the creation date and the random element identifiers that Matplotlib writes at each run.

`run_v19.py` does not draw Supplementary Figures S1 to S3; their files in `figures/` come from an earlier run and are not reproduced by this folder. Earlier, non-final versions of the figure scripts are not included.

Note on `build_case_reports_final.py`: the appraisers' names were replaced by Appraiser A and Appraiser B; the script expects their workbooks under file names containing `AppraiserA` and `AppraiserB`.
