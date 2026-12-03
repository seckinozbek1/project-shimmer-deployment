#!/usr/bin/env python3
"""fallback_read with the label set read from the benchmark's declared vocabulary (D-1131, D-1139).

fallback_read.py (SHA-256 21a7f2ee..., pinned in NEWPOOLS_PREREG sections 4 and 11 and by newpools_read and
quote_read) types the ContraDoc label set as the class names {"FLAG", "CLEAR"}, while the rows its own builders
give (beta_read through judge_read.label_rows and the scorer) carry the adapter's spellings. Every ContraDoc row
of Shimmer and B1 was therefore "outside_label_set" (0.0 percent readable) and the fallback arm's figure came
only from the step for unreadable items. That file is left byte for byte as it is, so every read already made
with it can be made again.

This module imports fallback_read.py unchanged (and, for the NEWPOOLS readings, newpools_read.py and quote_read.py
unchanged, each held to its pin by its own code) and replaces, in this process only, the one function
fallback_read.label_set with label_set_declared:

- a benchmark whose adapter declares CLASS_SETTINGS keeps CLASS_SETTINGS[setting], as before (SciTab);
- any other benchmark takes the labels its adapter declares in SPEC.labels (mapping.Spec: FLAG, CLEAR and
  UNDECIDED to the benchmark's own label, None meaning ABSTAIN); for ContraDoc that is the two spellings of
  benchmark/adapters/contradoc/adapter.py. No label is typed here.

A row whose label is none of the declared spellings stays "outside_label_set", counted as before. Before any
read a known sample is read first: for every reading in beta_read.READINGS, one synthetic row per declared label
must come back readable (coverage 1.0, no replacement), else the read stops with no score.

Figures read with this module are a re-scoring of saved runs, not a new look at any set: they are reported
beside the figures fallback_read.py gave, never in their place. The report's schema says "fallback-read-v2"
and names this file's SHA-256; the "modules" entry still names the unchanged fallback_read.py.

    py -3.12 -X utf8 benchmark/baselines/fallback_read_v2.py read ARGS...
        ARGS are fallback_read.py's own (--reading cd|st_a|st_b blocks, or --plan PLAN.json; --k 1 --out ...)
    py -3.12 -X utf8 benchmark/baselines/fallback_read_v2.py newpools [--paper-map M] [--article-map M] fallback|quote read ARGS...
        the same through newpools_read.py (readings np_cd, np_st, np_sem); quote gives arms (a) to (d)
"""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import fallback_read as fr  # noqa: E402  (unchanged; beta_read held to its pin by fallback_read itself)

SCHEMA = "fallback-read-v2"
FALLBACK_READ_SHA256 = "21a7f2eee75b76a47ae59b1950ab5a15bcf58020facec9b5182288dc6d5d6ffa"
OLD_LABEL_SET = fr.label_set
OLD_SCHEMA = fr.SCHEMA
NOTE = "label set from the adapter's declared vocabulary; a re-scoring of saved runs, reported beside the fallback_read.py figures"


def own_sha256():
    return hashlib.sha256(Path(__file__).read_bytes()).hexdigest()


def pinned_fallback():
    got = hashlib.sha256(Path(fr.__file__).read_bytes()).hexdigest()
    if got != FALLBACK_READ_SHA256:
        raise ValueError("fallback_read.py is not the pinned file (SHA-256 %s...)" % FALLBACK_READ_SHA256[:8])


def label_set_declared(benchmark, setting):
    """The benchmark's declared labels: CLASS_SETTINGS[setting] where the adapter declares class settings, else
    the values of the adapter's SPEC.labels (None, meaning ABSTAIN, left out). Refused when nothing is declared."""
    adapter = fr.gate_score._adapter(benchmark)
    settings = getattr(adapter, "CLASS_SETTINGS", None)
    if settings is not None:
        return set(settings[setting])
    spec = getattr(adapter, "SPEC", None)
    labels = {v for v in (spec.labels.values() if spec is not None else ()) if v is not None}
    if not labels:
        raise ValueError("benchmark %s declares no label vocabulary" % benchmark)
    return labels


def known_sample(benchmark, setting, label_set=None):
    """Read a synthetic sample first: one item per declared label, Shimmer and B1 both right, read through the
    label set in force (fallback_read.label_set as now installed, or the one given). Returns (coverage, counts);
    refused (ValueError) unless every item is readable and none replaced."""
    labels = sorted(label_set_declared(benchmark, setting))
    rows = [{"item_id": "k%02d" % n, "cluster": "c%02d" % n, "label": lab, "gold": lab} for n, lab in enumerate(labels)]
    _arms, counts, coverage = fr.build_arms({"rows": rows, "empty": {}}, {"rows": [dict(r) for r in rows], "empty": {}},
                                            (label_set or fr.label_set)(benchmark, setting))
    if coverage != {"shimmer": 1.0, "b1": 1.0, "fallback": 1.0} or counts["fallback_replacements"]:
        raise ValueError("known sample of %s not read: coverage %s, replacements %s" % (
            benchmark, coverage, counts["fallback_replacements_by_reason"]))
    return coverage, counts


def check_known_samples(label_set=None):
    """The known sample of every (benchmark, setting) pair in beta_read.READINGS, read before any score."""
    done = set()
    for r in fr.beta_read.READINGS.values():
        pair = (r["benchmark"], r["setting"])
        if pair not in done:
            known_sample(*pair, label_set=label_set)
            done.add(pair)
    return sorted(done, key=str)


def install(qr=None):
    """Replace fallback_read.label_set (and the report schema) in this process only; returns the pairs checked."""
    pinned_fallback()
    fr.label_set = label_set_declared
    tag = "%s (%s; fallback_read_v2.py %s)" % (SCHEMA, NOTE, own_sha256())
    fr.SCHEMA = tag
    if qr is not None:
        qr.SCHEMA = qr.SCHEMA.split(" + ")[0] + " + " + tag
    return check_known_samples()


def uninstall(qr=None):
    fr.label_set = OLD_LABEL_SET
    fr.SCHEMA = OLD_SCHEMA
    if qr is not None:
        qr.SCHEMA = qr.SCHEMA.split(" + ")[0]


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    try:
        if not argv or argv[0] not in ("read", "newpools"):
            raise ValueError("the first word is read or newpools")
        if argv[0] == "newpools":
            import newpools_read as npr  # its own pin check runs on import
            npr.register()
            pairs = install(npr.qr)
            runner, rest = npr.main, argv[1:]
        else:
            pairs = install()
            runner, rest = fr.main, argv
    except Exception as exc:
        print("fallback_read_v2 stopped: %s" % fr.beta_read.refusal_text(exc), file=sys.stderr)
        return 4
    print("fallback_read_v2: %s; known sample read for %d benchmark settings; fallback_read.py %s, this file %s"
          % (NOTE, len(pairs), FALLBACK_READ_SHA256[:8], own_sha256()[:8]))
    return runner(rest)


if __name__ == "__main__":
    sys.exit(main())
