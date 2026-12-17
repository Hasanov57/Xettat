# Xəttat

**Context-aware Azerbaijani letter restoration.** Text typed on an English keyboard
(`uzumun suyu uzume sicradi`) becomes correct Azerbaijani (`üzümün suyu üzümə sıçradı`).

- Website and live demo: **https://xettat.vercel.app**
- Browser extension (Chrome, Edge, Brave, Opera): download from the website, install steps are there
- HTTP API: Docker image, see [API](#api-docker)

DLE-AI-202 Deep Learning Final Project, Cohort II 2026, Track 3 (Industry Product), Team 14.

## What it does

- Restores ə ı ö ü ç ş ğ (and İ) from their ASCII stand-ins, choosing by context:
  `seher yemeyi → səhər yeməyi` but `seherin merkezi → şəhərin mərkəzi`.
- Understands other common ways of typing: `sh/ch/gh` (`shirin chay → şirin çay`), `a` for `ə`
  (`manim adim → mənim adım`) and the Soviet-era `w` for `ş` (`awagidaki iwler → aşağıdakı işlər`).
- Leaves English words, links, e-mails, @mentions and #hashtags untouched
  (`meeting-den sonra → meeting-dən sonra`).
- Runs fully offline: the 4 MB int8 model runs in the browser (onnxruntime-web, WASM); no text leaves the device.
- Website only: spelling suggestions for abbreviations and typos (`slm → salam`, `prblem → problem`), shown as a red
  underline with suggestions, never applied automatically.

## How it works

Per-character sequence labelling. For every character a character-level **BiLSTM** (3 layers, 3.96M parameters,
trained from scratch) predicts one of three actions: **keep**, **convert** (e → ə, s → ş, ...) or **delete**
(the `h` of `sh/ch/gh`). Only actions that are possible for that character are allowed (masked argmax), so the model
can never invent letters. Training data is self-supervised: correct Azerbaijani text (Wikipedia, HPLT web text,
subtitles; 5.9M sentences) with the diacritics removed, augmented with the other typing styles and inserted
English words. Compared against a Transformer encoder, a fine-tuned ByT5-small encoder (218M) and n-gram baselines.

Deterministic layers around the model: `w → ş` before it; protected spans and an 18k-word English guard after it.

Full design: [`docs/superpowers/specs/2026-11-25-xettat-design.md`](docs/superpowers/specs/2026-11-25-xettat-design.md),
all numbers with dates and commands: [`docs/RESULTS_LOG.md`](docs/RESULTS_LOG.md).

## Results (held-out test sets, evaluated once)

| Model | Word / sentence acc., Wikipedia | Web (HPLT) | Subtitles | Real messages | Other writing styles* | CPU ms/sent. |
|---|---|---|---|---|---|---|
| Word-frequency baseline | 96.05 / 67.4 | – | – | – | – | – |
| Bigram baseline | 96.66 / 71.9 | – | – | – | – | – |
| ByT5-small encoder (218M) | 98.68 / 88.4 | 98.71 | 98.36 | 97.27 | 58.5–81.6 | 683 |
| Char Transformer (4.9M) | 98.63 / 87.9 | 98.57 | 98.21 | 96.61 | 58.5–81.6 | 21 |
| Char BiLSTM, Wikipedia only (3.96M) | **98.75 / 89.0** | 98.69 | 98.45 | 97.01 | 58.5–81.7 | 44 |
| **Char BiLSTM, final (`bilstm_v2`)** | 98.50 / 87.2 | 98.81 | 99.01 | **98.31** | **97.5–98.5** | 44 (PyTorch), 5.4 (ONNX int8) |

\* word accuracy on the sh/ch/gh, a-for-ə and mixed test sets. The final model also breaks 0% of inserted English
words (others 5.2–5.7%). All test numbers, per domain and style: [`docs/RESULTS_LOG.md`](docs/RESULTS_LOG.md).

## Repository

| Path | What |
|---|---|
| `src/xettat/` | data preparation, models, training, evaluation, export, ONNX restorer |
| `configs/` | model and training configs (one per run) |
| `slurm/` | jobs for the GPU server (data, training, evaluation, final test) |
| `extension/` | the browser extension (Manifest V3) |
| `web/` | the website (static, deployed on Vercel) |
| `serve/`, `Dockerfile` | the HTTP API |
| `scripts/` | export/packaging, lexicon and guard builders, `reproduce.sh` |
| `tests/`, `web/tests/` | Python and JavaScript tests |
| `docs/` | design, results log, server guide, store listing |

## Setup

```bash
git clone https://github.com/Hasanov57/Xettat.git && cd Xettat
bash scripts/setup_server.sh        # torch + requirements + editable install (GPU server)
pytest -q                           # Python tests
cd web && node --test tests/*.test.mjs   # JavaScript tests (core, extension, website)
```

## Data, training, reproduction

**One command, from a clean checkout** (CPU is enough, no checkpoints needed):

```bash
pip install -r requirements.txt && pip install -e .
bash scripts/reproduce.sh
```

Without the team's checkpoints, `reproduce.sh` downloads the Azerbaijani Wikipedia dump (`wikimedia/wikipedia`,
`20231101.az`, via Hugging Face `datasets`), rebuilds the seeded document-level split, evaluates the shipped int8 model
in `web/model/` on the held-out Wikipedia test set (36,890 sentences) and on the 66 real messages in
`data/real_test/`, and checks the result against the committed numbers in `runs/bilstm_v2_shipped/`
(98.51% / 87.12% and 98.44% / 84.85% word / sentence accuracy).

