// Measures the spelling suggestions (web/shared/xettat-spell.js) for the report.
//   node scripts/eval_spell.mjs --lexicon exported/az_lexicon.tsv --pairs data/real_test/spell_pairs.tsv \
//        --gold exported/spell_gold_sample.txt [--min-freq 100]
// pairs: top-1 / top-3 accuracy on typed->intended words; rows marked ok* must NOT be flagged.
// gold: correct sentences; every flagged word there is a false alarm (reported per word and per sentence).
import { readFileSync } from "node:fs";
import { createSpeller } from "../web/shared/xettat-spell.js";

const arg = (k, d) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : d; };
const english = new Set(readFileSync(new URL("../web/shared/english-guard.txt", import.meta.url), "utf8").split(/\s+/).filter(Boolean));
const sp = createSpeller(readFileSync(arg("--lexicon"), "utf8"), { english, minFreq: Number(arg("--min-freq", 100)) });
const res = { lexicon_words: sp.size, min_freq: Number(arg("--min-freq", 100)) };

if (arg("--pairs")) {
  let n = 0, top1 = 0, top3 = 0, okRows = 0, okFlagged = 0;
  const misses = [];
  for (const line of readFileSync(arg("--pairs"), "utf8").split("\n")) {
    if (!line.trim() || line.startsWith("#")) continue;
    const [typed, want, kind] = line.split("\t");
    const s = sp.suggest(typed);
    if (kind.startsWith("ok")) { okRows++; if (s.length) { okFlagged++; misses.push(`${typed} (ok) -> ${s.join("/")}`); } continue; }
    n++; if (s[0] === want) top1++; if (s.includes(want)) top3++; else misses.push(`${typed} -> ${s.join("/") || "∅"} (want ${want})`);
  }
  Object.assign(res, { pairs: n, top1: +(top1 / n).toFixed(3), top3: +(top3 / n).toFixed(3), ok_rows: okRows, ok_flagged: okFlagged, misses });
}
if (arg("--gold")) {
  let words = 0, flagged = 0, sents = 0, sentsFlagged = 0;
  const examples = [];
  for (const s of readFileSync(arg("--gold"), "utf8").split("\n")) {
    if (!s.trim()) continue;
    const text = s.split("\t").at(-1);
    sents++; words += (text.match(/\p{L}+/gu) ?? []).length;
    const m = sp.check(text);
    flagged += m.length; if (m.length) sentsFlagged++;
    if (m.length && examples.length < 25) examples.push(m.map((x) => `${x.word}->${x.suggestions[0]}`).join(", "));
  }
  Object.assign(res, { gold_sentences: sents, gold_words: words, false_alarm_word_rate: +(flagged / words).toFixed(4),
    sentences_with_false_alarm: +(sentsFlagged / sents).toFixed(3), false_alarm_examples: examples });
}
console.log(JSON.stringify(res, null, 2));
