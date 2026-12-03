#!/usr/bin/env python3
"""The "Shimmer with fallback" scorer (NEWPOOLS_PREREG_DRAFT section 4; beta_read.py at cf07f9bd is the scorer of record).

It reuses beta_read's own row builders unchanged (the B3 rows through gate_score.system_arm and
judge_read.label_rows, the B1 rows through pair_judge.finished_pass and judge_read.b1_rows, the group choice
by choice_read.choose_group) and adds one arm and the paired figures. Plain Shimmer and B1 are scored as
beta_read scores them (an item not answered is ABSTAIN, counted wrong). Added here, Python only, no model:

- Fallback arm: per item Shimmer's label, except where Shimmer is ABSTAIN, empty, unreadable or outside the
  label set; there B1's label for the same item; if B1's is unreadable too, ABSTAIN (wrong).
- Full-coverage scores for Shimmer, B1 and fallback (ContraDoc accuracy, SciTab and SEM-TAB macro-F1 in the
  declared class setting), coverage printed beside each; no coverage cut-off.
- Counts: items where Shimmer and B1 are both readable and differ, with Shimmer right and wrong among them;
  the fallback replacements (with the reason of each kind).
- Paired difference fallback minus B1 per set: BCa paired cluster bootstrap (beta_read's clusters, resamples
  and seed), 95 percent two-sided; exact McNemar for ContraDoc.
- Pooled over several sets in one call: item-weighted and set-equal pooled difference, BCa cluster bootstrap
  over all clusters of all sets; "lower bound above -3 points: yes/no" for the 3-point margin.

    py -3.12 -X utf8 benchmark/baselines/fallback_read.py read
        --reading cd|st_a|st_b --set-file SET_IDS --keys KEY [KEY ...] (--b3-session S [...] | --b3-runs RUNS.json)
        --b1-pass PROMPTS RUN [--b1-pass PROMPTS RUN ...]        (this block repeats for each further set)
        --k 1 --out REPORT.json [--log LOG]
    py -3.12 -X utf8 benchmark/baselines/fallback_read.py read --plan PLAN.json

PLAN.json: {"k": 1, "out": "...", "log": "...", "sets": [{"reading": "cd", "set_file": "...", "keys": [...],
"b3_session": [...] or "b3_runs": "...", "b1_pass": [["PROMPTS", "RUN"], ...]}, ...]}

Prints counts and figures only; writes one JSON report and refuses to overwrite it.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
import tempfile
import time
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for _path in (ROOT / "scripts", ROOT / "tools", HERE, HERE.parent / "adapters"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

import beta_read  # noqa: E402  (the scorer of record, imported unchanged)
import gate_score  # noqa: E402
import score_negotiation as sn  # noqa: E402
from common import metrics  # noqa: E402

SCHEMA = "fallback-read-v1"
BETA_READ_COMMIT = "cf07f9bd"
BETA_READ_SHA256 = "eed0f5d1d15c826aeddcaecdb2c8aa6219e48afe43e7eef9dbc510a87fe40c67"
K = beta_read.K
RESAMPLES = beta_read.RESAMPLES
LEVEL = 0.95
ALPHA = 1 - LEVEL
MARGIN = 0.03
ABSTAIN = metrics.ABSTAIN
MISSING = beta_read.MISSING
ARM_NAMES = ("shimmer", "b1", "fallback")


def pinned_source():
    """beta_read must be the file of commit cf07f9bd, byte for byte; refused when it drifted."""
    got = hashlib.sha256(Path(beta_read.__file__).read_bytes()).hexdigest()
    if got != BETA_READ_SHA256:
        raise ValueError("beta_read.py is not the file of commit %s" % BETA_READ_COMMIT)


# ---------------------------------------------------------------------------
# the rows


def label_set(benchmark, setting):
    if benchmark == "contradoc":
        return {"FLAG", "CLEAR"}
    return set(gate_score._adapter(benchmark).CLASS_SETTINGS[setting])


def unreadable_reasons(arm, labels):
    """{item id: reason} for every item of one arm with no readable label: ABSTAIN, empty, refused, unparsed,
    missing (the arm's own empty record, as beta_read keeps it), or a label outside the label set."""
    out = {}
    empty = arm.get("empty") or {}
    for r in arm["rows"]:
        i = r["item_id"]
        if i in empty:
            out[i] = "missing" if empty[i] == MISSING else "empty"
        elif r["label"] == ABSTAIN:
            out[i] = "abstain"
        elif r["label"] not in labels:
            out[i] = "outside_label_set"
    return out


def plain_rows(arm, reasons):
    """The arm's rows as beta_read scores them: a not answered item is ABSTAIN, the other labels untouched."""
    return [dict(r, label=ABSTAIN) if r["item_id"] in reasons and reasons[r["item_id"]] != "outside_label_set" else dict(r)
            for r in arm["rows"]]


def build_arms(system, b1, labels):
    """The three arms' rows and the counts, from Shimmer's and B1's {rows, empty}."""
    if system.get("rows") is None or b1.get("rows") is None:
        raise ValueError("the fallback needs both Shimmer rows and B1 rows")
    s_by = {r["item_id"]: r for r in system["rows"]}
    b_by = {r["item_id"]: r for r in b1["rows"]}
    if sorted(s_by) != sorted(b_by) or len(s_by) != len(system["rows"]) or len(b_by) != len(b1["rows"]):
        raise ValueError("Shimmer and B1 do not hold the same items")
    for i in s_by:
        if (s_by[i]["gold"], s_by[i]["cluster"]) != (b_by[i]["gold"], b_by[i]["cluster"]):
            raise ValueError("Shimmer and B1 give one item another gold or cluster")
    s_bad = unreadable_reasons(system, labels)
    b_bad = unreadable_reasons(b1, labels)
    fall, replaced = [], Counter()
    differs = right = wrong = 0
    for i in sorted(s_by):
        s, b = s_by[i], b_by[i]
        s_ok, b_ok = i not in s_bad, i not in b_bad
        if s_ok:
            final = s["label"]
            if b_ok and b["label"] != s["label"]:
                differs += 1
                right += s["label"] == s["gold"]
                wrong += s["label"] != s["gold"]
        else:
            replaced[s_bad[i]] += 1
            final = b["label"] if b_ok else ABSTAIN
        fall.append({"item_id": i, "cluster": s["cluster"], "gold": s["gold"], "label": final})
    n = len(s_by)
    final_unreadable = sum(1 for r in fall if r["label"] == ABSTAIN or r["label"] not in labels)
    arms = {"shimmer": plain_rows(system, s_bad), "b1": plain_rows(b1, b_bad), "fallback": fall}
    for name in arms:
        arms[name] = sorted(arms[name], key=lambda r: r["item_id"])
    counts = {"items": n, "shimmer_unreadable": len(s_bad), "b1_unreadable": len(b_bad),
              "both_unreadable": len(set(s_bad) & set(b_bad)),
              "differs": differs, "differs_shimmer_right": right, "differs_shimmer_wrong": wrong,
              "fallback_replacements": sum(replaced.values()),
              "fallback_replacements_by_reason": dict(sorted(replaced.items())),
              "fallback_final_unreadable": final_unreadable}
    coverage = {"shimmer": (n - len(s_bad)) / n, "b1": (n - len(b_bad)) / n, "fallback": (n - final_unreadable) / n}
    return arms, counts, coverage


# ---------------------------------------------------------------------------
# figures


def _pairs(rows):
    return [(r["label"], r["gold"]) for r in rows]


def _r(x):
    return None if x is None else round(x, 6)


def _words_points(x):
    return "%+.2f points" % (100 * x)


def mcnemar_exact(fallback, b1):
    """(fallback right and B1 wrong, B1 right and fallback wrong, two-sided exact p) over the same items."""
    f = {r["item_id"]: r["label"] == r["gold"] for r in fallback}
    b = {r["item_id"]: r["label"] == r["gold"] for r in b1}
    only_f = sum(1 for i in f if f[i] and not b[i])
    only_b = sum(1 for i in f if b[i] and not f[i])
    n = only_f + only_b
    if n == 0:
        return only_f, only_b, 1.0
    k = min(only_f, only_b)
    tail = sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
    return only_f, only_b, min(1.0, 2 * tail)


def _parts(sets, resamples=None):
    """One part per cluster of every set: a Counter of (set index, arm, label, gold). Clusters of two
    sets are never the same cluster."""
    parts = []
    for si, s in enumerate(sets):
        by = {}
        for arm in ("fallback", "b1"):
            for r in s["arms"][arm]:
                by.setdefault(r["cluster"], Counter())[(si, arm, r["label"], r["gold"])] += 1
        parts.extend(by[c] for c in sorted(by))
    return parts


def _diff_statistic(sets, mode):
    """The fallback-minus-B1 difference on a summed part: per set the reading's measure on each arm; pooled by
    item count ("item") or by set ("equal"); a set with no item in a resample is left out of it."""
    def stat(combined):
        if not combined:
            return None
        per = []
        for si, s in enumerate(sets):
            f = [(k[2], k[3]) for k, n in sorted(combined.items()) if k[0] == si and k[1] == "fallback" for _ in range(int(n))]
            b = [(k[2], k[3]) for k, n in sorted(combined.items()) if k[0] == si and k[1] == "b1" for _ in range(int(n))]
            if not f:
                continue
            per.append((len(f), gate_score.measure(s["benchmark"], f, s["setting"])
                        - gate_score.measure(s["benchmark"], b, s["setting"])))
        if not per:
            return None
        if mode == "item":
            return sum(n * d for n, d in per) / sum(n for n, _d in per)
        return sum(d for _n, d in per) / len(per)
    return stat


def paired_difference(sets, mode, resamples=RESAMPLES):
    stat = _diff_statistic(sets, mode)
    parts = _parts(sets)
    est, lo, hi, undefined = sn.bca(stat, parts, alpha=ALPHA, resamples=resamples, seed=beta_read.BOOTSTRAP_SEED)
    return {"value": _r(est), "points": None if est is None else round(100 * est, 2), "interval": [_r(lo), _r(hi)],
            "level": LEVEL, "undefined_mass": undefined, "clusters": len(parts), "resamples": resamples,
            "seed": beta_read.BOOTSTRAP_SEED, "method": "BCa cluster bootstrap (score_negotiation.bca), one part a cluster"}


def margin_words(lo):
    ok = lo is not None and lo > -MARGIN
    return "lower bound above -3 points: %s" % ("yes" if ok else "no")


def arm_figures(s):
    out = {}
    for name in ARM_NAMES:
        rows = s["arms"][name]
        out[name] = {"figure": _r(gate_score.measure(s["benchmark"], _pairs(rows), s["setting"])),
                     "coverage": _r(s["coverage"][name]), "coverage_line": "%.1f percent readable" % (100 * s["coverage"][name])}
    return out


def score_set(s, resamples=RESAMPLES):
    """One set's report from its prepared {reading, benchmark, setting, cluster, listed, set_name, arms, counts, coverage}."""
    entry = {"reading": s["reading"], "set_name": s["set_name"], "benchmark": s["benchmark"], "class_setting": s["setting"],
             "cluster": s["cluster"], "items": s["counts"]["items"], "clusters": len(set(s["listed"].values())),
             "arms": arm_figures(s), "counts": s["counts"]}
    one = [s]
    entry["fallback_minus_b1"] = paired_difference(one, "item", resamples)
    entry["fallback_minus_b1"]["margin"] = margin_words(entry["fallback_minus_b1"]["interval"][0])
    sh_b1 = dict(s, arms={"fallback": s["arms"]["shimmer"], "b1": s["arms"]["b1"]})
    entry["shimmer_minus_b1"] = paired_difference([sh_b1], "item", resamples)
    if s["benchmark"] == "contradoc":
        a, b, p = mcnemar_exact(s["arms"]["fallback"], s["arms"]["b1"])
        entry["mcnemar_exact"] = {"fallback_right_b1_wrong": a, "b1_right_fallback_wrong": b, "p": _r(p)}
    return entry


def score_sets(sets, resamples=RESAMPLES):
    report_sets = [score_set(s, resamples) for s in sets]
    pooled = None
    if len(sets) > 1:
        pooled = {"sets": [s["reading"] for s in sets], "items": sum(s["counts"]["items"] for s in sets)}
        for mode, name in (("item", "item_weighted"), ("equal", "set_equal")):
            fig = paired_difference(sets, mode, resamples)
            fig["margin"] = margin_words(fig["interval"][0])
            pooled[name] = fig
    return report_sets, pooled


# ---------------------------------------------------------------------------
# reading the sets (beta_read's builders, as beta_read calls them)


def prepare_set(spec, work):
    """One set's rows from beta_read's builders: B3 rows (b3_runs, shimmer_arm) and B1 rows (b1_arm)."""
    reading = spec["reading"]
    if reading not in beta_read.READINGS:
        raise ValueError("the reading is cd, st_a or st_b")
    r = beta_read.READINGS[reading]
    benchmark, setting = r["benchmark"], r["setting"]
    set_file = spec["set_file"]
    _sha, listed = beta_read._listed(set_file, benchmark)
    by_key = beta_read.keys_by_document(spec["keys"])
    if spec.get("b3_runs"):
        runs = {d: Path(p) for d, p in json.loads(Path(spec["b3_runs"]).read_text(encoding="utf-8")).items()}
    else:
        runs, _no_run = beta_read.b3_runs(spec.get("b3_session") or [], benchmark, Path(work) / "entries")
    system = beta_read.shimmer_arm(benchmark, runs, by_key, set_file, Path(work) / "system")
    passes = [tuple(x) for x in spec.get("b1_pass") or []]
    if not passes:
        raise ValueError("no B1 pass given")
    b1 = beta_read.b1_arm(benchmark, passes, by_key, set_file, setting, Path(work) / "b1")
    if b1["rows"] is None:
        raise ValueError(b1["no_score"])
    return prepared(reading, listed, system, b1)


def prepared(reading, listed, system, b1):
    r = beta_read.READINGS[reading]
    benchmark, setting = r["benchmark"], r["setting"]
    arms, counts, coverage = build_arms(system, b1, label_set(benchmark, setting))
    if sorted(x["item_id"] for x in arms["shimmer"]) != sorted(listed):
        raise ValueError("the arms do not hold exactly the set file's items")
    if any(x["cluster"] != listed[x["item_id"]] for x in arms["shimmer"]):
        raise ValueError("an item is not under its set file cluster")
    return {"reading": reading, "set_name": r["set_name"], "benchmark": benchmark, "setting": setting, "cluster": r["cluster"],
            "listed": listed, "arms": arms, "counts": counts, "coverage": coverage}


def read(specs, out, *, k=None, log=None, resamples=RESAMPLES, build=None):
    """The one read of the sets: k = 1 logged for each set before any score, the report written once."""
    if k != K:
        raise ValueError("one look per set (k = 1): k is 1, not %r" % (k,))
    if not specs:
        raise ValueError("no set given")
    beta_read._settled()
    pinned_source()
    out = Path(out)
    if out.exists():
        raise ValueError("the report file exists: a reading is written once")
    seen = set()
    lines, declared = [], []
    for spec in specs:
        if spec.get("reading") not in beta_read.READINGS:
            raise ValueError("the reading is cd, st_a or st_b")
        if spec["reading"] in seen:
            raise ValueError("a reading is given once")
        seen.add(spec["reading"])
        r = beta_read.READINGS[spec["reading"]]
        d = gate_score.declared_set(spec["set_file"], r["benchmark"], r["set_name"])
        declared.append(d)
        lines.append("%s fallback_read k=1 reading=%s set=%s set_sha256=%s logged before any score" % (
            time.strftime("%Y-%m-%dT%H:%M:%S%z"), spec["reading"], r["set_name"], d["set_sha256"]))
    log = Path(log) if log else out.with_name(out.name + ".k1.log")
    with open(log, "a", encoding="utf-8") as stream:
        for line in lines:
            stream.write(line + "\n")
        stream.flush()
    for line in lines:
        print(line)
    with tempfile.TemporaryDirectory(prefix="shimmer_fallback_read_") as work:
        sets = [(build or prepare_set)(spec, Path(work) / ("set%d" % i)) for i, spec in enumerate(specs)]
        report_sets, pooled = score_sets(sets, resamples)
    report = {"schema": SCHEMA, "rule": "NEWPOOLS_PREREG_DRAFT section 4", "k_log": lines, "log_file": str(log),
              "beta_read": {"commit": BETA_READ_COMMIT, "sha256": BETA_READ_SHA256},
              "measure": "full coverage: ABSTAIN, empty, refused, unparsed, missing and outside-label-set count wrong",
              "margin": "lower end of the 95 percent interval compared with -3 points", "sets": report_sets, "pooled": pooled,
              "declared_sets": declared,
              "modules": {"benchmark/baselines/fallback_read.py": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                          "benchmark/baselines/beta_read.py": BETA_READ_SHA256}}
    with open(out, "x", encoding="utf-8") as stream:
        stream.write(json.dumps(report, indent=1, sort_keys=True) + "\n")
    return report


def summary_lines(report):
    """Counts and figures only: no item id, label or gold."""
    lines = []
    for s in report["sets"]:
        a, c = s["arms"], s["counts"]
        lines.append("set %s (%s, %d items in %d %ss)" % (s["reading"], s["set_name"], s["items"], s["clusters"], s["cluster"]))
        for name in ARM_NAMES:
            lines.append("  %s: %.4f, coverage %s" % (name, a[name]["figure"], a[name]["coverage_line"]))
        lines.append("  Shimmer differs from B1 on %d items: Shimmer right %d, wrong %d; fallback replacements %d %s" % (
            c["differs"], c["differs_shimmer_right"], c["differs_shimmer_wrong"], c["fallback_replacements"],
            json.dumps(c["fallback_replacements_by_reason"], sort_keys=True)))
        d = s["fallback_minus_b1"]
        lines.append("  fallback minus B1: %s, %d percent interval %s; %s" % (
            _words_points(d["value"]) if d["value"] is not None else "undefined", round(100 * LEVEL), d["interval"], d["margin"]))
        d2 = s["shimmer_minus_b1"]
        lines.append("  plain Shimmer minus B1: %s, interval %s" % (
            _words_points(d2["value"]) if d2["value"] is not None else "undefined", d2["interval"]))
        if "mcnemar_exact" in s:
            m = s["mcnemar_exact"]
            lines.append("  McNemar exact (fallback against B1): %d against %d, p %s" % (
                m["fallback_right_b1_wrong"], m["b1_right_fallback_wrong"], m["p"]))
    if report["pooled"]:
        p = report["pooled"]
        for name, label in (("item_weighted", "item-weighted"), ("set_equal", "set-equal")):
            d = p[name]
            lines.append("pooled %s over %s (%d items): fallback minus B1 %s, %d percent interval %s; %s" % (
                label, ",".join(p["sets"]), p["items"], _words_points(d["value"]) if d["value"] is not None else "undefined",
                round(100 * LEVEL), d["interval"], d["margin"]))
    return lines


# ---------------------------------------------------------------------------
# command line


def _set_parser():
    p = argparse.ArgumentParser(prog="fallback_read.py read (one set)", add_help=False)
    p.add_argument("--reading", required=True, choices=sorted(beta_read.READINGS))
    p.add_argument("--set-file", required=True)
    p.add_argument("--keys", nargs="+", required=True)
    p.add_argument("--b3-session", action="append", default=[])
    p.add_argument("--b3-runs")
    p.add_argument("--b1-pass", nargs=2, action="append", default=[], metavar=("PROMPTS", "RUN"))
    return p


def _specs_from_argv(rest):
    blocks, current = [], None
    for tok in rest:
        if tok == "--reading":
            current = []
            blocks.append(current)
        if current is None:
            raise ValueError("a set block starts with --reading")
        current.append(tok)
    specs = []
    for block in blocks:
        ns = _set_parser().parse_args(block)
        if bool(ns.b3_session) == bool(ns.b3_runs):
            raise ValueError("give --b3-session or --b3-runs, one of them, for each set")
        specs.append({"reading": ns.reading, "set_file": ns.set_file, "keys": ns.keys, "b3_session": ns.b3_session,
                      "b3_runs": ns.b3_runs, "b1_pass": ns.b1_pass})
    return specs


def _specs_from_plan(path):
    plan = json.loads(Path(path).read_text(encoding="utf-8"))
    specs = []
    for s in plan["sets"]:
        if bool(s.get("b3_session")) == bool(s.get("b3_runs")):
            raise ValueError("give b3_session or b3_runs, one of them, for each set")
        specs.append({"reading": s["reading"], "set_file": s["set_file"], "keys": s["keys"], "b3_session": s.get("b3_session") or [],
                      "b3_runs": s.get("b3_runs"), "b1_pass": s.get("b1_pass") or []})
    return plan, specs


def main(argv=None):
    top = argparse.ArgumentParser(prog="fallback_read.py", description=__doc__.split("\n\n")[0])
    sub = top.add_subparsers(dest="command", required=True)
    p = sub.add_parser("read", allow_abbrev=False)
    p.add_argument("--plan")
    p.add_argument("--k", type=int)
    p.add_argument("--out")
    p.add_argument("--log")
    args, rest = top.parse_known_args(argv)
    try:
        if args.plan:
            if rest:
                raise ValueError("with --plan give no set flags")
            plan, specs = _specs_from_plan(args.plan)
            k = args.k if args.k is not None else plan.get("k")
            out = args.out or plan.get("out")
            log = args.log or plan.get("log")
        else:
            specs, k, out, log = _specs_from_argv(rest), args.k, args.out, args.log
        if out is None or k is None:
            raise ValueError("give --k and --out")
        report = read(specs, out, k=k, log=log)
    except SystemExit:
        raise
    except Exception as exc:
        print("fallback_read stopped: %s" % beta_read.refusal_text(exc), file=sys.stderr)
        return 4
    for line in summary_lines(report):
        print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
