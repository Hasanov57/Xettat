# Xəttat — results & decisions log

Running record for the final report (IEEE) and slides. Numbers copied from server outputs
(`runs/*/final_*.json`, `runs/*/metrics.jsonl`, `data/*/stats.json`). Newest entries at the bottom of each section.

## Data

| Source | Docs | Train sent. | Val | Test | Notes |
|---|---|---|---|---|---|
| Azerbaijani Wikipedia (`wikimedia/wikipedia` 20231101.az, CC BY-SA 4.0) | 196 158 | 3 019 454 | 34 476 | 36 890 | article-level split, seed 42 |
| HPLT 2.0 cleaned `azj_Latn`, shards 0–2 (CC0) | 358 505 | 3 000 000 (capped) | 85 748 | 100 626 | 1 768 docs (0.5%) dropped: az_ratio < 0.08 |
| OpenSubtitles v2024 mono `az` (OPUS) | 698 chunks × 200 lines | 80 932 | 1 879 | 1 660 | **537/698 chunks (77%) dropped as typed without Azerbaijani letters** — evidence of the problem; val/test may share films with train (chunk split) |
| Mix (wiki + HPLT + subs) | – | 5 867 532 + subs | 4 000 + subs | per-domain | ~136k HPLT sentences removed: duplicates of Wikipedia / held-out (web copies of Wikipedia → leakage guard) |

Old orthography (`ä`, Cyrillic `ә`) rejected; documents with az_ratio < 0.08 rejected (normal text ≈ 0.12–0.18).

## Main results — v1 scheme (binary keep/convert), validation sets

Word acc = words containing ≥1 candidate letter restored exactly; Sent = whole sentence exact.

| Model | Params | Wiki word / sent | HPLT web word / sent | Subtitles word / sent | CPU ms/sent (1 thread, torch) |
|---|---|---|---|---|---|
| Identity | – | 31.99 / 0.0 | 29.78 / 0.0 | 32.07 / 0.0 | – |
| Word-frequency lexicon | – | 95.75 / 66.6 | 96.38 / 69.4 | 91.49 / 66.8 | 0.1 |
| Lexicon + bigram | – | 96.48 / 71.5 | 96.80 / 72.6 | 91.67 / 67.6 | 0.1 |
| BiLSTM (wiki) `bilstm_v1` | 3.96M | **98.84 / 89.5** | 98.77 / 88.9 | 98.36 / 92.7 | 43 |
| Transformer (wiki) `transformer_v1` | ~5M | 98.67 / 88.1 | – | – | 21 |
| ByT5-small enc. (wiki) `byt5_v1` | 217.7M | 98.72 / 88.6 | – | – | **646** |
| BiLSTM (mix) `bilstm_mix` | 3.96M | 98.71 / 88.8 | **99.00 / 91.1** | **99.08 / 95.9** | 47 |

Findings:
- Neural models cut word errors ~3× vs the best classical baseline (3.52% → 1.16% on wiki).
- Adding web + dialogue data: −44% word errors on subtitles (1.64→0.92), −19% on web, −0.13 pt on wiki.
- ByT5: train-time val (first 2 000 val sentences) said 99.10, full val 98.72 → subset not representative;
  pretrained 218M model did not beat a 4M task-specific BiLSTM and is 15× slower on CPU. **TODO before report:
  re-check subset vs full-val gap (e.g. evaluate bilstm_v1 on the same first 2 000 sentences).**
- Real-use example fixed by mix data: `xatirlasan` → v1 `xatırlaşan` (wrong, a real word), mix `xatırlasan` ✓;
  `necesen` → v1 `neçəsən`, mix `necəsən` ✓. `agacin ucunda uc alma` → `ağacın ucunda üç alma` (both ✓).

## Real-user test set (2026-11-30)

`data/real_test/real_user_samir.tsv`: 66 sentences / 837 words, verbatim messages typed by a team member
(Samir) in this project's chat — natural English-keyboard Azerbaijani (colloquial forms, merged words, English
words, typos). Gold written by hand without the model; then adjudicated by fixed rules after a first look
(standard orthography `kompüter`; Azerbaijani suffix after English stems `-ye`→`-yə`) — 8 rows; author review pending.
Dialect/colloquial forms and typos kept as typed (only letters restored). Never used for tuning.

