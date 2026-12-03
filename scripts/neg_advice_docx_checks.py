"""Check 837 (NEG-ADVICE-DOCX-A): scripts/neg_advice_docx.py renders a saved negotiation advice answer as a Word
draft with real tracked changes and margin comments, on an invented fixture written to a temporary folder.

Proved by opening the produced .docx as a zip: word/document.xml holds a w:del of the proposal text and a w:ins of the
counter wording whose quote Python found in the document; word/comments.xml holds the comment with that entry's
reasoning and quote, authored by the advising agent; the entry whose quote is not in the document is NOT a tracked
change and stands apart with finding_record.MODEL_FINDING_MARK, and so do the trades. Malformed replies (a reasons
string, non-string reasons, proposals as a list, a trade with no get, an alignment that is no object, an entry for a
proposal the item does not have) render, each part apart with the mark and its reason, none a tracked change. Every
render runs with sockets blocked and must load no model library. A game item, a non-.docx output and an output over
an input are refused. The render in the second language (tr) carries its mark and every text has a tr row. The demo
offers a draft only when its source record names a declared development case, with that id as the document id. The
inputs are byte for byte unchanged. Neutralised three times (the quote gate passing everything; the insert written
as a plain run; the comment author made the drafter), each failed, restored, passed. Nothing under durable/,
ontology/ or config/ is written.
"""
from __future__ import annotations

