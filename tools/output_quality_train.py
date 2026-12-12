#!/usr/bin/env python3
"""The small training run's data: the operator's answers to the page, as training pairs (tools/runpod_jobs/rp_train.py runs it).

    py -3.12 -X utf8 tools/output_quality_train.py build --provenance operator --out TRAINING.json
        [--answers ANSWERS.json --replies REPLIES.jsonl [--approved-layer LAYER.json ...]] [--second ROWS.jsonl ...]
        [--tokenizer tokenizer.json]
    py -3.12 -X utf8 tools/output_quality_train.py same  --before R.jsonl --after R.jsonl
    py -3.12 -X utf8 tools/output_quality_train.py dry-run --provenance operator|dummy --out FOLDER
        [--answers ANSWERS.json --replies BEFORE.jsonl] [--second ROWS.jsonl ...] [--before BEFORE.jsonl]
        [--after AFTER.jsonl] [--home MADE_UP_SET] [--from W] [--commit C] [--launch-id L] [--minutes N]

Without --answers (his post-edits do not exist yet) the file is the second sources' rows alone. Each --second file's
rows carry a tag config/tier0_training.json declares under second_sources (ogl-planted: tools/output_quality_ogl.py
assemble; public-corrections-d1463: tools/output_quality_public.py rows_training.jsonl); min_pairs and the early-stop
pairs count all rows together.

build  reads the page's answers (output-quality-answers-v2, tools/output_quality_page.py), training documents only: a
       test document's id stops it (the page's read_answers, then here again). Each training document he answered
       becomes one pair: the prompt the model was asked (masked in training) and the reply Python builds from his
       answer: the changes he rated right, his own wording where the place was right and the fix not good enough
       ("better"), and his fixes of what the model missed. "either" keeps the document's own words in the target and
       is never read as wrong: the reply with that change taken is in the row's `accepted` set, as is each "Bu da olur"
       alternative in place of his first wording. `accepted` is kept beside the target and never trained on (two
       targets on one prompt split the model's probability and count the document twice); on the test side the same
       answers widen the key alike for BEFORE and AFTER (output_quality_set.with_operator, evaluate). A document he
       only approved holds no words of his and is left out, listed; so is a fix Python cannot build. Everything else
       that is wrong stops the build: a held-out document or twelve words in a row of one (the invented ones are
       Claude's text), a reply that is not the one his answer gives, a provenance other than "operator", text not
       marked as written by a human, or fewer pairs than config/tier0_training.json asks. --provenance is the caller's
       own statement of who gave the answers; a box of an answer may carry its own `provenance` or `written_by`, and
       that one counts. --second, a later source, is refused until that file declares it. Prints the pairs and their
       lengths in tokens, with the pinned tokenizer where this computer holds it.
       --approved-layer (repeatable; D-1488, tools/output_quality_review.py): a review layer of Claude's suggestions he
       approved item by item, merged on top of his answers; a training document it changes becomes a row tagged
       the approved provenance tag of config/tier0_review.json with each item's batch and time, counted apart (the build prints the rows by
       provenance); an approved "better" wording is a target as approved (G-20261212-1122, D-1554); where an item
       restores a planted fault the target is the layer's original source sentence, never the suggested wording; a test
       document's items never become rows; unreviewed Claude text never. Without it, his first pass alone.
same   that two runs' replies answer the same prompts in the same form, before any comparison of them.
dry-run everything but the training and a launch: the rows, the training file, the package for the door (into
       FOLDER's own records, never the ledger's folder), the spec on the card config/tier0_training.json names at the
       ceiling price of config/runpod_model.json (RunPod is not called: the live stock is not read), its cost cap, the
       launch tool's form check and the trial's ceiling against the ledger, read only; with --after, BEFORE and AFTER
       scored alike (evaluate). Prints counts, then stops. --home: a made-up set (tools/output_quality_dummy.py), whose
       answers' provenance is "dummy" and whose training file is marked and refused by train_ask.check_file anywhere
       but here; on it one pair is enough, the real figure printed beside. Without --from the package holds the run's
       own inputs alone, not the pinned code, pin and lock.
"""
from __future__ import annotations

import argparse
import contextlib
import copy
import hashlib
import json
import math
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE / "runpod_jobs")]
import output_quality_page as page  # noqa: E402
import output_quality_review as review  # noqa: E402
import output_quality_set as oqs  # noqa: E402
import train_ask  # noqa: E402

need = train_ask.need
RUN = 12            # words in a row that count as one text's; no training document shares even ten with a held-out one
FRAME = 30          # the chat template's own tokens, about
NO_CHANGE = "ANSWER: no change"
DUMMY = "dummy"     # the provenance of a made-up set's answers (output_quality_dummy.py): a dry run's alone


