"""Evaluating the shipped int8 ONNX model (the product as users get it) with the same metrics and file layout."""
import json
from pathlib import Path

import pytest

pytest.importorskip("onnxruntime")
MODEL = Path(__file__).resolve().parents[1] / "web" / "model"
pytestmark = pytest.mark.skipif(not (MODEL / "model.int8.onnx").exists(), reason="web/model not present")


def test_writes_final_json_like_evaluate(tmp_path):
    from xettat.evaluate_onnx import main
    data = tmp_path / "data"
    data.mkdir()
    (data / "test.txt").write_text("üzümün suyu üzümə sıçradı\nsəhər yeməyindən sonra görüşək\nşirin çay\n", encoding="utf-8")
    m = main(["--model", str(MODEL), "--data", str(data), "--split", "test", "--out", str(tmp_path / "runs"),
              "--tag", "shipped", "--latency-n", "3"])
    f = tmp_path / "runs" / "final_test_shipped.json"
    assert f.exists() and json.loads(f.read_text())["word_acc"] == m["word_acc"] == 1.0
    assert m["a_bias"] == -1.5 and m["model_file"] == "model.int8.onnx" and m["latency_ms_per_sentence_cpu"] > 0
