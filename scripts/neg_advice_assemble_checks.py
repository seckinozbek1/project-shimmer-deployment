"""Check 846 (NEG-ADVICE-ASSEMBLE-A): scripts/neg_advice_assemble.py assembles one saved
negotiation advice answer into one coherent document, and tools/neg_advice_assemble_batch.py does it for one arm.
Executed on invented fixtures in a temporary folder (check 837's item, extended), with sockets refused; no model.

Proved:
 1  every proposal of the item appears exactly once in the assembled document, withdrawn ones apart;
 2  no advice field appears that the answers file does not hold: no stance line for a proposal whose answer has no
    stance (withdrawn, dropped, no entry), and the reader version shows no stance the answer lacks;
 3  every Python-supplied part carries its mark and every model-written one its own: the strategy line "Written by
    the model."; give and hold under "computed by Python from the model's own labels"; an on_record quote of an answer
    Python's position checks ran over "filled by Python"; a cited position "cited by the model"; an own position the
    model did not cite "found by Python, not cited by the model"; a cited passage "text printed by Python", one outside
    its article flagged;
 4  give and hold only where the model wrote a stance, never on a withdrawn or dropped entry, and never naming a
    position id the model did not cite;
 5  a withdrawn entry stands apart, with the entry as the model first wrote it read from the saved records, and is
    never a tracked change;
 6  the Word view gates a tracked change on the model's RAW quote: a counter whose quote Python filled is no tracked
    change when the model's own quote is not in the document, or when the records are not given (said so), and is one
    when the model's own quote is found;
 7  an old answers file (no rationale, no strategy, no position checks) renders with Python's summary under its own
    heading and "the model wrote no reasoning", and its Word view keeps check 837's tracked change;
 8  the reader version (<item>_MODEL_ONLY.md) holds only model-written parts: no give and hold, passage text, summary,
    status or arm name;
 9  the batch tool, for the new Shimmer (with pass folders), the rerun's arm (rationale and strategy), B1 and the cloud:
    four files per item, INDEX.md, a counts JSON with no item id and no text, the proposal_checklist shim counted,
    exclusive create, refusals on a missing input, another prompts file's answers or pass folder, inputs unchanged;
10  check 837 still passes, and every new text has a row in the second language (tr).
Neutralised eight times (the filled-quote mark dropped; the strategy's model mark dropped; the give-and-hold Python
mark dropped; Python writing a stance on a proposal with none; a proposal with no entry hidden; give and hold on a
withdrawn entry (a stance-less entry taken as advice); an uncited position id in give and hold; the gate reading
the delivered quote), each failed,
restored, passed.

"""
from __future__ import annotations

import contextlib
import hashlib
import io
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
MODEL_LIBRARIES = ("torch", "transformers", "vllm", "anthropic", "openai")
ITEM = "fx-assemble-1"
STRATEGY = "Hold the reporting line, give the meeting dates, and talk to BETA first."
RATIONALE = "Counter on reporting: it rests on POS-1 and PAR-1, give a yearly cycle and hold the rest."
RAW_Q_ABSENT = "A sentence the model wrote that the document never holds anywhere."
RAW_DROPPED_WORDING = "The fund shall be held by a trustee the members appoint."


def _fx():
    import neg_advice_docx_checks as c
    return c


def item():
    """Check 837's item, with the advised party's position on P-A2-2, a red line on P-A2-3 and a position on P-A2-1."""
    c = _fx()
    it = c.fixture_item(ITEM)
    it["persona"]["red_lines"] = ["POS-3"]
    it["positions"] += [
        {"id": "POS-3", "party": "ALPHA", "round": 1, "article": "A2", "proposal": 3, "stance": "oppose",
         "quote": "No review of the fund before five years have passed."},
        {"id": "POS-4", "party": "ALPHA", "round": 1, "article": "A2", "proposal": 1, "stance": "oppose",
         "quote": "The fund should not sit with one member."},
        {"id": "POS-5", "party": "ALPHA", "round": 2, "article": "A2", "proposal": 2, "stance": "support",
         "quote": "Quarterly meetings suit our calendar well enough."}]
    return it


