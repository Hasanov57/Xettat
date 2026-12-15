"""Evaluate the shipped ONNX model (int8, a_bias from its meta.json): the product exactly as the extension, the website
and the Docker API run it. Same metrics and output layout as xettat.evaluate; needs no torch.

    python -m xettat.evaluate_onnx --model web/model --data data/processed --split test --out runs/bilstm_v2_shipped
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

from xettat.data.io import load_split
from xettat.metrics import score
from xettat.onnx_restorer import OnnxRestorer


def main(argv: list[str] | None = None) -> dict:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="web/model", help="folder with meta.json, vocab.json and the .onnx file")
    ap.add_argument("--data", default="data/processed")
    ap.add_argument("--split", default="test", choices=["val", "test", "real"])
    ap.add_argument("--real", default="data/real_test/real_test.tsv")
    ap.add_argument("--tsv", default=None)
    ap.add_argument("--out", required=True)
    ap.add_argument("--tag", default="")
    ap.add_argument("--latency-n", type=int, default=200)
    args = ap.parse_args(argv)

    inputs, targets = load_split(Path(args.data), args.split, Path(args.real), args.tsv)
    r = OnnxRestorer(args.model, threads=1)
    preds = [r.restore(x) for x in inputs]
    m = score(inputs, preds, targets)
    sample = inputs[: args.latency_n] or ["salam"]
    t0 = time.perf_counter()
    for x in sample:
        r.restore(x)
    m["latency_ms_per_sentence_cpu"] = 1000 * (time.perf_counter() - t0) / len(sample)
    f = Path(args.model) / r.meta.get("default_file", "model.int8.onnx")
    m.update(model_file=f.name, model_mb=f.stat().st_size / 1e6, params=r.meta.get("params"), a_bias=r.a_bias,
             split=args.split, tag=args.tag, runtime="onnxruntime CPU, 1 thread")
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    suffix = f"{args.split}_{args.tag}" if args.tag else args.split
    (out / f"final_{suffix}.json").write_text(json.dumps(m, ensure_ascii=False, indent=2))
    errors = [{"input": i, "pred": p, "target": t} for i, p, t in zip(inputs, preds, targets) if p != t][:500]
    (out / f"errors_{suffix}.jsonl").write_text("\n".join(json.dumps(e, ensure_ascii=False) for e in errors))
    print(json.dumps({k: v for k, v in m.items() if not isinstance(v, dict)}, ensure_ascii=False))
    return m


if __name__ == "__main__":
    main()
