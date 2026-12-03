#!/usr/bin/env python3
"""Budgeted abstention scoring, rule 21 of docs/loop/RULES_20261201.md (Seckin, 2 Dec 2026 11:33, relayed as
G-20261202-1137 on G-20261202-1134; Fable's design). Standard library only.

    py -3.12 -X utf8 benchmark/baselines/budgeted_score.py score --rows ROWS.jsonl --seed S
        [--post-hoc --old-outcome TEXT] [--gold-upper-bound] [--human HUMAN.json]
        [--batch-out BATCH.jsonl] [--key-out KEY.json] --out OUT.json

Each line of ROWS.jsonl is {"item_id", "arm", "outcome": "C"|"W"|"A"|"F", "gold" (optional), "benchmark" (optional)}.
One (benchmark, arm) pair is one group; an item id appears once per group. Per group over N items:

  C correct, W wrong, A deliberate abstentions (a label or reply in NOT_SURE_FORMS only), F format failures (blank,
  malformed, refused, unparsed, outside the label set, or no reply because the run never happened).

  BA (headline, budgeted accuracy)  C / (N - min(A, BUDGET * N)), BUDGET 0.05: up to 5 percent abstention is free,
                                    abstentions above it count wrong. Abstaining on everything gives BA 0.
  beside it, always                 coverage (C+W)/N, selective accuracy C/(C+W), escalation rate A/N,
                                    strict accuracy C/N, effective reliability (C-W)/N, format failure rate F/N.
  F is never an abstention: it counts wrong and never uses the budget.
  sensitivity                       BA at budgets 0, 5 and 10 percent.
  model plus human                  the A items are split into free (floor(BUDGET*N) of them, at most A) and excess
                                    at random with the recorded seed; up to HUMAN_SAMPLE_MAX (30) excess items per
                                    arm per benchmark go to the human. Team = (C + A*h)/N, h the share of the human
                                    sample answered correctly, with a Wilson 95 percent interval on h. Until the human
                                    answers, h comes from the gold label only under --gold-upper-bound, and the output
                                    then says exactly "human answer = gold label (upper bound)". Team is never the
                                    model's own score.

The human sample goes out as one blind batch file (batch row id, benchmark, item id and a neutral question; no arm
name, no gold); a separate private key file maps each batch row to its arms. The same (benchmark, item id) drawn for
two arms is one batch row. The same rows and seed give the same split, sample, batch and key, so a later
`--human HUMAN.json` ({"batch_sha256": optional, "answers": {batch row id: answer}}) is matched to the batch again.

Old runs: `--post-hoc --old-outcome TEXT` writes the field and prints the line "post hoc, rule changed after results
were seen (rule 21 of 2 Dec 2026)" with the old outcome string beside the numbers.

Negotiation: one item is one scored row, one proposal with its stance, as nat2_score.coverage counts them
(item id "<item>#<n>"); negotiation_row_id builds that id.

Adapter (outcome_from_reason) from the readers' per-item reasons (beta_read, fallback_read, b1_floor_v2):
  correct -> C, wrong -> W, abstain -> A, and empty, refused, unparsed, missing, outside_label_set -> F.
  Any other reason string (a reader's own parse_failure value such as no_reply) is F: only a declared not-sure form is
  an abstention. Note: the readers write the label ABSTAIN also for replies that did not parse; those items carry a
  failure reason (unparsed, empty, missing or the parse_failure value), so the adapter gives them F. The reason
  "abstain" is a reader's ABSTAIN label with no failure reason recorded, and only that becomes A.
outcome_from_label does the same from a raw label: a not-sure form -> A, blank -> F, outside the label set -> F,
equal to gold -> C, else W.

Exit 0 scored, 2 an input refused, 4 a wrong first word, 5 the known sample was not read as expected.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import sys
from pathlib import Path

BUDGET = 0.05
SENSITIVITY_BUDGETS = (0.0, 0.05, 0.10)
HUMAN_SAMPLE_MAX = 30
Z95 = 1.959963984540054
OUTCOMES = ("C", "W", "A", "F")
POST_HOC_LINE = "post hoc, rule changed after results were seen (rule 21 of 2 Dec 2026)"
UPPER_BOUND_LINE = "human answer = gold label (upper bound)"
SCHEMA = "budgeted-score-v1"

# The declared "I am not sure" forms. A label or reply is a deliberate abstention only when, stripped, casefolded and
# without trailing full stops, it is one of these. Change only by a new version string and a dated note here.
# 2026-12-02.1: first list; ABSTAIN is the readers' label (common.metrics.ABSTAIN).
NOT_SURE_FORMS_VERSION = "2026-12-02.1"
NOT_SURE_FORMS = frozenset({
    "abstain",
    "i am not sure",
    "i'm not sure",
    "not sure",
    "unsure",
    "i don't know",
    "i do not know",
    "cannot decide",
    "can't decide",
    "escalate",
    "escalate to human",
    "emin değilim",
    "emin degilim",
    "bilmiyorum",
})

# The readers' per-item reasons and their outcome (beta_read, fallback_read.unreadable_reasons, b1_floor_v2).
READER_REASON_OUTCOME = {
    "correct": "C",
    "wrong": "W",
    "abstain": "A",
    "empty": "F",
    "refused": "F",
    "unparsed": "F",
    "missing": "F",
    "outside_label_set": "F",
}


class Refused(Exception):
    pass


# ---------------------------------------------------------------------------
# the adapter


def _norm(text):
    return str(text).strip().casefold().rstrip(".").strip()


def is_not_sure(text):
    """True only for a declared not-sure form (NOT_SURE_FORMS, version NOT_SURE_FORMS_VERSION)."""
    return text is not None and _norm(text) in NOT_SURE_FORMS


def outcome_from_reason(reason):
    """A reader's per-item reason to C, W, A or F; any undeclared reason is F (a format failure, never A)."""
    return READER_REASON_OUTCOME.get(_norm(reason) if reason is not None else "", "F")