def config():
    return json.loads((oqs.ROOT / "config" / "tier0_training.json").read_text(encoding="utf-8"))


def base():
    spec = json.loads((oqs.ROOT / "config" / "final_models.json").read_text(encoding="utf-8"))["producer"]
    return {k: spec[k] for k in ("model_id", "revision", "base_hashes")}


def runs(text):
    words = re.findall(r"\w+", text.casefold())
    return {tuple(words[i:i + RUN]) for i in range(len(words) - RUN + 1)}


def no_held_out(rows):
    """No held-out document, by id or by its text, on either side of a pair."""
    held = oqs.documents("held_out")
    if (oqs.HOME / "documents_3.json").exists():     # D-1574: the third held-out batch, by id and by text too
        held = held + oqs.documents(oqs.THIRD)
    taken = set().union(*(runs(d["text"]) for d in held))
    for r in rows:
        need(r["id"] not in {d["id"] for d in held}, "%s: a held-out document" % r["id"])
        need(not (runs(r["user"]) | runs(r["target"])) & taken, "%s: the text of a held-out document" % r["id"])


def boxes(answer):
    """Every box of one answer that holds words: his wordings on the model's changes and his fixes of what it missed."""
    return [*(answer.get("changes") or {}).values(), *(answer.get("found") or {}).values()]


def his_own(it, answer, target, skip=()):
    """{kind: count} of his own words in one training answer, or {} where there are none: a better wording that is not
    the model's own sentence, a fix of a missed error, or his word that nothing needs changing. `skip`: the page keys
    (c<n>, f<n>) an approved review item wrote, which are not his own words."""
    out = {}
    for n, v in (answer.get("changes") or {}).items():
        if "c" + n in skip:
            continue
        if v.get("verdict") == "better" and page.texts(v)[:1] != [" ".join(it["changes"][int(n)]["after"].split())]:
            out["better"] = out.get("better", 0) + 1
    if answer.get("missed") == "yes":
        for n, f in (answer.get("found") or {}).items():
            if "f" + n not in skip and page.texts(f)[:1] not in ([], [" ".join(it["sentences"][int(n)].split())]):
                out["missed"] = out.get("missed", 0) + 1
    if target == NO_CHANGE and answer.get("missed") == "no":
        out["no_change"] = 1
    return out


def accepted(text, it, answer, target):
    """(the other replies he accepts on one training document, how many could not be built). Each "Bu da olur"
    alternative in place of his first wording, and each change he called "either" taken as right, one at a time, each
    built by the page's own builder. Never trained on: two targets on one prompt would split the model's probability
    between them and count the document twice; they travel with the row as its accepted set."""
    variants = []
    for side in ("changes", "found"):
        for n, box in (answer.get(side) or {}).items():
            for alt in page.texts(box)[1:]:
                variants.append(copy.deepcopy(answer))
                variants[-1][side][n].update(text=alt, also=[])
            if side == "changes" and box.get("verdict") == "either":
                variants.append(copy.deepcopy(answer))
                variants[-1][side][n]["verdict"] = "good"
    out, lost = [], 0
    for v in variants:
        reply = page.built_pair(text, it, v)[0]
        if reply is None:
            lost += 1
        elif reply != target and reply not in out:
            out.append(reply)
    return out, lost


def provenance_of(provenance, made_up, i="the answers"):
    """Who gave the answers: the operator, and nobody else; a made-up set's answers say they are made up, and only they."""
    need(provenance == (DUMMY if made_up else "operator"), "%s: its provenance is %s, not %s" % (
        i, provenance, "dummy (a made-up set)" if made_up else "operator"))
    return provenance


def makes_row(own, fixes, mine):
    """Whether a training document has anything to train on: his own words, a fix of a missed error, or an approved
    better wording (G-20261212-1122, D-1554) that is still the last item on its change."""
    wording = sum(x["kind"] == "verdict" and x.get("now") == "better" for x in last_per_key(mine).values())   # D-1554: the last item per key
    return bool(own or fixes or wording)


