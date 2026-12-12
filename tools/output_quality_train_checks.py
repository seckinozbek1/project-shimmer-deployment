#!/usr/bin/env python3
"""Executed proofs of the small training run (output_quality_train.py, train_ask.py, rp_train.py): invented fixes, a toy
model on this computer's processor, no network, no real answer.

    py -3.12 -X utf8 tools/output_quality_train_checks.py

Every check passes as built and fails with its one rule taken out of the source.
"""
from __future__ import annotations

import contextlib
import copy
import hashlib
import io
import json
import math
import os
import sys
import tempfile
import types
from pathlib import Path

os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
sys.path.insert(0, str(Path(__file__).resolve().parent))
from output_quality_checks import fresh  # noqa: E402
import output_quality_dummy as dummy  # noqa: E402
import output_quality_page as page  # noqa: E402
import output_quality_set as oqs  # noqa: E402
import output_quality_train as built  # noqa: E402
import train_ask  # noqa: E402
import torch  # noqa: E402

PROMPTS = oqs.prompts_value("all")
REPLIES = [dict(id=p["id"], text="ANSWER: no change", user_sha256=p["user_sha256"], rendered_sha256="r", max_new_tokens=9) for p in PROMPTS["prompts"]]
TEXTS = {r["id"]: r["text"] for r in REPLIES}
DOCS = {d["id"]: d for d in oqs.documents()}
MINE = [i for i, d in DOCS.items() if d["split"] == "training"]
ITEMS = {c["id"]: c for c in page.page_value(TEXTS)["items"]}


def found(i, alt="indeed", **box):
    """An invented fix of a missed error in a training document's first sentence, as the page writes it."""
    words = ITEMS[i]["sentences"][0].split()
    return {"0": dict({"text": " ".join(words[:-1] + [alt + " " + words[-1]]), "also": [], "kinds": []}, **box)}


def fix(i, **box):
    return {"missed": "yes", "found": found(i, **box)}


def answers(n=20, **changed):
    training = {i: fix(i) for i in MINE[:n]}
    training[MINE[0]] = {"missed": "no"}
    training.update(changed)
    return {"schema": page.ANSWERS_SCHEMA, "set": page.set_id(page.page_value(TEXTS)), "test_only": {}, "training_only": training}


def stops(act, why):
    """The act is refused, for this reason."""
    try:
        act()
    except SystemExit as exc:
        return why in str(exc)
    return False


def raises(act, why):
    try:
        act()
    except ValueError as exc:
        return why in str(exc)
    return False


# ---- the data ---------------------------------------------------------------------------------------------------

def check_build(m):
    value, left = m.build(answers(l03=fix("l03", alt='"quoted"')), REPLIES, "operator")
    rows = {r["id"]: r for r in value["rows"]}
    asked = {p["id"]: p["user"] for p in PROMPTS["prompts"]}
    return [x["id"] for x in left] == ["l03"] and len(rows) == 19 and sum(r["held_aside"] for r in rows.values()) == 3 \
        and all(r["user"] == asked[i] and r["target"].startswith(("CHANGE: ", "ANSWER: no")) for i, r in rows.items()) \
        and rows[MINE[0]]["his"] == {"no_change": 1} and rows["l02"]["his"] == {"missed": 1} and "19 pairs" in m.lengths(value, None)[0]


def check_provenance(m):
    """Answers that are not the operator's: by the caller's word, by a box's own mark, or a made-up set's mark on the real one."""
    return stops(lambda: m.build(answers(), REPLIES, "assistant"), "not operator") \
        and stops(lambda: m.build(answers(), REPLIES, "claude"), "not operator") \
        and stops(lambda: m.build(answers(), REPLIES, "dummy"), "not operator") \
        and stops(lambda: m.build(answers(l04=fix("l04", provenance="assistant")), REPLIES, "operator"), "l04: its provenance is assistant")


def check_claude(m):
    """Text a Claude model wrote, marked on one row: the training file's own rule stops it."""
    value, _ = built.build(answers(), REPLIES, "operator")
    return stops(lambda: m.check_file(whole(value, 3, written_by="claude"), PROMPTS), "not written by a human")


def check_claude_travels(m):
    return stops(lambda: m.build(answers(l04=fix("l04", written_by="claude")), REPLIES, "operator"), "not written by a human")


def pair(i, his=None, **kw):
    his = his or fix(i)
    return dict({"id": i, "bad": "x", "fixed": page.built_pair(page.oqs_text(ITEMS[i]), ITEMS[i], his)[0], "his_words": his}, **kw)


def check_test_document(m):
    """A test document's id is refused here, whatever comes before."""
    return stops(lambda: m.operator_rows([pair("t04", his=fix("l01"))], "operator", ITEMS), "not a training document")


def check_test_side(m):
    """An answer on a test document filed with the training ones is refused by the page's reader, which build reads through."""
    return raises(lambda: m.read_answers(answers(t04=fix("l01")), TEXTS, m.page_value(TEXTS)), "not of that side") \
        and raises(lambda: built.build(answers(t04=fix("l01")), REPLIES, "operator"), "not of that side")


def check_his_reply(m):
    return stops(lambda: m.operator_rows([pair("l01", fixed="ANSWER: no change")], "operator", ITEMS), "not the reply his words give")


def check_model_reply(m):
    p = pair("l01")
    return stops(lambda: m.operator_rows([dict(p, bad=p["fixed"])], "operator", ITEMS), "the model's own reply")


# One training document with two changes of the model's, the page's form: the first rated "better" with his wording and a
# "Bu da olur" alternative, the second "either".
TWO = 'CHANGE: "%s" -> "%s"\nREASON: one.\nCHANGE: "%s" -> "%s"\nREASON: two.\nANSWER: edit'


def two_changes():
    """(replies, the page's item, the words of each change) on l05: two words that stand once, in two sentences."""
    it = ITEMS["l05"]
    text = page.oqs_text(it)
    picked = []
    for n in (0, 1):
        a, b = it["spans"][n]
        picked.append(next(w for w in text[a:b].split() if w.isalpha() and len(w) > 3 and text.count(w) == 1
                           and w not in " ".join(picked)))
    raw = TWO % (picked[0], picked[0].upper(), picked[1], picked[1].upper())
    replies = [dict(r, text=raw) if r["id"] == "l05" else r for r in REPLIES]
    return replies, picked


def two_answers(replies, first, second):
    texts = {r["id"]: r["text"] for r in replies}
    value = page.page_value(texts)
    return dict(answers(), set=page.set_id(value), training_only=dict(answers()["training_only"], l05={
        "changes": {"0": first, "1": second}, "missed": "no"})), {c["id"]: c for c in value["items"]}["l05"]


