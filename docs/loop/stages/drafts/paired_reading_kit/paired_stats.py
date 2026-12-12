"""Figures of the paired reading (D-1377; design sections 7.2 to 7.4 and 8.1). Python standard library only.

Every verdict here is oriented: "X" (the earlier arm in the canonical order wins), "Y" (the later arm wins) or
"tie". Cells are keyed (item id, x, y)."""
import math
from itertools import combinations

from paired_common import ARMS, CRITERIA, arm_pairs, stream

LINES = {"drift_max": 0.10, "tie_max": 0.50, "kappa_min": 0.60}     # D-1406 (O10), criterion (e)
BT_TOL, BT_CAP, BT_PRIOR = 1e-9, 10000, 0.5


def score(v):
    """Item score of the earlier arm X."""
    return {"X": 1.0, "tie": 0.5, "Y": 0.0}[v]


def kappa(a, b):
    """Unweighted Cohen's kappa over the categories X, Y, tie; None when undefined (no cells or chance 1)."""
    n = len(a)
    if n == 0:
        return None
    cats = ("X", "Y", "tie")
    po = sum(1 for u, v in zip(a, b) if u == v) / n
    pe = sum((a.count(c) / n) * (b.count(c) / n) for c in cats)
    if pe >= 1.0:
        return None
    return (po - pe) / (1 - pe)


def agreement(a, b):
    return sum(1 for u, v in zip(a, b) if u == v) / len(a) if a else None


def pair_scores(verdicts, items, x, y):
    """[score of x against y per item] from {(item, x, y): v}; cells with x later in order are flipped."""
    xx, yy = (x, y) if ARMS.index(x) < ARMS.index(y) else (y, x)
    out = []
    for i in items:
        v = verdicts.get((i, xx, yy))
        if v is None:
            continue
        s = score(v)
        out.append(s if xx == x else 1 - s)
    return out


def mean(xs):
    return sum(xs) / len(xs) if xs else None


def arm_item_scores(verdicts, items, arm, opponents):
    """Per item: the arm's mean score against the given opponents."""
    out = {}
    for i in items:
        ss = []
        for o in opponents:
            if o == arm:
                continue
            s = pair_scores(verdicts, [i], arm, o)
            ss += s
        if ss:
            out[i] = mean(ss)
    return out


def mean_vs(verdicts, items, arm, opponents):
    return mean(list(arm_item_scores(verdicts, items, arm, opponents).values()))


def bootstrap(items, fn, reps, seed, name, salt):
    """95 percent percentile interval of fn(resampled items) over item-cluster resamples."""
    rng = stream(seed, "bootstrap:" + name, salt)
    vals = []
    items = list(items)
    for _ in range(reps):
        sample = [items[rng.randrange(len(items))] for _ in items]
        v = fn(sample)
        if v is not None:
            vals.append(v)
    if not vals:
        return None, None
    vals.sort()
    lo = vals[int(math.floor(0.025 * (len(vals) - 1)))]
    hi = vals[int(math.ceil(0.975 * (len(vals) - 1)))]
    return lo, hi


def resampled(verdicts, sample):
    """Verdicts re-keyed so a repeated item counts again: keys (k, x, y) with k the draw index."""
    out = {}
    for k, i in enumerate(sample):
        for (x, y) in arm_pairs():
            v = verdicts.get((i, x, y))
            if v is not None:
                out[(k, x, y)] = v
    return out, list(range(len(sample)))


def win_rate(verdicts, items, x, y):
    return mean(pair_scores(verdicts, items, x, y))


def wtl(verdicts, items, x, y):
    s = pair_scores(verdicts, items, x, y)
    return [sum(1 for v in s if v == 1.0), sum(1 for v in s if v == 0.5), sum(1 for v in s if v == 0.0)]


# ---------------------------------------------------------------- Bradley-Terry with ties (Davidson)

