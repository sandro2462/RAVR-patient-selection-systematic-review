#!/bin/sh
# Re-runs every program that needs only the files of this deposit and compares with the stored results.
# Usage: sh run_all.sh   (from code/reproducibility/; writes to ./_rerun, which can be deleted)
set -e
HERE=$(pwd); R="$HERE/../../results"; O="$HERE/_rerun"; mkdir -p "$O/chk" "$O/pc" "$O/D" "$O/E" "$O/Add/output" "$O/Add/E"
( cd "$O/chk" && python3 -I "$HERE/check2.py" >/dev/null )
python3 -I compare_json.py "$O/chk/check2_results.json" "$R/check2_results.json" 1e-12
( cd "$O/pc" && python3 -I "$HERE/poisson_check.py" > poisson_check_output.txt ) && tail -n 1 "$O/pc/poisson_check_output.txt"
python3 -I faseD_analisi.py "$O/D" 91 >/dev/null
python3 -I compare_json.py "$O/D/faseD_risultati.json" "$R/faseD_risultati.json" 1e-9
python3 -I phaseE/faseE_analisi_per_centro.py phaseE/centres_long.csv "$O/E/faseE_risultati.json" >/dev/null
python3 -I compare_json.py "$O/E/faseE_risultati.json" phaseE/faseE_risultati.json 1e-6
cp "$O/D/faseD_risultati.json" "$O/Add/output/"; cp "$O/E/faseE_risultati.json" "$O/Add/E/"; cp faseD_analisi.py prisma_counts.json "$O/Add/"
python3 -I addendum_1.2a/faseD_addendum_v1_2a.py "$O/Add" "$O/Add/E" "$O/Add/addendum.json" >/dev/null
python3 -I compare_json.py "$O/Add/addendum.json" addendum_1.2a/faseD_addendum_v1_2a.json 1e-6
echo "done"
