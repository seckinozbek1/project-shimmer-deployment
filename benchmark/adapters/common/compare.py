"""What the other-domain and probe adapters add to the shared commands (Annex D, D-S77, D-S78).

  draw         --input <release file> --out <sample.json> [--side development|holdout]
               [--exclude <the overlap check's file>]
               the seeded stratified draw an adapter declares (`draw_plan`), written before
               any read: per stratum, the stratum's ids sorted as strings, then
               random.Random(<seed>:<stratum>).sample(ids, k), then sorted; the sample file
               holds ids and counts only, never text or gold
  label-fields --items <items.json> --answers <answers.json> --out <labels.json>
               the probe's second arm: answers computed in Python from fields a model filled
               (the causal engine's `answer()` result per item), read into the labels form
               `score` reads; a refusal or an unparsed reply is ABSTAIN with its reason
  compare      --a <labels.json> --b <labels.json> --bundles <build> --out <file>
               the exact two-sided McNemar test on per-item correctness, overall and per
               declared stratum, on the items both arms label
  report       --labels <labels.json> --bundles <build> --out <file> [--population <file>]
               per-stratum accuracy with Wilson 95 percent intervals, the figures reweighted
               to the population's own mix where `--population` (the draw's counts) is given,
               and the adapter's bootstrap interval where it declares one
  overlap-digest, overlap   the document-level overlap check against the training mixes,
               split between the lead and role B (common/overlap.py)
  leakage-digest, leakage   the D-S100 item 2 leakage proof (common/leakage.py): exact text, a
               shared 8-word run and, with --embed, embedding cosine, fingerprints only
  decide       --cladder <compare.json> --corr2cause <compare.json> --out <file>
               --cladder-sample <sample.json> --corr2cause-sample <sample.json>
               each set's one primary comparison and its rule (CLadder: McNemar; Corr2Cause:
               `compare`'s paired-bootstrap `primary` on F1 of valid, D-376), and the secondary
               family Holm-adjusted (CAUSAL_PROBE_PLAN.md section 5); each compare file is
               FIELDS (`--a`) against B1 (`--b`)

Correctness is the adapter's own (`item_correct(label, gold)`): Corr2Cause reads any label that
is not valid as a prediction of invalid. Standard library only.
"""
from __future__ import annotations

import argparse
import json
import math
import random
import sys
from pathlib import Path

from . import bundle, cli, leakage, mapping, metrics, overlap

FIELDS_ARM = "FIELDS"
Z95 = 1.959963984540054
EXIT_REFUSED = cli.EXIT_REFUSED


# ---------------------------------------------------------------------------
# the draw


def allocate(total: int, available: dict, order) -> dict:
    """{stratum: k}: `total` split equally over the strata in `order` (rounded down, the
    remainder one each to the strata in that order); a stratum the release does not hold has
    its share given equally to the others the same way, and a stratum with fewer items than
    its share gives all of them, its shortfall given the same way, until nothing moves."""
    open_ = [s for s in order if available.get(s, 0) > 0]
    fixed, left = {}, total
    while open_:
        base, extra = divmod(left, len(open_))
        share = {s: base + (1 if i < extra else 0) for i, s in enumerate(open_)}
        short = [s for s in open_ if available[s] < share[s]]
        if not short:
            fixed.update(share)
            break
        for s in short:
            fixed[s] = available[s]
            left -= available[s]
            open_.remove(s)
    return {s: fixed.get(s, 0) for s in order}


def draw_ids(ids_by_stratum: dict, quota: dict, seed: str) -> dict:
    """{stratum: sorted drawn ids}: the stratum's ids sorted as strings, sampled by
    random.Random(seed + ':' + stratum), then sorted."""
    out = {}
    for stratum, k in quota.items():
        pool = sorted(str(i) for i in ids_by_stratum.get(stratum, ()))
        out[stratum] = sorted(random.Random(seed + ":" + stratum).sample(pool, k)) if k else []
    return out


def read_sample(path) -> set:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    rows = data.get("ids") if isinstance(data, dict) else data
    if not isinstance(rows, list) or not all(isinstance(r, str) for r in rows):
        raise ValueError("the sample file holds no list of string ids under `ids`")
    if len(set(rows)) != len(rows):
        raise ValueError("the sample file lists an id twice")
    return set(rows)