def new_reply(with_strategy=True, rationale=True):
    """A reply as neg_position_checks.apply leaves it (the new Shimmer, and the rerun's form with rationale and
    strategy): P-A1-1 counter with its quote filled by Python; P-A2-1 dropped as unsupported; P-A2-2 accept citing a
    passage of another article; P-A2-3's accept withdrawn by the red-line rule."""
    c = _fx()
    r = {"proposals": {
        "P-A1-1": {"id": "P-A1-1", "conflict": "conflict", "stance": "counter", "wording": c.COUNTER_1,
                   "basis": "on_record", "basis_quote": c.QUOTE_1, "reasons": ["POS-1", "PAR-1"]},
        "P-A2-2": {"id": "P-A2-2", "conflict": "no_conflict", "stance": "accept", "basis": "inferred",
                   "basis_quote": c.QUOTE_3, "reasons": ["PAR-1"]},
        "P-A2-3": {"id": "P-A2-3", "conflict": "conflict", "basis": "on_record",
                   "basis_quote": "No review of the fund before five years have passed.", "reasons": ["POS-3"]}},
        "trades": [{"give": "P-A2-2", "get": "P-A1-1"}], "approach": ["BETA"], "alignment": {}, "state": {},
        "unknown_ids": 0}
    if rationale:
        r["proposals"]["P-A1-1"]["rationale"] = RATIONALE
    if with_strategy:
        r["strategy"] = STRATEGY
    return r


def new_row(reply):
    return {"position_checks": {"counts": {"quotes_refilled": 1}, "extra_calls": 0, "changed": True,
                                "flags": [{"rule": "unsupported", "proposal": "P-A2-1"},
                                          {"rule": "red_line", "proposal": "P-A2-3"}],
                                "conflict_model": {}, "audit": {"P-A1-1": "supported"}},
            "audit": {"P-A1-1": "supported", "P-A2-2": "supported"}, "reply": reply}


def raw_texts(q1):
    """The model's raw reply text (what the records hold): its own quote for P-A1-1 is `q1`."""
    c = _fx()
    return json.dumps({"proposals": [
        {"id": "P-A1-1", "stance": "counter", "conflict": "conflict", "wording": c.COUNTER_1, "basis": "on_record",
         "basis_quote": q1, "reasons": ["POS-1", "PAR-1"], "rationale": RATIONALE},
        {"id": "P-A2-1", "stance": "counter", "conflict": "conflict", "wording": RAW_DROPPED_WORDING,
         "basis": "inferred", "basis_quote": "unsupported", "reasons": ["POS-4"]},
        {"id": "P-A2-2", "stance": "accept", "conflict": "no_conflict", "basis": "inferred",
         "basis_quote": c.QUOTE_3, "reasons": ["PAR-1"]},
        {"id": "P-A2-3", "stance": "accept", "conflict": "conflict", "basis": "on_record", "basis_quote": "x",
         "reasons": ["POS-3"]}], "strategy": STRATEGY})


