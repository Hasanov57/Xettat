import test from "node:test";
import assert from "node:assert/strict";
import { createSpeller } from "../shared/xettat-spell.js";

// tiny frequency list in the format scripts/build_lexicon.py writes
const LEX = [
  ["salam", 90000], ["necəsən", 4000], ["təşəkkür", 8000], ["sağol", 3000], ["kitab", 20000], ["kitabı", 9000],
  ["bu", 500000], ["gün", 60000], ["görüşək", 2500], ["sabah", 30000], ["səhər", 25000], ["slayd", 40],
  ["kaş", 900], ["meeting", 300],
].map(([w, c]) => `${w}\t${c}`).join("\n");
const sp = createSpeller(LEX, { english: new Set(["meeting", "share"]) });
const words = (text) => sp.check(text).map((m) => [m.word, m.suggestions[0]]);

test("abbreviations by consonant skeleton: slm, ncsn, tşk -> full word", () => {
  assert.deepEqual(sp.suggest("slm"), ["salam"]);
  assert.deepEqual(sp.suggest("ncsn"), ["necəsən"]);
  assert.equal(sp.suggest("tşkr")[0], "təşəkkür");
});

test("one-letter typos: slam, kitba, sagol", () => {
  assert.equal(sp.suggest("slam")[0], "salam");
  assert.equal(sp.suggest("kitba")[0], "kitab");
  assert.equal(sp.suggest("sagol")[0], "sağol");
});

test("known words, English words and unfixable words are not flagged", () => {
  assert.deepEqual(words("salam bu gün kitab"), []);
  assert.deepEqual(words("meeting share"), []);
  assert.deepEqual(words("qwrtzx"), []); // nothing close: no underline without a suggestion
});

test("check returns positions in the text, keeps the user's capitalisation", () => {
  const text = "Slm, ncsn? Sabah görüşək";
  const m = sp.check(text);
  assert.deepEqual(m.map((x) => [x.word, x.suggestions[0]]), [["Slm", "Salam"], ["ncsn", "necəsən"]]);
  assert.equal(text.slice(m[1].start, m[1].end), "ncsn");
});

test("acronyms, links, mentions, hashtags and words glued to digits are skipped", () => {
  assert.deepEqual(words("GPU slm.az @slm #slm https://x.com/slm 5slm"), []);
});

test("rare candidates are not suggested (avoids odd guesses)", () => {
  assert.deepEqual(sp.suggest("slyd"), []); // slayd has only 40 occurrences
});

test("ignore() stops flagging a word the user chose to keep", () => {
  const s = createSpeller(LEX);
  assert.equal(s.check("slm dost").length, 1);
  s.ignore("Slm");
  assert.deepEqual(s.check("slm dost"), []);
});

const LEX2 = [["salam", 3762], ["slam", 88], ["slm", 11], ["deyil", 66786], ["deyl", 127], ["sağol", 105], ["sagol", 9],
  ["sol", 90000], ["sel", 20000], ["sal", 15000], ["kitab", 16260], ["kitabı", 9000], ["dünən", 30000], ["gəldi", 40000], ["kaldor", 6]]
  .map(([w, c]) => `${w}\t${c}`).join("\n");
const sp2 = createSpeller(LEX2, { minFreq: 50, knownMax: 200, ratio: 10 });

test("rare spellings of a much more frequent word are flagged even if the corpus contains them", () => {
  assert.equal(sp2.suggest("slam")[0], "salam");
  assert.equal(sp2.suggest("deyl")[0], "deyil");
  assert.equal(sp2.suggest("sagol")[0], "sağol");
  assert.deepEqual(sp2.suggest("kitabı"), []); // frequent itself: never flagged
});

test("vowel-less input prefers abbreviations over short typo neighbours", () => {
  assert.equal(sp2.suggest("slm")[0], "salam");
  assert.equal(sp2.suggest("sgl")[0], "sağol");
});

test("capitalised words inside a sentence are treated as names and skipped", () => {
  assert.deepEqual(sp2.check("Dünən Kaldor gəldi").map((m) => m.word), []);
  assert.deepEqual(sp2.check("Slm, dünən gəldi").map((m) => m.word), ["Slm"]); // sentence start is still checked
});

test("defaults are conservative: a known word needs <= 30 uses and a 100x more frequent rival", () => {
  const sp3 = createSpeller(LEX2);
  assert.equal(sp3.suggest("slm")[0], "salam"); // 11 uses vs 3762
  assert.deepEqual(sp3.suggest("deyl"), []); // 127 uses: could be a real rare word, left alone
});
