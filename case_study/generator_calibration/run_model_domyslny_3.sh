#!/usr/bin/env bash
# Powtórzenie kalibracji z bazą referencyjną Wavelet 6 + RSC + histereza (model_domyślny_3).
# Uruchomienie z katalogu głównego repozytorium:
#     bash case_study/generator_calibration/run_model_domyslny_3.sh
# Wyniki: case_study/generator_calibration/outputs/model_domyslny_3/*.txt
set -euo pipefail
cd "$(dirname "$0")/../.."
OUT=case_study/generator_calibration/outputs/model_domyslny_3
mkdir -p "$OUT"
export CALIB_MODEL=model_domyslny_3
for script in 01_diagnose_old_defaults 02_baseline_and_noise 03_waves 04_spikes 05_verify 06_pandemic_check; do
    echo "== $script"
    .venv/bin/python "case_study/generator_calibration/$script.py" > "$OUT/$script.txt"
done
