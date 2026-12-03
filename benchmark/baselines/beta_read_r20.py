#!/usr/bin/env python3
"""beta_read.py read under rule 20 (RULES_20261201.md, D-1143): every arm with rows gets a figure.

beta_read.score (beta_read.py SHA-256 eed0f5d1..., pinned, not edited) writes "no score: n of N not answered
(p percent), over 5 percent (D-871)" in place of an arm's figure when more than 5 percent of its items are not
answered, and then "no score: <arm> has no figure" in place of each claim against that arm. Rule 20 says every arm
gets a number, unanswered items count wrong, and the gate result is stated beside the figure, never in place of it.

This module imports beta_read.py unchanged and replaces, in this process only, beta_read.score with score_r20, which
differs in one place: the D-871 coverage line is a gate result, not a stop.

- every arm with rows gets its figure (every item not answered is ABSTAIN, wrong, as beta_read already counts it),
  its interval, chance test and per-class lines, computed by beta_read.score itself with the coverage line lifted;
- each arm carries `gate`: "coverage <share> within|over the 5 percent line (D-871); reported under rule 20
  (D-1143)", and `gate_passed` true or false;
- each claim whose two arms include one over the line carries `gate`: "gate failed" with the arms named; its
  difference, interval, chance test and bar words stay beside it;
- an arm with no rows at all (not run, no comparator group) stays "no score: ..." as before: no rows, no number.

Before any read a known sample is read: an invented 20-document ContraDoc arm with 2 of 20 not answered must get
"no score" from the pinned score and a float figure with "over" in its gate from this one; else the read stops.

    py -3.12 -X utf8 benchmark/baselines/beta_read_r20.py read ARGS...     (ARGS are beta_read.py read's own)
"""
from __future__ import annotations

import hashlib
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for _p in (str(HERE), str(ROOT / "scripts"), str(ROOT / "tools"), str(HERE.parent / "adapters")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import beta_read  # noqa: E402  (unchanged; held to its pin below)

SCHEMA = "beta-read-r20-v1"
BETA_READ_SHA256 = "eed0f5d1d15c826aeddcaecdb2c8aa6219e48afe43e7eef9dbc510a87fe40c67"
OLD_SCORE = beta_read.score
LINE = beta_read.COVERAGE_MAX
GATE = "coverage %.3f %s the %d percent line (D-871); reported under rule 20 (D-1143)"
GATE_FAILED = "gate failed"
LIFT = 1.0   # the line the computation runs under: no arm with rows is left without a figure


def own_sha256():
    return hashlib.sha256(Path(__file__).read_bytes()).hexdigest()


def pinned_beta():
    got = hashlib.sha256(Path(beta_read.__file__).read_bytes()).hexdigest()
    if got != BETA_READ_SHA256:
        raise ValueError("beta_read.py is not the pinned file (SHA-256 %s...)" % BETA_READ_SHA256[:8])


def score_r20(reading, set_file, arms, **kw):
    """beta_read.score with the D-871 line read as a gate beside the figure (rule 20)."""
    saved = beta_read.COVERAGE_MAX
    beta_read.COVERAGE_MAX = LIFT   # lifted for the computation only
    try:
        rep = OLD_SCORE(reading, set_file, arms, **kw)
    finally:
        beta_read.COVERAGE_MAX = saved
    failed = []
    for name, entry in rep["arms"].items():
        share = entry.get("not_answered_share")
        if share is None:
            continue
        over = share > LINE
        entry["gate"] = GATE % (share, "over" if over else "within", round(100 * LINE))
        entry["gate_passed"] = not over
        if over:
            failed.append(name)
    for other, claim in rep["claims"].items():
        gone = [a for a in ("system", other) if a in failed]
        if gone and "result" not in claim:
            claim["gate"] = GATE_FAILED
            claim["gate_why"] = "over the coverage line: %s (rule 20: computed and reported beside the gate)" % ", ".join(gone)
    rep["coverage_rule"] = ("ABSTAIN, empty, refused, unparsed and missing are not answered and count wrong; over %d "
                            "percent is a gate result beside the figure (D-871 read under rule 20, D-1143)" % round(100 * LINE))
    rep["schema"] = "%s + %s (beta_read_r20.py %s)" % (rep["schema"], SCHEMA, own_sha256())
    return rep


def known_sample():
    """Refused (ValueError) unless the pinned score gives no figure and score_r20 a figure with the gate over."""
    gold_of = lambda i: beta_read.gate_score._adapter("contradoc").SPEC.label("FLAG" if i % 2 else "CLEAR")  # noqa: E731
    rows = []
    for i in range(20):
        g = gold_of(i)
        rows.append({"item_id": "i%02d" % i, "cluster": "d%02d" % i, "label": "ABSTAIN" if i >= 18 else g, "gold": g})
    arm = {"rows": rows, "empty": {}, "record": {}, "no_score": None}
    with tempfile.TemporaryDirectory(prefix="beta_read_r20_sample_") as tmp:
        set_file = Path(tmp) / "cd_set.json"
        set_file.write_text(json.dumps({"contradoc": [{"document_id": "d%02d" % i, "item_id": "i%02d" % i,
                                                       "group": "d%02d" % i} for i in range(20)]}), encoding="utf-8")
        old = OLD_SCORE("cd", set_file, {"system": arm}, resamples=200, shuffles=50)["arms"]["system"]
        new = score_r20("cd", set_file, {"system": arm}, resamples=200, shuffles=50)["arms"]["system"]
    ok = (isinstance(old.get("figure"), str) and old["figure"].startswith("no score")
          and isinstance(new.get("figure"), float) and abs(new["figure"] - 0.9) < 1e-9
          and new.get("gate_passed") is False and " over " in new.get("gate", ""))
    if not ok:
        raise ValueError("known sample of rule 20 not read as expected: pinned %r, r20 %r %r"
                         % (old.get("figure"), new.get("figure"), new.get("gate")))
    return {"pinned": old["figure"], "r20": new["figure"], "gate": new["gate"]}


def install():
    """Replace beta_read.score in this process only, after the pin and the known sample."""
    pinned_beta()
    sample = known_sample()
    beta_read.score = score_r20
    return sample


def uninstall():
    beta_read.score = OLD_SCORE


def summary_gate_lines(report):
    out = []
    for name in beta_read.ARMS:
        a = report["arms"].get(name) or {}
        if a.get("gate"):
            out.append("%s gate: %s" % (name, a["gate"]))
    for other in ("b1", "cloud"):
        c = report["claims"].get(other) or {}
        if c.get("gate"):
            out.append("%s: %s, %s" % (c["claim"], c["gate"], c["gate_why"]))
    return out


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    try:
        sample = install()
    except Exception as exc:
        print("beta_read_r20 stopped: %s" % beta_read.refusal_text(exc), file=sys.stderr)
        return 4
    print("beta_read_r20: rule 20 (D-1143), known sample read (pinned %r, r20 %.4f); beta_read.py %s, this file %s"
          % (sample["pinned"][:12], sample["r20"], BETA_READ_SHA256[:8], own_sha256()[:8]))
    real_lines = beta_read.summary_lines

    def lines(report):
        return real_lines(report) + summary_gate_lines(report)
    beta_read.summary_lines = lines
    try:
        return beta_read.main(argv)
    finally:
        beta_read.summary_lines = real_lines


if __name__ == "__main__":
    sys.exit(main())