def outcome_from_label(label, gold, label_set=None):
    """A raw label to C, W, A or F: a not-sure form A, blank F, outside label_set F, equal to gold C, else W."""
    if label is None or not str(label).strip():
        return "F"
    if is_not_sure(label):
        return "A"
    if label_set is not None and label not in label_set:
        return "F"
    return "C" if _norm(label) == _norm(gold) else "W"


def negotiation_row_id(item_id, n):
    """One negotiation scored row (one proposal with its stance), numbered as nat2_score.coverage numbers them."""
    return "%s#%d" % (item_id, n)


# ---------------------------------------------------------------------------
# the figures


def budgeted_accuracy(c, a, n, budget=BUDGET):
    """BA = C / (N - min(A, budget * N))."""
    return c / (n - min(a, budget * n))


def wilson(k, n, z=Z95):
    """Wilson score interval for k successes of n; (None, None) when n is 0."""
    if n == 0:
        return None, None
    p = k / n
    den = 1 + z * z / n
    mid = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    # at k 0 and k n the exact bound is 0 and 1; set them so rounding does not move them
    return (0.0 if k == 0 else max(0.0, mid - half)), (1.0 if k == n else min(1.0, mid + half))


def _ratio(x, y):
    return None if y == 0 else x / y


def figures(c, w, a, f):
    n = c + w + a + f
    if n == 0:
        raise Refused("a group with no items")
    return {
        "N": n, "C": c, "W": w, "A": a, "F": f,
        "budget": BUDGET, "budget_items": BUDGET * n,
        "BA": budgeted_accuracy(c, a, n),
        "coverage": (c + w) / n,
        "selective_accuracy": _ratio(c, c + w),
        "escalation_rate": a / n,
        "strict_accuracy": c / n,
        "effective_reliability": (c - w) / n,
        "format_failure_rate": f / n,
        "sensitivity": {"%.2f" % b: budgeted_accuracy(c, a, n, b) for b in SENSITIVITY_BUDGETS},
    }


