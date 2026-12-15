// Groups the restored text into runs of unchanged / restored characters.
// Output = input with some letters converted (e->ə ...) and some digraph h's deleted (sh->ş), so we walk
// both strings: equal chars are kept, a different char is a restored letter, an input h with no match was dropped.
export function diffSegments(input, output) {
  const a = Array.from(input);
  const b = Array.from(output);
  const segs = [];
  const push = (ch, changed) => {
    const last = segs.at(-1);
    if (last && last.changed === changed) last.text += ch;
    else segs.push({ text: ch, changed });
  };
  let i = 0;
  for (const ch of b) {
    while (i < a.length && a[i] !== ch && (a[i] === "h" || a[i] === "H") && i > 0 && /[sScCgG]/.test(a[i - 1])) i++;
    push(ch, a[i] !== ch);
    i++;
  }
  return segs;
}

// Link to a pre-filled GitHub issue so a visitor can report a wrong restoration in one click.
// The visitor sees and edits the text on GitHub before anything is posted. Texts are trimmed to keep the URL short.
export function feedbackUrl(input, output, max = 600) {
  const cut = (s) => (s.length > max ? s.slice(0, max) + "…" : s);
  const body = `**Yazdığım mətn:**\n\n${cut(input)}\n\n**Xəttat-ın nəticəsi:**\n\n${cut(output)}\n\n**Düzgün variant:**\n\n`;
  const u = new URL("https://github.com/Hasanov57/Xettat/issues/new");
  u.searchParams.set("title", "Səhv düzəliş");
  u.searchParams.set("body", body);
  return u.href;
}

// Splits the output into runs that share (restored?, spelling mark index). Marks use UTF-16 offsets
// (as String.matchAll gives them); diffSegments works per code point, so both are walked together.
export function buildRuns(input, output, marks = []) {
  const changed = [];
  for (const s of diffSegments(input, output)) for (const ch of s.text) changed.push(s.changed);
  const runs = [];
  let u = 0, k = 0;
  for (const ch of output) {
    const idx = marks.findIndex((m) => u >= m.start && u < m.end);
    const spell = idx < 0 ? null : idx;
    const c = spell === null ? changed[k] : false; // inside a flagged word only the red underline shows
    const last = runs.at(-1);
    if (last && last.changed === c && last.spell === spell) last.text += ch;
    else runs.push({ text: ch, changed: c, spell });
    u += ch.length; k++;
  }
  return runs;
}

// Character pairs [from, to] for animating input -> output: equal-length restorations map 1:1,
// and the h of a typed digraph (sh -> ş) maps to "" so the animation can collapse it.
export function transitions(input, output) {
  const a = Array.from(input), b = Array.from(output);
  const out = [];
  let j = 0;
  for (let i = 0; i < a.length; i++) {
    const dropH = (a[i] === "h" || a[i] === "H") && i > 0 && /[sScCgG]/.test(a[i - 1]) && b[j] !== a[i] && b.length - j < a.length - i;
    if (dropH) out.push([a[i], ""]);
    else out.push([a[i], b[j++] ?? ""]);
  }
  return out;
}
