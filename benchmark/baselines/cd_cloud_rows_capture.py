"""ContraDoc with the new Shimmer (CONTRADOC_NEWSHIMMER_PREREG_20261203 sections 4 and 8, D-1273, D-1277): read the
cloud arm once through newpools_read.py (unchanged) and keep its per-item outcomes. A copy of
external/s05/CD_FRESH_60/score/cloud_rows_capture.py (6d572295, CONTRADOC_FRESH_PREREG_20261202, D-1214 points 1 and
4; left as it is: its pins serve the near-copy reads), changed only in its newpools_read.py pin (the reader that
holds np_cd_n41_14) and in taking that reading beside the two first-N readings.

    py -3.12 -X utf8 cd_cloud_rows_capture.py <SCORE_WT> <ROWS_OUT> <ARM> cloud --reading np_cd_n41_14
        --set-file FIRST_N_SET_IDS.json --keys ... --cloud-prompts ... --cloud-reason RUN --k 1 --out REPORT.json

<SCORE_WT> is a worktree holding the pinned readers (newpools_read.py 9f9d838a, budgeted_score.py a668d50f,
beta_read.py eed0f5d1, gate_score.py 74d6c3d0). Everything after <ARM> is newpools_read.py's own command line, passed
unchanged: the reading is the one k = 1 look, its log line and report are newpools_read's own. Only the readings
np_cd_first20, np_cd_first40 and np_cd_n41_14 are taken, and only the judge_reason group (the declared cloud form; a judge_direct
run is refused).

While it runs, three reader functions are wrapped (each called unchanged, its result returned unchanged):
beta_read.cloud_arm (the reader's own choice and record), gate_score.cloud_arm as beta_read calls it (each group's
labelled rows) and beta_read._reply_reasons (why each unanswered item gave no answer). After a clean exit (0) one
line per item is written to <ROWS_OUT>: {"item_id", "arm": <ARM>, "outcome", "gold", "benchmark": <reading>,
"group": "judge_reason"}; the outcome is budgeted_score.outcome_from_reason of a reason:
- the reader chose judge_reason (within beta_read's 5 percent abstain floor): an unanswered item carries its
  recorded reason (abstain, unparsed, ...), any other item "correct" when its label equals its gold, else "wrong";
- D-1214 point 4: beta_read's floor dropped the single group (record group None, "no cloud group is a comparator"):
  the cloud figure is still taken from judge_reason, its rows as gate_score.cloud_arm gave them, every unanswered
  item passed as "missing" (F), the floor result written beside as a gate line, never in place of the figure.
No reason is mapped by hand. A gate file <ROWS_OUT>.gate.json (counts only) records the group, items, unanswered,
the floor (doc_judge.BAR_MAX_B1_ABSTAIN), whether the reader's floor held, and how many unanswered items the reply
reader called abstain. Prints counts only (N, C, W, A, F); never a label, a gold or an item id. Refuses an existing
<ROWS_OUT> or gate file, a reading other than the three, a group other than judge_reason, a judge_reason group not read,
and a row set that is not one row per item.

Exit: newpools_read's own code when it is not 0; 3 a refusal here; 0 written.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

PINS = {
    "newpools_read.py": "9f9d838a011743ecd642c823469b0df482095be5f96e22a57683abdb1a45942d",
    "budgeted_score.py": "a668d50f0537263b7c2bba91022fea3425e92639e54b7da8a215ebeb2138fe34",
    "beta_read.py": "eed0f5d1d15c826aeddcaecdb2c8aa6219e48afe43e7eef9dbc510a87fe40c67",
    "gate_score.py": "74d6c3d0869d037b70d92fba5a22b5de6abed77a5ccd3ccc3689fdc0ad284957",
}
READINGS = ("np_cd_first20", "np_cd_first40", "np_cd_n41_14")
GROUP = "judge_reason"
FLOOR_DROPPED = "no cloud group is a comparator"


class Refused(Exception):
    pass


def check_pins(folder):
    import hashlib
    for name, want in PINS.items():
        got = hashlib.sha256((Path(folder) / name).read_bytes()).hexdigest()
        if got != want:
            raise Refused("%s is not the pinned file (SHA-256 %s...)" % (name, want[:8]))


def _row(item, arm, reason, gold, reading, outcome_from_reason):
    return {"item_id": item, "arm": arm, "outcome": outcome_from_reason(reason), "gold": gold, "benchmark": reading,
            "group": GROUP}


def floor_rows(cloud, group_rows, unanswered, reading, arm, outcome_from_reason):
    """D-1214 point 4: the single judge_reason group past beta_read's abstain floor still gives the cloud figure;
    every unanswered item is passed as missing (F). Any other reason for no score is refused."""
    if FLOOR_DROPPED not in str(cloud.get("no_score") or ""):
        raise Refused("reading %s has no cloud score: %s" % (reading, cloud.get("no_score") or "no rows"))
    return [_row(r["item_id"], arm, "missing" if r["item_id"] in unanswered else
                 ("correct" if r["label"] == r["gold"] else "wrong"), r["gold"], reading, outcome_from_reason)
            for r in group_rows]


def rows_from_cloud(cloud, groups, reasons, reading, arm, outcome_from_reason, abstain_label, floor):
    """(rows, gate) of the judge_reason group from beta_read.cloud_arm's result and the captured group rows."""
    if set(groups) - {GROUP}:
        raise Refused("reading %s: a group other than %s was run" % (reading, GROUP))
    if GROUP not in groups:
        raise Refused("reading %s: the %s group was not read" % (reading, GROUP))
    record = cloud.get("record") or {}
    group_rows = groups[GROUP]
    seen = set()
    for r in group_rows:
        if r["item_id"] in seen:
            raise Refused("reading %s: an item appears twice" % reading)
        seen.add(r["item_id"])
    unanswered = {r["item_id"] for r in group_rows if r["label"] == abstain_label}
    said_abstain = sum(1 for i in unanswered if (reasons.get(GROUP) or {}).get(i, "abstain") == "abstain")
    if cloud.get("rows") is not None:
        if record.get("group") != GROUP:
            raise Refused("reading %s: the reader chose %s" % (reading, record.get("group")))
        empty = dict(cloud.get("empty") or {})
        if set(empty) - seen:
            raise Refused("reading %s: an unanswered item is not among the rows" % reading)
        floor_held, rule = True, "reader's choice (within the abstain floor)"
        out = []
        for r in cloud["rows"]:
            item = r["item_id"]
            if item in empty:
                reason = empty[item]
            elif r["label"] == abstain_label:
                reason = "abstain"
            else:
                reason = "correct" if r["label"] == r["gold"] else "wrong"
            out.append(_row(item, arm, reason, r["gold"], reading, outcome_from_reason))
        if {r["item_id"] for r in out} != seen:
            raise Refused("reading %s: the reader's rows are not the group's rows" % reading)
    else:
        out = floor_rows(cloud, group_rows, unanswered, reading, arm, outcome_from_reason)
        floor_held, rule = False, "D-1214 point 4: judge_reason past the abstain floor, unanswered passed as missing (F)"
    gate = {"reading": reading, "group": GROUP, "items": len(group_rows), "unanswered": len(unanswered),
            "reply_reader_abstain": said_abstain, "floor": floor, "floor_held": floor_held,
            "floor_line": "%s: %d of %d unanswered against the %.0f percent floor, %s" % (
                GROUP, len(unanswered), len(group_rows), 100 * floor, "held" if floor_held else "passed"),
            "rule": rule}
    return out, gate