def _rng(seed, benchmark, arm, what):
    return random.Random("%s|%s|%s|%s" % (seed, benchmark, arm, what))


def split_abstentions(abstained, n, seed, benchmark, arm):
    """(free, excess) item ids: floor(BUDGET*N) of the A items, at most A, drawn free with the seed; the rest excess."""
    ids = sorted(abstained)
    free_n = min(len(ids), int(math.floor(BUDGET * n + 1e-9)))
    free = sorted(_rng(seed, benchmark, arm, "split").sample(ids, free_n))
    excess = sorted(set(ids) - set(free))
    return free, excess


def human_sample(excess, seed, benchmark, arm):
    return sorted(_rng(seed, benchmark, arm, "human").sample(excess, min(HUMAN_SAMPLE_MAX, len(excess))))


# ---------------------------------------------------------------------------
# rows, batch, key


def read_rows(path):
    rows = []
    for k, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if line.strip():
            try:
                rows.append(json.loads(line))
            except ValueError:
                raise Refused("line %d of the rows file is not JSON" % k)
    return rows


def group_rows(rows):
    groups = {}
    for r in rows:
        if not isinstance(r, dict) or not r.get("item_id") or not r.get("arm"):
            raise Refused("a row without item_id or arm")
        if r.get("outcome") not in OUTCOMES:
            raise Refused("row %s of arm %s: outcome %r is not one of C, W, A, F"
                          % (r["item_id"], r["arm"], r.get("outcome")))
        key = (str(r.get("benchmark") or ""), str(r["arm"]))
        g = groups.setdefault(key, {})
        if r["item_id"] in g:
            raise Refused("item %s appears twice in arm %s" % (r["item_id"], r["arm"]))
        g[r["item_id"]] = r
    if not groups:
        raise Refused("no rows")
    return groups


def build_batch(samples, seed):
    """One blind batch (no arm, no gold) and its private key from {(benchmark, arm): [item ids]}."""
    by_item = {}
    for (bench, arm), ids in sorted(samples.items()):
        for i in ids:
            by_item.setdefault((bench, i), []).append(arm)
    order = sorted(by_item)
    random.Random("%s|batch" % seed).shuffle(order)
    width = max(3, len(str(len(order))))
    batch, key = [], {}
    for k, (bench, i) in enumerate(order, 1):
        rid = "q%0*d" % (width, k)
        batch.append({"batch_row": rid, "benchmark": bench, "item_id": i,
                      "question": "Read item %s and give the answer you judge correct." % i})
        key[rid] = {"benchmark": bench, "item_id": i, "arms": sorted(by_item[(bench, i)])}
    text = "".join(json.dumps(b, sort_keys=True, ensure_ascii=False) + "\n" for b in batch)
    return text, key, hashlib.sha256(text.encode("utf-8")).hexdigest()


def read_human(path, batch_sha):
    value = json.loads(Path(path).read_text(encoding="utf-8"))
    if value.get("batch_sha256") and value["batch_sha256"] != batch_sha:
        raise Refused("the human answers are for another batch (batch_sha256 differs)")
    return value.get("answers") or {}


# ---------------------------------------------------------------------------
# scoring