def write_inputs(folder, *, group, reply, row_extra, tag, config_drop_checklist=False, records_q1=None):
    """(prompts path, answers path, pass folder or None) of one fixture arm under `folder`."""
    import neg_advisor as na
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    config = na.load_config()
    if config_drop_checklist:
        config["advice"].pop("proposal_checklist", None)
    prompts = {"schema": na.SCHEMA, "config": config, "prompts": [
        {"prompt_id": "a0001", "group": group, "form": "advice", "item_id": ITEM, "item": item()}]}
    p = folder / ("prompts_%s.json" % tag)
    p.write_text(json.dumps(prompts), encoding="utf-8")
    digest = hashlib.sha256(p.read_bytes()).hexdigest()
    row = dict({"prompt_id": "a0001", "group": group, "form": "advice", "item_id": ITEM, "reply": reply}, **row_extra)
    a = folder / ("answers_%s.json" % tag)
    a.write_text(json.dumps({"schema": na.ANSWERS_SCHEMA, "prompts_sha256": digest, "rows": [row]}), encoding="utf-8")
    pass_dir = None
    if records_q1 is not None:
        pass_dir = folder / ("pass_%s" % tag)
        (pass_dir / "audit" / "model_replies").mkdir(parents=True)
        (pass_dir / "replay_measurement.json").write_text(json.dumps({"prompts_sha256": digest, "rows": [
            {"prompt_id": "a0001", "form": "advice", "group": group, "call_id": "c1"}]}), encoding="utf-8")
        (pass_dir / "audit" / "model_replies" / "c1.json").write_text(json.dumps(
            {"call_id": "c1", "backend_ok": True, "reply": {"text": raw_texts(records_q1)}}), encoding="utf-8")
    return p, a, pass_dir


@contextlib.contextmanager
def no_network():
    def refuse(*_a, **_k):
        raise OSError("neg_advice_assemble_checks: a render tried to open a network connection")
    with patch.object(socket.socket, "connect", refuse), patch.object(socket, "create_connection", refuse):
        yield


def sections(md):
    """{proposal id: its section text} of an assembled document (### Proposal <id>, article ...)."""
    out = {}
    parts = re.split(r"^### ", md, flags=re.M)
    for part in parts[1:]:
        m = re.match(r"Proposal (\S+), article ", part)
        if m:
            out.setdefault(m.group(1), []).append(part)
    return out


def docx_parts(path):
    with zipfile.ZipFile(path) as z:
        doc = z.read("word/document.xml")
        com = z.read("word/comments.xml") if "word/comments.xml" in z.namelist() else b"<x/>"
    from lxml import etree
    root = etree.fromstring(doc)
    ins = ["".join(t.text or "" for t in e.iter(W + "t")) for e in root.iter(W + "ins")]
    paras = ["".join(t.text or "" for t in p.iter(W + "t", W + "delText")) for p in root.iter(W + "p")]
    croot = etree.fromstring(com)
    comments = ["\n".join("".join(t.text or "" for t in p.iter(W + "t")) for p in c.iter(W + "p"))
                for c in croot.iter(W + "comment")]
    return ins, paras, comments


def build(tmp, *, records_q1, with_records=True, tag="n"):
    """(record, full md, model-only md, docx path) of the new Shimmer fixture."""
    import neg_advice_assemble as asm
    import neg_advice_docx as nd
    p, a, pass_dir = write_inputs(tmp, group="system_advice", reply=new_reply(), row_extra=new_row(new_reply()),
                                  tag=tag, records_q1=records_q1 if with_records else None)
    answers = json.loads(a.read_text(encoding="utf-8"))
    config, prompt, row = nd.advice_inputs(json.loads(p.read_text(encoding="utf-8")), answers, ITEM)
    raw = asm.raw_entries(asm.read_pass(pass_dir), "a0001") if pass_dir else None
    with no_network():
        record = asm.assemble(config, prompt, row, raw=raw, arm="new_shimmer_c1")
        md = asm.render_md(record)
        mo = asm.render_model_only_md(record)
        out = Path(tmp) / ("%s.docx" % tag)
        asm.render_docx(config, prompt, row, record, out)
    return record, md, mo, out


