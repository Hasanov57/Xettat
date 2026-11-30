import { createRestorer } from "./shared/xettat-ort.js";
import { diffSegments } from "./app-diff.js";

const $ = (id) => document.getElementById(id);
const input = $("input");
const output = $("output");
const button = $("restore");
const status = $("status");
let restorer = null;

function setStatus(text, kind = "") {
  status.textContent = text;
  status.dataset.kind = kind;
}

function render(src, out) {
  output.replaceChildren(
    ...diffSegments(src, out).map((s) => {
      if (!s.changed) return document.createTextNode(s.text);
      const m = document.createElement("mark");
      m.textContent = s.text;
      return m;
    }),
  );
  const n = diffSegments(src, out).filter((s) => s.changed).reduce((k, s) => k + Array.from(s.text).length, 0);
  setStatus(n ? `${n} hərf düzəldildi` : "Dəyişiklik lazım olmadı", "ok");
}

async function load() {
  setStatus("Yüklənir…");
  try {
    const ort = await import("./vendor/ort.wasm.min.mjs");
    ort.env.wasm.wasmPaths = new URL("vendor/", location.href).href;
    restorer = await createRestorer({ ort, baseUrl: "model/" });
    button.disabled = false;
    setStatus("");
  } catch (e) {
    setStatus("Demo hazırda əlçatan deyil", "err");
    console.warn(e);
  }
}

button.addEventListener("click", async () => {
  if (!restorer || !input.value.trim()) return;
  button.disabled = true;
  const out = await restorer.restore(input.value);
  render(input.value, out);

  button.disabled = false;
});

input.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) button.click();
});


$("copy").addEventListener("click", async () => {
  await navigator.clipboard.writeText(output.textContent || input.value);
  $("copy").textContent = "Kopyalandı";
  setTimeout(() => ($("copy").textContent = "Kopyala"), 1500);
});

load();
