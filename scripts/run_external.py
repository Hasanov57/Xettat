"""Score an external Azerbaijani de-ASCII-fier on our evaluation sets (fair comparison, same metric code).

    pip install aztext            # or: huggingface-cli download kamaalg/aztext --local-dir third_party/aztext
    python scripts/run_external.py --tool aztext --out runs/ext_aztext \
        --tsv data/variants/val_std.tsv data/variants/val_digraph.tsv ... --wiki-val data/processed/val.txt
"""

from __future__ import annotations

import argparse
import importlib
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from xettat.data.io import load_split  # noqa: E402
from xettat.metrics import score  # noqa: E402
from xettat.text import strip  # noqa: E402


def load_tool(name: str):
    if name == "aztext":
        sys.path.insert(0, str(ROOT / "third_party" / "aztext"))
        mod = importlib.import_module("aztext")
        return mod.deasciify
    raise SystemExit(f"unknown tool {name}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tool", default="aztext")
    ap.add_argument("--out", required=True)
    ap.add_argument("--tsv", nargs="*", default=[])
    ap.add_argument("--wiki-val", default=None)
    ap.add_argument("--n", type=int, default=None, help="limit sentences per set")
    args = ap.parse_args()
    fn = load_tool(args.tool)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    sets = []
    if args.wiki_val:
        t = [l for l in Path(args.wiki_val).read_text(encoding="utf-8").splitlines() if l.strip()]
        sets.append(("val", [strip(x) for x in t], t))
    for p in args.tsv:
        i, t = load_split(Path("."), "val", Path("."), p)
        sets.append((f"val_var_{Path(p).stem.split('_', 1)[1]}", i, t))
    for name, inputs, targets in sets:
        if args.n:
            inputs, targets = inputs[: args.n], targets[: args.n]
        t0 = time.perf_counter()
        preds = []
        for x in inputs:
            try:
                preds.append(fn(x))
            except Exception:  # an external tool crashing on a sentence counts as "no change"
                preds.append(x)
        m = score(inputs, preds, targets)
        m["latency_ms_per_sentence_cpu"] = 1000 * (time.perf_counter() - t0) / max(1, len(inputs))
        m["model"] = args.tool
        (out / f"final_{name}.json").write_text(json.dumps(m, ensure_ascii=False, indent=2))
        print(f"{args.tool} {name:20s} word={m['word_acc']:.4f} sent={m['sentence_acc']:.4f} "
              f"en={m['english_corruption_rate']:.4f}")


if __name__ == "__main__":
    main()