def keep_sampled(records, sample_path, id_of) -> list:
    """The records the sample lists; an id the sample lists that the release lacks is refused."""
    if not sample_path:
        return list(records)
    wanted = read_sample(sample_path)
    kept = [r for r in records if id_of(r) in wanted]
    missing = sorted(wanted - {id_of(r) for r in kept})
    if missing:
        raise ValueError("sampled ids the release does not hold: " + ", ".join(missing[:10]))
    return kept


# ---------------------------------------------------------------------------
# measures


def wilson(k: int, n: int, z: float = Z95) -> dict:
    if n == 0:
        return {"k": 0, "n": 0, "value": 0.0, "low": 0.0, "high": 0.0}
    p = k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return {"k": k, "n": n, "value": p, "low": max(0.0, centre - half), "high": min(1.0, centre + half)}


def mcnemar_exact(b: int, c: int) -> float:
    """Two-sided exact McNemar p: twice the binomial(b + c, 1/2) tail at min(b, c), at most 1."""
    n = b + c
    if n == 0:
        return 1.0
    tail = sum(math.comb(n, i) for i in range(min(b, c) + 1)) / 2 ** n
    return min(1.0, 2 * tail)


def bootstrap(values, measure, resamples: int, seed: str) -> dict:
    """The 2.5 and 97.5 percentiles of `measure` over `resamples` resamples with replacement,
    drawn by random.Random(seed)."""
    rng = random.Random(seed)
    n = len(values)
    if n == 0:
        return {"low": 0.0, "high": 0.0, "resamples": resamples, "seed": seed}
    stats = sorted(measure([values[rng.randrange(n)] for _ in range(n)]) for _ in range(resamples))
    return {"low": stats[int(0.025 * (resamples - 1))], "high": stats[int(0.975 * (resamples - 1))],
            "resamples": resamples, "seed": seed}


def _default_correct(label, gold):
    return label == gold and label != mapping.ABSTAIN


def _correct(adapter):
    return getattr(adapter, "item_correct", _default_correct)


def _rows(adapter, labels, bundles):
    """[(row, answer)] of the scored view of a labels file's primary analysis."""
    view = mapping.scored_view(adapter.SPEC, labels["primary"])
    answers, _documents = metrics.read_gold(bundles)
    missing = [r["item_id"] for r in view["labels"] if r["item_id"] not in answers]
    if missing:
        raise ValueError("labels for items with no gold: " + ", ".join(missing[:5]))
    return [(r, answers[r["item_id"]]) for r in view["labels"]]


def holm(pvalues: dict) -> dict:
    """Holm's step-down adjustment of a {name: p} family."""
    order = sorted(pvalues, key=lambda k: (pvalues[k], k))
    adjusted, running = {}, 0.0
    for rank, name in enumerate(order):
        running = max(running, min(1.0, (len(order) - rank) * pvalues[name]))
        adjusted[name] = running
    return adjusted


PRIMARY_ALPHA = 0.05
# D-S82: what differs between the two arms the decision compares, written by Python with it.
PROBE_FACTORS = {"differs": ["prompt form (fixed fields against a label)", "computation (Python against the model)"],
                 "same": ["items", "model", "checkpoint", "decoding policy", "output allowance (2,048 tokens)",
                          "path (sdpa, one shot)", "model load (one replay pass)", "hardware type"],
                 "attribution": "joint: no isolating run, so no difference is credited to one factor (D-S82)"}


def interval_above_zero(primary) -> bool:
    """Corr2Cause's rule (D-376): the paired-bootstrap interval's low end is above zero."""
    return primary["low"] > 0


def planned_from_sample(sample) -> int:
    """The items a set's draw actually drew (`draw`'s sample file: its `drawn` counts per stratum),
    so a stratum the release holds short of its share counts as drawn, never as missing."""
    drawn = (sample or {}).get("drawn")
    if not isinstance(drawn, dict) or not all(type(v) is int and v >= 0 for v in drawn.values()):
        raise ValueError("the sample file holds no drawn counts")
    ids = sample.get("ids")
    if not isinstance(ids, list) or len(ids) != sum(drawn.values()) or len(set(ids)) != len(ids):
        raise ValueError("the sample file's drawn counts do not equal its ids")
    return sum(drawn.values())


