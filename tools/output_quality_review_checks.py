#!/usr/bin/env python3
"""Executed proofs of the review layers on the operator's answers (D-1488, D-1501; output_quality_review.py and its
readers in output_quality_page.py, output_quality_set.py, output_quality_jury.py, output_quality_train.py, train_ask.py):
invented answers and invented layers in the page db's export shape (claude-review-approved-v1) on the real page's
documents, no model, no network, no real answer.

    py -3.12 -X utf8 tools/output_quality_review_checks.py

Every check passes as built and fails with its one rule taken out of the source.
"""
from __future__ import annotations

import contextlib
import copy
import hashlib
import importlib.util
import io
import json
import subprocess
import sys
import tempfile
import urllib.parse
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE / "runpod_jobs")]
from output_quality_checks import fresh  # noqa: E402
import output_quality as oq  # noqa: E402
import output_quality_jury as jury  # noqa: E402
import output_quality_page as page  # noqa: E402
import output_quality_review as review  # noqa: E402
import output_quality_set as oqs  # noqa: E402
import output_quality_train as built  # noqa: E402
import train_ask  # noqa: E402

BEFORE_LAYERS = "8d912596"      # the commit before the review layers: without the flag, the build's bytes are its bytes
PROMPTS = oqs.prompts_value("all")
REPLIES = [dict(id=p["id"], text="ANSWER: no change", user_sha256=p["user_sha256"], rendered_sha256="r", max_new_tokens=9)
           for p in PROMPTS["prompts"]]
DOCS = {d["id"]: d for d in oqs.documents()}


def one_change(i):
    """A reply to document i with one change of a word that stands once in its first sentence."""
    text = DOCS[i]["text"]
    a, b = page.sentence_spans(text)[0]
    w = next(w for w in text[a:b].split() if w.isalpha() and len(w) > 3 and text.count(w) == 1)
    return 'CHANGE: "%s" -> "%s"\nREASON: one.\nANSWER: edit' % (w, w.upper())


REPLIES = [dict(r, text=one_change("t02")) if r["id"] == "t02" else r for r in REPLIES]
TEXTS = {r["id"]: r["text"] for r in REPLIES}
VALUE = page.page_value(TEXTS)
ITEMS = {c["id"]: c for c in VALUE["items"]}
MINE = sorted(i for i, c in ITEMS.items() if c["side"] == "training")
SET = page.set_id(VALUE)
# Every document word below is read from the set, none typed here: l01's planted fault from the key, its sentence by
# the fault's place, t01's second sentence by position.
FAULT = oqs.key([DOCS["l01"]])["l01"][0]
L01 = next(n for n, (a, b) in enumerate(ITEMS["l01"]["spans"]) if a <= FAULT["start"] and FAULT["end"] <= b)
T01 = 1


def restored(i, fault, n):
    """Sentence n of document i with its planted fault put right in the key's first wording: the source sentence."""
    return ITEMS[i]["sentences"][n].replace(fault["find"], fault["accept"][0], 1)


def quoting(sentence):
    return "the planted words put back, as the source reads: '%s'" % sentence


def with_word(i, n, word):
    words = ITEMS[i]["sentences"][n].split()
    return " ".join(words[:-1] + [word, words[-1]])


def box(text, *also):
    return {"text": text, "also": list(also), "kinds": []}


def answers():
    """His first pass: on t01 a fix of sentence 0 and a second rewording of sentence T01; t02's one change rated good;
    on the training side a fix of each document's first sentence, and on l01 "nothing missed"."""
    training = {i: {"missed": "yes", "found": {"0": box(with_word(i, 0, "indeed"))}} for i in MINE}
    training["l01"] = {"missed": "yes", "found": {"0": box(with_word("l01", 0, "indeed"))}}
    return {"schema": page.ANSWERS_SCHEMA, "set": SET, "at": 1, "when": {},
            "test_only": {"t01": {"missed": "yes", "found": {"0": box(with_word("t01", 0, "plainly")), str(T01): box(with_word("t01", T01, "clearly"))}},
                          "t02": {"changes": {"0": {"verdict": "good", "reason": "right"}}, "missed": "no"}},
            "training_only": training, "_export": {"source": "page db tier0/answers version 81"}}


SOURCE = restored("l01", FAULT, L01)
MISSED_L01 = {"id": "l01", "kind": "missed", "kinds": ["meaning"], "sentence": ITEMS["l01"]["sentences"][L01],
              "issue": quoting(SOURCE), "target_note": "the correct text is the original public source sentence"}
MISSED_T03 = {"id": "t03", "kind": "missed", "sentence": ITEMS["t03"]["sentences"][0], "issue": "a placeholder issue"}
VERDICT_T02 = {"id": "t02", "kind": "verdict", "change": 0, "approved": "bad", "first_pass": "good/right", "why": "a broken sentence"}
WITHDRAW_T01 = {"id": "t01", "kind": "found_withdrawn", "sentence_index": T01, "why": "the second rewording reads worse"}
NOTE_T14 = {"id": "t14", "kind": "note", "sentence_index": 2, "why": "his word is not required"}
UNCERTAIN = {"id": "t01", "issue": "a count to recheck against the source"}
ALL = [MISSED_L01, MISSED_T03, VERDICT_T02, WITHDRAW_T01, NOTE_T14]
# A test document he has not answered, from a public page, with a planted fault: an approved missed error that restores
# it is a test-side item that would pass every other rule of a training row.
UNANSWERED = next(i for i, fs in sorted(oqs.key([d for d in DOCS.values() if d["split"] == "test"]).items())
                  if fs and i not in answers()["test_only"] and i != "t03" and DOCS[i]["origin"] == "human" and DOCS[i].get("source", {}).get("url"))
U_FAULT = oqs.key([DOCS[UNANSWERED]])[UNANSWERED][0]
U_N = next(n for n, (a, b) in enumerate(ITEMS[UNANSWERED]["spans"]) if a <= U_FAULT["start"] and U_FAULT["end"] <= b)
MISSED_TEST = {"id": UNANSWERED, "kind": "missed", "kinds": ["consistency"], "sentence": ITEMS[UNANSWERED]["sentences"][U_N],
               "issue": quoting(restored(UNANSWERED, U_FAULT, U_N))}
_KEPT = tempfile.TemporaryDirectory()


def source_cache(bodies, name):
    """An invented cache of source pages ({document id: body}), in the form output_quality_ogl.Client keeps it."""
    folder = Path(_KEPT.name) / name
    folder.mkdir(exist_ok=True)
    for i, body in bodies.items():
        api = "https://www.gov.uk/api/content" + urllib.parse.urlsplit(DOCS[i]["source"]["url"]).path
        (folder / (hashlib.sha256(api.encode("utf-8")).hexdigest()[:32] + ".raw")).write_text(
            json.dumps({"details": {"body": "<p>Intro.</p><p>%s</p>" % body}}), encoding="utf-8")
    return folder


