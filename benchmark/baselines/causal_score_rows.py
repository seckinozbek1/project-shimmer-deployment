"""Role C's scoring steps for the causal local arms (B1, E, QS): CAUSAL_LOCAL_ARMS_PREREG_20261202.md sections 4 and
5, section 10 item 3 (the rows adapter), R2 and R6. Python only, no model; role C alone runs it (it reads replies and
keys). Every pinned scorer is imported unchanged from the code tree given by --code (the unpacked code the passes ran);
where the prereg and those scorers differ, the prereg's rule is applied here around them, never inside them:

  merge    the per-staged-item `causal_probe.py judge` outputs into one B1 labels tree and one answers file per set;
           a B1 setup-failure record is refused (rule 20: every arm counts every question, no arm drops one)
  scope    the items table restricted to the staged ids (269: the B1 and E staged ids must be the same set and
           the declared count), and a scope file whose `drawn` counts are those ids (for `decide`'s planned count)
  replies  per staged item and prompt: a reply record held (R2, R6), the reply at its length allowance, and for the
           fields form the quote check of causal_quote_gate on the fields read by causal_probe.read_fields
  rows     the rows adapter (section 10 item 3): B1's and E's labels to {rows, empty}, QS composed by
           causal_quote_gate.compose (shimmer_system.compose_rows, quote_read.build_quote_arm unchanged), the QS
           labels file, the rule 21 rows (A and F as section 5 says), and the rule 20 scored views
  decide   compare.decide on QS against B1 (primary) or E against B1 (secondary, outside the Holm family), the
           planned count from the scope file, and "incomplete: n of N" with no word when a prompt lacks a reply
  summary  the builder-safe aggregates: counts and figures only, no item id, text, reply or reason by kind

Rule 21 outcomes (section 5): B1 undecided A, B1 unparsed F; E computed C or W, E refused with parsed fields A, E
unparsed or without a reply F; any reply at its length allowance F; QS takes the outcome of the arm it took its label
from. Rule 20 (section 5): a non-answer is the wrong class for its item; for a set whose adapter declares a class F1
(`bootstrap_measure`) the scored view writes that wrong class before compare and report read it, so F1 and McNemar
read it alike (for accuracy-only sets a non-answer already counts wrong and the view is the labels file itself).

Exit 0 written, 2 refused.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib
import json
import sys
from pathlib import Path

SCHEMA = "causal-score-rows-v1"
DATASETS = ("cladder", "corr2cause")
B1, E, QS = "B1", "E", "QS"
ARM_NAMES = {QS: "quote-checked Shimmer (QS)", E: "engine alone (E)", B1: "bare model (B1)"}
RULE20_BASIS = "rule20_wrong_class"
M = {}


class Refused(Exception):
    pass


# ---------------------------------------------------------------------------
# the code tree


def setup(code):
    """Import every scorer from the code tree `code` and nowhere else."""
    root = Path(code).resolve()
    for p in (root / "scripts", root / "benchmark" / "baselines", root / "benchmark" / "adapters"):
        if str(p) not in sys.path:
            sys.path.insert(0, str(p))
    names = {"compare": "common.compare", "mapping": "common.mapping", "metrics": "common.metrics",
             "cp": "causal_probe", "gate": "causal_quote_gate", "fr": "fallback_read", "replies": "reply_records"}
    for key, name in names.items():
        M[key] = importlib.import_module(name)
    M["adapters"] = {d: importlib.import_module(d + ".adapter") for d in DATASETS}
    for mod in list(M.values()) + list(M["adapters"].values()):
        if isinstance(mod, dict):
            continue
        if root not in Path(mod.__file__).resolve().parents:
            raise Refused("a scorer was imported from outside the code tree: " + Path(mod.__file__).name)
    return root


def _read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _write(path, value):
    path = Path(path)
    if path.exists():
        raise Refused("exists already: " + path.name)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=1, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")


# ---------------------------------------------------------------------------
# merge


def setup_failures(b1_dirs):
    """The B1 setup-failure records (mapping.B1_SETUP_FAILURE_FILE) in the judged B1 output."""
    return sum(1 for d in b1_dirs for doc in (Path(d) / "b1").glob("*")
               if (doc / M["mapping"].B1_SETUP_FAILURE_FILE).exists())


def merge(b1_dirs, e_dirs, out):
    mapping, cp = M["mapping"], M["cp"]
    out = Path(out)
    if out.exists():
        raise Refused("the merge folder exists already")
    setup_failures_found = setup_failures(b1_dirs)
    if setup_failures_found:
        raise Refused("%d B1 setup-failure record(s) in the judged B1 output; rule 20 drops no question" % setup_failures_found)
    files, items, counts, incomplete = {}, set(), {}, {"b1": 0, "e": 0}
    answers = {d: [] for d in DATASETS}
    for arm, dirs in (("b1", b1_dirs), ("e", e_dirs)):
        for d in dirs:
            d = Path(d)
            judged = _read(d / "judgements.json")
            if judged.get("schema") != cp.JUDGEMENT_SCHEMA:
                raise Refused("not a judged folder: " + d.name)
            incomplete[arm] += judged.get("complete") is not True
            for k, v in (judged.get("counts") or {}).items():
                counts[k] = counts.get(k, 0) + int(v)
            has_answers = any(d.glob("answers_*.json"))
            if (arm == "b1" and has_answers) or (arm == "e" and (d / "b1").exists()):
                raise Refused("judged folder %s holds the other form" % d.name)
            if arm == "b1":
                for f in sorted((d / "b1").glob("*/" + mapping.B1_LABELS_DIR + "/*.json")):
                    rel = f.relative_to(d / "b1")
                    if rel in files or f.stem in items:
                        raise Refused("a B1 label file repeats across judged folders")
                    files[rel] = f
                    items.add(f.stem)
            else:
                for ds in DATASETS:
                    p = d / ("answers_%s.json" % ds)
                    if p.exists():
                        rows = _read(p)
                        if rows.get("schema") != cp.ANSWERS_SCHEMA:
                            raise Refused("an answers file of another schema")
                        answers[ds].extend(rows["items"])
    for ds, rows in answers.items():
        ids = [r["item_id"] for r in rows]
        if len(set(ids)) != len(ids):
            raise Refused("an answer row repeats across judged folders")
    for rel, f in files.items():
        target = out / "b1" / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(f.read_bytes())
    for ds, rows in answers.items():
        _write(out / ("answers_%s.json" % ds), {"schema": cp.ANSWERS_SCHEMA, "items": rows})
    summary = {"schema": SCHEMA, "step": "merge", "b1_folders": len(b1_dirs), "e_folders": len(e_dirs),
               "b1_label_files": len(files), "answers": {d: len(r) for d, r in answers.items()},
               "judge_incomplete_folders": incomplete, "judge_counts": dict(sorted(counts.items())),
               "b1_setup_failure_records": 0}
    _write(out / "merge_counts.json", summary)
    return summary


# ---------------------------------------------------------------------------
# scope


def _prompt_ids(paths, dataset):
    ids = []
    for p in paths:
        value = M["cp"].read_file(p)
        ids.extend(sorted({q["item_id"] for q in value["prompts"] if q["dataset"] == dataset}))
    if len(set(ids)) != len(ids):
        raise Refused("an item is staged twice in one arm")
    return set(ids)


def scope(dataset, items_path, b1_prompts, e_prompts, expect, out_items, out_scope):
    b1_ids, e_ids = _prompt_ids(b1_prompts, dataset), _prompt_ids(e_prompts, dataset)
    if b1_ids != e_ids:
        raise Refused("the B1 and E staged ids differ (%d and %d, %d in common)" % (len(b1_ids), len(e_ids), len(b1_ids & e_ids)))
    if len(b1_ids) != expect:
        raise Refused("%d staged ids, %d declared" % (len(b1_ids), expect))
    table = _read(items_path)
    if table.get("benchmark") not in (None, dataset):
        raise Refused("the items table is of another set")
    kept = [r for r in table["items"] if r["item_id"] in b1_ids]
    if {r["item_id"] for r in kept} != b1_ids or len(kept) != len(b1_ids):
        raise Refused("staged ids the items table does not hold once")
    _write(out_items, dict(table, items=kept))
    _write(out_scope, {"ids": sorted(b1_ids), "drawn": {"scope": len(b1_ids)},
                       "rule": "the staged ids of the causal local arms (D-1262), B1 and E alike"})
    return {"schema": SCHEMA, "step": "scope", "set": dataset, "table_items": len(table["items"]), "scope_items": len(kept)}


# ---------------------------------------------------------------------------
# replies


def quote_pass(config, dataset, fields_text, text):
    """The quote check of causal_quote_gate on the fields the judge reads (causal_probe.read_fields)."""
    gate = M["gate"]
    if text is None:
        return False
    fields, _failure = M["cp"].read_fields(text)
    if fields is None:
        return False
    kind = config["fields"]["kinds"][dataset]
    if kind == "graph_query":
        return bool(gate.passes_cladder(fields, fields_text))
    premise, sep, hypothesis = fields_text.rpartition(config["fields"]["hypothesis_join"])
    if not sep:
        raise Refused("a fields text without the declared hypothesis join")
    return bool(gate.passes_corr2cause(fields, premise, hypothesis))


def replies(pairs, form, out):
    cp, rr = M["cp"], M["replies"]
    result, counts = {}, {"prompts": 0, "replied": 0, "at_allowance": 0, "quote_pass": 0}
    for prompts_path, run_dir in pairs:
        value = cp.read_file(prompts_path)
        run_dir = Path(run_dir)
        measurement = _read(run_dir / cp.MEASUREMENT_FILE)
        if measurement.get("schema") != cp.MEASUREMENT_SCHEMA or \
                measurement.get("prompts_sha256") != hashlib.sha256(Path(prompts_path).read_bytes()).hexdigest():
            raise Refused("a pass folder is not a pass of its prompts file")
        records = {r.get("call_id"): r for r in rr.records(run_dir / "audit" / "model_replies")}
        by_prompt = {r["prompt_id"]: r for r in measurement.get("rows") or []}
        for p in value["prompts"]:
            if p["arm"] != form:
                raise Refused("a prompt of the other form in a %s pass" % form)
            seen = by_prompt.get(p["prompt_id"]) or {}
            record = records.get(seen.get("call_id"))
            reply = (record or {}).get("reply") or {}
            text = reply.get("text") if isinstance(reply, dict) and record is not None and record.get("backend_ok") else None
            if p["item_id"] in result:
                raise Refused("an item is answered in two passes")
            entry = {"dataset": p["dataset"], "replied": text is not None,
                     "at_allowance": seen.get("length_reached_allowance") is True}
            if form == "fields":
                entry["quote_pass"] = quote_pass(value["config"], p["dataset"], value["items"][p["item_id"]]["fields_text"], text)
                counts["quote_pass"] += entry["quote_pass"]
            result[p["item_id"]] = entry
            counts["prompts"] += 1
            counts["replied"] += entry["replied"]
            counts["at_allowance"] += entry["at_allowance"]
    _write(out, {"schema": SCHEMA, "step": "replies", "form": form, "items": result, "counts": counts})
    return {"schema": SCHEMA, "step": "replies", "form": form, "counts": counts}


# ---------------------------------------------------------------------------
# the rows adapter


def class_of(spec, label):
    mp = M["mapping"]
    return {spec.labels[mp.FLAG]: mp.FLAG, spec.labels[mp.CLEAR]: mp.CLEAR}.get(label, mp.ABSTAIN)


def b1_outcome(row, gold, at_allowance, correct):
    mp = M["mapping"]
    if at_allowance:
        return "F"
    if row["basis"] == "b1_label" and row["class"] == mp.UNDECIDED:
        return "A"
    if row["class"] not in (mp.FLAG, mp.CLEAR):
        return "F"
    return "C" if correct(row["label"], gold) else "W"


def e_outcome(row, gold, at_allowance, correct):
    if at_allowance:
        return "F"
    if row["basis"] == "fields_refused":
        return "A"
    if row["basis"] != "fields_computed":
        return "F"
    return "C" if correct(row["label"], gold) else "W"


def source_of(composed_row, s_unreadable, e_by):
    """The arm a QS label came from: E when E was readable and QS holds E's label, else B1 (build_quote_arm takes
    B1's label in every other case), so QS's A and F are that arm's (section 5)."""
    i = composed_row["item_id"]
    return E if i not in s_unreadable and composed_row["label"] == e_by[i]["label"] else B1


