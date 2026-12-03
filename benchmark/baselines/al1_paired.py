#!/usr/bin/env python3
"""Active-learning round 1 (D-1161): paired differences with article-clustered intervals, beside rule 21's per-arm
figures (pre-registration docs/loop/stages/ACTIVE_LEARNING_ROUND1_PREREG_20261202.md section 5). Standard library.

    py -3.12 -X utf8 benchmark/baselines/al1_paired.py --rows ROWS.jsonl --out PAIRED.json

ROWS.jsonl is the rule 21 rows form of budgeted_score.py ({"item_id", "arm", "outcome": C|W|A|F, ...}), arms
B1, B3_before, B3_after, QS_before, QS_after. The cluster of an item is its "article" field, else the part of its
item id before the first ":" (SEM-TAB ids "article:tK:statement").

Per arm: budgeted_score.figures (the pinned scorer, a668d50f, refused when its bytes differ).
Per pair (first minus second): QS_after - QS_before (the headline D), QS_after - B1 and QS_before - B1 (the no-harm
differences), B3_after - B3_before (beside). For each: the difference in BA at budgets 0, 0.05 and 0.10 and in
strict accuracy (C/N), each with a 95 percent percentile interval from a paired cluster bootstrap over articles:
DRAWS draws, seed SEED, the same resampled articles for both arms in every draw. A pair whose two arms do not hold
the same item ids is refused (exit 2).
Words, fixed in the pre-registration:
  headline (BA at 0.05): "Better" lo > 0; "Worse" hi < 0; "No clear change" the interval holds 0 and lies inside
  -0.03 to +0.03; "Inconclusive" the interval holds 0 and reaches beyond -0.03 or +0.03.
  no-harm (BA at 0.05): "no harm shown" lo > -0.03; "harm not ruled out" otherwise.
D and its interval are always computed and written; any gate result is written beside them, never in place.
Exit 0 written, 2 refused.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import budgeted_score as BS  # noqa: E402

BUDGETED_SCORE_SHA256 = "a668d50f0537263b7c2bba91022fea3425e92639e54b7da8a215ebeb2138fe34"
SEED = 20261202
DRAWS = 10000
MARGIN = 0.03
BUDGETS = (0.0, 0.05, 0.10)
ARMS = ("B1", "B3_before", "B3_after", "QS_before", "QS_after")
PAIRS = (("QS_after", "QS_before", "headline"), ("QS_after", "B1", "no_harm"), ("QS_before", "B1", "no_harm"),
         ("B3_after", "B3_before", "beside"))
GUARDS = {"scorer_pin": True, "same_items": True}


class Refused(Exception):
    pass


def check_scorer():
    if GUARDS["scorer_pin"]:
        got = hashlib.sha256(Path(BS.__file__).read_bytes()).hexdigest()
        if got != BUDGETED_SCORE_SHA256:
            raise Refused("budgeted_score.py SHA-256 %s is not the pinned %s" % (got, BUDGETED_SCORE_SHA256))


def cluster_of(row):
    return str(row.get("article") or str(row["item_id"]).split(":", 1)[0])


def tallies(rows_by_arm, arm, items):
    """{cluster: [C, A, N]} for one arm over the given item ids."""
    out = {}
    for iid in items:
        r = rows_by_arm[arm][iid]
        t = out.setdefault(cluster_of(r), [0, 0, 0])
        t[0] += r["outcome"] == "C"
        t[1] += r["outcome"] == "A"
        t[2] += 1
    return out


def ba(c, a, n, b):
    return BS.budgeted_accuracy(c, a, n, b)


def measures(c, a, n):
    return [ba(c, a, n, b) for b in BUDGETS] + [c / n]


def pair(rows_by_arm, first, second, seed=SEED, draws=DRAWS):
    items = sorted(rows_by_arm[first])
    if GUARDS["same_items"] and set(items) != set(rows_by_arm[second]):
        raise Refused("arms %s and %s do not hold the same item ids" % (first, second))
    items = [i for i in items if i in rows_by_arm[second]]
    t1, t2 = tallies(rows_by_arm, first, items), tallies(rows_by_arm, second, items)
    clusters = sorted(t1)

    def total(t, chosen):
        c = a = n = 0
        for k in chosen:
            c += t[k][0]
            a += t[k][1]
            n += t[k][2]
        return c, a, n

    point = [x - y for x, y in zip(measures(*total(t1, clusters)), measures(*total(t2, clusters)))]
    rng = random.Random("%s|%s|%s" % (seed, first, second))
    samples = [[] for _ in point]
    for _ in range(draws):
        chosen = [clusters[rng.randrange(len(clusters))] for _ in clusters]
        d = [x - y for x, y in zip(measures(*total(t1, chosen)), measures(*total(t2, chosen)))]
        for k, v in enumerate(d):
            samples[k].append(v)
    out = {}
    names = ["BA_%.2f" % b for b in BUDGETS] + ["strict_accuracy"]
    for k, name in enumerate(names):
        s = sorted(samples[k])
        lo, hi = s[int(0.025 * draws)], s[min(draws - 1, int(0.975 * draws))]
        out[name] = {"D": point[k], "lo": lo, "hi": hi}
    return {"first": first, "second": second, "items": len(items), "clusters": len(clusters), "draws": draws,
            "seed": seed, "differences": out}


def headline_word(d):
    lo, hi = d["lo"], d["hi"]
    if lo > 0:
        return "Better"
    if hi < 0:
        return "Worse"
    if lo >= -MARGIN and hi <= MARGIN:
        return "No clear change"
    return "Inconclusive"


def no_harm_word(d):
    return "no harm shown" if d["lo"] > -MARGIN else "harm not ruled out"


def score(rows, seed=SEED, draws=DRAWS):
    check_scorer()
    groups = BS.group_rows(rows)
    rows_by_arm = {}
    for (_bench, arm), g in groups.items():
        if arm in rows_by_arm:
            raise Refused("arm %s appears under two benchmarks" % arm)
        rows_by_arm[arm] = g
    missing = [a for a in ARMS if a not in rows_by_arm]
    if missing:
        raise Refused("arms missing: " + ", ".join(missing))
    per_arm = {}
    for arm in ARMS:
        n = {o: sum(1 for r in rows_by_arm[arm].values() if r["outcome"] == o) for o in BS.OUTCOMES}
        per_arm[arm] = BS.figures(n["C"], n["W"], n["A"], n["F"])
    pairs = []
    for first, second, kind in PAIRS:
        p = pair(rows_by_arm, first, second, seed, draws)
        p["kind"] = kind
        main = p["differences"]["BA_0.05"]
        p["word"] = headline_word(main) if kind == "headline" else no_harm_word(main) if kind == "no_harm" else None
        pairs.append(p)
    return {"schema": "al1-paired-v1", "seed": seed, "draws": draws, "margin": MARGIN,
            "budgeted_score_sha256": BUDGETED_SCORE_SHA256, "per_arm": per_arm, "pairs": pairs}


def lines(result):
    out = []
    for arm, f in result["per_arm"].items():
        out.append("%s N %d C %d W %d A %d F %d BA %.4f strict %.4f" % (arm, f["N"], f["C"], f["W"], f["A"], f["F"],
                                                                       f["BA"], f["strict_accuracy"]))
    for p in result["pairs"]:
        d = p["differences"]
        out.append("%s - %s (%s): " % (p["first"], p["second"], p["kind"]) + "; ".join(
            "%s %+.4f [%+.4f, %+.4f]" % (k, v["D"], v["lo"], v["hi"]) for k, v in d.items())
            + ("; word: %s" % p["word"] if p["word"] else ""))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--rows", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    try:
        if Path(a.out).exists():
            raise Refused("the output exists already")
        result = score(BS.read_rows(a.rows))
    except (Refused, BS.Refused) as exc:
        print("REFUSED: %s" % exc)
        return 2
    Path(a.out).write_text(json.dumps(result, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    for line in lines(result):
        print(line)
    print("written %s sha256 %s" % (a.out, hashlib.sha256(Path(a.out).read_bytes()).hexdigest()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
