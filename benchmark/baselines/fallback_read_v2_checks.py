#!/usr/bin/env python3
"""Known-sample checks of fallback_read_v2.py on hand-written synthetic rows (no real set, run or key is read).

    py -3.12 -X utf8 benchmark/baselines/fallback_read_v2_checks.py
"""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import fallback_read as fr  # noqa: E402
import fallback_read_v2 as v2  # noqa: E402

ABSTAIN = fr.ABSTAIN
POS, NEG = "contradictory", "not contradictory"   # the two spellings the ContraDoc rows carry
FAILED = []


def check(name, ok, detail=""):
    print(("ok   " if ok else "FAIL ") + name + ("" if ok else "  " + str(detail)))
    if not ok:
        FAILED.append(name)


def close(a, b):
    return a is not None and abs(a - b) < 1e-6


GOLD = {"i1": POS, "i2": POS, "i3": NEG, "i4": NEG, "i5": POS, "i6": NEG}
SHIMMER = {"i1": POS, "i2": NEG, "i3": NEG, "i4": POS, "i5": POS, "i6": NEG}       # 4 right, all readable
B1 = {"i1": POS, "i2": POS, "i3": ABSTAIN, "i4": NEG, "i5": NEG, "i6": "FLAG"}      # 3 right, 2 unreadable


def rows(labels):
    return [{"item_id": i, "cluster": "d" + i[1:], "label": labels[i], "gold": GOLD[i]} for i in sorted(labels)]


def arms(label_set):
    return fr.build_arms({"rows": rows(SHIMMER), "empty": {}}, {"rows": rows(B1), "empty": {}}, label_set)


def test_pins():
    got = hashlib.sha256(Path(fr.__file__).read_bytes()).hexdigest()
    check("fallback_read.py is still the pinned file", got == v2.FALLBACK_READ_SHA256, got)
    check("the declared ContraDoc vocabulary is the two spellings", v2.label_set_declared("contradoc", None) == {POS, NEG},
          v2.label_set_declared("contradoc", None))
    for setting in ("2-class", "3-class"):
        check("SciTab %s label set unchanged" % setting,
              v2.label_set_declared("scitab", setting) == v2.OLD_LABEL_SET("scitab", setting))


def test_old_path_outside():
    a, counts, cov = arms(v2.OLD_LABEL_SET("contradoc", None))
    check("old path: every Shimmer row outside the label set", counts["fallback_replacements_by_reason"].get("outside_label_set") == 6
          and close(cov["shimmer"], 0.0), (counts, cov))
    # only B1's class-name row (i6) is inside the old set, so the fallback arm is that one row
    check("old path: B1 and fallback 1 of 6 readable", close(cov["b1"], 1 / 6) and close(cov["fallback"], 1 / 6), cov)


def test_declared_path():
    a, counts, cov = arms(v2.label_set_declared("contradoc", None))
    check("v2: Shimmer 100 percent readable", close(cov["shimmer"], 1.0), cov)
    check("v2: B1 readable share 4 of 6 (one ABSTAIN, one class name)", close(cov["b1"], 4 / 6), cov)
    check("v2: no fallback replacement", counts["fallback_replacements"] == 0, counts)
    check("v2: counts", counts["b1_unreadable"] == 2 and counts["differs"] == 3 and counts["differs_shimmer_right"] == 1
          and counts["differs_shimmer_wrong"] == 2, counts)
    m = lambda name: fr.gate_score.measure("contradoc", fr._pairs(a[name]), None)  # noqa: E731
    check("v2: Shimmer accuracy 4 of 6", close(m("shimmer"), 4 / 6), m("shimmer"))
    check("v2: B1 accuracy 3 of 6", close(m("b1"), 3 / 6), m("b1"))
    check("v2: fallback equals Shimmer when Shimmer is readable", a["fallback"] == a["shimmer"])


def test_install_and_known_sample():
    listed = {i: "d" + i[1:] for i in GOLD}
    system, b1 = {"rows": rows(SHIMMER), "empty": {}}, {"rows": rows(B1), "empty": {}}
    old = fr.prepared("cd", listed, system, b1)
    check("old prepared: 0 percent readable", close(old["coverage"]["shimmer"], 0.0), old["coverage"])
    pairs = v2.install()
    try:
        check("install reads the known sample of every reading", ("contradoc", None) in pairs and len(pairs) == 3, pairs)
        new = fr.prepared("cd", listed, system, b1)
        check("installed prepared: 100 percent readable", close(new["coverage"]["shimmer"], 1.0), new["coverage"])
        entry = fr.score_set(new, resamples=200)
        check("installed score: Shimmer 4 of 6, coverage line", close(entry["arms"]["shimmer"]["figure"], 4 / 6)
              and entry["arms"]["shimmer"]["coverage_line"] == "100.0 percent readable", entry["arms"]["shimmer"])
        check("schema names v2 and its hash", fr.SCHEMA.startswith("fallback-read-v2") and v2.own_sha256() in fr.SCHEMA, fr.SCHEMA)
        # neutralise: the old label set back in place, the known sample must stop the read
        fr.label_set = v2.OLD_LABEL_SET
        try:
            v2.known_sample("contradoc", None)
            check("neutralised: known sample refused", False)
        except ValueError as exc:
            check("neutralised: known sample refused", "not read" in str(exc), exc)
        try:
            v2.check_known_samples()
            check("neutralised: the pre-read guard stops", False)
        except ValueError:
            check("neutralised: the pre-read guard stops", True)
        # restore: passes again
        fr.label_set = v2.label_set_declared
        check("restored: known sample read", v2.known_sample("contradoc", None)[0]["shimmer"] == 1.0)
    finally:
        v2.uninstall()
    check("uninstall puts the pinned function and schema back", fr.label_set is v2.OLD_LABEL_SET and fr.SCHEMA == "fallback-read-v1")
    check("a wrong first word is refused", v2.main(["score"]) == 4)


def main():
    test_pins()
    test_old_path_outside()
    test_declared_path()
    test_install_and_known_sample()
    print("%d checks failed" % len(FAILED) if FAILED else "all checks ran clean")
    return 1 if FAILED else 0


if __name__ == "__main__":
    sys.exit(main())