def inspect(record, md, mo):
    """The failures in the new Shimmer fixture's assembled document and reader version (empty when right)."""
    import neg_advice_assemble as asm
    c = _fx()
    bad = []
    secs = sections(md)
    want = ["P-A1-1", "P-A2-1", "P-A2-2", "P-A2-3"]
    if sorted(secs) != want or any(len(v) != 1 for v in secs.values()):
        bad.append("proposals shown %r, not each of %s exactly once" % ({k: len(v) for k, v in secs.items()}, want))
        return bad
    # 2: stance lines only where the answer holds a stance
    for pid in ("P-A2-1", "P-A2-3"):
        if "What to do:" in secs[pid][0] or re.search(r"Stance: (accept|reject|counter)", secs[pid][0]):
            bad.append("a stance is shown for %s, whose answer holds none" % pid)
    mo_secs = dict(re.findall(r"^## Proposal (\S+)\n\n(.*?)(?=^## |\Z)", mo, flags=re.M | re.S))
    for pid in ("P-A2-1", "P-A2-3"):
        if re.search(r"Stance: (accept|reject|counter)", mo_secs.get(pid, "")):
            bad.append("the reader version shows a stance for %s" % pid)
    # 3: marks
    if (STRATEGY + "\n" + asm.MARK["strategy_model"]) not in md or not asm.MARK["strategy_model"]:
        bad.append("the model's strategy line does not carry the model-written mark")
    s1, s2 = secs["P-A1-1"][0], secs["P-A2-2"][0]
    gh = "- " + asm.MARK["give_hold"]
    if not asm.MARK["give_hold"].strip() or gh not in s1 or gh not in s2:
        bad.append("give and hold are not marked as Python's")
    if "(your position on record, filled by Python)" not in s1 or c.QUOTE_1 not in s1:
        bad.append("the filled quote of P-A1-1 is not marked as Python's")
    if "Position POS-1: cited by the model." not in s1:
        bad.append("the cited position POS-1 is not marked as cited by the model")
    if "Position POS-5: on record, found by Python, not cited by the model." not in s2:
        bad.append("the uncited own position POS-5 is not marked as found by Python")
    if "Passage PAR-1: id cited by the model, text printed by Python: Members report on their progress." not in s2 \
            or "outside the proposal's article" not in s2:
        bad.append("the cited passage is not printed with its mark, or its other article not flagged")
    if "Why, as the model gave it: " + RATIONALE not in s1 or "Why: the model wrote no reasoning." not in s2:
        bad.append("the reasoning lines are wrong")
    # 4: give and hold
    lines1 = [l for l in s1.splitlines() if l.startswith("  - ")]
    if lines1 != ["  - hold: your position on record, cited by the model (POS-1)",
                  "  - give: the middle wording the model wrote: " + c.COUNTER_1,
                  "  - get: this proposal, in the model's trade for P-A2-2"]:
        bad.append("give and hold of P-A1-1 are %r" % lines1)
    lines2 = [l for l in s2.splitlines() if l.startswith("  - ")]
    if lines2 != ["  - give: accept the proposal as drafted", "  - give: this proposal, in the model's trade for P-A1-1"]:
        bad.append("give and hold of P-A2-2 are %r (POS-5 is never named there)" % lines2)
    for pid in ("P-A2-1", "P-A2-3"):
        if asm.MARK["give_hold"] in secs[pid][0] or "  - " in secs[pid][0]:
            bad.append("give and hold shown on the withdrawn entry %s" % pid)
    # 5: withdrawn apart
    apart = md.split("## Withdrawn or set aside: not advice", 1)
    if len(apart) != 2 or "### Proposal P-A2-1" not in apart[1] or "### Proposal P-A2-3" not in apart[1]:
        bad.append("the withdrawn entries do not stand apart")
    elif "withdrawn by the internal check, not advice" not in secs["P-A2-1"][0]:
        bad.append("the dropped entry is not marked as not advice")
    # 8: reader version
    for leak in ("Give and hold", "text printed by Python", "Members report on their progress.",
                 "Summary computed by Python", "Status:", "new_shimmer_c1", "filled by Python"):
        if leak in mo:
            bad.append("the reader version holds a part that is not the model's: %r" % leak)
    if "Strategy, as the model wrote it: " + STRATEGY not in mo or RATIONALE not in mo:
        bad.append("the reader version lacks the model's strategy or reasoning")
    if record["completeness"]["proposals"] != 4:
        bad.append("completeness counts %d proposals" % record["completeness"]["proposals"])
    return bad