def check_alternatives(m):
    """His wording is the target; his alternative and the "either" change are each one accepted reply, never trained on."""
    replies, (w0, _w1) = two_changes()
    it = two_answers(replies, {}, {})[1]
    sentence = " ".join(it["changes"][0]["before"].split())
    mine, alt = sentence.replace(w0, w0 + " plainly"), sentence.replace(w0, w0 + " clearly")
    a, it = two_answers(replies, {"verdict": "better", "reason": "partly", "text": mine, "also": [alt]},
                        {"verdict": "either", "reason": "right"})
    value, _ = m.build(a, replies, "operator")
    row = next(r for r in value["rows"] if r["id"] == "l05")
    want = [page.built_pair(page.oqs_text(it), it, x)[0] for x in (
        dict(a["training_only"]["l05"], changes={"0": {"verdict": "better", "reason": "partly", "text": alt}, "1": {"verdict": "either", "reason": "right"}}),
        dict(a["training_only"]["l05"], changes={"0": {"verdict": "better", "reason": "partly", "text": mine}, "1": {"verdict": "good", "reason": "right"}}))]
    return "plainly" in row["target"] and "clearly" not in row["target"] and w0.upper() not in row["target"] \
        and sorted(row["accepted"]) == sorted(want) and all(want) and row["his"] == {"better": 1}


def check_only_approved(m):
    """A document he only approved (each change right, nothing missed) holds no words of his: left out and listed."""
    replies, _ = two_changes()
    a, _it = two_answers(replies, {"verdict": "good", "reason": "right"}, {"verdict": "good", "reason": "right"})
    value, left = m.build(a, replies, "operator")
    return "l05" not in {r["id"] for r in value["rows"]} and any(x["id"] == "l05" and "no words of his own" in x["why"] for x in left)


def check_better_same(m):
    """A "better" that keeps the model's own sentence is no word of his."""
    replies, _ = two_changes()
    it = two_answers(replies, {}, {})[1]
    a, _it = two_answers(replies, {"verdict": "better", "reason": "right", "text": it["changes"][0]["after"]},
                         {"verdict": "bad", "reason": "wrong"})
    value, left = m.build(a, replies, "operator")
    return "l05" not in {r["id"] for r in value["rows"]} and any(x["id"] == "l05" for x in left)


def check_held_text(m):
    """A held-out document's text, or Claude's invented one, inside a pair of another name."""
    text = DOCS["t20"]["text"] + " " + oqs.documents("second")[0]["text"]
    return all(stops(lambda a=a: m.no_held_out([dict({"id": "x", "user": "u", "target": "t"}, **{a: "So: " + text})]), "the text of")
               for a in ("user", "target"))


def check_held_id(m):
    return stops(lambda: m.no_held_out([{"id": "u07", "user": "u", "target": "t"}]), "a held-out document")


def check_third_held(m):
    """The third held-out batch (D-1574) is held out too, by id and by its text, whenever documents_3.json exists."""
    third = oqs.documents(oqs.THIRD)[0]
    row = {"id": "x", "user": "u", "target": "t"}
    return (stops(lambda: m.no_held_out([dict(row, id=third["id"])]), "a held-out document")
            and all(stops(lambda a=a: m.no_held_out([dict(row, **{a: "So: " + third["text"]})]), "the text of")
                    for a in ("user", "target")))


def check_fewer(m):
    return stops(lambda: m.build(answers(11), REPLIES, "operator"), "fewer than the 12") and len(m.build(answers(12), REPLIES, "operator")[0]["rows"]) == 12


def check_other_prompt(m):
    return stops(lambda: m.build(answers(), [dict(REPLIES[0], user_sha256="0"), *REPLIES[1:]], "operator"), "another prompt")


def check_other_page(m):
    """Answers given on another page stop the build, by the page's own rule."""
    return raises(lambda: m.build(dict(answers(), set="0" * 12), REPLIES, "operator"), "not from this page")


FORM = oqs._read("prompt.json")
SECOND = {"id": "s1", "provenance": "public-records", "written_by": "human", "user": oqs.prompt_of(FORM, "An invented passage, no more."),
          "target": "t"}
ON = {"tag": "public-records", "decision": "D-9999"}
OTHER = {"tag": "other-records", "decision": "D-9998"}


def seconds(n, tag="public-records", **kw):
    return [dict(SECOND, id="s%02d" % k, provenance=tag, user=oqs.prompt_of(FORM, "Invented passage %d." % k), **kw) for k in range(n)]


def check_second(m):
    """Off with none declared; on, each row carries one declared tag, two sources at once, and the file names the
    sources its rows came from."""
    on = dict(m.config(), second_sources=[ON, OTHER])
    got = m.build(answers(), REPLIES, "operator", on, [SECOND, *seconds(2, "other-records")])[0]
    return stops(lambda: m.build(answers(), REPLIES, "operator", dict(m.config(), second_sources=[]), [SECOND]), "are off") \
        and got["second_sources"] == [ON, OTHER] and {r["provenance"] for r in got["rows"]} == {"operator", "public-records", "other-records"} \
        and m.build(answers(), REPLIES, "operator", on, [SECOND])[0]["second_sources"] == [ON]


def check_second_tag(m):
    return stops(lambda: m.second_rows([dict(SECOND, provenance="other")], [ON]), "not of a declared")


def check_no_answers(m):
    """His post-edits do not exist yet: the second sources alone make the file, counted and set aside together."""
    on = dict(built.config(), second_sources=[ON])
    value, left = built.build(None, None, "operator", on, seconds(12))
    m.check_file(value, PROMPTS)
    return not left and len(value["rows"]) == 12 and sum(r["held_aside"] for r in value["rows"]) == 2 \
        and stops(lambda: built.build(None, None, "operator", on, seconds(11)), "fewer than the 12")


def check_aside_from_all(m):
    """With none of his pairs the early-stop pairs are drawn from the second sources' (all of training documents)."""
    on = dict(m.config(), second_sources=[ON])
    value, _ = m.build(None, None, "operator", on, seconds(15))
    return sum(r["held_aside"] for r in value["rows"]) == 3


def check_ogl_declared(m):
    """ogl-planted is declared word for word as config/output_quality_ogl.json declares it; the shipped list does so."""
    ogl = m.ogl_declared()
    shipped = m.config()["second_sources"]
    return m.second_rows([], shipped) == [] and ogl in shipped \
        and stops(lambda: m.second_rows([], [dict(ogl, written_by=None)]), "not declared as config/output_quality_ogl.json") \
        and stops(lambda: m.second_rows([], [dict(ON, tag="operator")]), "as the operator")


def check_second_form(m):
    """A second source's prompt is in the form the AFTER run asks, or refused."""
    return m.second_rows([SECOND], [ON]) == [SECOND] and stops(lambda: m.second_rows([dict(SECOND, user="u")], [ON]), "another form")


MODEL = "unsloth/Mistral-Small-24B-Instruct-2501-bnb-4bit"
ON_MODEL = dict(ON, written_by=MODEL)


def check_second_writer(m):
    """A second source that names an open model as its writer: its rows carry that name, and a human's mark or another
    model's is refused; with no writer named, a human's alone."""
    mine = dict(SECOND, written_by=MODEL)
    return m.second_rows([mine], ON_MODEL) == [mine] and m.second_rows([SECOND], ON) == [SECOND] \
        and stops(lambda: m.second_rows([SECOND], ON_MODEL), "not written by the declared writer") \
        and stops(lambda: m.second_rows([dict(SECOND, written_by="other/model")], ON_MODEL), "not written by the declared writer") \
        and stops(lambda: m.second_rows([mine], ON), "not written by the declared writer")


