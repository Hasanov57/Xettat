#!/bin/bash
#SBATCH --job-name=xettat-lexicon
#SBATCH --cpus-per-task=2
#SBATCH --mem=16G
#SBATCH --time=00:45:00
#SBATCH --output=logs/%x-%j.out
# CPU-only: word-frequency list for spelling suggestions, from the training mix + subtitles (conversational forms).
# Also writes 2000 gold test sentences (wiki + subtitles) to measure how often correct text gets underlined.
set -euo pipefail
cd "$SLURM_SUBMIT_DIR"
SRC="data/mix/train.txt"; [ -f data/subs/train.txt ] && SRC="$SRC data/subs/train.txt"
python scripts/build_lexicon.py --corpus $SRC --min-count 5 --out src/xettat/az_lexicon.tsv
mkdir -p exported
{ shuf -n 1500 --random-source=<(yes) data/processed/test.txt; shuf -n 500 --random-source=<(yes) data/subs/test.txt; } \
  > exported/spell_gold_sample.txt
cp src/xettat/az_lexicon.tsv exported/az_lexicon.tsv
ls -la exported/az_lexicon.tsv exported/spell_gold_sample.txt
