import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(tmp_path, text, *extra):
    corpus = tmp_path / "c.txt"
    corpus.write_text(text, encoding="utf-8")
    out = tmp_path / "lex.tsv"
    subprocess.run([sys.executable, str(ROOT / "scripts" / "build_lexicon.py"), "--corpus", str(corpus),
                    "--out", str(out), *extra], check=True)
    return [l.split("\t") for l in out.read_text(encoding="utf-8").splitlines()]


def test_counts_lowercased_words_sorted_by_frequency(tmp_path):
    rows = run(tmp_path, "Salam, necəsən?\nsalam dost\nSALAM İlqar\n", "--min-count", "1")
    assert rows[0] == ["salam", "3"]
    assert ["necəsən", "1"] in rows and ["ilqar", "1"] in rows  # İ lowercases to i, not i̇


def test_drops_rare_words_digits_and_single_letters(tmp_path):
    rows = run(tmp_path, "salam salam a 2024 x5 kitab\n", "--min-count", "2")
    assert rows == [["salam", "2"]]


def test_max_words_keeps_the_most_frequent(tmp_path):
    rows = run(tmp_path, "bir bir bir iki iki üç\n", "--min-count", "1", "--max-words", "2")
    assert [w for w, _ in rows] == ["bir", "iki"]