| Model | word acc | sentence acc | char acc | English corruption |
|---|---|---|---|---|
| identity | 34.38 | 0.0 | 57.77 | – |
| bilstm_mix (v1, int8) | 97.53 | 78.8 | 98.78 | 20% (small n) |
| **bilstm_v2 (int8, a_bias −1.5, guard)** | **98.57** | **84.8** | **99.37** | 0% |

Synthetic val (98.5) ≈ real (98.6) → synthetic evaluation is representative.
Remaining v2 errors: `yeni/yəni` ×4 (both real words; colloquial "yəni" under-predicted), English stem + Az suffix
(`teammatelere`→`teammatələrə`, `publicdi`→`publicdı`), acronym `gpu`→`gpü`, rare `kas`→kaş, `bes`→bəs, `bufere`, `olmazkı`.

## External comparison (2026-11-30)

`aztext` (HF `kamaalg/aztext`, `deasciify`; pure-Python, lexicon/heuristic) on the same sets and metric code
(scripts/run_external.py), word acc / sentence acc:

| System | wiki val | std | digraph | a | mixed | english |
|---|---|---|---|---|---|---|
| identity | 31.99 / 0.0 | – | – | – | – | – |
| aztext | 41.85 / 0.59 | 41.86 / 0.58 | 40.42 / 0.54 | 34.16 / 0.30 | 41.32 / 1.10 | 48.01 / 0.58 |
| Xəttat bilstm_v2 | 98.54 / 87.4 | 98.54 / 87.4 | 98.83 / 89.7 | 97.92 / 82.6 | 98.39 / 86.0 | 98.69 / 87.4 |

Example: `sabah seher seherin merkezinde gorusek` → aztext `sabah səhər seherin merkezinde gorusek`.
Fairness note for the report: aztext is a lightweight general utility, diacritic restoration is not its main
goal; it is the only open Azerbaijani alternative we found (also: ADA thesis on seq2seq spelling correction, 2023).

## Writing-style robustness (data/variants/val_*.tsv, 5 000 sentences each)

| Model | std | digraph (sh/ch/gh) | a (ə→a) | mixed | english (word / en-corruption) |
|---|---|---|---|---|---|
| `bilstm_mix` (v1) | 98.67 / 88.7 | 81.61 / 20.5 | 58.52 / 7.0 | 78.44 / 19.3 | 97.78 / **8.8% English words corrupted** |
| `bilstm_v2` (3-class, a_bias 0) | 98.54 / 87.4 | **98.83 / 89.7** | **97.92 / 82.6** | **98.39 / 86.0** | 98.69 / **0.03%** |

`bilstm_v2` train-time val (mixed styles, 6 000 sent.): step 2k → 96.63; 4k → 97.39; 24k → 98.17; 100k → 98.76
(best 98.78 @ 96k). a_false_conversion 0.47% → 0.14%. English corruption 0.0%. HPLT val: 98.89 / 89.95 (mix v1: 99.00).

Findings:
- v2 costs −0.13 pt on standard style, gains +17 (digraph), +39 (a-style), +20 (mixed); English corruption 8.8% → 0.03%.
- Digraph style is *easier* than standard (98.83 vs 98.54): writing `sh` disambiguates ş, less guessing.
- `İshaq` (genuine s+h) kept, `sheher`→`şəhər`, `adad`→`ədəd` while `ata və ana` untouched (examples).

a_bias sweep (int8 ONNX, 2 000 sent./style, word acc / a false-conversion):

| a_bias | std | digraph | a | mixed | english |
|---|---|---|---|---|---|
| 0.0 | 98.65 / 0.10% | 98.90 / 0.08% | 97.95 / 0.46% | 98.45 / 0.27% | 98.79 / 0.10% |
| −1.0 | 98.65 / 0.08% | 98.91 / 0.07% | 97.82 / 0.33% | 98.37 / 0.19% | 98.80 / 0.06% |
| **−1.5 (chosen)** | 98.66 / 0.05% | 98.91 / 0.05% | 97.79 / 0.29% | 98.34 / 0.17% | 98.81 / 0.05% |
| −3.0 | 98.68 / 0.03% | 98.92 / 0.03% | 97.36 / 0.22% | 98.13 / 0.10% | 98.82 / 0.02% |

