"""Read a run's time_split.json and print the time study: the split by phase, with shares, billed seconds and per-document time.

Beta item 64 (#202). The time study was written by hand; this reader prints it from the records. It reads the
time_split.json files tools/launch_time_split.py wrote (a file, or a folder searched for them; several files of one
machine type are summed) and changes nothing. Phases: workload, setup, between entries, boot (provider boot),
close (tail plus the wait for termination), and other (the controller's gaps and what is unattributed). A
document is one batch entry. Two runs print side by side on the same measure (seconds, share, per document); the
pair is refused across machine types or when a type is not recorded (FACTORS-A), and a difference is attributed
only to factors recorded on a side (--factors-a, --factors-b: JSON, a factor record or a name to value map);
with none recorded it says so and attributes nothing. Counts, seconds and US dollars only.

    py -3.12 -X utf8 tools/time_study.py RUN [RUN2] [--factors-a F.json --factors-b F.json]

Proof: tools/time_study_checks.py (fixtures only; check 712).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

PHASES = (("workload", ("workload",)), ("setup", ("setup",)), ("between entries", ("between_entries",)),
          ("boot", ("provider_boot",)), ("close", ("tail", "termination_wait")),
          ("other", ("controller_gaps", "unattributed")))


class StudyError(ValueError):
    """The records cannot be read as asked (none found, a missing field, or a refused comparison)."""


def find_splits(path):
    p = Path(path)
    files = [p] if p.is_file() else sorted(p.rglob("time_split.json"))
    if not files:
        raise StudyError("no time_split.json under %s" % p.name)
    return files


def load_run(path):
    """One run: the split files summed (one machine type only) into seconds per phase, entries, billed, USD."""
    total = {name: 0.0 for name, _ in PHASES}
    billed = usd = 0.0
    entries = 0
    types = set()
    for file in find_splits(path):
        with open(file, encoding="utf-8") as handle:
            rec = json.load(handle)
        try:
            cats = rec["categories"]
            types.add(rec.get("machine_type"))
            billed += float(rec["billed_seconds"])
            usd += float(rec.get("usd", 0.0))
            entries += int(rec["entry_count"])
            for name, keys in PHASES:
                total[name] += sum(float((cats.get(k) or {}).get("seconds", 0.0)) for k in keys)
        except (KeyError, TypeError, ValueError) as exc:
            raise StudyError("%s is not a time split (%s)" % (file.name, type(exc).__name__))
    if len(types) != 1 or None in types:
        raise StudyError("refused: the split files of one run must record one machine type (FACTORS-A)")
    if entries <= 0 or billed <= 0:
        raise StudyError("refused: no entries or no billed time recorded")
    return {"machine_type": types.pop(), "billed": billed, "usd": usd, "entries": entries, "phases": total}


def rows(run):
    out = []
    for name, _ in PHASES:
        sec = run["phases"][name]
        out.append((name, sec, sec / run["billed"], sec / run["entries"]))
    return out


def read_factors(path):
    if not path:
        return {}
    with open(path, encoding="utf-8") as handle:
        rec = json.load(handle)
    rec = rec.get("factors", rec)
    return {k: (v.get("value") if isinstance(v, dict) and "value" in v else v) for k, v in rec.items()}


def render_one(run):
    lines = ["machine %s, %d documents, billed %.0f s, %.2f USD, %.1f s billed per document" % (
        run["machine_type"], run["entries"], run["billed"], run["usd"], run["billed"] / run["entries"]),
        "%-16s %9s %7s %12s" % ("phase", "seconds", "share", "s/document")]
    for name, sec, share, per in rows(run):
        lines.append("%-16s %9.1f %6.1f%% %12.1f" % (name, sec, 100 * share, per))
    return "\n".join(lines)


def render_two(a, b, fa=None, fb=None):
    if a["machine_type"] != b["machine_type"]:
        raise StudyError("refused: runs on different machine types are never compared (FACTORS-A, D-389 ruling 2)")
    lines = ["machine %s; A: %d documents, billed %.0f s; B: %d documents, billed %.0f s" % (
        a["machine_type"], a["entries"], a["billed"], b["entries"], b["billed"]),
        "%-16s %9s %7s %9s | %9s %7s %9s | %9s" % ("phase", "A s", "A %", "A s/doc", "B s", "B %", "B s/doc",
                                                    "B-A s/doc")]
    for (name, sa, ha, pa), (_, sb, hb, pb) in zip(rows(a), rows(b)):
        lines.append("%-16s %9.1f %6.1f%% %9.1f | %9.1f %6.1f%% %9.1f | %+9.1f" % (
            name, sa, 100 * ha, pa, sb, 100 * hb, pb, pb - pa))
    lines.append("%-16s %9.0f %7s %9.1f | %9.0f %7s %9.1f | %+9.1f" % (
        "billed", a["billed"], "", a["billed"] / a["entries"], b["billed"], "", b["billed"] / b["entries"],
        b["billed"] / b["entries"] - a["billed"] / a["entries"]))
    fa, fb = fa or {}, fb or {}
    if not fa and not fb:
        lines.append("attribution: no factor recorded on either side; the difference is not attributed")
    else:
        diff = sorted(k for k in set(fa) | set(fb) if fa.get(k) != fb.get(k))
        lines.append("attribution: differing recorded factors: %s" % (", ".join(diff) if diff else "none"))
        if len(diff) > 1:
            lines.append("more than one factor differs: the difference is one joint row, not split")
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("runs", nargs="+")
    parser.add_argument("--factors-a")
    parser.add_argument("--factors-b")
    args = parser.parse_args(argv)
    try:
        if len(args.runs) > 2:
            raise StudyError("one run or two runs only")
        runs = [load_run(r) for r in args.runs]
        text = render_one(runs[0]) if len(runs) == 1 else render_two(
            runs[0], runs[1], read_factors(args.factors_a), read_factors(args.factors_b))
    except (StudyError, OSError, ValueError) as exc:
        print(str(exc))
        return 2
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