def score(rows, seed, gold_upper_bound=False, human=None, post_hoc=False, old_outcome=None):
    """{groups, batch, key, ...} for the rows; human is {batch row id: answer} or None."""
    if post_hoc and not old_outcome:
        raise Refused("--post-hoc needs --old-outcome")
    if gold_upper_bound and human:
        raise Refused("human answers and the gold upper bound are not used together")
    groups = group_rows(rows)
    out, samples = {}, {}
    for (bench, arm), items in sorted(groups.items()):
        count = {o: sum(1 for r in items.values() if r["outcome"] == o) for o in OUTCOMES}
        fig = figures(count["C"], count["W"], count["A"], count["F"])
        abstained = [i for i, r in items.items() if r["outcome"] == "A"]
        free, excess = split_abstentions(abstained, fig["N"], seed, bench, arm)
        sample = human_sample(excess, seed, bench, arm)
        samples[(bench, arm)] = sample
        fig.update({"benchmark": bench, "arm": arm, "abstain_free": free, "abstain_excess": excess,
                    "human_sample": sample})
        out[(bench, arm)] = fig
    batch_text, key, batch_sha = build_batch(samples, seed)
    row_of = {(v["benchmark"], v["item_id"]): rid for rid, v in key.items()}
    for (bench, arm), fig in out.items():
        fig["team"] = team(fig, groups[(bench, arm)], row_of, bench, gold_upper_bound, human)
    result = {
        "schema": SCHEMA, "rule": "rule 21, docs/loop/RULES_20261201.md (G-20261202-1134, G-20261202-1137)",
        "seed": seed, "budget": BUDGET, "sensitivity_budgets": list(SENSITIVITY_BUDGETS),
        "human_sample_max": HUMAN_SAMPLE_MAX,
        "not_sure_forms_version": NOT_SURE_FORMS_VERSION, "batch_sha256": batch_sha, "batch_rows": len(key),
        "groups": [out[k] for k in sorted(out)],
    }
    if post_hoc:
        result["post_hoc"] = POST_HOC_LINE
        result["old_outcome"] = old_outcome
    return result, batch_text, key


def team(fig, items, row_of, bench, gold_upper_bound, human):
    """Model plus human, never the model's own score."""
    c, a, n = fig["C"], fig["A"], fig["N"]
    base = {"label": "model plus human (not the model's own score)", "bounds": [c / n, (c + a) / n]}
    if a == 0:
        return dict(base, value=c / n, h=None, h_interval=[None, None], basis="no escalated items")
    sample = fig["human_sample"]
    if not sample:
        return dict(base, value=None, h=None, h_interval=[None, None],
                    basis="no excess items drawn for the human; Team lies within the bounds")
    if gold_upper_bound:
        if any(items[i].get("gold") is None for i in sample):
            raise Refused("the gold upper bound needs gold on every sampled item")
        k, m, basis = len(sample), len(sample), UPPER_BOUND_LINE
    elif human:
        answered = [i for i in sample if row_of[(bench, i)] in human]
        if not answered:
            return dict(base, value=None, h=None, h_interval=[None, None], basis="waiting for the human")
        for i in answered:
            if items[i].get("gold") is None:
                raise Refused("item %s has a human answer but no gold to check it against" % i)
        k = sum(1 for i in answered if _norm(human[row_of[(bench, i)]]) == _norm(items[i]["gold"]))
        m, basis = len(answered), "human answers (%d of %d sampled items answered)" % (len(answered), len(sample))
    else:
        return dict(base, value=None, h=None, h_interval=[None, None], basis="waiting for the human")
    h = k / m
    lo, hi = wilson(k, m)
    return dict(base, value=(c + a * h) / n, h=h, h_k=k, h_n=m, h_interval=[lo, hi],
                value_interval=[(c + a * lo) / n, (c + a * hi) / n], basis=basis)


def _fmt(x):
    return "n/a" if x is None else "%.3f" % x


def lines(result):
    out = []
    if result.get("post_hoc"):
        out.append("%s; old outcome: %s" % (result["post_hoc"], result["old_outcome"]))
    for g in result["groups"]:
        t = g["team"]
        out.append(
            "%s %s N %d C %d W %d A %d F %d | BA %s | coverage %s selective %s escalation %s strict %s reliability %s "
            "format failures %s | BA at 0/5/10 percent %s/%s/%s | team %s (%s)" % (
                g["benchmark"] or "-", g["arm"], g["N"], g["C"], g["W"], g["A"], g["F"], _fmt(g["BA"]),
                _fmt(g["coverage"]), _fmt(g["selective_accuracy"]), _fmt(g["escalation_rate"]),
                _fmt(g["strict_accuracy"]), _fmt(g["effective_reliability"]), _fmt(g["format_failure_rate"]),
                *[_fmt(g["sensitivity"]["%.2f" % b]) for b in SENSITIVITY_BUDGETS], _fmt(t["value"]), t["basis"]))
    out.append("blind batch: %d rows, sha256 %s" % (result["batch_rows"], result["batch_sha256"]))
    return out