def check_code_made(m):
    """A row that says nothing needs changing may be code-made; any other code-made row is refused."""
    clean = dict(SECOND, written_by="code", target="ANSWER: no change")
    edit = dict(clean, target='CHANGE: "a" -> "b"\nANSWER: edit')
    return m.written_right(clean, MODEL) and not m.written_right(edit, MODEL) and m.written_right(dict(edit, written_by=MODEL), MODEL) \
        and built.second_rows([clean], ON_MODEL) == [clean]


def check_writer_not_claude(m):
    """Only a human or exactly the pinned reason model: Claude, another open model, a near spelling are refused."""
    return all(stops(lambda w=w: m.writer_of(dict(ON, written_by=w)), "not the pinned reason model")
               for w in ("claude-opus-5-5", "anthropic/any", " ", "other/model", MODEL.upper(), "code")) \
        and m.writer_of(ON_MODEL) == MODEL and m.writer_of(ON) == "human"


def check_file_second_writer(m):
    """In the training file a second source's row is its declared writer's, and an operator's row is a human's: neither
    may carry the other's mark."""
    on = dict(built.config(), second_sources=[ON_MODEL])
    value, _ = built.build(answers(), REPLIES, "operator", on, [dict(SECOND, written_by=MODEL)])
    m.check_file(value, PROMPTS)
    at = next(n for n, r in enumerate(value["rows"]) if r["id"] == "s1")
    return stops(lambda: m.check_file(whole(value, at, written_by="human"), PROMPTS), "not written by a human") \
        and stops(lambda: m.check_file(whole(value, 0, written_by=MODEL), PROMPTS), "not written by a human")


def check_same(m):
    other = [dict(REPLIES[0], rendered_sha256="z"), *REPLIES[1:]]
    return m.same(REPLIES, REPLIES) is None and (m.same(REPLIES, other) or "").endswith(REPLIES[0]["id"]) and m.same(REPLIES, REPLIES[1:])


def check_seen_before(m):
    """A build refuses to write over a file, and a refusal is one line and not a trace."""
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        (t / "a.json").write_text(json.dumps(answers()), encoding="utf-8")
        (t / "r.jsonl").write_text("".join(json.dumps(r) + "\n" for r in REPLIES), encoding="utf-8")
        argv = ["build", "--answers", str(t / "a.json"), "--provenance", "operator", "--replies", str(t / "r.jsonl"), "--out", str(t / "o.json")]
        with contextlib.redirect_stdout(io.StringIO()):
            return (m.main(argv), m.main(argv)) == (0, 2)


# ---- the made-up set, the dry run, before and after ---------------------------------------------------------------

@contextlib.contextmanager
def made_up():
    """A made-up set (output_quality_dummy.py) in a folder of its own, read in place of the real one while this lasts."""
    with tempfile.TemporaryDirectory() as t:
        home = dummy.write(Path(t) / "set")
        with built.at_home(home):
            yield home


def made_up_args(home):
    return (json.loads((home / "answers.json").read_text(encoding="utf-8")), built.jsonl(home / "before.jsonl"))


def check_made_up_provenance(m):
    """A made-up set's answers say so: "operator" on it is refused, as "dummy" is on the real set."""
    with made_up() as home:
        a, before = made_up_args(home)
        return stops(lambda: m.build(a, before, "operator", dict(m.config(), min_pairs=1, held_aside_least=1)), "not dummy") \
            and m.build(a, before, "dummy", dict(m.config(), min_pairs=1, held_aside_least=1))[0]["dummy"]


def check_made_up_file(m):
    """A training file made from a made-up set is refused by the pod's check and by the laptop's, and passes a dry run's."""
    with made_up() as home:
        a, before = made_up_args(home)
        value = built.build(a, before, "dummy", dict(built.config(), min_pairs=1, held_aside_least=1))[0]
        prompts = oqs.prompts_value("all")
        return stops(lambda: m.check_file(value, prompts), "a made-up training file") and m.check_file(value, prompts, dry=True)


def check_real_folder(m):
    """A made-up set is never read from the real set's folder."""
    return raises(lambda: m.check_documents({"dummy": "made up", "documents": []}), "in the real set's folder") \
        and raises(lambda: m.dummy({"dummy": " "}), "does not say what it is")


def check_accepted_form(m):
    value, _ = built.build(answers(), REPLIES, "operator")
    return stops(lambda: m.check_file(whole(value, 3, accepted=[value["rows"][3]["target"]]), PROMPTS), "an accepted reply") \
        and stops(lambda: m.check_file(whole(value, 3, accepted=[" "]), PROMPTS), "an accepted reply")


def evaluated(m, before=None, after=None):
    with made_up() as home:
        a, rows = made_up_args(home)
        texts = {r["id"]: r["text"] for r in rows}
        record = page.read_answers(a, texts, page.page_value(texts))
        later = {r["id"]: r["text"] for r in built.jsonl(home / "after.jsonl")}
        kept = {n: (home / n).read_bytes() for n in ("planted.json", "planted_2.json")}
        got = m.evaluate(before or texts, after or later, record)
        return got, all((home / n).read_bytes() == b for n, b in kept.items())


def check_alike(m):
    """BEFORE and AFTER read against one key: his alternative and his "either" count for BEFORE as they would for AFTER;
    the frozen key's figures stand beside, and the key files are not written."""
    got, untouched = evaluated(m)
    his, frozen = got["his_key"]["criteria"], got["frozen_key"]["criteria"]
    return (his["right"]["before"], his["right"]["after"], frozen["right"]["before"], frozen["right"]["after"]) == (1, 1, 0, 1) \
        and his["left_alone"]["before"] == 1 and his["fault_fixed"]["before"] == 1 and untouched \
        and got["jury_prompts"]["side_by_side"] > 0 and got["jury_prompts"]["before"] > 0


def check_same_key(m):
    """The AFTER run read against his answers alone and BEFORE against the frozen key: refused."""
    return stops(lambda: evaluated(m), "not read against one key")


def check_key_written(m):
    """A key file that changes while the runs are read stops the evaluation."""
    kept = oqs.report

    def writes(*a, **k):
        (oqs.HOME / "planted_2.json").write_text('{"clean": [], "faults": []}', encoding="utf-8")
        return kept(*a, **k)
    oqs.report = writes
    try:
        return stops(lambda: evaluated(m), "a key file changed")
    finally:
        oqs.report = kept


def check_jury_form(m):
    """The jury's form is the real one while a made-up set is read."""
    with made_up():
        return bool(m.form()["system"])


def dry(m, **kw):
    """The dry run on a made-up set, every RunPod call a failure: (lines, the spec, the training file, records written)."""
    import rp_train
    t0 = rp_train.t0
    kept = t0.api.real_client

    def no_call(*a, **k):
        raise AssertionError("RunPod was called")
    t0.api.real_client = no_call
    try:
        with made_up() as home, tempfile.TemporaryDirectory() as t:
            import rp_ledger
            ctx = t0.core.Ctx(private=Path(t) / "records", alert=lambda *a, **k: None)
            rp_ledger.open_ledger(ctx, 0)
            had = {p: p.read_bytes() for p in ctx.dir.rglob("*") if p.is_file()}
            a, before = made_up_args(home)
            out = Path(t) / "dry"
            lines = m.dry_run(a, before, out, "dummy", built.jsonl(home / "after.jsonl"), ctx=ctx, **kw)
            spec = json.loads((out / "work" / "tier0-train-dry.json").read_text(encoding="utf-8"))
            value = json.loads((out / "work" / "training.json").read_text(encoding="utf-8"))
            now = {p: p.read_bytes() for p in ctx.dir.rglob("*") if p.is_file()}
            same = all(now.get(p) == b for p, b in had.items())
            return lines, spec, value, [p.relative_to(ctx.dir).as_posix() for p in now if p not in had] if same else ["a record changed"]
    finally:
        t0.api.real_client = kept