def complete(block, name, planned) -> tuple:
    """(complete, reason): every planned item is in both arms, and nothing is left out."""
    left = block.get("left_out") or {}
    if left.get("only_a") or left.get("only_b"):
        return False, "items_in_one_arm_only"
    if block["overall"]["items"] != planned.get(name):
        return False, "items_%d_of_%s_planned" % (block["overall"]["items"], planned.get(name))
    return True, None


def decide(cladder, corr2cause, planned) -> dict:
    """Each set's one primary comparison and its rule, and the secondary family under Holm
    (CAUSAL_PROBE_PLAN.md section 5, D-376), from two `compare` outputs whose `a` arm is FIELDS
    and `b` arm B1. CLadder's primary: overall accuracy, exact two-sided McNemar; met only when
    the fields arm is right on more items and p is at most PRIMARY_ALPHA. Corr2Cause's primary:
    F1 of valid, `compare`'s paired bootstrap of the difference; met only when the interval's low
    end is above zero. Each set is judged on its own primary; the two are never joined into one
    claim. Secondary, Holm-adjusted together: CLadder's three rungs and Corr2Cause's McNemar on
    per-item correctness (labelled secondary by `compare`). A partial comparison is REFUSED
    (`complete`: every planned item in both arms), so no verdict is written on a pass cut short."""
    for name, block in (("cladder", cladder), ("corr2cause", corr2cause)):
        if block is None:
            continue
        if (block.get("benchmark"), block.get("a_arm"), block.get("b_arm")) != (name, FIELDS_ARM, "B1"):
            raise ValueError("the %s comparison is not FIELDS against B1 on %s" % (name, name))
    for name, block in (("cladder", cladder), ("corr2cause", corr2cause)):
        if block is not None:
            whole, why = complete(block, name, planned)
            if not whole:
                raise ValueError("the %s comparison is partial (%s): no verdict is written" % (name, why))
    out = {"primary": {"cladder": None, "corr2cause": None}, "secondary": None, "alpha": PRIMARY_ALPHA,
           "factor_record": PROBE_FACTORS}
    if cladder is not None:
        o = cladder["overall"]
        higher = o["a_correct"] > o["b_correct"]
        out["primary"]["cladder"] = {
            "comparison": "CLadder overall accuracy, the fields arm against B1, exact McNemar, two-sided",
            "p": o["mcnemar_exact_two_sided_p"], "fields_correct": o["a_correct"], "b1_correct": o["b_correct"],
            "items": o["items"], "fields_higher": higher,
            "met": bool(higher and o["mcnemar_exact_two_sided_p"] <= PRIMARY_ALPHA)}
    if corr2cause is not None:
        p = corr2cause.get("primary")
        if not isinstance(p, dict) or corr2cause.get("mcnemar_role") != "secondary":
            raise ValueError("the corr2cause comparison carries no paired-bootstrap primary")
        out["primary"]["corr2cause"] = {
            "comparison": "Corr2Cause F1 of valid, the fields arm minus B1, paired bootstrap 95 percent interval",
            "difference": p["difference"], "low": p["low"], "high": p["high"], "resamples": p["resamples"],
            "met": bool(interval_above_zero(p))}
    family = {}
    if cladder is not None:
        for rung, block in sorted((cladder.get("by_rung") or {}).items()):
            family["cladder_rung_" + rung] = block["mcnemar_exact_two_sided_p"]
    if corr2cause is not None:
        family["corr2cause_overall"] = corr2cause["overall"]["mcnemar_exact_two_sided_p"]
    if family:
        out["secondary"] = {"raw": family, "holm": holm(family)}
    return out


