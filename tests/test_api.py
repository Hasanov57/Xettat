"""HTTP API on the shipped int8 ONNX model (runs where fastapi + onnxruntime are installed, e.g. in the Docker CI)."""
from pathlib import Path

import pytest

pytest.importorskip("fastapi")
pytest.importorskip("httpx")
pytest.importorskip("onnxruntime")
MODEL = Path(__file__).resolve().parents[1] / "web" / "model"
pytestmark = pytest.mark.skipif(not (MODEL / "meta.json").exists(), reason="web/model not present")


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv("MODEL_DIR", str(MODEL))
    import importlib

    from fastapi.testclient import TestClient

    import serve.app as app_mod

    importlib.reload(app_mod)
    return TestClient(app_mod.app)


def test_health(client):
    body = client.get("/health").json()
    assert body["status"] == "ok" and body["scheme"] == "v2"


def test_restore(client):
    body = client.post("/restore", json={"text": "uzumun suyu uzume sicradi"}).json()
    assert body["text"] == "üzümün suyu üzümə sıçradı" and body["changed"] == 9 and body["ms"] >= 0


def test_digraph_w_and_protected(client):
    body = client.post("/restore", json={"text": "shirin chay, awagida samir@mail.az"}).json()
    assert body["text"] == "şirin çay, aşağıda samir@mail.az"


def test_batch_and_limits(client):
    assert client.post("/restore/batch", json={"texts": ["seher yemeyi", "cay icek?"]}).json()["texts"] == \
        ["səhər yeməyi", "çay içək?"]
    assert client.post("/restore", json={"text": "a" * 20_001}).status_code == 413