CACHE = source_cache({"l01": SOURCE, UNANSWERED: restored(UNANSWERED, U_FAULT, U_N)}, "right")
WRONG_CACHE = source_cache({"l01": SOURCE.rsplit(" ", 1)[0] + " otherwise."}, "wrong")


def layer_value(*items, **top):
    return dict({"approved": list(items), "batch": 1, "provenance": "Suggested by Claude; approved in chat on 2026-12-12 11:15 +0300.",
                 "schema": review.SCHEMA, "set": SET, "uncertain_not_approved": [UNCERTAIN],
                 "_export": {"source": "page db tier0/review-claude-batch1 version 1", "at": "2026-12-12T11:53+03:00"}}, **top)


def layer(*items, sha="a" * 64, **top):
    return review.read_layer(layer_value(*items, **top), sha)


def refused(act, why):
    try:
        act()
    except (ValueError, SystemExit) as exc:
        return why in str(exc)
    return False


@contextlib.contextmanager
def review_as(m):
    """The readers use a changed copy of output_quality_review while this lasts."""
    mods = (page, oqs, jury, built)
    kept = [x.review for x in mods]
    for x in mods:
        x.review = m
    try:
        yield
    finally:
        for x, k in zip(mods, kept):
            x.review = k


# ---- reading a layer ----------------------------------------------------------------------------------------------

def check_shapes(m):
    """The export, the db document holding it as text, and that inside {"id", "data"} read alike, field order free."""
    plain = layer_value(*ALL)
    shapes = [plain, {"json": json.dumps(dict(reversed(list(plain.items()))))},
              {"id": "tier0/review-claude-batch1", "data": {"json": json.dumps(plain)}}]
    got = [m.read_layer(s) for s in shapes]
    return all(g == got[0] for g in got) and len(got[0]["items"]) == 5 and got[0]["at"] == "2026-12-12 11:15 +0300"


def check_schema(m):
    return refused(lambda: m.read_layer(layer_value(*ALL, schema="review-v0")), "not a review layer")


def check_unknown_top(m):
    return refused(lambda: m.read_layer(layer_value(*ALL, extra=1)), "fields a review layer does not have")


def check_unknown_kind(m):
    return refused(lambda: m.read_layer(layer_value(dict(NOTE_T14, kind="rewording"))), "no known kind")


def check_unknown_item_field(m):
    return refused(lambda: m.read_layer(layer_value(dict(VERDICT_T02, text="his words"))), "fields it does not have")


def check_missing_field(m):
    return refused(lambda: m.read_layer(layer_value({k: v for k, v in VERDICT_T02.items() if k != "first_pass"})), "missing first_pass")


def check_time(m):
    """His approval time is the one date and time the provenance gives."""
    return refused(lambda: m.read_layer(layer_value(*ALL, provenance="approved in chat")), "approval time") \
        and refused(lambda: m.read_layer(layer_value(*ALL, provenance="on 2026-12-12 11:15, again 2026-12-12 11:21")), "approval time")


def check_not_first_pass(m):
    """His first pass is never read as a layer."""
    return refused(lambda: m.read_layer(layer_value(*ALL, _export={"source": "page db tier0/answers version 81"})), "never a layer") \
        and refused(lambda: m.read_layer(layer_value(*ALL, batch=2)), "never a layer")


def check_uncertain(m):
    """An item not approved is kept as a note and never applied."""
    got = m.read_layer(layer_value())
    merged, applied = m.merge(answers(), [got], ITEMS)
    return [n["issue"] for n in got["notes"]] == [UNCERTAIN["issue"]] and merged == answers() and not applied


# ---- merging ------------------------------------------------------------------------------------------------------

def check_first_untouched(m):
    a = answers()
    kept = copy.deepcopy(a)
    merged, _ = m.merge(a, [m.read_layer(layer_value(*ALL))], ITEMS)
    return a == kept and merged != kept


def check_verdict(m):
    """An approved verdict replaces his; made on another first pass, refused."""
    merged, applied = m.merge(answers(), [m.read_layer(layer_value(VERDICT_T02))], ITEMS)
    return merged["test_only"]["t02"]["changes"]["0"] == {"verdict": "bad", "reason": "right"} and applied["t02"][0]["was"] == "good/right" \
        and refused(lambda: m.merge(answers(), [m.read_layer(layer_value(dict(VERDICT_T02, first_pass="either/right")))], ITEMS), "is not what he gave")


def check_withdraw(m):
    """The second rewording withdrawn whole (t01 sentence 7 in the real layer), his other fix kept."""
    merged, _ = m.merge(answers(), [m.read_layer(layer_value(WITHDRAW_T01))], ITEMS)
    found = merged["test_only"]["t01"]["found"]
    return found[str(T01)] is None and found["0"] == answers()["test_only"]["t01"]["found"]["0"]


def check_other_page(m):
    return refused(lambda: m.merge(answers(), [m.read_layer(layer_value(*ALL, set="0" * 12))], ITEMS), "another page's answers")


def check_two_batches(m):
    return refused(lambda: m.merge(answers(), [m.read_layer(layer_value(NOTE_T14)), m.read_layer(layer_value(NOTE_T14))], ITEMS), "two layers of one batch")


def check_side(m):
    merged, _ = m.merge(answers(), [m.read_layer(layer_value(VERDICT_T02))], ITEMS)
    return "t02" not in merged["training_only"] and merged["test_only"]["t02"]["changes"]["0"]["verdict"] == "bad"


def check_sentence_once(m):
    return refused(lambda: m.merge(answers(), [m.read_layer(layer_value(dict(MISSED_T03, sentence="No such sentence here.")))], ITEMS), "not once")


# ---- the key: first pass by default, the approved layer labelled when asked ---------------------------------------

def record(*layers):
    return page.read_answers(answers(), TEXTS, VALUE, list(layers))


def check_labelled(m):
    """Every key addition the layer changes is labelled; his first pass's stay as they were; withdrawn ones listed; an
    approved missed error on the test side is listed by its sentence, labelled, and puts no wording in the key."""
    with review_as(m):
        r = record(m.read_layer(layer_value(MISSED_L01, MISSED_T03, dict(VERDICT_T02, approved="either"), WITHDRAW_T01, NOTE_T14)))
    ap = r["approved"]
    either = ap["key_additions_test_only"]["t02"]["tolerated"]
    gone = {g.get("text") for g in ap["withdrawn_from_the_key"]}
    return [t["from"] for t in either] == ["either"] and either[0].get("label") == review.LABEL and either[0].get("batches") == [1] \
        and with_word("t01", T01, "clearly") in gone and ap["errors_test_only"]["t03"][0]["label"] == review.LABEL \
        and all("label" not in a for a in ap["key_additions_test_only"]["t01"]["accept"]) \
        and any(g.get("label") == review.LABEL for g in ap["withdrawn_from_the_key"]) and "label" not in json.dumps(r["key_additions_test_only"]) \
        and [n["id"] for n in ap["notes"]] == ["t01", "t14"]


