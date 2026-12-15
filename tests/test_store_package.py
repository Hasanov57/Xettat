import re
import json
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _fake_ext(tmp_path):
    ext = tmp_path / "extension"
    for rel, content in {
        "manifest.json": json.dumps({"manifest_version": 3, "name": "X", "version": "1.0.0",
                                     "description": "d" * 50, "icons": {"128": "icons/icon128.png"}}),
        "background.js": "", "content.js": "", "offscreen.html": "", "offscreen.js": "", "popup.html": "",
        "popup.js": "", "styles.css": "", "icons/icon128.png": "png", "shared/xettat-core.js": "",
        "shared/xettat-ort.js": "", "shared/english-guard.txt": "curve\n",
        "model/meta.json": json.dumps({"default_file": "model.int8.onnx"}), "model/model.int8.onnx": "x",
        "model/model.onnx": "BIG", "model/vocab.json": "[]", "vendor/ort.wasm.min.mjs": "",
        "vendor/ort-wasm-simd-threaded.wasm": "w", "vendor/ort-wasm-simd-threaded.mjs": "", "vendor/VERSION": "1",
        "README.md": "dev notes", "options.html": "stale",
    }.items():
        p = ext / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content)
    return ext


def test_store_zip_contains_only_runtime_files(tmp_path):
    ext = _fake_ext(tmp_path)
    out = tmp_path / "dist"
    subprocess.run([sys.executable, str(ROOT / "scripts" / "build_store_package.py"), "--extension", str(ext),
                    "--out", str(out)], check=True)
    zips = list(out.glob("xettat-chrome-*.zip"))
    assert len(zips) == 1 and zips[0].name == "xettat-chrome-1.0.0.zip"
    names = set(zipfile.ZipFile(zips[0]).namelist())
    assert "manifest.json" in names  # manifest at the zip root
    assert "model/model.int8.onnx" in names and "model/model.onnx" not in names  # only the file meta uses
    assert "README.md" not in names and "options.html" not in names  # dev notes / stale files excluded
    assert "shared/english-guard.txt" in names and "vendor/ort-wasm-simd-threaded.wasm" in names


def test_store_zip_fails_without_model(tmp_path):
    ext = _fake_ext(tmp_path)
    (ext / "model" / "model.int8.onnx").unlink()
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "build_store_package.py"), "--extension", str(ext),
                        "--out", str(tmp_path / "d")], capture_output=True, text=True)
    assert r.returncode != 0 and "model.int8.onnx" in (r.stderr + r.stdout)


def test_real_manifest_store_limits():
    m = json.loads((ROOT / "extension" / "manifest.json").read_text(encoding="utf-8"))
    assert len(m["name"]) <= 75 and len(m.get("short_name", "")) <= 12
    assert len(m["description"]) <= 132
    assert re.fullmatch(r"\d+\.\d+\.\d+", m["version"])
    assert "minimum_chrome_version" in m


def test_site_copy_has_stable_name(tmp_path):
    ext = _fake_ext(tmp_path)
    site = tmp_path / "web"
    subprocess.run([sys.executable, str(ROOT / "scripts" / "build_store_package.py"), "--extension", str(ext),
                    "--out", str(tmp_path / "dist"), "--site", str(site)], check=True)
    z = site / "download" / "xettat-chrome.zip"  # the website links to this fixed name
    assert z.is_file()
    assert "manifest.json" in zipfile.ZipFile(z).namelist()