def counts(rows):
    by = {}
    for r in rows:
        c = by.setdefault(r["benchmark"], {"N": 0, "C": 0, "W": 0, "A": 0, "F": 0})
        c["N"] += 1
        c[r["outcome"]] += 1
    return by


def run(score_wt, rows_out, arm, nr_argv):
    base = Path(score_wt) / "benchmark" / "baselines"
    check_pins(base)
    rows_out = Path(rows_out)
    gate_out = rows_out.with_name(rows_out.name + ".gate.json")
    if rows_out.exists() or gate_out.exists():
        raise Refused("the rows file or its gate file exists: each is written once")
    for p in (str(base), str(Path(score_wt))):
        if p not in sys.path:
            sys.path.insert(0, p)
    import newpools_read as nr  # pins its own readers on import
    import budgeted_score as bs
    import doc_judge
    beta_read = nr.beta_read
    core, leading = list(nr_argv), []
    for name in ("--paper-map", "--article-map"):
        try:
            core, value = nr._strip_option(core, name)
        except ValueError as exc:
            raise Refused(str(exc))
        if value is not None:
            leading += [name, value]
    if not core or core[0] != "cloud":
        raise Refused("the reader's first word here is cloud")
    nr_argv = leading + core
    rest = list(core[1:])
    rest, _k = nr._strip_option(rest, "--k")
    rest, _o = nr._strip_option(rest, "--out")
    rest, _l = nr._strip_option(rest, "--log")
    readings = [s["reading"] for s in nr._cloud_specs_from_argv(rest)]
    if not readings or any(r not in READINGS for r in readings):
        raise Refused("the readings here are np_cd_first20, np_cd_first40 or np_cd_n41_14")
    captured, groups, reasons = [], [], []
    original_arm, original_group, original_reasons = beta_read.cloud_arm, beta_read.gate_score.cloud_arm, \
        beta_read._reply_reasons

    def wrapped_arm(*args, **kwargs):
        groups.append({})
        reasons.append({})
        result = original_arm(*args, **kwargs)
        captured.append(result)
        return result

    def wrapped_group(*args, **kwargs):
        result = original_group(*args, **kwargs)
        group = args[5] if len(args) > 5 else kwargs.get("group")
        if groups:
            groups[-1][group] = result
        return result

    def wrapped_reasons(*args, **kwargs):
        result = original_reasons(*args, **kwargs)
        group = args[3] if len(args) > 3 else kwargs.get("group")
        if reasons:
            reasons[-1][group] = result
        return result

    beta_read.cloud_arm, beta_read.gate_score.cloud_arm, beta_read._reply_reasons = \
        wrapped_arm, wrapped_group, wrapped_reasons
    try:
        code = nr.main(list(nr_argv))
    finally:
        beta_read.cloud_arm, beta_read.gate_score.cloud_arm, beta_read._reply_reasons = \
            original_arm, original_group, original_reasons
    if code != 0:
        return code
    if len(captured) != len(readings):
        raise Refused("%d readings named, %d cloud arms read" % (len(readings), len(captured)))
    rows, gates = [], []
    for reading, cloud, g, why in zip(readings, captured, groups, reasons):
        got, gate = rows_from_cloud(cloud, g, why, reading, arm, bs.outcome_from_reason, nr.metrics.ABSTAIN,
                                    doc_judge.BAR_MAX_B1_ABSTAIN)
        rows.extend(got)
        gates.append(gate)
    with open(rows_out, "x", encoding="utf-8", newline="\n") as stream:
        for r in rows:
            stream.write(json.dumps(r, sort_keys=True) + "\n")
    with open(gate_out, "x", encoding="utf-8", newline="\n") as stream:
        stream.write(json.dumps({"gates": gates}, sort_keys=True, indent=1) + "\n")
    for reading, c in counts(rows).items():
        print("cloud rows %s arm %s: N %d, C %d, W %d, A %d, F %d" % (reading, arm, c["N"], c["C"], c["W"], c["A"], c["F"]))
    for gate in gates:
        print("gate line %s: %s" % (gate["reading"], gate["floor_line"]))
    return 0


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if len(argv) < 4:
        print("cd_cloud_rows_capture stopped: give SCORE_WT ROWS_OUT ARM cloud ...", file=sys.stderr)
        return 3
    try:
        return run(argv[0], argv[1], argv[2], argv[3:])
    except Refused as exc:
        print("cd_cloud_rows_capture stopped: %s" % exc, file=sys.stderr)
        return 3


if __name__ == "__main__":
    sys.exit(main())