def davidson(verdicts, items, arms=ARMS, prior=BT_PRIOR, tol=BT_TOL, cap=BT_CAP):
    """Strengths (log, first arm fixed at 0), nu, converged flag. A prior of `prior` wins in each direction for
    every arm pair is always added. Fixed point of the Davidson (1970) likelihood equations."""
    idx = {a: k for k, a in enumerate(arms)}
    m = len(arms)
    w = [[0.0] * m for _ in range(m)]
    t = [[0.0] * m for _ in range(m)]
    for i in items:
        for (x, y) in combinations(arms, 2):
            xx, yy = (x, y) if ARMS.index(x) < ARMS.index(y) else (y, x)
            v = verdicts.get((i, xx, yy))
            if v is None:
                continue
            a, b = idx[xx], idx[yy]
            if v == "X":
                w[a][b] += 1
            elif v == "Y":
                w[b][a] += 1
            else:
                t[a][b] += 1
                t[b][a] += 1
    for a in range(m):
        for b in range(m):
            if a != b:
                w[a][b] += prior
    n = [[w[a][b] + w[b][a] + t[a][b] for b in range(m)] for a in range(m)]
    T = sum(t[a][b] for a in range(m) for b in range(a + 1, m))
    p = [1.0] * m
    nu = 0.5 if T > 0 else 0.0
    for it in range(1, cap + 1):
        newp = []
        for a in range(m):
            num = sum(w[a][b] + t[a][b] / 2.0 for b in range(m) if b != a)
            den = 0.0
            for b in range(m):
                if b == a or n[a][b] == 0:
                    continue
                d = p[a] + p[b] + nu * math.sqrt(p[a] * p[b])
                den += n[a][b] * (1 + nu * math.sqrt(p[b] / p[a]) / 2.0) / d
            newp.append(num / den if den > 0 else p[a])
        g = newp[0]
        newp = [x / g for x in newp]
        if T > 0:
            den = sum(n[a][b] * math.sqrt(newp[a] * newp[b]) / (newp[a] + newp[b] + nu * math.sqrt(newp[a] * newp[b]))
                      for a in range(m) for b in range(a + 1, m))
            newnu = T / den if den > 0 else nu
        else:
            newnu = 0.0
        change = max(abs(math.log(newp[k]) - math.log(p[k])) for k in range(m))
        if nu > 0 and newnu > 0:
            change = max(change, abs(math.log(newnu) - math.log(nu)))
        p, nu = newp, newnu
        if change < tol:
            return {a: math.log(p[idx[a]]) for a in arms}, nu, True, it
    return {a: math.log(p[idx[a]]) for a in arms}, nu, False, cap


# ---------------------------------------------------------------- volatility (design 7.3)

def v2_change(first, second):
    """Share of change between two showings of the same oriented cells: X<->Y 1, pick<->tie 0.5."""
    total, n = 0.0, 0
    for k, v in first.items():
        if k not in second:
            continue
        u = second[k]
        n += 1
        if u != v:
            total += 0.5 if "tie" in (u, v) else 1.0
    return total / n if n else None


def v5_circular(verdicts, items):
    """(circular, strict, with_tie) over the 20 arm triples of each item."""
    circ = strict = with_tie = 0
    for i in items:
        for a, b, c in combinations(ARMS, 3):
            vs = [verdicts.get((i, a, b)), verdicts.get((i, b, c)), verdicts.get((i, a, c))]
            if any(v is None for v in vs):
                continue
            if "tie" in vs:
                with_tie += 1
                continue
            strict += 1
            ab, bc, ac = vs
            # a>b, b>c, c>a  or  b>a, c>b, a>c
            if (ab == "X" and bc == "X" and ac == "Y") or (ab == "Y" and bc == "Y" and ac == "X"):
                circ += 1
    return [circ, strict, with_tie]


def method_lines(v1_e, tie_share_e, kappa_e):
    return {"drift": "held" if v1_e is not None and v1_e <= LINES["drift_max"] else "failed",
            "tie_floor": "held" if tie_share_e is not None and tie_share_e <= LINES["tie_max"] else "failed",
            "kappa": "held" if kappa_e is not None and kappa_e >= LINES["kappa_min"] else "failed"}


def lines_sentence(lines):
    if all(v == "held" for v in lines.values()):
        return "meets its pre-set stability lines on (e)"
    return "does not meet its pre-set stability lines on (e): failed %s" % ", ".join(
        k for k, v in sorted(lines.items()) if v != "held")


def drift(verdicts1, verdicts2, items, arms):
    """Largest absolute difference over arms of the mean score against the other given arms."""
    diffs = []
    for a in arms:
        m1, m2 = mean_vs(verdicts1, items, a, arms), mean_vs(verdicts2, items, a, arms)
        if m1 is not None and m2 is not None:
            diffs.append(abs(m1 - m2))
    return max(diffs) if diffs else None


def criteria():
    return CRITERIA