def check_default_first_pass(m):
    plain, with_layer = record(), record(layer(*ALL))
    return m.operator_key(with_layer, [])[0] == plain["key_additions_test_only"] == with_layer["key_additions_test_only"] \
        and m.operator_key(with_layer, [])[1] is None and "approved" not in plain


def check_layers_match(m):
    r = record(layer(*ALL))
    return refused(lambda: m.operator_key(r, [layer(*ALL, sha="b" * 64)]), "other layers") \
        and refused(lambda: m.operator_key(record(), [layer(*ALL)]), "holds no approved layer") \
        and m.operator_key(r, [layer(*ALL)])[0] == r["approved"]["key_additions_test_only"]


def check_score_both(m):
    """score --approved-layer reports the key with the layer and his first pass alone beside it; without the flag his
    first pass alone. The frozen key files are never written."""
    keys = {n: hashlib.sha256((oqs.HOME / n).read_bytes()).hexdigest() for n in ("planted.json", "planted_2.json")}
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        (t / "r.jsonl").write_text("".join(json.dumps(r) + "\n" for r in REPLIES), encoding="utf-8")
        (t / "l.json").write_text(json.dumps(layer_value(*ALL)), encoding="utf-8")
        (t / "rec.json").write_text(json.dumps(page.read_answers(answers(), TEXTS, VALUE, [review.load_layer(t / "l.json")])), encoding="utf-8")
        base = ["score", "--replies", str(t / "r.jsonl"), "--operator", str(t / "rec.json")]
        with contextlib.redirect_stdout(io.StringIO()):
            codes = [m.main(base + ["--approved-layer", str(t / "l.json"), "--out", str(t / "a.json")]), m.main(base + ["--out", str(t / "b.json")])]
        a, b = (json.loads((t / x).read_text(encoding="utf-8")) for x in ("a.json", "b.json"))
    same = {n: hashlib.sha256((oqs.HOME / n).read_bytes()).hexdigest() for n in ("planted.json", "planted_2.json")} == keys
    return codes == [0, 0] and review.LABEL in a["key"] and a["first_pass_only"]["key"] == b["key"] and "first_pass_only" not in b and same


# ---- the jury: his first pass alone, and no made-up ratings --------------------------------------------------------

def check_kappa_first_pass(m):
    return refused(lambda: m.score({}, [], {"t01": {"place": True, "label": review.LABEL}}), "first pass only") \
        and refused(lambda: m.score({}, [], {"t01": {"place": True}, "approved": {}}), "first pass only")


def jury_main(m, *more):
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        for n in ("r.jsonl", "v.jsonl", "l.json"):
            (t / n).write_text("", encoding="utf-8")
        (t / "rec.json").write_text(json.dumps(record()), encoding="utf-8")
        said = io.StringIO()
        code = None
        with contextlib.redirect_stdout(said):
            try:
                code = m.main(["score", "--replies", str(t / "r.jsonl"), "--verdicts", str(t / "v.jsonl"), "--out", str(t / "o.json"),
                               *[str(t / x) if x.endswith("json") else x for x in more]])
            except ValueError:
                pass            # no verdicts in these empty files: the figures stop after the line is printed
        return code, said.getvalue(), (t / "o.json").exists()


def check_kappa_flag(m):
    code, _said, wrote = jury_main(m, "--approved-layer", "l.json")
    return code == 2 and not wrote


def check_no_ratings(m):
    """No ratings in the jury's form (none given, or the v2 page's record, which has none): said so, kappa not computed."""
    return all(m.NO_RATINGS in jury_main(m, *more)[1] for more in ((), ("--ratings", "rec.json"))) \
        and m.NO_RATINGS == "no operator ratings in the jury's form: kappa not computable"


# ---- training rows ------------------------------------------------------------------------------------------------

def rows_of(m, *layers):
    value, left = m.build(answers(), REPLIES, "operator", layers=list(layers), cache=CACHE)
    return {r["id"]: r for r in value["rows"]}, value, left


def check_tagged(m):
    """The approved missed error on l01 is tagged in its row with batch and time; his own fix in the same row keeps his
    provenance, item by item, and the approved fixes are counted apart from his; his other rows keep theirs."""
    rows, value, _ = rows_of(m, layer(*ALL))
    r = rows["l01"]
    items = {x["key"]: x for x in r["items"]}
    return r["provenance"] == review.PROVENANCE == train_ask.APPROVED and list(items) == ["f0", "f%d" % L01] \
        and items["f0"] == {"key": "f0", "provenance": "operator", "written_by": "human"} \
        and items["f%d" % L01]["provenance"] == review.PROVENANCE and items["f%d" % L01]["batch"] == 1 \
        and items["f%d" % L01]["at"] == "2026-12-12 11:15 +0300" and r["his"] == {"missed": 1} and r["approved_fixes"] == 1 \
        and list(r)[:7] == ["id", "provenance", "written_by", "user", "target", "accepted", "his"] \
        and all(x["provenance"] == "operator" and x["written_by"] == "human" and "items" not in x for i, x in rows.items() if i != "l01") \
        and m.by_provenance(value["rows"]) == "rows by provenance: %s: 1; operator: %d; fixes: his first pass %d, approved 1" % (
            review.PROVENANCE, len(rows) - 1, len(MINE))


def check_source_sentence(m):
    """A restored planted fault: the target is the source sentence the item quotes, never the item's own wording."""
    rows, _, _ = rows_of(m, layer(*ALL))
    item = rows["l01"]["approved"][0]
    target = rows["l01"]["target"]
    proposed = oq.from_reply("l01", DOCS["l01"]["text"], target)[0]["proposed"]
    return " ".join(SOURCE.split()) in " ".join(proposed.split()) and FAULT["find"] not in proposed and item["target_from"] == "source sentence" \
        and item["source_match"] is True and item["source_url"] == DOCS["l01"]["source"]["url"] and item["fetched"] == DOCS["l01"]["source"]["fetched"]


def check_source_page(m):
    """A restored sentence that does not stand in the cached public source page is refused."""
    return refused(lambda: m.build(answers(), REPLIES, "operator", layers=[layer(*ALL)], cache=WRONG_CACHE), "does not stand in its public source")


def check_quote(m):
    return refused(lambda: m.build(answers(), REPLIES, "operator", layers=[layer(dict(MISSED_L01, issue="a word is missing"))], cache=CACHE),
                   "confirms 0 source sentences")


