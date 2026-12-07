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

test("page is minimal: no long explainer sections, no example chips, no web fonts", () => {
  assert.doesNotMatch(html, /data-example/);
  assert.doesNotMatch(html, /Necə işləyir/);
  assert.doesNotMatch(html, /fonts\.googleapis/);
  assert.doesNotMatch(html, /Vikipediya/);
  const sections = html.match(/<section\b/g) ?? [];
  assert.ok(sections.length <= 2, `at most 2 sections, got ${sections.length}`);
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