def operator_rows(pairs, provenance, items, made_up=False, approved=None):
    """(rows, left out) from read_answers' pairs (id, the model's reply, the corrected one, his answer). A box of his
    answer may carry its own `provenance` or `written_by`, and that one counts. A document he only approved (every
    change right, nothing missed) holds no words of his and is left out, listed (unless an approved better wording, G-20261212-1122, D-1554, is in it). `approved`: {training document id:
    the review layer's items applied on it} (approved_answers): such a row is tagged review.PROVENANCE with each item's
    batch and time, apart from his first-pass rows."""
    approved = approved or {}
    prompts = {p["id"]: p for p in oqs.prompts_value("all")["prompts"]}
    docs, out, left = {d["id"]: d for d in oqs.documents()}, [], []
    came = provenance_of(provenance, made_up)
    for p in pairs:
        i, his = p["id"], p["his_words"]
        need(i in docs and docs[i]["split"] == "training", "%s: not a training document" % i)
        for box in boxes(his):
            provenance_of(box.get("provenance", came), made_up, i)
            need(box.get("written_by", "human") == "human", "%s: not written by a human" % i)
        it = items[i]
        text = page.oqs_text(it)
        need(page.built_pair(text, it, his)[0] == p["fixed"], "%s: not the reply his words give" % i)
        mine = approved.get(i, [])
        own = his_own(it, his, p["fixed"], {x["key"] for x in mine if x.get("key")})
        fixes = sum(x["kind"] == "missed" for x in mine)
        if not makes_row(own, fixes, mine):
            left.append({"id": i, "why": "he approved the model's changes alone: no words of his own"})
            continue
        need(p["fixed"] == NO_CHANGE or p["fixed"].strip() != p["bad"].strip(), "%s: the model's own reply" % i)
        also, lost = accepted(text, it, his, p["fixed"])
        row = {"id": i, "provenance": came, "written_by": "human", "user": prompts[i]["user"], "target": p["fixed"],
               "accepted": also, "his": own, **({"accepted_not_built": lost} if lost else {})}
        if any(x.get("key") for x in mine):
            listed = item_provenance(his, mine)
            row.update(provenance=train_ask.APPROVED, written_by=train_ask.APPROVED, items=listed,
                       approved=[x for x in listed if x["provenance"] == train_ask.APPROVED], approved_fixes=fixes)
        out.append(row)
    return out, left


ITEM_FIELDS = ("layer", "batch", "at", "kind", "target_from", "source_url", "fetched", "source_cache_sha256", "source_match")


def last_per_key(applied):
    """{page key: the last applied item on it}: a later layer or amendment on the same change replaces an earlier item, so
    only the last one stands (what item_provenance reads, and what the rows and their counts rest on)."""
    return {x["key"]: x for x in applied if x.get("key")}


def item_provenance(answer, applied):
    """Each item of one training answer with its own provenance, in the page's order: his first pass ("operator",
    written by a human), or the approved review item that wrote or changed it (its batch, time and, for a restored
    planted fault, its source)."""
    by_key = last_per_key(applied)
    keys = ["c" + n for n in sorted((answer.get("changes") or {}), key=int)] + ["f" + n for n in sorted((answer.get("found") or {}), key=int)]
    out = []
    for k in keys + sorted(set(by_key) - set(keys)):
        x = by_key.get(k)
        out.append({"key": k, "provenance": "operator", "written_by": "human"} if x is None else
                   dict({"key": k, "provenance": train_ask.APPROVED, "written_by": train_ask.APPROVED}, **{f: x[f] for f in ITEM_FIELDS if f in x}))
    return out


def source_check(doc, sentence, cache):
    """{source_url, fetched, source_cache_sha256, source_match}: whether the sentence stands in the document's public
    source page as cached when the set was built, read offline (output_quality_ogl.cached_source)."""
    import output_quality_ogl as ogl
    blocks, digest = ogl.cached_source(cache, doc["source"]["url"])
    want = " ".join(sentence.split())
    return {"source_url": doc["source"]["url"], "fetched": doc["source"]["fetched"], "source_cache_sha256": digest,
            "source_match": any(want in b for b in blocks) or want in " ".join(blocks)}


def source_cache():
    """The cached source pages config/tier0_review.json names, in the main checkout."""
    sys.path.insert(0, str(HERE / "loop"))
    import shared_paths
    return shared_paths.main_checkout(start=HERE) / review._DECLARED["source_cache"]


