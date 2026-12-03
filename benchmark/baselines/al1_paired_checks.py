#!/usr/bin/env python3
"""Fixture checks for benchmark/baselines/al1_paired.py (AL1, D-1161). Synthetic rows only.

    py -3.12 -X utf8 benchmark/baselines/al1_paired_checks.py

Each check runs its case with its guard on (must hold), neutralised (must not hold), restored (must hold).
"""
import hashlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import al1_paired as P  # noqa: E402

ARMS = P.ARMS


def rows_from(spec):
    """spec: {arm: [(article, outcome), ...]} with items numbered per article."""
    rows = []
    for arm, seq in spec.items():
        count = {}
        for art, out in seq:
            count[art] = count.get(art, 0) + 1
            rows.append({"item_id": "%s:t0:%d" % (art, count[art]), "arm": arm, "outcome": out, "benchmark": "al1"})
    return rows


def base_spec(after_extra_correct=0):
    """10 articles x 4 items. B1 and the before arms 24 C of 40; the after arms gain after_extra_correct."""
    spec = {}
    for arm in ARMS:
        seq = []
        for k in range(10):
            outs = ["C", "C", "W", "A"] if k % 2 else ["C", "W", "C", "F"]
            seq += [("a%02d" % k, o) for o in outs]
        if arm in ("QS_after", "B3_after"):
            flips = after_extra_correct
            seq2 = []
            for art, o in seq:
                if flips and o in ("W", "F"):
                    seq2.append((art, "C"))
                    flips -= 1
                else:
                    seq2.append((art, o))
            seq = seq2
        spec[arm] = seq
    return spec


def case_known(neutral):
    """Equal arms give D 0 with a zero-width interval and the word No clear change; a gain of 10 of 40 gives D 0.25."""
    r0 = P.score(rows_from(base_spec(0)), draws=500)
    h0 = [p for p in r0["pairs"] if p["kind"] == "headline"][0]
    r1 = P.score(rows_from(base_spec(10)), draws=500)
    h1 = [p for p in r1["pairs"] if p["kind"] == "headline"][0]
    d1 = h1["differences"]["strict_accuracy"]["D"]
    if neutral:
        d1 += 0.01
    return (h0["differences"]["BA_0.05"]["D"] == 0 and h0["word"] == "No clear change"
            and abs(d1 - 0.25) < 1e-12 and h1["word"] == "Better")


def case_same_items(neutral):
    spec = base_spec(0)
    spec["QS_after"] = spec["QS_after"][:-1]
    P.GUARDS["same_items"] = not neutral
    try:
        P.score(rows_from(spec), draws=50)
        refused = False
    except P.Refused:
        refused = True
    finally:
        P.GUARDS["same_items"] = True
    return refused


def case_scorer_pin(neutral):
    old = P.BUDGETED_SCORE_SHA256
    P.BUDGETED_SCORE_SHA256 = "0" * 64
    P.GUARDS["scorer_pin"] = not neutral
    try:
        P.score(rows_from(base_spec(0)), draws=50)
        refused = False
    except P.Refused:
        refused = True
    finally:
        P.BUDGETED_SCORE_SHA256 = old
        P.GUARDS["scorer_pin"] = True
    return refused


def case_seed(neutral):
    a = P.score(rows_from(base_spec(3)), draws=400)
    b = P.score(rows_from(base_spec(3)), seed=P.SEED + (1 if neutral else 0), draws=400)
    return a["pairs"] == b["pairs"]


def case_cluster(neutral):
    """The interval comes from resampling articles: with all of one article's items flipped together, the interval
    is wider than when the same number of flips is spread over articles."""
    spread = base_spec(0)
    clustered = base_spec(0)
    flips_spread, seen = [], set()
    for a, o in base_spec(0)["QS_after"]:
        if o != "C" and a not in seen and len(seen) < 4:
            flips_spread.append((a, "C"))
            seen.add(a)
        else:
            flips_spread.append((a, o))
    spread["QS_after"] = flips_spread
    flips_cl, done = [], 0
    for a, o in base_spec(0)["QS_after"]:
        if o != "C" and a in ("a00", "a01") and done < 4:
            flips_cl.append((a, "C"))
            done += 1
        else:
            flips_cl.append((a, o))
    clustered["QS_after"] = flips_cl

    def width(spec):
        r = P.score(rows_from(spec), draws=2000)
        d = [p for p in r["pairs"] if p["kind"] == "headline"][0]["differences"]["strict_accuracy"]
        return d["hi"] - d["lo"], d["D"]

    w_s, d_s = width(spread)
    w_c, d_c = width(clustered)
    if neutral:
        w_c = w_s
    return abs(d_s - d_c) < 1e-12 and w_c > w_s


def case_no_harm_word(neutral):
    worse = base_spec(0)
    worse["QS_after"] = [(a, "W" if o == "C" else o) for a, o in worse["QS_after"]]
    r = P.score(rows_from(worse), draws=300)
    nh = [p for p in r["pairs"] if p["first"] == "QS_after" and p["second"] == "B1"][0]
    word = nh["word"] if not neutral else "no harm shown"
    return word == "harm not ruled out"


CASES = [("known answers: equal arms D 0, a 10 of 40 gain D 0.25 and Better", case_known),
         ("arms with different item ids are refused", case_same_items),
         ("budgeted_score.py with other bytes is refused", case_scorer_pin),
         ("the same rows and seed give the same intervals; another seed does not", case_seed),
         ("article clusters widen the interval when changes sit in few articles", case_cluster),
         ("a clear loss against B1 reads harm not ruled out", case_no_harm_word)]


def main():
    print("budgeted_score.py sha256 %s" % hashlib.sha256(Path(P.BS.__file__).read_bytes()).hexdigest())
    bad = 0
    for n, (name, case) in enumerate(CASES, 1):
        on, off, back = case(False), case(True), case(False)
        ok = on and not off and back
        bad += not ok
        print("%s %d %s (guard on %s, neutralised %s, restored %s)" % ("PASS" if ok else "FAIL", n, name, on, off, back))
    print("all checks ran clean" if not bad else "%d checks FAILED" % bad)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