def check_dry_run(m):
    """Rows, package, spec and cap made, the form check passed, the ledger never written; nothing launched, RunPod not called."""
    lines, spec, value, records = dry(m)
    import rp_launch
    text = "\n".join(lines)
    return rp_launch.check_spec(spec) == [] and spec["gpu"] == built.config()["card"] and spec["items_expected"] == 4 \
        and value["dummy"] and len(records) == 1 and records[0].startswith("packages/") and records[0].endswith(".json") \
        and "cost cap: %.2f USD" % spec["cost_cap_usd"] in text and "rows: 2 pairs" in text and "his key, right: 1.00 to 1.00" in text \
        and lines[0].startswith("DRY RUN") and lines[-1].startswith("stopped")


def check_dry_cap(m):
    """The cap is the worst case of the spec at the ceiling price, never a typed figure."""
    lines, spec, _v, _r = dry(m, minutes=30)
    import rp_launch
    cfg = json.loads((oqs.ROOT / "config" / "runpod_limits.json").read_text(encoding="utf-8"))
    return spec["minutes"] == 30 and spec["cost_cap_usd"] == math.ceil(rp_launch.worst_case(spec, cfg) * 100) / 100 > 0


# ---- the training file, on the pod ------------------------------------------------------------------------------

def whole(value, n=None, **kw):
    """The file with one row or field changed and its own hash made again."""
    value = copy.deepcopy(value)
    (value if n is None else value["rows"][n]).update(kw)
    value["sha256"] = train_ask.digest(value)
    return value


def file_check(why, n=None, **kw):
    def check(m):
        value, _ = built.build(answers(), REPLIES, "operator")
        m.check_file(value, PROMPTS)
        return stops(lambda: m.check_file(whole(value, n, **kw), PROMPTS), why)
    return check


def check_not_whole(m):
    value, _ = built.build(answers(), REPLIES, "operator")
    return stops(lambda: m.check_file(dict(value, rows=value["rows"][1:]), PROMPTS), "not whole")


def check_all_aside(m):
    value, _ = built.build(answers(), REPLIES, "operator")
    return stops(lambda: m.check_file(whole(value, rows=[dict(r, held_aside=False) for r in value["rows"]]), PROMPTS), "nothing set aside")


# ---- the loop, on a toy model -----------------------------------------------------------------------------------

class Tok:
    eos_token_id = 0

    def apply_chat_template(self, said, tokenize, add_generation_prompt):
        out = []
        for s in said:
            out += [1 if s["role"] == "user" else 2, *(3 + b % 200 for b in s["content"].encode()), *([0] if s["role"] == "assistant" else [])]
        return out + ([2] if add_generation_prompt else [])


class Toy(torch.nn.Module):
    """A frozen base and a small part to train beside it, zero at the start, as an adapter is."""

    def __init__(self):
        super().__init__()
        torch.manual_seed(7)
        self.embed, self.base = torch.nn.Embedding(256, 16), torch.nn.Linear(16, 256)
        self.requires_grad_(False)
        self.lora_a, self.lora_b = torch.nn.Linear(16, 8, bias=False), torch.nn.Linear(8, 256, bias=False)
        torch.nn.init.zeros_(self.lora_b.weight)
        self.device = torch.device("cpu")
        self.config = types.SimpleNamespace(use_cache=True)

    def forward(self, input_ids, attention_mask, labels):
        x = self.embed(input_ids)
        logits = self.base(x) + self.lora_b(self.lora_a(x))
        loss = torch.nn.functional.cross_entropy(logits[0, :-1].float(), labels[0, 1:], ignore_index=-100)
        return types.SimpleNamespace(loss=loss)

    def save_pretrained(self, folder, safe_serialization):
        Path(folder).mkdir()
        torch.save({k: p for k, p in self.named_parameters() if p.requires_grad}, Path(folder) / "adapter_model.safetensors")
        (Path(folder) / "adapter_config.json").write_text("{}", encoding="utf-8")


def small(n=6, **recipe):
    recipe = dict(built.config()["recipe"], learning_rate=0.02, **recipe)
    rows = [{"id": "l%02d" % i, "provenance": "operator", "written_by": "human", "user": "document %d" % i,
             "target": "CHANGE: one %d" % i, "held_aside": i < 2} for i in range(n)]
    return {"rows": rows, "recipe": recipe, "base": built.base(), "sha256": "0" * 64}


def trained(m, value=None, model=None, **kw):
    """(result, losses.jsonl's rows, model) of one toy training."""
    model = model or Toy()
    with tempfile.TemporaryDirectory() as t:
        got = m.train(value or small(), Path(t) / "training", Tok(), model, torch, emit=lambda *a, **k: None, **kw)
        log = [json.loads(x) for x in (Path(t) / "training" / "losses.jsonl").read_text(encoding="utf-8").splitlines()]
    return got, log, model


def check_learns(m):
    """The loss falls on documents it never trained on, and the frozen base stays what it was."""
    before = {k: p.detach().clone() for k, p in Toy().named_parameters()}
    got, log, model = trained(m)
    still = all(torch.equal(before[k], p) for k, p in model.named_parameters() if not p.requires_grad)
    return got["passes"][-1]["loss"] < got["passes"][0]["loss"] and got["adapter"] and still and log[-1]["loss"] < log[0]["loss"]


def check_aside_unseen(m):
    got, log, _ = trained(m)
    return {i for x in log for i in x["rows"]} == {"l02", "l03", "l04", "l05"} and got["updates"] == len(log)


def scripted(values, seen):
    def evaluate(_torch, model, _data):
        seen.append(model.lora_b.weight.detach().clone())
        return values[len(seen) - 1]
    return evaluate


def check_best_kept(m):
    seen = []
    got, _log, model = trained(m, evaluate=scripted([5, 3, 4, 4], seen))
    return got["best_pass"] == 1 and torch.equal(model.lora_b.weight, seen[1]) and not torch.equal(seen[1], seen[-1])


def check_early_stop(m):
    seen = []
    got, _log, _m = trained(m, evaluate=scripted([5, 3, 4, 4, 1, 1, 1], seen))
    return len(seen) == 4 and "stopped falling" in got["stopped"]


def check_no_gain(m):
    got, _log, _m = trained(m, evaluate=scripted([5, 6, 6], []))
    return got["adapter"] is None and stops(lambda: m.adapter_of(got), "no pass beat")


def check_clock(m):
    tick = iter(range(0, 10 ** 6, 100))
    got, _log, _m = trained(m, small(max_train_seconds=50), clock=lambda: next(tick))
    return got["stopped"] == "the training time ran out" and len(got["passes"]) == 2