Rationale: corrupting correctly typed text is the anti-goal and most users write standard style.

### Qualitative probes (bilstm_v2, a_bias −1.5)

- Tongue twister "getdim gördüm bir dərədə iki bərbər…": `bereldir/bereldirsen/bereltmisdi/bereldirem` → all correct
  (`bərəldir…`); rare reduplication `ber-ber` restored inconsistently in one text (`bər-bər` ×2, `ber-ber` ×1,
  `ber-bər` ×1) → weakness on rare/folk vocabulary (candidate fix: add aze-books literature corpus).
  User-typed `berildir` (i for ə) is a spelling error → out of scope by design.

- English guard (2026-11-30): 20k Google list → 19 271 candidate words, 1 248 clash with a diacritic Azerbaijani
  word (e.g. gel=gəl, son=sön), 18 023 protected. `curve` (user report: → cürvə) now untouched; `gel bura` → `gəl bura`.

## Deployment (Track 3)

| Model | ONNX fp32 | ONNX int8 | int8 decision agreement | Used in extension |
|---|---|---|---|---|
| `bilstm_v1` | 15.85 MB | 4.01 MB | 99.94% | int8 |
| `bilstm_mix` | 15.85 MB | 4.01 MB | 99.70% (< 99.9% gate) | fp32 |
| `bilstm_v2` | 15.85 MB | 4.01 MB | 99.95% | **int8 (current extension)** |

onnxruntime-web 1.20.1 WASM ≈ 11.2 MB. Extension runs fully offline (offscreen document).
ONNX Runtime CPU (int8, 1 thread, Python): **4.6 ms/sentence** for bilstm_v2 (vs 43 ms PyTorch).
TODO: in-browser timing (wasm) on a real laptop; Docker API latency.

## Compute log (GPU = 2g.20gb MIG slice)

| Job | Wall | Notes |
|---|---|---|
| bilstm_v1 | 3h02 | 60k steps |
| transformer_v1 | 3h09 | 80k steps |
| byt5_v1 | 7h45 + 2h40 | OOM at batch 32 without grad-ckpt (fixed); auto-resubmitted at time budget, resumed |
| bilstm_mix | 5h04 | 100k steps (best @ 92k) |
| bilstm_v2 | 5h09 | 100k steps (best @ 96k) |
| variant evals | 2 × ~9 min | |
Total so far ≈ 27.5 GPU-h of 145.

## Engineering incidents (honest "what went wrong")

- Resume bug: RNG state restored on GPU → `TypeError` (caught by unit test on server, fixed before long runs).
- ONNX export: BiLSTM dropped unused `mask` input; Transformer MHA baked sequence length → equivalent functional export path + equivalence test.
- ByT5 OOM on 20 GB → gradient checkpointing (6.5 GB peak).
- OpenSubtitles v2018 URL 404 → v2024.
- 3/5000 variant-TSV rows had TABs inside sentences → mis-paired in evaluation (negligible effect); fixed in generator + loader with a regression test.
- Extension: `Alt+Shift` is the Windows layout switch → shortcut changed to `Ctrl+Shift+Space`; editor iframes → all-frames injection + popup fallback. Open: some online-notepad editor not recognised as editable (copies to clipboard instead).

## Decisions (with user)

- Track 3 (Industry product); extension is the main product, website for info/demo, Docker API for the requirement.
- General spelling/typo correction = out of scope (future work: suggestion-only mode).
- v2 scheme: sh/ch/gh, a→ə, protected URLs/e-mails/@/#, English-word insertion in training.
- Report and UI redesign + Vercel deployment at the end.

## 2026-12-15 — Spelling suggestions (non-neural layer) and w → ş rule

