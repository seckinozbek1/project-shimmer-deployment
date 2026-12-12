#!/usr/bin/env python3
"""The review layers on the operator's answers (D-1488): corrections a Claude reviewer suggested on his first pass and he
approved item by item, each batch stored apart from his answers (page db collection tier0, doc review-claude-batchN).

    py -3.12 -X utf8 tools/output_quality_review.py errors --page-replies BEFORE.jsonl --answers ANSWERS.json
        --approved-layer LAYER.json [...] --replies R.jsonl --out REPORT.json

His first pass (tier0/answers) is never changed. A layer is merged on top of it only where a tool is asked to
(--approved-layer FILE, repeatable), and every item it changes is labelled LABEL. Human-versus-jury agreement reads his
first pass alone (first_pass_only). Training rows from approved items carry PROVENANCE with their batch and time
(output_quality_train.py); test-side items only extend a labelled copy of the key (output_quality_page.py, `approved`).

The layer, as the page db exports it (schema claude-review-approved-v1; the object itself, or the db document holding it
as text in `json`, possibly inside {"id", "data"}):

    {"schema": "claude-review-approved-v1", "batch": 1, "set": "<the page's set id>",
     "provenance": "<who suggested, who approved, and when: one date and time in it>",
     "approved": [<items>], "uncertain_not_approved": [{"id", "issue"}], "_export": {"source", "at", ...}}

The items, by `kind`: "missed" (an error he missed: `sentence`, the document's sentence as it stands, `issue`, `kinds`,
`target_note`; it carries no wording), "verdict" (his verdict on change `change` becomes `approved`; `first_pass`,
"verdict/reason", must be what he gave), "found_withdrawn" (his fix of sentence `sentence_index` taken away whole),
"note" (changes nothing); a verdict "no_change" is a recorded no-op, a verdict "better" must carry its `text`. `uncertain_not_approved` is kept as notes, never applied. Field order is free; a field, kind
or value outside this is refused on the record, never guessed.

`errors` (D-1501): a replies file scored on his errors on training-side documents alone, his first pass with the
approved layers on it (ids beginning t or u never read): small and indicative.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import re
import sys
from pathlib import Path

CONFIG = Path(__file__).resolve().parents[1] / "config" / "tier0_review.json"
_DECLARED = json.loads(CONFIG.read_text(encoding="utf-8"))      # the operator's own tags (D-1488), never typed in here
LABEL = _DECLARED["label"]
PROVENANCE = _DECLARED["approved_provenance"]
SMALL = "small and indicative"
SCHEMA = "claude-review-approved-v1"
NAME = re.compile(r"(?:^|/)review-claude-batch([1-9][0-9]*)(?:\s|$)")
WRAPPER = {"id", "doc_id", "path", "collection", "data", "json", "created_at", "updated_at", "version"}
TOP = {"schema", "batch", "set", "provenance", "approved", "uncertain_not_approved", "_export", "amendments_to_earlier_batches"}
EXPORT = {"source", "at", "training_use", "note", "exported_by"}
VERDICTS = ("good", "better", "either", "bad")
REASONS = ("right", "partly", "wrong")
KINDS = ("grammar", "meaning", "consistency", "spelling", "style")
# Per kind: the fields it must carry, and those it may.
FIELDS = {"missed": ({"id", "kind", "issue", "sentence"}, {"kinds", "target_note"}),
          "verdict": ({"id", "kind", "change", "approved", "first_pass"}, {"why", "reason_approved", "text"}),
          "found_withdrawn": ({"id", "kind", "sentence_index"}, {"why"}),
          "note": ({"id", "kind"}, {"why", "sentence_index", "change"}),
          # The kinds the batch 2 to 4 exports added (D-1488 layers as the page db holds them):
          "reason_fix": ({"id", "kind", "change", "reason_approved"}, {"why"}),
          "found_kept": ({"id", "kind", "sentence_index"}, {"why"}),
          "note_fix": ({"id", "kind"}, {"why"}),
          "verdict_salvaged": ({"id", "kind", "approved"}, {"why", "reason_approved"}),
          "skipped_resolved": ({"id", "kind", "issue"}, {"his_comment_agreed", "why"})}
CHANGE_LEVEL = ("verdict", "reason_fix")      # both name one change of one document: one place, whatever the kind
NOTE_LIKE = ("note", "note_fix", "found_kept", "verdict_salvaged")      # change nothing in his answers
UNCERTAIN = ({"id", "issue"}, {"why"})
WHEN = re.compile(r"([0-9]{4}-[0-9]{2}-[0-9]{2})[ T]([0-9]{2}:[0-9]{2})(?::[0-9]{2})?\s*([+-][0-9]{2}:?[0-9]{2}|Z)?")
HELD_OUT_IDS = ("t", "u", "h")


class Refused(ValueError):
    pass


def need(ok, why):
    if not ok:
        raise Refused("review layer refused: " + why)


def unwrap(value, name=None):
    """(the object, the db document's name or None) from an export: the object itself, or the db document that holds it
    as text in `json`, possibly inside {"id", "data"}. Any other wrapper is not one and is left to the reader."""
    for _ in range(3):
        if not isinstance(value, dict) or not ({"json", "data"} & set(value)) or set(value) - WRAPPER:
            return value, name
        need(len({"json", "data"} & set(value)) == 1, "a db document with both json and data")
        for k in ("id", "doc_id", "path"):
            if isinstance(value.get(k), str):
                name = value[k]
        if "json" in value:
            need(isinstance(value["json"], str), "the db document's json field is not text")
            try:
                value = json.loads(value["json"])
            except ValueError as exc:
                raise Refused("review layer refused: the db document's json field does not read (%s)" % exc) from None
        else:
            value = value["data"]
    need(False, "wrapped more than three deep")


def is_index(v):
    return isinstance(v, int) and not isinstance(v, bool) and v >= 0


def text(v):
    return isinstance(v, str) and bool(v.strip())


def approval_time(provenance):
    """The one date and time the provenance gives for his approval."""
    got = {m.group(0) for m in WHEN.finditer(provenance)}
    need(len(got) == 1, "the provenance gives %s approval time, not one" % ("no" if not got else "more than one"))
    return got.pop()


def one_item(x, batch, at):
    need(isinstance(x, dict) and x.get("kind") in FIELDS, "an item of no known kind: %s" % (x.get("kind") if isinstance(x, dict) else x))
    must, may = FIELDS[x["kind"]]
    if x["kind"] == "verdict" and x.get("approved") != "better":
        may = may - {"text"}        # his words only where the verdict is better
    need(must <= set(x), "%s item: missing %s" % (x["kind"], ", ".join(sorted(must - set(x)))))
    need(not set(x) - must - may, "%s item: fields it does not have: %s" % (x["kind"], ", ".join(sorted(set(x) - must - may))))
    need(text(x["id"]) and x["id"].strip() == x["id"], "an item with no document id")
    where = "%s %s" % (x["id"], x["kind"])
    for k in ("issue", "sentence", "target_note", "why", "text"):
        need(k not in x or text(x[k]), "%s: %s is not text" % (where, k))
    for k in ("change", "sentence_index"):
        need(k not in x or is_index(x[k]), "%s: %s is not a place" % (where, k))
    if "kinds" in x:
        need(isinstance(x["kinds"], list) and not set(x["kinds"]) - set(KINDS), "%s: kinds the page does not give" % where)
    need("reason_approved" not in x or x["reason_approved"] in REASONS, "%s: a reason rating the page does not give" % where)
    if x["kind"] == "verdict_salvaged":
        need(x["approved"] in VERDICTS and x["approved"] != "better", "%s: an approved verdict the page does not give" % where)
    if x["kind"] == "verdict":
        need(x["approved"] in VERDICTS + ("no_change",), "%s: an approved verdict the page does not give" % where)
        was = x["first_pass"].split("/") if isinstance(x["first_pass"], str) else []
        need(len(was) in (1, 2) and (was[0] in VERDICTS and (len(was) == 1 or was[1] in REASONS) or was[0] == "skipped" and len(was) == 2),
             "%s: first_pass is not verdict/reason (or skipped/reason)" % where)
    return dict(copy.deepcopy(x), batch=batch, at=at)


def read_layer(value, sha256=None, name=None):
    """One layer, checked and in one form: {layer, batch, set, at, provenance, sha256, items, notes, export}."""
    value, name = unwrap(value, name)
    need(isinstance(value, dict) and value.get("schema") == SCHEMA, "not a review layer (schema %s)" % SCHEMA)
    need(not set(value) - TOP, "fields a review layer does not have: %s" % ", ".join(sorted(set(value) - TOP)))
    need({"batch", "set", "provenance", "approved"} <= set(value), "a layer without its batch, set, provenance or items")
    batch = value["batch"]
    need(is_index(batch) and batch > 0, "a batch that is not a whole number")
    need(text(value["set"]) and text(value["provenance"]), "a set or provenance that is not text")
    export = value.get("_export", {})
    need(isinstance(export, dict) and not set(export) - EXPORT and all(isinstance(v, str) for v in export.values()),
         "an _export block of fields it does not have")
    for said in (export.get("source"), name):
        if said is not None:
            m = NAME.search(said)
            need(m is not None and int(m.group(1)) == batch, "%s is not review-claude-batch%d (his first pass is never a layer)" % (said, batch))
    at = approval_time(value["provenance"])
    need(isinstance(value["approved"], list) and isinstance(value.get("uncertain_not_approved", []), list), "items that are not lists")
    items = [one_item(x, batch, at) for x in value["approved"]]
    amends = [dict(one_item(x, batch, at), amends=True) for x in value.get("amendments_to_earlier_batches", [])]
    need(isinstance(value.get("amendments_to_earlier_batches", []), list), "amendments that are not a list")

    def places(xs):
        return [(x["id"], "change" if x["kind"] in CHANGE_LEVEL else x["kind"],
                 x.get("change", x.get("sentence_index", x.get("sentence", x.get("issue")))))
                for x in xs if x["kind"] not in NOTE_LIKE]
    for xs in (items, amends):
        need(len(set(places(xs))) == len(places(xs)), "one place twice in one layer")
    need(not set(places(items)) & set(places(amends)),
         "an amendment to an earlier batch and the batch's own item name the same place (which one stands is not guessed)")
    items = amends + items          # the amendments to earlier batches are applied first, then the batch's own items
    notes = []
    for x in value.get("uncertain_not_approved", []):
        need(isinstance(x, dict) and UNCERTAIN[0] <= set(x) and not set(x) - UNCERTAIN[0] - UNCERTAIN[1]
             and text(x["id"]) and text(x["issue"]), "an uncertain item not in its form")
        notes.append(dict(x, batch=batch, approved=False))
    return {"layer": "review-claude-batch%d" % batch, "batch": batch, "set": value["set"], "at": at,
            "provenance": value["provenance"], "sha256": sha256, "items": items, "notes": notes, "export": export}


def load_layer(path):
    data = Path(path).read_bytes()
    try:
        value = json.loads(data.decode("utf-8-sig"))
    except ValueError as exc:
        raise Refused("review layer refused: %s does not read as JSON (%s)" % (path, exc)) from None
    return read_layer(value, hashlib.sha256(data).hexdigest())


def load_answers(path):
    """His answers file: the page's answers, or the db document that holds them (tier0/answers); never a layer."""
    value, name = unwrap(json.loads(Path(path).read_text(encoding="utf-8-sig")))
    source = (value.get("_export") or {}).get("source", "") if isinstance(value, dict) else ""
    need(not any(NAME.search(s or "") for s in (name, source)) and not (isinstance(value, dict) and value.get("schema") == SCHEMA),
         "a review layer given as his answers")
    return value


def sentence_of(it, sentence):
    """The index of the document's one sentence that reads as `sentence` (white space aside); else the one sentence that
    holds it whole (an approved item may quote a part of a sentence, never the words of two)."""
    want = " ".join(sentence.split())
    hits = [n for n, s in enumerate(it["sentences"]) if " ".join(s.split()) == want]
    if not hits:       # a part: one entry per place it stands, so a part standing in two sentences or twice in one is ambiguous
        hits = [n for n, s in enumerate(it["sentences"]) for _ in range(" ".join(s.split()).count(want))]
    need(len(hits) == 1, "%s: the sentence stands %d times in the document, not once" % (it["id"], len(hits)))
    return hits[0]


def merge(answers, layers, items):
    """(his answers with the layers on top, {doc id: [applied item, ...]}). `items`: the page's own items by id; an item
    goes to the side of its document, never another. His answers are not changed. A missed error carries no wording: it
    is recorded (key f<n>, its span) and written into his answer only by the training build, with its source sentence."""
    need(isinstance(answers, dict) and isinstance(answers.get("test_only", {}), dict) and isinstance(answers.get("training_only", {}), dict),
         "his answers are not the page's")
    out = copy.deepcopy(answers)
    applied = {}
    batches = [l["batch"] for l in layers]
    need(len(set(batches)) == len(batches), "two layers of one batch")
    for layer in sorted(layers, key=lambda l: l["batch"]):
        need(layer["set"] == answers.get("set"), "%s was made on another page's answers" % layer["layer"])
        for x in layer["items"]:
            doc = x["id"]
            need(doc in items, "%s: no document of the page" % doc)
            it = items[doc]
            side = out.setdefault(it["side"] + "_only", {})
            answer = side.get(doc)
            done = {"layer": layer["layer"], "batch": layer["batch"], "at": x["at"], "kind": x["kind"], "label": LABEL,
                    **{k: x[k] for k in ("issue", "kinds", "target_note", "why") if k in x}}
            if x["kind"] == "verdict":
                n = str(x["change"])
                was_box = (((answers.get(it["side"] + "_only") or {}).get(doc) or {}).get("changes") or {}).get(n)
                box = ((answer or {}).get("changes") or {}).get(n)
                need(x["change"] < len(it["changes"]) and isinstance(box, dict) and isinstance(was_box, dict),
                     "%s: change %s holds no verdict of his" % (doc, n))
                gave = (was_box.get("verdict") or "") + ("/" + was_box["reason"] if was_box.get("reason") else "")
                if not was_box.get("verdict") and isinstance(was_box.get("skipped"), dict):      # a screen he skipped
                    why_skipped = was_box["skipped"].get("reason")
                    need(text(why_skipped), "%s: change %s: his skipped screen carries no reason" % (doc, n))
                    gave = "skipped/" + why_skipped
                need(x["first_pass"] == gave, "%s: change %s: first_pass %s is not what he gave (%s)" % (doc, n, x["first_pass"], gave))
                need(x["approved"] != "better" or "text" in x, "%s: change %s: a better verdict with no wording" % (doc, n))
                if x["approved"] == "no_change":
                    # The model changed nothing here (its proposed text is the original): a no-op kind, recorded as such
                    # (noop), counted and listed by the build, never applied as a keyless note. His rating stands.
                    done.update(key=None, was=gave, now="no_change", noop="no_change")
                    applied.setdefault(doc, []).append(done)
                    continue
                new = {k: v for k, v in box.items() if k not in ("text", "also", "skipped")}
                new["verdict"] = x["approved"]
                if "reason_approved" in x:
                    new["reason"] = x["reason_approved"]
                if x["approved"] == "better":
                    new["text"] = x["text"]
                answer["changes"][n] = new
                done.update(key="c" + n, was=gave, now=x["approved"], **({"reason_now": x["reason_approved"]} if "reason_approved" in x else {}))
            elif x["kind"] == "reason_fix":
                n = str(x["change"])
                box = ((answer or {}).get("changes") or {}).get(n)
                need(x["change"] < len(it["changes"]) and isinstance(box, dict), "%s: change %s holds no rating of his" % (doc, n))
                done.update(key="c" + n, was=box.get("reason"), reason_now=x["reason_approved"])
                answer["changes"][n] = dict(box, reason=x["reason_approved"])
            elif x["kind"] == "skipped_resolved":
                # The item's text is read by no keyword (WORDS-A): the layer has no declared field that says "no missed
                # error", so his skipped screen is never answered from it. Kept as a note and listed as needing one.
                done.update(key=None, needs_explicit_field="missed_none",
                            resolved_missed="not changed: the layer item has no declared field that says no error was missed")
            elif x["kind"] == "found_withdrawn":
                n = str(x["sentence_index"])
                box = ((answer or {}).get("found") or {}).get(n)
                need(isinstance(box, dict), "%s: sentence %s holds no fix of his to withdraw" % (doc, n))
                answer["found"][n] = None
                done.update(key="f" + n, withdrawn=box.get("text"))
            elif x["kind"] == "missed":
                n = sentence_of(it, x["sentence"])
                done.update(key="f%d" % n, sentence_index=n, span=list(it["spans"][n]), sentence=x["sentence"])
            else:
                done.update(key=None, **{k: x[k] for k in ("sentence_index", "change") if k in x})
            applied.setdefault(doc, []).append(done)
    return out, applied


def labelled_additions(first, merged, applied):
    """The key additions of the merged answers, each one his first pass does not hold labelled LABEL with the batches
    on its document; and what his first pass held that the merged answers drop (withdrawn)."""
    out, gone = {}, []
    for i, adds in merged.items():
        was = first.get(i, {})
        batches = sorted({a["batch"] for a in applied.get(i, [])})
        new = {}
        for part in ("accept", "tolerated", "found"):
            new[part] = [dict(a, label=LABEL, batches=batches) if a not in was.get(part, []) else a for a in adds.get(part, [])]
            gone += [dict(a, id=i, part=part, label=LABEL, batches=batches) for a in was.get(part, []) if a not in adds.get(part, [])]
        out[i] = dict(adds, **new)
    for i, adds in first.items():
        if i not in merged:
            gone += [dict(a, id=i, part=p) for p in ("accept", "tolerated", "found") for a in adds.get(p, [])]
    return out, gone


def first_pass_only(ratings):
    """Human-versus-jury agreement reads his first pass alone (D-1488): anything that carries a review layer's mark is
    refused."""
    def marked(v):
        if isinstance(v, dict):
            return bool({"approved", "approved_layers", "label"} & set(v)) or any(marked(x) for x in v.values())
        if isinstance(v, list):
            return any(marked(x) for x in v)
        return v in (LABEL, PROVENANCE)
    if marked(ratings):
        raise Refused("refused: the agreement with the jury reads his first pass only, never an approved layer (D-1488)")
    return ratings


# ---- D-1501: a replies file on his errors on training-side documents ----------------------------------------------

def training_errors(merged, applied, items):
    """[{id, span, wordings, source}] on training-side documents alone (ids beginning t or u never read): each fix of his
    (a better wording, a missed error he wrote out) in his answers with the layers on (output_quality_train
    .approved_answers), `source` "first pass" or LABEL where an approved item made it."""
    import output_quality_page as page
    out = []
    every = {**(merged.get("test_only") or {}), **(merged.get("training_only") or {})}
    for i, answer in sorted(every.items()):
        if i.startswith(HELD_OUT_IDS) or items[i]["side"] != "training":
            continue
        it = items[i]
        mine = {x.get("key") for x in applied.get(i, [])}
        for n, ch in enumerate(it["changes"]):
            v = (answer.get("changes") or {}).get(str(n)) or {}
            if v.get("verdict") == "better" and page.texts(v) and ch["span"] is not None:
                out.append({"id": i, "span": list(ch["span"]), "wordings": page.texts(v),
                            "source": LABEL if "c%d" % n in mine else "first pass"})
        if answer.get("missed") == "yes":
            for n, f in sorted((answer.get("found") or {}).items(), key=lambda x: int(x[0])):
                words = [t for t in (page.texts(f) if f else []) if t != " ".join(it["sentences"][int(n)].split())]
                if words:
                    out.append({"id": i, "span": list(page.found_span(it, int(n), f)), "wordings": words,
                                "source": LABEL if "f" + n in mine else "first pass"})
    return out


def score_errors(errors, docs, raws):
    """Per error: the reply read, and whether one of his wordings stands in it (fixed) or the old words are left as they
    were (left)."""
    import output_quality as oq
    rows = []
    for e in errors:
        text = docs[e["id"]]["text"]
        output, _why = oq.from_reply(e["id"], text, raws.get(e["id"]) or "")
        row = dict(e, answered=output is not None)
        if output is not None:
            flat = oq.flat(output["proposed"])
            row["fixed"] = any(oq.flat(w) in flat for w in e["wordings"])
            row["left"] = oq.flat(text[e["span"][0]:e["span"][1]]) in flat
        rows.append(row)
    def count(rs):
        return {"errors": len(rs), "documents": len({r["id"] for r in rs}), "answered": sum(r["answered"] for r in rs),
                "fixed": sum(r.get("fixed", False) for r in rs), "left": sum(r.get("left", False) for r in rs)}
    return {"label": SMALL, "rows": rows, "all": count(rows),
            "by_source": {s: count([r for r in rows if r["source"] == s]) for s in sorted({r["source"] for r in rows})}}


def errors_report(answers, layers, page_replies, raws):
    import output_quality_page as page
    import output_quality_set as oqs
    import output_quality_train as train
    shown = page.page_value(page_replies, salvage=page.salvage_map(page_replies))
    items = {c["id"]: c for c in shown["items"]}
    page.read_answers(answers, page_replies, shown)          # his first pass held to its page
    merged, applied = train.approved_answers(answers, layers, shown) if layers else (answers, {})
    errors = training_errors(merged, applied, items)
    need(not any(e["id"].startswith(HELD_OUT_IDS) for e in errors), "a held-out document among the errors")
    docs = {d["id"]: d for d in oqs.documents("training")}
    got = score_errors(errors, docs, {i: t for i, t in raws.items() if i in docs})
    return dict(got, layers=[{"layer": l["layer"], "sha256": l["sha256"]} for l in layers], set=answers.get("set"))


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = p.add_subparsers(dest="what", required=True)
    e = sub.add_parser("errors", help="D-1501: a replies file on his errors on training-side documents; small and indicative")
    for k in ("page-replies", "answers", "replies", "out"):
        e.add_argument("--" + k, type=Path, required=True)
    e.add_argument("--approved-layer", type=Path, action="append", default=[])
    a = p.parse_args(argv)
    if a.out.exists():
        print("refused: the output file exists")
        return 2

    def jsonl(path):
        return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]
    try:
        value = errors_report(load_answers(a.answers), [load_layer(x) for x in a.approved_layer],
                              {r["id"]: r["text"] for r in jsonl(a.page_replies) if r.get("text")},
                              {r["id"]: r["text"] for r in jsonl(a.replies) if r.get("text")})
    except (ValueError, SystemExit) as exc:
        print(exc)
        return 2
    print("%s: his errors on training-side documents (ids beginning t or u never read)" % SMALL.upper())
    for name, c in [("all", value["all"]), *value["by_source"].items()]:
        print("  %s: %d errors in %d documents, %d answered, %d fixed in one of his wordings, %d left as they were"
              % (name, c["errors"], c["documents"], c["answered"], c["fixed"], c["left"]))
    a.out.write_text(json.dumps(value, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    raise SystemExit(main())
