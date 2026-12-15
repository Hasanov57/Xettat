// Spelling suggestions for words the user abbreviated or mistyped (slm -> salam, ncsn -> necəsən, kitba -> kitab).
// Not part of the neural model: a frequency list built from the training corpus (scripts/build_lexicon.py).
// A word is flagged when it is not in the list (or is a rare spelling, under knownMax uses, of a word at least
// `ratio` times more frequent, e.g. slam 88 vs salam 3762) AND a frequent enough word explains it, either as
//   - an abbreviation: same consonant skeleton, typed letters appear in order in the word (slm, ncsn, tşkr), or
//   - a one-letter typo: one insert / delete / substitute / swap away (slam, kitba, sagol).
// Nothing is replaced automatically: the UI underlines the word and offers the suggestions.

const ALPHABET = Array.from("abcçdeəfgğhxıijkqlmnoöprsştuüvwyz");
const ASCII = { ə: "e", ı: "i", ö: "o", ü: "u", ç: "c", ş: "s", ğ: "g" };
const VOWELS = /[aeiou]/g;

export const azLower = (s) => s.replace(/I/g, "ı").replace(/İ/g, "i").toLowerCase();
const azUpperFirst = (s) => (s[0] === "i" ? "İ" : s[0] === "ı" ? "I" : s[0].toUpperCase()) + s.slice(1);
const toAscii = (s) => Array.from(s, (ch) => ASCII[ch] ?? ch).join("");
// consonant skeleton of the ASCII form, doubled letters collapsed: təşəkkür -> tskr, salam -> slm
const skeleton = (s) => toAscii(s).replace(VOWELS, "").replace(/(.)\1+/g, "$1");

function isSubsequence(short, long) {
  let i = 0;
  for (const ch of long) if (ch === short[i]) i++;
  return i === short.length;
}

function edits1(w) {
  const out = new Set();
  const a = Array.from(w);
  for (let i = 0; i <= a.length; i++) {
    const L = a.slice(0, i).join(""), R = a.slice(i);
    if (R.length) out.add(L + R.slice(1).join("")); // delete
    if (R.length > 1) out.add(L + R[1] + R[0] + R.slice(2).join("")); // swap
    for (const c of ALPHABET) {
      if (R.length) out.add(L + c + R.slice(1).join("")); // substitute
      out.add(L + c + R.join("")); // insert
    }
  }
  out.delete(w);
  return out;
}

export function parseLexicon(text) {
  const freq = new Map();
  for (const line of text.split("\n")) {
    const tab = line.indexOf("\t");
    if (tab > 0) freq.set(line.slice(0, tab), Number(line.slice(tab + 1)));
  }
  return freq;
}

export function createSpeller(lexiconText, { english = new Set(), minFreq = 100, maxSuggestions = 3, knownMax = 30, ratio = 100 } = {}) {
  const freq = parseLexicon(lexiconText);
  const bySkeleton = new Map(); // skeleton -> frequent words, most frequent first
  for (const [w, c] of freq) {
    if (c < minFreq) continue;
    const k = skeleton(w);
    if (!k) continue;
    const list = bySkeleton.get(k) ?? [];
    if (list.length < 8) list.push(w);
    bySkeleton.set(k, list);
  }

  const ignored = new Set();

  function suggest(word) {
    const w = azLower(word);
    if (english.has(w) || ignored.has(w)) return [];
    const own = freq.get(w) ?? 0;
    if (own > knownMax) return [];
    const aw = toAscii(w);
    const abbr = [], typo = [];
    for (const c of bySkeleton.get(skeleton(w)) ?? []) {
      const ac = toAscii(c);
      if (c !== w && ac.length > aw.length && ac[0] === aw[0] && isSubsequence(aw, ac)) abbr.push(c);
    }
    for (const c of edits1(w)) if ((freq.get(c) ?? 0) >= minFreq) typo.push(c);
    const byFreq = (x, y) => freq.get(y) - freq.get(x);
    abbr.sort(byFreq); typo.sort(byFreq);
    // no vowels typed: almost surely an abbreviation, so skeleton matches come first (sgl -> sağol, not sol);
    // otherwise a one-letter slip is likelier than a longer word (universtet -> universitet, not universiteti)
    let out = [...new Set(/[aeiouəıöü]/.test(w) ? [...typo, ...abbr] : [...abbr, ...typo])];
    if (own) out = out.filter((c) => freq.get(c) >= ratio * own); // a known word needs a much more frequent rival
    return out.slice(0, maxSuggestions);
  }

  // Words inside links, mentions, hashtags, file names or glued to digits are never checked;
  // nor are acronyms (GPU) and mixed-case names (iPhone).
  function check(text) {
    const marks = [];
    for (const chunk of text.matchAll(/\S+/gu)) {
      const s = chunk[0];
      if (/[\d@#/\\_]|:\/\/|\p{L}\.\p{L}/u.test(s)) continue;
      for (const m of s.matchAll(/\p{L}+/gu)) {
        const word = m[0];
        if (Array.from(word).length < 2) continue;
        if (word === word.toUpperCase() || /\p{Lu}/u.test(word.slice(1))) continue;
        const start0 = chunk.index + m.index;
        const before = text.slice(0, start0);
        const sentenceStart = before.trim() === "" || /[.!?…]["»”)]?\s*$/u.test(before);
        if (word[0] !== azLower(word[0]) && !sentenceStart) continue; // capitalised mid-sentence: a name
        const sugg = suggest(word);
        if (!sugg.length) continue;
        const cap = word[0] !== azLower(word[0]);
        const start = chunk.index + m.index;
        marks.push({ start, end: start + word.length, word, suggestions: cap ? sugg.map(azUpperFirst) : sugg });
      }
    }
    return marks;
  }

  return { suggest, check, ignore: (word) => ignored.add(azLower(word)), size: freq.size };
}
