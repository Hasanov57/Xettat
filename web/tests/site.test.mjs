import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync, existsSync } from "node:fs";
import { join } from "node:path";

const WEB = new URL("../", import.meta.url).pathname;
const html = readFileSync(join(WEB, "index.html"), "utf8");

test("local assets referenced by index.html exist", () => {
  for (const [, ref] of html.matchAll(/(?:src|href)="([^"#:]+)"/g)) {
    if (ref.startsWith("model/") || ref.startsWith("vendor/") || ref.startsWith("download/")) continue; // build outputs
    assert.ok(existsSync(join(WEB, ref)), ref);
  }
});

test("page is Azerbaijani and has the demo controls", () => {
  assert.match(html, /<html lang="az">/);
  for (const id of ["input", "output", "restore", "status"]) assert.match(html, new RegExp(`id="${id}"`));
});

test("diff marks only changed characters", async () => {
  const { diffSegments } = await import("../app-diff.js");
  assert.deepEqual(diffSegments("seher", "səhər"), [
    { text: "s", changed: false }, { text: "ə", changed: true }, { text: "h", changed: false },
    { text: "ə", changed: true }, { text: "r", changed: false },
  ].reduce((acc, s) => {
    const last = acc.at(-1);
    if (last && last.changed === s.changed) last.text += s.text; else acc.push({ ...s });
    return acc;
  }, []));
  assert.deepEqual(diffSegments("", ""), []);
});

test("landing page: hero, examples, demo, features, install and a footer with the links", () => {
  for (const id of ["hero", "examples", "demo", "features", "install", "contact"]) assert.match(html, new RegExp(`id="${id}"`));
  const header = html.slice(html.indexOf("<header"), html.indexOf("</header>"));
  assert.doesNotMatch(header, /github\.com/i, "no GitHub link in the header");
  const footer = html.slice(html.indexOf("<footer"), html.indexOf("</footer>"));
  assert.match(footer, /github\.com\/Hasanov57\/Xettat/);
  assert.match(footer, /PRIVACY/);
});

test("fonts are served by the site itself (CSP allows only 'self')", () => {
  assert.doesNotMatch(html, /fonts\.googleapis|fonts\.gstatic/);
  const css = readFileSync(join(WEB, "style.css"), "utf8");
  for (const [, url] of css.matchAll(/url\("?([^")]+)"?\)/g)) assert.ok(existsSync(join(WEB, url)), url);
});

test("animations respect reduced motion", () => {
  const css = readFileSync(join(WEB, "style.css"), "utf8");
  assert.match(css, /prefers-reduced-motion/);
});

test("diff handles sh->ş style deletions (output shorter than input)", async () => {
  const { diffSegments } = await import("../app-diff.js");
  const segs = diffSegments("sheher chay", "şəhər çay");
  assert.equal(segs.map((s) => s.text).join(""), "şəhər çay");
  assert.equal(segs.filter((s) => s.changed).reduce((n, s) => n + Array.from(s.text).length, 0), 4); // ş ə ə ç
});

test("download button links to the packaged zip and install steps are listed", () => {
  assert.match(html, /href="download\/xettat-chrome\.zip"[^>]*download/);
  assert.match(html, /chrome:\/\/extensions/);
  assert.match(html, /Load unpacked/);
  const steps = html.match(/<ol class="steps">([\s\S]*?)<\/ol>/);
  assert.ok(steps, "numbered install steps");
  assert.ok((steps[1].match(/<li>/g) ?? []).length >= 4);
});

test("deploy: model, runtime and download zip are tracked by git (Vercel builds from the repo)", async () => {
  const { execSync } = await import("node:child_process");
  const tracked = execSync("git ls-files model vendor download", { cwd: WEB, encoding: "utf8" }).split("\n");
  for (const f of ["model/meta.json", "model/vocab.json", "model/model.int8.onnx", "vendor/ort.wasm.min.mjs",
    "vendor/ort-wasm-simd-threaded.mjs", "vendor/ort-wasm-simd-threaded.wasm", "download/xettat-chrome.zip"]) {
    assert.ok(tracked.includes(f), `${f} not tracked`);
  }
  assert.ok(!tracked.includes("model/model.onnx"), "fp32 model stays out of the site (int8 is the default)");
});

test("deploy: vercel.json sets a strict CSP that still allows wasm, and caches heavy assets", () => {
  const cfg = JSON.parse(readFileSync(join(WEB, "vercel.json"), "utf8"));
  const all = cfg.headers.find((h) => h.source === "/(.*)").headers;
  const csp = all.find((h) => h.key === "Content-Security-Policy").value;
  assert.match(csp, /default-src 'self'/);
  assert.match(csp, /script-src 'self' 'wasm-unsafe-eval'/);
  assert.match(csp, /frame-ancestors 'none'/);
  const heavy = cfg.headers.find((h) => /model|vendor/.test(h.source));
  assert.match(heavy.headers.find((h) => h.key === "Cache-Control").value, /max-age=\d{5,}/);
});

test("feedback link pre-fills a GitHub issue with the input and the result, trimmed", async () => {
  const { feedbackUrl } = await import("../app-diff.js");
  const u = new URL(feedbackUrl("seher", "səhər"));
  assert.equal(u.origin + u.pathname, "https://github.com/Hasanov57/Xettat/issues/new");
  assert.match(u.searchParams.get("body"), /seher[\s\S]*səhər/);
  assert.ok(feedbackUrl("a".repeat(5000), "b".repeat(5000)).length < 4000);
});

test("runs merge restored letters with spelling marks", async () => {
  const { buildRuns } = await import("../app-diff.js");
  const out = "slm səhər";
  const runs = buildRuns("slm seher", out, [{ start: 0, end: 3, word: "slm", suggestions: ["salam"] }]);
  assert.deepEqual(runs.map((r) => [r.text, r.changed, r.spell]), [
    ["slm", false, 0], [" s", false, null], ["ə", true, null], ["h", false, null], ["ə", true, null], ["r", false, null],
  ]);
  assert.equal(runs.map((r) => r.text).join(""), out);
});

test("transitions pair every input letter with what it becomes (h of sh/ch/gh becomes empty)", async () => {
  const { transitions } = await import("../app-diff.js");
  assert.deepEqual(transitions("seher", "səhər"), [["s", "s"], ["e", "ə"], ["h", "h"], ["e", "ə"], ["r", "r"]]);
  assert.deepEqual(transitions("shirin", "şirin"), [["s", "ş"], ["h", ""], ["i", "i"], ["r", "r"], ["i", "i"], ["n", "n"]]);
});

test("no store disclaimer, no course/team line; theme toggle in the header", () => {
  assert.doesNotMatch(html, /Chrome Web Store/);
  assert.doesNotMatch(html, /Komanda 14|DLE-AI/);
  const header = html.slice(html.indexOf("<header"), html.indexOf("</header>"));
  assert.match(header, /id="theme-toggle"/);
  assert.match(html, /<script src="theme\.js"><\/script>/, "theme is set before first paint (external script: CSP has no 'unsafe-inline')");
});

test("no inline style attributes (blocked by the CSP's style-src 'self')", () => {
  assert.doesNotMatch(html, /\sstyle="/);
});
