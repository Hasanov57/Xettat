#!/bin/bash
# Final held-out evaluation: every model on every test set + baselines + results table.
# Used by slurm/final_test.sbatch (the one-time final run) and scripts/reproduce.sh (anyone re-running it).
#   RUNS="bilstm_v2" bash scripts/final_eval.sh       # only some models
# Results: runs/<RUN>/final_test*.json, runs/<RUN>/final_real_real_user.json, runs/baselines*/, report/tables/results.md
set -uo pipefail
cd "$(dirname "$0")/.."
CKPT_ROOT=${XETTAT_CKPT_ROOT:-/data/teams/team14/checkpoints}
RUNS=${RUNS:-"bilstm_v2 bilstm_mix bilstm_v1 transformer_v1 byt5_v1"}
STYLES="std digraph a mixed english w"
REAL=data/real_test/real_user_samir.tsv
ok=(); failed=()
run() { echo; echo ">>> $*"; if "$@"; then ok+=("$*"); else failed+=("$*"); fi; }

echo "checkpoints in $CKPT_ROOT:"; ls "$CKPT_ROOT"
[ -f data/variants/test_w.tsv ] || run python -m xettat.data.variants --data data/processed --split test --out data/variants

for D in data/processed data/hplt data/subs; do
  OUT=runs/baselines; [ "$D" != data/processed ] && OUT=runs/baselines_$(basename "$D")
  [ -s "$D/test.txt" ] && run python -m xettat.run_baselines --data "$D" --split test --out "$OUT"
done

for RUN_ID in $RUNS; do
  CKPT="$CKPT_ROOT/$RUN_ID/best.pt"
  if [ ! -f "$CKPT" ]; then failed+=("missing checkpoint $CKPT"); continue; fi
  run python -m xettat.evaluate --ckpt "$CKPT" --data data/processed --split test --out "runs/$RUN_ID"
  for D in data/hplt data/subs; do
    [ -s "$D/test.txt" ] && run python -m xettat.evaluate --ckpt "$CKPT" --data "$D" --split test \
      --out "runs/$RUN_ID" --tag "$(basename "$D")" --latency-n 50
  done
  run python -m xettat.evaluate --ckpt "$CKPT" --data data/processed --split real --real "$REAL" \
    --out "runs/$RUN_ID" --tag real_user --latency-n 20
  for STYLE in $STYLES; do
    run python -m xettat.evaluate --ckpt "$CKPT" --data data/processed --split test \
      --tsv "data/variants/test_${STYLE}.tsv" --out "runs/$RUN_ID" --tag "var_${STYLE}" --latency-n 20
  done
done

run python -m xettat.report_table --runs runs --split test --out report/tables/results.md

echo; echo "===== SUMMARY: ${#ok[@]} ok, ${#failed[@]} failed ====="
for f in "${failed[@]}"; do echo "FAILED: $f"; done
# compact table of headline numbers for the chat
python - <<'EOF'
import json, glob, os
rows = []
for f in sorted(glob.glob("runs/*/final_test*.json") + glob.glob("runs/*/final_real_real_user.json")):
    m = json.load(open(f))
    rows.append((f.split("/")[1], os.path.basename(f)[len("final_"):-5], m.get("word_acc"), m.get("sentence_acc"),
                 m.get("english_corruption_rate"), m.get("latency_ms_per_sentence_cpu")))
for r in rows:
    print(f"{r[0]:16s} {r[1]:22s} word {100*r[2]:6.2f}  sent {100*r[3]:6.2f}  eng-corr {100*(r[4] or 0):5.2f}%  cpu {r[5] or 0:6.1f} ms")
EOF