def uneven(how=None):
    """Four pairs to learn from in one group and two set aside, their replies of very different lengths."""
    value = small(gradient_accumulation=8, epochs=1, **({"loss_weighting": how} if how else {}))
    for r, t in zip(value["rows"], ("ANSWER: no change", "CHANGE: a -> b\nREASON: " + "long " * 30, "ANSWER: no change",
                                    "CHANGE: c -> d\nREASON: " + "longer " * 40, "ANSWER: no change", "CHANGE: e -> f")):
        r["target"] = t
    return value


def expected(m, value, how):
    """(the gradient on the adapter part of the first group, the untrained set-aside loss) as the weighting says,
    built here from each pair's own loss on an untrained toy: 1 a pair, or its reply's token count."""
    toy = Toy()
    data = [m.encode(Tok(), r, 4096) for r in value["rows"]]
    weight = [1 if how == "per_row" else len(d["input_ids"]) - d["prompt_tokens"] for d in data]
    losses = [m.loss_of(torch, toy, d) for d in data]
    learn = [i for i, r in enumerate(value["rows"]) if not r["held_aside"]]
    aside = [i for i, r in enumerate(value["rows"]) if r["held_aside"]]
    total = sum(losses[i] * weight[i] for i in learn) / sum(weight[i] for i in learn)
    grad = torch.autograd.grad(total, toy.lora_b.weight)[0]
    return grad, sum(float(losses[i]) * weight[i] for i in aside) / sum(weight[i] for i in aside)


def weighted(how):
    """The first group's gradient and the untrained set-aside loss are the ones the weighting gives, and the other
    weighting gives others."""
    def check(m):
        value, toy, seen = uneven(how), Toy(), []
        toy.lora_b.weight.register_hook(lambda g: seen.append(g.detach().clone()))
        got, _log, _m = trained(m, value, model=toy)
        grad, aside = expected(m, value, how or "per_row")
        other, other_aside = expected(m, value, "per_row" if how == "per_token" else "per_token")
        first = sum(seen[:4])
        return (len(seen) >= 4 and torch.allclose(first, grad, rtol=1e-3, atol=1e-6) and not torch.allclose(first, other, rtol=1e-3, atol=1e-6)
                and math.isclose(got["passes"][0]["loss"], aside, rel_tol=1e-6) and not math.isclose(aside, other_aside, rel_tol=1e-3)
                and got["loss_weighting"] == (how or "per_row"))
    return check


def check_weighting_refused(m):
    value, _ = built.build(answers(), REPLIES, "operator")
    m.check_file(whole(value, recipe=dict(value["recipe"], loss_weighting="per_token")), PROMPTS)
    return stops(lambda: m.check_file(whole(value, recipe=dict(value["recipe"], loss_weighting="per_change")), PROMPTS),
                 "a loss_weighting that is not")


def check_weighting_recorded(m):
    """The weighting in force is written into config.json and result.json."""
    with tempfile.TemporaryDirectory() as t:
        got = m.train(uneven("per_token"), Path(t) / "training", Tok(), Toy(), torch, emit=lambda *a, **k: None)
        said = json.loads((Path(t) / "training" / "config.json").read_text(encoding="utf-8"))
        kept = json.loads((Path(t) / "training" / "result.json").read_text(encoding="utf-8"))
    return got["loss_weighting"] == kept["loss_weighting"] == said["loss_weighting"] == "per_token"


ROW = {"id": "l01", "user": "the prompt", "target": "the reply"}


def check_mask(m):
    e = m.encode(Tok(), ROW, 99)
    n = e["prompt_tokens"]
    return n == 12 and e["labels"][:n] == [-100] * n and e["labels"][n:] == e["input_ids"][n:] and len(e["labels"]) - n == 10


def check_prompt_learns_nothing(m):
    """Two pairs with other prompts and one reply have the same targets: no word of a prompt is one."""
    a, b = (m.encode(Tok(), dict(ROW, user=u), 99) for u in ("the prompt", "another!!!"))
    return [x for x in a["labels"] if x != -100] == [x for x in b["labels"] if x != -100]


def check_long(m):
    return stops(lambda: m.encode(Tok(), ROW, 21), "never cut") and m.encode(Tok(), ROW, 22)


def check_end(m):
    return stops(lambda: m.encode(type("T", (Tok,), {"eos_token_id": 9999})(), ROW, 99), "one end-of-turn")


def check_prefix(m):
    class Other(Tok):
        def apply_chat_template(self, said, tokenize, add_generation_prompt):
            return [9] * add_generation_prompt + super().apply_chat_template(said, tokenize, add_generation_prompt)
    return stops(lambda: m.encode(Other(), ROW, 99), "does not begin")


def check_finite(m):
    class Broken(Toy):
        def forward(self, **kw):
            return types.SimpleNamespace(loss=super().forward(**kw).loss * float("nan"))
    return stops(lambda: trained(m, model=Broken()), "not finite")


# ---- the whole pod script, with a toy model under it -------------------------------------------------------------

def pod_run(m):
    """train_ask.py from its command line to its replies: (the adapter the replies came through, what was saved, replies, whether
    the base's files were checked)."""
    seen = {}

    class Backend:
        def __init__(self, reader, context):
            seen["reader"] = reader

        def prepare(self):
            a = seen["reader"].get("adapter")
            seen["sha"] = a and hashlib.sha256((Path(a["path"]) / "adapter_model.safetensors").read_bytes()).hexdigest()
            return dict(model_id="m", digest="d", checkpoint={}, decoding={})

        def _loaded(self):
            return types.SimpleNamespace(chat_template="t"), None

        def count_prompt(self, system, user):
            return 1

        def max_context(self):
            return 10 ** 6

        def generate(self, system, user, n):
            return {"text": "ANSWER: no change", "output_tokens": 4, "payload": user}

    def module(name, **kw):
        out = types.ModuleType(name)
        out.__dict__.update(kw)
        return out

    def load_model(training):
        seen["loaded"] = training["model_id"], training["revision"], training["attention"]
        return Tok(), Toy(), torch
    fakes = [module("ordinary_final_run", admit_cache_ref=lambda *a: None),
             module("final_models", admit_ordinary=lambda: None, specification=lambda role: built.base(),
                    base_path=lambda role, spec: seen.update(base=spec["revision"])),
             module("cloud_run_observer", Recorder=lambda p: types.SimpleNamespace(close=lambda: None), deny_network=lambda r: seen.update(denied=True)),
             module("producer_train", load_model=load_model),
             module("bare_model", BASE="base", resolve_reader=lambda agent, checkpoint: {"checkpoint": checkpoint},
                    RunContext=lambda *a: None, LocalBackend=Backend)]
    had, here, path = {f.__name__: sys.modules.get(f.__name__) for f in fakes}, os.getcwd(), list(sys.path)
    hub = os.environ.get("HF_HUB_CACHE")
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        (t / "run" / "code").mkdir(parents=True)
        (t / "out").mkdir()
        (t / "run" / "pin.json").write_text('{"models": []}', encoding="utf-8")
        value = built.build(answers(), REPLIES, "operator")[0]
        (t / "training.json").write_text(json.dumps(whole(value, recipe=dict(value["recipe"], learning_rate=0.02, epochs=1))), encoding="utf-8")
        (t / "prompts.json").write_text(json.dumps(PROMPTS), encoding="utf-8")
        said = io.StringIO()
        try:
            sys.modules.update({f.__name__: f for f in fakes})
            os.environ["HF_HUB_CACHE"] = str(t)
            with contextlib.redirect_stdout(said):
                code = m.ask.main(["--run", str(t / "run"), "--prompts", str(t / "prompts.json"), "--out", str(t / "out")], reader_of=m.trained)
            result = json.loads((t / "out" / "training" / "result.json").read_text(encoding="utf-8"))
        finally:
            os.chdir(here)
            sys.path[:] = path
            for k, v in had.items():
                if v is None:
                    del sys.modules[k]
                else:
                    sys.modules[k] = v
            os.environ.pop("HF_HUB_CACHE") if hub is None else os.environ.update(HF_HUB_CACHE=hub)
    return code, seen, result, said.getvalue().count("SHIMMER_ITEM ")