def compare(adapter, labels_a, labels_b, bundles) -> dict:
    correct = _correct(adapter)
    a_rows = _rows(adapter, labels_a, bundles)
    a = {r["item_id"]: correct(r["label"], ans["gold"]) for r, ans in a_rows}
    b_rows = _rows(adapter, labels_b, bundles)
    b = {r["item_id"]: correct(r["label"], ans["gold"]) for r, ans in b_rows}
    answers = {r["item_id"]: ans for r, ans in b_rows}
    both = sorted(set(a) & set(b))

    def block(ids_):
        b10 = sum(1 for i in ids_ if a[i] and not b[i])
        b01 = sum(1 for i in ids_ if b[i] and not a[i])
        return {"items": len(ids_), "a_correct": sum(a[i] for i in ids_),
                "b_correct": sum(b[i] for i in ids_), "a_right_b_wrong": b10,
                "b_right_a_wrong": b01, "mcnemar_exact_two_sided_p": mcnemar_exact(b10, b01)}
    out = {"benchmark": adapter.BENCHMARK, "a_arm": labels_a["primary"]["arm"],
           "b_arm": labels_b["primary"]["arm"], "overall": block(both),
           "mcnemar_role": "secondary" if hasattr(adapter, "bootstrap_measure") else "primary",
           "left_out": {"only_a": sorted(set(a) - set(b)), "only_b": sorted(set(b) - set(a))},
           "comparability": metrics.NOT_COMPARABLE}
    note = getattr(adapter, "COMPARABILITY_NOTE", None)
    if note:
        out["comparability_note"] = note
    measure = getattr(adapter, "bootstrap_measure", None)
    if measure is not None:
        a_pairs = {r["item_id"]: (r["label"], ans["gold"]) for r, ans in _rows(adapter, labels_a, bundles)}
        b_pairs = {r["item_id"]: (r["label"], ans["gold"]) for r, ans in b_rows}
        joined = [(a_pairs[i], b_pairs[i]) for i in both]
        diff = lambda sample: measure([x for x, _y in sample]) - measure([y for _x, y in sample])  # noqa: E731
        out["primary"] = dict(bootstrap(joined, diff, adapter.BOOTSTRAP_RESAMPLES, adapter.BOOTSTRAP_SEED),
                              measure=adapter.BOOTSTRAP_NAME + ", a minus b, paired bootstrap over items",
                              a=measure([x for x, _y in joined]), b=measure([y for _x, y in joined]),
                              difference=diff(joined))
    for field in getattr(adapter, "STRATA", ()):
        groups = {}
        for i in both:
            groups.setdefault(str(answers[i].get(field)), []).append(i)
        out["by_" + field] = {k: block(v) for k, v in sorted(groups.items())}
    return out


def report(adapter, labels, bundles, population=None) -> dict:
    correct = _correct(adapter)
    rows = _rows(adapter, labels, bundles)
    flags = [(ans, correct(r["label"], ans["gold"])) for r, ans in rows]
    out = {"benchmark": adapter.BENCHMARK, "arm": labels["primary"]["arm"],
           "overall": wilson(sum(c for _a, c in flags), len(flags)),
           "comparability": metrics.NOT_COMPARABLE}
    for field in getattr(adapter, "STRATA", ()):
        groups = {}
        for ans, c in flags:
            groups.setdefault(str(ans.get(field)), []).append(c)
        out["by_" + field] = {k: wilson(sum(v), len(v)) for k, v in sorted(groups.items())}
    note = getattr(adapter, "COMPARABILITY_NOTE", None)
    if note:
        out["comparability_note"] = note
    if population is not None:
        out["reweighted"] = reweighted(adapter, flags, population)
        if getattr(adapter, "REWEIGHT_WITHIN", None) and getattr(adapter, "REWEIGHT_OUTER", False):
            out["overall_reweighted"] = overall_reweighted(adapter, out["reweighted"], population)
        classes = getattr(adapter, "WEIGHTED_CLASSES", None)
        if classes:
            out["reweighted_macro_f1"] = weighted_macro_f1(
                [(r["label"], ans["gold"], str(ans.get(adapter.REWEIGHT_BY))) for r, ans in rows],
                population["counts"], classes)
    measure = getattr(adapter, "bootstrap_measure", None)
    if measure is not None:
        pairs = [(r["label"], ans["gold"]) for r, ans in rows]
        out["bootstrap"] = dict(bootstrap(pairs, measure, adapter.BOOTSTRAP_RESAMPLES, adapter.BOOTSTRAP_SEED),
                                measure=adapter.BOOTSTRAP_NAME, value=measure(pairs))
    return out


def overall_reweighted(adapter, within, population) -> dict:
    """The overall figure with each value of REWEIGHT_WITHIN weighted by its population total
    (the sum of its counts), over the values the sample holds."""
    totals = {}
    for key, count in population["counts"].items():
        outer = str(key).split(":", 1)[0]
        totals[outer] = totals.get(outer, 0) + int(count)
    held = {k: totals.get(k, 0) for k in within if totals.get(k, 0)}
    total = sum(held.values())
    return {"value": sum(held[k] / total * within[k]["value"] for k in held) if total else 0.0,
            "weights": {k: held[k] / total for k in sorted(held)} if total else {},
            "measure": "accuracy, each %s weighted by its population total" % adapter.REWEIGHT_WITHIN}