**Spelling suggestions** (`web/shared/xettat-spell.js`, website only, suggestion mode: red underline, nothing auto-replaced).
Lexicon: `scripts/build_lexicon.py` over the training mix + subtitles → 1,667,621 distinct words, 362,399 kept (count ≥ 5),
5.1 MB (2.0 MB gzip). Rules: consonant-skeleton abbreviations (slm → salam) and one-edit typos (prblem → problem); a word
present in the lexicon is flagged only if ≤ 30 uses and a candidate is ≥ 100× more frequent; candidates need ≥ 100 uses;
capitalised mid-sentence words (names), links, @/#, acronyms and English-guard words are skipped.

Evaluation (`node scripts/eval_spell.mjs`): 27 typed→intended pairs written by the team (`data/real_test/spell_pairs.tsv`)
and 2,000 correct test sentences (1,500 Wikipedia + 500 subtitles; every flag counts as a false alarm, an upper bound since
some flags are genuine typos in Wikipedia such as *torppaqlarına*, *Tiflsi*).

| setting (knownMax / ratio / minFreq) | top-1 | top-3 | flagged words in correct text | sentences with a flag |
|---|---|---|---|---|
| unknown words only (0 / – / 100) | 37% | 56% | 0.31% | 3.1% |
| **chosen (30 / 100 / 100)** | **52%** | **70%** | **0.47%** | **4.8%** |
| aggressive (200 / 10 / 50) | 56% | 81% | 1.97% | 17.2% |

Caveat: thresholds were chosen on the same 27 pairs (no separate tuning set), so top-1/top-3 are optimistic.
Misses: abbreviations that drop final letters (tşk, tsk → təşəkkür), mrhb → mərhəbə, two-edit typos (gorusrk), rare
corpus spellings left alone by the conservative setting (slam, sagol, deyl); dialect word *nətər* is flagged.

**w → ş** (`w_to_sh` / `wToSh`): deterministic pre-model rule, Python and JS identical on the parity cases. English
w-words from the 20k list added to the guard (18,023 → 18,088). Variant style `w` for evaluation:
`STYLES=w sbatch slurm/eval_variants.sbatch bilstm_v2 val`.

| bilstm_v2, val variants (5,000 sentences) | word acc | sentence acc | char acc | corruption | English corruption |
|---|---|---|---|---|---|
| std (for comparison) | 98.54 | 87.4 | – | – | – |
| **w (every ş typed as w)** | **98.70** | **88.4** | 99.46 | 0.0% | 0.0% |

s/ş pair on the w set: P 99.35 / R 99.32 / F1 99.34. The w style scores slightly above std because w → ş is
unambiguous, so those letters are fixed by the rule and the model sees richer context for the rest. CPU latency in the
eval job (PyTorch, server CPU): 29.9 ms/sentence. Result file: `runs/bilstm_v2/final_val_var_w.json` (server).

## 2026-12-15 — Deployment measurements (Track 3 deployment note)

| Where | Runtime | Model | Latency per sentence | Other |
|---|---|---|---|---|
| Browser (team laptop: Windows, 8 cores, 16 GB; Chromium) | onnxruntime-web 1.20.1 WASM, 1 thread | int8, 4.0 MB | mean 21.3 ms, p50 22.8, p95 35.4 (200 runs, 54 chars avg) | model load 0.29 s; JS heap 36 MB |
| Python API / Docker (`OnnxRestorer`) | onnxruntime CPU, 1 thread | int8, 4.0 MB | 5.4 ms (300 test sentences, incl. pre/post-processing) | torch-free image, model inside |
| PyTorch checkpoint (eval job, server CPU) | torch, 1 thread | fp32, 15.9 MB | 29.9 ms | used for evaluation only |

Docker image built and smoke-tested on every change by GitHub Actions (`docker-api` workflow: build, /health,
/restore exact-output checks, batch, 413 limit, 100-request latency, API unit tests inside the image). Lint + all
Python and JavaScript tests run on every push (`tests` workflow).

## 2026-12-16 — FINAL held-out test evaluation (job 167, run once; `slurm/final_test.sbatch`)

55 evaluations, 0 failed. PyTorch checkpoints with their training-time inference config (`a_bias` 0). Word / sentence
accuracy in %. CPU = ms/sentence, PyTorch, 1 thread, server CPU.

**Wikipedia test (36,890 sentences)**

