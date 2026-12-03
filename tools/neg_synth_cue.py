#!/usr/bin/env python3
"""The cue-only check of the synthetic negotiation items (D-707; NEG_FINAL_ITEMS_METHOD.md section 2, after
Gururangan et al. 2018): can a set's labels be read from surface cues of the wording alone?

A bag-of-words multinomial logistic regression over each proposal's round-k wording alone (no round context, no
positions), with its length and its article's number of competing wordings as the only other features, trained
and scored with 5-fold cross-validation grouped by item (folds by the SHA-256 order of the item ids, so a fold
never splits an item). Targets: the fate, the conflict and M10's class (movable or settled, AM-3). The method's
rule (`baseline: majority`) flags a target when the cue model's macro-F1 beats the majority class's by the
declared margin (0.10) or its 95 percent item-cluster bootstrap lower bound lies above the majority class's. That
baseline gives every class but one an F1 of zero, so on balanced classes a model with no cue at all clears it
(proof 459: a cue-free fixture, lower bound 0.12 against 0.10). The declared alternative (`baseline:
permutation`) compares with the same model trained on labels shuffled across items: flagged at the margin over
the null's mean, or when the lower bound lies above the null's highest run. Both flags are always written;
`config/neg_synth.json` declares which one rejects a batch: the permutation null since D-714 (Seckin, 16 November
2026), the majority-class figure and flag reported beside it as information only.

A learned diagnostic in pure Python, never a keyword table (WORDS-A). Run by role V in its own folder; it prints
and writes aggregates only, never a text, an id or a per-item row.

    screen --set-dir <S set folder> --out <V>/cue_check.json

Sampler v2 (D-1018 section 3 and its binding approval) adds two checks, both Python only and counts only:

- the statement-text screen (`statement_screen`, declared in config/neg_synth_v2.json screens.statement_text): under
  v2 the statements on record predict a wording's fate by design (they show its class), so its null permutes the
  labels WITHIN each class (never across classes): a model of the statements' words alone that beats that null by
  the cue margin carries fate information beyond the class (a leak); its lower bound above the declared Bayes
  ceiling of the same figure (macro-F1 against macro-F1) is one too. One row per wording: the words of every
  statement on record about it (each party's statements on that wording, else its article-level ones, the scorer's
  `applicable`), its fate and M10 class from the build's key, its class from the card; a class with fewer rows
  than the declared minimum is left out and counted;
- the siblings check (`siblings_check`): the cue screen above run as declared and again without its siblings
  feature, so whether a cue flag rests on the article's count of competing wordings (v2's one winner per article
  makes fates depend on it) is shown, never hidden. It reports; it does not change the cue screen's rule.

    statement-screen --set-dir <S set folder> --keys <S keys folder> --config config/neg_synth_v2.json --out <file>
    siblings-check --set-dir <S set folder> --config config/neg_synth_v2.json --out <file>
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools"))

import neg_synth as ns  # noqa: E402

SCHEMA = "neg-synth-cue-v1"
BASELINES = ("majority", "permutation")
STATEMENT_SCHEMA = "neg-synth-statement-screen-v1"
SIBLINGS_SCHEMA = "neg-synth-siblings-check-v1"
STATEMENT_NULLS = ("within_class",)
CEILING_CLASS_LEFT_OUT = ("a class is left out of this batch, so its kept rows are not the class mix the declared "
                          "ceiling was simulated on")
# Exit codes of the two v2 sub-commands: a flag (2, as the cue screen); a target not assessable and none flagged (3),
# never a silent 0; the siblings check exits 2 only on a flag that rests on the siblings feature (it reports the
# rest).
EXIT_FLAGGED, EXIT_NOT_ASSESSABLE = 2, 3


def rows_of_builds(builds, cfg):
    """One row per proposal: its item, its wording, its article's count of wordings, and its three targets."""
    rows = []
    for b in builds:
        item, key = ns.sna.build_item(b)
        for a in item["articles"]:
            for p in a["proposals"]:
                k = key["proposals"][p["id"]]
                rows.append({"item": item["item_id"], "text": p["text"], "siblings": len(a["proposals"]),
                             "fate": k["fate"], "conflict": k["conflict"], "m10": ns.m10_class(cfg, k["fate"])})
    return rows


