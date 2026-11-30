import csv

from xettat.data.form import build


def test_build_from_form_csv(tmp_path):
    part_a = tmp_path / "a.tsv"
    part_a.write_text("id\ttarget\nA1\tSəhər gəldim.\nA2\tÇay içək.\n", encoding="utf-8")
    answers = tmp_path / "form.csv"
    with open(answers, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Timestamp", "A1. Seher geldim.", "A2. ...", "B1. Dünən axşam nə etdin?", "Cihaz"])
        w.writerow(["t1", "seher geldim", "chay ichek", "evde idim, kitab oxudum", "telefon"])
        w.writerow(["t2", "  ", "cay icek", "kinoya getdik", "komputer"])
    targets_b = tmp_path / "b_targets.tsv"
    targets_b.write_text("input\ttarget\nevde idim, kitab oxudum\tevdə idim, kitab oxudum\n", encoding="utf-8")
    out = tmp_path / "real.tsv"
    stats = build(answers, part_a, out, targets_b=targets_b, todo=tmp_path / "todo.tsv")
    rows = [l.split("\t") for l in out.read_text(encoding="utf-8").splitlines()[1:]]
    assert ["seher geldim", "Səhər gəldim."] in rows and ["chay ichek", "Çay içək."] in rows
    assert ["evde idim, kitab oxudum", "evdə idim, kitab oxudum"] in rows
    assert stats["part_a"] == 3 and stats["part_b_labelled"] == 1 and stats["part_b_todo"] == 1
    assert "kinoya getdik" in (tmp_path / "todo.tsv").read_text(encoding="utf-8")