def check_no_planted(m):
    other = ITEMS["l01"]["sentences"][0]
    return refused(lambda: m.build(answers(), REPLIES, "operator", layers=[layer(dict(MISSED_L01, sentence=other))], cache=CACHE), "restores no planted fault")


def check_test_never_trained(m):
    """Approved items on test documents never make a training row: every row is of a training-side document, no id
    begins with t or u. The fixture holds an approved missed error restoring a planted fault on a test document he has
    not answered, which passes the side guard of the merge and every rule of a restored fault (its quotation, its
    source page): only the side filter keeps it out."""
    lay = layer(MISSED_L01, MISSED_TEST)
    merged, training = m.approved_answers(answers(), [lay], VALUE, CACHE)
    sides_ok = all(ITEMS[i]["side"] == "training" and not i.startswith(("t", "u")) for i in [*training, *merged["training_only"]])
    if not sides_ok:            # the t-row the side filter keeps out, seen before any later rule
        return False
    rows, _, _ = rows_of(m, lay)
    return all(ITEMS[i]["side"] == "training" and not i.startswith(("t", "u")) for i in rows) and "l01" in rows


def check_other_side(m):
    """An approved item on a training document whose answer also stands among the test answers is refused, the side
    filter left in."""
    bad = answers()
    bad["test_only"]["l01"] = bad["training_only"]["l01"]
    return refused(lambda: m.approved_answers(bad, [layer(MISSED_L01)], VALUE, CACHE), "filed on the other side")


def check_own_fix_kept(m):
    """An approved missed error on a sentence he already fixed never writes over his fix."""
    mine = answers()
    mine["training_only"]["l01"]["found"][str(L01)] = box(with_word("l01", L01, "indeed"))
    return refused(lambda: m.build(mine, REPLIES, "operator", layers=[layer(MISSED_L01)], cache=CACHE), "already holds his own fix")


def check_file_unapproved(m):
    """A row not tagged approved carries no approved items, no approved_fixes and no item tagged approved."""
    _rows, value, _ = rows_of(built, layer(*ALL))
    def bad(change):
        v = copy.deepcopy(value)
        r = next(x for x in v["rows"] if x["provenance"] == "operator")
        change(r)
        v["sha256"] = train_ask.digest(v)
        return v
    return all(refused(lambda c=c: m.check_file(bad(c), PROMPTS), "carries approved items") for c in (
        lambda r: r.update(items=[{"key": "f0", "provenance": "operator", "written_by": "human"}]),
        lambda r: r.update(approved_fixes=0), lambda r: r.update(approved=[]),
        lambda r: r.update(his={"missed": 1, "note": train_ask.APPROVED})))


