#!/bin/bash
#SBATCH --job-name=xettat-shipped
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
#SBATCH --time=02:00:00
#SBATCH --output=logs/%x-%j.out
# Final test numbers of the SHIPPED product: the int8 ONNX model with a_bias -1.5 (chosen on validation, 2026-11-28),
# exactly what the extension, website and Docker API run. CPU only. Results: runs/bilstm_v2_shipped/
set -uo pipefail
cd "$SLURM_SUBMIT_DIR"
OUT=runs/bilstm_v2_shipped
E="python -m xettat.evaluate_onnx --model web/model --out $OUT --latency-n 200"
$E --data data/processed --split test
for D in hplt subs; do $E --data data/$D --split test --tag $D; done
$E --split real --real data/real_test/real_user_samir.tsv --tag real_user
for S in std digraph a mixed english w; do $E --data data/processed --split test --tsv data/variants/test_$S.tsv --tag var_$S; done
python - <<'PY'
import json, glob, os
for f in sorted(glob.glob("runs/bilstm_v2_shipped/final_*.json")):
    m = json.load(open(f))
    print(f"{os.path.basename(f)[6:-5]:22s} word {100*m['word_acc']:6.2f}  sent {100*m['sentence_acc']:6.2f}  "
          f"eng-corr {100*(m.get('english_corruption_rate') or 0):5.2f}%  a-false {100*(m.get('a_false_conversion_rate') or 0):5.2f}%  "
          f"cpu {m['latency_ms_per_sentence_cpu']:5.1f} ms")
PY
