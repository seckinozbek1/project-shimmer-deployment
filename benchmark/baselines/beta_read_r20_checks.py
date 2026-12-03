"""Proofs for benchmark/baselines/beta_read_r20.py (rule 20, D-1143), on invented rows only: no model, no key.

P1 the known sample reads (pinned: no score; r20: figure 0.9 with the gate over).
P2 neutralised: the line not lifted, the known sample is refused; restored, it reads again.
P3 an arm over the line gets its figure, the gate "over" beside it, and the claim against it keeps its difference with
   "gate failed"; an arm within the line gets no claim gate.
P4 an arm with no rows stays "no score".
P5 a beta_read.py that is not the pinned file is refused before any read.
One line per proof, PASS or FAIL, then a summary; exit 1 on any failure.

    py -3.12 -X utf8 benchmark/baselines/beta_read_r20_checks.py
"""
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import beta_read_r20 as r20  # noqa: E402
import beta_read_checks as bc  # noqa: E402

R, S = 200, 50


def caught(call):
    try:
        call()
    except ValueError as exc:
        return str(exc)
    return None


def p1():
    s = r20.known_sample()
    return s["r20"] == 0.9 and s["pinned"].startswith("no score"), str(s)[:160]


def p2():
    saved = r20.LIFT
    r20.LIFT = r20.LINE
    try:
        refused = caught(r20.known_sample)
    finally:
        r20.LIFT = saved
    restored = caught(r20.known_sample) is None
    return bool(refused) and restored, "neutralised: %r; restored ok %s" % ((refused or "")[:90], restored)


def p3():
    with tempfile.TemporaryDirectory() as tmp:
        set_file = bc.cd_set(tmp, 20)
        rep = r20.score_r20("cd", set_file, {"system": bc.arm(bc.cd_rows(20, 19)),
                                              "b1": bc.arm(bc.cd_rows(20, 17, abstain=1), {"i18": r20.beta_read.MISSING}),
                                              "cloud": bc.arm(bc.cd_rows(20, 18, abstain=1))}, resamples=R, shuffles=S)
    b1, cloud = rep["arms"]["b1"], rep["arms"]["cloud"]
    cb, cc = rep["claims"]["b1"], rep["claims"]["cloud"]
    ok = (isinstance(b1["figure"], float) and abs(b1["figure"] - 0.85) < 1e-9 and b1["gate_passed"] is False
          and " over " in b1["gate"] and cloud["gate_passed"] is True and " within " in cloud["gate"]
          and cb.get("gate") == r20.GATE_FAILED and "difference" in cb and "gate" not in cc and "difference" in cc)
    return ok, "b1 %r %s; claim b1 %s %s; claim cloud gate %s" % (b1["figure"], b1["gate"][:40], cb.get("gate"),
                                                                 cb.get("difference"), cc.get("gate"))


def p4():
    with tempfile.TemporaryDirectory() as tmp:
        set_file = bc.cd_set(tmp, 20)
        rep = r20.score_r20("cd", set_file, {"system": bc.arm(bc.cd_rows(20, 19)),
                                              "b1": {"rows": None, "empty": {}, "record": {}, "no_score": "not run"}},
                            resamples=R, shuffles=S)
    fig = rep["arms"]["b1"]["figure"]
    return fig == "no score: not run" and "gate" not in rep["arms"]["b1"], repr(fig)


def p5():
    saved = r20.BETA_READ_SHA256
    r20.BETA_READ_SHA256 = "0" * 64
    try:
        refused = caught(r20.pinned_beta)
    finally:
        r20.BETA_READ_SHA256 = saved
    return bool(refused) and caught(r20.pinned_beta) is None, (refused or "")[:80]


def main():
    results = []
    for name, proof in (("P1 known sample", p1), ("P2 neutralised and restored", p2), ("P3 gate beside the figure", p3),
                        ("P4 no rows stays no score", p4), ("P5 pin", p5)):
        try:
            ok, detail = proof()
        except Exception as exc:  # a crash is a failure, said plainly
            ok, detail = False, "%s: %s" % (type(exc).__name__, str(exc)[:160])
        results.append(ok)
        print("%s %s: %s" % ("PASS" if ok else "FAIL", name, detail))
    print("%s %d of %d" % ("PASS" if all(results) else "FAIL", sum(results), len(results)))
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
