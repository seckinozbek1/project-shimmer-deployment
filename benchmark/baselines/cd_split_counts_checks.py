#!/usr/bin/env python3
"""Fixture proofs for cd_split_counts.py: fake run folders only, no real run, no key, no model.

    py -3.12 -X utf8 benchmark/baselines/cd_split_counts_checks.py

Each proof runs the reader on fixture folders; three neutralisations (rows not checked for one shared value, the
report overwritten, the stamp not counted) must make a proof fail, and restoring passes again.
"""
from __future__ import annotations

import contextlib
import io
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cd_split_counts as csc  # noqa: E402

FAILED = []


def check(name, ok):
    print("%s %s" % ("PASS" if ok else "FAIL", name))
    if not ok:
        FAILED.append(name)


REAL = {"rule": "sentence_split.ends+no_space_ends.v2", "no_space_min_letters": 3}


def split(cuts, **other):
    return dict(REAL, no_space_cuts=cuts, **other)


def coverage(passages, pairs, limit=60):
    return {"passages": passages, "limit": limit, "pairs": pairs, "neighbour_pairs": 1, "adjacent_pairs": 1,
            "ranked_pairs": max(0, pairs - 2), "passages_in_no_pair": max(0, passages - pairs)}


def make_run(root, doc, rows, keyed=True):
    audit = Path(root) / doc / "run_x" / "audit"
    audit.mkdir(parents=True)
    body = {doc: {"passage_pairs": rows}} if keyed else {"passage_pairs": rows}
    (audit / "pairing_map.json").write_text(json.dumps(body), encoding="utf-8")


def fixture(root):
    runs = Path(root) / "runs"
    runs.mkdir()
    make_run(runs, "d0", [{"split": split(2), "coverage": coverage(10, 8)}] * 3)
    make_run(runs, "d1", [{"split": split(0), "coverage": coverage(80, 60)}] * 2, keyed=False)
    make_run(runs, "d2", [{"split": split(5), "coverage": coverage(20, 12)}])
    make_run(runs, "d3", [{"split": split(0), "coverage": coverage(6, 4)}])
    (runs / "d4").mkdir()
    classes = Path(root) / "classes.json"
    classes.write_text(json.dumps({"d0": "A", "d1": "A", "d2": "B", "d3": "B", "d4": "B"}), encoding="utf-8")
    return runs, classes


def quiet(fn, *a):
    with contextlib.redirect_stdout(io.StringIO()) as out, contextlib.redirect_stderr(io.StringIO()) as err:
        code = fn(*a)
    return code, out.getvalue(), err.getvalue()


