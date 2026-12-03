"""Fixture proofs for cd_cloud_rows_capture.py, the new-Shimmer ContraDoc copy (no real data, no model, no
network): the np_cd_first20, np_cd_first40 and np_cd_n41_14 readings, the judge_reason group, beta_read's
single-group abstain floor (D-1214 point 4), the pins of the reader that holds np_cd_n41_14 (9f9d838a). Then three
neutralisations (the floor path put back to 206229a4's refusal, the newpools_read pin put back to e2b8ba29, the
reading list put back to the two first-N readings) must each fail and the restored copy pass.

    py -3.12 -X utf8 cd_cloud_rows_capture_checks.py [<SCORE_WT>]     (default: this repository)
"""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cd_cloud_rows_capture as crc  # noqa: E402

N20 = ["c%02d" % i for i in range(20)]


def refused(fn):
    try:
        fn()
    except crc.Refused:
        return True
    return False


def safe_run(*args):
    "crc.run with its count lines silenced; a refusal is returned as 'refused'."
    import contextlib
    import io
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            return crc.run(*args)
    except crc.Refused:
        return 'refused'


def group_rows(ab, n_abstain, wrong=1):
    """Invented judge_reason rows: the first `n_abstain` unanswered, the next `wrong` wrong, the rest right."""
    out = []
    for k, i in enumerate(N20):
        gold = "pos" if k % 5 else "neg"
        if k < n_abstain:
            label = ab
        elif k < n_abstain + wrong:
            label = "neg" if gold == "pos" else "pos"
        else:
            label = gold
        out.append({"item_id": i, "cluster": i, "label": label, "gold": gold})
    return out


def proofs(score_wt):
    res = []
    base = Path(score_wt) / "benchmark" / "baselines"
    for p in (str(base), str(Path(score_wt))):
        if p not in sys.path:
            sys.path.insert(0, p)
    import budgeted_score as bs
    import newpools_read as nr
    ab = nr.metrics.ABSTAIN
    ofr = bs.outcome_from_reason
    # 1 to 3: the reader chose judge_reason (1 unanswered of 20, within the floor)
    rows1 = group_rows(ab, 1)
    chosen = {"rows": rows1, "empty": {"c00": "unparsed"}, "record": {"group": "judge_reason"}, "no_score": None}
    out, gate = crc.rows_from_cloud(chosen, {"judge_reason": rows1}, {"judge_reason": {"c00": "unparsed"}},
                                    "np_cd_first20", "e_cloud", ofr, ab, 0.05)
    res.append(("1 chosen group: outcomes F 1, W 1, C 18 through outcome_from_reason",
                [r["outcome"] for r in out].count("F") == 1 and [r["outcome"] for r in out].count("W") == 1
                and [r["outcome"] for r in out].count("C") == 18))
    res.append(("2 rows carry arm, reading, group judge_reason and gold",
                all(r["arm"] == "e_cloud" and r["benchmark"] == "np_cd_first20" and r["group"] == "judge_reason"
                    for r in out) and len(out) == 20))
    res.append(("3 gate line: floor held, 1 of 20", gate["floor_held"] is True and gate["unanswered"] == 1))
    # 4 to 6: D-1214 point 4, the floor dropped the single group (3 unanswered of 20)
    rows3 = group_rows(ab, 3)
    dropped = {"rows": None, "empty": {}, "record": {"group": None, "one_group": "only judge_reason was run"},
               "no_score": "no cloud group is a comparator: each run group is past D-241's abstain floor"}
    out2, gate2 = [], {}
    try:
        out2, gate2 = crc.rows_from_cloud(dropped, {"judge_reason": rows3}, {"judge_reason": {"c00": "abstain"}},
                                          "np_cd_first40", "e_cloud", ofr, ab, 0.05)
    except crc.Refused:
        pass
    res.append(("4 floor dropped: the figure is still taken from judge_reason (20 rows)", len(out2) == 20))
    res.append(("5 floor dropped: unanswered passed as missing (F 3, A 0)",
                [r["outcome"] for r in out2].count("F") == 3 and [r["outcome"] for r in out2].count("A") == 0))
    res.append(("6 floor dropped: gate line beside, floor not held, the reply reader's abstain counted",
                gate2.get("floor_held") is False and gate2.get("reply_reader_abstain") == 3
                and "passed" in gate2.get("floor_line", "")))
    res.append(("7 another no-score reason is refused",
                refused(lambda: crc.rows_from_cloud({"rows": None, "no_score": "the cloud arm was not run"},
                                                    {"judge_reason": rows3}, {}, "np_cd_first20", "e", ofr, ab, 0.05))))
    res.append(("8 a judge_direct group is refused",
                refused(lambda: crc.rows_from_cloud(chosen, {"judge_reason": rows1, "judge_direct": rows1}, {},
                                                    "np_cd_first20", "e", ofr, ab, 0.05))))
    res.append(("9 the judge_reason group not read is refused",
                refused(lambda: crc.rows_from_cloud(chosen, {}, {}, "np_cd_first20", "e", ofr, ab, 0.05))))
    res.append(("10 an item twice is refused",
                refused(lambda: crc.rows_from_cloud(chosen, {"judge_reason": rows1 + rows1[:1]}, {},
                                                    "np_cd_first20", "e", ofr, ab, 0.05))))
    res.append(("11 pins hold in SCORE_WT", not refused(lambda: crc.check_pins(base))))
    # wiring through the real beta_read.cloud_arm: only the group rows and reply reasons are invented
    beta_read = nr.beta_read
    state = {"rows": rows3}

    def fake_group(benchmark, prompts, run, by_key, set_file, group, *, steering):
        return [dict(r) for r in state["rows"]]

    def fake_reasons(benchmark, prompts, run, group):
        return {r["item_id"]: "abstain" for r in state["rows"] if r["label"] == ab}

    def fake_main(argv):
        beta_read.cloud_arm("contradoc", "P", {"judge_reason": Path("R")}, {}, "S", None)
        return 0

    real_group, real_reasons, real_main = beta_read.gate_score.cloud_arm, beta_read._reply_reasons, nr.main
    real_arm = beta_read.cloud_arm
    beta_read.gate_score.cloud_arm, beta_read._reply_reasons, nr.main = fake_group, fake_reasons, fake_main
    try:
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            argv = ["cloud", "--reading", "np_cd_first20", "--set-file", "S", "--keys", "K", "--cloud-prompts", "P",
                    "--cloud-reason", "R", "--k", "1", "--out", str(t / "rep.json")]
            code = safe_run(score_wt, t / "rows.jsonl", "e_cloud", argv)
            lines = [json.loads(x) for x in (t / "rows.jsonl").read_text(encoding="utf-8").splitlines()] \
                if (t / "rows.jsonl").exists() else []
            gate = json.loads((t / "rows.jsonl.gate.json").read_text(encoding="utf-8")) \
                if (t / "rows.jsonl.gate.json").exists() else {}
            res.append(("12 through the real cloud_arm, floor dropped: 20 rows, F 3, gate file written",
                        code == 0 and len(lines) == 20 and [r["outcome"] for r in lines].count("F") == 3
                        and gate.get("gates", [{}])[0].get("floor_held") is False))
            res.append(("13 the three wrapped functions are put back",
                        beta_read.cloud_arm is real_arm and beta_read.gate_score.cloud_arm is fake_group
                        and beta_read._reply_reasons is fake_reasons))
            state["rows"] = rows1
            argv40 = [x if x != "np_cd_first20" else "np_cd_first40" for x in argv]
            code = safe_run(score_wt, t / "rows40.jsonl", "e_cloud", argv40)
            lines = [json.loads(x) for x in (t / "rows40.jsonl").read_text(encoding="utf-8").splitlines()] \
                if (t / "rows40.jsonl").exists() else []
            res.append(("14 np_cd_first40, floor held: the reader's choice, A 1 (the reply reader's abstain)",
                        code == 0 and len(lines) == 20 and [r["outcome"] for r in lines].count("A") == 1
                        and all(r["benchmark"] == "np_cd_first40" for r in lines)))
            argv41 = [x if x != "np_cd_first20" else "np_cd_n41_14" for x in argv]
            code = safe_run(score_wt, t / "rows41.jsonl", "e_cloud", argv41)
            lines = [json.loads(x) for x in (t / "rows41.jsonl").read_text(encoding="utf-8").splitlines()] \
                if (t / "rows41.jsonl").exists() else []
            res.append(("18 np_cd_n41_14 through the real cloud_arm: one row an item, reading np_cd_n41_14, group judge_reason",
                        code == 0 and len(lines) == 20 and all(r["benchmark"] == "np_cd_n41_14" and r["group"] == "judge_reason"
                                                               for r in lines)))
            res.append(("15 an existing rows file is refused",
                        refused(lambda: crc.run(score_wt, t / "rows.jsonl", "e_cloud", argv))))
            other = [x if x != "np_cd_first20" else "np_cd" for x in argv]
            res.append(("16 reading np_cd (the 60) is refused here",
                        refused(lambda: crc.run(score_wt, t / "r3.jsonl", "e_cloud", other))))
            nr.main = lambda a: 4
            res.append(("17 the reader's own non-zero exit is returned and nothing written",
                        safe_run(score_wt, t / "r4.jsonl", "e_cloud", argv) == 4 and not (t / "r4.jsonl").exists()))
    finally:
        beta_read.gate_score.cloud_arm, beta_read._reply_reasons, nr.main = real_group, real_reasons, real_main
    return res