def approved_answers(answers, layers, shown, cache=None):
    """(his answers with the review layers on top, {training document id: the items applied on it}). Test-side items
    never become training rows: they stay on the test side, where only the key reads them (output_quality_page.py).
    An approved `better` verdict's wording (Claude-suggested, approved by him) is a target as it stands (G-20261212-1122,
    D-1554). An approved missed error on a training document carries no wording: it becomes his fix of that sentence only
    where it restores a planted fault, and then its target is the original public sentence (D-1488):
    the planted fault's wording that the item's own quotation of the source sentence confirms, exactly one; anything
    else is refused, and so is a source sentence that does not stand in the document's cached public source page
    (`cache`, else config/tier0_review.json's source_cache)."""
    items = {c["id"]: c for c in shown["items"]}
    merged, applied = review.merge(answers, layers, items)
    docs_by_id = {d["id"]: d for d in oqs.documents()}
    training = {i: xs for i, xs in applied.items() if items[i]["side"] == "training"}
    need(all(i in (merged.get("training_only") or {}) or all(x["kind"] == "missed" or not x.get("key") for x in xs) for i, xs in training.items())
         and not set(training) & set(merged.get("test_only") or {}), "an approved item filed on the other side")
    docs = [d for d in oqs.documents() if d["id"] in training]
    planted = oqs.key(docs) if docs else {}
    for i, xs in training.items():
        it, text = items[i], page.oqs_text(items[i])
        last = last_per_key(xs)
        for x in xs:
            if x["kind"] != "missed":
                # G-20261212-1122, D-1554: an approved `better` verdict's `text` (Claude-suggested, approved by him item by
                # item: a layer holds only his approved items) is a training target on this training document, tagged
                # review.PROVENANCE with its batch and time (item_provenance). Never a test-side document's, never an
                # item the layer lists as not approved (those are notes, never applied).
                standing = last.get(x.get("key")) is x
                x["target_from"] = ("nothing (a note)" if not x.get("key") else "replaced by a later item on the same change" if not standing
                                    else "wording as approved: " + review.PROVENANCE if x.get("now") == "better" else "his first pass, changed as approved")
                continue
            n, (a, b) = x["sentence_index"], x["span"]
            faults = [f for f in planted.get(i, []) if a <= f["start"] and f["end"] <= b]
            need(faults, "%s: an approved missed error that restores no planted fault: no source sentence to train on" % i)
            marks = [m.start() for m in re.finditer("'", x["issue"])]     # any two quotation marks may close a quotation
            quoted = {" ".join(x["issue"][p + 1:q].strip().rstrip(".…").strip().split()) for p in marks for q in marks if q > p}
            quoted = [q for q in quoted if len(q) >= 12]
            sentence = text[a:b]
            fits = {" ".join(sentence.replace(f["find"], w, 1).split()) for f in faults for w in f["accept"]
                    if any(" ".join(sentence.replace(f["find"], w, 1).split()).startswith(q) for q in quoted)}
            need(len(fits) == 1, "%s: the item's quotation confirms %d source sentences, not one" % (i, len(fits)))
            source = fits.pop()
            x.update(source_check(docs_by_id[i], source, cache or source_cache()))
            need(x["source_match"], "%s: the restored sentence does not stand in its public source (%s, fetched %s)"
                 % (i, x["source_url"], x["fetched"]))
            answer = merged["training_only"].setdefault(i, {"changes": {}, "found": {}, "missed": "yes"})
            need(not (answer.get("found") or {}).get(str(n)), "%s: sentence %d already holds his own fix" % (i, n))
            answer.setdefault("found", {})[str(n)] = {"text": source, "also": [], "kinds": x.get("kinds", []), "span": [a, b]}
            answer["missed"] = "yes"
            answer.pop(page.MISSED_SKIP, None)      # an approved missed error answers a screen he skipped: the skip goes
            x["target_from"] = "source sentence"
    return merged, training


def ogl_declared():
    """config/output_quality_ogl.json's own declaration of its rows (tools/output_quality_ogl.py assemble writes them)."""
    return json.loads((oqs.ROOT / "config" / "output_quality_ogl.json").read_text(encoding="utf-8"))["second_source"]


def asked_in_form(user, form):
    """A prompt in the reply form the AFTER run asks: the form's own words before and after the document."""
    head, tail = form["template"].split("{text}")
    return user.startswith(head) and user.endswith(tail) and len(user) > len(head) + len(tail)


def second_rows(lines, declared):
    """The second sources' rows, {id, provenance, written_by, user, target} each; `declared` is the list of
    config/tier0_training.json (or one declaration). Each row carries one declared tag and is written by that source's
    writer: a human, or the one open model the declaration names as `written_by` (D-1463: the reasons of
    tools/output_quality_ogl.py, declared as that file declares them); never a Claude or Anthropic model. Each prompt is
    in the form the AFTER run asks (benchmark/baselines/output_quality/prompt.json)."""
    declared = [declared] if isinstance(declared, dict) else list(declared or [])
    need(declared, "the second sources are off (config/tier0_training.json)")
    writers = {}
    for d in declared:
        need(isinstance(d, dict) and d.get("tag") and re.fullmatch("D-[0-9]{3,}", str(d.get("decision"))),
             "a second source without its tag or decision (config/tier0_training.json)")
        need(d["tag"] not in writers and d["tag"] not in ("operator", DUMMY), "%s: declared twice, or as the operator" % d["tag"])
        if d["tag"] == ogl_declared()["tag"]:
            need(d == ogl_declared(), "%s: not declared as config/output_quality_ogl.json declares it" % d["tag"])
        writers[d["tag"]] = train_ask.writer_of(d)
    form = oqs._read("prompt.json")
    for r in lines:
        need(set(r) == {"id", "provenance", "written_by", "user", "target"}, "a row of the second source is not in its form")
        need(r["provenance"] in writers, "%s: not of a declared second source" % r["id"])
        need(train_ask.written_right(r, writers[r["provenance"]]), "%s: not written by the declared writer" % r["id"])
        need(asked_in_form(r["user"], form), "%s: a prompt of another form than the one the AFTER run asks" % r["id"])
    return list(lines)


