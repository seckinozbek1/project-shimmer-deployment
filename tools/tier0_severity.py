#!/usr/bin/env python3
"""Severity-weighted scoring of the Tier 0 writer's replies (D-1537), a report BESIDE the frozen figures and never in their place.

    py -3.12 -X utf8 tools/tier0_severity.py --dev DEV.json --replies R.jsonl --form form3 [--part choose|report|all]
                                             [--verdicts MEANING_REPLIES.jsonl] --out REPORT.json

The frozen figures (right, fault_fixed, left_alone: tools/output_quality_set.py) are not touched and are not recomputed here
differently: this module reads the same key (tools/tier0_dev_set.key_of) and the same reader (tools/output_quality.from_reply)
and adds, per reply and in total, what each mistake costs by config/tier0_severity.json:

  meaning_break          heaviest: a change the key did not ask for that flips a negation word (output_quality.negation_changed)
                         or that the meaning check (tools/tier0_meaning.py verdicts) answered with anything but ok;
  missed_planted_fault   a planted fault the reply left (the frozen fault_fixed reading), except one of spelling_kinds;
  needless_change        a change the key did not ask for that is neither of the others;
  spelling_slip          lightest: a missed planted fault of spelling_kinds, or a needless change that differs from its old words
                         only in letters (same number of words, each within spelling_distance edits of its partner).

A change is asked for when its place overlaps a planted fault's place (or one of its alternatives). A fix of a planted
negation fault is therefore never a meaning break. Unnecessary changes (every change not asked for, whatever its class) are
counted apart, and so are the replies that changed a clean document. Another module's scorer calls `row` or `report`.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path[:0] = [str(HERE), str(HERE / "runpod_jobs")]
CONFIG = ROOT / "config" / "tier0_severity.json"
SCHEMA = "tier0-severity-report-v1"
CLASSES = ("meaning_break", "missed_planted_fault", "needless_change", "spelling_slip")


class Refused(ValueError):
    pass


def need(ok, why):
    if not ok:
        raise Refused(why)


def config(path=None):
    cfg = json.loads(Path(path or CONFIG).read_text(encoding="utf-8"))
    need(set(cfg["weights"]) == set(CLASSES), "the weights name exactly %s" % ", ".join(CLASSES))
    need(all(isinstance(v, (int, float)) and v >= 0 for v in cfg["weights"].values()), "a weight is a number from 0")
    w = cfg["weights"]
    need(w["meaning_break"] > w["missed_planted_fault"] > w["needless_change"] > w["spelling_slip"],
         "the weights must fall from a meaning break to a missed planted fault, a needless change and a spelling slip")
    return cfg


def distance(a, b):
    """Edit distance between two words."""
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i]
        for j, y in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (x != y)))
        prev = cur
    return prev[-1]


def letters_only(old, new, cfg):
    """Whether the new words are the old ones with letters changed: the same number of words, each within spelling_distance edits
    of its partner, and not the same words."""
    a, b = old.casefold().split(), new.casefold().split()
    return bool(a) and a != b and len(a) == len(b) and all(distance(x, y) <= cfg["spelling_distance"] for x, y in zip(a, b))


def missed_class(kind, cfg):
    """The class of a planted fault the reply left: a slip in spelling where its kind is one of spelling_kinds."""
    return "spelling_slip" if kind in cfg["spelling_kinds"] else "missed_planted_fault"


def asked_for(change, faults):
    """Whether a change's place overlaps a planted fault's place or one of its alternatives."""
    if change["start"] < 0:
        return False
    for f in faults:
        for x in (f, *f.get("or", [])):
            if change["start"] < x["end"] and x["start"] < change["end"]:
                return True
    return False


def row(doc, raw, faults, kind=None, answers=None, cfg=None):
    """{class: [what it counts], unnecessary, weighted, ...} of one reply. `answers`: {change id: meaning answer} from the
    meaning check (an answer, or None for a change that has no verdict), or None when the check was not run (then only the code
    flag makes a meaning break). A change with no verdict is a rejection, as the filter makes it: a meaning break, and counted
    apart in `missing_verdict`. `kind`: the planted fault's kind."""
    import output_quality as oq
    import output_quality_set as oqs
    cfg = cfg or config()
    found = {c: [] for c in CLASSES}
    missing = []
    output, why = oq.from_reply(doc["id"], doc["text"], raw, rules=False)
    if output is None:
        for f in faults:
            found[missed_class(kind, cfg)].append(f["find"])
        return finish(found, [], why, cfg, missing)
    lists, needless = oq.negation_words(), []
    for c in output["changes"]:
        if asked_for(c, faults):
            continue
        needless.append(c["id"])
        flipped = oq.negation_changed(c["old"], c["new"], lists)
        said = (answers or {}).get(c["id"])
        absent = answers is not None and said is None
        if absent:
            missing.append(c["id"])
        if flipped or absent or (said is not None and said != "ok"):
            found["meaning_break"].append({"id": c["id"], "old": c["old"], "new": c["new"], "negation_changed": flipped,
                                           "meaning_answer": said, "missing_verdict": absent})
        elif letters_only(c["old"], c["new"], cfg):
            found["spelling_slip"].append(c["id"])
        else:
            found["needless_change"].append(c["id"])
    for f in faults:
        if not oqs.fixed(doc, f, output["proposed"]):
            found[missed_class(kind, cfg)].append(f["find"])
    return finish(found, needless, None, cfg, missing)