def check_pod(m):
    code, seen, result, items = pod_run(m)
    return code == 0 and items == 95 and seen["sha"] == result["adapter"]["weights_sha256"] and seen["reader"]["checkpoint"] == "base" \
        and seen["denied"] and seen["loaded"] == (built.base()["model_id"], built.base()["revision"], "eager")


def check_pod_base(m):
    return pod_run(m)[1].get("base") == built.base()["revision"]


def check_pod_form(m):
    """The pod's own check of the file runs before any model is loaded."""
    kept, m.check_file = m.check_file, lambda value, prompts: (_ for _ in ()).throw(m.Refused("checked"))
    try:
        return stops(lambda: pod_run(m), "checked")
    finally:
        m.check_file = kept


# ---- the laptop's side ------------------------------------------------------------------------------------------

def check_card(m):
    """The card of the run before it, though a cheaper one is in stock; the spec passes the launch tool's form check."""
    import rp_launch
    t0, kept, same = m.t0, (m.t0.api.real_client, m.t0.model.capped), m.t0.same_card
    stock = {"NVIDIA RTX A5000": 0.2, "NVIDIA A40": 0.44}
    with tempfile.TemporaryDirectory() as t:
        (Path(t) / "prompts.json").write_text(json.dumps(PROMPTS), encoding="utf-8")
        try:
            t0.api.real_client = lambda ctx: types.SimpleNamespace(stock=lambda: stock)
            t0.model.capped = lambda ctx, spec: spec
            t0.same_card = lambda ctx, lid: "NVIDIA A40" if lid else None
            m.run(types.SimpleNamespace(what="pick", work=t, launch_id="tier0-after-1", workload="0" * 64, minutes=60,
                                        same_card_as="tier0-form3-1"), None)
        finally:
            t0.api.real_client, t0.model.capped = kept
            t0.same_card = same
        spec = json.loads((Path(t) / "tier0-after-1.json").read_text(encoding="utf-8"))
    return spec["gpu"] == "NVIDIA A40" and rp_launch.check_spec(spec) == [] and spec["items_expected"] == 95 \
        and spec["command"][-1].endswith("pod_train.py") and spec["same_card_as"] == "tier0-form3-1" and "fallback" not in spec


def pick(m, lid, cap=None, **kw):
    """rp_train.py pick on invented stock: the spec, or the refusal's words."""
    t0, kept = m.t0, (m.t0.api.real_client, m.t0.model.capped, m.t0.same_card)
    with tempfile.TemporaryDirectory() as t:
        (Path(t) / "prompts.json").write_text(json.dumps(PROMPTS), encoding="utf-8")
        try:
            t0.api.real_client = lambda ctx: types.SimpleNamespace(stock=lambda: {"NVIDIA A40": 0.44})
            t0.model.capped = lambda ctx, spec: dict(spec, cost_cap_usd=cap or spec["cost_cap_usd"])
            t0.same_card = lambda ctx, x: "NVIDIA A40" if x else None
            m.run(types.SimpleNamespace(**dict(dict(what="pick", work=t, launch_id="a-1", workload="0" * 64, minutes=75,
                                                    same_card_as=lid), **kw)), None)
            return json.loads((Path(t) / "a-1.json").read_text(encoding="utf-8"))
        except t0.core.Refused as exc:
            return str(exc)
        finally:
            t0.api.real_client, t0.model.capped, t0.same_card = kept


def check_before_card(m):
    """The AFTER run is held to the BEFORE launch config/tier0_training.json names, and to no other."""
    return isinstance(pick(m, "tier0-form3-1"), dict) and "--same-card-as tier0-form3-1" in pick(m, None) \
        and "--same-card-as tier0-form3-1" in pick(m, "tier0-before-2")


def check_package_cap(m):
    """A cap over the package's step (job.max_cost_usd) is refused before the spec is written."""
    return isinstance(pick(m, "tier0-form3-1", cap=2.99), dict) and "over the 3.00 USD" in pick(m, "tier0-form3-1", cap=3.01)


def check_job_minutes(m):
    return m.parser().parse_args(["pick", "--work", "w", "--workload", "x", "--launch-id", "l"]).minutes == m.job()["minutes"] == 75


def check_card_named(m):
    """The merge of the pinned card and --same-card-as: a named launch on another card is refused; on the same card the
    spec names it and has no fallback."""
    stock = {"NVIDIA RTX A5000": 0.2, "NVIDIA A40": 0.44}
    kept = m.api.real_client, m.model.capped, m.same_card
    with tempfile.TemporaryDirectory() as t:
        (Path(t) / "prompts.json").write_text(json.dumps(PROMPTS), encoding="utf-8")

        def a(lid):
            return types.SimpleNamespace(work=t, launch_id="after-1", workload="0" * 64, minutes=60, same_card_as=lid)
        try:
            m.api.real_client = lambda ctx: types.SimpleNamespace(stock=lambda: stock)
            m.model.capped = lambda ctx, spec: spec
            m.same_card = lambda ctx, lid: {"before-1": "NVIDIA A40", "other-1": "NVIDIA RTX A5000"}.get(lid)
            try:
                m.picked(None, a("other-1"), "x.py", only="NVIDIA A40")
                refused = False
            except m.core.Refused as exc:
                refused = "not the card of the launch named" in str(exc)
            m.picked(None, a("before-1"), "x.py", only="NVIDIA A40")
            spec = json.loads((Path(t) / "after-1.json").read_text(encoding="utf-8"))
        finally:
            m.api.real_client, m.model.capped, m.same_card = kept
    return refused and spec["gpu"] == "NVIDIA A40" and spec["same_card_as"] == "before-1" and "fallback" not in spec


def check_ships(m):
    sent = {}
    kept = m.t0.packed, m.t0.model.adapters
    m.t0.packed, m.t0.model.adapters = (lambda ctx, folder, commit, code, store, more=(): sent.update(code=code, more=more)), lambda f: {}
    try:
        m.run(types.SimpleNamespace(what="pack", work=".", commit="HEAD"), None)
    finally:
        m.t0.packed, m.t0.model.adapters = kept
    return "training.json" in sent["more"] and {"tools/runpod_jobs/pod_train.py", "tools/runpod_jobs/train_ask.py", "tools/runpod_jobs/tier0_ask.py",
                                                "tools/runpod_jobs/pod_tier0.py"} <= set(sent["code"])


