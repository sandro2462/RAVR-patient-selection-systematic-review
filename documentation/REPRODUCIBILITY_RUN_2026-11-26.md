# Final reproducibility run, 26 November 2026

Verification of the stored numerical results on a fresh copy of this repository, in a newly created Python virtual environment with only the packages of `requirements.txt` installed. No analysis was changed.

Environment: Python 3.13.18, NumPy 2.5.3, SciPy 1.18.1, Matplotlib 3.11.2 (Linux).

Command, from `code/reproducibility/`:

```
sh run_all.sh
```

Results:

| Program | Compared with | Tolerance | Outcome |
|---|---|---|---|
| `check2.py` (pooled observed to expected ratio of the seven surgical trial arms, leave-one-out) | `results/check2_results.json` | 1e-12 | identical within tolerance |
| `poisson_check.py` (patients required) | printed values | exact | 2722 (halving of mortality) and 8173 (30% reduction) at 1.0% expected mortality, as reported |
| `faseD_analisi.py` | `results/faseD_risultati.json` | 1e-9 | identical within tolerance |
| `phaseE/faseE_analisi_per_centro.py` | `phaseE/faseE_risultati.json` | 1e-6 | identical within tolerance |
| `addendum_1.2a/faseD_addendum_v1_2a.py` | `addendum_1.2a/faseD_addendum_v1_2a.json` | 1e-6 | identical within tolerance |

No discrepancy was found.

Earlier runs gave the same outcome with Python 3.11.18, NumPy 2.4.6 and SciPy 1.17.1 (26 November 2026) and with the versions above (25 and 26 November 2026).

Figure scripts (`code/figures/V19/`): the three scripts `run_v19.py`, `pack/make_figures.py` and `ga/make_ga.py` are the original ones and compile without error in this environment. They were not executed in this run because the Arial font is not available on this machine; the pixel-identical regeneration of Figures 1 to 3 and of the graphical abstract was verified on 26 November 2026 in an environment with Arial, as recorded in `code/README.md`. Supplementary Figures S1 to S3 are not reproduced by any script in this repository.