def set_aside(rows, cfg):
    """The pairs training never sees, drawn by the seed from all of them (his and the second sources'): one in
    held_aside_one_in, at least held_aside_least; they only say when to stop. Every pair is of a training document."""
    mine = sorted((r["id"] for r in rows), key=lambda i: oqs.sha("%s:aside:%s" % (cfg["recipe"]["seed"], i)))
    taken = set(mine[:max(cfg["held_aside_least"], len(mine) // cfg["held_aside_one_in"])])
    return [dict(r, held_aside=r["id"] in taken) for r in rows]


def build(answers, replies, provenance, cfg=None, second=None, layers=(), cache=None):
    """(the training file's value, the fixes that could not be built or were left out). `replies`: the rows of the
    replies.jsonl the page was made from. With no answers (None: his post-edits do not exist yet) only the second
    sources' rows are taken. A made-up set (output_quality_set.dummy) gives a file marked `dummy`, which
    train_ask.check_file refuses everywhere but a dry run. `layers`: review layers (output_quality_review.py) merged on
    top of his answers (approved_answers); none, his first pass alone."""
    cfg = cfg or config()
    made_up = oqs.dummy(oqs._read("documents.json"))
    prompts = oqs.prompts_value("all")
    rows, left = [], []
    if answers is not None:
        asked = {p["id"]: p["user_sha256"] for p in prompts["prompts"]}
        for r in replies:
            need(asked.get(r["id"]) == r["user_sha256"], "%s: a reply to another prompt" % r["id"])
        texts = {r["id"]: r["text"] for r in replies if r.get("text")}
        shown = page.page_value(texts, salvage=page.salvage_map(texts))     # the page as he saw it, salvaged screens too
        got = page.read_answers(answers, texts, shown)
        approved = None
        if layers:
            merged, approved = approved_answers(answers, layers, shown, cache)
            got = page.read_answers(merged, texts, shown)
        rows, left = operator_rows(got["pairs_training_only"], provenance, {c["id"]: c for c in shown["items"]}, made_up, approved)
        left = got["not_built"] + left
    else:
        need(replies is None and not layers, "replies or review layers without the answers given on them")
    used = []
    if second is not None:
        declared = train_ask.sources_of(cfg)
        rows += second_rows(second, declared)
        used = [d for d in declared if any(r["provenance"] == d["tag"] for r in second)]
    no_held_out(rows)
    need(len(rows) >= cfg["min_pairs"], "%d pairs, fewer than the %d it takes" % (len(rows), cfg["min_pairs"]))
    value = {"schema": train_ask.SCHEMA, "form_sha256": prompts["form_sha256"], "base": base(), "recipe": cfg["recipe"],
             "min_pairs": cfg["min_pairs"], "second_sources": used,
             "rows": set_aside(rows, cfg), "note": "the loss is on `target` alone; `accepted` is his other right replies, "
             "kept and never trained on; a practice-size run, its result may be noise",
             **({"dummy": oqs._read("documents.json")["dummy"]} if made_up else {})}
    value["sha256"] = train_ask.digest(value)
    return train_ask.check_file(value, prompts, dry=made_up), left


def tokenizer(path=None):
    """The pinned tokenizer, by its SHA-256, or None."""
    want = base()
    home = Path.home() / ".cache" / "huggingface" / "hub" / ("models--" + want["model_id"].replace("/", "--"))
    path = Path(path) if path else home / "snapshots" / want["revision"] / "tokenizer.json"
    if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != want["base_hashes"]["tokenizer.json"]:
        return None
    try:
        from tokenizers import Tokenizer
    except ImportError:
        return None
    return Tokenizer.from_file(str(path))


def lengths(value, tok):
    """The lines printed: counts and lengths, never a text."""
    rows = value["rows"]
    same = sum(r["target"] == "ANSWER: no change" for r in rows)
    out = ["%d pairs: %d to learn from, %d set aside for the early stop; %d of them say that nothing needs changing"
           % (len(rows), sum(not r["held_aside"] for r in rows), sum(r["held_aside"] for r in rows), same)]
    if tok is None:
        return out + ["lengths in tokens: not measured here (the pinned tokenizer is not on this computer); the pod refuses a pair over %d"
                      % value["recipe"]["max_tokens"]]
    for side in ("user", "target"):
        n = sorted(len(tok.encode(r[side]).ids) for r in rows)
        out.append("%s tokens: shortest %d, middle %d, longest %d" % ("prompt" if side == "user" else "reply", n[0], n[len(n) // 2], n[-1]))
    return out + ["each pair has about %d more for the chat form; the limit is %d, never cut" % (FRAME, value["recipe"]["max_tokens"])]


def by_provenance(rows):
    """The count of rows by provenance, his first pass, the approved layers' and each second source's apart."""
    count = {}
    for r in rows:
        count[r["provenance"]] = count.get(r["provenance"], 0) + 1
    his = sum(r.get("his", {}).get(k, 0) for r in rows for k in ("better", "missed"))
    return "rows by provenance: %s; fixes: his first pass %d, approved %d" % (
        "; ".join("%s: %d" % kv for kv in sorted(count.items())) or "none", his, sum(r.get("approved_fixes", 0) for r in rows))


def same(before, after):
    """None, or why two runs' replies cannot be compared."""
    keys = ("user_sha256", "rendered_sha256", "max_new_tokens")
    a, b = ({r["id"]: [r[k] for k in keys] for r in rows} for rows in (before, after))
    if len(a) != len(before) or len(b) != len(after) or set(a) != set(b):
        return "the two runs are not over the same prompts"
    bad = sorted(i for i in a if a[i] != b[i])
    return "asked differently: " + ", ".join(bad) if bad else None


def jsonl(path):
    return [json.loads(x) for x in Path(path).read_text(encoding="utf-8").splitlines() if x.strip()]


# ---- before and after -------------------------------------------------------------------------------------------

def key_hashes():
    return {n: hashlib.sha256((oqs.HOME / n).read_bytes()).hexdigest() for n in ("planted.json", "planted_2.json")}


def evaluate(before, after, record, split="held_out"):
    """BEFORE and AFTER read alike over the held-out `split`: tools/output_quality.py's code checks and the key
    (output_quality_set.report), the key a copy with his test-side answers merged in (record: read_answers' record;
    his wordings and their alternatives right, "either" harmless), the same copy for both runs, the frozen key's
    figures beside; and the jury's prompts (rp_jury.py): the same questions on each run's replies, and the two side by
    side. The key files are read and never written: their hashes are held from first to last."""
    import rp_jury
    kept = key_hashes()
    ids = {d["id"] for d in oqs.documents(split)}
    sides = [{i: t for i, t in s.items() if i in ids} for s in (before, after)]
    need(set(sides[0]) == set(sides[1]) == ids, "the two runs do not answer every %s document" % split)
    frozen = [oqs.report(s, split) for s in sides]
    if record is None:      # his answers do not exist yet: the frozen key alone, for both
        his = [dict(r, operator_merged={"merged": [], "disputes": []}) for r in frozen]
    else:
        his = [oqs.report(s, split, record["key_additions_test_only"]) for s in sides]
    need(his[0]["operator_merged"] == his[1]["operator_merged"], "the two runs were not read against one key")
    jury = {"before": len(rp_jury.jury.prompts(before) + rp_jury.jury.controls(before)),
            "after_with_pairs": len(rp_jury.prompts_value(before, after)["prompts"]),
            "side_by_side": len(rp_jury.jury.pair_prompts(before, after))}
    need(key_hashes() == kept, "a key file changed while it was read")
    return {"split": split, "his_key": oqs.compare(*his), "frozen_key": oqs.compare(*frozen),
            "merged": his[0]["operator_merged"], "jury_prompts": jury, "key_sha256": kept}


def evaluation_lines(got):
    out = ["BEFORE and AFTER over %d %s documents, one key for both: the frozen key, and a copy with his answers merged "
           "(%d merged, %d disputes)" % (len(got["his_key"]["documents"]), got["split"], len(got["merged"]["merged"]),
                                        len(got["merged"]["disputes"]))]
    for name in ("his_key", "frozen_key"):
        for c in ("answered", "right", "fault_fixed", "left_alone"):
            v = got[name]["criteria"][c]
            if v["n"]:
                out.append("  %s, %s: %.2f to %.2f (%d documents)" % (name.replace("_", " "), c, v["before"], v["after"], v["n"]))
    j = got["jury_prompts"]
    return out + ["  jury prompts: %d on BEFORE; %d on AFTER, %d of them the two side by side; the same questions"
                  % (j["before"], j["after_with_pairs"], j["side_by_side"]),
                  "  the key files read, never written (their SHA-256 the same before and after)"]


# ---- the dry run ------------------------------------------------------------------------------------------------

@contextlib.contextmanager
def at_home(folder):
    """output_quality_set reads a made-up set from `folder` while this lasts; None leaves the real one."""
    kept = oqs.HOME
    oqs.HOME = Path(folder) if folder else kept
    try:
        yield
    finally:
        oqs.HOME = kept


def dry_ctx(folder, core):
    """(ctx, a note or None): records in the dry run's own folder; the ledger read where it lies, never written."""
    ctx = core.Ctx(private=folder, alert=lambda *a, **k: None)
    try:
        real = core.Ctx()
        ctx.ledger, ctx.mark = real.ledger, real.mark
        return ctx, None
    except Exception as exc:  # noqa: BLE001 - no ledger here: the trial's ceiling is then read against none
        return ctx, "the ledger could not be found (%s): read against no launch" % type(exc).__name__


def dry_run(answers, replies, out, provenance, after=None, source=None, commit="HEAD", launch_id="tier0-train-dry",
            minutes=None, ctx=None, second=None, before=None, layers=(), cache=None):
    """Everything up to a launch and no launch, nor any RunPod call: the lines to print. `before`: BEFORE's replies
    where there are no answers (whose page was made from them)."""
    import rp_train
    t0 = rp_train.t0
    before_rows = replies if replies is not None else before
    out = Path(out)
    need(not out.exists(), "the output folder exists")
    made_up = oqs.dummy(oqs._read("documents.json"))
    real = config()
    cfg = dict(real, min_pairs=1, held_aside_least=1) if made_up else real
    value, left = build(answers, replies, provenance, cfg, second, layers, cache)
    rows, prompts = value["rows"], oqs.prompts_value("all")
    work = out / "work"
    if source:
        t0.prepare(source, work, prompts)
    else:
        work.mkdir(parents=True)
        (work / "prompts.json").write_text(json.dumps(prompts, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    (work / "training.json").write_text(json.dumps(value, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    names = [*(t0.KEPT if source else ()), "prompts.json", "training.json"]
    listing, package = t0.work.pack(commit, rp_train.CODE, {n: str(work / n) for n in names})
    ctx, note = (ctx, None) if ctx is not None else dry_ctx(out / "records", t0.core)
    workload = t0.door.make_package(ctx, work / "door", listing, package, t0.model.adapters(work) if source else {})
    mcfg, limits = t0.model.config(), t0.core.limits(ctx)
    card, price, count = rp_train.card(), mcfg["pick_max_usd_per_hour"], len(prompts["prompts"])
    spec = t0.build_spec(card, price, launch_id, workload, minutes or rp_train.job()["minutes"], count, mcfg, rp_train.CODE[0])
    spec["cost_cap_usd"] = math.ceil(t0.model.launcher.worst_case(spec, limits) * 100) / 100
    form = t0.model.launcher.check_spec(spec) + [x for x in [rp_train.over_package(spec)] if x]
    trial = t0.core.trial_problem(ctx, limits, t0.core.view(ctx), spec["cost_cap_usd"])
    (work / ("%s.json" % launch_id)).write_text(json.dumps(spec, indent=1) + "\n", encoding="utf-8", newline="\n")
    his = {k: sum(r.get("his", {}).get(k, 0) for r in rows) for k in ("better", "missed", "no_change")}
    by = {}
    for r in rows:
        by[r["provenance"]] = by.get(r["provenance"], 0) + 1
    splits = [p["split"] for p in prompts["prompts"]]
    lines = ["DRY RUN: nothing is trained, nothing is launched, RunPod is not called",
             "set: %s, %d documents (%d test, %d training)" % ("MADE UP (dummy, no data)" if made_up else "the real one",
                                                               len(splits), splits.count("test"), splits.count("training")),
             "rows: %d pairs, %d to learn from, %d set aside for the early stop"
             % (len(rows), sum(not r["held_aside"] for r in rows), sum(r["held_aside"] for r in rows)),
             "  by source: %s" % (("; " if any("," in k for k in by) else ", ").join("%s %d" % kv for kv in sorted(by.items())) or "none"),
             "  by writer: %s" % ", ".join("%s %d" % (w, sum(r["written_by"] == w for r in rows))
                                          for w in sorted({r["written_by"] for r in rows})),
             "  his words in them: %d better wordings, %d missed errors fixed, %d no-change verdicts"
             % (his["better"], his["missed"], his["no_change"]),
             "  accepted replies kept beside the targets, never trained on: %d" % sum(len(r.get("accepted", [])) for r in rows),
             "  left out: %d%s" % (len(left), "".join("; %s: %s" % (x["id"], x["why"]) for x in left)),
             "  a real build needs %d pairs: %s" % (real["min_pairs"], "met" if len(rows) >= real["min_pairs"]
                                                    else "these %d would be refused" % len(rows)),
             "loss weighting: %s (config/tier0_training.json recipe.loss_weighting)" % train_ask.weighting(value["recipe"]),
             "training file: sha256 %s%s" % (value["sha256"][:12], ", marked dummy: the pod and rp_train.py prepare refuse it"
                                             if made_up else ""),
             "package: workload %s, %d files, %d bytes; the pinned code, pin and lock %s" % (
                 workload[:12], len(json.loads(listing)["files"]), len(package), "in it" if source else "not in it (no --from)"),
             "spec: %s, %d minutes, %d replies, at the ceiling price %.2f USD an hour (the live stock not read)"
             % (card, spec["minutes"], count, price),
             "cost cap: %.2f USD (the worst case: the pod runs to its deadline, ended one late watchman pass after)" % spec["cost_cap_usd"],
             "launch tool's form check and the package's cap (%.2f USD a launch): %s" % (
                 rp_train.job()["max_cost_usd"], "passed" if not form else "; ".join(form)),
             "trial ceiling (%.2f USD): %s%s" % (limits["smoke_max_usd"], trial or "inside it", "; " + note if note else ""),
             "launches enabled (config/runpod_limits.json): %s" % limits["launches_enabled"]]
    if after is not None:
        need(before_rows is not None, "AFTER replies with no BEFORE replies to set them against")
        texts = {r["id"]: r["text"] for r in before_rows if r.get("text")}
        record = page.read_answers(answers, texts, page.page_value(texts, salvage=page.salvage_map(texts))) if answers is not None else None
        lines += evaluation_lines(evaluate(texts, {r["id"]: r["text"] for r in after if r.get("text")}, record))
    return lines + ["stopped: training on the pod, the replies after it and their scoring are not a dry run's"]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="what", required=True)
    b, s, d = sub.add_parser("build"), sub.add_parser("same"), sub.add_parser("dry-run")
    for x in (b, d):
        x.add_argument("--out", type=Path, required=True)
        x.add_argument("--answers", type=Path, help="his answers to the page; absent while there are none")
        x.add_argument("--replies", type=Path, help="the replies the page was made from (with --answers)")
        x.add_argument("--second", type=Path, action="append", default=[],
                       help="a second source's rows (repeatable), each tag declared in config/tier0_training.json")
        x.add_argument("--provenance", required=True, help="operator; dummy for a made-up set")
        x.add_argument("--approved-layer", type=Path, action="append", default=[],
                       help="a review layer (tier0/review-claude-batchN), repeatable: its approved items on training documents "
                            "become rows tagged '%s' with batch and time; none, his first pass alone" % review.PROVENANCE)
        x.add_argument("--source-cache", type=Path, help="the cached source pages a restored planted fault is held to "
                       "(default: config/tier0_review.json source_cache in the main checkout)")
    b.add_argument("--tokenizer", type=Path)
    d.add_argument("--before", type=Path, help="BEFORE's replies, with --after where there are no answers")
    d.add_argument("--home", type=Path, help="a made-up set (tools/output_quality_dummy.py) in place of the real one")
    d.add_argument("--after", type=Path, help="AFTER replies: scored with BEFORE, alike")
    d.add_argument("--from", dest="source", type=Path, help="a prepared work folder (rp_model.py): its code, pin and lock packed too")
    d.add_argument("--commit", default="HEAD")
    d.add_argument("--launch-id", default="tier0-train-dry")
    d.add_argument("--minutes", type=int)
    for name in ("--before", "--after"):
        s.add_argument(name, type=Path, required=True)
    a = ap.parse_args(argv)
    try:
        if a.what == "same":
            why = same(jsonl(a.before), jsonl(a.after))
            need(why is None, str(why))
            print("the same prompts, in the same form")
            return 0
        need(bool(a.answers) == bool(a.replies), "--answers and --replies go together")
        answers = review.load_answers(a.answers) if a.answers else None
        layers = [review.load_layer(x) for x in a.approved_layer]
        replies = jsonl(a.replies) if a.replies else None
        second = [r for p in a.second for r in jsonl(p)] if a.second else None
        if a.what == "dry-run":
            with at_home(a.home):
                print("\n".join(dry_run(answers, replies, a.out, a.provenance, jsonl(a.after) if a.after else None,
                                        a.source, a.commit, a.launch_id, a.minutes, second=second,
                                        before=jsonl(a.before) if a.before else None, layers=layers, cache=a.source_cache)))
            return 0
        need(not a.out.exists(), "the output file exists")
        value, left = build(answers, replies, a.provenance, second=second, layers=layers, cache=a.source_cache)
    except (train_ask.Refused, ValueError, KeyError, TypeError, AttributeError, OSError) as exc:
        print(exc if isinstance(exc, (train_ask.Refused, review.Refused)) else "refused: %s %s" % (type(exc).__name__, exc))
        return 2
    a.out.write_text(json.dumps(value, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(lengths(value, tokenizer(a.tokenizer))))
    if layers:
        print(by_provenance(value["rows"]))
    for x in left:
        print("left out: %s: %s" % (x["id"], x["why"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
