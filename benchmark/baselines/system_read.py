#!/usr/bin/env python3
"""The reader of record of Shimmer (quote-checked), the system of QUOTE-CHECKED-A (D-1150, D-1152, phase A).

Shimmer is the declared system of config/shimmer_system.json, read by scripts/shimmer_system.py. Under
`quote_checked` it is the pipeline (B3) and the bare open model (B1) on the same items, composed after the two
arms ran by the rule of arm (d) of NEWPOOLS. This reader holds no scoring of its own and no copy of the rule:

- the rule and the figures are quote_read.py's (held to the SHA-256 the config declares, by shimmer_system);
- the label set is read from the adapters' declared vocabulary (fallback_read_v2.install, D-1131, D-1139) and
  B1's comparator floor is counted over the items a B1 pass holds (b1_floor_v2.install, D-1142), each after its
  own known sample; the pinned readers (beta_read.py, fallback_read.py, quote_read.py) stay byte for byte;
- the NEWPOOLS readings (np_cd, np_st, np_sem) are registered through newpools_read when --newpools is given.

Printed first, per set: "Shimmer (quote-checked)" with its figure and coverage, the selection line, the rule 2
kept and taken counts and the rule 1 replacements (so nobody reads B1's answers as the pipeline's), the counts
by relation; then "pipeline alone" and "bare model (B1)" beside it, with the allowed wording. Then the recorded
reader's own lines follow with their old arm names, (a) plain Shimmer, (b) B1, (c) fallback, (d) quote gate.
A set whose runs hold no quote field at all is shown with (c) in the composed system's place and its reason in
one line (rule 20). Under `frozen_baseline` nothing is composed: recorded figures are reproduced by the pinned
readers, and this reader refuses.

    py -3.12 -X utf8 benchmark/baselines/system_read.py [--newpools] [--paper-map M] [--article-map M] read ARGS...
        ARGS are quote_read.py's own (--reading blocks, or --plan PLAN.json; --k 1 --out REPORT.json)

Writes quote_read's one JSON report (refusing to overwrite it) and beside it REPORT.json.system.json with the
system record and the headline lines. Prints counts and figures only.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for _p in (ROOT / "scripts", HERE):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import shimmer_system  # noqa: E402

HEADLINE = "Shimmer (quote-checked)"
PIPELINE = "pipeline alone"
BARE = "bare model (B1)"
WORDING = ("allowed wording against the bare model: \"at the bare model's level\" unless the (d) minus B1 interval lies "
           "above zero; never \"better than the bare model\" otherwise; part of the system's answers are B1's")
PHASE_LINE = "composed after the two arms ran (phase A); a single product run is the pipeline part only"


def install(newpools=False, paper_map=None, article_map=None):
    """The rule module (held to its declared bytes) with the v2 label set and B1 floor installed in this process."""
    qr = shimmer_system.composing_rule()
    import b1_floor_v2
    import fallback_read_v2
    if newpools:
        import newpools_read as npr
        npr.register()
        if paper_map:
            npr.install_paper_map(paper_map)
        if article_map:
            npr.install_article_map(article_map)
    fallback_read_v2.install(qr)
    b1_floor_v2.install(qr)
    return qr


def system_lines(report, record):
    """The composed system first, then the pipeline alone and B1 beside it. Counts and figures only."""
    lines = ["system: %s (%s; %s); %s" % (record["name"], record["system"], record["decision"], record["selected"]),
             PHASE_LINE]
    for s in report["sets"]:
        arms, q, c = s["arms"], s["quote_gate"], s["counts"]
        if q["scored"]:
            k = q["counts"]
            lines.append("set %s %s: %.4f, coverage %s" % (s["reading"], HEADLINE, q["figure"], q["coverage_line"]))
            lines.append("  kept the pipeline's label on %d of %d differing items, took B1's on %d; rule 1 took B1 for %d "
                         "unreadable pipeline labels; %d final unreadable" % (
                             k["rule2_kept_shimmer"], k["rule2_applied"], k["rule2_took_b1"],
                             c["fallback_replacements"], k["final_unreadable"]))
            for rel, v in k["by_relation"].items():
                lines.append("  by relation %s: applied %d, kept %d, took B1 %d" % (
                    rel, v["applied"], v["kept_shimmer_right"] + v["kept_shimmer_wrong"],
                    v["took_b1_right"] + v["took_b1_wrong"]))
        else:
            f = arms["fallback"]
            lines.append("set %s %s: %s; shown in its place: (c) fallback %.4f, coverage %s" % (
                s["reading"], HEADLINE, q["note"], f["figure"], f["coverage_line"]))
        lines.append("  %s: %.4f, coverage %s" % (PIPELINE, arms["shimmer"]["figure"], arms["shimmer"]["coverage_line"]))
        lines.append("  %s: %.4f, coverage %s" % (BARE, arms["b1"]["figure"], arms["b1"]["coverage_line"]))
        lines.append("  " + WORDING)
    lines.append("recorded reader lines follow with their NEWPOOLS arm names: (a) plain Shimmer, (b) B1, (c) fallback, "
                  "(d) quote gate and fallback")
    return lines


def read(specs, out, *, k=None, log=None, build=None, qr=None):
    """One read through quote_read.read (k = 1, written once), then the system record beside it."""
    qr = qr or shimmer_system.composing_rule()
    record = shimmer_system.record()
    report = qr.read(specs, out, k=k, log=log, build=build)
    lines = system_lines(report, record)
    side = Path(str(out) + ".system.json")
    with open(side, "x", encoding="utf-8") as stream:
        stream.write(json.dumps({"schema": "system-read-v1", "system": record, "report": str(out),
                                 "lines": lines}, indent=1, sort_keys=True) + "\n")
    return report, lines


def _strip(argv, name, flag=False):
    argv = list(argv)
    if name not in argv:
        return argv, (False if flag else None)
    i = argv.index(name)
    if flag:
        del argv[i]
        return argv, True
    if i + 1 >= len(argv):
        raise ValueError("%s needs a value" % name)
    value = argv[i + 1]
    del argv[i:i + 2]
    return argv, value


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    name = shimmer_system.boot()
    if name != shimmer_system.QUOTE_CHECKED:
        print("system_read: system %s is not composed; recorded figures are reproduced by the pinned readers "
              "(beta_read.py, fallback_read.py, quote_read.py)" % name, file=sys.stderr)
        return 4
    try:
        argv, newpools = _strip(argv, "--newpools", flag=True)
        argv, paper_map = _strip(argv, "--paper-map")
        argv, article_map = _strip(argv, "--article-map")
        argv, plan = _strip(argv, "--plan")
        argv, k = _strip(argv, "--k")
        argv, out = _strip(argv, "--out")
        argv, log = _strip(argv, "--log")
        if not argv or argv[0] != "read":
            raise ValueError("the first word is read")
        rest = argv[1:]
        qr = install(newpools, paper_map, article_map)
        if plan:
            if rest:
                raise ValueError("with --plan give no set flags")
            p, specs = qr._specs_from_plan(plan)
            k = k if k is not None else p.get("k")
            out = out or p.get("out")
            log = log or p.get("log")
        else:
            specs = qr._specs_from_argv(rest)
        if out is None or k is None:
            raise ValueError("give --k and --out")
        report, lines = read(specs, out, k=int(k), log=log, qr=qr)
    except SystemExit:
        raise
    except Exception as exc:
        print("system_read stopped: %s" % shimmer_system.rule_module().beta_read.refusal_text(exc), file=sys.stderr)
        return 4
    for line in lines + qr.summary_lines(report):
        print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
