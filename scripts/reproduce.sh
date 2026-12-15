#!/bin/bash
# One command that reproduces the reported numbers from a clean checkout + the saved checkpoints.
#   bash scripts/reproduce.sh               # data (if missing) -> final evaluation -> report/tables/results.md
#   SKIP_DATA=1 bash scripts/reproduce.sh   # data already prepared
# Checkpoints: $XETTAT_CKPT_ROOT/<run>/best.pt (default /data/teams/team14/checkpoints); runs listed in runs/HEADLINE.
# Everything is seeded (data split hash seed 42, variant sets seed 7), so a re-run gives the same test sets.
# To re-train a model instead of using its checkpoint: python -m xettat.train --config configs/<run>.yaml --run-id <run>
set -euo pipefail
cd "$(dirname "$0")/.."
export XETTAT_CKPT_ROOT=${XETTAT_CKPT_ROOT:-/data/teams/team14/checkpoints}

if [ -z "${SKIP_DATA:-}" ]; then
  [ -s data/processed/test.txt ] || python -m xettat.data.prepare --source wiki --out data/processed --seed 42
  [ -s data/hplt/test.txt ] || python -m xettat.data.prepare --source hplt:3 --out data/hplt --seed 42 \
      --doc-min-az-ratio 0.08 --max-train 3000000
  [ -s data/subs/test.txt ] || python -m xettat.data.prepare --source opensubs --out data/subs --seed 42 \
      --doc-min-az-ratio 0.08 --val-frac 0.02 --test-frac 0.02
  [ -s data/mix/train.txt ] || python -m xettat.data.mix --sources data/processed data/hplt data/subs --out data/mix --seed 42
fi

RUNS="$(grep -v '^\s*#' runs/HEADLINE | xargs)" bash scripts/final_eval.sh
