"""Torch-free restorer on the exported ONNX model (the Docker API uses this; the browser runs the same algorithm
in web/shared/xettat-core.js). Mirrors xettat.infer.predict_texts for the v2 (3-class) scheme:
w -> ş rule, sliding windows, masked argmax over allowed actions, a-bias, protected spans and the English guard.

    r = OnnxRestorer("web/model"); r.restore("seher")  # -> "səhər"
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import onnxruntime as ort

from xettat.text import (CANDIDATES, CONVERT, KEEP, allowed_actions, apply_actions, nfc, protected_mask, w_to_sh,
                         windows)
from xettat.vocab import CharVocab

NEG = -1e9


class OnnxRestorer:
    def __init__(self, model_dir: str | Path, threads: int = 1, overlap: int = 64):
        d = Path(model_dir)
        self.meta = json.loads((d / "meta.json").read_text(encoding="utf-8"))
        self.vocab = CharVocab(json.loads((d / "vocab.json").read_text(encoding="utf-8")))
        so = ort.SessionOptions()
        so.intra_op_num_threads = threads
        self.session = ort.InferenceSession(str(d / self.meta.get("default_file", "model.int8.onnx")), so,
                                            providers=["CPUExecutionProvider"])
        self.max_len = int(self.meta.get("max_len", 512))
        self.num_classes = int(self.meta.get("num_classes", 1))
        self.a_bias = float(self.meta.get("a_bias", 0.0))
        self.threshold = float(self.meta.get("threshold", 0.5))
        self.overlap = overlap

    def _logits(self, piece: str) -> np.ndarray:
        ids = np.array([self.vocab.encode(piece)], dtype=np.int64)
        mask = np.ones(ids.shape, dtype=bool)
        return self.session.run(["logits"], {"ids": ids, "mask": mask})[0][0]  # [L] or [L, 3]

    def _actions(self, text: str, s: int, logits: np.ndarray) -> list[int]:
        L = logits.shape[0]
        if self.num_classes == 1:
            p = 1 / (1 + np.exp(-logits))
            return [CONVERT if text[s + i] in CANDIDATES and p[i] > self.threshold else KEEP for i in range(L)]
        row = logits.astype(np.float64).copy()
        for i in range(L):
            if text[s + i] in "aA":
                row[i, CONVERT] += self.a_bias
            ok = allowed_actions(text, s + i) | {KEEP}
            for a in range(3):
                if a not in ok:
                    row[i, a] = NEG
        return row.argmax(-1).tolist()

    def restore_line(self, line: str) -> str:
        text = w_to_sh(line)
        if not text.strip():
            return text
        actions = [KEEP] * len(text)
        best = [-1] * len(text)
        for s, e in windows(len(text), self.max_len, min(self.overlap, self.max_len // 2)):
            acts = self._actions(text, s, self._logits(text[s:e]))
            L = e - s
            for i in range(L):
                m = min(i, L - 1 - i)
                if m > best[s + i]:
                    best[s + i], actions[s + i] = m, acts[i]
        return apply_actions(text, actions, protected_mask(text))

    def restore(self, text: str) -> str:
        return "\n".join(self.restore_line(l) for l in nfc(text).split("\n"))
