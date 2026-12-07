# Xəttat website

Static site, no build step: `index.html`, `style.css`, `app.js`, shared core in `shared/`.
The int8 model (`model/`), onnxruntime-web (`vendor/`) and the extension zip (`download/`) are committed,
so the folder is deployable as it is.

## Deploy (Vercel)

Import the GitHub repo in Vercel, set **Root Directory** to `web`, Framework Preset **Other**, leave the build
command empty, deploy. `vercel.json` sets the security headers (CSP with `'wasm-unsafe-eval'` only) and caching.

## Updating after a new model or extension version

```bash
python scripts/pack_extension.py --model exported/<run>        # refreshes extension/ and web/ model + vendor
python scripts/build_store_package.py --site web               # refreshes web/download/xettat-chrome.zip
```

## Local preview

```bash
cd web && python -m http.server 8000   # open http://localhost:8000
```