def check_prepare(m):
    """The training file is checked before anything is written."""
    with tempfile.TemporaryDirectory() as t:
        f = Path(t) / "f.json"
        f.write_text(json.dumps(dict(built.build(answers(), REPLIES, "operator")[0], min_pairs=99)), encoding="utf-8")
        return stops(lambda: m.prepare(t, f, Path(t) / "out"), "not whole")


def check_salvaged_screen(m):
    """An answer given on a salvaged screen (D-1496) is read by the training tool, which builds the page with the same
    salvage map as the page itself, computed from the replies."""
    text = DOCS["l05"]["text"]
    w = next(x for x in text.split() if x.isalpha() and len(x) > 4 and page.oq.place_of(text, x)[0] >= 0)
    raw = 'CHANGE: "%s" -> "%s plainly"\nREASON: r.\nANSWER: edit\n<text>\nabc' % (w, w)
    replies = [dict(r, text=raw) if r["id"] == "l05" else r for r in REPLIES]
    texts = {r["id"]: r["text"] for r in replies}
    shown = page.page_value(texts, salvage=page.salvage_map(texts))
    it = next(c for c in shown["items"] if c["id"] == "l05")
    his = dict(fix("l05"), changes={"0": {"verdict": "bad", "reason": "wrong"}})
    a = dict(answers(l05=his), set=page.set_id(shown))
    value, left = m.build(a, replies, "operator")
    return it["unreadable"] and [x.get("salvaged") for x in it["changes"]] == [True] \
        and "l05" in {r["id"] for r in value["rows"]} and not any(x["id"] == "l05" for x in left)