def scored_view(adapter, labels, gold):
    """Rule 20: for a set with a class F1, every non-answer becomes the wrong class for its item (the other label
    of its gold), marked RULE20_BASIS; other sets are read as they are (a non-answer already counts wrong)."""
    if not hasattr(adapter, "bootstrap_measure"):
        return labels
    mp, spec = M["mapping"], adapter.SPEC
    names = (spec.labels[mp.FLAG], spec.labels[mp.CLEAR])
    out = json.loads(json.dumps(labels))
    changed = 0
    for r in out["primary"]["labels"]:
        if r["label"] not in names:
            wrong = names[1] if gold[r["item_id"]] == names[0] else names[0]
            r.update(label=wrong, **{"class": class_of(spec, wrong)}, basis=RULE20_BASIS + ":" + r["basis"])
            changed += 1
    out["primary"]["counts"]["rule20_wrong_class"] = changed
    out["primary"]["rule20"] = "a non-answer scored as the wrong class for its item (prereg section 5, rule 20)"
    return out


def rows(dataset, items_path, bundles, b1_labels_path, e_labels_path, b1_replies_path, e_replies_path, out_dir):
    mp, cmp, fr, gate = M["mapping"], M["compare"], M["fr"], M["gate"]
    adapter = M["adapters"][dataset]
    spec, correct = adapter.SPEC, cmp._correct(adapter)
    items = mp.read_items(items_path)
    ids = sorted(i["item_id"] for i in items)
    answers, _docs = M["metrics"].read_gold(bundles)
    gold = {i: answers[i]["gold"] for i in ids}
    b1 = _read(b1_labels_path)["primary"]
    e = _read(e_labels_path)["primary"]
    if b1.get("arm") != "B1" or e.get("arm") != cmp.FIELDS_ARM:
        raise Refused("the labels files are not B1 and FIELDS")
    if b1["counts"].get("setup_failure_documents") or b1["counts"].get("items_setup_failure"):
        raise Refused("B1 labels carry setup failures; rule 20 drops no question")
    b1_by = {r["item_id"]: r for r in b1["labels"]}
    e_by = {r["item_id"]: r for r in e["labels"]}
    if sorted(b1_by) != ids or sorted(e_by) != ids:
        raise Refused("the labels files do not hold exactly the scope's items")
    rb, re_ = _read(b1_replies_path)["items"], _read(e_replies_path)["items"]
    if not set(ids) <= set(rb) or not set(ids) <= set(re_):
        raise Refused("a scope item has no replies entry")
    names = {spec.labels[mp.FLAG], spec.labels[mp.CLEAR]}

    def arm(by):
        return {"rows": [{"item_id": i, "cluster": i, "label": by[i]["label"], "gold": gold[i]} for i in ids], "empty": {}}
    s_arm, b_arm = arm(e_by), arm(b1_by)
    passes = {i: bool(re_[i].get("quote_pass")) for i in ids}
    composed, counts, coverage = gate.compose(s_arm, b_arm, names, passes)
    s_bad = fr.unreadable_reasons(s_arm, names)
    source = {r["item_id"]: source_of(r, s_bad, e_by) for r in composed}
    outcome = {B1: {i: b1_outcome(b1_by[i], gold[i], rb[i]["at_allowance"], correct) for i in ids},
               E: {i: e_outcome(e_by[i], gold[i], re_[i]["at_allowance"], correct) for i in ids}}
    outcome[QS] = {i: outcome[source[i]][i] for i in ids}
    by_item = {i["item_id"]: i for i in items}
    qs_rows = [mp._row(spec, by_item[r["item_id"]], QS, {"class": class_of(spec, r["label"]),
                                                          "basis": "qs_from_" + source[r["item_id"]].lower()})
               for r in composed]
    qs = {"primary": mp._labels(spec, QS, qs_rows, [])}
    qs["primary"]["counts"].update(qs_from_e=sum(1 for s in source.values() if s == E),
                                   qs_from_b1=sum(1 for s in source.values() if s == B1))
    out_dir = Path(out_dir)
    _write(out_dir / "qs_labels.json", qs)
    for name, labels in (("b1", {"primary": b1}), ("e", {"primary": e}), ("qs", qs)):
        _write(out_dir / ("%s_scored.json" % name), scored_view(adapter, labels, gold))
    lines = "".join(json.dumps({"item_id": i, "arm": a, "benchmark": dataset, "outcome": outcome[a][i], "gold": gold[i]},
                               sort_keys=True) + "\n" for a in (B1, E, QS) for i in ids)
    target = out_dir / "budgeted_rows.jsonl"
    if target.exists():
        raise Refused("exists already: " + target.name)
    target.write_text(lines, encoding="utf-8")
    held = sum(1 for i in ids if rb[i]["replied"] and re_[i]["replied"])
    record = {"schema": SCHEMA, "step": "rows", "set": dataset, "items": len(ids), "held_both_replies": held,
              "compose_counts": {k: v for k, v in counts.items()}, "compose_coverage": coverage,
              "qs_sources": {"refusal_fallback": len(s_bad), "disagreement_kept": counts["rule2_kept_shimmer"],
                             "disagreement_taken": counts["rule2_took_b1"],
                             "taken_from_b1": sum(1 for s in source.values() if s == B1)},
              "outcomes": {a: {o: sum(1 for v in outcome[a].values() if v == o) for o in "CWAF"} for a in (B1, E, QS)},
              "quote_pass": sum(passes.values())}
    _write(out_dir / "rows_counts.json", record)
    return record