import contextlib
import hashlib
import json
import re
import socket
import sys
import tempfile
import zipfile
from pathlib import Path
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
for _p in (str(HERE), str(ROOT / "benchmark" / "baselines"), str(ROOT / "tools")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
ITEM_ID = "fx-advice-1"
MODEL_LIBRARIES = ("torch", "transformers", "vllm", "anthropic", "openai")

PROPOSAL_1 = "Each member shall report its figures every six months to the secretariat."
COUNTER_1 = "Each member shall report its figures once a year to the secretariat."
QUOTE_1 = "We can report once a year, not more often."
PROPOSAL_2 = "The fund shall be held by the host member alone."
COUNTER_2 = "The fund shall be held jointly by all members."
QUOTE_2 = "This sentence appears nowhere in the document text at all."
PROPOSAL_3 = "Meetings shall be held in the first week of each quarter."
QUOTE_3 = "Meetings shall be held in the first week of each quarter."
RATIONALE_1 = "Half-yearly reporting is beyond the capacity the persona stated in round one."
BAD_COUNTER = "A malformed entry's wording that must never become a tracked change."
UNKNOWN_PID = "P-Z9-9"


def fixture_item(item_id=ITEM_ID):
    return {
        "item_id": item_id, "round": 2, "process": "invented fixture process",
        "persona": {"id": "ALPHA", "kind": "single"},
        "parties": [{"id": "ALPHA", "kind": "single"}, {"id": "BETA", "kind": "single"}],
        "positions": [
            {"id": "POS-1", "party": "ALPHA", "round": 1, "article": "A1", "proposal": 1, "stance": "oppose",
             "quote": QUOTE_1},
            {"id": "POS-2", "party": "BETA", "round": 1, "article": "A2", "proposal": 1, "stance": "support",
             "quote": "The host member should hold the fund."}],
        "articles": [
            {"id": "A1", "title": "Reporting",
             "paragraphs": [{"id": "PAR-1", "text": "Members report on their progress."}],
             "proposals": [{"id": "P-A1-1", "text": PROPOSAL_1}]},
            {"id": "A2", "title": "Fund",
             "paragraphs": [{"id": "PAR-2", "text": "A common fund is set up."}],
             "proposals": [{"id": "P-A2-1", "text": PROPOSAL_2}, {"id": "P-A2-2", "text": PROPOSAL_3},
                           {"id": "P-A2-3", "text": "The fund shall be reviewed after three years."}]}],
        "round_index": [{"id": "A1", "title": "Reporting"}, {"id": "A2", "title": "Fund"}],
        "previous_index": [], "trades_on_record": [], "layers": []}


def good_reply():
    return {"proposals": {
        "P-A1-1": {"id": "P-A1-1", "conflict": "conflict", "stance": "counter", "wording": COUNTER_1,
                   "basis": "on_record", "basis_quote": QUOTE_1, "rationale": RATIONALE_1, "reasons": ["POS-1"]},
        "P-A2-1": {"id": "P-A2-1", "conflict": "conflict", "stance": "counter", "wording": COUNTER_2,
                   "basis": "inferred", "basis_quote": QUOTE_2, "reasons": ["POS-2"]},
        "P-A2-2": {"id": "P-A2-2", "conflict": "no_conflict", "stance": "accept", "basis_quote": QUOTE_3,
                   "reasons": []}},
        "trades": [{"give": "P-A2-2", "get": "P-A1-1"}], "approach": ["BETA"], "alignment": {}, "state": {},
        "unknown_ids": 0}


def malformed_replies():
    """(name, reply, the reasons that must show): each a model reply a render must survive."""
    entries = good_reply()["proposals"]
    one = {"proposals": {
        "P-A1-1": dict(entries["P-A1-1"], wording=BAD_COUNTER, reasons="POS-1"),        # reasons a string
        "P-A2-1": dict(entries["P-A2-1"], wording=BAD_COUNTER, basis_quote=QUOTE_1, reasons=[1, None]),
        "P-A2-2": entries["P-A2-2"],
        UNKNOWN_PID: {"id": UNKNOWN_PID, "stance": "counter", "wording": BAD_COUNTER, "basis_quote": QUOTE_1}},
        "trades": [{"give": "P-A2-2"}], "approach": ["BETA"], "alignment": {"A1": "aligned"}, "state": {}}
    two = {"proposals": [dict(entries["P-A1-1"], wording=BAD_COUNTER)], "trades": "none", "approach": "BETA",
           "alignment": [], "state": {"A1": 3}}
    return [("fields", one, 5), ("shapes", two, 5)]


def fixture_files(folder, item_id=ITEM_ID, reply=None, tag=""):
    """(prompts path, answers path) of the invented fixture, written under `folder`; the config is the shipped
    advice prompt config, read and never written. A game item rides beside it, for the refusal."""
    import neg_advisor as na
    item = fixture_item(item_id)
    game = {"item_id": "fx-game", "game": {"issues": []}, "persona": {"id": "ALPHA", "kind": "single"},
            "parties": [{"id": "ALPHA", "kind": "single"}]}
    prompts = {"schema": na.SCHEMA, "config": na.load_config(), "prompts": [
        {"prompt_id": "a0001", "group": "system_advice", "form": "advice", "item_id": item_id, "item": item},
        {"prompt_id": "a0002", "group": "system_advice", "form": "advice", "item_id": "fx-game", "item": game}]}
    answers = {"schema": na.ANSWERS_SCHEMA, "prompts_sha256": None, "rows": [
        {"prompt_id": "a0001", "group": "system_advice", "form": "advice", "item_id": item_id,
         "reply": good_reply() if reply is None else reply, "audit": {"P-A1-1": "supported"}},
        {"prompt_id": "a0002", "group": "system_advice", "form": "advice", "item_id": "fx-game",
         "reply": {"deal": {}, "trades": []}, "audit": {}}]}
    p, a = Path(folder) / ("prompts%s.json" % tag), Path(folder) / ("answers%s.json" % tag)
    p.write_text(json.dumps(prompts), encoding="utf-8")
    a.write_text(json.dumps(answers), encoding="utf-8")
    return p, a


def _paragraph_texts(xml):
    from lxml import etree
    root = etree.fromstring(xml)
    out = []
    for p in root.iter(W + "p"):
        out.append("".join(t.text or "" for t in p.iter(W + "t", W + "delText")))
    return root, out


def _read_docx(docx_path):
    with zipfile.ZipFile(docx_path) as z:
        names = set(z.namelist())
        if "word/comments.xml" not in names:
            return None
        doc_root, paras = _paragraph_texts(z.read("word/document.xml"))
        com_root, _ = _paragraph_texts(z.read("word/comments.xml"))
    ins = ["".join(t.text or "" for t in e.iter(W + "t")) for e in doc_root.iter(W + "ins")]
    dels = ["".join(t.text or "" for t in e.iter(W + "delText")) for e in doc_root.iter(W + "del")]
    comments = [(c.get(W + "author"), "\n".join("".join(t.text or "" for t in p.iter(W + "t"))
                                                for p in c.iter(W + "p"))) for c in com_root.iter(W + "comment")]
    return doc_root, paras, ins, dels, comments


def inspect(docx_path, mark):
    """The failures found in one produced draft of the good reply (empty when it is right)."""
    read = _read_docx(docx_path)
    if read is None:
        return ["no word/comments.xml part"]
    doc_root, paras, ins, dels, comments = read
    bad = []
    if ins != [COUNTER_1]:
        bad.append("tracked inserts are %r, not the one checked counter wording" % ins)
    if dels != [PROPOSAL_1]:
        bad.append("tracked deletions are %r, not the one checked proposal text" % dels)
    if len(comments) != 2:
        bad.append("%d comments, not 2 (the checked counter and the checked accept)" % len(comments))
    first = next((body for _a, body in comments if "P-A1-1" in body), "")
    if RATIONALE_1 not in first or QUOTE_1 not in first:
        bad.append("the checked counter's comment lacks its reasoning or its quote")
    if any(author != "Shimmer / NEG_ADVISOR" for author, _b in comments):
        bad.append("a comment author is not the advising agent: %r" % [a for a, _b in comments])
    refs = len(list(doc_root.iter(W + "commentReference")))
    if refs != len(comments):
        bad.append("%d comment references for %d comments" % (refs, len(comments)))
    if any(COUNTER_2 in text for text in ins) or any(PROPOSAL_2 in text for text in dels):
        bad.append("the unchecked counter became a tracked change")
    # Apart: the unchecked entry's heading is followed by the mark, and its wording is shown as text.
    try:
        at = next(i for i, t in enumerate(paras) if re.fullmatch(r".*P-A2-1", t) and i > 0
                  and any(mark == x for x in paras[i:i + 2]))
    except StopIteration:
        bad.append("the unchecked entry P-A2-1 does not stand apart with the model mark")
    else:
        if not any(COUNTER_2 in x for x in paras[at:at + 8]):
            bad.append("the unchecked entry's wording is not shown apart")
    if sum(1 for t in paras if t == mark) < 3:
        bad.append("fewer than 3 marked items apart (the unchecked entry, the trades, whom to approach)")
    if not any(t.rstrip().endswith("P-A2-3.") for t in paras):
        bad.append("the proposal with no advice is not named")
    return bad


def inspect_malformed(docx_path, mark, marked, unknown_text):
    """The failures in a draft of a malformed reply: no tracked change from a malformed part, at least `marked`
    marked items apart, the unknown proposal id named apart with its reason when present."""
    read = _read_docx(docx_path)
    if read is None:
        return ["no word/comments.xml part"]
    _root, paras, ins, _dels, _comments = read
    bad = []
    if any(BAD_COUNTER in text for text in ins):
        bad.append("a malformed entry's wording became a tracked change")
    if sum(1 for t in paras if t == mark) < marked:
        bad.append("%d marked items apart, fewer than %d" % (sum(1 for t in paras if t == mark), marked))
    if unknown_text and not any(unknown_text in t for t in paras):
        bad.append("the entry for an unknown proposal id is not set apart with its reason")
    if unknown_text and any("P-A1-1" in t for t in paras if t.rstrip().endswith(("P-A2-3.", "P-A1-1."))):
        bad.append("a malformed entry is also said to be no advice")
    return bad


@contextlib.contextmanager
def no_network():
    """Every socket connection refused for the block's span: a render that reaches for a network or a model
    server fails loudly here."""
    def refuse(*_a, **_k):
        raise OSError("check 837: the render tried to open a network connection")
    with patch.object(socket.socket, "connect", refuse), patch.object(socket, "create_connection", refuse):
        yield


def check():
    import localization
    import finding_record
    import neg_advice_docx as nd
    import neg_quote_gate
    import docx_builder
    import build_demo
    mark = finding_record.MODEL_FINDING_MARK
    loaded_before = {m for m in MODEL_LIBRARIES if m in sys.modules}
    steps = []
    with tempfile.TemporaryDirectory(prefix="neg_advice_docx_") as tmp:
        tmp = Path(tmp)
        prompts, answers = fixture_files(tmp)
        before = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (prompts, answers)}

        def run(name, lang="en", p=prompts, a=answers, item=ITEM_ID):
            out = tmp / name
            with no_network():
                counts = nd.render_files(p, a, item, out, output_language=lang)
            return out, counts

        out, counts = run("en.docx")
        bad = inspect(out, mark)
        if bad:
            return ("FAIL", "the draft is wrong: " + "; ".join(bad))
        if counts != {"tracked_changes": 1, "comments": 2, "apart": 3, "no_entry": 1, "malformed": 0,
                      "unread": False}:
            return ("FAIL", "counts %r" % counts)
        steps.append("en draft right")

        tr_mark = localization.text(mark, "tr")
        if tr_mark == mark:
            return ("FAIL", "the model mark has no row in the second language (tr)")
        missing = [s for s in nd.STRINGS if s not in localization.catalog()]
        if missing:
            return ("FAIL", "no row in the second language (tr) for: %s" % missing)
        out_tr, _ = run("tr.docx", "tr")
        bad = inspect(out_tr, tr_mark)
        if bad:
            return ("FAIL", "the draft in the second language (tr) is wrong: " + "; ".join(bad))
        steps.append("tr draft right")

        # Malformed replies: each renders, each bad part apart with the mark and its reason, none applied.
        unknown_reason = localization.text("The proposal id is not one of this document's proposals.")
        for name, reply, marked in malformed_replies():
            mp, ma = fixture_files(tmp, reply=reply, tag="_" + name)
            try:
                m_out, m_counts = run("m_%s.docx" % name, p=mp, a=ma)
            except Exception as e:
                return ("FAIL", "the malformed reply %s crashed the render: %s: %s" % (name, type(e).__name__, e))
            bad = inspect_malformed(m_out, mark, marked, unknown_reason if name == "fields" else None)
            if bad or m_counts["malformed"] < 4 or m_counts["tracked_changes"]:
                return ("FAIL", "malformed reply %s: %s; counts %r" % (name, "; ".join(bad), m_counts))
        steps.append("malformed replies set apart")

        # Neutralise 1: the gate passes every entry, so the unchecked counter would be applied.
        real = neg_quote_gate.check_entry
        with patch.object(neg_quote_gate, "check_entry",
                          lambda e, s, p=None: dict(real(e, s, p), passed=e is not None)):
            out_n1, _ = run("n1.docx")
        if not inspect(out_n1, mark):
            return ("FAIL", "neutralised (gate passes all) and the check still passed")
        # Neutralise 2: the insert is written as a plain run (no w:ins).
        with patch.object(docx_builder.AmendmentDocxBuilder, "_make_ins_run",
                          lambda self, text, amendment=None: self._make_run(text)):
            out_n2, _ = run("n2.docx")
        if not inspect(out_n2, mark):
            return ("FAIL", "neutralised (no w:ins) and the check still passed")
        # Neutralise 3: the comment author is the drafter, not the advising agent.
        with patch.object(docx_builder, "comment_author", lambda a: ("Shimmer / AMENDMENT_DRAFTER", "AD")):
            out_n3, _ = run("n3.docx")
        if not inspect(out_n3, mark):
            return ("FAIL", "neutralised (drafter as author) and the check still passed")
        steps.append("3 neutralisations failed")
        out_r, _ = run("restored.docx")
        if inspect(out_r, mark):
            return ("FAIL", "restored and the check did not pass")
        steps.append("restored passed")

        loaded = {m for m in MODEL_LIBRARIES if m in sys.modules} - loaded_before
        if loaded:
            return ("FAIL", "the render loaded a model library: %s" % sorted(loaded))
        steps.append("no socket opened, no model library loaded")

        # Refusals: a non-.docx output, an unknown item, a game item, an output over an input.
        over = tmp / "answers_over.docx"
        over.write_bytes(answers.read_bytes())
        for args, why in (((prompts, answers, ITEM_ID, tmp / "x.txt"), "not a .docx"),
                          ((prompts, answers, "nope", tmp / "y.docx"), "unknown item"),
                          ((prompts, answers, "fx-game", tmp / "g.docx"), "game item"),
                          ((prompts, over, ITEM_ID, over), "output over an input")):
            try:
                nd.render_files(*args)
            except nd.Refused:
                continue
            return ("FAIL", "not refused: %s" % why)
        if over.read_bytes() != answers.read_bytes():
            return ("FAIL", "the refused overwrite changed its input")
        steps.append("4 refusals held")

        # The demo: a draft of an item that is no declared development case is refused; one whose source record
        # names a declared case is offered byte for byte under that id; a draft changed after its record, refused.
        dev = sorted(build_demo.dev_case_ids())
        if not dev:
            return ("FAIL", "no declared development case found under benchmark/dev_cases/")
        try:
            build_demo.build(tmp / "demo_refused", {"synthetic": {"advice": out}}, test_material=True)
            return ("FAIL", "the demo offered a draft of an undeclared item")
        except build_demo.Refused:
            pass
        dp, da = fixture_files(tmp, item_id=dev[0], tag="_dev")
        dev_out, _ = run("dev.docx", p=dp, a=da, item=dev[0])
        data = build_demo.build(tmp / "demo", {"synthetic": {"advice": dev_out}}, test_material=True)
        offered = [d for c in data["cases"] for d in c["downloads"] if d["source"] == "advice"]
        if len(offered) != 1 or offered[0]["document_id"] != dev[0] \
                or (tmp / "demo" / offered[0]["href"]).read_bytes() != dev_out.read_bytes():
            return ("FAIL", "the demo does not offer the draft byte for byte under its item id: %r" % offered)
        dev_out.write_bytes(dev_out.read_bytes() + b"\0")
        try:
            build_demo.build(tmp / "demo_stale", {"synthetic": {"advice": dev_out}}, test_material=True)
            return ("FAIL", "the demo offered a draft its source record does not describe")
        except build_demo.Refused:
            pass
        steps.append("demo holds the draft to a declared case")

        after = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (prompts, answers)}
        if after != before:
            return ("FAIL", "an input file changed")
    return ("PASS", "; ".join(steps) + "; inputs unchanged")


if __name__ == "__main__":
    status, detail = check()
    print(status, detail)
    raise SystemExit(0 if status == "PASS" else 1)