| Model | Word | Ambig. word | Char | Sentence | WER | Corruption | CPU ms | Params |
|---|---|---|---|---|---|---|---|---|
| Word frequency | 96.05 | 97.89 | 98.02 | 67.42 | 3.58 | 0 | – | – |
| Bigram | 96.66 | 98.80 | 98.25 | 71.85 | 3.03 | 0 | – | – |
| bilstm_v2 (final, all styles) | 98.50 | 98.92 | 99.37 | 87.15 | 1.37 | 0 | 43.7 | 4.0M |
| transformer_v1 | 98.63 | 99.00 | 99.42 | 87.90 | 1.25 | 0 | 21.3 | 4.9M |
| bilstm_mix | 98.66 | 99.00 | 99.44 | 88.34 | 1.22 | 0 | 44.2 | 4.0M |
| byt5_v1 | 98.68 | 99.04 | 99.44 | 88.43 | 1.21 | 0 | 683.1 | 217.7M |
| **bilstm_v1** | **98.75** | **99.08** | **99.48** | **88.95** | **1.14** | 0 | 44.0 | 4.0M |

**Other domains and real messages (word / sentence)**

| Model | Web (HPLT) test | Subtitles test | Real messages (66) | English words broken (real) |
|---|---|---|---|---|
| bilstm_v1 | 98.69 / 88.62 | 98.45 / 93.31 | 97.01 / 75.76 | 20.0% |
| transformer_v1 | 98.57 / 87.65 | 98.21 / 92.29 | 96.61 / 66.67 | 20.0% |
| byt5_v1 | 98.71 / 89.03 | 98.36 / 93.01 | 97.27 / 72.73 | 20.0% |
| bilstm_mix | **98.95 / 91.09** | **99.05 / 95.96** | 97.79 / 78.79 | 20.0% |
| **bilstm_v2** | 98.81 / 89.93 | 99.01 / 95.60 | **98.31 / 83.33** | **0.0%** |

**Writing-style test sets (5,000 Wikipedia test sentences each; word / sentence)**

| Model | standard | sh/ch/gh | a for ə | mixed | English inserted (word / sent / English broken) | w for ş |
|---|---|---|---|---|---|---|
| bilstm_v1 | 98.80 / 89.26 | 81.66 / 20.90 | 58.53 / 5.48 | 78.51 / 17.82 | 98.26 / 82.02 / 5.71% | 98.86 / 89.76 |
| transformer_v1 | 98.66 / 88.18 | 81.59 / 20.78 | 58.46 / 5.50 | 78.46 / 17.72 | 98.17 / 81.22 / 5.51% | 98.75 / 88.98 |
| byt5_v1 | 98.73 / 88.52 | 81.64 / 20.66 | 58.50 / 5.44 | 78.51 / 17.66 | 98.20 / 81.00 / 5.66% | 98.79 / 89.14 |
| bilstm_mix | 98.69 / 88.50 | 81.60 / 20.66 | 58.45 / 5.28 | 78.46 / 17.66 | 98.20 / 81.56 / 5.18% | 98.79 / 89.32 |
| **bilstm_v2** | 98.58 / 87.62 | **98.50 / 86.32** | **97.53 / 79.26** | **98.19 / 84.16** | **98.69 / 87.24 / 0.00%** | 98.69 / 88.62 |

Reading:
- On clean standard Wikipedia text the four neural models are within 0.25 points of word accuracy; the plain BiLSTM
  trained on Wikipedia only is best (98.75 / 88.95), ahead of the 55× larger ByT5 encoder. All beat the bigram baseline
  by about 2 points of words and 17 points of whole sentences.
- The final model (`bilstm_v2`) gives up 0.25 points on clean Wikipedia text for robustness: on the other writing styles it
  keeps 97.5–98.5% of words where every other model falls to 58–82%, it breaks no inserted English words (others 5.2–5.7%),
  and it is the best model on real user messages (98.31 / 83.33).
- The `w for ş` column is nearly equal for all models because the w → ş rule runs before every model at inference; it
  measures the rule, not the network.
- Mixed-domain training (`bilstm_mix`) is best on web and subtitle text.

