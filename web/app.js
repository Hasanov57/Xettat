import { createRestorer } from "./shared/xettat-ort.js";
import { diffSegments, feedbackUrl } from "./app-diff.js";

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
  $("report").href = feedbackUrl(src, out);
  $("report").hidden = false;
}

async function load() {
  setStatus("Model yüklənir…");
  $("retry").hidden = true;
  try {
    const ort = await import("./vendor/ort.wasm.min.mjs");
    ort.env.wasm.wasmPaths = new URL("vendor/", location.href).href;
    restorer = await createRestorer({ ort, baseUrl: "model/" });
    button.disabled = false;
    setStatus("");
  } catch (e) {
    setStatus("Model yüklənmədi. İnternet bağlantısını yoxlayın.", "err");
    $("retry").hidden = false;
    console.warn(e);
  }
}

button.addEventListener("click", async () => {
  if (!restorer || !input.value.trim()) return;
  button.disabled = true;
  try {
    render(input.value, await restorer.restore(input.value));
  } catch (e) {
    setStatus("Düzəltmək alınmadı, yenidən cəhd edin", "err");
    console.warn(e);
  } finally {
    button.disabled = false;
  }
});

$("retry").addEventListener("click", load);
input.addEventListener("input", () => ($("report").hidden = true));

input.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) button.click();
});


$("copy").addEventListener("click", async () => {
  await navigator.clipboard.writeText(output.textContent || input.value);
  $("copy").textContent = "Kopyalandı";
  setTimeout(() => ($("copy").textContent = "Kopyala"), 1500);
});

load();
