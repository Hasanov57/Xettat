"""Turn Google Form answers into the real-user test set.

    python -m xettat.data.form --answers form_responses.csv --out data/real_test/real_test.tsv

Columns whose header starts with "A<n>." are part A (retype a given sentence; target from
data/real_test/form_part_a.tsv). Columns starting with "B<n>." are free answers: their targets come from
data/real_test/form_part_b_targets.tsv (written by a human, NOT by the model); unlabelled answers are written
to --todo for labelling. Other columns (timestamp, device, ...) are ignored.
"""

from __future__ import annotations

import argparse
import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
_COL = re.compile(r"^\s*([AB]\d+)\.")


def _tsv(path: Path) -> list[list[str]]:
    if not path or not Path(path).exists():
        return []
    return [l.split("\t") for l in Path(path).read_text(encoding="utf-8").splitlines()[1:] if "\t" in l]


def build(answers: Path, part_a: Path, out: Path, targets_b: Path | None = None, todo: Path | None = None) -> dict:
    a_targets = {r[0]: r[1] for r in _tsv(part_a)}
    b_targets = {r[0].strip(): r[1].strip() for r in _tsv(targets_b)}
    rows, missing, seen = [], [], set()
    stats = {"part_a": 0, "part_b_labelled": 0, "part_b_todo": 0}
    with open(answers, newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        header = next(reader)
        cols = [(i, m.group(1)) for i, h in enumerate(header) if (m := _COL.match(h))]
        for rec in reader:
            for i, qid in cols:
                text = " ".join(rec[i].split()) if i < len(rec) else ""
                if not text or (qid, text) in seen:
                    continue
                seen.add((qid, text))
                if qid.startswith("A") and qid in a_targets:
                    rows.append((text, a_targets[qid]))
                    stats["part_a"] += 1
                elif qid.startswith("B") and text in b_targets:
                    rows.append((text, b_targets[text]))
                    stats["part_b_labelled"] += 1
                elif qid.startswith("B"):
                    missing.append(text)
                    stats["part_b_todo"] += 1
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("input\ttarget\n" + "".join(f"{i}\t{t}\n" for i, t in rows), encoding="utf-8")
    if todo:
        Path(todo).write_text("input\ttarget\n" + "".join(f"{m}\t\n" for m in missing), encoding="utf-8")
    return stats


def main(argv=None) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--answers", required=True, help="CSV exported from the Google Form responses sheet")
    ap.add_argument("--part-a", default=str(ROOT / "data/real_test/form_part_a.tsv"))
    ap.add_argument("--targets-b", default=str(ROOT / "data/real_test/form_part_b_targets.tsv"))
    ap.add_argument("--out", default=str(ROOT / "data/real_test/real_test.tsv"))
    ap.add_argument("--todo", default=str(ROOT / "data/real_test/form_part_b_todo.tsv"))
    args = ap.parse_args(argv)
    print(build(Path(args.answers), Path(args.part_a), Path(args.out), Path(args.targets_b), Path(args.todo)))


if __name__ == "__main__":
    main()