def weighted_macro_f1(triples, counts, classes) -> dict:
    """Macro-F1 with each item weighted so its stratum carries the population's share:
    weight = (population count of its stratum / population total) / (sample count / sample
    size), over the strata the sample holds. ABSTAIN matches no class. `triples` are
    (predicted, gold, stratum)."""
    sample = {}
    for _p, _g, s in triples:
        sample[s] = sample.get(s, 0) + 1
    pop = {s: int(counts.get(s, 0)) for s in sample}
    pop_total, n = sum(pop.values()), len(triples)
    weight = {s: (pop[s] / pop_total) / (sample[s] / n) if pop_total else 0.0 for s in sample}
    per = {}
    for cls in classes:
        tp = sum(weight[s] for p, g, s in triples if p == cls and g == cls)
        fp = sum(weight[s] for p, g, s in triples if p == cls and g != cls)
        fn = sum(weight[s] for p, g, s in triples if g == cls and p != cls)
        per[cls] = 2 * tp / (2 * tp + fp + fn) if (2 * tp + fp + fn) else 0.0
    return {"macro_f1": sum(per.values()) / len(classes), "per_class_f1": per,
            "weights": {s: weight[s] for s in sorted(weight)},
            "population_strata_not_sampled": sorted(set(counts) - set(sample))}


def reweighted(adapter, flags, population) -> dict:
    """Accuracy reweighted to the population's own mix: within each value of the adapter's
    REWEIGHT_WITHIN field (the whole sample where it is None), the per-REWEIGHT_BY accuracies
    weighted by the population counts of the values the sample holds. A population value the
    sample does not hold is listed, and the weights are those of the values it does hold."""
    by, within = adapter.REWEIGHT_BY, getattr(adapter, "REWEIGHT_WITHIN", None)
    counts = population["counts"]
    groups = {}
    for ans, c in flags:
        outer = str(ans.get(within)) if within else "all"
        groups.setdefault(outer, {}).setdefault(str(ans.get(by)), []).append(c)
    out = {}
    for outer, cells in sorted(groups.items()):
        pop = {k: int(v) for k, v in counts.items()
               if (str(k).split(":", 1)[0] == outer if within else True)}
        names = {str(k).split(":", 1)[1] if within else str(k): v for k, v in pop.items()}
        held = {k: v for k, v in names.items() if k in cells and v}
        total = sum(held.values())
        value = sum(held[k] / total * (sum(cells[k]) / len(cells[k])) for k in held) if total else 0.0
        out[outer] = {"value": value, "weights": {k: held[k] / total for k in sorted(held)} if total else {},
                      "population_values_not_sampled": sorted(set(names) - set(cells))}
    return out


# ---------------------------------------------------------------------------
# the probe's second arm


def label_fields(adapter, items_path, answers_path) -> dict:
    """The fields arm's labels from `answers.json`: {"items": [{item_id, answer, refused,
    parsed}]}, `answer` yes or no (for an independence query, yes means the hypothesis is
    valid), `refused` the engine's reason, `parsed` false when the reply gave no fields. An
    item with no answer row is ABSTAIN `fields_missing`; a row for an item not in the table
    is refused."""
    items = mapping.read_items(items_path)
    foreign = sorted({str(i.get("benchmark")) for i in items} - {adapter.BENCHMARK})
    if foreign:
        raise ValueError("items of another benchmark: " + ", ".join(foreign))
    data = json.loads(Path(answers_path).read_text(encoding="utf-8"))
    given = {}
    for row in data.get("items") or []:
        if row["item_id"] in given:
            raise ValueError("two answer rows for item " + row["item_id"])
        given[row["item_id"]] = row
    unknown = sorted(set(given) - {i["item_id"] for i in items})
    if unknown:
        raise ValueError("answers for items not in the table: " + ", ".join(unknown[:5]))
    rows, reasons = [], {}
    for item in sorted(items, key=lambda i: (str(i["document_id"]), str(i["item_id"]))):
        row = given.get(item["item_id"])
        if row is None:
            result = {"class": mapping.ABSTAIN, "basis": "fields_missing"}
        elif not row.get("parsed", True):
            result = {"class": mapping.ABSTAIN, "basis": "fields_unparsed"}
        elif row.get("refused"):
            result = {"class": mapping.ABSTAIN, "basis": "fields_refused"}
            reasons[str(row["refused"])] = reasons.get(str(row["refused"]), 0) + 1
        elif row.get("answer") == "yes":
            result = {"class": mapping.CLEAR, "basis": "fields_computed"}
        elif row.get("answer") == "no":
            result = {"class": mapping.FLAG, "basis": "fields_computed"}
        else:
            raise ValueError("answer %r for item %s is neither yes nor no" % (row.get("answer"), item["item_id"]))
        rows.append(mapping._row(adapter.SPEC, item, FIELDS_ARM, result))
    primary = mapping._labels(adapter.SPEC, FIELDS_ARM, rows, [])
    primary["counts"].update({
        "fields_computed": sum(1 for r in rows if r["basis"] == "fields_computed"),
        "fields_refused": sum(1 for r in rows if r["basis"] == "fields_refused"),
        "fields_unparsed": sum(1 for r in rows if r["basis"] == "fields_unparsed"),
        "fields_missing": sum(1 for r in rows if r["basis"] == "fields_missing")})
    primary["refusals_by_reason"] = dict(sorted(reasons.items()))
    primary["answers_schema"] = data.get("schema")
    return {"primary": primary}


