"""Torch-free ONNX restorer used by the Docker API. Uses the int8 model shipped with the website (web/model)."""
from pathlib import Path

import pytest

pytest.importorskip("onnxruntime")
MODEL = Path(__file__).resolve().parents[1] / "web" / "model"
pytestmark = pytest.mark.skipif(not (MODEL / "model.int8.onnx").exists(), reason="web/model not present")

# outputs of the same model in the browser (checked on the website demo)
CASES = {
    "uzumun suyu uzume sicradi": "üzümün suyu üzümə sıçradı",
    "seher yemeyinden sonra gorusek": "səhər yeməyindən sonra görüşək",
    "seherin merkezi": "şəhərin mərkəzi",
    "bu gun shirin bir xeber eshitdim": "bu gün şirin bir xəbər eşitdim",
    "meeting-den sonra sene yazaram": "meeting-dən sonra sənə yazaram",
    "manim adim Samirdir": "mənim adım Samirdir",
    "emailimi yoxla: samir@mail.az": "emailimi yoxla: samir@mail.az",
    "awagidaki iwler": "aşağıdakı işlər",
}


@pytest.fixture(scope="module")
def r():
    from xettat.onnx_restorer import OnnxRestorer
    return OnnxRestorer(MODEL)


def test_matches_browser_outputs(r):
    for src, want in CASES.items():
        assert r.restore(src) == want, src


def test_multiline_and_empty(r):
    assert r.restore("") == ""
    assert r.restore("cay icek?\n\nseher yemeyi") == "çay içək?\n\nsəhər yeməyi"


def test_long_text_uses_windows(r):
    text = " ".join(["seher yemeyinden sonra gorusek"] * 40)  # > max_len characters
    out = r.restore(text)
    assert len(text) > r.max_len and out == " ".join(["səhər yeməyindən sonra görüşək"] * 40)


def test_does_not_import_torch():
    import os, subprocess, sys
    code = "import sys; import xettat.onnx_restorer; assert 'torch' not in sys.modules"
    env = {**os.environ, "PYTHONPATH": str(Path(__file__).resolve().parents[1] / "src")}
    subprocess.run([sys.executable, "-c", code], check=True, env=env)