def rows_of_set(set_dir, cfg):
    return rows_of_builds([json.loads(p.read_text(encoding="utf-8"))
                           for p in sorted(Path(set_dir).glob("build/*/build.json"))], cfg)


def features(row):
    words = ns.sna.norm_text(row["text"]).split()
    f = {"w:" + w: 1.0 for w in words}
    f["len:%d" % min(len(words) // 5, 8)] = 1.0
    f["siblings:%d" % row["siblings"]] = 1.0
    f["bias"] = 1.0
    return f


def train(xs, ys, classes, cue):
    w = {c: {} for c in classes}
    for _epoch in range(cue["epochs"]):
        for x, y in zip(xs, ys):
            scores = {c: sum(w[c].get(f, 0.0) * v for f, v in x.items()) for c in classes}
            top = max(scores.values())
            exp = {c: math.exp(s - top) for c, s in scores.items()}
            z = sum(exp.values())
            for c in classes:
                g = exp[c] / z - (1.0 if c == y else 0.0)
                wc = w[c]
                for f, v in x.items():
                    wc[f] = wc.get(f, 0.0) * (1 - cue["rate"] * cue["l2"]) - cue["rate"] * g * v
    return w


def predict(w, x):
    return max(sorted(w), key=lambda c: sum(w[c].get(f, 0.0) * v for f, v in x.items()))


def macro_f1(gold, pred):
    classes = sorted(set(gold))
    if not classes:
        return None
    total = 0.0
    for c in classes:
        tp = sum(1 for g, p in zip(gold, pred) if g == c and p == c)
        fp = sum(1 for g, p in zip(gold, pred) if g != c and p == c)
        fn = sum(1 for g, p in zip(gold, pred) if g == c and p != c)
        total += 2 * tp / (2 * tp + fp + fn) if tp else 0.0
    return total / len(classes)


def folds_of(items, k):
    order = sorted(set(items), key=lambda i: hashlib.sha256(("neg-synth-cue:" + i).encode("utf-8")).hexdigest())
    return {item: n % k for n, item in enumerate(order)}


def cross_predictions(rows, target, cue, labels=None, feats=None):
    """Out-of-fold predictions of the cue model and of the training folds' majority class. `feats` is the row's
    feature map (default the cue screen's `features`)."""
    labels = labels or [r[target] for r in rows]
    fold = folds_of([r["item"] for r in rows], cue["folds"])
    xs = [(feats or features)(r) for r in rows]
    cue_pred, maj_pred = [None] * len(rows), [None] * len(rows)
    for f in range(cue["folds"]):
        train_i = [i for i, r in enumerate(rows) if fold[r["item"]] != f]
        test_i = [i for i, r in enumerate(rows) if fold[r["item"]] == f]
        if not train_i or not test_i:
            continue
        classes = sorted({labels[i] for i in train_i})
        majority = sorted(Counter(labels[i] for i in train_i).items(), key=lambda kv: (-kv[1], kv[0]))[0][0]
        w = train([xs[i] for i in train_i], [labels[i] for i in train_i], classes, cue)
        for i in test_i:
            cue_pred[i] = predict(w, xs[i])
            maj_pred[i] = majority
    keep = [i for i in range(len(rows)) if cue_pred[i] is not None]
    return keep, labels, cue_pred, maj_pred


def screen_target(rows, target, cue, feats=None):
    rows = [r for r in rows if r[target] is not None]
    keep, gold, cue_pred, maj_pred = cross_predictions(rows, target, cue, feats=feats)
    g = [gold[i] for i in keep]
    cue_f1 = macro_f1(g, [cue_pred[i] for i in keep])
    maj_f1 = macro_f1(g, [maj_pred[i] for i in keep])
    by_item = {}
    for i in keep:
        by_item.setdefault(rows[i]["item"], []).append(i)
    items = sorted(by_item)
    rng = random.Random(cue["seed"])
    boots = []
    for _ in range(cue["bootstrap"]):
        pick = [i for it in (rng.choice(items) for _ in items) for i in by_item[it]]
        boots.append(macro_f1([gold[i] for i in pick], [cue_pred[i] for i in pick]))
    boots.sort()
    lower = boots[int(0.025 * len(boots))] if boots else None
    null = []
    for n in range(cue["permutations"]):
        prng = random.Random("%d:null:%d" % (cue["seed"], n))
        labels = [r[target] for r in rows]
        prng.shuffle(labels)
        k2, g2, c2, _m2 = cross_predictions(rows, target, cue, labels=labels, feats=feats)
        null.append(macro_f1([g2[i] for i in k2], [c2[i] for i in k2]))
    null_mean = sum(null) / len(null) if null else None
    flags = {
        # The method as written (NEG_FINAL_ITEMS_METHOD.md section 2): against the majority class's macro-F1.
        "majority": bool(cue_f1 - maj_f1 >= cue["margin"] or (lower is not None and lower > maj_f1)),
        # The declared alternative: against the same model trained on labels shuffled across items.
        "permutation": bool(null and (cue_f1 - null_mean >= cue["margin"] or (lower is not None and lower > max(null))))}
    return {"rows": len(keep), "items": len(items), "classes": dict(Counter(g)),
            "cue_macro_f1": round(cue_f1, 4), "majority_macro_f1": round(maj_f1, 4),
            "cue_lower_95": round(lower, 4), "permutation_null_macro_f1": round(null_mean, 4) if null else None,
            "permutation_null_max": round(max(null), 4) if null else None,
            "flag_majority": flags["majority"], "flag_permutation": flags["permutation"],
            "baseline": cue["baseline"], "flag": flags[cue["baseline"]]}


def screen(rows, cfg=None, feats=None):
    cfg = cfg or ns.load_config()
    cue = cfg["screens"]["cue"]
    if cue.get("baseline") not in BASELINES:
        raise ValueError("the cue check's baseline is declared as one of %s" % (BASELINES,))
    out = {"schema": SCHEMA, "targets": {t: screen_target(rows, t, cue, feats) for t in cue["targets"]}}
    out["flagged"] = sorted(t for t, v in out["targets"].items() if v["flag"])
    return out


# ---------------------------------------------------------------------------
# sampler v2: the statement-text screen and its within-class permutation null (D-1018 section 3)


def statement_rows(cards, builds, cfg):
    """One row per wording of each build: its item, the words of the statements on record about it (every
    party's statements on that wording, else its article-level ones: score_neg_advisor.applicable), its fate and
    M10 class (the build's key) and its class (the card's declared key). A build with no card refuses."""
    by_id = {c["item_id"]: c for c in cards}
    rows = []
    for b in builds:
        card = by_id.get(b["item_id"])
        if card is None or "fate_rule" not in card["hidden"]:
            raise ValueError("refused: the statement-text screen needs the v2 card of every build")
        item, key = ns.sna.build_item(b)
        positions = b.get("positions") or []
        parties = sorted({p["party"] for p in positions})
        for a in item["articles"]:
            for n, p in enumerate(a["proposals"], 1):
                said = [q["quote"] for party in parties for q in ns.sna.applicable(positions, party, a["id"], n)]
                k = key["proposals"][p["id"]]
                rows.append({"item": item["item_id"], "text": "\n".join(said), "fate": k["fate"],
                             "m10": ns.m10_class(cfg, k["fate"]),
                             "class": card["declared_key"]["proposals"][p["id"]]["class"]})
    return rows


def statement_features(row):
    """The statement screen's features: the statements' words (the scorer's norm_text) and a bias; no length,
    count, sibling, class or wording text (D-1018: the features are named)."""
    f = {"w:" + w: 1.0 for w in ns.sna.norm_text(row["text"]).split()}
    f["bias"] = 1.0
    return f


def within_class(labels, classes, rng):
    """The labels shuffled within each class, never across: the null keeps what the class tells by design."""
    out = list(labels)
    groups = {}
    for i, c in enumerate(classes):
        groups.setdefault(c, []).append(i)
    for c in sorted(groups):
        idx = groups[c]
        vals = [out[i] for i in idx]
        rng.shuffle(vals)
        for i, v in zip(idx, vals):
            out[i] = v
    return out


def check_statement_block(st, cue):
    if not isinstance(st, dict) or st.get("null") not in STATEMENT_NULLS:
        raise ValueError("screens.statement_text declares its null as one of %s" % (STATEMENT_NULLS,))
    if type(st.get("min_rows_per_class")) is not int or st["min_rows_per_class"] < 2:
        raise ValueError("screens.statement_text.min_rows_per_class is a whole number of at least 2")
    if not st.get("targets") or any(t not in ("fate", "m10") for t in st["targets"]):
        raise ValueError("screens.statement_text.targets are fate and/or m10")
    for t, v in (st.get("bayes_ceiling_macro_f1") or {}).items():
        if t not in st["targets"] or isinstance(v, bool) or not isinstance(v, (int, float)) or not 0 < v <= 1:
            raise ValueError("screens.statement_text.bayes_ceiling_macro_f1 gives a share for a declared target")
    return st


def statement_target(rows, target, cue, st):
    """The screen of one target: classes under the declared minimum left out (counted), the statements' model by
    cross-validation grouped by item, its item-cluster bootstrap lower bound, and the within-class null."""
    rows = [r for r in rows if r[target] is not None]
    size = Counter(r["class"] for r in rows)
    small = sorted(c for c, n in size.items() if n < st["min_rows_per_class"])
    kept = [r for r in rows if r["class"] not in small]
    out = {"rows": len(kept), "rows_left_out": len(rows) - len(kept), "classes_left_out": small,
           "classes": dict(sorted(Counter(r["class"] for r in kept).items()))}
    if len({r["class"] for r in kept}) < 1 or len({r[target] for r in kept}) < 2:
        return dict(out, assessable=False, flag=None)
    keep, gold, pred, _maj = cross_predictions(kept, target, cue, feats=statement_features)
    g = [gold[i] for i in keep]
    f1 = macro_f1(g, [pred[i] for i in keep])
    by_item = {}
    for i in keep:
        by_item.setdefault(kept[i]["item"], []).append(i)
    items = sorted(by_item)
    rng = random.Random(cue["seed"])
    boots = sorted(macro_f1([gold[i] for i in pick], [pred[i] for i in pick]) for pick in (
        [i for it in (rng.choice(items) for _ in items) for i in by_item[it]] for _ in range(cue["bootstrap"])))
    lower = boots[int(0.025 * len(boots))] if boots else None
    null = []
    for n in range(cue["permutations"]):
        prng = random.Random("%d:within_class:%d" % (cue["seed"], n))
        labels = within_class([r[target] for r in kept], [r["class"] for r in kept], prng)
        k2, g2, c2, _m2 = cross_predictions(kept, target, cue, labels=labels, feats=statement_features)
        null.append(macro_f1([g2[i] for i in k2], [c2[i] for i in k2]))
    null_mean = sum(null) / len(null) if null else None
    ceiling = (st.get("bayes_ceiling_macro_f1") or {}).get(target)
    # The declared ceiling is the simulation's, on all rows of its class mix (config: "ceilings are the
    # simulation's, never the hand table's"); a lower bound on a batch with a class left out is not on that mix,
    # so the ceiling flag is not assessable there (None, with its reason), never read against it.
    ceiling_off = ceiling is not None and not ceiling_on_declared_mix(small)
    flags = {"margin": bool(null and f1 - null_mean >= cue["margin"]),
             "ceiling": None if ceiling is None or ceiling_off else bool(lower is not None and lower > ceiling)}
    return dict(out, assessable=True, items=len(items), statement_macro_f1=round(f1, 4),
                lower_95=round(lower, 4) if lower is not None else None,
                within_class_null_macro_f1=round(null_mean, 4) if null else None,
                within_class_null_max=round(max(null), 4) if null else None,
                bayes_ceiling_macro_f1=ceiling, flag_margin=flags["margin"], flag_ceiling=flags["ceiling"],
                **({"ceiling_not_assessable": CEILING_CLASS_LEFT_OUT} if ceiling_off else {}),
                flag=bool(flags["margin"] or flags["ceiling"]))


def ceiling_on_declared_mix(classes_left_out):
    """True when the batch's kept rows can be read against the declared ceiling: no class was left out. The
    ceiling is the simulation's on its own class mix; re-weighting it to a batch's kept classes would need each
    class's own ceiling, which the config does not declare (its fate shares are the hand table, and its note says
    the ceilings are the simulation's, never the hand table's), so a batch with a class left out is not assessed."""
    return not classes_left_out


def statement_screen(rows, cfg):
    """The statement-text screen of a v2 batch: aggregates only (no text, id or row)."""
    cue = cfg["screens"]["cue"]
    st = check_statement_block((cfg["screens"] or {}).get("statement_text"), cue)
    out = {"schema": STATEMENT_SCHEMA, "null": st["null"], "margin": cue["margin"],
           "min_rows_per_class": st["min_rows_per_class"],
           "targets": {t: statement_target(rows, t, cue, st) for t in st["targets"]}}
    out["flagged"] = sorted(t for t, v in out["targets"].items() if v.get("flag"))
    out["not_assessable"] = sorted(t for t, v in out["targets"].items() if not v.get("assessable"))
    return out


def features_without_siblings(row):
    """The cue screen's features with its siblings feature left out (nothing else changes)."""
    return {k: v for k, v in features(row).items() if not k.startswith("siblings:")}


def siblings_check(rows, cfg):
    """The cue screen as declared beside the same screen without its siblings feature (D-1018 approval, section
    3): a target flagged with the feature and not without it is listed under rests_on_siblings. Reports only."""
    with_f = screen(rows, cfg)
    without = screen(rows, cfg, feats=features_without_siblings)
    keys = ("cue_macro_f1", "permutation_null_macro_f1", "permutation_null_max", "cue_lower_95", "flag")
    return {"schema": SIBLINGS_SCHEMA,
            "with_siblings": {t: {k: v[k] for k in keys} for t, v in with_f["targets"].items()},
            "without_siblings": {t: {k: v[k] for k in keys} for t, v in without["targets"].items()},
            "flagged_with": with_f["flagged"], "flagged_without": without["flagged"],
            "rests_on_siblings": sorted(set(with_f["flagged"]) - set(without["flagged"]))}


def _cards_of(keys_dir, builds):
    return [json.loads((Path(keys_dir) / ("%s.card.json" % b["item_id"])).read_text(encoding="utf-8"))
            for b in builds]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("screen")
    p.add_argument("--set-dir", required=True)
    p.add_argument("--out", required=True)
    for name in ("statement-screen", "siblings-check"):
        q = sub.add_parser(name)
        q.add_argument("--set-dir", required=True)
        q.add_argument("--out", required=True)
        q.add_argument("--config", default=str(ns.CONFIG_V2_PATH))
        if name == "statement-screen":
            q.add_argument("--keys", required=True)
    args = ap.parse_args(argv)
    if args.cmd == "screen":
        cfg = ns.load_config()
        out = screen(rows_of_set(args.set_dir, cfg), cfg)
    else:
        cfg = ns.load_config(args.config)
        builds = [json.loads(q.read_text(encoding="utf-8")) for q in sorted(Path(args.set_dir).glob("build/*/build.json"))]
        out = (statement_screen(statement_rows(_cards_of(args.keys, builds), builds, cfg), cfg)
               if args.cmd == "statement-screen" else siblings_check(rows_of_builds(builds, cfg), cfg))
    path = ns.na.outside_repository(args.out)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(out, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(out, sort_keys=True))
    return exit_code(args.cmd, out)


def exit_code(cmd, out):
    """The process exit of one sub-command's output: the cue screen as before (2 on a flag); the statement screen 2
    on a flag, else 3 with a refusal line when a target is not assessable or its ceiling flag could not be read
    (ceiling_not_assessable: a class left out; never a silent 0); the siblings check 2 only on
    rests_on_siblings (flagged_with alone is the cue screen's own flag, reported, not this check's)."""
    if cmd == "screen":
        return EXIT_FLAGGED if out["flagged"] else 0
    if cmd == "siblings-check":
        return EXIT_FLAGGED if out["rests_on_siblings"] else 0
    if out["flagged"]:
        return EXIT_FLAGGED
    ceiling_unread = sorted(t for t, v in (out.get("targets") or {}).items() if "ceiling_not_assessable" in v)
    if out["not_assessable"]:
        print("refused: the statement-text screen could not assess %s" % ", ".join(out["not_assessable"]),
              file=sys.stderr)
    if ceiling_unread:
        print("refused: the statement-text screen could not read the ceiling flag of %s (%s)"
              % (", ".join(ceiling_unread), CEILING_CLASS_LEFT_OUT), file=sys.stderr)
    if out["not_assessable"] or ceiling_unread:
        return EXIT_NOT_ASSESSABLE
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
