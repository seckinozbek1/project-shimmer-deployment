#!/usr/bin/env python3
"""The operator's tier 0 answers turned into three private products (G-20261212-1615 B, G-20261212-1710 a): a labelled copy
of the answer key for the test-side documents, training rows for the training-side documents, and his first-pass
agreement with the jury.

    py -3.12 -X utf8 tools/output_quality_operator_build.py --answers A.json --layer L1.json [--layer L2.json ...]
        --replies REPLIES.jsonl --jury J1.json --out-dir FOLDER [--cache DIR ...]

His first pass is never changed. The frozen key (benchmark/baselines/output_quality/planted.json) is read and never
written: its SHA-256 is held before and after. Every entry carries its provenance: "his first pass", or
review.PROVENANCE with its batch. An approved better wording on a training document is a target, tagged review.PROVENANCE (G-20261212-1122, D-1554). An approved item that cannot be applied alone is
left out and listed with its reason, never guessed. No test-side item reaches a training row: ids beginning t or u are
refused, and the build refuses (not asserts) if one reaches a row. The agreement reads his first pass alone (review.first_pass_only), per juror, per
question, with a bootstrap interval over documents. Counts, ids and labels only; no key content is printed.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import output_quality_page as page  # noqa: E402
import output_quality_ogl as ogl  # noqa: E402
import output_quality_review as review  # noqa: E402
import output_quality_set as oqs  # noqa: E402
import output_quality_train as train  # noqa: E402

FIRST = "his first pass"
FROZEN = "frozen key"
SEED = 20261212
DRAWS = 2000
SMALL = "small and indicative"
QUESTIONS = ("place", "reasonable", "makes_sense", "reason_belongs", "reason_logical")
# The mapping of one reply's verdicts to the jury's questions: the one the lead's batch 1 kappa run used
# (output/tier0_train/kappa_batch1); the page never asks "place", so it has no human counterpart.
MIN_PAIRS = {"min_pairs": 1, "reason": "his rows alone, no second source: the minimum of the run's own configuration (train.config()) belongs to "
                                       "the run, not to this file of his first pass and the approved items"}
MAPPING = {
    "place": "no human counterpart (his page never rates place)",
    "reasonable": "yes iff none of his change verdicts on the reply is bad (good, better, either count as sensible)",
    "makes_sense": "yes iff every change verdict is good or either (better means his own wording beat the model's)",
    "reason_belongs": "yes iff none of his reason ratings is wrong (right and partly count as belonging)",
    "reason_logical": "the same reason rating as reason_belongs (weak: he rated one thing, not belonging and logic apart)",
    "reason_belongs_strict": "sensitivity: yes iff every reason rating is right"}


def need(ok, why):
    """A refusal of this build (a ValueError, as the review layers' own); never an assert."""
    if not ok:
        raise review.Refused("operator build refused: " + why)


def outside_benchmark(path):
    """The folder the products are written to is never inside the repository's benchmark/ (the frozen key's home)."""
    inside = False
    try:
        Path(path).resolve().relative_to((oqs.ROOT / "benchmark").resolve())
        inside = True
    except ValueError:
        pass
    need(not inside, "%s is inside benchmark/: nothing of this build is written there" % path)


def no_test_side_applied(applied, train_ids):
    """No test-side approved item among the training documents' items."""
    need(set(applied) <= train_ids and not any(i.startswith(review.HELD_OUT_IDS) for i in applied),
         "a test-side item among the training items")


def no_test_side_rows(rows, applied, train_ids, test_ids):
    """Every training row is of a training document, and each approved item in it is one the layers applied on that same
    document (the items carry their key, the row its document id)."""
    for r in rows:
        need(r["id"] in train_ids and r["id"] not in test_ids and not r["id"].startswith(review.HELD_OUT_IDS),
             "a training row of a test-side or unknown document: %s" % r["id"])
        keys = {x.get("key") for x in applied.get(r["id"], [])}
        need(all(x.get("key") in keys for x in r.get("approved", [])),
             "%s: an approved item in the row that no layer applied on that document" % r["id"])


def sha_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def jsonl(path):
    return [json.loads(x) for x in Path(path).read_text(encoding="utf-8").splitlines() if x.strip()]


# ---- the layers, item by item ---------------------------------------------------------------------------------------

def usable_layers(answers, layers, shown, cache):
    """(layers with only the items that apply, [the items left out with the refusal]). Each item is tried alone through
    the real code (review.merge, and train.approved_answers for a missed error on a training document)."""
    items = {c["id"]: c for c in shown["items"]}
    kept, out = [], []
    for layer in layers:
        keep = []
        for x in layer["items"]:
            trial = dict(layer, items=[x])
            try:
                review.merge(answers, [trial], items)
                if x["kind"] == "missed" and items[x["id"]]["side"] == "training":
                    train.approved_answers(answers, [trial], shown, cache)
            except (review.Refused, train.train_ask.Refused, ogl.Refused) as exc:
                out.append({"layer": layer["layer"], "id": x["id"], "kind": x["kind"], "side": items.get(x["id"], {}).get("side"),
                            "why": str(exc)[:300]})
                continue
            keep.append(x)
        kept.append(dict(layer, items=keep))
    return kept, out


# ---- (1) the key copy ----------------------------------------------------------------------------------------------------

def key_copy(record, frozen, docs):
    """The frozen key copied and extended: per test document its planted faults (frozen), every right wording and every
    harmless change merged in with its provenance, the errors he found, the errors an approved item names, and his ratings
    with what a layer changed. `record`: page.read_answers with the layers (its `approved` block)."""
    approved = record["approved"]
    merged_key, _tol, merged = oqs.with_operator(frozen, docs, approved["key_additions_test_only"])
    out = {}
    first_ratings = record["ratings_test_only"]
    for d in docs:
        i = d["id"]
        entry = {"planted": [dict(f, provenance=FROZEN) for f in frozen.get(i, [])],
                 "right_wordings": [], "harmless_changes": [], "errors_found_by_him": [], "errors_named_by_approved_items": [],
                 "ratings": [], "withdrawn": []}
        for m in merged["merged"]:
            if m["id"] != i:
                continue
            prov = review.PROVENANCE if m.get("label") else FIRST
            extra = {"batches": m["batches"]} if m.get("batches") else {}
            if "sentence" in m:
                entry["right_wordings"].append(dict({"find": m["find"], "sentence": m["sentence"], "from": m["from"], "provenance": prov}, **extra))
            else:
                entry["harmless_changes"].append(dict({"harmless": m["harmless"], "from": m["from"], "provenance": prov}, **extra))
        add = approved["key_additions_test_only"].get(i, {})
        for f in add.get("found", []):
            entry["errors_found_by_him"].append(dict(f, provenance=review.PROVENANCE if f.get("label") else FIRST,
                                                     **({"batches": f["batches"]} if f.get("batches") else {})))
        for e in approved["errors_test_only"].get(i, []):
            entry["errors_named_by_approved_items"].append(dict(e, provenance=review.PROVENANCE))
        mine = {x.get("key"): x for x in approved["items_test_only"].get(i, []) if x.get("key")}
        for n, v in sorted((first_ratings.get(i, {}).get("changes") or {}).items(), key=lambda t: int(t[0])):
            was = "%s/%s" % (v.get("verdict"), v.get("reason")) if v.get("verdict") else None
            if was is None:
                continue
            row = {"change": int(n), "first_pass": was, "provenance": FIRST}
            x = mine.get("c" + n)
            if x:
                row.update(approved_verdict=x.get("now", was.split("/")[0]), approved_reason=x.get("reason_now"),
                           approved_provenance=review.PROVENANCE, batch=x["batch"])
            entry["ratings"].append(row)
        for g in approved["withdrawn_from_the_key"]:
            if g["id"] == i:
                entry["withdrawn"].append({k: v for k, v in g.items() if k != "id"})
        out[i] = entry
    counts = {"documents": len(out),
              "planted_frozen": sum(len(e["planted"]) for e in out.values()),
              "right_wordings": {FIRST: sum(r["provenance"] == FIRST for e in out.values() for r in e["right_wordings"]),
                                 review.PROVENANCE: sum(r["provenance"] != FIRST for e in out.values() for r in e["right_wordings"])},
              "harmless_changes": {FIRST: sum(r["provenance"] == FIRST for e in out.values() for r in e["harmless_changes"]),
                                   review.PROVENANCE: sum(r["provenance"] != FIRST for e in out.values() for r in e["harmless_changes"])},
              "errors_found_by_him": sum(len(e["errors_found_by_him"]) for e in out.values()),
              "errors_named_by_approved_items": sum(len(e["errors_named_by_approved_items"]) for e in out.values()),
              "ratings_first_pass": sum(len(e["ratings"]) for e in out.values()),
              "ratings_changed_by_approval": sum("approved_verdict" in r for e in out.values() for r in e["ratings"]),
              "disputes": len(merged["disputes"]), "withdrawn_from_the_key": len(approved["withdrawn_from_the_key"])}
    return out, merged["disputes"], counts


# ---- (3) the agreement ---------------------------------------------------------------------------------------------------

def human_rows(test_answers):
    """{document id: {question: 0 | 1}} from his first pass: per reply, over the changes he rated (a skipped screen counts
    for nothing); a reply with no rated change has no row."""
    out = {}
    for i, a in sorted(test_answers.items()):
        rated = [v for v in (a.get("changes") or {}).values() if v.get("verdict")]
        if not rated:
            continue
        reasons = [v["reason"] for v in rated if v.get("reason")]
        row = {"reasonable": int(all(v["verdict"] != "bad" for v in rated)),
               "makes_sense": int(all(v["verdict"] in ("good", "either") for v in rated))}
        if reasons:
            row.update(reason_belongs=int(all(r != "wrong" for r in reasons)), reason_logical=int(all(r != "wrong" for r in reasons)),
                       reason_belongs_strict=int(all(r == "right" for r in reasons)))
        out[i] = row
    return out


def kappa(pairs):
    n = len(pairs)
    if not n:
        return None
    a, b = sum(x for x, _ in pairs) / n, sum(y for _, y in pairs) / n
    chance = a * b + (1 - a) * (1 - b)
    return None if chance == 1 else (sum(x == y for x, y in pairs) / n - chance) / (1 - chance)


def agreement(human, jury, excluded, juror):
    """{question: n, agree, kappa, interval} over the documents both rated and the jury actually judged (an unreadable
    reply or one that changed nothing was never judged: the jury report fills those rows by rule, so they are left out)."""
    out = {}
    for q in (*QUESTIONS, "reason_belongs_strict"):
        if q == "place":
            out[q] = {"n": 0, "note": MAPPING["place"]}
            continue
        ids = sorted(i for i, r in human.items() if q in r and i in jury and i not in excluded)
        pairs = [(int(jury[i].get(q if q != "reason_belongs_strict" else "reason_belongs")), human[i][q]) for i in ids]
        k = kappa(pairs)
        rng, draws, undefined = random.Random("%s:%s:%s" % (SEED, juror, q)), [], 0
        for _ in range(DRAWS):
            sample = [pairs[rng.randrange(len(pairs))] for _ in pairs] if pairs else []
            v = kappa(sample)
            if v is None:
                undefined += 1
            else:
                draws.append(v)
        draws.sort()
        lo, hi = (draws[int(0.025 * len(draws))], draws[min(len(draws) - 1, int(0.975 * len(draws)))]) if len(draws) >= 50 else (None, None)
        out[q] = {"n": len(pairs), "agree": sum(x == y for x, y in pairs), "jury_yes": sum(x for x, _ in pairs),
                  "human_yes": sum(y for _, y in pairs), "kappa": k, "interval_95": [lo, hi] if lo is not None else None,
                  "bootstrap_draws_undefined": undefined, "documents": ids,
                  "read": SMALL + (", under 20 documents" if len(pairs) < 20 else "")}
    return out


def unfinished(answers, items, i):
    """Why a training document he answered could not be built: the screens that stayed open."""
    a = (answers.get("training_only") or {}).get(i) or {}
    open_ = ["change %s has no verdict" % n for n in range(len(items[i]["changes"]))
             if not ((a.get("changes") or {}).get(str(n)) or {}).get("verdict")]
    if a.get("missed") not in ("no", "yes"):
        s = a.get(page.MISSED_SKIP)
        open_.append("the missed question is %s" % ("skipped (%s)" % s.get("reason") if s else "unanswered"))
    return open_


# ---- the whole build -------------------------------------------------------------------------------------------------------

def build(answers, layers, rows, jury_report, cache):
    """The three products in one dict (the caller writes them)."""
    texts = {r["id"]: r["text"] for r in rows if r.get("text")}
    shown = page.page_value(texts, salvage=page.salvage_map(texts))
    items = {c["id"]: c for c in shown["items"]}
    planted_path = oqs.HOME / "planted.json"
    frozen_before = sha_file(planted_path)
    layers, left_out = usable_layers(answers, layers, shown, cache)

    # (1) the key copy, test documents
    record = page.read_answers(answers, texts, shown, layers)
    docs = oqs.documents("test")
    need(all(d["id"].startswith("t") and items[d["id"]]["side"] == "test" for d in docs), "a test document of the wrong side")
    frozen = oqs.key(docs)
    key, disputes, key_counts = key_copy(record, frozen, docs)
    need(sha_file(planted_path) == frozen_before, "the frozen key changed")

    # (2) training rows, training documents only
    train_ids = {d["id"] for d in oqs.documents("training")}
    test_ids = {d["id"] for d in oqs.documents("test")}
    merged, applied = train.approved_answers(answers, layers, shown, cache)
    no_test_side_applied(applied, train_ids)
    cfg = dict(train.config(), min_pairs=MIN_PAIRS["min_pairs"])       # written into summary.json with its reason
    value, left = train.build(answers, rows, "operator", cfg=cfg, layers=layers, cache=cache)
    no_test_side_rows(value["rows"], applied, train_ids, test_ids)
    # G-20261212-1122, D-1554: an approved better wording on a training document is a target, tagged review.PROVENANCE, but
    # only where its document made a row. Each standing item (the last on its key, train.last_per_key) says whether it did.
    in_rows = {r["id"] for r in value["rows"]}
    no_row = {x["id"]: "; ".join([x["why"], *unfinished(answers, items, x["id"])]) for x in left}
    claude_text = [{"id": i, "layer": x["layer"], "batch": x["batch"], "kind": x["kind"], "key": x["key"], "at": x["at"],
                    "provenance": review.PROVENANCE,
                    "row_status": "in a row" if i in in_rows else "left out: " + no_row.get(i, "no row")}
                   for i, xs in sorted(applied.items()) for x in train.last_per_key(xs).values() if x["kind"] == "verdict" and x.get("now") == "better"]
    every = review.merge(answers, layers, items)[1]
    noops = [{"id": i, "layer": x["layer"], "kind": x["kind"], "noop": x["noop"]} for i, xs in sorted(every.items()) for x in xs if x.get("noop")]
    needs_field = [{"id": i, "layer": x["layer"], "kind": x["kind"], "needs_explicit_field": x["needs_explicit_field"]}
                   for i, xs in sorted(every.items()) for x in xs if x.get("needs_explicit_field")]
    by_prov = {}
    for r in value["rows"]:
        by_prov[r["provenance"]] = by_prov.get(r["provenance"], 0) + 1
    item_counts = {}
    for r in value["rows"]:
        for x in r.get("items", []):
            item_counts[x["provenance"]] = item_counts.get(x["provenance"], 0) + 1
    test_side_items = {i: len(xs) for i, xs in record["approved"]["items_test_only"].items()}

    # (3) the agreement, his first pass alone
    first = review.first_pass_only(copy.deepcopy(answers))
    human = human_rows(first["test_only"])
    excluded = set(jury_report["unreadable"]) | set(jury_report["unchanged"])
    agree = {j: agreement(human, jury_report["juror_rows"][j], excluded, j) for j in jury_report["jurors"]}

    return {"key": key, "key_disputes": disputes, "key_counts": key_counts, "training": value, "training_left_out": left,
            "left_out_items": left_out, "agreement": agree,
            "approved_claude_text_targets": claude_text, "noop_items": noops, "needs_explicit_field": needs_field,
            "training_counts": {"rows": len(value["rows"]), "rows_by_provenance": by_prov,
                                "approved_wording_targets_in_rows": sum(x["row_status"] == "in a row" for x in claude_text),
                                "approved_wording_targets_left_out": sum(x["row_status"] != "in a row" for x in claude_text), "items_by_provenance": item_counts,
                                "training_documents_in_set": len(train_ids), "documents_answered": len(answers.get("training_only") or {}),
                                "documents_left_out": [{"id": x["id"], "why": x["why"], "unfinished": unfinished(answers, items, x["id"])} for x in left],
                                "approved_items_on_training_documents": {i: len(xs) for i, xs in sorted(applied.items())}},
            "test_side_approved_items": test_side_items, "frozen_key_sha256": frozen_before,
            "human_documents": sorted(human), "jury_excluded_documents": sorted(excluded),
            "layers": [{"layer": l["layer"], "batch": l["batch"], "sha256": l["sha256"], "items_read": len(l["items"])} for l in layers],
            "set": answers.get("set")}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--answers", type=Path, required=True)
    p.add_argument("--layer", type=Path, action="append", required=True)
    p.add_argument("--replies", type=Path, required=True)
    p.add_argument("--jury", type=Path, required=True, help="the jury report of the BEFORE replies (output_quality_jury.py score)")
    p.add_argument("--out-dir", type=Path, required=True)
    p.add_argument("--cache", type=Path)
    p.add_argument("--replace", action="store_true", help="write over this tool's own earlier output files in --out-dir")
    a = p.parse_args(argv)
    try:
        outside_benchmark(a.out_dir)
        answers = review.load_answers(a.answers)
        layers = [review.load_layer(x) for x in a.layer]
        got = build(answers, layers, jsonl(a.replies), json.loads(a.jury.read_text(encoding="utf-8")), a.cache)
    except (ValueError, train.train_ask.Refused, ogl.Refused) as exc:
        print("refused: %s" % exc)
        return 2
    a.out_dir.mkdir(parents=True, exist_ok=True)

    def write(name, value):
        path = a.out_dir / name
        if path.exists() and not a.replace:
            print("refused: %s exists (--replace writes over this tool's own files)" % path)
            raise SystemExit(2)
        path.write_text(json.dumps(value, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    write("answer_key_copy.json", {"schema": "output-quality-key-copy-v1", "set": got["set"], "frozen_key_sha256": got["frozen_key_sha256"],
                                   "provenance_labels": [FROZEN, FIRST, review.PROVENANCE], "layers": got["layers"],
                                   "counts": got["key_counts"], "disputes": got["key_disputes"], "documents": got["key"]})
    write("training_rows.json", got["training"])
    write("agreement.json", {"mapping": MAPPING, "unit": "one reply; his ratings per change aggregated per reply, first pass only",
                             "jury_report": str(a.jury.name), "bootstrap": {"draws": DRAWS, "seed": SEED, "over": "documents"},
                             "results": got["agreement"], "excluded_documents": got["jury_excluded_documents"]})
    write("build_detail.json", {k: got[k] for k in ("training_counts", "left_out_items", "training_left_out", "approved_claude_text_targets", "noop_items", "needs_explicit_field", "test_side_approved_items",
                                                    "key_counts", "layers", "set")})
    write("summary.json", {"set": got["set"], "frozen_key_sha256": got["frozen_key_sha256"], "key_counts": got["key_counts"],
                           "training_counts": {k: v for k, v in got["training_counts"].items() if k != "documents_left_out"},
                           "documents_left_out": len(got["training_counts"]["documents_left_out"]),
                           "min_pairs_override": dict(MIN_PAIRS, run_minimum=train.config()["min_pairs"]),
                           "approved_claude_text_targets": got["approved_claude_text_targets"], "noop_items": got["noop_items"],
                           "needs_explicit_field": got["needs_explicit_field"], "left_out_items": got["left_out_items"]})
    print(json.dumps({"key": got["key_counts"], "training": got["training_counts"], "left_out_items": len(got["left_out_items"])}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
