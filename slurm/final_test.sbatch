#!/bin/bash
#SBATCH --job-name=xettat-final
#SBATCH --gres=gpu:2g.20gb:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=24G
#SBATCH --time=06:00:00
#SBATCH --output=logs/%x-%j.out
# FINAL held-out evaluation, run ONCE (code freeze). Every model on every test set:
#   - Wikipedia test (data/processed), web test (data/hplt), subtitles test (data/subs)
#   - writing-style test sets (data/variants/test_<style>.tsv: std digraph a mixed english w)
#   - the real-user set (data/real_test/real_user_samir.tsv)
#   - baselines (identity / word-frequency / bigram) on the same test sets
# Results: runs/<RUN>/final_test*.json, runs/baselines*/, report/tables/results.md
# One failing evaluation does not stop the others; the summary at the end lists what ran.
set -uo pipefail
cd "$SLURM_SUBMIT_DIR"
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