def proofs():
    with tempfile.TemporaryDirectory() as tmp:
        runs, classes = fixture(tmp)
        out = Path(tmp) / "report.json"
        code, printed, _ = quiet(csc.main, ["--runs", str(runs), "--classes", str(classes), "--out", str(out)])
        check("1 a clean fixture is written, exit 0", code == 0 and out.exists())
        report = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {"by_class": {}}
        a, b = report["by_class"].get("A", {}), report["by_class"].get("B", {})
        check("2 class A counts: cuts sum 2, median 1, one document with cuts",
              a.get("no_space_cuts") == {"sum": 2, "median": 1, "documents_with_one_or_more": 1, "documents_counted": 2})
        check("3 class A coverage: passages 90, pairs 68, one at its limit, largest limit 60",
              (a.get("passages"), a.get("pairs"), a.get("at_limit"), a.get("largest_limit")) == (90, 68, 1, 60))
        check("4 class B: a run with no pair rows is counted apart; the split read is the shipped one",
              (b.get("documents"), b.get("with_rows"), b.get("no_rows")) == (3, 2, 1)
              and b.get("no_space_cuts", {}).get("sum") == 5 and report.get("split") == REAL)
        check("5 the stamp is counted once per document, without the cut count",
              sum(a.get("stamps", {}).values()) == 2 and len(a.get("stamps", {})) == 1)
        check("6 the printed lines hold no document id",
              not any(("d%d" % i) in printed for i in range(5)) and "class A" in printed)
        code, _, err = quiet(csc.main, ["--runs", str(runs), "--classes", str(classes), "--out", str(out)])
        check("7 an existing report is refused, exit 3", code == 3 and "written once" in err)

    with tempfile.TemporaryDirectory() as tmp:
        runs, classes = fixture(tmp)
        rows = [{"split": split(1), "coverage": coverage(9, 7)}, {"split": split(2), "coverage": coverage(9, 7)}]
        make_run(runs, "d5", rows)
        classes.write_text(json.dumps({"d5": "A"}), encoding="utf-8")
        code, _, err = quiet(csc.main, ["--runs", str(runs), "--classes", str(classes), "--out", str(Path(tmp) / "r.json")])
        check("8 rows of one document with different split values are refused", code == 3 and "different" in err)

    with tempfile.TemporaryDirectory() as tmp:
        runs, classes = fixture(tmp)
        classes.write_text(json.dumps({"d9": "A"}), encoding="utf-8")
        code, _, _ = quiet(csc.main, ["--runs", str(runs), "--classes", str(classes), "--out", str(Path(tmp) / "r.json")])
        check("9 a class file document with no run folder is refused", code == 3)
        classes.write_text(json.dumps({"d0": ""}), encoding="utf-8")
        code, _, _ = quiet(csc.main, ["--runs", str(runs), "--classes", str(classes), "--out", str(Path(tmp) / "r.json")])
        check("10 an empty class is refused", code == 3 and not (Path(tmp) / "r.json").exists())
        make_run(runs / "d0", "second", [])
        classes.write_text(json.dumps({"d0": "A"}), encoding="utf-8")
        code, _, err = quiet(csc.main, ["--runs", str(runs), "--classes", str(classes), "--out", str(Path(tmp) / "r.json")])
        check("11 a run folder with two pairing maps is refused", code == 3 and "more than one" in err)

    refusals = [
        ("12 rows with no split stamp (the old split) are refused", [{"coverage": coverage(6, 4)}], None, "no split stamp"),
        ("13 an unknown split rule is refused", [{"split": dict(split(1), rule="made_up.v9"), "coverage": coverage(6, 4)}],
         None, "not one passage_pairs knows"),
        ("14 another split (another letter count) is refused",
         [{"split": dict(split(1), no_space_min_letters=4), "coverage": coverage(6, 4)}], None, "another split"),
        ("15 the shipped split is refused when the run was read under the named old split",
         [{"split": split(1), "coverage": coverage(6, 4)}],
         json.dumps({"rule": "sentence_split.ends", "no_space_min_letters": None}), "another split"),
        ("16 a named split with an unknown rule is refused", [{"split": split(1), "coverage": coverage(6, 4)}],
         json.dumps({"rule": "made_up.v9", "no_space_min_letters": 3}), "not one passage_pairs knows"),
    ]
    for name, rows, named, words in refusals:
        with tempfile.TemporaryDirectory() as tmp:
            runs = Path(tmp) / "runs"
            make_run(runs, "d6", rows)
            classes = Path(tmp) / "classes.json"
            classes.write_text(json.dumps({"d6": "A"}), encoding="utf-8")
            argv = ["--runs", str(runs), "--classes", str(classes), "--out", str(Path(tmp) / "r.json")]
            code, _, err = quiet(csc.main, argv + (["--split", named] if named else []))
            check(name, code == 3 and words in err and not (Path(tmp) / "r.json").exists())
    with tempfile.TemporaryDirectory() as tmp:
        runs = Path(tmp) / "runs"
        old = {"rule": "sentence_split.ends", "no_space_min_letters": None}
        make_run(runs, "d7", [{"split": dict(old, no_space_cuts=0), "coverage": coverage(6, 4)}])
        classes = Path(tmp) / "classes.json"
        classes.write_text(json.dumps({"d7": "A"}), encoding="utf-8")
        out = Path(tmp) / "r.json"
        code, _, _ = quiet(csc.main, ["--runs", str(runs), "--classes", str(classes), "--out", str(out),
                                      "--split", json.dumps(old)])
        check("17 a run stamped with the named split is read under it",
              code == 0 and json.loads(out.read_text(encoding="utf-8"))["split"] == old)


def neutralised(label, patch):
    global FAILED
    saved, FAILED = FAILED, []
    restore = patch()
    with contextlib.redirect_stdout(io.StringIO()):
        proofs()
    failed = bool(FAILED)
    restore()
    FAILED = saved
    print("%s neutralised (%s): a proof failed" % ("PASS" if failed else "FAIL", label))
    if not failed:
        FAILED.append("neutralisation " + label)


def patch_attr(name, value):
    def apply():
        old = getattr(csc, name)
        setattr(csc, name, value)
        return lambda: setattr(csc, name, old)
    return apply


def patch_open():
    real = csc.run

    def overwriting(runs, classes_path, out, split=None):
        Path(out).unlink(missing_ok=True)
        return real(runs, classes_path, out, split)

    csc.run = overwriting

    def restore():
        csc.run = real
    return restore


def main():
    proofs()
    neutralised("rows not checked for one shared value",
                patch_attr("document_counts", lambda rows: {k: rows[0].get(k) for k in ("split", "coverage")}))
    neutralised("report overwritten", patch_open)
    real_summarise = csc.summarise

    def no_stamp(per_document):
        out = real_summarise(per_document)
        for c in out.values():
            c["stamps"] = {}
        return out
    neutralised("stamp not counted", patch_attr("summarise", no_stamp))
    neutralised("split not checked", patch_attr("check_split", lambda split, expected: None))
    check("restored: the real reader is back", csc.summarise is real_summarise)
    before = len(FAILED)
    proofs()
    if FAILED[before:] or FAILED:
        print("cd_split_counts_checks: FAILED %s" % FAILED)
        return 1
    print("cd_split_counts_checks: all 17 proofs ran clean, the four neutralised failed, restored passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
