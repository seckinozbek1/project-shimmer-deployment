#!/usr/bin/env python3
"""Fixture checks of al1_rows.py (active-learning round 1, D-1161, D-1169). Synthetic items only; no run, no key.

    py -3.12 -X utf8 benchmark/baselines/al1_rows_checks.py

Each check runs on hand-made rows with known answers; each guard of al1_rows.GUARDS is then neutralised and its check
must fail, and passes again once restored. The last line is "all checks ran clean" when every check holds.
"""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import al1_paired  # noqa: E402
import al1_rows as R  # noqa: E402
import budgeted_score as BS  # noqa: E402
import fallback_read as fr  # noqa: E402

LABELS = {"entailed", "refuted"}
ITEMS = ["a%02d:t%d:s%d" % (k // 12, (k // 4) % 3, k % 4) for k in range(R.N_ITEMS)]


def read_rows(side, b3=None, b1=None, qs=None):
    """Plain read rows for every item: B3, B1 and QS correct, with overrides {item: (reason, label)}."""
    rows = []
    for arm, over in (("B3_" + side, b3 or {}), ("B1", b1 or {}), ("QS_" + side, qs or {})):
        for i in ITEMS:
            reason, label = over.get(i, ("correct", "entailed"))
            if reason is None:
                continue
            rows.append({"item_id": i, "arm": arm, "reason": reason, "label": label, "gold": "entailed"})
    return rows


def outcome(rows, item, arm):
    return next(r["outcome"] for r in rows if r["item_id"] == item and r["arm"] == arm)


def check_b1_f_to_a():
    """B1: "not enough info" outside the label set moves F to A; any other outside label, or no label, stays F."""
    i0, i1, i2, i3 = ITEMS[:4]
    b1 = {i0: ("outside_label_set", "Not enough info."), i1: ("outside_label_set", "maybe"),
          i2: ("outside_label_set", None), i3: ("empty", "not enough info")}
    rows, counts = R.build_rows(ITEMS, read_rows("before", b1=b1), read_rows("after", b1=b1))
    got = [outcome(rows, i, "B1") for i in (i0, i1, i2, i3)]
    assert got == ["A", "F", "F", "F"], got
    assert counts["B1"]["F_to_A"] == 1, counts["B1"]


def check_b3_f_to_a():
    """B3: the undecided label ("not enough info", "Unclear", "cannot be settled") outside the set moves F to A."""
    i0, i1, i2, i3, i4 = ITEMS[:5]
    b3 = {i0: ("outside_label_set", "not enough info"), i1: ("outside_label_set", "Unclear"),
          i2: ("outside_label_set", "cannot be settled"), i3: ("outside_label_set", "holds"),
          i4: ("unparsed", "not enough info")}
    rows, counts = R.build_rows(ITEMS, read_rows("before", b3=b3), read_rows("after"))
    got = [outcome(rows, i, "B3_before") for i in (i0, i1, i2, i3, i4)]
    assert got == ["A", "A", "A", "F", "F"], got
    assert counts["B3_before"]["F_to_A"] == 3 and counts["B3_after"]["F_to_A"] == 0


def check_qs_abstain():
    """QS: a composed ABSTAIN is A only when both parts end A; F when either part ends F."""
    i0, i1, i2 = ITEMS[:3]
    b3 = {i0: ("outside_label_set", "not enough info"), i1: ("outside_label_set", "not enough info"),
          i2: ("empty", None)}
    b1 = {i0: ("outside_label_set", "not enough info"), i1: ("empty", None),
          i2: ("outside_label_set", "not enough info")}
    qs = {i: ("abstain", "ABSTAIN") for i in (i0, i1, i2)}
    rows, counts = R.build_rows(ITEMS, read_rows("before", b3=b3, b1=b1, qs=qs), read_rows("after", b1=b1))
    got = [outcome(rows, i, "QS_before") for i in (i0, i1, i2)]
    assert got == ["A", "F", "F"], got
    assert counts["QS_before"]["qs_abstain_a"] == 1 and counts["QS_before"]["qs_abstain_f"] == 2


def check_b3_unfinished():
    """A B3 part with no result at the read time makes QS F on its side, even where the composition took B1."""
    i0, i1 = ITEMS[:2]
    rows, counts = R.build_rows(ITEMS, read_rows("before", b3={i1: (None, None)}), read_rows("after"),
                                {"B3_after": [i0]})
    assert outcome(rows, i0, "B3_after") == "F" and outcome(rows, i0, "QS_after") == "F"
    assert outcome(rows, i0, "QS_before") == "C"
    assert outcome(rows, i1, "B3_before") == "F" and outcome(rows, i1, "QS_before") == "F"
    assert outcome(rows, i1, "QS_after") == "C"
    assert counts["QS_after"]["qs_b3_unfinished"] == 1 and counts["QS_before"]["qs_b3_unfinished"] == 1


def check_item_count():
    """Fewer than 216 items is refused; an item outside the list is refused."""
    short = set(ITEMS[:-1])
    try:
        R.build_rows(ITEMS[:-1], [r for r in read_rows("before") if r["item_id"] in short],
                     [r for r in read_rows("after") if r["item_id"] in short])
    except R.Refused:
        pass
    else:
        raise AssertionError("215 items were not refused")
    extra = read_rows("before") + [{"item_id": "zz:t0:s0", "arm": "B1", "reason": "correct", "label": "entailed",
                                    "gold": "entailed"}]
    try:
        R.build_rows(ITEMS, extra, read_rows("after"))
    except R.Refused:
        pass
    else:
        raise AssertionError("an item outside the list was not refused")


def check_refused_read():
    """A refused read (no reads file) makes every item of its arms F; B1 rows must equal across the reads."""
    rows, counts = R.build_rows(ITEMS, read_rows("before"), None)
    assert counts["B3_after"]["F"] == R.N_ITEMS and counts["QS_after"]["F"] == R.N_ITEMS
    assert counts["B1"]["C"] == R.N_ITEMS
    try:
        R.build_rows(ITEMS, read_rows("before"), read_rows("after", b1={ITEMS[0]: ("wrong", "refuted")}))
    except R.Refused:
        pass
    else:
        raise AssertionError("unequal B1 rows were not refused")


def check_capture_rows():
    """reads_from_call gives the reader's own reasons (fallback_read.unreadable_reasons) and the composed label."""
    i0, i1, i2, i3 = ITEMS[:4]
    system = {"rows": [{"item_id": i0, "label": "entailed", "gold": "entailed", "cluster": "a"},
                       {"item_id": i1, "label": "not enough info", "gold": "entailed", "cluster": "a"},
                       {"item_id": i2, "label": fr.ABSTAIN, "gold": "refuted", "cluster": "a"},
                       {"item_id": i3, "label": fr.ABSTAIN, "gold": "refuted", "cluster": "a"}],
              "empty": {i3: fr.MISSING}}
    b1 = {"rows": [{"item_id": i0, "label": "refuted", "gold": "entailed", "cluster": "a"},
                   {"item_id": i1, "label": "not enough info", "gold": "entailed", "cluster": "a"},
                   {"item_id": i2, "label": "refuted", "gold": "refuted", "cluster": "a"},
                   {"item_id": i3, "label": "entailed", "gold": "refuted", "cluster": "a"}], "empty": {}}
    composed = [{"item_id": i0, "label": "entailed", "gold": "entailed"},
                {"item_id": i1, "label": fr.ABSTAIN, "gold": "entailed"},
                {"item_id": i2, "label": "refuted", "gold": "refuted"},
                {"item_id": i3, "label": "entailed", "gold": "refuted"}]
    rows = R.reads_from_call("after", system, b1, LABELS, composed, fr.unreadable_reasons, fr.ABSTAIN)
    got = {(r["arm"], r["item_id"]): r["reason"] for r in rows}
    want = {("B3_after", i0): "correct", ("B3_after", i1): "outside_label_set", ("B3_after", i2): "abstain",
            ("B3_after", i3): "missing", ("B1", i0): "wrong", ("B1", i1): "outside_label_set",
            ("B1", i2): "correct", ("B1", i3): "wrong", ("QS_after", i0): "correct", ("QS_after", i1): "abstain",
            ("QS_after", i2): "correct", ("QS_after", i3): "wrong"}
    assert got == want, got


def check_scorers_accept():
    """The rows file is read by budgeted_score (score) and al1_paired (score) unchanged."""
    b3 = {ITEMS[k]: ("wrong", "refuted") for k in range(0, R.N_ITEMS, 7)}
    rows, _ = R.build_rows(ITEMS, read_rows("before", b3=b3), read_rows("after"))
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "ROWS_AL1.jsonl"
        path.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
        result, _batch, _key = BS.score(BS.read_rows(path), 20261202)
        assert len(result["groups"]) == len(R.ARMS)
        paired = al1_paired.score(BS.read_rows(path), draws=200)
        head = next(p for p in paired["pairs"] if p["kind"] == "headline")
        assert head["items"] == R.N_ITEMS and head["differences"]["BA_0.05"]["D"] == 0.0
        beside = next(p for p in paired["pairs"] if p["kind"] == "beside")
        assert beside["differences"]["strict_accuracy"]["D"] > 0


CHECKS = [check_b1_f_to_a, check_b3_f_to_a, check_qs_abstain, check_b3_unfinished, check_item_count,
          check_refused_read, check_capture_rows, check_scorers_accept]
NEUTRALISED = {"f_to_a": check_b1_f_to_a, "qs_abstain": check_qs_abstain, "b3_unfinished": check_b3_unfinished,
               "item_count": check_item_count, "b1_equal": check_refused_read}


def main():
    failed = 0
    for check in CHECKS:
        try:
            check()
            print("PASS %s" % check.__name__)
        except Exception as exc:  # noqa: BLE001
            failed += 1
            print("FAIL %s: %s" % (check.__name__, exc))
    for guard, check in NEUTRALISED.items():
        R.GUARDS[guard] = False
        try:
            check()
            ok = False
        except Exception:  # noqa: BLE001
            ok = True
        finally:
            R.GUARDS[guard] = True
        try:
            check()
            restored = True
        except Exception:  # noqa: BLE001
            restored = False
        print("%s guard %s neutralised: check fails %s, restored passes %s"
              % ("PASS" if ok and restored else "FAIL", guard, ok, restored))
        failed += not (ok and restored)
    print("all checks ran clean" if failed == 0 else "%d checks failed" % failed)
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