def old_floor(cloud, group_rows, unanswered, reading, arm, outcome_from_reason):
    raise crc.Refused("reading %s has no cloud score: %s" % (reading, cloud.get("no_score") or "no rows"))


def main(score_wt):
    first = proofs(score_wt)
    real_floor, real_pins = crc.floor_rows, dict(crc.PINS)
    crc.floor_rows = old_floor
    try:
        n1 = not all(ok for _, ok in proofs(score_wt))
    finally:
        crc.floor_rows = real_floor
    crc.PINS["newpools_read.py"] = "e2b8ba296885f28d7a61e28340ee3f7100b71576320cc06cff1ee4e9fd1e861f"
    try:
        n2 = not all(ok for _, ok in proofs(score_wt))
    finally:
        crc.PINS.clear()
        crc.PINS.update(real_pins)
    real_readings = crc.READINGS
    crc.READINGS = ("np_cd_first20", "np_cd_first40")
    try:
        n3 = not all(ok for _, ok in proofs(score_wt))
    finally:
        crc.READINGS = real_readings
    restored = proofs(score_wt)
    for name, ok in first:
        print("%s %s" % ("PASS" if ok else "FAIL", name))
    print("neutralised (floor path as 206229a4: refused) failed: %s" % n1)
    print("neutralised (newpools_read pin e2b8ba29) failed: %s" % n2)
    print("neutralised (readings without np_cd_n41_14) failed: %s" % n3)
    if all(ok for _, ok in first) and n1 and n2 and n3 and all(ok for _, ok in restored):
        print("all checks ran clean (%d, the three neutralised failed, restored passed)" % len(first))
        return 0
    print("FAIL cd_cloud_rows_capture checks")
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else str(HERE.parents[1])))
