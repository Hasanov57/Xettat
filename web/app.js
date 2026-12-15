import { createRestorer } from "./shared/xettat-ort.js";
import { buildRuns, feedbackUrl } from "./app-diff.js";
import { createSpeller } from "./shared/xettat-spell.js";

const $ = (id) => document.getElementById(id);
const input = $("input");
const output = $("output");
const button = $("restore");
const status = $("status");
let restorer = null;
let speller = null; // optional: spelling suggestions appear only if shared/az-lexicon.tsv is deployed
let state = null; // { src, out } of the last restoration; accepted suggestions edit state.out
const menu = $("spell-menu");

function setStatus(text, kind = "") {
  status.textContent = text;
  status.dataset.kind = kind;
}

function render() {
  const { src, out } = state;
  const marks = speller ? speller.check(out) : [];
  const runs = buildRuns(src, out, marks);
  output.replaceChildren(
    ...runs.map((r) => {
      if (r.spell !== null) {
        const b = document.createElement("button");
        b.type = "button";
        b.className = "sp";
        b.textContent = r.text;
        b.title = "Bəlkə: " + marks[r.spell].suggestions.join(", ");
        b.addEventListener("click", () => openMenu(b, marks[r.spell]));
        return b;
      }
      if (!r.changed) return document.createTextNode(r.text);
      const m = document.createElement("mark");
      m.textContent = r.text;
      return m;
    }),
  );
  $("report").href = feedbackUrl(src, out);
  $("report").hidden = false;
}

function showResult(src, out) {
  state = { src, out };
  render();
  const n = buildRuns(src, out).filter((r) => r.changed).reduce((k, r) => k + Array.from(r.text).length, 0);
  const s = output.querySelectorAll(".sp").length;
  const parts = [n ? `${n} hərf düzəldildi` : "Hərf düzəlişi lazım olmadı"];
  if (s) parts.push(`${s} söz yoxlanmalıdır`);
  setStatus(parts.join(", "), "ok");
}

function closeMenu() {
  menu.hidden = true;
  menu.replaceChildren();
}

function openMenu(anchor, mark) {
  closeMenu();
  const choose = (text) => {
    state.out = state.out.slice(0, mark.start) + text + state.out.slice(mark.end);
    closeMenu();
    render();
  };
  for (const s of mark.suggestions) {
    const b = document.createElement("button");
    b.type = "button";
    b.textContent = s;
    b.addEventListener("click", () => choose(s));
    menu.append(b);
  }
  const keep = document.createElement("button");
  keep.type = "button";
  keep.className = "keep";
  keep.textContent = "Olduğu kimi saxla";
  keep.addEventListener("click", () => {
    speller.ignore(mark.word);
    closeMenu();
    render();
  });
  menu.append(keep);
  const r = anchor.getBoundingClientRect();
  menu.style.left = `${r.left + scrollX}px`;
  menu.style.top = `${r.bottom + scrollY + 6}px`;
  menu.hidden = false;
  menu.querySelector("button").focus();
}

document.addEventListener("click", (e) => {
  if (!menu.hidden && !menu.contains(e.target) && !e.target.classList.contains("sp")) closeMenu();
});
document.addEventListener("keydown", (e) => e.key === "Escape" && closeMenu());

async function loadSpeller() {
  try {
    const r = await fetch("shared/az-lexicon.tsv");
    if (!r.ok) return;
    const english = await fetch("shared/english-guard.txt").then((x) => (x.ok ? x.text() : ""));
    speller = createSpeller(await r.text(), { english: new Set(english.split(/\s+/).filter(Boolean)) });
    if (state) render();
  } catch (e) {
    console.warn(e);
  }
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
    showResult(input.value, await restorer.restore(input.value));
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
  await navigator.clipboard.writeText(state?.out ?? input.value);
  $("copy").textContent = "Kopyalandı";
  setTimeout(() => ($("copy").textContent = "Kopyala"), 1500);
});

load();
loadSpeller();