# ---------------------------------------------------------------------------
# decide


def arm_matches(block, name, a_label):
    """A comparison is the named arm against B1 on the named set."""
    return (block.get("benchmark"), block.get("a_arm"), block.get("b_arm")) == (name, a_label, "B1")


def word_for(planned, held, met):
    """Prereg section 5 and R6: "met" or "not met" only when every planned question has a reply in both arms;
    otherwise "incomplete: n of N" and no word."""
    if held != planned:
        return "incomplete: %d of %d" % (held, planned)
    return "met" if met else "not met"


def decide(blocks, scopes, held, arm, out):
    cmp = M["compare"]
    a_label = QS if arm == QS else cmp.FIELDS_ARM
    planned = {name: cmp.planned_from_sample(_read(p)) for name, p in scopes.items()}
    relabelled = {}
    for name in DATASETS:
        block = _read(blocks[name])
        if not arm_matches(block, name, a_label):
            raise Refused("the %s comparison is not %s against B1" % (name, a_label))
        relabelled[name] = dict(block, a_arm=cmp.FIELDS_ARM)
    result = cmp.decide(relabelled["cladder"], relabelled["corr2cause"], planned)
    result["a_arm"] = arm
    result["role"] = "primary" if arm == QS else "secondary, outside the Holm family"
    for name, p in result["primary"].items():
        p["comparison"] = p["comparison"].replace("the fields arm", ARM_NAMES[arm])
        for old, new in (("fields_correct", "a_correct"), ("fields_higher", "a_higher")):
            if old in p:
                p[new] = p.pop(old)
        n, h = planned[name], held[name]
        p.update(planned=n, held=h, word=word_for(n, h, p["met"]))
        if p["word"].startswith("incomplete"):
            p["met"] = None
    if arm != QS and result.get("secondary"):
        result["secondary"] = {"raw": result["secondary"]["raw"], "holm": None,
                               "note": "E against B1: secondary, outside the Holm family (prereg section 5)"}
    _write(out, result)
    return {"schema": SCHEMA, "step": "decide", "arm": arm,
            "words": {k: v["word"] for k, v in result["primary"].items()}}