# ---------------------------------------------------------------------------
# the known sample, read before every score


def known_sample():
    """Hand rows with known answers; ValueError when any figure is not read as expected."""
    rows = ([{"item_id": "k%02d" % i, "arm": "x", "outcome": "C"} for i in range(14)]
            + [{"item_id": "k%02d" % i, "arm": "x", "outcome": "W"} for i in range(14, 17)]
            + [{"item_id": "k%02d" % i, "arm": "x", "outcome": "A"} for i in range(17, 19)]
            + [{"item_id": "k19", "arm": "x", "outcome": "F"}])
    g = score(rows, 1)[0]["groups"][0]
    # N 20, budget 1 item: BA 14/19; coverage 17/20; selective 14/17; escalation 2/20; strict 14/20; reliability 11/20
    want = {"BA": 14 / 19, "coverage": 0.85, "selective_accuracy": 14 / 17, "escalation_rate": 0.1,
            "strict_accuracy": 0.7, "effective_reliability": 0.55, "format_failure_rate": 0.05}
    for k, v in want.items():
        if g[k] is None or abs(g[k] - v) > 1e-12:
            raise ValueError("the known sample was not read as expected: %s %r, expected %r" % (k, g[k], v))
    if len(g["abstain_free"]) != 1 or len(g["abstain_excess"]) != 1:
        raise ValueError("the known sample was not read as expected: free and excess split")
    return g


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if not argv or argv[0] != "score":
        print("usage: budgeted_score.py score --rows ROWS.jsonl --seed S --out OUT.json")
        return 4
    ap = argparse.ArgumentParser(prog="budgeted_score.py score")
    ap.add_argument("--rows", required=True)
    ap.add_argument("--seed", required=True, type=int)
    ap.add_argument("--out", required=True)
    ap.add_argument("--post-hoc", action="store_true")
    ap.add_argument("--old-outcome")
    ap.add_argument("--gold-upper-bound", action="store_true")
    ap.add_argument("--human")
    ap.add_argument("--batch-out")
    ap.add_argument("--key-out")
    a = ap.parse_args(argv[1:])
    try:
        known_sample()
    except ValueError as exc:
        print("refused: %s" % exc)
        return 5
    out = Path(a.out)
    batch_out = Path(a.batch_out) if a.batch_out else out.with_name(out.stem + ".human_batch.jsonl")
    key_out = Path(a.key_out) if a.key_out else out.with_name(out.stem + ".human_key.private.json")
    try:
        rows = read_rows(a.rows)
        if a.human:
            # the batch is rebuilt from the same rows and seed, then the answers are matched to it
            _, text, _ = score(rows, a.seed)
            human = read_human(a.human, hashlib.sha256(text.encode("utf-8")).hexdigest())
        else:
            human = None
        result, batch_text, key = score(rows, a.seed, a.gold_upper_bound, human, a.post_hoc, a.old_outcome)
    except (Refused, OSError, ValueError) as exc:
        print("refused: %s" % exc)
        return 2
    result["batch_file"], result["key_file"] = str(batch_out), str(key_out)
    out.write_text(json.dumps(result, indent=1, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")
    batch_out.write_text(batch_text, encoding="utf-8")
    key_out.write_text(json.dumps({"batch_sha256": result["batch_sha256"], "seed": a.seed, "rows": key},
                                  indent=1, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")
    for line in lines(result):
        print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