def finish(found, needless, why, cfg, missing=()):
    weighted = sum(cfg["weights"][c] * len(found[c]) for c in CLASSES)
    return {"counts": {c: len(found[c]) for c in CLASSES}, "found": found, "unnecessary_changes": len(needless),
            "missing_verdict": len(missing), "weighted": weighted, "unreadable": why}


def report(rows, cfg=None):
    """The totals over rows {document id: row(...)}: per class, the weighted sum, its mean per document, and the unnecessary
    changes (and the documents that were changed without a fault) counted apart."""
    cfg = cfg or config()
    counts = {c: sum(r["counts"][c] for r in rows.values()) for c in CLASSES}
    total = sum(cfg["weights"][c] * counts[c] for c in CLASSES)
    return {"schema": SCHEMA, "decision": "D-1537", "weights": cfg["weights"], "documents": len(rows), "counts": counts,
            "weighted_by_class": {c: cfg["weights"][c] * counts[c] for c in CLASSES}, "weighted_total": total,
            "weighted_mean_per_document": total / len(rows) if rows else 0.0,
            "unnecessary_changes": sum(r["unnecessary_changes"] for r in rows.values()),
            "documents_with_unnecessary_changes": sorted(i for i, r in rows.items() if r["unnecessary_changes"]),
            "unreadable": sorted(i for i, r in rows.items() if r["unreadable"]),
            "missing_verdicts": sum(r["missing_verdict"] for r in rows.values()),
            "documents_with_missing_verdicts": sorted(i for i, r in rows.items() if r["missing_verdict"]),
            "note": "beside the frozen figures right, fault_fixed and left_alone, never in their place"}


def lines(value):
    c = value["counts"]
    return ["severity (D-1537), %d documents: weighted total %.1f, per document %.2f" % (
                value["documents"], value["weighted_total"], value["weighted_mean_per_document"]),
            "  " + ", ".join("%s %d" % (k, c[k]) for k in CLASSES),
            "  unnecessary changes %d in %d documents; unreadable replies %d; changes with no verdict %d" % (
                value["unnecessary_changes"], len(value["documents_with_unnecessary_changes"]), len(value["unreadable"]),
                value["missing_verdicts"])]


def main(argv=None):
    import tier0_dev_set
    import tier0_meaning
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    ap.add_argument("--dev", required=True)
    ap.add_argument("--replies", required=True)
    ap.add_argument("--form", default="form3", help="the reply id suffix after @")
    ap.add_argument("--part", choices=("choose", "report", "all"), default="all")
    ap.add_argument("--verdicts")
    ap.add_argument("--out", required=True)
    ap.add_argument("--reads-locked", default=None, help="the decision id of an allowed look (D-1575): held-out ids and files are then read")
    a = ap.parse_args(argv)
    try:
        cfg, mcfg = config(), tier0_meaning.config()
        tier0_meaning.refuse_held_out(paths=[a.dev, a.replies] + ([a.verdicts] if a.verdicts else []), cfg=mcfg, reads_locked=a.reads_locked)
        dev = json.loads(Path(a.dev).read_text(encoding="utf-8"))
        tier0_meaning.refuse_held_out([d["id"] for d in dev["documents"]], cfg=mcfg, reads_locked=a.reads_locked)
        replies = {r["id"]: r for r in tier0_meaning.replies_of(a.replies)}
        verdicts = tier0_meaning.verdicts_of(a.verdicts) if a.verdicts else None
        rows = {}
        for d in dev["documents"]:
            if a.part != "all" and d["part"] != a.part:
                continue
            r = replies.get("%s@%s" % (d["id"], a.form))
            doc, faults = tier0_dev_set.key_of(d)
            ok = r is not None and r.get("ok", True) and isinstance(r.get("text"), str)
            answers = None
            if verdicts is not None and ok:
                answers = {}
                for c in tier0_meaning.changes_of(r, doc["text"]) or []:
                    answer, _share, why = tier0_meaning.verdict_for(verdicts, r["id"], c, doc["text"], mcfg)
                    answers[c["id"]] = None if why == "no verdict" else answer
            rows[d["id"]] = row(doc, r["text"] if ok else "", faults, (d.get("fault") or {}).get("kind"), answers, cfg)
        value = report(rows, cfg)
        p = Path(a.out)
        need(not p.exists(), "%s exists already" % p)
        p.write_text(json.dumps(value, indent=1) + "\n", encoding="utf-8", newline="\n")
        print("\n".join(lines(value)))
        return 0
    except (Refused, OSError, ValueError, KeyError, SystemExit) as exc:
        print("refused: %s" % exc)
        return 2


if __name__ == "__main__":
    sys.exit(main())