# ---------------------------------------------------------------------------
# the builder-safe summary


def is_zero_f1(scores):
    """F1 is 0/0: no gold of the class and no prediction of it (then F1 reads 0, prereg section 5)."""
    return scores["tp"] + scores["fp"] + scores["fn"] == 0


def floors(counts, names, n):
    """Prereg section 5, from the label counts alone: the majority-class floor, and for a class-F1 set the
    "always <other>" floor (F1 0) and the "always <class>" floor (F1 2p/(1+p), p the class share)."""
    p = counts[names[0]] / n
    return {"majority_accuracy": max(counts.values()) / n,
            "always_" + names[1]: {"accuracy": counts[names[1]] / n, "f1": 0.0},
            "always_" + names[0]: {"accuracy": p, "f1": 2 * p / (1 + p)}}


def zero_f1_resamples(adapter, a_labels, b_labels, bundles):
    """Prereg section 5: per arm, the resamples of compare's own bootstrap (same draw, same seed) where the class F1
    was 0/0; the interval is recomputed beside it as a check that the draw is compare's."""
    cmp, mp, metrics = M["compare"], M["mapping"], M["metrics"]
    cls = adapter.SPEC.labels[mp.CLEAR]
    a = {r["item_id"]: (r["label"], g["gold"]) for r, g in cmp._rows(adapter, a_labels, bundles)}
    b = {r["item_id"]: (r["label"], g["gold"]) for r, g in cmp._rows(adapter, b_labels, bundles)}
    joined = [(a[i], b[i]) for i in sorted(set(a) & set(b))]
    zero = {"a": 0, "b": 0}

    def f1(pairs, side):
        s = metrics.class_scores(pairs, cls)
        zero[side] += is_zero_f1(s)
        return s["f1"]

    def diff(sample):
        return f1([x for x, _y in sample], "a") - f1([y for _x, y in sample], "b")
    boot = cmp.bootstrap(joined, diff, adapter.BOOTSTRAP_RESAMPLES, adapter.BOOTSTRAP_SEED)
    return {"a": zero["a"], "b": zero["b"], "low": boot["low"], "high": boot["high"], "resamples": boot["resamples"]}


