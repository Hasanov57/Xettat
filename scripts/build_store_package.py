"""Build the Chrome Web Store upload zip from extension/ (runtime files only).

    python scripts/build_store_package.py              # -> dist/xettat-chrome-<version>.zip
    python scripts/build_store_package.py --site web   # also -> web/download/xettat-chrome.zip (site download)

Includes exactly what the extension loads at runtime: manifest, scripts, popup, icons, shared JS + English
guard, the model file named in model/meta.json (+ vocab, meta) and onnxruntime-web. Dev notes, stale files and
unused model variants are left out. Fails loudly if a required file is missing.
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CODE = ["manifest.json", "background.js", "content.js", "offscreen.html", "offscreen.js", "popup.html",
        "popup.js", "styles.css", "shared/xettat-core.js", "shared/xettat-ort.js", "shared/english-guard.txt"]
VENDOR = ["vendor/ort.wasm.min.mjs", "vendor/ort-wasm-simd-threaded.mjs", "vendor/ort-wasm-simd-threaded.wasm"]


def main(argv=None) -> Path:
    ap = argparse.ArgumentParser()
    ap.add_argument("--extension", default=str(ROOT / "extension"))
    ap.add_argument("--out", default=str(ROOT / "dist"))
    ap.add_argument("--site", help="website folder: also copy the zip to <site>/download/xettat-chrome.zip")
    args = ap.parse_args(argv)
    ext = Path(args.extension)

    manifest = json.loads((ext / "manifest.json").read_text(encoding="utf-8"))
    meta = json.loads((ext / "model" / "meta.json").read_text(encoding="utf-8"))
    icons = sorted({*manifest.get("icons", {}).values(), *manifest.get("action", {}).get("default_icon", {}).values()})
    files = CODE + icons + VENDOR + ["model/meta.json", "model/vocab.json", f"model/{meta.get('default_file', 'model.onnx')}"]

    missing = [f for f in files if not (ext / f).is_file()]
    if missing:
        sys.exit(f"missing files in {ext}: {', '.join(missing)}")

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    zpath = out / f"xettat-chrome-{manifest['version']}.zip"
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for f in files:
            z.write(ext / f, f)
    size = zpath.stat().st_size / 1e6
    print(f"{zpath}  ({len(files)} files, {size:.1f} MB)")
    if args.site:
        dl = Path(args.site) / "download"
        dl.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(zpath, dl / "xettat-chrome.zip")
        print(f"{dl / 'xettat-chrome.zip'}  (website download)")
    return zpath


if __name__ == "__main__":
    main()
