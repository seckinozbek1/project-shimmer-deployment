#!/usr/bin/env python3
"""Check 712 (#202, beta item 64): tools/time_study.py reads time_split.json files and prints the time study.

Proofs, each run as built (passes), neutralised (must fail), restored and run again (passes), on invented
fixtures only (no model, no network, no real run):
  split:   the phases (workload, setup, between entries, boot, close) carry the shares, billed seconds and the
           per-document time of an invented split, and the shares add to 100;
  pair:    two runs on one machine type print side by side; a pair on different or unrecorded machine types is
           refused;
  factors: a difference is attributed only to recorded factors; none recorded means not attributed.
"""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools"))

import time_study as ts  # noqa: E402


def _split(machine, workload, entries=4, boot=100.0, setup=200.0, between=100.0, tail=40.0, term=60.0):
    billed = workload + boot + setup + between + tail + term
    cats = {"workload": workload, "provider_boot": boot, "setup": setup, "between_entries": between,
            "tail": tail, "termination_wait": term, "controller_gaps": 0.0, "unattributed": 0.0}
    return {"schema": 1, "machine_type": machine, "billed_seconds": billed, "usd": 1.0, "entry_count": entries,
            "categories": {k: {"seconds": v, "share": v / billed, "usd": 0.0} for k, v in cats.items()}}


def _write(folder, name, rec):
    d = Path(folder) / name
    d.mkdir()
    (d / "time_split.json").write_text(json.dumps(rec), encoding="utf-8")
    return str(d)


def _try(fn):
    try:
        return fn()
    except ts.StudyError:
        return "refused"


def observe_split():
    with tempfile.TemporaryDirectory() as tmp:
        run = ts.load_run(_write(tmp, "a", _split("gpu_x", 500.0)))
    rws = {n: (round(s, 1), round(h, 3), round(p, 1)) for n, s, h, p in ts.rows(run)}
    return {"billed": run["billed"], "boot": rws["boot"], "close": rws["close"], "workload": rws["workload"],
            "share_total": round(sum(h for _, _, h, _ in ts.rows(run)), 6),
            "text_has_billed": "billed 1000 s" in ts.render_one(run)}


def expected_split():
    return {"billed": 1000.0, "boot": (100.0, 0.1, 25.0), "close": (100.0, 0.1, 25.0),
            "workload": (500.0, 0.5, 125.0), "share_total": 1.0, "text_has_billed": True}


def neutralise_split():
    return patch.object(ts, "PHASES", tuple((n, k if n != "close" else ("tail",)) for n, k in ts.PHASES))


def observe_pair():
    with tempfile.TemporaryDirectory() as tmp:
        a = ts.load_run(_write(tmp, "a", _split("gpu_x", 500.0)))
        b = ts.load_run(_write(tmp, "b", _split("gpu_x", 400.0)))
        c = ts.load_run(_write(tmp, "c", _split("gpu_y", 400.0)))
        blank = _write(tmp, "d", dict(_split("gpu_x", 400.0), machine_type=None))
    return {"same": "B-A" in ts.render_two(a, b), "other_type": _try(lambda: ts.render_two(a, c)),
            "unrecorded": _try(lambda: ts.load_run(blank))}


def expected_pair():
    return {"same": True, "other_type": "refused", "unrecorded": "refused"}


def neutralise_pair():
    real = ts.render_two

    def loose(a, b, fa=None, fb=None):
        return real(dict(a, machine_type="x"), dict(b, machine_type="x"), fa, fb)
    return patch.object(ts, "render_two", loose)


def observe_factors():
    with tempfile.TemporaryDirectory() as tmp:
        a = ts.load_run(_write(tmp, "a", _split("gpu_x", 500.0)))
        b = ts.load_run(_write(tmp, "b", _split("gpu_x", 400.0)))
    none = ts.render_two(a, b)
    one = ts.render_two(a, b, {"commit": {"value": "aaa"}, "seed": 1}, {"commit": {"value": "bbb"}, "seed": 1})
    return {"none": "not attributed" in none, "one": "differing recorded factors: commit" in one,
            "no_invented": "seed" not in one.split("attribution")[1]}


def expected_factors():
    return {"none": True, "one": True, "no_invented": True}


def neutralise_factors():
    return patch.object(ts, "render_two", lambda a, b, fa=None, fb=None: "attribution: speedup due to everything")


PROOFS = ("split", "pair", "factors")


def run_group(number="712"):
    done = []
    for name in PROOFS:
        space = globals()
        observe, expected, neutralise = space["observe_" + name], space["expected_" + name], space["neutralise_" + name]
        try:
            first = observe()
            with neutralise():
                try:
                    broken = observe()
                except Exception as exc:  # noqa: BLE001 - a neutralised proof may raise; that is its failure
                    broken = "raised %s" % type(exc).__name__
            again = observe()
        except Exception as exc:  # noqa: BLE001
            return "FAIL", "%s: %s %s" % (name, type(exc).__name__, str(exc)[:300])
        if first != expected():
            return "FAIL", "%s as built: %s" % (name, str(first)[:600])
        if broken == expected():
            return "FAIL", "%s still passes when neutralised" % name
        if again != expected():
            return "FAIL", "%s after restore: %s" % (name, str(again)[:400])
        done.append(name)
    return "PASS", "%d proofs, each neutralise, fail, restore, pass, no model: the time study reads phases, refuses cross-type pairs and attributes only recorded factors (%s)" % (len(done), ", ".join(done))


if __name__ == "__main__":
    print(run_group())