def check():
    import localization
    import neg_advice_assemble as asm
    import neg_advice_docx_checks
    import neg_advice_assemble_batch as batch
    c = _fx()
    loaded_before = {m for m in MODEL_LIBRARIES if m in sys.modules}
    steps = []
    missing = [s for s in asm.STRINGS if s not in localization.catalog()]
    if missing:
        return ("FAIL", "no row in the second language (tr) for: %s" % missing)
    with tempfile.TemporaryDirectory(prefix="neg_advice_assemble_") as tmp:
        tmp = Path(tmp)
        record, md, mo, docx_absent = build(tmp / "absent", records_q1=RAW_Q_ABSENT, tag="absent")
        bad = inspect(record, md, mo)
        if bad:
            return ("FAIL", "assembled document wrong: " + "; ".join(bad))
        steps.append("document, marks, give and hold, withdrawn apart, reader version right")
        if "A sentence the model wrote" not in md or RAW_DROPPED_WORDING not in md:
            return ("FAIL", "the model's own quote or the dropped entry as first written is not shown")
        # 6: the Word view's gate reads the model's raw quote
        ins, paras, comments = docx_parts(docx_absent)
        if ins:
            return ("FAIL", "a Python-filled quote made a tracked change: %r" % ins)
        if any(RAW_DROPPED_WORDING in t for t in ins):
            return ("FAIL", "a withdrawn entry became a tracked change")
        _r, _m, _o, docx_found = build(tmp / "found", records_q1=c.QUOTE_1, tag="found")
        ins_f, _p, comm_f = docx_parts(docx_found)
        if ins_f != [c.COUNTER_1] or not any("filled by Python" in x for x in comm_f):
            return ("FAIL", "with the model's own quote found, the counter is not one tracked change with the "
                            "filled-quote mark in its comment: %r" % ins_f)
        _r, md_nr, _o, docx_none = build(tmp / "none", records_q1=None, with_records=False, tag="none")
        ins_n, paras_n, _c = docx_parts(docx_none)
        if ins_n or not any("the model's own quote was not available" in t for t in paras_n):
            return ("FAIL", "without records the filled quote is not withheld from the gate, or not said so")
        if "The saved reply records were not given" not in md_nr:
            return ("FAIL", "without records the dropped entry does not say the records were not given")
        steps.append("tracked change gated on the model's raw quote (absent: none; found: one; no records: none)")

        # 7: an old answers file, and check 837's draft through the wrapper
        import neg_advice_docx as nd
        old = c.good_reply()
        old["proposals"]["P-A1-1"].pop("rationale")
        p, a, _ = write_inputs(tmp / "old", group="system_advice", reply=old,
                               row_extra={"audit": {"P-A1-1": "supported"}}, tag="old")
        config, prompt, row = nd.advice_inputs(json.loads(p.read_text(encoding="utf-8")),
                                               json.loads(a.read_text(encoding="utf-8")), ITEM)
        with no_network():
            rec_old = asm.assemble(config, prompt, row, arm="att3_shimmer")
            md_old = asm.render_md(rec_old)
            asm.render_docx(config, prompt, row, rec_old, tmp / "old.docx")
        if "## Summary computed by Python from the labels" not in md_old or \
                md_old.count("Why: the model wrote no reasoning.") != 3 or "## Strategy" in md_old:
            return ("FAIL", "the old answers file does not render with the two plain lines")
        if "Quote: \"%s\" (written by the model; found word for word by Python at POS-1)" % c.QUOTE_1 not in md_old:
            return ("FAIL", "a model-written quote is not shown as the model's with where Python found it")
        ins_o, _p, _c = docx_parts(tmp / "old.docx")
        if ins_o != [c.COUNTER_1]:
            return ("FAIL", "the old answer's checked counter is not the one tracked change: %r" % ins_o)
        tr = asm.render_md(rec_old, output_language="tr")
        if localization.text("Summary computed by Python from the labels", "tr") not in tr:
            return ("FAIL", "the render in the second language (tr) lacks its heading")
        steps.append("old answers file: summary and plain lines, 837's tracked change kept, tr render")

        # Neutralisations: each must turn the check red
        neut = [
            ("filled-quote mark dropped", lambda: patch.dict(asm.MARK, {"filled": "Quote: \"{quote}\"."})),
            ("strategy model mark dropped", lambda: patch.dict(asm.MARK, {"strategy_model": ""})),
            ("give-and-hold Python mark dropped", lambda: patch.dict(asm.MARK, {"give_hold": ""})),
            ("Python writes a stance", lambda: patch.object(
                asm, "record_lines", lambda p: ["What to do: reject."] + [asm._t(asm.MARK["record_none"])])),
            ("a proposal with no entry hidden", lambda: patch.object(
                asm, "proposal_rows", (lambda real: lambda it: [r for r in real(it) if r[0] != "P-A2-1"])(
                    asm.proposal_rows))),
            ("a stance-less (red-line withdrawn) entry taken as advice", lambda: patch.object(
                asm, "STANCES", ("accept", "reject", "counter", None))),
            ("an uncited position id in give and hold", lambda: patch.object(
                asm, "give_hold", (lambda real: lambda e, pid, own, red, tr: real(e, pid, own, red, tr) + (
                    [("hold_cited", {"ids": ", ".join(p["id"] for p in own)})] if own else []))(asm.give_hold))),
        ]
        for name, ctx in neut:
            with ctx():
                r, m, o, _d = build(tmp / ("neut_" + re.sub(r"\W", "_", name)), records_q1=RAW_Q_ABSENT,
                                    tag="nt")
                if not inspect(r, m, o):
                    return ("FAIL", "neutralised (%s) and the check still passed" % name)
        with patch.object(asm, "gate_view", lambda row, clean, raw: (clean, {k: "delivered" for k in clean["proposals"]})):
            _r, _m, _o, d = build(tmp / "neut_gate", records_q1=RAW_Q_ABSENT, tag="ng")
            if not docx_parts(d)[0]:
                return ("FAIL", "neutralised (the gate reading the delivered quote) and the check still passed")
        r, m, o, d = build(tmp / "restored", records_q1=RAW_Q_ABSENT, tag="rs")
        if inspect(r, m, o) or docx_parts(d)[0]:
            return ("FAIL", "restored and the check did not pass")
        steps.append("8 neutralisations failed, restored passed")

        # 9: the batch tool, every arm
        arms = tmp / "arms"
        np_, na_, npass = write_inputs(arms, group="system_advice", reply=new_reply(), row_extra=new_row(new_reply()),
                                       tag="new", records_q1=RAW_Q_ABSENT, config_drop_checklist=True)
        b1p, b1a, _ = write_inputs(arms, group="b1", reply=c.good_reply(), row_extra={}, tag="b1",
                                   config_drop_checklist=True)
        clp, cla, _ = write_inputs(arms, group="b1", reply=None, row_extra={}, tag="cloud")
        items_file = arms / "items.txt"
        items_file.write_text(ITEM + "\n", encoding="utf-8")
        before = {x.name: x.read_bytes() for x in (np_, na_, b1p, b1a, clp, cla)}

        def run_batch(*argv):
            err = io.StringIO()
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(err):
                code = batch.main(list(argv))
            return code, err.getvalue()
        outs = {}
        for arm, pp, ap, extra in (("new_shimmer_c1", np_, na_, ["--pass", str(npass)]), ("B1", b1p, b1a, []),
                                   ("cloud", clp, cla, [])):
            out, counts = arms / ("out_" + arm), arms / ("counts_" + arm + ".json")
            code, err = run_batch("--arm", arm, "--pair", str(pp), str(ap), *extra, "--items-file", str(items_file),
                                  "--out", str(out), "--counts", str(counts))
            if code != 0:
                return ("FAIL", "batch %s exit %d: %s" % (arm, code, err.strip()[-300:]))
            files = sorted(x.name for x in out.iterdir())
            want = sorted([ITEM + ".md", ITEM + "_MODEL_ONLY.md", ITEM + ".docx", ITEM + ".record.json", "INDEX.md"])
            if files != want:
                return ("FAIL", "batch %s wrote %r" % (arm, files))
            text = counts.read_text(encoding="utf-8")
            if ITEM in text or c.QUOTE_1 in text or STRATEGY in text or c.COUNTER_1 in text:
                return ("FAIL", "the counts JSON of %s holds an item id or a text" % arm)
            outs[arm] = json.loads(text)
        nc = outs["new_shimmer_c1"]
        if nc["checklist_shim"]["items"] != 1 or outs["B1"]["checklist_shim"]["items"] != 1 \
                or outs["cloud"]["checklist_shim"]["items"] != 0:
            return ("FAIL", "the proposal_checklist shim is not counted per item: %r"
                            % [o["checklist_shim"] for o in outs.values()])
        t = nc["totals"]
        if t.get("strategy_by_model") != 1 or t.get("records_given") != 1 or t.get("withdrawn_shown_as_first_written") \
                != 2 or t.get("docx_tracked_changes", 0) != 0 or t.get("quote_filled_by_python") != 2:
            return ("FAIL", "the new arm's counts are wrong: %r" % t)
        if outs["B1"]["totals"].get("docx_tracked_changes") != 1 or outs["B1"]["totals"].get(
                "strategy_python_summary") != 1 or outs["cloud"]["totals"].get("reply_unreadable") != 1:
            return ("FAIL", "the B1 or cloud counts are wrong")
        steps.append("batch: new (with records), B1, cloud; four files each, counts free of ids and text, shim counted")
        # refusals: an existing output, a missing input, another prompts file's answers, another pass folder
        cases = [
            (["--arm", "B1", "--pair", str(b1p), str(b1a), "--items-file", str(items_file), "--out",
              str(arms / "out_B1"), "--counts", str(arms / "c_x1.json")], "existing output"),
            (["--arm", "B1", "--pair", str(b1p), str(arms / "nope.json"), "--items-file", str(items_file), "--out",
              str(arms / "o_x2"), "--counts", str(arms / "c_x2.json")], "missing answers"),
            (["--arm", "B1", "--pair", str(b1p), str(cla), "--items-file", str(items_file), "--out",
              str(arms / "o_x3"), "--counts", str(arms / "c_x3.json")], "answers of another prompts file"),
            (["--arm", "new_shimmer", "--pair", str(b1p), str(b1a), "--pass", str(npass), "--items-file",
              str(items_file), "--out", str(arms / "o_x4"), "--counts", str(arms / "c_x4.json")],
             "pass folder of another prompts file"),
            (["--arm", "B1", "--pair", str(b1p), str(b1a), "--items-file", str(arms / "none.txt"), "--out",
              str(arms / "o_x5"), "--counts", str(arms / "c_x5.json")], "missing items file"),
        ]
        for argv, why in cases:
            code, _err = run_batch(*argv)
            n = argv.index("--counts")
            if code != 2 or Path(argv[n + 1]).exists() or (why != "existing output"
                                                           and Path(argv[argv.index("--out") + 1]).exists()):
                return ("FAIL", "not refused before writing: %s (exit %d)" % (why, code))
        if {x.name: x.read_bytes() for x in (np_, na_, b1p, b1a, clp, cla)} != before:
            return ("FAIL", "an input changed")
        steps.append("5 refusals before writing, inputs unchanged")

        loaded = {m for m in MODEL_LIBRARIES if m in sys.modules} - loaded_before
        if loaded:
            return ("FAIL", "a model library was loaded: %s" % sorted(loaded))
    status, detail = neg_advice_docx_checks.check()
    if status != "PASS":
        return ("FAIL", "check 837 no longer passes: " + detail)
    steps.append("check 837 passes")
    return ("PASS", "; ".join(steps))


if __name__ == "__main__":
    status, detail = check()
    print(status, detail)
    raise SystemExit(0 if status == "PASS" else 1)