# ---------------------------------------------------------------------------
# the command line


def leakage_main(adapter, argv) -> int:
    """`leakage-digest` (the side holding the training rows) and `leakage` (role B), see
    common/leakage.py: fingerprints only cross between them."""
    parser = argparse.ArgumentParser(prog=adapter.BENCHMARK + " " + argv[0])
    if argv[0] == "leakage-digest":
        parser.add_argument("--mix", action="append", required=True, help="<name>=<row file>")
    else:
        parser.add_argument("--digest", required=True)
        parser.add_argument("--input", required=True)
        parser.add_argument("--sample")
    parser.add_argument("--out", required=True)
    parser.add_argument("--embed", action="store_true", help="also the embedding test (loads the declared model)")
    parser.add_argument("--embed-device", choices=("cpu", "gpu"), default="cpu",
                        help="cpu, or the laptop's GPU only when nvidia-smi shows it idle (D-399)")
    args = parser.parse_args(argv[1:])
    try:
        embed = leakage.declared_embedder(args.embed_device) if args.embed else None
        if argv[0] == "leakage-digest":
            mixes = [tuple(m.split("=", 1)) for m in args.mix]
            if any(len(m) != 2 or not m[0] for m in mixes):
                raise ValueError("--mix takes <name>=<row file>")
            data = leakage.digest(mixes, embed)
            leakage.write_digest(data, args.out)
            print(json.dumps({"exact": len(data["exact"]), "hashes": len(data["hashes"]),
                              "vectors": len(data.get("vectors", [])), "files": data["files"]}, indent=2))
            return 0
        result = leakage.check(adapter, adapter.read_source(args.input), leakage.read_digest(args.digest),
                               {"sample": args.sample}, embed)
        result["input_sha256"] = cli._sha(args.input)
    except (ValueError, KeyError, OSError) as exc:
        print("refused: %s" % exc, file=sys.stderr)
        return EXIT_REFUSED
    bundle.write_json(Path(args.out), result)
    print(json.dumps({k: result[k] for k in ("documents_checked", "documents_flagged", "flagged_by_test")}, indent=2))
    return 0