Shipped configuration (int8 ONNX, a_bias −1.5 chosen on validation) on the real-message set, local check:
98.44 / 84.85, English broken 0%. Full test run of the shipped configuration: `slurm/final_test_shipped.sbatch`.

## 2026-12-16 — Shipped configuration on all held-out test sets (job 177; `slurm/final_test_shipped.sbatch`)

`web/model/model.int8.onnx` (4.0 MB) through `OnnxRestorer` exactly as the API runs it: a_bias −1.5, English guard,
w → ş rule. onnxruntime CPU, 1 thread. Word / sentence %, English words broken, a→ə false conversions.

| Test set | Word | Sentence | English broken | a→ə false | ms/sent | vs PyTorch bilstm_v2 (a_bias 0), word |
|---|---|---|---|---|---|---|
| Wikipedia (36,890) | 98.51 | 87.12 | 0.00% | 0.06% | 6.9 | 98.50 |
| Web HPLT (100,626) | 98.82 | 90.02 | 0.25% | 0.06% | 6.3 | 98.81 |
| Subtitles (1,660) | 99.01 | 95.66 | 0.00% | 0.10% | 1.9 | 99.01 |
| Real messages (66) | **98.44** | **84.85** | 0.00% | 0.00% | 5.1 | 98.31 |
| Style: standard | 98.58 | 87.68 | 0.00% | 0.07% | 5.2 | 98.58 |
| Style: sh/ch/gh | 98.50 | 86.40 | 0.00% | 0.07% | 5.2 | 98.50 |
| Style: a for ə | 97.37 | 78.22 | 0.00% | 0.27% | 5.1 | 97.53 |
| Style: mixed | 98.13 | 83.62 | 0.00% | 0.18% | 5.0 | 98.19 |
| Style: English inserted | 98.69 | 87.24 | 0.00% | 0.07% | 5.7 | 98.69 |
| Style: w for ş | 98.68 | 88.58 | 0.00% | 0.07% | 5.3 | 98.69 |

Reading: int8 + a_bias −1.5 matches the fp32 PyTorch model everywhere (±0.01–0.06 pt) except the a-for-ə style
(−0.16 pt), the expected price of the conservative a-bias chosen on validation (same −0.16 pt as on validation).
Real messages: +0.13 pt word, +1.5 pt sentence. Corruption of correctly typed letters: 0 on every set.
Python ONNX runtime is ~6× faster than PyTorch on the same CPU (6.9 vs 43.7 ms/sentence).

## Seed replicates (validation only; `configs/*_s43.yaml`, `*_s44.yaml`, identical except `seed`)

Best train-time validation word accuracy (each run's own validation set), and bilstm_v2 on the 5,000-sentence
validation style sets. Mean ± sample SD over seeds 42/43/44.

| Run | seed 42 | seed 43 | seed 44 | mean ± SD |
|---|---|---|---|---|
| bilstm_mix (mixed-domain val) | 98.89 | 98.93 | 98.83 | 98.88 ± 0.05 |
| bilstm_v2 (mixed-style val) | 98.78 | 98.57 | 98.55 | 98.63 ± 0.13 |
| bilstm_v2, style std | 98.54 | 98.56 | 98.56 | 98.55 ± 0.01 |
| bilstm_v2, style sh/ch/gh | 98.83 | 98.48 | 98.46 | 98.59 ± 0.21 |
| bilstm_v2, style a for ə | 97.92 | 97.45 | 97.47 | 97.61 ± 0.26 |
| bilstm_v2, style mixed | 98.39 | 98.18 | 98.12 | 98.23 ± 0.14 |
| bilstm_v2, style English | 98.69 | 98.69 | 98.69 | 98.69 ± 0.00 |

Reading: on standard text the result does not depend on the seed (±0.01); on the harder digraph and a styles seed
variation is ~0.2–0.3 pt, and the shipped seed-42 run is the best of three there, so its style numbers are slightly
optimistic relative to the seed mean (the v1→v2 gains of +17 / +39 pt are far larger). Differences of 0.05–0.25 pt
between model families on clean text are of the same order as seed variation (single seed each): report them as ties.
Figures: `python scripts/make_figures.py` → `report/figures/fig_training.pdf`, `fig_styles.pdf`.
