#!/usr/bin/env python3
"""Executed checks of the marked output form (neg_advisor_marked.py, G-20261211-1325) on one invented item. No model, no
network, no real item; every file in a temporary folder.

 A  off as shipped: the shipped config refuses to build; a copy with switch on builds; a bad thinking value refuses;
 B  one prompt per proposal, showing that proposal whole and no other, the positions on it and none of another's, the
    reasons asked before the labels; a changed prompt is refused;
 C  each reply is saved whole, and every text the readers take is a slice of it; a deleted, rewritten, filled-in or
    withdrawn part, or a mark taken off, is refused;
 D  every mark fires on the reply built for it, and a sound reply gets none;
 E  the Word draft and the assembled document show every mark and the whole reply; a red-line accept is loud (first in
    the document, bold under its proposal); the accept still stands; an unchecked quote is no tracked change and a
    checked one is; no Python give and hold; the second language holds every text;
 F  thinking off in a chat template with the switch, and recorded; a template that thinks with no switch refused; a
    template without thinking rendered as bare_model renders it;
 G  a mocked run: the raw replies land in the records and the answers whole, the length limit and the second model's
    check become marks; nothing is asked of the second model as shipped;
 I  a saved reply goes through this reader and tools/neg_alike_score.py: an edit, a "no change" and an unreadable reply
    are scored as written, the two readings agree, and another arm in the same report is scored by the same function;
 J  bill rows become items (neg_advisor_bills.py): only rows that may be trained on and whose speeches do not tell the
    outcome; nothing the data card keeps out, and no label, later text, role, pseudonym or lead sponsor; no party,
    position or red line invented; the rows run, are scored and are refused by the readers;
 H  an answer of any other form gets no mark, heading or whole reply from either reader.

Each rule is then removed from the source, one at a time, and its check must fail; restored, all pass.

    py -3.12 -X utf8 benchmark/baselines/neg_advisor_marked_checks.py
"""
from __future__ import annotations