def set_summary(dataset, folder, bundles, population):
    cmp, mp = M["compare"], M["mapping"]
    adapter = M["adapters"][dataset]
    spec, correct = adapter.SPEC, cmp._correct(adapter)
    folder = Path(folder)
    labels = {a: _read(folder / ("%s_scored.json" % a.lower())) for a in (B1, E, QS)}
    answers, _docs = M["metrics"].read_gold(bundles)
    ids = sorted(r["item_id"] for r in labels[B1]["primary"]["labels"])
    gold = {i: answers[i]["gold"] for i in ids}
    names = [spec.labels[mp.CLEAR], spec.labels[mp.FLAG]]
    n = len(ids)
    counts = {k: sum(1 for g in gold.values() if g == k) for k in names}
    fl = floors(counts, names, n)
    majority = fl["majority_accuracy"]
    out = {"items": n, "gold_counts": counts, "majority_floor_accuracy": majority, "arms": {}}
    f1_set = hasattr(adapter, "bootstrap_measure")
    if f1_set:
        out["floors"] = {k: v for k, v in fl.items() if k != "majority_accuracy"}
    strata_field = getattr(adapter, "STRATA", ())[0]
    strata = {}
    for i in ids:
        strata.setdefault(str(answers[i].get(strata_field)), []).append(i)
    out["strata"] = {s: {"n": len(v), "gold_counts": {k: sum(1 for i in v if gold[i] == k) for k in names}, "accuracy": {}}
                     for s, v in sorted(strata.items())}
    for a in (B1, E, QS):
        lab = {r["item_id"]: r["label"] for r in labels[a]["primary"]["labels"]}
        right = sum(1 for i in ids if correct(lab[i], gold[i]))
        fig = {"accuracy": right / n, "correct": right}
        fig["at_or_below_majority_floor"] = fig["accuracy"] <= majority
        if fig["at_or_below_majority_floor"]:
            fig["words"] = "at or below the majority-class floor"
        if f1_set:
            s = M["metrics"].class_scores([(lab[i], gold[i]) for i in ids], names[0])
            fig.update(f1=s["f1"], precision=s["precision"], recall=s["recall"])
            if population is not None:
                triples = [(lab[i], gold[i], str(answers[i].get(adapter.REWEIGHT_BY))) for i in ids]
                w = cmp.weighted_macro_f1(triples, population["counts"], names)
                fig["reweighted_f1"] = w["per_class_f1"][names[0]]
                weights = w["weights"]
                fig["reweighted_accuracy"] = sum(weights[t[2]] * correct(t[0], t[1]) for t in triples) / n
        out["arms"][a] = fig
        for s, v in strata.items():
            out["strata"][s]["accuracy"][a] = sum(1 for i in v if correct(lab[i], gold[i])) / len(v)
    for a in (B1, E, QS):
        rep = _read(folder / ("report_%s.json" % a.lower()))
        out["arms"][a]["report_reweighted"] = rep.get("reweighted")
        out["arms"][a]["report_overall_reweighted"] = rep.get("overall_reweighted")
    if f1_set:
        for a in (QS, E):
            out["arms"][a]["zero_f1_resamples_against_b1"] = zero_f1_resamples(adapter, labels[a], labels[B1], bundles)
    rc = _read(folder / "rows_counts.json")
    out["held_both_replies"] = rc["held_both_replies"]
    out["qs_sources"] = rc["qs_sources"]
    out["outcomes"] = rc["outcomes"]
    out["quote_pass"] = rc["quote_pass"]
    return out


