#!/bin/bash
# One command that reproduces the reported numbers.
#   Clean checkout, no checkpoints: headline result of the shipped model (CPU, ~Wikipedia download + a few minutes).
#   On the course server (checkpoints present): every model, every test set, as in the paper.
#   bash scripts/reproduce.sh               # data (if missing) -> final evaluation -> report/tables/results.md
#   SKIP_DATA=1 bash scripts/reproduce.sh   # data already prepared
# Checkpoints: $XETTAT_CKPT_ROOT/<run>/best.pt (default /data/teams/team14/checkpoints); runs listed in runs/HEADLINE.
# Everything is seeded (data split hash seed 42, variant sets seed 7), so a re-run gives the same test sets.
# To re-train a model instead of using its checkpoint: python -m xettat.train --config configs/<run>.yaml --run-id <run>
set -euo pipefail
cd "$(dirname "$0")/.."
export XETTAT_CKPT_ROOT=${XETTAT_CKPT_ROOT:-/data/teams/team14/checkpoints}

# Clean checkout without the team's checkpoints (they live on the course server): reproduce the headline result
# with the shipped int8 model that is in the repository (web/model, 4 MB), on CPU, and compare it with the
# committed numbers in runs/bilstm_v2_shipped/.
if [ ! -f "$XETTAT_CKPT_ROOT/bilstm_v2/best.pt" ] && [ -z "${FORCE_FULL:-}" ]; then
  echo "No checkpoints under $XETTAT_CKPT_ROOT: reproducing the headline with the shipped model in web/model (CPU)."
  [ -s data/processed/test.txt ] || python -m xettat.data.prepare --source wiki --out data/processed --seed 42
  OUT=runs/repro_shipped
  python -m xettat.evaluate_onnx --model web/model --data data/processed --split test --out "$OUT"
  python -m xettat.evaluate_onnx --model web/model --split real --real data/real_test/real_user_samir.tsv \
      --out "$OUT" --tag real_user
  python - "$OUT" <<'PY'
import json, sys
from pathlib import Path
out, ref = Path(sys.argv[1]), Path("runs/bilstm_v2_shipped")
ok = True
for name, label in [("final_test.json", "Wikipedia test"), ("final_real_real_user.json", "real messages")]:
    a, b = json.loads((out / name).read_text()), json.loads((ref / name).read_text())
    for k in ("word_acc", "sentence_acc"):
        same = abs(a[k] - b[k]) < 1e-4
        ok &= same
        print(f"{label:15s} {k:13s} reproduced {100*a[k]:6.2f}  reported {100*b[k]:6.2f}  {'OK' if same else 'DIFFERENT'}")
sys.exit(0 if ok else 1)
PY
  exit $?
fi

if [ -z "${SKIP_DATA:-}" ]; then
  [ -s data/processed/test.txt ] || python -m xettat.data.prepare --source wiki --out data/processed --seed 42
  [ -s data/hplt/test.txt ] || python -m xettat.data.prepare --source hplt:3 --out data/hplt --seed 42 \
      --doc-min-az-ratio 0.08 --max-train 3000000
  [ -s data/subs/test.txt ] || python -m xettat.data.prepare --source opensubs --out data/subs --seed 42 \
      --doc-min-az-ratio 0.08 --val-frac 0.02 --test-frac 0.02
  [ -s data/mix/train.txt ] || python -m xettat.data.mix --sources data/processed data/hplt data/subs --out data/mix --seed 42
fi

RUNS="$(grep -v '^\s*#' runs/HEADLINE | xargs)" bash scripts/final_eval.sh