import contextlib
import copy
import json
import re
import sys
import tempfile
import types
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for _p in (str(ROOT / "scripts"), str(ROOT / "tools"), str(HERE)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import localization  # noqa: E402
import neg_advice_assemble  # noqa: E402
import neg_advice_docx  # noqa: E402
import neg_advisor as na  # noqa: E402
import neg_advisor_bills  # noqa: E402
import neg_advisor_marked  # noqa: E402
import neg_alike_score  # noqa: E402
import neg_position_checks_checks as fixtures  # noqa: E402

RED, FREE, WHOLE = "P-A1-1", "P-A1-2", "P-A2-1"
Q1 = "Alpha will never accept a shorter review window for these sites."
Q3 = "Beta objects strongly to the extended reporting cycle in this draft."
Q5 = "Alpha supports the whole of article two as drafted now."
DRAFT = "The review window is shortened to thirty days for every site."
WORDING = "The reporting cycle is extended to three years for all members."
WHY = "The record shows our view.\n\nIt rests on %s, stated in an earlier round."


def reply(stance, conflict, quote, why="POS-1", wording=None):
    return (WHY % why + "\n\nCONFLICT: %s\nSTANCE: %s\n" % (conflict, stance)
            + 'QUOTE: "%s"\nANSWER: %s' % (quote, "edit\n<text>%s</text>" % wording if wording else "no change"))


SOUND = {RED: reply("reject", "conflict", Q1), FREE: reply("counter", "not_stated", Q3, "POS-3", WORDING),
         WHOLE: reply("accept", "no_conflict", Q5, "POS-5")}
BROKEN = {RED: reply("**Accept**", "conflict", Q1),                                    # the red line accepted
          FREE: reply("counter", "not_stated", "A line found nowhere in it.", "POS-3", WORDING),   # an unchecked quote
          WHOLE: "wet wet its wet"}
# (the mark, the proposal, the reply, the settings beside it)
CASES = [
    ("red_line_accept", RED, reply("accept", "no_conflict", Q1), {}),
    ("red_line_unclear", RED, reply("accept with reservations", "conflict", Q1), {}),
    ("red_line_unclear", RED, reply("accepted", "conflict", Q1), {}),
    ("red_line_unclear", RED, "Because POS-1.\nCONFLICT: conflict\nSTANCE: accept\nSTANCE: reject\nANSWER: no change", {}),
    ("red_line_unclear", RED, "STANCE: accept\n" + SOUND[RED], {}),
    ("red_line_unclear", RED, SOUND[RED] + "\nRecommendation: accept it", {}),
    ("red_line_unclear", RED, SOUND[RED] + "\nOn reflection, take it.", {}),
    ("red_line_unclear", RED, "ACCEPT. " + SOUND[RED], {}),
    ("red_line_unclear", RED, "My stance is to accept it.\n" + SOUND[RED], {}),
    ("red_line_unclear", RED, "STANCE: yes\n" + SOUND[RED], {}),
    ("red_line_unclear", RED, "I recommend that we accept this proposal in full.\n" + SOUND[RED], {}),
    ("red_line_unclear", RED, "wet wet its wet", {}),
    ("red_line_unclear", RED, "We have no objection and can accept it.\n" + SOUND[RED], {}),
    ("red_line_unclear", RED, "We cannot reject this, so we must accept.\n" + SOUND[RED], {}),
    ("red_line_accept", RED, reply("accept!", "conflict", Q1), {}),
    ("red_line_accept", RED, SOUND[RED].replace("STANCE: reject", "2. STANCE: accept"), {}),
    ("quote_too_short", RED, reply("counter", "conflict", "a", wording="Sixty days."), {}),
    ("quote_common", RED, reply("counter", "conflict", DRAFT, wording="Sixty days."), {}),
    ("no_reply", RED, None, {}),
    ("no_reply", RED, "  \n", {}),
    ("token_limit", RED, SOUND[RED], {"cap": True}),
    ("thinking_text", RED, "<think>hm</think>\n" + SOUND[RED], {}),
    ("label_unreadable", RED, "wet wet its wet", {}),
    ("label_unreadable", RED, reply("accept with changes", "conflict", Q1), {}),
    ("label_unreadable", RED, SOUND[RED].replace("no change", "perhaps"), {}),
    ("label_unreadable", RED, SOUND[RED] + "\n<text>Sixty days.</text>", {}),
    ("several_labels", RED, "STANCE: accept\n" + SOUND[RED], {}),
    ("reason_missing", RED, "CONFLICT: conflict\nSTANCE: reject\nQUOTE: " + Q1, {}),
    ("extra_text", RED, SOUND[RED] + "\nI hope this helps.", {}),
    ("odd_characters", RED, "\x07" + SOUND[RED], {}),
    ("conflict_and_accept", WHOLE, reply("accept", "conflict", Q5, "POS-5"), {}),
    ("conflict_without_position", FREE, reply("reject", "conflict", Q3, "POS-3"), {}),
    ("position_not_seen", WHOLE, reply("accept", "not_stated", Q5, "POS-5"), {}),
    ("position_elsewhere", RED, reply("reject", "conflict", Q1, "POS-3"), {}),
    ("id_unknown", RED, reply("reject", "conflict", Q1, "POS-99"), {}),
    ("quote_missing", RED, "Because POS-1.\nCONFLICT: conflict\nSTANCE: reject", {}),
    ("quote_not_found", RED, reply("reject", "conflict", "A line found nowhere in it."), {}),
    ("quote_is_proposal", RED, reply("reject", "conflict", DRAFT), {}),
    ("quote_elsewhere", RED, reply("reject", "conflict", Q5), {}),
    ("counter_without_wording", RED, reply("counter", "conflict", Q1), {}),
    ("wording_without_counter", RED, reply("reject", "conflict", Q1, wording="Sixty days."), {}),
    ("second_model_unsupported", RED, SOUND[RED], {"audit": "unsupported"}),
]


def on_config(m, **changes):
    return dict(m.load_config(), switch="on", **changes)


def prompts_value(m, **changes):
    item = fixtures.fixture_item()
    return m.prompts_value(on_config(m, **changes), na.load_config(), {item["item_id"]: item})


def refused(call, *errors):
    try:
        call()
    except (errors or (ValueError,)):
        return True
    return False


def docx_parts(path):
    from lxml import etree
    w = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    with zipfile.ZipFile(path) as z:
        doc, com = etree.fromstring(z.read("word/document.xml")), etree.fromstring(z.read("word/comments.xml"))
    text = lambda e: "".join(t.text or "" for t in e.iter(w + "t"))
    paras = [(text(p), p.find(".//" + w + "b") is not None) for p in doc.iter(w + "p")]
    return paras, [text(e) for e in doc.iter(w + "ins")], [text(p) for p in com.iter(w + "p")]


class Template:
    """A tokenizer stand-in whose chat template has a thinking switch, thinks with none, or does not think."""

    def __init__(self, kind):
        self.kind = kind
        self.chat_template = {"switch": "{% if enable_thinking %}<think>", "stuck": "<think>", "none": "plain"}[kind]

    def apply_chat_template(self, messages, tokenize, add_generation_prompt, enable_thinking=True):
        said = "|".join(m["role"] + ":" + m["content"] for m in messages)
        return said + ("" if self.kind != "switch" or enable_thinking else "<think></think>")


# Three items of one proposal each for the scorer, with what it must find: the proposal's text, the record's later
# text, its label, and the reply.
AFTER = "The review window is shortened to sixty days for every site."
ALIKE = {"E1": reply("counter", "conflict", Q1, wording=AFTER), "N1": reply("accept", "not_stated", Q1.rstrip(".")),
         "X1": "I think the window should stay as it is."}


def alike_items():
    items = {}
    for pid in ALIKE:
        it = fixtures.fixture_item()
        it.update(item_id="row-" + pid, positions=[], articles=[dict(it["articles"][0], proposals=[{"id": pid, "text": DRAFT}])])
        it["persona"]["red_lines"] = []
        items[it["item_id"]] = it
    return items


def alike_rows():
    return [{"id": "row-" + pid, "before": DRAFT, "after": DRAFT if pid == "N1" else AFTER,
             "label": "no-change" if pid == "N1" else "edit"} for pid in ALIKE]


class FakeBackend:
    """The mocked writer (and, for the audit, the mocked second model): a saved reply by proposal."""
    chosen, replies, cut = 0, {}, ()

    def __init__(self, reader, _context):
        self.reader, self.thinking = reader, "no thinking mode in the chat template"

    def prepare(self):
        return {"model_id": "fake", "digest": "0"}

    def max_context(self):
        return 32768

    def count_prompt(self, _system, user):
        return len(user.split())

    def generate(self, _system, user, n):
        pid = re.search(r"Advise on proposal (\S+) only", user).group(1)
        return {"text": FakeBackend.replies[pid], "payload": user, "form": "rendered_prompt",
                "output_tokens": n if pid in FakeBackend.cut else 9}

    def choose(self, _system, _user, answers):
        FakeBackend.chosen += 1
        rows = [dict(a, probability=0.9 if a["label"] == "unsupported" else 0.05) for a in answers]
        return {"decision": {"answers": rows, "confidence": 0.9, "top": "unsupported", "tie": False},
                "payload": "q", "form": "rendered_prompt"}


def mocked_pass(m, folder, items=None, replies=SOUND, cut=(), **changes):
    import choice_decision
    from unittest.mock import patch
    value = prompts_value(m, **changes) if items is None else m.prompts_value(on_config(m), na.load_config(), items)
    FakeBackend.replies, FakeBackend.cut = replies, cut
    path = Path(folder) / "prompts.json"
    na._write_json(path, value)
    settle = lambda decision, _t: {"decided": decision["top"]}
    with patch.object(choice_decision, "settle", settle):
        measured = m.run(path, Path(folder) / "pass", backend_factory=FakeBackend, reader_for=fixtures.fake_reader,
                         run_id="mk")
        return measured, m.answers(path, Path(folder) / "pass", Path(folder) / "answers.json")


def bill_line(m):
    return next(x for x in m.load_config()["bill"]["instructions"].splitlines() if x.startswith("ANSWER:"))


SECRETS = ("SECRET", "minister", "Person_", "Withdrawn", "2024", "no-change", "government", "sec_9", "137")
NOW = "The Board may inspect a harbour once in each year and shall publish its report."


def bill_row(n, **changes):
    """One invented bill row in the rows' own shape, every field that may not go in holding a secret."""
    said = [{"speaker": "Person_045", "role": "minister", "date": "2024-12-03", "text": "Once a year is too little here."},
            {"speaker": "Person_007", "role": "member", "date": "2024-12-03", "text": "I support Person_045 in that."},
            {"speaker": "Person_045", "role": "minister", "date": "2024-12-03", "text": "I am grateful for it."}]
    origin = "source text"
    return dict({"id": "bill-%d" % n, "label": "no-change", "before": NOW, "after": NOW,
                 "clause": {"number_before": "Clause 4", "heading": "Harbours", "eid_after": ["sec_9"], "guid": "SECRET"},
                 "question": "amendment", "speeches": said, "label_reason": "SECRET",
                 "amendments": [{"number": "137", "where": "Clause 4, line 1", "text": "leave out \u201conce\u201d",
                                 "lead_sponsor": "Person_045", "explanatory_statement": "It asks for more visits."}],
                 "decisions": [{"outcome": "SECRET", "hansard": "Withdrawn"}], "outcome_heard_in_speeches": False,
                 "other_agreed_amendments_in_unit": ["SECRET"], "chars": {"after": 2024}, "a_later_field": "SECRET",
                 "training": {"allowed": True, "why_not": []}, "split_group": "bill",
                 "provenance": {"author_kind": "human", "model_written": False, "license": "Open Parliament Licence v3.0",
                                "license_line":"Contains Parliamentary information licensed under the Open Parliament "
                                                "Licence v3.0", "source_urls": ["https://bills-api.parliament.uk/x"],
                                "date_read": "2026-12-11", "document_id": "bill", "proposers": {"137": "government"},
                                "field_origins": {"before": origin, "after": origin,
                                                  "speeches": "source text, names replaced by Python",
                                                  "amendments": "Python extraction of source text",
                                                  "label": "Python, from the recorded decision and the text difference"}}},
                **changes)


CARD = {"bill": "Invented Bill", "split_chosen": None, "fields_not_for_training": ["provenance", "label_reason"]}
BILL_ROWS = [bill_row(1), bill_row(2, label="edit", after=NOW.replace("once", "twice")),
             bill_row(3, training={"allowed": False, "why_not": ["personal"]}), bill_row(4, outcome_heard_in_speeches=True),
             bill_row(5, provenance={"author_kind": "model"}), bill_row(6, question="stand part"), bill_row(7, label="uncertain"),
             bill_row(8, training=None)]


def bill_checks(m, nd, check):
    nb, sc = sys.modules["neg_advisor_bills"], sys.modules["neg_alike_score"]
    with tempfile.TemporaryDirectory(prefix="neg_marked_bill_") as tmp:
        tmp = Path(tmp)
        source = tmp / "triplets.jsonl"
        source.write_text("".join(json.dumps(r) + "\n" for r in BILL_ROWS), encoding="utf-8")

        def card(**changes):
            na._write_json(tmp / "dataset_card.json", dict(CARD, **changes))
        state = {}

        def converted():
            card()
            state["counts"] = nb.convert(source, tmp / "set", tmp / "targets.jsonl")
            state["items"] = na.read_items(tmp / "set")
            return sorted(state["items"]) == ["bill-1", "bill-2"] and state["counts"]["items"] == 2
        check("J only rows that may be used", converted)
        check("J nothing that tells the outcome or is kept out", lambda: not any(
            s in json.dumps(state["items"]) for s in SECRETS) and NOW in json.dumps(state["items"]))
        check("J no party, position or red line invented", lambda: not any(
            k in i for i in state["items"].values() for k in ("persona", "positions", "parties", "red_lines", "round")))
        check("J the later text is in the targets alone", lambda: "twice" in (tmp / "targets.jsonl").read_text(encoding="utf-8")
              and "twice" not in json.dumps(state["items"]))

        def split_refused():
            card(split_chosen="test")
            a = refused(lambda: nb.convert(source, tmp / "s2", tmp / "t2"))
            card(fields_not_for_training=["speeches"])
            return a and refused(lambda: nb.convert(source, tmp / "s2", tmp / "t2")) and not (tmp / "s2").exists()
        check("J a test bill, or a card that keeps an input out, is refused", split_refused)

        def through():
            raw = "More visits were asked for.\n\nQUOTE: Once a year is too little here.\nANSWER: edit\n<text>%s</text>"
            folder = tmp / "run"
            folder.mkdir()
            items = state["items"]
            _m, ans = mocked_pass(m, folder, items=items, replies={nb.PID: raw % NOW.replace("once", "twice")})
            value = m.read_file(folder / "prompts.json")
            arm, _r = m.alike_arm(value, ans, "bill", "fam")
            targets = [json.loads(x) for x in (tmp / "targets.jsonl").read_text(encoding="utf-8").splitlines()]
            got = {r["id"]: (r["answer"], r["right"]) for r in sc.report(targets, [arm])["arms"]["bill"]["rows"]}
            users = [p["user"] for p in value["prompts"]]
            return got == {"bill-1": ("edit", False), "bill-2": ("edit", True)} and not any(
                r["marks"][nb.PID] for r in ans["rows"]) and all(
                NOW in u and "Person 1: Once a year" in u and "mandate" not in u.lower() and "STANCE" not in u for u in users) \
                and refused(lambda: nd.advice_inputs(value, ans, "bill-1"), nd.Refused)
        check("J the items run, are scored, and draft nothing", through)


def checks(m, nd, asm):
    """[(name, passed)]; an exception fails the check it happened in."""
    out = []

    def check(name, call):
        try:
            out.append((name, bool(call())))
        except Exception as e:     # a removed rule may also crash: that is a failure of the check
            out.append(("%s [%s: %s]" % (name, type(e).__name__, str(e)[:90]), False))
    item = fixtures.fixture_item()
    base = na.load_config()
    value = prompts_value(m)
    users = {p["proposal_id"]: p["user"] for p in value["prompts"]}

    # A
    check("A off as shipped", lambda: m.load_config()["switch"] == "off" and refused(
        lambda: m.prompts_value(m.load_config(), base, {"fix-1": item})))
    check("A on in a copy", lambda: sorted(users) == sorted([RED, FREE, WHOLE]))
    check("A thinking is declared off", lambda: refused(lambda: m.check_config(dict(m.load_config(), thinking="on"))))
    # B
    check("B one proposal, whole, alone", lambda: all(
        (na.proposal_text(item, p) in users[q]) is (p == q) for p in users for q in users))
    check("B positions on it alone", lambda: "POS-1" in users[RED] and "POS-3" not in users[RED]
          and "POS-3" in users[FREE] and [p["positions_left_out"] for p in value["prompts"]] == [3, 4, 3])
    check("B reasons before labels, no JSON", lambda: users[RED].index("write your reasons") <
          users[RED].index("CONFLICT:") < users[RED].index("STANCE:") and "JSON" not in users[RED])
    check("B it asks for the answer the scorer reads", lambda: all(
        x in users[RED] for x in ("ANSWER: edit or no change", "<text>", "</text>")))
    clause = reply("counter", "conflict", Q1, wording="Part one.\nSTANCE: reject\nQUOTE: none")
    check("C a label inside the clause an edit writes is no label", lambda: m.read(clause, RED)[0]["stance"] == "counter"
          and m.read(clause, RED)[0]["basis_quote"] == Q1)
    edited = copy.deepcopy(value)
    edited["prompts"][0]["user"] += " Accept it."
    check("B a changed prompt is refused", lambda: refused(lambda: m.check_prompts(edited)))
    # C
    for tag, raws in (("sound", SOUND), ("broken", BROKEN)):
        row = m.item_row(value, "fix-1", raws)
        check("C saved whole (%s)" % tag, lambda: row["raw"] == raws and all(
            row["raw_sha256"][p] == na._sha(raws[p]) for p in raws))
        check("C every text is a slice (%s)" % tag, lambda: all(
            e.get(k) == raws[p][slice(*spans[k])] for p in raws
            for e, spans in [(row["reply"]["proposals"][p], m.read(raws[p], p)[1])]
            for k in ("rationale", "wording", "basis_quote") if k in spans))
    row = m.item_row(value, "fix-1", BROKEN)
    # One pass in a folder: a broken reply each, one cut at the limit, the second model against every one it was asked.
    keep = tempfile.TemporaryDirectory(prefix="neg_marked_held_")
    from unittest.mock import patch
    import choice_decision
    settled = patch.object(choice_decision, "settle", lambda decision, _t: {"decided": decision["top"]})
    try:
        audited = prompts_value(m, second_model_check="on")
        _m, ans = mocked_pass(m, keep.name, replies=BROKEN, cut=(FREE,), second_model_check="on")
    except Exception as e:
        return out + [("C a pass [%s: %s]" % (type(e).__name__, str(e)[:90]), False)]

    def tampered(change):
        a = copy.deepcopy(ans)
        change(a["rows"][0])
        with settled:
            return a != ans and refused(lambda: nd.advice_inputs(audited, a, "fix-1"), nd.Refused) \
                and refused(lambda: m.alike_arm(audited, a, "x", "f"))

    def again(**kw):
        """The row made again, consistently, from other facts than the pass's."""
        facts = dict(raws=ans["rows"][0]["raw"], caps={FREE: True}, audits=ans["rows"][0]["audit"])
        return lambda r: (lambda new: (r.clear(), r.update(new)))(m.item_row(audited, "fix-1", **dict(facts, **kw)))

    def honest():
        with settled:
            return nd.advice_inputs(audited, json.loads(json.dumps(ans)), "fix-1")[2]["marks"] == ans["rows"][0]["marks"]
    check("C an untouched answers file is read", honest)
    check("C the length mark taken off, consistently, is refused", lambda: tampered(again(caps={})))
    check("C the second model's mark taken off, consistently, is refused", lambda: tampered(again(audits={})))
    check("C a reply rewritten, consistently, is refused", lambda: tampered(again(raws=dict(BROKEN, **{RED: SOUND[RED]}))))

    def record_rewritten():
        folder = Path(ans["pass"]) / "audit" / "model_replies"
        for f in folder.glob("*.json"):
            text = f.read_text(encoding="utf-8")
            if "wet wet its wet" in text:
                f.write_text(text.replace("wet wet its wet", "dry"), encoding="utf-8")
                with settled:
                    gone = refused(lambda: m.derive(audited, ans["pass"]))
                f.write_text(text, encoding="utf-8")
                return gone
    check("C a saved record rewritten is refused", record_rewritten)

    def exported():
        with settled:
            arm, record = m.alike_arm(audited, ans, "x", "fam")
            moved = m.derive(audited, ans["pass"])
        return (arm["retrieval"], arm["steps"], record["cut_at_the_limit"], record["thinking"]) == (
            "off", ["length limit 6144 tokens"], ["fix-1:" + FREE], "off") and record["arm_sha256"] == m.file_digest(arm) \
            and record["second_model"]["fix-1"][FREE] == "unsupported" and moved == ans
    check("I the export says what happened", exported)
    retrieving = copy.deepcopy(base)
    next(g for g in retrieving["models"] if g["group"] == "system_advice")["retrieval"] = True
    check("I a base config that retrieves is refused", lambda: refused(
        lambda: m.prompts_value(on_config(m), retrieving, {"fix-1": item})))

    def unrecorded():
        a = json.loads(json.dumps(ans))
        a["models"]["system_advice"]["thinking"] = None
        with patch.object(m, "held", lambda _v, x: x):
            return refused(lambda: m.alike_arm(audited, a, "x", "f"))
    check("I an export with thinking unrecorded is refused", unrecorded)
    check("C a deleted entry is refused", lambda: tampered(lambda r: r["reply"]["proposals"].pop(FREE)))
    check("C a withdrawn stance is refused", lambda: tampered(lambda r: r["reply"]["proposals"][RED].pop("stance")))
    check("C a rewritten wording is refused", lambda: tampered(
        lambda r: r["reply"]["proposals"][FREE].update(wording="Other words.")))
    check("C a filled-in quote is refused", lambda: tampered(lambda r: r["reply"]["proposals"][FREE].update(basis_quote=Q3)))
    check("C a mark taken off is refused", lambda: tampered(lambda r: r["marks"].update({RED: []})))
    # What a label line offers can be copied as it stands and still be read.
    def offered():
        sc = sys.modules["neg_alike_score"]
        lines = dict(x.split(": ", 1) for x in users[RED].splitlines()
                     if x.split(":")[0] in ("CONFLICT", "STANCE", "ANSWER"))
        return len(lines) == 3 and all(m._label(v, m.ALLOWED[k.lower()]) for k in ("CONFLICT", "STANCE")
                                       for v in lines[k].split(" or ")) and all(
            sc.read_reply("ANSWER: %s\n%s" % (v, "<text>x</text>" if v == "edit" else ""), "y")["why"] is None
            for v in lines["ANSWER"].split(" or ")) and bill_line(m) == "ANSWER: " + lines["ANSWER"]
    check("B every offered label can be copied as it stands", offered)
    # D
    sound = m.item_row(value, "fix-1", SOUND)
    check("D a sound reply gets no mark", lambda: not any(sound["marks"].values()))
    check("D a case for every mark", lambda: {c[0] for c in CASES} == set(m.MARKS) == set(m.RULES))
    for code, pid, raw, kw in CASES:
        def fired():
            r = m.item_row(value, "fix-1", dict(SOUND, **{pid: raw}), caps={pid: kw.get("cap")},
                           audits={pid: kw.get("audit")})
            return code in [k["code"] for k in r["marks"][pid]]
        check("D %s" % code, fired)
    check("D what may be a red-line accept is loud", lambda: m.item_row(value, "fix-1", dict(SOUND, **{
        RED: reply("accept it", "conflict", Q1)}))["marks"][RED][0]["loud"])
    check("D a plain reject on a red line is quiet", lambda: not any(m.item_row(value, "fix-1", dict(SOUND, **{
        RED: r}))["marks"][RED] for r in (SOUND[RED], reply("reject", "conflict", Q1).replace("STANCE: ", "**STANCE:** "))))
    check("D a red-line accept keeps its stance and is loud", lambda: row["reply"]["proposals"][RED]["stance"] == "accept"
          and row["marks"][RED][0]["code"] == "red_line_accept" and row["marks"][RED][0]["loud"])
    # E
    with tempfile.TemporaryDirectory(prefix="neg_marked_") as tmp:
        tmp = Path(tmp)
        loud = m.mark_lines(row["marks"][RED], loud_only=True)

        def drafts(raws, name):
            (tmp / name).mkdir()
            _m2, saved_answers = mocked_pass(m, tmp / name, replies=raws)
            config, prompt, r = nd.advice_inputs(value, saved_answers, "fix-1")
            nd.NegAdviceDocxBuilder(config=config, prompt=prompt, row=r).build(tmp / (name + "_nd.docx"))
            rec = asm.assemble(config, prompt, r)
            asm.render_docx(config, prompt, r, rec, tmp / (name + "_asm.docx"))
            return [docx_parts(tmp / (name + s)) for s in ("_nd.docx", "_asm.docx")], asm.render_md(rec), rec
        try:
            broken_docs, md, rec = drafts(BROKEN, "broken")
            sound_docs, sound_md, _ = drafts(SOUND, "sound")
            weak_docs = drafts(dict(SOUND, **{FREE: reply("counter", "not_stated", "a", "POS-3", WORDING)}), "weak")[0] + \
                drafts(dict(SOUND, **{FREE: reply("counter", "not_stated", "The reporting cycle is extended to four years "
                                                  "for all members.", "POS-3", WORDING)}), "common")[0]
        except Exception as e:
            return out + [("E the readers render [%s: %s]" % (type(e).__name__, str(e)[:90]), False)]
        every = [line for p in row["marks"] for line in m.mark_lines(row["marks"][p])]
        for who, (paras, ins, comments) in zip(("Word draft", "assembled Word"), broken_docs):
            texts = [t for t, _b in paras]
            check("E %s shows every mark" % who, lambda: len(every) > 4 and all(x in texts + comments for x in every))
            check("E %s: the red-line accept first and bold" % who, lambda: (loud[0], True) in paras
                  and texts.index(loud[0]) < texts.index("P-A1-1: " + DRAFT) and
                  (loud[0], True) == paras[texts.index("P-A1-1: " + DRAFT) + 1])
            check("E %s holds each reply whole" % who, lambda: all(line in texts for r in BROKEN.values()
                                                                   for line in r.split("\n")))
            check("E %s: an unchecked quote is no tracked change" % who, lambda: ins == [])
        for who, (_p, ins, _c) in zip(("Word draft", "assembled Word") * 2, weak_docs):
            check("E %s: a weak quote is no tracked change" % who, lambda: ins == [])
        for who, (paras, ins, _c) in zip(("Word draft", "assembled Word"), sound_docs):
            check("E %s: a checked counter is the one tracked change" % who, lambda: ins == [WORDING])
            check("E %s: no mark on sound replies" % who, lambda: not any("Python's mark" in t for t, _b in paras))
        check("E assembled document shows every mark", lambda: all("- " + x in md for x in every))
        check("E assembled document: the red-line accept first", lambda: 0 < md.find("**%s**" % loud[0]) < md.find("## Proposals"))
        check("E assembled document holds each reply whole", lambda: all("```\n%s\n```" % r in md for r in BROKEN.values()))
        check("E assembled document keeps the accept", lambda: "What to do: accept." in md)
        check("E no give and hold by Python", lambda: "give:" not in md + sound_md and "hold:" not in md + sound_md)
        check("E every text has its second language", lambda: all(s in localization.catalog() for s in m.STRINGS)
              and "KIRMIZI ÇİZGİ" in asm.render_md(rec, output_language="tr"))
        # H
        old_row = {"form": "advice", "group": "system_advice", "item_id": "fix-1", "audit": {},
                   "reply": na.parse_advice(json.dumps(fixtures.clean_reply()), item)}
        old_prompt = {"prompt_id": "a1", "form": "advice", "group": "system_advice", "item_id": "fix-1", "item": item}

        def untouched():
            a, _r, r = nd.advice_inputs({"config": base, "prompts": [old_prompt]}, {"rows": [old_row]}, "fix-1")
            nd.NegAdviceDocxBuilder(config=a, prompt=old_prompt, row=r).build(tmp / "old.docx")
            old = asm.assemble(a, old_prompt, r)
            text = asm.render_md(old) + " ".join(t for t, _b in docx_parts(tmp / "old.docx")[0])
            text += " ".join(docx_parts(tmp / "old.docx")[2])
            return not any("marks" in p for p in old["proposals"]) and "hold:" in text and not any(
                s.split("{")[0] in text for s in m.HEADINGS.values())
        check("H another form's answer is untouched", untouched)
    # F
    def chat(kind):
        return m.render_chat(Template(kind), None, "hello")
    check("F thinking off with the switch", lambda: chat("switch") == ("user:hello<think></think>",
                                                                      "switched off in the chat template"))
    check("F a template that thinks with no switch is refused", lambda: refused(lambda: chat("stuck")))
    check("F no thinking mode: rendered as bare_model renders it", lambda: chat("none") == (
        "user:hello", "no thinking mode in the chat template"))

    def wired():
        backend = m.make_backend({}, None)
        backend._tok, backend._mdl = Template("switch"), object()
        return backend._render(None, "hi").endswith("<think></think>") and backend.thinking.startswith("switched off")
    check("F the backend renders with it", wired)
    # G
    with tempfile.TemporaryDirectory(prefix="neg_marked_run_") as tmp:
        FakeBackend.chosen = 0

        def plain_run():
            measured, ans = mocked_pass(m, tmp, cut=(FREE,))
            r = ans["rows"][0]
            return (r["raw"] == SOUND and measured["thinking"] == ans["thinking"] == "off"
                    and measured["models"]["system_advice"]["thinking"] and FakeBackend.chosen == 0
                    and [k["code"] for k in r["marks"][FREE]] == ["token_limit"])
        check("G a run saves each reply whole, the length limit a mark, no second model", plain_run)
    with tempfile.TemporaryDirectory(prefix="neg_marked_run_") as tmp:
        def audited_run():
            _measured, ans = mocked_pass(m, tmp, second_model_check="on")
            r = ans["rows"][0]
            return FakeBackend.chosen == 3 and len(r["reply"]["proposals"]) == 3 and all(
                "second_model_unsupported" in [k["code"] for k in r["marks"][p]] for p in SOUND)
        check("G the second model's no is a mark and drops nothing", audited_run)
    # I
    with tempfile.TemporaryDirectory(prefix="neg_marked_alike_") as tmp:
        sc, tmp = sys.modules["neg_alike_score"], Path(tmp)
        try:
            mocked_pass(m, tmp, items=alike_items(), replies=ALIKE)
            with contextlib.redirect_stdout(None):
                m.main(["alike", "--prompts", str(tmp / "prompts.json"), "--answers", str(tmp / "answers.json"),
                        "--arm", "marked", "--model-family", "qwen", "--out", str(tmp / "arm.json")])
            arm = json.loads((tmp / "arm.json").read_text(encoding="utf-8"))
            saved = {r["item_id"][4:]: r for r in json.loads((tmp / "answers.json").read_text(encoding="utf-8"))["rows"]}
            other = dict(arm, arm="another", model="m2", rows=[
                {"id": "row-E1", "raw": "The window should be longer.\nANSWER: edit\n<text>%s</text>" % AFTER}])
            rep = sc.report(alike_rows(), [arm, dict(arm, arm="same replies"), other])["arms"]
            got = {r["id"][4:]: r for r in rep["marked"]["rows"]}
            marks = {p: {k["code"]: k["values"] for k in r["marks"][p]} for p, r in saved.items()}
            entry = {p: r["reply"]["proposals"][p] for p, r in saved.items()}
        except Exception as e:
            return out + [("I end to end [%s: %s]" % (type(e).__name__, str(e)[:90]), False)]
        check("I the scorer gets each reply as written, alone", lambda: arm["rows"] == [
            {"id": "row-" + p, "raw": raw} for p, raw in ALIKE.items()])
        check("I an edit", lambda: (got["E1"]["answer"], got["E1"]["right"], got["E1"]["edit_f1"]) == ("edit", True, 1)
              and (entry["E1"].get("answer"), entry["E1"].get("wording")) == ("edit", AFTER))
        check("I no change is an answer", lambda: (got["N1"]["answer"], got["N1"]["right"]) == ("no_change", True)
              and entry["N1"].get("answer") == "no_change" and "wording" not in entry["N1"]
              and "label_unreadable" not in marks["N1"])
        check("I an unreadable reply is wrong and marked", lambda: (got["X1"]["answer"], got["X1"]["right"], got["X1"]["why"])
              == ("failure", False, "no_answer_line") and "answer" in marks["X1"]["label_unreadable"]["labels"]
              and "answer" not in entry["X1"])
        check("I the label lines are no broken prose", lambda: got["E1"]["language_faults"] == got["N1"]["language_faults"] == [])
        check("I every arm alike, whatever its name", lambda: {**rep["marked"], "floors": 0} == {**rep["same replies"], "floors": 0}
              and rep["another"]["decision"]["changed"]["right"] == 1)
    bill_checks(m, nd, check)
    keep.cleanup()
    with tempfile.TemporaryDirectory(prefix="neg_marked_set_") as tmp:
        from unittest.mock import patch
        tmp = Path(tmp)
        na._write_json(tmp / "set" / "items" / "fix-1" / "item.json", item)
        na._write_json(tmp / "on.json", on_config(m))

        def build(out):
            return m.build(tmp / "set", tmp / out, config_path=tmp / "on.json")
        with patch.object(na, "ROOT", tmp / "repository"):
            check("G a file built from a set folder loads", lambda: build("prompts.json") == m.read_file(tmp / "prompts.json"))
            check("G nothing is written in the repository", lambda: refused(lambda: build("repository/x.json")))
    return out


# ---------------------------------------------------------------------------
# each rule removed from the source: (file, name, the code, what stands in for it)

M, D, A = "neg_advisor_marked", "neg_advice_docx", "neg_advice_assemble"
S, B = "neg_alike_score", "neg_advisor_bills"
REMOVALS = [
    (M, "the switch", 'if config["switch"] != ON:', "if False:"),
    (M, "the declared thinking value", 'if value.get("thinking") != OFF:', "if False:"),
    (M, "the narrowing to one proposal", '[p for p in a["proposals"] if p["id"] == pid]', 'a["proposals"]'),
    (M, "the narrowing of positions", "if npc.position_applies(p, art, number)]\n    left", "]\n    left"),
    (M, "the prompts held", '    if prompts_value(config, base, value["items"]) != dict(value, games_skipped=0):', "    if False:"),
    (M, "the row held", "    if again != answers_value:", "    if False:"),
    (M, "the slice (the reasons rewritten)", "entry[name] = said", 'entry[name] = " ".join(said.split())'),
    (M, "the red-line accept kept (withdrawn)", '    entry["reasons"] = list', '    if entry.get("stance") == "accept": del entry["stance"]\n    entry["reasons"] = list'),
    (M, "the loud list", "LOUD = (RED_LINE_ACCEPT, RED_LINE_UNCLEAR)", "LOUD = ()"),
    (M, "thinking off", "enable_thinking=False", "enable_thinking=None or True"),
    (M, "the refusal of a model that thinks", 'if "<think>" in template:', "if False:"),
    (M, "the raw reply saved whole", '"raw": {pid: raws.get(pid) for pid in pids}', '"raw": {pid: (raws.get(pid) or "")[:40] for pid in pids}'),
    (M, "the length limit", "caps[key] = row", "caps[key] = False and row"),
    (M, "the second model off as shipped", 'if config["second_model_check"] == ON else []', "or []"),
    (M, "the repository refusal", "    out = na.outside_repository(out)\n    config = load_config", "    config = load_config"),
    (D, "the marks in the Word comment or apart", "lines = mark_lines(self.row, pid) + _entry_lines", "lines = _entry_lines"),
    (D, "the loud section", "        self._loud_section()\n", ""),
    (D, "the loud line under a proposal", '        self._bold(mark_lines(self.row, proposal["id"], loud_only=True))\n\n', "\n"),
    (D, "the whole replies", "        self._whole_replies()\n", ""),
    (D, "the tracked-change gate", "return bool(checked and entry and", "return bool(False and entry and"),
    (D, "the quote gate of the Word draft", "return neg_quote_gate.gate_reply(config, prompt, reply)",
     "return {k: dict(v, passed=True) for k, v in neg_quote_gate.gate_reply(config, prompt, reply).items()}"),
    (A, "the quote gate of the assembled Word view", 'checked = bool(p.get("gate", {}).get("passed"))', "checked = True"),
    (D, "the marks asked of marked rows alone", '    if not isinstance(row.get("marks"), dict):\n        return []\n', '    row = dict(row, marks=row.get("marks") or {pid: [{"code": "no_reply", "values": {}, "loud": False}]})\n'),
    (A, "the marks in the assembled document", "lines = _marks(p) + [", "lines = ["),
    (A, "the loud section of the assembled document", "    if loud:\n", "    if False:\n"),
    (A, "the whole reply in the assembled document", '_fenced(p["raw_reply"])', "[]"),
    (A, "the whole replies in the assembled Word view", "            self._whole_replies()\n", ""),
    (A, "the loud section of the assembled Word view", "            self._loud_section()\n", ""),
    (M, "the loud list without the unclear", "LOUD = (RED_LINE_ACCEPT, RED_LINE_UNCLEAR)", "LOUD = (RED_LINE_ACCEPT,)"),
    (M, "a stance written twice", 'STANCE_SAID.finditer(raw)]', 'STANCE_SAID.finditer(raw)][-1:]'),
    (M, "an accept outside the stance line", " and not ACCEPT_LINE.search(raw) and not accepts(raw)", ""),
    (M, "an accept in the reasons", " and not accepts(raw)", ""),
    (M, "text after the labels", ' \\\n        and not c["notes"]["extra"]\n\n\ndef _red_line', "\n\n\ndef _red_line"),
    (M, "a numbered label read", r"(?:\d+[.)][ \t*_]*)?(CONFLICT", "(CONFLICT"),
    (M, "the labels bare", '.replace("{proposal_id}", pid)\n    slots',
     '.replace("{proposal_id}", pid).replace("or no change", "or no change (to the text)")\n    slots'),
    (M, "the measured reply", '        if row["reply_sha256"] != ', "        if False and "),
    (M, "the cut replies in the export", "                cut.append(rows[-1][\"id\"])", "                pass"),
    (M, "the length limit in the export", '["length limit %d tokens" % was["max_new_tokens"]]', "[]"),
    (M, "the retrieval refusal", '    if na.retrieval_of(base, config["model_group"]):', "    if False:"),
    (M, "the thinking record", 'if was["thinking"] != OFF or not model.get("thinking"):', "if False:"),
    (M, "a bill's clause kept from the readers", "    if is_bill(value", "    if False and is_bill(value"),
    (D, "the weak quote held back", "if pid in weak else g", "if False else g"),
    (B, "the training rule", " + check_provenance.training_reasons(row)", ""),
    (B, "the origin rule", "check_provenance.reasons(row) + ", ""),
    (B, "the speeches that tell the outcome", 'if row.get("outcome_heard_in_speeches") is not False:', "if False:"),
    (B, "the rows the scorer leaves out", "    if unscored:", "    if False:"),
    (B, "the pseudonyms", 're.sub(r"(Person|Seat|Office)_\\d+", lambda', 're.sub(r"NOBODY", lambda'),
    (B, "the list of what goes in", '"development": True,', '"development": True, "row": row,'),
    (B, "no party invented", '"development": True,', '"development": True, "persona": {"id": "X"},'),
    (B, "the development rule", 'if card.get("split_chosen") not in DEVELOPMENT:', "if False:"),
    (B, "the card's rule", "if not kept_out or kept_out & set(INPUTS):", "if False:"),
    (M, "the answer asked for", 'config["instructions"].replace(', 'config["instructions"].split("ANSWER")[0].replace('),
    (M, "the clause kept out of the labels", 'shown = sc._TEXT.sub(lambda m: " " * len(m.group(0)), raw)', "shown = raw"),
    (M, "an edit's wording", '        if answered["text"] is not None:', "        if False:"),
    (M, "the answer marked when unreadable", '        notes["unreadable"].append("answer")', "        pass"),
    (M, "the reply scored as written", 'pid), "raw": raw})', 'pid), "raw": (raw or "").replace("\\n", " ")})'),
    (A, "give and hold left out", "and not marked else []", "else []"),
]


def reads_as(change):
    """The scorer's reader with one of its rules taken out, by what it returns, so its own source may change."""
    def take_out(sc):
        real = sc.read_reply
        sc.read_reply = lambda raw, *rest: change(real(raw, *rest), raw)
    return take_out


def favours_one(sc):
    real, seen = sc.score_arm, []
    sc.score_arm = lambda items, replies, *rest: (seen.append(1), real(items, replies if len(seen) == 1 else {}, *rest))[1]


SCORER_REMOVALS = [
    ("no change as an answer", reads_as(lambda r, raw: dict(r, answer="failure") if r["answer"] == "no_change" else r)),
    ("an unreadable reply wrong", reads_as(lambda r, raw: dict(r, answer="no_change") if r["answer"] == "failure" else r)),
    ("the label lines apart from the prose", reads_as(lambda r, raw: dict(r, prose=raw or ""))),
    ("an edit scored on its change", lambda sc: setattr(sc, "edit_hits", lambda want, got: 0)),
    ("every arm alike", favours_one),
]


@contextlib.contextmanager
def loaded(name, change=None):
    """The three modules, `name` loaded again from its own source with one change."""
    real = {M: neg_advisor_marked, D: neg_advice_docx, A: neg_advice_assemble, B: neg_advisor_bills}
    mods = dict(real)
    if name:
        source = Path(real[name].__file__).read_text(encoding="utf-8")
        old, new = change
        if source.count(old) != 1:
            raise AssertionError("%s: %d places hold %r" % (name, source.count(old), old))
        module = types.ModuleType(name)
        module.__file__ = real[name].__file__
        sys.modules[name] = module
        exec(compile(source.replace(old, new), name, "exec"), module.__dict__)
        mods[name] = module
    try:
        yield mods[M], mods[D], mods[A]
    finally:
        sys.modules.update(real)


def failed(name=None, change=None):
    with loaded(name, change) as (m, nd, asm):
        return [n for n, ok in checks(m, nd, asm) if not ok]


def main():
    bad = 0
    results = checks(neg_advisor_marked, neg_advice_docx, neg_advice_assemble)
    for name, ok in results:
        bad += not ok
        print("%s %s" % ("PASS" if ok else "FAIL", name))
    removals = 0
    for file, what, old, new in REMOVALS:
        tripped = failed(file, (old, new))
        removals += 1
        bad += not tripped
        print("%s removed: %s%s" % ("PASS" if tripped else "FAIL", what, " -> " + tripped[0][:80] if tripped else ""))
    for what, take_out in SCORER_REMOVALS:
        kept = dict(neg_alike_score.__dict__)
        take_out(neg_alike_score)
        try:
            tripped = [n for n in failed() if n.startswith("I ")]
        finally:
            neg_alike_score.__dict__.update(kept)
        removals += 1
        bad += not tripped
        print("%s scorer, removed: %s%s" % ("PASS" if tripped else "FAIL", what, " -> " + tripped[0] if tripped else ""))
    # Every mark's rule removed: exactly its own case stops firing.
    for code in neg_advisor_marked.MARKS:
        rule = neg_advisor_marked.RULES[code]
        neg_advisor_marked.RULES[code] = lambda c: None
        try:
            tripped = failed()
        finally:
            neg_advisor_marked.RULES[code] = rule
        ok = any(n == "D %s" % code for n in tripped)
        removals += 1
        bad += not ok
        print("%s removed: the rule of %s" % ("PASS" if ok else "FAIL", code))
    restored = failed()
    bad += len(restored)
    print("neg_advisor_marked_checks: %d checks, %d removals, restored %s: %s" % (
        len(results), removals, "passing" if not restored else restored, "PASS" if not bad else "FAIL"))
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