def summary(sets, bundles, populations, decisions, budgeted, merge_counts, out):
    result = {"schema": SCHEMA, "step": "summary",
              "note": "system arm: causal engine; pipeline not run on these sets; factor record JOINT",
              "sets": {}, "decisions": {}, "budgeted": {}}
    for d in DATASETS:
        pop = _read(populations[d]) if populations.get(d) else None
        if pop is not None:
            pop = pop.get("population", pop)
        result["sets"][d] = set_summary(d, sets[d], bundles[d], pop)
    for arm, path in decisions.items():
        dec = _read(path)
        result["decisions"][arm] = {"role": dec["role"], "primary": dec["primary"], "secondary": dec["secondary"]}
    keep = ("N", "C", "W", "A", "F", "BA", "coverage", "selective_accuracy", "escalation_rate", "strict_accuracy",
            "effective_reliability", "format_failure_rate", "sensitivity")
    for d, path in budgeted.items():
        b = _read(path)
        result["budgeted"][d] = {"seed": b["seed"], "not_sure_forms_version": b["not_sure_forms_version"],
                                 "groups": [dict({k: g[k] for k in keep}, arm=g["arm"], benchmark=g["benchmark"],
                                                 abstain_excess=len(g["abstain_excess"]),
                                                 team={k: g["team"].get(k) for k in ("value", "basis", "bounds")})
                                            for g in b["groups"]]}
    mc = _read(merge_counts)
    result["merge"] = {k: mc[k] for k in ("b1_folders", "e_folders", "b1_label_files", "answers", "judge_incomplete_folders")}
    _write(out, result)
    return {"schema": SCHEMA, "step": "summary", "written": Path(out).name}


