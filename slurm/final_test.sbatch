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
bash scripts/final_eval.sh