**Every table in the paper** (on the course server, where the checkpoints are in `/data/teams/team14/checkpoints`):
the same `bash scripts/reproduce.sh` also prepares HPLT 2.0 (`HPLT/HPLT2.0_cleaned`, `azj_Latn`, first 3 shards) and
OpenSubtitles (OPUS v2024) if missing, merges them leak-free, evaluates every model in `runs/HEADLINE` on all test
sets and writes `report/tables/results.md`. To retrain instead of using a checkpoint:

```bash
python -m xettat.data.prepare --source wiki --out data/processed --seed 42      # + hplt, opensubs, mix
sbatch slurm/train.sbatch configs/bilstm_v2.yaml bilstm_v2                       # or: python -m xettat.train --config ... --run-id ...
```

Tracked runs: every run's config, metric log (`metrics.jsonl`), final results and error samples are in `runs/`, Slurm
logs in `logs/`. Server walkthrough (Azerbaijani): [`docs/SERVER_GUIDE_AZ.md`](docs/SERVER_GUIDE_AZ.md).

## API (Docker)

Self-contained CPU image with the int8 ONNX model inside (no GPU, no checkpoints needed). Built and smoke-tested on
every change by GitHub Actions (`.github/workflows/docker.yml`).

```bash
docker build -t xettat .
docker run -p 8000:8000 xettat
curl -X POST localhost:8000/restore -H 'Content-Type: application/json' -d '{"text": "uzumun suyu uzume sicradi"}'
# {"text":"üzümün suyu üzümə sıçradı","changed":9,"ms":...}
```

Endpoints: `POST /restore`, `POST /restore/batch` (up to 64 texts), `GET /health`; interactive docs at `/docs`.

## Limitations

- General spelling correction is not the model's job; the website's suggestions are a frequency-list heuristic.
- Rare foreign words or brands written with `w` and missing from the English guard can be turned into `ş`.
- Remaining model errors are genuinely ambiguous pairs (`yeni/yəni`) and English stems with Azerbaijani suffixes
  (`teammatelere`).

## Data and licences

Azerbaijani Wikipedia (`wikimedia/wikipedia`, CC BY-SA 4.0), HPLT 2.0 cleaned (`azj_Latn`) and OpenSubtitles v2024
(OPUS), each under the terms on its dataset page. Only derived statistics (models, a word-frequency list) are shipped. Font: Inter (SIL OFL 1.1). Privacy: [`PRIVACY.md`](PRIVACY.md).
