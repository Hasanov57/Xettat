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
