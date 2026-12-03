#!/usr/bin/env python3
"""Known-sample checks of b1_floor_v2.py on synthetic rows and the beta_read checks' own fixture (a fake client's
gate run read as a B1 pass, in-memory keys): no real set, run, reply or key is read.

    py -3.12 -X utf8 benchmark/baselines/b1_floor_v2_checks.py
"""
from __future__ import annotations

import hashlib
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import b1_floor_v2 as v2  # noqa: E402
import beta_read_checks as brc  # noqa: E402

br = v2.beta_read
fr = v2.fr
FAILED = []


def check(name, ok, detail=""):
    print(("ok   " if ok else "FAIL ") + name + ("" if ok else "  " + str(detail)))
    if not ok:
        FAILED.append(name)


def test_pins():
    got = hashlib.sha256(Path(br.__file__).read_bytes()).hexdigest()
    check("beta_read.py is still the pinned file", got == v2.BETA_READ_SHA256, got)
    check("the module imported the pinned b1_arm", v2.OLD_B1_ARM is br.b1_arm or br.b1_arm is v2.b1_arm_v2)


def test_floor_figures():
    import choice_read
    rows, empty = v2._sample(missing=3, unparsed=0)
    old = br._group_figures("scitab", "2-class", rows)
    new = v2.floor_figures("scitab", "2-class", rows, empty)
    check("old figures count the 3 missing items as abstentions over 20", old["abstain"] == 3 and old["items"] == 20, old)
    check("v2 floor: 0 abstentions over the 17 held items, 3 missing", new["abstain"] == 0 and new["items"] == 17
          and new["missing"] == 3, new)
    check("v2 keeps the full-coverage measure (missing counted wrong)", new["macro_f1"] == old["macro_f1"]
          and new["macro_f1"] < 1.0, (new, old))
    groups_old = {g: old for g in br.GROUPS}
    groups_new = {g: new for g in br.GROUPS}
    check("pinned floor: no comparator when only missing items abstain", choice_read.choose_group("scitab", groups_old) is None)
    check("v2 floor: a comparator (ties to judge_reason)", choice_read.choose_group("scitab", groups_new) == "judge_reason")
    rows, empty = v2._sample(missing=0, unparsed=3)
    check("v2 floor still refuses held unparsed answers past 5 percent",
          choice_read.choose_group("scitab", {g: v2.floor_figures("scitab", "2-class", rows, empty) for g in br.GROUPS}) is None)
    rows, empty = v2._sample(missing=0, unparsed=1)
    a, b = br._group_figures("scitab", "2-class", rows), v2.floor_figures("scitab", "2-class", rows, empty)
    check("with nothing missing the v2 figures equal the pinned ones", (a["abstain"], a["items"], a["macro_f1"])
          == (b["abstain"], b["items"], b["macro_f1"]), (a, b))
    rows, empty = v2._sample(missing=20, unparsed=0)
    check("a group holding no item is no comparator",
          choice_read.choose_group("scitab", {g: v2.floor_figures("scitab", "2-class", rows, empty) for g in br.GROUPS}) is None)


def test_arm_on_fixture():
    """The beta_read checks' four-item set where one item no pass holds: the pinned arm refuses, v2 chooses."""
    with brc.loader_fixture() as f:
        bigger = f.tmp / "four_set_ids.json"
        value = json.loads(f.set_file.read_text(encoding="utf-8"))
        value["contradoc"].append({"document_id": "cd03", "item_id": "i03", "group": "cd03"})
        bigger.write_text(json.dumps(value), encoding="utf-8")
        by_key = br.keys_by_document(f.all_keys)
        with tempfile.TemporaryDirectory() as out:
            old = v2.OLD_B1_ARM("contradoc", [(f.prompts, f.runs / "both")], by_key, bigger, None, out)
            new = v2.b1_arm_v2("contradoc", [(f.prompts, f.runs / "both")], by_key, bigger, None, out)
            three = v2.b1_arm_v2("contradoc", [(f.prompts, f.runs / "both")], br.keys_by_document(f.keys), f.set_file, None, out)
            three_old = v2.OLD_B1_ARM("contradoc", [(f.prompts, f.runs / "both")], br.keys_by_document(f.keys), f.set_file, None, out)
    check("fixture, pinned arm: one missing item of 4, no comparator", old["rows"] is None
          and "no B1 group is a comparator" in old["no_score"], old.get("no_score"))
    check("fixture, v2 arm: judge_direct chosen, 4 rows, the missing item ABSTAIN and not answered",
          new["record"]["group"] == "judge_direct" and len(new["rows"]) == 4 and new["empty"] == {"i03": br.MISSING}
          and [r["label"] for r in new["rows"] if r["item_id"] == "i03"] == [br.metrics.ABSTAIN], new["record"])
    check("fixture, v2 record: floor 0 of 3 held, 1 missing; set figures 1 abstain of 4",
          new["record"]["floor"]["judge_direct"] == {"held_items": 3, "held_abstain": 0, "missing": 1}
          and new["record"]["groups"]["judge_direct"]["abstain"] == 1 and new["record"]["groups"]["judge_direct"]["items"] == 4,
          new["record"])
    check("fixture, nothing missing: v2 and pinned give the same group and rows",
          three["record"]["group"] == three_old["record"]["group"] and three["rows"] == three_old["rows"]
          and three["empty"] == three_old["empty"], (three["record"], three_old["record"]))


def test_install_neutralise_restore():
    sample = v2.install()
    try:
        check("install reads the known sample", sample["missing_only"]["v2"] in br.GROUPS, sample)
        check("install puts b1_arm_v2 in place and tags the schema", br.b1_arm is v2.b1_arm_v2 and "b1-floor-v2" in fr.SCHEMA
              and v2.own_sha256() in fr.SCHEMA, fr.SCHEMA)
        # neutralise: the pinned floor in place of v2's, the known sample must stop the read
        keep = v2.floor_figures
        v2.floor_figures = lambda benchmark, setting, rows, empty: br._group_figures(benchmark, setting, rows)
        try:
            try:
                v2.known_sample()
                check("neutralised: known sample refused", False)
            except ValueError as exc:
                check("neutralised: known sample refused", "not read as expected" in str(exc), exc)
        finally:
            v2.floor_figures = keep
        check("restored: known sample read", v2.known_sample()["missing_only"]["v2"] in br.GROUPS)
    finally:
        v2.uninstall()
    check("uninstall puts the pinned b1_arm and schema back", br.b1_arm is v2.OLD_B1_ARM and fr.SCHEMA == "fallback-read-v1", fr.SCHEMA)
    check("a wrong first word is refused", v2.main(["read"]) == 4)


def main():
    test_pins()
    test_floor_figures()
    test_arm_on_fixture()
    test_install_neutralise_restore()
    print("%d checks failed" % len(FAILED) if FAILED else "all checks ran clean")
    return 1 if FAILED else 0


if __name__ == "__main__":
    sys.exit(main())