B, T, R = "output_quality_train", "train_ask", "rp_train"
S, J = "output_quality_set", "output_quality_jury"
CHECKS = [
    ("the answers become pairs; one that cannot be built is listed", check_build, B, "rows, left = operator_rows(", "rows, left = [], []; operator_rows("),
    ("another provenance", check_provenance, B, 'need(provenance == (DUMMY if made_up else "operator"),', "need(True,"),
    ("a box's own mark counts", check_claude_travels, B, 'need(box.get("written_by", "human") == "human",', "need(True,"),
    ("a test document", check_test_document, B, 'need(i in docs and docs[i]["split"] == "training",', "need(True,"),
    ("a test document among the training answers", check_test_side, "output_quality_page",
     'if any(items.get(i, {}).get("side") != "test" for i in test) or any(items.get(i, {}).get("side") != "training" for i in training):', "if False:"),
    ("a reply his words do not give", check_his_reply, B, 'need(page.built_pair(text, it, his)[0] == p["fixed"],', "need(True,"),
    ("the model's own reply", check_model_reply, B, 'need(p["fixed"] == NO_CHANGE or p["fixed"].strip()', 'need(True or p["fixed"].strip()'),
    ("his wording the target, his alternative accepted", check_alternatives, B, "for alt in page.texts(box)[1:]:", "for alt in page.texts(box)[1:0]:"),
    ('"either" accepted, never wrong', check_alternatives, B, 'variants[-1][side][n]["verdict"] = "good"', 'variants[-1][side][n]["verdict"] = "bad"'),
    ("only approved: no words of his", check_only_approved, B, "        if not own:\n", "        if False:\n"),
    ("a better that is the model's sentence", check_better_same, B,
     ' and page.texts(v)[:1] != [" ".join(it["changes"][int(n)]["after"].split())]:', ":"),
    ("a held-out document's text", check_held_text, B, 'need(not (runs(r["user"]) | runs(r["target"])) & taken,', "need(True,"),
    ("the third batch's ids and texts", check_third_held, B, "held = held + oqs.documents(oqs.THIRD)", "held = held"),
    ("a held-out document's id", check_held_id, B, 'need(r["id"] not in {d["id"] for d in held},', "need(True,"),
    ("too few pairs", check_fewer, B, 'need(len(rows) >= cfg["min_pairs"],', "need(True,"),
    ("a reply to another prompt", check_other_prompt, B, 'need(asked.get(r["id"]) == r["user_sha256"],', "need(True,"),
    ("answers of another page", check_other_page, B, "got = page.read_answers(answers, texts, shown)",
     "got = page.read_answers(dict(answers, set=page.set_id(shown)), texts, shown)"),
    ("the second sources are off with none declared", check_second, B, 'need(declared, "the second sources are off', 'need(True, "the second sources are off'),
    ("the second source's tag", check_second_tag, B, 'need(r["provenance"] in writers, "%s: not of a declared second source"', 'need(True, "%s: not of a declared second source"'),
    ("no answers yet: the second sources alone", check_no_answers, T, 'need(len(rows) >= value["min_pairs"], "fewer than %d pairs"',
     'need(sum(r["provenance"] == "operator" for r in rows) >= value["min_pairs"], "fewer than %d pairs"'),
    ("the early-stop pairs drawn from all", check_aside_from_all, B, 'mine = sorted((r["id"] for r in rows),', 'mine = sorted((r["id"] for r in rows if r["provenance"] == "operator"),'),
    ("ogl-planted declared as its own file declares it", check_ogl_declared, B, 'need(d == ogl_declared(),', "need(True,"),
    ("a second source's prompt in the AFTER run's form", check_second_form, B, 'need(asked_in_form(r["user"], form),', "need(True,"),
    ("two runs asked the same", check_same, B, "if a[i] != b[i])", "if False)"),
    ("nothing is written over", check_seen_before, B, "need(not a.out.exists(),", "need(True,"),
    ("a made-up set's answers say so", check_made_up_provenance, B, 'need(provenance == (DUMMY if made_up else "operator"),', "need(True,"),
    ("before and after against one key", check_alike, B, 'his = [oqs.report(s, split, record["key_additions_test_only"]) for s in sides]',
     'his = [oqs.report(s, split, record["key_additions_test_only"] if s is sides[1] else None) for s in sides]'),
    ("the key files are never written", check_key_written, B, "need(key_hashes() == kept,", "need(True,"),
    ("the dry run calls no RunPod", check_dry_run, B, 'card, price, count = rp_train.card(), mcfg["pick_max_usd_per_hour"], len(prompts["prompts"])',
     'card, price, count = (*t0.model.cheapest(t0.api.real_client(ctx).stock(), mcfg, rp_train.card()), len(prompts["prompts"]))'),
    ("the dry run's records are its own", check_dry_run, B, "ctx, note = (ctx, None) if ctx is not None else dry_ctx(out / \"records\", t0.core)",
     "ctx, note = dry_ctx(out / \"records\", t0.core)"),
    ("the dry run's cap is the worst case", check_dry_cap, B, 'spec["cost_cap_usd"] = math.ceil(t0.model.launcher.worst_case(spec, limits) * 100) / 100',
     'spec["cost_cap_usd"] = 1.0'),
    ("a made-up set is never in the real folder", check_real_folder, S, "if made_up and (Path(HOME).resolve() == REAL_HOME.resolve() or", "if made_up and (False or"),
    ("the jury's form is the real one", check_jury_form, J, 'json.loads((oqs.REAL_HOME / "jury.json")', 'json.loads((oqs.HOME / "jury.json")'),
    ("a Claude model's text", check_claude, T, 'need(r["written_by"] == "human" if r["provenance"] in mine else written_right(r, writers[r["provenance"]]),', "need(True,"),
    ("a second source's rows by its declared writer alone", check_second_writer, B, 'need(train_ask.written_right(r, writers[r["provenance"]]),', "need(True,"),
    ("a code-made row says nothing needs changing", check_code_made, T, '(row["written_by"] == CODE_MADE and row["target"].strip() == "ANSWER: no change")', 'row["written_by"] == CODE_MADE'),
    ("a declared writer is a human or the pinned reason model alone", check_writer_not_claude, T, 'need(writer == "human" or writer == pinned_writer(),', 'need(isinstance(writer, str),'),
    ("the file holds a second source's rows to its writer", check_file_second_writer, T,
     'need(r["written_by"] == "human" if r["provenance"] in mine else written_right(r, writers[r["provenance"]]),',
     'need(r["written_by"] in ("human", writers.get(r["provenance"])),'),
    ("a made-up file is a dry run's alone", check_made_up_file, T, 'need(not value.get("dummy") or dry,', "need(True,"),
    ("an accepted reply's form", check_accepted_form, T, "need(isinstance(also, list) and all(", "need(True or all("),
    ("the file is whole", check_not_whole, T, 'and value.get("sha256") == digest(value)', ""),
    ("the prompts' form", file_check("another form", form_sha256="0"), T, 'need(value["form_sha256"] == prompts["form_sha256"],', "need(True,"),
    ("a held-out id", file_check("a held-out document", 3, id="t07"), T, 'need(r["id"] not in {p["id"] for p in held} and', "need("),
    ("a held-out prompt", file_check("a held-out document", 3, user=next(p["user"] for p in PROMPTS["prompts"] if p["split"] == "second")), T, 'and r["user"] not in {p["user"] for p in held},', ","),
    ("an undeclared provenance", file_check("not declared", 3, provenance="public-records"), T, 'need(r["provenance"] in mine or r["provenance"] in writers,', "need(True,"),
    ("an empty side", file_check("an empty side", 3, target=" "), T, 'need(r["target"].strip() and', "need("),
    ("a pair twice", file_check("a pair twice", 3, id="l01"), T, 'need(len({r["id"] for r in rows}) == len(rows),', "need(True,"),
    ("too few pairs in the file", file_check("fewer than 99 pairs", min_pairs=99), T, 'need(len(rows) >= value["min_pairs"],', "need(True,"),
    ("some are set aside", check_all_aside, T, 'need(any(r["held_aside"] for r in rows) and', "need("),
    ("the prompt is masked", check_mask, T, "[-100] * len(prompt) + ids[len(prompt):]", "list(ids)"),
    ("no word of a prompt is a target", check_prompt_learns_nothing, T, "[-100] * len(prompt) + ids[len(prompt):]", "list(ids)"),
    ("a pair is never cut", check_long, T, "need(len(ids) <= most,", "need(True,"),
    ("one end of turn", check_end, T, "need(ids[len(prompt):].count(tok.eos_token_id) == 1,", "need(True,"),
    ("the reply begins where the prompt ends", check_prefix, T, "need(ids[:len(prompt)] == prompt,", "need(True,"),
    ("a loss that is no number", check_finite, T, "need(bool(torch.isfinite(loss).item()),", "need(True,"),
    ("it learns, the base does not move", check_learns, T, "                opt.step()\n", ""),
    ("what is set aside is not trained on", check_aside_unseen, T, "learn, aside = data[False], data[True]", "learn, aside = data[False] + data[True], data[True]"),
    ("the best pass is kept", check_best_kept, T, "p.copy_(kept[k])", "pass"),
    ("it stops early", check_early_stop, T, 'elif n - best["pass"] >= r["patience"]:', "elif False:"),
    ("no gain, no adapter", check_no_gain, T, 'need(result["adapter"],', "need(True,"),
    ("the trial's loss: each pair alike (loss_weighting absent)", weighted(None), T,
     '(loss * d["weight"] / whole).backward()', "(loss * d[\"reply_tokens\"] / sum(x[\"reply_tokens\"] for x in group)).backward()"),
    ("recipe 2: each reply token alike in the gradient", weighted("per_token"), T,
     'd["weight"] = 1 if how == "per_row" else d["reply_tokens"]', 'd["weight"] = 1'),
    ("recipe 2: the group's gradient is the weighted one", weighted("per_token"), T,
     '(loss * d["weight"] / whole).backward()', "(loss / len(group)).backward()"),
    ("recipe 2: the set-aside loss weighted alike", weighted("per_token"), T,
     'got = [(float(loss_of(torch, model, d)), d.get("weight", 1)) for d in data]', "got = [(float(loss_of(torch, model, d)), 1) for d in data]"),
    ("an unknown loss weighting is refused", check_weighting_refused, T,
     'weighting(value["recipe"])  # an unknown loss_weighting', 'pass  # an unknown loss_weighting'),
    ("the loss weighting is recorded", check_weighting_recorded, T, 'recipe=r, loss_weighting=how,', "recipe=r,"),
    ("the training time", check_clock, T, 'if clock() - began > r["max_train_seconds"]:', "if False:"),
    ("the second measurement runs through the adapter", check_pod, T, "return dict(reader, adapter=adapter_of(result))", "return reader"),
    ("the base's files are checked", check_pod_base, T, 'final_models.base_path("producer", spec)', "pass"),
    ("the pod checks the file", check_pod_form, T, "value = check_file(json.loads(", "value = (lambda v, p: v)(json.loads("),
    ("the card of the run before", check_card, R, "return settings()['card']", "return 'NVIDIA RTX A5000'"),
    ("the pod gets what it needs", check_ships, R, ", more=('training.json',))", ")"),
    ("the laptop checks the file", check_prepare, R, "train_ask.check_file(", "(lambda *a: None)("),
    ("the AFTER run on the BEFORE launch's card", check_before_card, R, "t0.model.need(getattr(a, 'same_card_as', None) == job()['before'],", "t0.model.need(True,"),
    ("the cap inside the package's step", check_package_cap, R, "check=over_package)", "check=None)"),
    ("the job's minutes", check_job_minutes, R, "q.set_defaults(minutes=job()['minutes'])", "pass"),
    ("a named launch on another card", check_card_named, "rp_tier0", "model.need(not (only and named) or only == named,", "model.need(True,"),
    ("an answer on a salvaged screen is read", check_salvaged_screen, B,
     "shown = page.page_value(texts, salvage=page.salvage_map(texts))", "shown = page.page_value(texts)"),
]


def main():
    results = []
    for name, check, module, old, new in CHECKS:
        try:
            results.append((name, bool(check(fresh(module)))))
        except (Exception, SystemExit) as exc:  # noqa: BLE001
            results.append(("%s (%s: %s)" % (name, type(exc).__name__, exc), False))
        try:
            got = bool(check(fresh(module, old, new)))
        except (Exception, SystemExit) as exc:  # noqa: BLE001 - with its rule out a check may crash; that is no pass
            got = False
            print("with '%s' taken out: %s: %s" % (name, type(exc).__name__, exc))
        results.append((name + ": fails with the rule taken out", not got))
    for name, ok in results:
        if not ok:
            print("FAIL " + name)
    bad = sum(not ok for _n, ok in results)
    print("%d of %d checks pass" % (len(results) - bad, len(results)))
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