# ---------------------------------------------------------------------------
# the command line


def _pairs(values, flag):
    out = []
    for v in values:
        left, sep, right = v.partition("=")
        if not sep:
            raise Refused("%s takes NAME=VALUE" % flag)
        out.append((left, right))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    ap.add_argument("--code", required=True, help="the unpacked code tree the scorers are imported from")
    sub = ap.add_subparsers(dest="command", required=True)
    m = sub.add_parser("merge")
    m.add_argument("--b1-judged", action="append", default=[])
    m.add_argument("--e-judged", action="append", default=[])
    m.add_argument("--out", required=True)
    s = sub.add_parser("scope")
    s.add_argument("--set", required=True, choices=DATASETS)
    s.add_argument("--items", required=True)
    s.add_argument("--b1-prompts", action="append", required=True)
    s.add_argument("--e-prompts", action="append", required=True)
    s.add_argument("--expect", required=True, type=int)
    s.add_argument("--out-items", required=True)
    s.add_argument("--out-scope", required=True)
    r = sub.add_parser("replies")
    r.add_argument("--form", required=True, choices=("b1", "fields"))
    r.add_argument("--pair", action="append", required=True, help="PROMPTS=RUN (one staged item)")
    r.add_argument("--out", required=True)
    w = sub.add_parser("rows")
    w.add_argument("--set", required=True, choices=DATASETS)
    for k in ("items", "bundles", "b1-labels", "e-labels", "b1-replies", "e-replies", "out-dir"):
        w.add_argument("--" + k, required=True)
    d = sub.add_parser("decide")
    d.add_argument("--arm", required=True, choices=(QS, E))
    d.add_argument("--compare", action="append", required=True, help="SET=compare file")
    d.add_argument("--scope", action="append", required=True, help="SET=scope file")
    d.add_argument("--rows-counts", action="append", required=True, help="SET=rows_counts.json")
    d.add_argument("--out", required=True)
    y = sub.add_parser("summary")
    y.add_argument("--set", action="append", required=True, help="SET=rows folder")
    y.add_argument("--bundles", action="append", required=True, help="SET=build folder")
    y.add_argument("--population", action="append", default=[], help="SET=draw sample file")
    y.add_argument("--decision", action="append", required=True, help="ARM=decision file")
    y.add_argument("--budgeted", action="append", required=True, help="SET=budgeted_score output")
    y.add_argument("--merge-counts", required=True)
    y.add_argument("--out", required=True)
    args = ap.parse_args(argv)
    try:
        setup(args.code)
        if args.command == "merge":
            res = merge(args.b1_judged, args.e_judged, args.out)
        elif args.command == "scope":
            res = scope(args.set, args.items, args.b1_prompts, args.e_prompts, args.expect, args.out_items, args.out_scope)
        elif args.command == "replies":
            res = replies(_pairs(args.pair, "--pair"), args.form, args.out)
        elif args.command == "rows":
            res = rows(args.set, args.items, args.bundles, args.b1_labels, args.e_labels, args.b1_replies,
                       args.e_replies, args.out_dir)
            res = {k: res[k] for k in ("step", "set", "items", "held_both_replies", "outcomes", "quote_pass")}
        elif args.command == "decide":
            held = {k: _read(v)["held_both_replies"] for k, v in _pairs(args.rows_counts, "--rows-counts")}
            res = decide(dict(_pairs(args.compare, "--compare")), dict(_pairs(args.scope, "--scope")), held, args.arm, args.out)
        else:
            res = summary(dict(_pairs(args.set, "--set")), dict(_pairs(args.bundles, "--bundles")),
                          dict(_pairs(args.population, "--population")), dict(_pairs(args.decision, "--decision")),
                          dict(_pairs(args.budgeted, "--budgeted")), args.merge_counts, args.out)
    except (Refused, ValueError, KeyError, OSError) as exc:
        print("refused: %s" % exc)
        return 2
    print(json.dumps(res, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
