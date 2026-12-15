"""Xəttat HTTP API (Track 3 deployment): the same int8 ONNX model the extension runs, served on CPU.

    MODEL_DIR=web/model uvicorn serve.app:app --host 0.0.0.0 --port 8000      # local
    docker build -t xettat . && docker run -p 8000:8000 xettat                # container (model inside)

    curl -X POST localhost:8000/restore -H 'Content-Type: application/json' -d '{"text": "seher"}'
"""

from __future__ import annotations

import os
import threading
import time
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from xettat.onnx_restorer import OnnxRestorer

MAX_CHARS = 20_000
MAX_BATCH = 64
MODEL_DIR = Path(os.environ.get("MODEL_DIR", Path(__file__).resolve().parents[1] / "web" / "model"))

app = FastAPI(title="Xəttat API", version="1.1.0",
              description="Azerbaijani letter restoration for text typed on an English keyboard: seher → səhər")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["GET", "POST"], allow_headers=["*"])

_model: OnnxRestorer | None = None
_lock = threading.Lock()


def model() -> OnnxRestorer:
    global _model
    with _lock:
        if _model is None:
            if not (MODEL_DIR / "meta.json").exists():
                raise HTTPException(503, f"Model not found in {MODEL_DIR} (set MODEL_DIR)")
            _model = OnnxRestorer(MODEL_DIR, threads=int(os.environ.get("THREADS", "1")))
    return _model


class RestoreIn(BaseModel):
    text: str = Field(examples=["uzumun suyu uzume sicradi"])


class RestoreOut(BaseModel):
    text: str
    changed: int = Field(description="characters that differ from the input")
    ms: float


class BatchIn(BaseModel):
    texts: list[str]


class BatchOut(BaseModel):
    texts: list[str]
    ms: float


def _changed(a: str, b: str) -> int:
    return sum(x != y for x, y in zip(a, b)) + abs(len(a) - len(b))


@app.get("/health")
def health() -> dict:
    m = model()
    return {"status": "ok", "model": m.meta.get("model_type"), "scheme": m.meta.get("scheme"),
            "params": m.meta.get("params"), "file": m.meta.get("default_file")}


@app.post("/restore", response_model=RestoreOut)
def restore(body: RestoreIn) -> RestoreOut:
    if len(body.text) > MAX_CHARS:
        raise HTTPException(413, f"Text too long: max {MAX_CHARS} characters")
    m = model()
    t0 = time.perf_counter()
    out = m.restore(body.text)
    return RestoreOut(text=out, changed=_changed(body.text, out), ms=round(1000 * (time.perf_counter() - t0), 2))


@app.post("/restore/batch", response_model=BatchOut)
def restore_batch(body: BatchIn) -> BatchOut:
    if len(body.texts) > MAX_BATCH or sum(map(len, body.texts)) > MAX_CHARS:
        raise HTTPException(413, f"Batch too large: max {MAX_BATCH} texts and {MAX_CHARS} characters in total")
    m = model()
    t0 = time.perf_counter()
    outs = [m.restore(t) for t in body.texts]
    return BatchOut(texts=outs, ms=round(1000 * (time.perf_counter() - t0), 2))