def main(adapter, argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] not in ("draw", "label-fields", "compare", "report", "overlap-digest", "overlap", "decide",
                                       "leakage-digest", "leakage"):
        return cli.main(adapter, argv)
    if argv[0] in ("leakage-digest", "leakage"):
        return leakage_main(adapter, argv)
    if argv[0] == "decide":
        parser = argparse.ArgumentParser(prog=adapter.BENCHMARK + " decide")
        parser.add_argument("--cladder", required=True, help="CLadder's `compare --a <FIELDS> --b <B1>` output")
        parser.add_argument("--corr2cause", required=True, help="Corr2Cause's, the same way")
        parser.add_argument("--cladder-sample", required=True, help="CLadder's `draw` sample file (its drawn counts)")
        parser.add_argument("--corr2cause-sample", required=True, help="Corr2Cause's `draw` sample file")
        parser.add_argument("--out", required=True)
        args = parser.parse_args(argv[1:])
        try:
            read = lambda p: json.loads(Path(p).read_text(encoding="utf-8"))  # noqa: E731
            planned = {"cladder": planned_from_sample(read(args.cladder_sample)),
                       "corr2cause": planned_from_sample(read(args.corr2cause_sample))}
            result = decide(read(args.cladder), read(args.corr2cause), planned)
        except (ValueError, KeyError, OSError) as exc:
            print("refused: %s" % exc, file=sys.stderr)
            return EXIT_REFUSED
        bundle.write_json(Path(args.out), result)
        print(json.dumps({"primary": {k: (v or {}).get("met") for k, v in result["primary"].items()}}, indent=2))
        return 0
    parser = argparse.ArgumentParser(prog=adapter.BENCHMARK + " " + argv[0])
    if argv[0] == "draw":
        parser.add_argument("--input", required=True)
        parser.add_argument("--out", required=True)
        parser.add_argument("--side", choices=("development", "holdout"))
        parser.add_argument("--exclude", help="the overlap check's file: its documents are never drawn")
    elif argv[0] == "label-fields":
        parser.add_argument("--items", required=True)
        parser.add_argument("--answers", required=True)
        parser.add_argument("--out", required=True)
    elif argv[0] == "overlap-digest":
        parser.add_argument("--mix", action="append", required=True, help="<name>=<row file>")
        parser.add_argument("--out", required=True)
    elif argv[0] == "overlap":
        parser.add_argument("--digest", required=True)
        parser.add_argument("--input", required=True)
        parser.add_argument("--sample")
        parser.add_argument("--out", required=True)
    elif argv[0] == "compare":
        parser.add_argument("--a", required=True)
        parser.add_argument("--b", required=True)
        parser.add_argument("--bundles", required=True)
        parser.add_argument("--out", required=True)
    else:
        parser.add_argument("--labels", required=True)
        parser.add_argument("--bundles", required=True)
        parser.add_argument("--out", required=True)
        parser.add_argument("--population")
    args = parser.parse_args(argv[1:])
    read = lambda p: json.loads(Path(p).read_text(encoding="utf-8"))  # noqa: E731
    try:
        if argv[0] == "draw":
            if not hasattr(adapter, "draw_plan"):
                raise ValueError("this adapter declares no draw")
            records = adapter.read_source(args.input)
            excluded = set(cli.read_exclusions(args.exclude)) if args.exclude else set()
            kept = [r for r in records if adapter.document_key(r) not in excluded]
            result = adapter.draw_plan(kept, args.side)
            result["input_sha256"] = cli._sha(args.input)
            result["excluded_before_the_draw"] = {
                "file_sha256": cli._sha(args.exclude) if args.exclude else None,
                "records": len(records) - len(kept)}
        elif argv[0] == "label-fields":
            if not getattr(adapter, "FIELDS_ARM_DECLARED", False):
                raise ValueError("this adapter declares no fields arm")
            result = label_fields(adapter, args.items, args.answers)
        elif argv[0] == "overlap-digest":
            mixes = [tuple(m.split("=", 1)) for m in args.mix]
            if any(len(m) != 2 or not m[0] for m in mixes):
                raise ValueError("--mix takes <name>=<row file>")
            data = overlap.digest(mixes)
            overlap.write_digest(data, args.out)
            print(json.dumps({"hashes": len(data["hashes"]), "files": data["files"]}, indent=2))
            return 0
        elif argv[0] == "overlap":
            result = overlap.check(adapter, adapter.read_source(args.input), overlap.read_digest(args.digest),
                                   {"sample": args.sample})
            result["input_sha256"] = cli._sha(args.input)
        elif argv[0] == "compare":
            result = compare(adapter, read(args.a), read(args.b), args.bundles)
        else:
            population = read(args.population) if args.population else None
            if population is not None:     # the draw's own file, or its `population` block
                population = population.get("population", population)
            result = report(adapter, read(args.labels), args.bundles, population)
    except (mapping.Refused, ValueError, KeyError, OSError) as exc:
        print("refused: %s" % exc, file=sys.stderr)
        return EXIT_REFUSED
    bundle.write_json(Path(args.out), result)
    shown = {k: result[k] for k in ("quota", "drawn", "documents_checked", "documents_sharing_a_run",
                                    "documents_by_mix", "overall") if k in result}
    if isinstance(result.get("primary"), dict) and "counts" in result["primary"]:
        shown["counts"] = result["primary"]["counts"]
    print(json.dumps(shown, indent=2))
    return 0
