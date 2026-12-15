"""Build the Azerbaijani word-frequency list used by the spelling suggestions (slm -> salam, ncsn -> necəsən).

    python scripts/build_lexicon.py --corpus data/mix/train.txt data/subs/train.txt \
        --out src/xettat/az_lexicon.tsv --copy-to web/shared/az-lexicon.tsv

Output: one "word<TAB>count" per line, most frequent first. Words are lowercased the Azerbaijani way
(I -> ı, İ -> i), letters only, at least 2 letters, seen at least --min-count times.
"""

from __future__ import annotations

import argparse
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from xettat.text import az_lower, nfc  # noqa: E402

WORD = re.compile(r"[^\W\d_]{2,}")


def main(argv=None) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", required=True, nargs="+")
    ap.add_argument("--min-count", type=int, default=5)
    ap.add_argument("--max-words", type=int, default=None)
    ap.add_argument("--out", required=True)
    ap.add_argument("--copy-to", nargs="*", default=[])
    args = ap.parse_args(argv)

    counts = Counter()
    for path in args.corpus:
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.split("\t")[-1]  # tolerate "input<TAB>target" rows: count the correct side
                counts.update(WORD.findall(az_lower(nfc(line))))
    rows = [(w, c) for w, c in counts.most_common(args.max_words) if c >= args.min_count]
    body = "".join(f"{w}\t{c}\n" for w, c in rows)
    for target in [args.out, *args.copy_to]:
        Path(target).parent.mkdir(parents=True, exist_ok=True)
        Path(target).write_text(body, encoding="utf-8")
    size = len(body.encode("utf-8")) / 1e6
    print(f"distinct words: {len(counts)}, kept: {len(rows)} (min-count {args.min_count}), {size:.1f} MB")
    for m in (2, 3, 5, 10, 20, 50):
        print(f"  min-count {m:>2}: {sum(1 for c in counts.values() if c >= m)} words")


if __name__ == "__main__":
    main()