def run_build(module_path, folder, *more):
    """The build's command line from one version of the file: (exit code, what it printed, the file's bytes)."""
    spec = importlib.util.spec_from_file_location("built_at", module_path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    out = folder / ("o%d.json" % len(list(folder.glob("o*.json"))))
    said = io.StringIO()
    with contextlib.redirect_stdout(said):
        code = m.main(["build", "--answers", str(folder / "a.json"), "--replies", str(folder / "r.jsonl"), "--provenance", "operator",
                       "--out", str(out), *more])
    return code, said.getvalue(), out.read_bytes() if out.exists() else None


def check_unchanged_without_flag(m):
    """Without --approved-layer the build prints and writes byte for byte what it did before the review layers; with it,
    the count of rows by provenance is printed."""
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        (t / "a.json").write_text(json.dumps(answers()), encoding="utf-8")
        (t / "r.jsonl").write_text("".join(json.dumps(r) + "\n" for r in REPLIES), encoding="utf-8")
        old = subprocess.run(["git", "show", "%s:tools/output_quality_train.py" % BEFORE_LAYERS], cwd=HERE, capture_output=True, check=True).stdout
        (t / "before.py").write_bytes(old)
        (t / "now.py").write_text(m.SOURCE_TEXT, encoding="utf-8")
        (t / "l.json").write_text(json.dumps(layer_value(*ALL)), encoding="utf-8")
        sys.path.insert(0, str(HERE))
        before, now = run_build(t / "before.py", t), run_build(t / "now.py", t)
        flagged = run_build(t / "now.py", t, "--approved-layer", str(t / "l.json"), "--source-cache", str(CACHE))
    return before[0] == now[0] == 0 and before == now and "rows by provenance" not in now[1] and "rows by provenance" in flagged[1]


def tampered(change):
    _rows, value, _ = rows_of(built, layer(*ALL))
    bad = copy.deepcopy(value)
    for r in bad["rows"]:
        if r["id"] == "l01":
            change(r)
    bad["sha256"] = train_ask.digest(bad)
    return value, bad


def approved_item(r):
    return next(x for x in r["items"] if x["provenance"] == train_ask.APPROVED)


def check_file_tag(m):
    value, bad = tampered(lambda r: [approved_item(r).pop(k) for k in ("batch", "at")])
    m.check_file(value, PROMPTS)
    return refused(lambda: m.check_file(bad, PROMPTS), "without its batch and time")


def check_file_items(m):
    """Each item of an approved row names its own provenance, one the file knows."""
    _value, bad = tampered(lambda r: r["items"][0].update(provenance="claude"))
    _value, none = tampered(lambda r: r.pop("items"))
    return refused(lambda: m.check_file(bad, PROMPTS), "without its items' provenance") and refused(lambda: m.check_file(none, PROMPTS), "without its items' provenance")


def check_file_fixes(m):
    _value, bad = tampered(lambda r: r.update(approved_fixes=0))
    return refused(lambda: m.check_file(bad, PROMPTS), "not counted apart")


def check_file_source(m):
    _value, bad = tampered(lambda r: approved_item(r).update(source_match=False))
    return refused(lambda: m.check_file(bad, PROMPTS), "not found in its source")


# ---- D-1501: replies on his errors on training-side documents ------------------------------------------------------

def check_errors_report(m):
    """His errors on training-side documents alone, the approved one labelled; a reply that writes his fix counts as
    fixed; no test document is read, small and indicative."""
    it, answer = ITEMS["l02"], answers()["training_only"]["l02"]
    raws = {i: "ANSWER: no change" for i in DOCS}
    raws["l02"] = page.built_pair(page.oqs_text(it), it, answer)[0]
    got = m.errors_report(answers(), [layer(*ALL)], TEXTS, raws)
    by = got["by_source"]
    return got["label"] == review.SMALL and not any(r["id"].startswith(("t", "u")) for r in got["rows"]) \
        and by[review.LABEL]["errors"] == 1 and by["first pass"]["errors"] == len(MINE) \
        and [r["fixed"] for r in got["rows"] if r["id"] == "l02"] == [True] and got["all"]["fixed"] == 1


def check_skip_answered(m):
    """An approved missed error on a document whose missed screen he skipped (D-1499) answers that screen: the skip goes,
    and the merged answer is one the page's reader takes."""
    a = answers()
    a["training_only"]["l01"] = {"missed_skipped": {"reason": "unsure"}}
    merged, _ = m.approved_answers(a, [layer(MISSED_L01)], VALUE)
    page.read_answers(merged, TEXTS, VALUE)
    return merged["training_only"]["l01"]["missed"] == "yes" and "missed_skipped" not in merged["training_only"]["l01"]



# ---- the fixes after the separate check (NO-GO on 1185b8d8) --------------------------------------------------------

def merged_one(m, item, a=None):
    """The one applied entry the review layer's merge makes of a single item, on `a` (default his first pass)."""
    merged, applied = m.merge(a or answers(), [m.read_layer(layer_value(item))], ITEMS)
    return merged, applied[item["id"]][0]


def check_better_needs_text(m):
    """A better verdict with no wording is refused; with its wording it is applied."""
    _merged, done = merged_one(m, dict(VERDICT_T02, approved="better", text="Some other wording of the same change."))
    return done["key"] == "c0" and refused(lambda: merged_one(m, dict(VERDICT_T02, approved="better")), "a better verdict with no wording")


def check_no_change_noop(m):
    """no_change is recorded as a no-op kind (noop), keyless, his rating standing, never a silent note."""
    merged, done = merged_one(m, dict(VERDICT_T02, approved="no_change"))
    return done.get("noop") == "no_change" and done["key"] is None and merged["test_only"]["t02"]["changes"]["0"] == answers()["test_only"]["t02"]["changes"]["0"]


def check_part_once(m):
    """A part of a sentence is taken only where it stands once in the whole document: not in two sentences, not twice in one."""
    it = {"id": "x", "sentences": ["The red fox ran home.", "A red fox slept.", "The blue blue bird sang."]}
    return m.sentence_of(it, "ran home") == 0 and m.sentence_of(it, "A red fox slept.") == 1 \
        and refused(lambda: m.sentence_of(it, "red fox"), "not once") and refused(lambda: m.sentence_of(it, "blue"), "not once")


def check_skip_reason(m):
    """His skipped screen is named by its reason; one with no reason is refused, never read as skipped/None."""
    ok = answers()
    ok["test_only"]["t02"]["changes"]["0"] = {"skipped": {"reason": "unsure"}}
    bad = answers()
    bad["test_only"]["t02"]["changes"]["0"] = {"skipped": {}}
    _m, done = merged_one(m, dict(VERDICT_T02, first_pass="skipped/unsure"), ok)
    return done["was"] == "skipped/unsure" and refused(lambda: merged_one(m, dict(VERDICT_T02, first_pass="skipped/None"), bad), "carries no reason")


def check_resolved_no_keyword(m):
    """An issue text that begins with "no " answers no skipped screen (WORDS-A: no keyword decision): his answer stays
    as it was and the item is listed as needing an explicit field."""
    a = answers()
    a["training_only"]["l03"] = {"missed_skipped": {"reason": "unsure"}}
    merged, done = merged_one(m, {"id": "l03", "kind": "skipped_resolved", "issue": "no missed error in this one"}, a)
    return merged["training_only"]["l03"] == {"missed_skipped": {"reason": "unsure"}} and done["key"] is None \
        and done["needs_explicit_field"] == "missed_none"


def check_amend_same_place(m):
    """An amendment and the batch's own item on the same place are refused; on different places both are read."""
    other = m.read_layer(layer_value(VERDICT_T02, amendments_to_earlier_batches=[WITHDRAW_T01]))
    return [x["kind"] for x in other["items"]] == ["found_withdrawn", "verdict"] and refused(
        lambda: m.read_layer(layer_value(VERDICT_T02, amendments_to_earlier_batches=[dict(VERDICT_T02, approved="either")])), "name the same place")


CLAUDE_WORDS = "Claude's own invented wording of this change, never to be trained on."
ONE_L03 = [dict(r, text=one_change("l03")) if r["id"] == "l03" else r for r in REPLIES]
TEXTS2 = {r["id"]: r["text"] for r in ONE_L03}
VALUE2 = page.page_value(TEXTS2)
SET2 = page.set_id(VALUE2)


def answers2():
    a = answers()
    a["set"] = SET2
    a["training_only"]["l03"] = {"changes": {"0": {"verdict": "good", "reason": "right"}}, "missed": "no"}
    return a


def check_approved_claude_text_target(m):
    """G-20261212-1122, D-1554: a better verdict's `text` from an approved layer (Claude-suggested, approved by him) on a
    training document is a training target, its row and its item tagged review.PROVENANCE with batch and time."""
    item = {"id": "l03", "kind": "verdict", "change": 0, "approved": "better", "first_pass": "good/right", "text": CLAUDE_WORDS, "why": "x"}
    lay = review.read_layer(layer_value(item, set=SET2))
    value, _left = m.build(answers2(), ONE_L03, "operator", layers=[lay], cache=CACHE)
    _merged, applied = m.approved_answers(answers2(), [lay], VALUE2, CACHE)
    row = next(r for r in value["rows"] if r["id"] == "l03")
    got = [x for x in row["items"] if x["key"] == "c0"]
    return CLAUDE_WORDS in row["target"] and row["provenance"] == review.PROVENANCE \
        and row["written_by"] == train_ask.APPROVED and len(got) == 1 and got[0]["provenance"] == review.PROVENANCE \
        and got[0]["batch"] == 1 and got[0]["at"] == "2026-12-12 11:15 +0300" and applied["l03"][0]["key"] == "c0" \
        and not row["his"] and row["approved_fixes"] == 0


def check_claude_text_test_side(m):
    """Claude's approved wording on a TEST document never reaches a training row or a training item, in any row."""
    item = {"id": "t02", "kind": "verdict", "change": 0, "approved": "better", "first_pass": "good/right", "text": CLAUDE_WORDS, "why": "x"}
    lay = layer(item)
    rows, value, _ = rows_of(m, lay)
    _merged, training = m.approved_answers(answers(), [lay], VALUE, CACHE)
    return CLAUDE_WORDS not in json.dumps(value, ensure_ascii=False) and "t02" not in training and "t02" not in rows


UNAPPROVED = "Claude's wording that he did not approve, never trained on."


def check_unapproved_claude_text(m):
    """Claude text with no approval of his never appears in training: an item the layer lists as not approved is a note
    (its issue text stays out of every row), and wording on a verdict that is not a better one is refused."""
    item = {"id": "l03", "kind": "verdict", "change": 0, "approved": "better", "first_pass": "good/right", "text": CLAUDE_WORDS, "why": "x"}
    lay = review.read_layer(layer_value(item, set=SET2, uncertain_not_approved=[{"id": "l03", "issue": UNAPPROVED}]))
    value, _left = built.build(answers2(), ONE_L03, "operator", layers=[lay], cache=CACHE)
    either = dict(EITHER_L03, text=UNAPPROVED)
    return UNAPPROVED not in json.dumps(value, ensure_ascii=False) and [n["issue"] for n in lay["notes"]] == [UNAPPROVED] \
        and refused(lambda: m.read_layer(layer_value(either, set=SET2)), "fields it does not have")


def batch_layer(batch, *items, **top):
    return review.read_layer(layer_value(*items, set=SET2, batch=batch,
                                         _export={"source": "page db tier0/review-claude-batch%d version 1" % batch, "at": "2026-12-12T11:53+03:00"}, **top))


BETTER_L03 = {"id": "l03", "kind": "verdict", "change": 0, "approved": "better", "first_pass": "good/right", "text": CLAUDE_WORDS, "why": "x"}
EITHER_L03 = {"id": "l03", "kind": "verdict", "change": 0, "approved": "either", "first_pass": "good/right", "reason_approved": "partly", "why": "y"}


def check_last_item_per_key(m):
    """A better wording later replaced on the same change by another layer or an amendment (either) is no target: only the
    last item per key stands, in either order; the reverse order (either, then better) is a target."""
    better, either = {"key": "c0", "kind": "verdict", "now": "better"}, {"key": "c0", "kind": "verdict", "now": "either"}
    if m.makes_row({}, 0, [better, either]) or not m.makes_row({}, 0, [either, better]) or not m.makes_row({}, 0, [better]) or m.makes_row({}, 0, []):
        return False
    for lays, trained in (([batch_layer(1, BETTER_L03), batch_layer(2, EITHER_L03)], False),
                          ([batch_layer(1, EITHER_L03), batch_layer(2, BETTER_L03)], True),
                          ([batch_layer(1, BETTER_L03), batch_layer(2, amendments_to_earlier_batches=[EITHER_L03])], False)):
        value, _ = m.build(answers2(), ONE_L03, "operator", layers=lays, cache=CACHE)
        row = {r["id"]: r for r in value["rows"]}["l03"]
        if (CLAUDE_WORDS in row["target"]) != trained or [x["batch"] for x in row["approved"]] != [2]:
            return False
    return True


def check_skipped_missed_no_row(m):
    """A training document whose missed question is skipped stays out of the rows even with an approved better wording."""
    a = answers2()
    a["training_only"]["l03"] = {"changes": {"0": {"verdict": "good", "reason": "right"}}, page.MISSED_SKIP: {"reason": "unsure"}}
    lay = batch_layer(1, BETTER_L03)
    kept = built.page
    built.page = m
    try:
        value, left = built.build(a, ONE_L03, "operator", layers=[lay], cache=CACHE)
    finally:
        built.page = kept
    return "l03" not in {r["id"] for r in value["rows"]} and CLAUDE_WORDS not in json.dumps(value, ensure_ascii=False) \
        and any(x["id"] == "l03" for x in left)


def check_wording_row_status(m):
    """The operator build lists each standing better wording with its row status; the headline counts only those in a row."""
    lay = batch_layer(1, BETTER_L03)
    done = m.build(answers2(), [lay], ONE_L03, jury_fixture(), CACHE)
    skipped = answers2()
    skipped["training_only"]["l03"] = {"changes": {"0": {"verdict": "good", "reason": "right"}}, page.MISSED_SKIP: {"reason": "unsure"}}
    out = m.build(skipped, [lay], ONE_L03, jury_fixture(), CACHE)
    c, k = done["training_counts"], out["training_counts"]
    replaced = m.build(answers2(), [batch_layer(1, BETTER_L03), batch_layer(2, EITHER_L03)], ONE_L03, jury_fixture(), CACHE)
    return replaced["approved_claude_text_targets"] == [] and [x["row_status"] for x in done["approved_claude_text_targets"]] == ["in a row"] and c["approved_wording_targets_in_rows"] == 1 \
        and c["approved_wording_targets_left_out"] == 0 \
        and [x["row_status"].split(":")[0] for x in out["approved_claude_text_targets"]] == ["left out"] \
        and k["approved_wording_targets_in_rows"] == 0 and k["approved_wording_targets_left_out"] == 1


def check_clash_change_level(m):
    """An amendment verdict and a batch reason_fix on one change of one document are one place: refused. Another change is fine."""
    fix = {"id": "t02", "kind": "reason_fix", "change": 0, "reason_approved": "partly"}
    amend = dict(VERDICT_T02, approved="either", reason_approved="right")
    other = dict(fix, change=1)
    m.read_layer(layer_value(other, amendments_to_earlier_batches=[amend]))
    return refused(lambda: m.read_layer(layer_value(fix, amendments_to_earlier_batches=[amend])), "name the same place")



def jury_fixture():
    return {"jurors": ["j1"], "unreadable": [], "unchanged": [], "juror_rows": {"j1": {}}}


def check_build_test_side(m):
    """A test-side approved item that reaches the training items (the side filter of the training build taken out in a
    copy of it) is refused by the operator build."""
    kept = m.train
    try:
        m.train = fresh(B, 'training = {i: xs for i, xs in applied.items() if items[i]["side"] == "training"}', "training = dict(applied)")
        return refused(lambda: m.build(answers(), [layer(MISSED_L01, MISSED_TEST)], REPLIES, jury_fixture(), CACHE),
                       "a test-side item among the training items")
    finally:
        m.train = kept


def check_build_runs(m):
    """The same build with the filter in: it runs, and no row is a test document's."""
    got = m.build(answers(), [layer(MISSED_L01, MISSED_TEST)], REPLIES, jury_fixture(), CACHE)
    return got["training_counts"]["rows"] > 0 and all(not r["id"].startswith(("t", "u")) for r in got["training"]["rows"])


def check_rows_test_side(m):
    """A training row of a test document, and an approved item in a row that no layer applied on that document, are refused."""
    train_ids, test_ids = {"l01"}, {"t01"}
    good = [{"id": "l01", "approved": [{"key": "f1"}]}]
    applied = {"l01": [{"key": "f1"}]}
    m.no_test_side_rows(good, applied, train_ids, test_ids)
    return refused(lambda: m.no_test_side_rows([{"id": "t01", "approved": []}], applied, train_ids, test_ids), "test-side or unknown document") \
        and refused(lambda: m.no_test_side_rows([{"id": "l01", "approved": [{"key": "f9"}]}], applied, train_ids, test_ids), "no layer applied")


def check_out_dir(m):
    """The products are never written inside benchmark/: a refusal before anything is read or made."""
    inside = m.oqs.ROOT / "benchmark" / "baselines" / "x_build_never"
    said = io.StringIO()
    with contextlib.redirect_stdout(said):
        code = m.main(["--answers", "a.json", "--layer", "l.json", "--replies", "r.jsonl", "--jury", "j.json", "--out-dir", str(inside)])
    with tempfile.TemporaryDirectory() as t:
        m.outside_benchmark(Path(t) / "out")
    return code == 2 and "inside benchmark/" in said.getvalue() and not inside.exists()


def check_usable_narrow(m):
    """A refused item is listed with its refusal; a programming error in an item (a TypeError) is never swallowed."""
    bad = dict(VERDICT_T02, first_pass="bad/right")
    kept, out = m.usable_layers(answers(), [review.read_layer(layer_value(bad, WITHDRAW_T01))], VALUE, None)
    broken = review.read_layer(layer_value(VERDICT_T02))
    broken["items"][0]["change"] = "zero"
    try:
        m.usable_layers(answers(), [broken], VALUE, None)
    except TypeError:
        raised = True
    else:
        raised = False
    return [x["id"] for x in out] == ["t02"] and [x["kind"] for x in kept[0]["items"]] == ["found_withdrawn"] and raised


def check_kinds_pass(m):
    """A row carrying a reason_fix and one carrying a skipped_resolved item pass the training file's kind check; an unknown kind does not."""
    def with_kind(kind):
        def change(r):
            approved_item(r).update(kind=kind)
            r["approved_fixes"] = 0
        return tampered(change)[1]
    for kind in ("reason_fix", "skipped_resolved"):
        m.check_file(with_kind(kind), PROMPTS)
    return refused(lambda: m.check_file(with_kind("made_up"), PROMPTS), "without its batch and time")

R, P, S, J, B, T = "output_quality_review", "output_quality_page", "output_quality_set", "output_quality_jury", "output_quality_train", "train_ask"
OB = "output_quality_operator_build"
CHECKS = [
    ("the export's shapes read alike", check_shapes, R, 'value = json.loads(value["json"])', "value = {}"),
    ("the layer's schema", check_schema, R, 'need(isinstance(value, dict) and value.get("schema") == SCHEMA,', "need(isinstance(value, dict),"),
    ("an unknown layer field is refused", check_unknown_top, R, "need(not set(value) - TOP,", "need(True,"),
    ("an unknown kind is refused", check_unknown_kind, R, 'need(isinstance(x, dict) and x.get("kind") in FIELDS,', "need(isinstance(x, dict),"),
    ("an unknown item field is refused", check_unknown_item_field, R, "need(not set(x) - must - may,", "need(True,"),
    ("a missing item field is refused", check_missing_field, R, "need(must <= set(x),", "need(True,"),
    ("one approval time", check_time, R, "need(len(got) == 1,", "need(True,"),
    ("his first pass is never a layer", check_not_first_pass, R, "need(m is not None and int(m.group(1)) == batch,", "need(True,"),
    ("an uncertain item is a note, never applied", check_uncertain, R, "notes.append(dict(x, batch=batch, approved=False))", "pass"),
    ("his first pass is never changed", check_first_untouched, R, "out = copy.deepcopy(answers)", "out = answers"),
    ("a verdict made on his own first pass", check_verdict, R, 'need(x["first_pass"] == gave,', "need(True,"),
    ("a withdrawal takes his answer away whole", check_withdraw, R, 'answer["found"][n] = None', "pass"),
    ("a layer of another page", check_other_page, R, 'need(layer["set"] == answers.get("set"),', "need(True,"),
    ("two layers of one batch", check_two_batches, R, "need(len(set(batches)) == len(batches),", "need(True,"),
    ("an item goes to its document's side", check_side, R, 'side = out.setdefault(it["side"] + "_only", {})', 'side = out.setdefault("training_only", {})'),
    ("a missed error's sentence stands once", check_sentence_once, R, "need(len(hits) == 1,", "need(True,"),
    ("every approved change labelled", check_labelled, R, "dict(a, label=LABEL, batches=batches) if a not in", "a if a not in"),
    ("his first pass is the default key", check_default_first_pass, S, "    if not layers:\n        return record[", "    if False:\n        return record["),
    ("the layers scored are the record's", check_layers_match, S, 'if sorted(l["sha256"] for l in block["layers"]) != sorted(l["sha256"] for l in layers):', "if False:"),
    ("both readings reported, the frozen key unwritten", check_score_both, S, "        if approved is not None:\n            # Both", "        if False:\n            # Both"),
    ("the jury's agreement reads his first pass alone", check_kappa_first_pass, J, "        review.first_pass_only(ratings)\n", "        pass\n"),
    ("the jury refuses an approved layer", check_kappa_flag, J, "        if a.approved_layer:\n", "        if False:\n"),
    ("no ratings in the jury's form: said so", check_no_ratings, J, "            print(NO_RATINGS)\n", "            pass\n"),
    ("approved rows tagged with batch and time", check_tagged, B, '        if any(x.get("key") for x in mine):\n', "        if False:\n"),
    ("each item keeps its own provenance", check_tagged, B, 'own = his_own(it, his, p["fixed"], {x["key"] for x in mine if x.get("key")})', 'own = his_own(it, his, p["fixed"])'),
    ("a restored planted fault: the source sentence", check_source_sentence, B, 'answer.setdefault("found", {})[str(n)] = {"text": source,',
     'answer.setdefault("found", {})[str(n) + "x"] = {"text": source,'),
    ("the source sentence is the one the item quotes", check_quote, B, "need(len(fits) == 1,", "need(True,"),
    ("an approved missed error restores a planted fault", check_no_planted, B, "need(faults,", "need(True,"),
    ("without the flag, the build's bytes unchanged", check_unchanged_without_flag, B, "    if layers:\n        print(by_provenance(", "    if True:\n        print(by_provenance("),
    ("a restored sentence stands in its cached public source", check_source_page, B, 'need(x["source_match"],', "need(True,"),
    ("a test document never a training row (the side filter)", check_test_never_trained, B,
     'training = {i: xs for i, xs in applied.items() if items[i]["side"] == "training"}', "training = dict(applied)"),
    ("an approved item filed on the other side", check_other_side, B,
     'and not set(training) & set(merged.get("test_only") or {}), "an approved item filed on the other side")',
     ', "an approved item filed on the other side")'),
    ("an approved missed error never writes over his fix", check_own_fix_kept, B,
     'need(not (answer.get("found") or {}).get(str(n)),', "need(True,"),
    ("a row not tagged approved carries no approved items", check_file_unapproved, T,
     'need(not {"items", "approved", "approved_fixes"} & set(r) and APPROVED not in json.dumps(r, ensure_ascii=False),', "need(True,"),
    ("the training file holds an approved item to its batch and time", check_file_tag, T,
     'need(mine and all(isinstance(x.get("batch"), int) and x.get("at") not in (None, "")', 'need(mine and all(True'),
    ("each item of an approved row names its provenance", check_file_items, T,
     'need(r["written_by"] == APPROVED and isinstance(items, list) and items and all(', 'need(True or all('),
    ("the approved fixes counted apart in the file", check_file_fixes, T, 'need(r.get("approved_fixes") ==', "need(True or r.get(\"approved_fixes\") =="),
    ("a source sentence in the file was found in its source", check_file_source, T,
     'need(all(x.get("source_match") is True and', "need(True or all(x.get(\"source_match\") is True and"),
    ("D-1501: training-side errors alone", check_errors_report, R, 'if i.startswith(HELD_OUT_IDS) or items[i]["side"] != "training":', "if False:"),
    ("an approved missed error replaces his skip", check_skip_answered, B, "            answer.pop(page.MISSED_SKIP, None)", "            pass"),
    ("a better verdict with no wording is refused", check_better_needs_text, R, 'need(x["approved"] != "better" or "text" in x,', "need(True,"),
    ("no_change is a recorded no-op", check_no_change_noop, R, 'now="no_change", noop="no_change")', 'now="no_change")'),
    ("a part of a sentence is taken only where it stands once", check_part_once, R,
     'for _ in range(" ".join(s.split()).count(want))]', ' if want in " ".join(s.split())]'),
    ("a skipped screen has its reason", check_skip_reason, R,
     'need(text(why_skipped), "%s: change %s: his skipped screen carries no reason" % (doc, n))\n                    gave = "skipped/" + why_skipped',
     'gave = "skipped/" + str(why_skipped)'),
    ("a resolved skip is no keyword decision (WORDS-A)", check_resolved_no_keyword, R,
     'done.update(key=None, needs_explicit_field="missed_none",\n                            resolved_missed="not changed: the layer item has no declared field that says no error was missed")',
     'if x["issue"].lower().startswith("no "):\n                    answer.pop("missed_skipped", None)\n                    answer["missed"] = "no"\n                done.update(key=None, needs_explicit_field="missed_none")'),
    ("an amendment and an item on one place are refused", check_amend_same_place, R, 'need(not set(places(items)) & set(places(amends)),', "need(True or not set(places(items)) & set(places(amends)),"),
    ("G-20261212-1122: approved Claude text on a training document is a target, tagged", check_approved_claude_text_target, B,
     '                standing = last.get(x.get("key")) is x\n',
     '                standing = last.get(x.get("key")) is x\n                x["key"] = None if x.get("now") == "better" else x.get("key")\n'),
    ("only the last item per change counts as a wording", check_last_item_per_key, B,
     'for x in last_per_key(mine).values())   # D-1554: the last item per key', 'for x in mine)   # D-1554'),
    ("a document with its missed question skipped stays out of the rows", check_skipped_missed_no_row, "output_quality_page",
     'if finished and answer.get("missed") not in ("no", "yes"):', "if False:"),
    ("the build lists a better wording with its row status", check_wording_row_status, OB,
     '"row_status": "in a row" if i in in_rows else "left out: " + no_row.get(i, "no row")}', '"row_status": "in a row"}'),
    ("the build lists only the standing better wording", check_wording_row_status, OB,
     'for x in train.last_per_key(xs).values() if x["kind"] == "verdict" and x.get("now") == "better"]', 'for x in xs if x["kind"] == "verdict" and x.get("now") == "better"]'),
    ("Claude text on a test document never trains", check_claude_text_test_side, B,
     'training = {i: xs for i, xs in applied.items() if items[i]["side"] == "training"}', "training = dict(applied)"),
    ("unapproved Claude text never trains", check_unapproved_claude_text, R, 'may = may - {"text"}        # his words only where the verdict is better', 'may = may'),
    ("a test-side item among the training items is refused", check_build_test_side, OB,
     'need(set(applied) <= train_ids and not any(i.startswith(review.HELD_OUT_IDS) for i in applied),', "need(True,"),
    ("the operator build runs with the side filter in", check_build_runs, OB,
     'need(set(applied) <= train_ids and not any(i.startswith(review.HELD_OUT_IDS) for i in applied),', "need(False,"),
    ("a training row of a test document is refused", check_rows_test_side, OB,
     'need(r["id"] in train_ids and r["id"] not in test_ids and not r["id"].startswith(review.HELD_OUT_IDS),', "need(True,"),
    ("an approved row item is one a layer applied there", check_rows_test_side, OB,
     'need(all(x.get("key") in keys for x in r.get("approved", [])),', "need(True,"),
    ("nothing is written inside benchmark/", check_out_dir, OB, "    need(not inside,", "    need(True,"),
    ("only refusals of an item are listed", check_usable_narrow, OB,
     "except (review.Refused, train.train_ask.Refused, ogl.Refused) as exc:", "except (review.Refused, train.train_ask.Refused, ogl.Refused, ValueError, KeyError, TypeError) as exc:"),
    ("reason_fix and skipped_resolved rows pass the file check", check_kinds_pass, T,
     'APPROVED_KINDS = ("missed", "verdict", "found_withdrawn", "reason_fix", "skipped_resolved")', 'APPROVED_KINDS = ("missed", "verdict", "found_withdrawn")'),
    ("an amendment verdict and a batch reason_fix on one change clash", check_clash_change_level, R,
     '"change" if x["kind"] in CHANGE_LEVEL else x["kind"]', 'x["kind"]'),
]


def main():
    results = []
    for name, check, module, old, new in CHECKS:
        for changed in (False, True):
            try:
                m = fresh(module, old, new) if changed else fresh(module)
                path = next(p / (module + ".py") for p in (HERE, HERE / "runpod_jobs") if (p / (module + ".py")).is_file())
                m.SOURCE_TEXT = path.read_text(encoding="utf-8").replace(old, new) if changed else path.read_text(encoding="utf-8")
                with (review_as(m) if module == R else contextlib.nullcontext()):
                    got = bool(check(m))
            except (Exception, SystemExit) as exc:  # noqa: BLE001 - with its rule out a check may crash; that is no pass
                got = False
                print("%s '%s': %s: %s" % ("with the rule taken out," if changed else "AS BUILT", name, type(exc).__name__, exc))
            results.append((name + (": fails with the rule taken out" if changed else ""), got != changed))
    for name, ok in results:
        if not ok:
            print("FAIL " + name)
    bad = sum(not ok for _n, ok in results)
    print("%d of %d checks pass" % (len(results) - bad, len(results)))
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
