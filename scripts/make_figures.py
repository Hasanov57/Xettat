"""Figures for the report, drawn from the committed run results (runs/*/metrics.jsonl, runs/*/final_*.json).

    python scripts/make_figures.py            # -> report/figures/*.pdf and *.png

fig_training.pdf  validation word accuracy during training (3 panels: model families, v2 seeds, mix seeds)
fig_styles.pdf    test word accuracy per writing style: bilstm_v1 (binary) vs bilstm_v2 (3-class, final)
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / "runs"
OUT = ROOT / "report" / "figures"

# validated categorical slots 1-3 (blue, orange, aqua) on a white surface; text in neutral inks
C = ["#257de0", "#f47230", "#00b894"]
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 7.5, "axes.titlesize": 7.5, "axes.labelsize": 7.5,
    "xtick.labelsize": 6.5, "ytick.labelsize": 6.5, "axes.edgecolor": INK2, "axes.labelcolor": INK,
    "xtick.color": INK2, "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "axes.axisbelow": True, "grid.color": GRID, "grid.linewidth": 0.6,
    "pdf.fonttype": 42, "savefig.dpi": 300,
})


def curve(run: str) -> tuple[list[int], list[float], int]:
    cfg = (RUNS / run / "config.yaml").read_text()
    batch = int(next(l.split(":")[1] for l in cfg.splitlines() if l.strip().startswith("batch_size")))
    steps, acc = [], []
    for line in (RUNS / run / "metrics.jsonl").read_text().splitlines():
        r = json.loads(line)
        if "val_word_acc" in r:
            steps.append(r["step"])
            acc.append(100 * r["val_word_acc"])
    return steps, acc, batch


def panel(ax, runs: list[tuple[str, str]], title: str, x_sentences: bool, ylim: tuple[float, float]) -> None:
    for (run, label), color in zip(runs, C):
        steps, acc, batch = curve(run)
        x = [s * batch / 1e6 for s in steps] if x_sentences else [s / 1000 for s in steps]
        ax.plot(x, acc, color=color, linewidth=1.4, label=label)
        best = max(range(len(acc)), key=acc.__getitem__)
        ax.plot([x[best]], [acc[best]], "o", color=color, markersize=3.2, markeredgecolor="white",
                markeredgewidth=0.8)
    ax.set_title(title, color=INK, loc="left", pad=3)
    ax.set_xlabel("training sentences seen (millions)" if x_sentences else "training steps (thousands)")
    ax.set_ylim(*ylim)
    ax.legend(frameon=False, loc="lower right", fontsize=6.3, handlelength=1.4)


def fig_training() -> None:
    fig, axes = plt.subplots(1, 3, figsize=(7.16, 2.05), constrained_layout=True)
    panel(axes[0], [("bilstm_v1", "BiLSTM 3.96M"), ("transformer_v1", "Transformer 4.9M"),
                    ("byt5_v1", "ByT5 217.7M (2k-sent. val)")],
          "(a) Model families (Wikipedia val)", True, (96.0, 99.3))
    panel(axes[1], [("bilstm_v2", "seed 42 (final)"), ("bilstm_v2_s43", "seed 43"), ("bilstm_v2_s44", "seed 44")],
          "(b) bilstm_v2: three seeds", False, (96.0, 99.3))
    panel(axes[2], [("bilstm_mix", "seed 42"), ("bilstm_mix_s43", "seed 43"), ("bilstm_mix_s44", "seed 44")],
          "(c) bilstm_mix: three seeds", False, (96.0, 99.3))
    axes[0].set_ylabel("validation word accuracy (%)")
    for ext in ("pdf", "png"):
        fig.savefig(OUT / f"fig_training.{ext}")
    plt.close(fig)


def fig_styles() -> None:
    sets = [("var_std", "standard"), ("var_digraph", "sh/ch/gh"), ("var_a", "a for ə"), ("var_mixed", "mixed"),
            ("var_english", "+English"), ("real_user", "real msgs")]

    def acc(run: str, tag: str) -> float:
        f = RUNS / run / (f"final_real_{tag}.json" if tag == "real_user" else f"final_test_{tag}.json")
        return 100 * json.loads(f.read_text())["word_acc"]

    a = [acc("bilstm_v1", t) for t, _ in sets]
    b = [acc("bilstm_v2", t) for t, _ in sets]
    fig, ax = plt.subplots(figsize=(3.5, 2.05), constrained_layout=True)
    w = 0.38
    xs = range(len(sets))
    ax.bar([x - w / 2 - 0.01 for x in xs], a, width=w, color=C[0], label="bilstm_v1 (binary)")
    ax.bar([x + w / 2 + 0.01 for x in xs], b, width=w, color=C[1], label="bilstm_v2 (3-class, final)")
    for x, (va, vb) in enumerate(zip(a, b)):
        if vb - va > 1:  # label only where the gap matters
            ax.text(x - w / 2, va + 1, f"{va:.0f}", ha="center", va="bottom", fontsize=6, color=INK2)
            ax.text(x + w / 2, vb + 1, f"{vb:.1f}", ha="center", va="bottom", fontsize=6, color=INK)
    ax.set_xticks(list(xs), [n for _, n in sets])
    ax.set_ylim(0, 110)
    ax.set_yticks([0, 20, 40, 60, 80, 100])
    ax.set_ylabel("test word accuracy (%)")
    ax.grid(axis="x", visible=False)
    ax.legend(frameon=False, loc="upper center", ncol=2, fontsize=6.3, bbox_to_anchor=(0.5, 1.13))
    for ext in ("pdf", "png"):
        fig.savefig(OUT / f"fig_styles.{ext}")
    plt.close(fig)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    fig_training()
    fig_styles()
    print("written:", *sorted(p.name for p in OUT.iterdir()))
