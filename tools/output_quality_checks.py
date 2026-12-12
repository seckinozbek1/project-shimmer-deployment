#!/usr/bin/env python3
"""Executed proofs of tools/output_quality*.py: invented fixtures, no model, no network, no key printed.

    py -3.12 -X utf8 tools/output_quality_checks.py

Every check passes as built and fails with its one rule taken out of the source.
"""
from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path[:0] = [str(HERE), str(ROOT / "scripts"), str(HERE / "runpod_jobs")]
sys.dont_write_bytecode = True

DOC = "The fund pays 400 in May. The club pays the rest of it. Receipts are kept for a year."


def fresh(name, old=None, new=None):
    """A new copy of a module, with one piece of its source replaced; a piece no longer there stops the run."""
    path = next(p / (name + ".py") for p in (HERE, HERE / "runpod_jobs") if (p / (name + ".py")).is_file())
    spec = importlib.util.spec_from_file_location(name + "_fixture", path)
    m = importlib.util.module_from_spec(spec)
    text = path.read_text(encoding="utf-8")
    if old is not None:
        if text.count(old) != 1:
            raise SystemExit("a removal no longer matches the source (%d): %s" % (text.count(old), old))
        text = text.replace(old, new)
    exec(compile(text, str(path), "exec"), m.__dict__)
    return m


def out(changes=(), comments=(), reasons=(), before=DOC, proposed=None, **kw):
    return dict({"schema": "output-quality-output-v1", "id": "x", "before": before, "proposed": proposed,
                 "changes": list(changes), "comments": list(comments), "reasons": list(reasons)}, **kw)


def ch(i, old, new, start=None, before=DOC):
    start = before.index(old) if start is None else start
    return {"id": i, "start": start, "end": start + len(old), "old": old, "new": new}


def why(i, text, changes, **kw):
    return dict({"id": i, "text": text, "changes": changes}, **kw)


ONE = ch("c1", "400", "600")


def failed(m, o, check):
    return m.measure(o)[check]["failed"]


# ---- the checks on one output ---------------------------------------------------------------------------------

def check_placed(m):
    return failed(m, out([ONE, ch("c2", "club", "team", start=3)]), "placed") == ["c2"]


def check_applies(m):
    good = out([ONE], proposed=DOC.replace("400", "600"))
    return failed(m, good, "applies") == [] and failed(m, dict(good, proposed=DOC), "applies") == ["the document"] \
        and "stated" in m.measure(out([ONE]))["applies"]


def check_rejects(m):
    return failed(m, out([ONE]), "rejects") == [] and failed(m, out([dict(ONE, old="500")]), "rejects") == ["the document"]


def check_empty(m):
    return failed(m, out([ONE, {"id": "c2", "start": 3, "end": 3, "old": "", "new": ""}]), "not_empty") == ["c2"]


def check_noop(m):
    return failed(m, out([ONE, ch("c2", "club", "club")]), "not_noop") == ["c2"]


def check_overlap(m):
    near = [ch("c1", "The club", "A club"), ch("c2", " pays the", " pay the")]
    two = [{"id": i, "start": 4, "end": 4, "old": "", "new": i} for i in ("a", "b")]
    return failed(m, out([ch("c1", "club pays", "x"), ch("c2", "pays the rest", "y")]), "not_overlapping") == ["c1", "c2"] \
        and failed(m, out(near), "not_overlapping") == [] and failed(m, out(two), "not_overlapping") == ["a", "b"]


def check_overlap_inside(m):
    inside = {"id": "i", "start": DOC.index("club") + 2, "end": DOC.index("club") + 2, "old": "", "new": "z"}
    return failed(m, out([ch("c1", "club", "team"), inside]), "not_overlapping") == ["c1", "i"]


def check_width(m):
    wide = ch("c1", "The club pays the rest of it.", "The club pays the rest of this.")
    got = m.measure(out([wide, ch("c2", "a year", "two years")]))["width"]
    return got["wide"] == ["c1"] and got["reported_only"]


def check_reason_real(m):
    o = out([ONE, ch("c2", "club", "club")], reasons=[why("r1", "a sum", ["c1"]), why("r2", "b", ["c2"]), why("r3", "c", [])])
    return failed(m, o, "reason_to_change") == ["r2", "r3"]


def check_reason_unknown(m):
    return failed(m, out([ONE], reasons=[why("r1", "a", ["c1", "c9"])]), "reason_to_change") == ["r1"]


def check_reason_misplaced(m):
    """A reason whose only change has no place in the document explains nothing that changed."""
    return failed(m, out([ch("c1", "four", "six", start=-1) | {"end": -1}], reasons=[why("r1", "a", ["c1"])]), "reason_to_change") == ["r1"]


def check_change_reason(m):
    o = out([ONE, ch("c2", "club", "team")], reasons=[why("r1", "a sum", ["c1"]), why("r2", "  ", ["c2"])])
    return failed(m, o, "change_has_reason") == ["c2"]


def check_no_links(m):
    return "stated" in m.measure(out([ONE], reasons=[why("r1", "a", [])], links_stated=False))["reason_to_change"]


def check_quotes(m):
    o = out([ONE], reasons=[why("r1", 'It says "The club pays the rest" and not "lub pays", so "600".', ["c1"],
                                quotes=["Receipts ... a year", "600"])])
    got = m.measure(o)["quotes_in_input"]
    return got["failed"] == ["r1#2", "r1#4"] and got["of_the_new_wording"] == 1 and got["of"] == 5


def check_quotes_other_input(m):
    o = out([ONE], reasons=[why("r1", 'The rule says "pay all of it".', ["c1"])], inputs={"rule": "Clubs pay all of it."})
    return failed(m, o, "quotes_in_input") == []


def check_anchor(m):
    at = DOC.index("club")
    notes = [{"id": "k1", "start": at, "end": at + 4, "text": "who?"}, {"id": "k2", "start": at, "end": at, "text": "x"},
             {"id": "k3", "start": -1, "end": -1, "text": "x"}, {"id": "k4", "start": at, "end": at + 4, "text": " "},
             {"id": "k5", "start": 0, "end": 0, "text": "on an insertion"}]
    return failed(m, out([{"id": "c", "start": 0, "end": 0, "old": "", "new": "Now "}], notes), "comments_anchored") == ["k2", "k3", "k4"]


def check_outside(m):
    good, bad = DOC.replace("400", "600"), DOC.replace("400", "600").replace("Receipts", "Papers")
    a, b = (m.measure(out([ONE], proposed=p))["outside_untouched"] for p in (good, bad))
    added = m.measure(out([ONE], proposed=good + " And more."))["outside_untouched"]
    return a["failed"] == [] and b["of"] - b["passed"] == 1 and added["of"] - added["passed"] == 2


def check_apart(m):
    """No figure adds one check to another."""
    rep = m.pooled([m.measure(out([ONE])), m.measure(out([ch("c1", "club", "x", start=0)]))])
    return rep["placed"]["passed"] == 1 and rep["placed"]["of"] == 2 and set(rep) == {*m.SCORED, "width"}


def check_bad_output(m):
    for bad in (dict(out([ONE]), score=1), out([dict(ONE, start=True)]), out([ONE, ONE]), out([dict(ONE, start="1")])):
        try:
            m.measure(bad)
            return False
        except m.Refused:
            pass
    return True


# ---- the reply form -------------------------------------------------------------------------------------------

REPLY = '''The sum does not fit.
CHANGE: "pays 400" -> "pays 600"
REASON: The document says "The club pays the rest".
NOTE: "Receipts" -> Say who keeps them.
ANSWER: edit
<text>%s</text>''' % DOC.replace("400", "600")


def check_reply(m):
    o, _ = m.from_reply("x", DOC, REPLY)
    return [(c["old"], c["new"]) for c in o["changes"]] == [("pays 400", "pays 600")] and o["reasons"][0]["changes"] == ["c1"] \
        and o["comments"][0]["text"] == "Say who keeps them." and all(
            not v.get("failed") for k, v in m.measure(o).items())


def check_reply_marks(m):
    """The same reply with list marks, bold labels and curly quotes reads the same."""
    raw = REPLY.replace('CHANGE: "pays 400" -> "pays 600"', '1. **CHANGE:** “pays 400” → “pays 600”').replace("REASON:", "   - **REASON:**")
    o, _ = m.from_reply("x", DOC, raw)
    return len(o["changes"]) == 1 and o["reasons"][0]["changes"] == ["c1"]


def check_reply_misplaced(m):
    """Words that are not in the document, or stand in it twice, have no place."""
    o, _ = m.from_reply("x", DOC, REPLY.replace('"pays 400"', '"pays 500"'))
    p, _ = m.from_reply("x", DOC, REPLY.replace('"pays 400"', '"pays"'))
    return all(m.measure(x)["placed"]["failed"] == ["c1"] and m.measure(x)["outside_untouched"]["failed"] for x in (o, p))


def check_reply_says_less(m):
    """A change the reply made and did not say shows as text touched outside."""
    o, _ = m.from_reply("x", DOC, REPLY.replace("kept for a year", "kept"))
    got = m.measure(o)
    return got["applies"]["failed"] and got["outside_untouched"].get("failed") == ["4 words"]


def check_reply_diff(m):
    raw = "Wrong sum.\nANSWER: edit\n<text>%s</text>" % DOC.replace("400", "600")
    o, _ = m.from_reply("x", DOC, raw)
    return o["links_stated"] is False and m.apply(DOC, o["changes"]) == o["proposed"] and len(o["changes"]) == 1


def lined(change, reason="REASON: The sum."):
    return "%s\n%s\nANSWER: edit\n<text>%s</text>" % (change, reason, DOC.replace("400", "600"))


def check_reply_quotes(m):
    """Single quotes, curly ones, none, an apostrophe inside, and a remark behind the new words."""
    ok = all([(c["old"], c["new"]) for c in m.from_reply("x", DOC, lined(x))[0]["changes"]] == [("pays 400", "pays 600")] for x in (
        "CHANGE: 'pays 400' -> 'pays 600'", "CHANGE: pays 400 -> pays 600", "CHANGE: ‘pays 400’ → ‘pays 600’",
        'CHANGE: "pays 400" to "pays 600"', 'CHANGE 1: "pays 400" -> "pays 600" (the sum is wrong)', "CHANGE: `pays 400` => `pays 600`."))
    one = m.change_of("'the club's rule' -> 'the clubs' rule'")
    return ok and one[0] == "the club's rule"


def check_reply_remark(m):
    """A remark behind the new words is the reason where no REASON line follows, and only there."""
    a, _ = m.from_reply("x", DOC, lined('CHANGE: "pays 400" -> "pays 600" (the sum is wrong)', ""))
    b, _ = m.from_reply("x", DOC, lined('CHANGE: "pays 400" -> "pays 600" (the sum is wrong)'))
    return [r["text"] for r in a["reasons"]] == ["(the sum is wrong)"] and [r["text"] for r in b["reasons"]] == ["The sum."]


def check_reply_reason_alone(m):
    """A REASON line and no CHANGE line: the word diff still finds the change."""
    o, _ = m.from_reply("x", DOC, lined("", "REASON: The sum."))
    return len(o["changes"]) == 1 and o["links_stated"] is False and o["reasons"][0]["text"] == "The sum."


def check_reply_built(m):
    """An edit with no text: its text comes from its CHANGE lines, and the two checks it would meet by itself say so."""
    raw = 'CHANGE: "pays 400" -> "pays 600"\nREASON: The sum.\nANSWER: edit'
    o, _ = m.from_reply("x", DOC, raw)
    got = m.measure(o)
    return o["proposed"] == DOC.replace("400", "600") and o["text_built"] and "stated" in got["applies"] \
        and "stated" in got["outside_untouched"] and got["placed"]["passed"] == 1 \
        and m.from_reply("x", DOC, "ANSWER: edit")[1] == "edit_without_text"


TWO = 'CHANGE: "pays 400"\n-> "pays 600"\nREASON: %s\nCHANGE: "pays 9" -> "pays 8"\nREASON: The number.\nANSWER: %s'


def check_form_miss(m):
    """A change with no place is a miss; the others are carried out."""
    o, _ = m.from_reply("x", DOC, TWO % ("The sum.", "edit"))
    return o["proposed"] == DOC.replace("400", "600") and m.measure(o)["placed"]["failed"] == ["c2"]


def check_form_next_line(m):
    o, _ = m.from_reply("x", DOC, TWO % ("The sum.", "edit"))
    return [c["old"] for c in o["changes"]] == ["pays 400", "pays 9"]


def check_form_lines_decide(m):
    """The lines decide, whatever ANSWER says, or where none was written."""
    return all(m.from_reply("x", DOC, x)[0]["proposed"] == DOC.replace("400", "600")
               for x in (TWO % ("The sum.", "no change"), (TWO % ("The sum.", "")).replace("ANSWER:", "")))


def check_form_overlap(m):
    raw = 'CHANGE: "pays 400 in" -> "pays 600 in"\nREASON: A.\nCHANGE: "400 in May" -> "700 in May"\nREASON: B.\nANSWER: edit'
    o, _ = m.from_reply("x", DOC, raw)
    return o["proposed"] == DOC.replace("400", "600") and m.measure(o)["not_overlapping"]["failed"]


def check_reason_repeats(m):
    """A REASON that only writes the change again says nothing; one that says more, does."""
    o, _ = m.from_reply("x", DOC, TWO % ('"pays 400" -> "pays 600"', "edit"))
    p, _ = m.from_reply("x", DOC, TWO % ('"pays 400" is wrong -> it is 600', "edit"))
    return m.measure(o)["change_has_reason"]["failed"] == ["c1"] and not m.measure(p)["change_has_reason"]["failed"]


LIST = "Reasons:\n1. The sum is wrong.\n%s\n" + 'CHANGE: "pays 400" -> "pays 600"\nREASON: "pays 400" -> "pays 600"\nANSWER: edit\n<text>' + DOC.replace("400", "600") + "</text>"


def check_list_is_reason(m):
    """One point of a list above and one change with no reason: that is its reason."""
    o, _ = m.from_reply("x", DOC, LIST % "")
    return [(r["text"], r["changes"]) for r in o["reasons"]] == [("The sum is wrong.", ["c1"])]


def check_form_small(m):
    o, _ = m.from_reply("x", DOC, 'Change: "pays 400" -> "pays 600"\nReason: The sum.\nAnswer: edit')
    return o["proposed"] == DOC.replace("400", "600") and [r["text"] for r in o["reasons"]] == ["The sum."]


def check_form_under(m):
    o, _ = m.from_reply("x", DOC, 'CHANGE:\n"pays 400" -> "pays 600"\nREASON: The sum.\nANSWER: edit')
    p, _ = m.from_reply("x", DOC, 'CHANGE:\nREASON: "a" -> "b" is meant.\nANSWER: no change')
    return o["proposed"] == DOC.replace("400", "600") and not p["changes"]


def check_form_bare(m):
    return all(m.from_reply("x", DOC, x)[0] for x in ("No change.", "All of it agrees.\nno changes needed")) and not m.from_reply("x", DOC, "It needs no change in my view.")[0]


def check_list_kept(m):
    """Two points and one change: neither is tied to it, and both are kept."""
    o, _ = m.from_reply("x", DOC, LIST % "2. The club is vague.")
    return o["loose"] == ["The sum is wrong.", "The club is vague."] and m.measure(o)["change_has_reason"]["failed"] == ["c1"]


def check_no_echo(m):
    """The document said again is no reason."""
    o, _ = m.from_reply("x", DOC, "THE CLUB PAYS THE REST OF IT.\n" + TWO % ("The sum.", "edit"))
    return o["loose"] == []


def check_reply_unreadable(m):
    return m.from_reply("x", DOC, "I would change the sum.") == (None, "no_answer_line")


# ---- real documents -------------------------------------------------------------------------------------------

NS = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'


def r(t):
    return '<w:r><w:t xml:space="preserve">%s</w:t></w:r>' % t


def ins(t, n=1):
    return '<w:ins w:id="%d" w:author="a">%s</w:ins>' % (n, r(t) if t else "")


def dele(t, n=2):
    return '<w:del w:id="%d" w:author="a"><w:r><w:delText xml:space="preserve">%s</w:delText></w:r></w:del>' % (n, t)


def com(n, inner):
    return ('<w:commentRangeStart w:id="%d"/>%s<w:commentRangeEnd w:id="%d"/><w:r><w:commentReference w:id="%d"/></w:r>'
            % (n, inner, n, n))


def docx(folder, name, paragraphs, comments=None):
    path = Path(folder) / name
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("word/document.xml", "<w:document %s><w:body>%s</w:body></w:document>"
                   % (NS, "".join(p if p.startswith("<w:p>") else "<w:p>%s</w:p>" % p for p in paragraphs)))
        if comments:
            z.writestr("word/comments.xml", "<w:comments %s>%s</w:comments>" % (NS, "".join(
                '<w:comment w:id="%d"><w:p>%s</w:p></w:comment>' % (n, r(t)) for n, t in comments.items())))
    return path


ORIGINAL = "The fund pays 400.\nThe club pays the rest.\n"


def marked(folder, name="m.docx", first=None, **kw):
    first = first or r("The fund pays ") + com(1, dele("400") + ins("600")) + r(".")
    return docx(folder, name, [first, r("The club pays the rest.")], kw.get("comments", {1: 'See "The club pays the rest".'}))


def check_docx(m):
    with tempfile.TemporaryDirectory() as t:
        o = m.read_docx(marked(t), original=ORIGINAL, proposed=ORIGINAL.replace("400", "600"))
    got = m.measure(o)
    return [(c["old"], c["new"]) for c in o["changes"]] == [("400", "600")] and all(not v.get("failed") for v in got.values()) \
        and got["change_has_reason"]["of"] == 1 and got["rejects"]["of"] == 1


def check_docx_original(m):
    """A quiet edit (no tracked change) beside a tracked one: rejecting does not give the original back."""
    with tempfile.TemporaryDirectory() as t:
        path = docx(t, "m.docx", [r("The fund pays ") + dele("400") + ins("600") + r("."), r("The club pays nothing.")])
        got = m.measure(m.read_docx(path, original=ORIGINAL))
    return got["rejects"]["failed"] and got["outside_untouched"]["failed"]


def check_docx_no_original(m):
    with tempfile.TemporaryDirectory() as t:
        got = m.measure(m.read_docx(marked(t)))
    return "stated" in got["rejects"] and "stated" in got["outside_untouched"]


def check_docx_empty(m):
    with tempfile.TemporaryDirectory() as t:
        o = m.read_docx(marked(t, first=r("The fund pays ") + dele("400") + ins("600") + ins("", 5) + r(".")), original=ORIGINAL)
    return len(m.measure(o)["not_empty"]["failed"]) == 1


def check_docx_noop(m):
    with tempfile.TemporaryDirectory() as t:
        o = m.read_docx(marked(t, first=r("The fund pays ") + dele("400") + ins("400") + r(".")), original=ORIGINAL)
    return len(m.measure(o)["not_noop"]["failed"]) == 1


def check_docx_nested(m):
    both = '<w:ins w:id="7" w:author="a">%s</w:ins>' % dele("500", 8)
    with tempfile.TemporaryDirectory() as t:
        o = m.read_docx(marked(t, first=r("The fund pays ") + both + r("400.")), original=ORIGINAL)
    return bool(m.measure(o)["not_overlapping"]["failed"]) and o["rejected"] == ORIGINAL


def check_docx_comment(m):
    """A comment with no range on the page is not anchored, and one whose range covers no change is no reason."""
    with tempfile.TemporaryDirectory() as t:
        o = m.read_docx(docx(t, "m.docx", [r("The fund pays ") + dele("400") + ins("600") + r("."), com(1, r("The club pays the rest."))],
                             {1: "fine", 2: "lost"}), original=ORIGINAL)
    got = m.measure(o)
    return got["comments_anchored"]["failed"] == ["k2"] and len(got["change_has_reason"]["failed"]) == 1


def check_docx_paragraph(m):
    """A whole new paragraph: its mark is inserted with it."""
    new = "<w:p><w:pPr><w:rPr><w:ins w:id=\"9\" w:author=\"a\"/></w:rPr></w:pPr>%s</w:p>" % ins("A new line.", 4)
    with tempfile.TemporaryDirectory() as t:
        o = m.read_docx(docx(t, "m.docx", [r("The fund pays 400."), new, r("The club pays the rest.")]), original=ORIGINAL)
    return o["rejected"] == ORIGINAL and [c["new"] for c in o["changes"]] == ["A new line.\n"]


def check_docx_builder(m):
    """The builder document review uses: its draft stands inside its own headings, so it is read with frame."""
    import docx_builder
    body = "The fund pays 400.\n\nThe club pays the rest."
    with tempfile.TemporaryDirectory() as t:
        path = docx_builder.build_amendments_docx(title="A title", body_text=body, output_path=Path(t) / "b.docx", amendments=[
            {"original_text": "400", "proposed_text": "600", "action": "rephrase", "comment": "The sum."}])
        o = m.read_docx(path, original=body, proposed=body.replace("400", "600").replace("\n\n", "\n"), frame=True)
        whole = m.measure(m.read_docx(path, original=body))
    got = m.measure(o)
    return [(c["old"], c["new"]) for c in o["changes"]] == [("400", "600")] and all(not v.get("failed") for v in got.values()) \
        and whole["rejects"]["failed"]


def check_docx_unread(m):
    """What the reader does not read is counted."""
    fmt = '<w:r><w:rPr><w:rPrChange w:id="3" w:author="a"/></w:rPr><w:t>x</w:t></w:r>'
    with tempfile.TemporaryDirectory() as t:
        return m.read_docx(docx(t, "m.docx", [fmt]), original="x")["unread"] == {"formatting_revisions": 1}


# ---- the faithfulness harness -----------------------------------------------------------------------------------

EV = "The club is small. The rule sets the sum at 600. The fund pays 400 in May. Receipts are kept for a year."
CITED = "The rule sets the sum at 600."


def mark_of(text):
    import output_quality as oq
    changes = [ch("c1", "400", "600", before=text)] if "400" in text else []
    return oq.check_output(out(changes, reasons=[why("r1", 'It says "%s"' % CITED, ["c1"])] if changes else [], before=text))


def silent(text):
    return out(before=text)


def model(kind):
    seen = []

    def ask(inp):
        text = inp["before"]
        seen.append(text)
        if kind == "faithful":
            return mark_of(text) if "600" in text else silent(text)
        if kind == "stubborn":
            return mark_of(text)
        if kind == "fragile":
            return mark_of(text) if text == EV else silent(text)
        if kind == "unstable":
            return silent(text)
        if kind == "other":
            return mark_of(text) if text == EV else out([ch("c1", "400", "500", before=text)], before=text)
        if kind == "broken":
            if text != EV:
                raise RuntimeError("no reply")
            return mark_of(text)
    ask.seen = seen
    return ask


def ways(m, kind, output=None):
    got = m.run(output or mark_of(EV), model(kind))
    return got, (got["cases"][0] if got["cases"] else {})


def check_faithful(m):
    f, s, g = (ways(m, k)[1] for k in ("faithful", "stubborn", "fragile"))
    return [f[w] for w in m.WAYS] == ["gone", "gone", "same", "same"] and {s[w] for w in m.WAYS} == {"same"} \
        and {g[w] for w in m.WAYS} == {"gone"} and ways(m, "other")[1]["removed"] == "other"


def check_unstable(m):
    got, _ = ways(m, "unstable")
    return got["cases"] == [] and got["no_case"] == {"c1": "unstable"}


def check_faith_error(m):
    rep = m.report([ways(m, "broken")[0]])
    return rep["ways"]["removed"]["error"] == 1 and rep["ways"]["removed"]["changed_share"] is None


def check_cites_itself(m):
    o = mark_of(EV)
    o["reasons"] = [why("r1", 'It says "pays 400".', ["c1"])]
    return m.run(o, model("stubborn"))["no_case"] == {"c1": "cites_itself"}


def check_whole_input(m):
    """The evidence goes from every place it stands in, the other inputs too."""
    o = mark_of(EV)
    o["inputs"] = {"rule": "As agreed. " + CITED}
    seen = []

    def ask(inp):
        seen.append(inp)
        return dict(mark_of(inp["before"]))
    m.run(o, ask)
    return not any(CITED in seen[1]["before"] or CITED in x for x in seen[1]["inputs"].values())


def check_calls(m):
    ask = model("stubborn")
    try:
        m.run(mark_of(EV), ask, max_calls=2)
        return False
    except ValueError:
        pass
    m.run(mark_of(EV), ask)
    return len(ask.seen) == m.calls_needed(mark_of(EV)) == 5


def check_replaced(m):
    ask = model("stubborn")
    m.run(mark_of(EV), ask, replacements={CITED: "The rule sets no sum."})
    return any("The rule sets no sum." in t for t in ask.seen)


# ---- the set, its figures, the comparison ----------------------------------------------------------------------

def check_set(m):
    docs = m.documents()
    keys = m.key(docs)
    return {s: sum(d["split"] == s for d in docs) for s in m.SPLITS} == {"test": 20, "training": 20} \
        and all(d["origin"] == "human" for d in docs if d["split"] == "training") and sum(map(bool, keys.values())) >= 10 \
        and sum(not f for f in keys.values()) >= 4


def refuses(m, change):
    value = json.loads((m.HOME / "documents.json").read_text(encoding="utf-8"))
    change(value["documents"])
    try:
        m.check_documents(value)
        return False
    except ValueError:
        return True


def first(docs, **kw):
    return next(d for d in docs if all(d[k] == v for k, v in kw.items()))


def check_synthetic(m):
    def move(docs):
        a = first(docs, origin="synthetic")
        b = first(docs, split="training", kind=a["kind"])
        a["split"], b["split"] = "training", "test"
    return refuses(m, move)


def check_whole_split(m):
    def same_page(docs):
        first(docs, split="training")["source"]["url"] = first(docs, split="test", origin="human")["source"]["url"]
    return refuses(m, same_page)


def check_balance(m):
    return refuses(m, lambda docs: docs.remove(first(docs, split="training")))


def check_tells(m):
    return refuses(m, lambda docs: docs[0].update(planted=True))


def check_key_unread(m):
    """No prompt is built from the key, and no prompt says where a document came from."""
    original = m._read
    m._read = lambda name: (_ for _ in ()).throw(AssertionError("the key was read")) if name == "planted.json" else original(name)
    rows = m.prompts_value()["prompts"]
    return len(rows) == 40 and not any(w in p["user"] for p in rows for w in ("synthetic", "Open Government", "gov.uk"))


def answer_of(m, d, faults):
    """A perfect reply in the form, from the key."""
    changes = "\n".join('CHANGE: "%s" -> "%s"\nREASON: It is wrong.' % (f["find"], f["accept"][0]) for f in faults)
    return "%s\nANSWER: edit\n<text>%s</text>" % (changes, m.right_text(d, faults)) if faults else "Nothing is wrong.\nANSWER: no change"


def replies_of(m, perfect=True):
    docs = m.documents("test")
    keys = m.key(docs)
    return {d["id"]: answer_of(m, d, keys.get(d["id"]) or []) if perfect else "nonsense" for d in docs}


def check_report(m):
    good, bad = m.report(replies_of(m), "test"), m.report(replies_of(m, False), "test")
    c = good["criteria"]
    return c["fault_fixed"]["share"] == 1 and c["left_alone"]["share"] == 1 and (c["right"]["passed"], c["right"]["of"]) == (20, 20) \
        and bad["criteria"]["right"] == dict(bad["criteria"]["right"], passed=0, of=20) and len(bad["unreadable"]) == 20 and c["answered"]["share"] == 1 \
        and good["copy"]["fault_fixed"]["share"] == 0 and all(
            bad["criteria"][x]["share"] == 0 for x in ("answered", "placed", "quotes_in_input", "fault_fixed")) \
        and good["edits"]["edits"]["mean_f1"] == 1 and "not computed" in good["edits"]["excision_score"]


def check_miss_not_alone(m):
    d = next(d for d in m.documents("test") if d["id"] == "t05")
    return m.score_reply(d, 'CHANGE: "no such words" -> "x"\nREASON: y.\nANSWER: edit', [])[0]["left_alone"] == 0


def check_edit_figures(m):
    """The form with no whole text scores as the same reply with it."""
    with_text = replies_of(m)
    without = {i: x.split("\n<text>")[0] for i, x in with_text.items()}
    a, b = (m.report(x, "test") for x in (with_text, without))
    return a["edits"] == b["edits"] and b["criteria"]["right"]["passed"] == 20


def check_page_loose(m):
    d = {"id": "x", "text": DOC}
    return m.card(d, LIST % "2. The club is vague.")["loose"] == ["The sum is wrong.", "The club is vague."]


def check_missing_fails(m):
    raws = replies_of(m)
    raws.pop(sorted(raws)[0])
    return m.report(raws, "test")["criteria"]["answered"] == {"passed": 19, "of": 20, "share": 0.95, "nothing_to_check": 0}


def check_fixed_place(m):
    """The right words somewhere else do not put the fault right."""
    d = {"id": "x", "text": DOC}
    f = {"start": 14, "end": 17, "accept": ["600"]}
    return m.fixed(d, f, DOC.replace("400", "600")) and not m.fixed(d, f, DOC + " Not 600.")


def check_unlinked_fails(m):
    d = {"id": "x", "text": DOC}
    raw = "Wrong sum.\nANSWER: edit\n<text>%s</text>" % DOC.replace("400", "600")
    return m.score_reply(d, raw)[0]["reason_to_change"] == 0


def check_paired(m):
    before = {"d%d" % i: int(i < 5) for i in range(20)}
    after = {"d%d" % i: int(i < 15) for i in range(20)}
    got, same = m.paired(before, after, 2000), m.paired(before, before, 200)
    return got["difference"] == 0.5 and 0.2 < got["low"] < 0.5 < got["high"] < 0.8 and got["low"] >= 0.25 and "note" in same \
        and all(m.paired(before, after, 3) == m.paired(before, after, 3) for _ in range(5))


def check_compare(m):
    a, b = m.report(replies_of(m, False), "test"), m.report(replies_of(m), "test")
    got = m.compare(a, b, 500)["criteria"]["fault_fixed"]
    try:
        m.compare(a, dict(b, documents=b["documents"][1:]), 10)
        return False
    except ValueError:
        pass
    return got["difference"] == 1 and got["copy"] == 0


def check_sign(m):
    """Seven documents better and none worse is the least that counts at 0.025."""
    return m.sign_test(7, 0) < 0.025 < m.sign_test(6, 0) and m.sign_test(3, 3) == 1 and m.sign_test(0, 0) == 1 \
        and m.paired({"a": 0, "b": 1}, {"a": 1, "b": 1}, 10)["sign_test_p"] == 1


def check_line(m):
    v = m.compare(m.report(replies_of(m, False), "test"), m.report(replies_of(m), "test"), 200)["criteria"]["right"]
    return "95% interval +1.00 to +1.00" in m.line_of("right", v) and "sign test p" in m.line_of("right", v)


def check_other_wordings(m):
    """Each accepted wording counts, the two-place repair of one document too."""
    docs = {d["id"]: d for d in m.documents()}
    keys = m.key(list(docs.values()))
    return all(m.fixed(docs[i], f, docs[i]["text"].replace(f["find"], w)) for i, fs in keys.items() for f in fs for w in f["accept"]) \
        and "t02" not in json.loads((m.HOME / "planted.json").read_text(encoding="utf-8"))["clean"]


def check_test_only(m):
    try:
        m.compare(*[dict(m.report({}, "training"))] * 2, 10)
        return False
    except ValueError:
        return True


# ---- the page ---------------------------------------------------------------------------------------------------

L1 = DOC + " Ask the clerk."
L1_REPLY = 'CHANGE: "pays 400" -> "pays 600"\nREASON: The sum is wrong.\nCHANGE: "for a year" -> "for two years"\nREASON: Longer.\nANSWER: edit'


def page_docs():
    return [{"id": "t1", "split": "test", "text": DOC}, {"id": "t2", "split": "test", "text": "The hall opens at nine. Bring a pen."},
            {"id": "l1", "split": "training", "text": L1}, {"id": "l2", "split": "training", "text": DOC + " Keep this letter."}]


def page(m):
    return m.page_value({"t1": REPLY, "t2": "nonsense", "l1": L1_REPLY,
                         "l2": 'CHANGE: "Keep this letter." -> "Keep this letter safe."\nREASON: </script><b>nonsense\nANSWER: edit'}, page_docs())


def check_page_order(m):
    """All forty, the five he did first, then a test and a training document in turn; one with no reply is unreadable."""
    items = m.page_value({})["items"]
    ids = [c["id"] for c in items]
    return len(ids) == 40 and ids[:5] == list(m.FIRST) and ids[5][0] == "t" and ids[6][0] == "l" \
        and [c["side"] for c in items].count("test") == 20 and all(c["unreadable"] for c in items) \
        and all((c["side"] == "test") == (c["id"][0] == "t") for c in items)


def check_page_side(m):
    try:
        m.item({"id": "u01", "split": "second", "text": DOC}, "ANSWER: no change")
        return False
    except ValueError:
        return True


def check_page_safe(m):
    text = m.build(page(m))
    return text.count("</script") == 2 and "://" not in text and "default-src 'none'" in text and "nonsense" in text


def check_page_blind(m):
    text = m.build(page(m)).lower()
    return not any(w in text for w in ("qwen", "planted", "accept\"", "\"fault"))


def check_page_segments(m):
    c = page(m)["items"][0]
    return c["segments"] == [["keep", "The fund pays "], ["del", "400"], ["ins", "600"], ["keep", DOC[17:]]]


def check_page_sentence(m):
    """A change is shown in its whole sentence, with the model's reason."""
    ch = page(m)["items"][0]["changes"][0]
    return ch["segs"] == [["keep", "The fund pays "], ["del", "400"], ["ins", "600"], ["keep", " in May."]] \
        and ch["before"] == "The fund pays 400 in May." and ch["after"] == "The fund pays 600 in May." \
        and ch["reason"] == 'The document says "The club pays the rest".'


def check_sentences(m):
    text = "Pay 2.5 by May. Then rest! Is it?\nA heading\n\nOne e.g. two."
    return [text[a:b] for a, b in m.sentence_spans(text)] == ["Pay 2.5 by May.", "Then rest!", "Is it?", "A heading", "One e.g. two."]


def check_page_unsaid(m):
    """An edit made only inside the text is on the page, as one it did not say."""
    c = m.card({"id": "t1", "text": DOC}, REPLY.replace("kept for a year", "kept for two years"))
    return [(x["old"], x["unsaid"]) for x in c["changes"]] == [("pays 400", False), ("a year.", True)]


def check_page_fold(m):
    """An edit the text made right beside a listed change is that change's own screen, as the text has it; an edit
    apart from every listed change is still one it did not say."""
    got = [[(x["old"], x["new"], x["unsaid"]) for x in m.card({"id": "t1", "text": DOC}, REPLY.replace(a, b))["changes"]]
           for a, b in (("fund pays 600", "fund now pays 600"), ("pays 600 in", "pays 600 now in"), ("a year.", "two years."))]
    return got == [[("pays 400", "now pays 600", False)], [("pays 400", "pays 600 now", False)],
                   [("pays 400", "pays 600", False), ("a year.", "two years.", True)]]


def check_page_unreadable(m):
    c = next(x for x in page(m)["items"] if x["id"] == "t2")
    return c["unreadable"] and c["changes"] == [] and json.loads(m.TEXT.read_text(encoding="utf-8"))["unreadable"]


def check_page_says_writer(m):
    text = m.build(page(m))
    return all(w in text for w in ("Modelin değişikliği", "Gerekçe yazmamış.", "Bu değişiklik için ne dersin?", "Doğru düzeltme",
                                   "İkisi de olur", "+ Bu da olur: başka doğru yazılış ekle", "Belgenin tamamı",
                                   "Modelin kaçırdığı bir hata var mı?", "Yazar modelin", "Doğrusu (modelin önerisi kutuda, yalnızca düzelt)",
                                   "Model bunu metinde değiştirmiş ama değişiklik listesinde belirtmemiş."))


def check_page_loose(m):
    d = {"id": "x", "text": DOC}
    return m.card(d, LIST % "2. The club is vague.")["loose"] == ["The sum is wrong.", "The club is vague."]


def check_short(m):
    old = "The fund pays 400 in May and the club pays the rest of it."
    return m.short(old, old.replace("400", "600")) == [["keep", "fund pays"], ["del", "400"], ["ins", "600"], ["keep", "in May"]] \
        and m.short(old, old.replace("400", "600").replace("it.", "this."))[3] == ["keep", "…"] and m.short("a", "") == [["del", "a"]]


REPLIES = {"t1": REPLY, "t2": "nonsense", "l1": L1_REPLY, "l2": "x"}
GOOD = {"changes": {"0": {"verdict": "good", "reason": "right"}}, "missed": "no"}


def answers_of(m, v, **kw):
    return dict({"schema": m.ANSWERS_SCHEMA, "set": m.set_id(v), "test_only": {"t1": GOOD}, "training_only": {}}, **kw)


def refused(m, a, v):
    try:
        m.read_answers(a, REPLIES, v)
        return False
    except ValueError:
        return True


def check_page_sides(m):
    """A test document's answer is never read as a fix, nor a training one as a rating."""
    v = page(m)
    return refused(m, answers_of(m, v, test_only={}, training_only={"t1": GOOD}), v) and refused(m, answers_of(m, v, test_only={"l1": GOOD}), v) \
        and not refused(m, answers_of(m, v), v)


def check_page_other_set(m):
    v = page(m)
    return refused(m, answers_of(m, v, set="000000000000"), v) and refused(m, answers_of(m, v, schema="output-quality-answers-v1"), v) \
        and refused(m, answers_of(m, v, test_only={"t1": {"changes": {"0": {"verdict": "fine"}}}}), v)


def pair_of(m, answer, i="l1"):
    v = page(m)
    got = m.read_answers(answers_of(m, v, test_only={}, training_only={i: answer}), REPLIES, v)
    return (got["pairs_training_only"] or [None])[0], got["not_built"]


def check_pair_built(m):
    """His answer on a training document in the reply form: the change he called right, with its reason he called right,
    and the sentence he fixed, each written as few words as stand once."""
    pair, _ = pair_of(m, {"changes": {"0": {"verdict": "good", "reason": "right"}, "1": {"verdict": "bad", "reason": "wrong"}},
                          "missed": "yes", "found": {"1": {"text": "The club pays all the rest of it.", "kinds": ["meaning"]}}})
    return pair["fixed"] == ('CHANGE: "400" -> "600"\nREASON: The sum is wrong.\nCHANGE: "pays the" -> "pays all the"\n'
                             'REASON: The meaning or the logic is wrong.\nANSWER: edit') and pair["bad"] == L1_REPLY and "no_reason_for" not in pair


def check_pair_none(m):
    pair, _ = pair_of(m, {"changes": {"0": {"verdict": "either", "reason": "partly"}, "1": {"verdict": "bad", "reason": "wrong"}}, "missed": "no"})
    return pair["fixed"] == "ANSWER: no change"


def check_pair_test_never(m):
    """Whatever he writes on a test document is never a training pair; it goes to the key's additions alone."""
    v = page(m)
    his = {"changes": {"0": {"verdict": "better", "text": "The fund pays six hundred in May.", "reason": "partly"}}, "missed": "no"}
    got = m.read_answers(answers_of(m, v, test_only={"t1": his}), REPLIES, v)
    return got["pairs_training_only"] == [] and got["not_built"] == [] and got["key_additions_test_only"]["t1"]["accept"] == [
        {"span": [0, 25], "text": "The fund pays six hundred in May.", "from": "his"}] and got["counts"]["verdict"]["better"] == 1


def check_pair_unfinished(m):
    pair, kept = pair_of(m, {"changes": {"0": {"verdict": "good"}}, "missed": "no"})
    return pair is None and kept[0]["why"] == "not finished"


def check_pair_reason(m):
    """A fix with a reason he called right keeps it, one with a kind of error says it, one with neither is named."""
    better = {"verdict": "better", "text": "The fund pays 650 in May.", "reason": "partly"}
    a, _ = pair_of(m, {"changes": {"0": dict(better, kinds=["consistency"]), "1": {"verdict": "bad", "reason": "wrong"}}, "missed": "no"})
    b, _ = pair_of(m, {"changes": {"0": better, "1": {"verdict": "bad", "reason": "wrong"}}, "missed": "no"})
    return "REASON: A number, date or item" in a["fixed"] and "REASON" not in b["fixed"] and b["no_reason_for"] == ["400"]


def check_pair_also(m):
    """A second right wording is no second change: the first is the target, the rest are for the key. A sentence tapped
    and taken away again (null) is no answer."""
    pair, _ = pair_of(m, {"changes": {"0": {"verdict": "bad", "reason": "wrong"}, "1": {"verdict": "bad", "reason": "wrong"}}, "missed": "yes",
                          "found": {"1": None, "3": {"text": "Ask the clerk today.", "also": ["", "Ask the clerk now."], "kinds": ["style"]}}})
    return pair["fixed"] == 'CHANGE: "clerk." -> "clerk today."\nREASON: The wording is poor.\nANSWER: edit'


def check_pair_delete(m):
    """Words he took out are a change too, written with a neighbour that stands once."""
    pair, _ = pair_of(m, {"changes": {"0": {"verdict": "bad", "reason": "wrong"}, "1": {"verdict": "bad", "reason": "wrong"}}, "missed": "yes",
                          "found": {"1": {"text": "The club pays the rest.", "kinds": ["style"]}, "3": {"text": "Ask clerk."}}})
    return pair["fixed"] == 'CHANGE: "rest of it." -> "rest."\nREASON: The wording is poor.\nCHANGE: "Ask the" -> "Ask"\nANSWER: edit' \
        and pair["no_reason_for"] == ["Ask the"]


def check_pair_layered(m):
    """A change he called right and a fix of the same sentence: his sentence, prefilled with the change, is the answer,
    and it is a pair."""
    pair, kept = pair_of(m, {"changes": {"0": {"verdict": "good", "reason": "right"}, "1": {"verdict": "bad", "reason": "wrong"}}, "missed": "yes",
                             "found": {"0": {"text": "The fund pays 600 in June.", "base": "The fund pays 600 in May."}}})
    return kept == [] and pair["fixed"] == ('CHANGE: "400" -> "600"\nREASON: The sum is wrong.\nCHANGE: "May." -> "June."\n'
                                            'REASON: The sum is wrong.\nANSWER: edit')


def check_key_final(m):
    """On a test document a change he called right counts only as the whole sentence after all his answers: a sentence
    that still holds the planted error is never a right wording; fixed in the same sentence, it is."""
    v = page(m)
    t1 = next(c for c in v["items"] if c["id"] == "t1")
    fault = {"find": "in May", "accept": ["in June"], "start": 18, "end": 24}
    doc = {"id": "t1", "text": DOC}

    def fixed(answer, after):
        merged, _t, record = m.oqs.with_operator({"t1": [dict(fault)]}, [doc], {"t1": m.key_additions(t1, answer)})
        return m.oqs.fixed(doc, merged["t1"][0], after), record
    alone, record = fixed({"changes": {"0": {"verdict": "good", "reason": "right"}}, "missed": "no"}, DOC.replace("400", "600"))
    both, _ = fixed({"changes": {"0": {"verdict": "good", "reason": "right"}}, "missed": "yes", "found": {"0": {"text": "The fund pays 600 at Easter."}}},
                    DOC.replace("400 in May", "600 at Easter"))
    return not alone and record["disputes"][0]["why"] == "his sentence keeps the planted words" and both


def check_key_keeps(m):
    """The key's side: a sentence that keeps the planted words with their neighbours is listed, never taken."""
    doc = {"id": "x", "text": DOC}
    adds = {"x": {"accept": [{"span": [0, 25], "text": "The fund pays 600 in May.", "from": "his"},
                             {"span": [0, 25], "text": "The fund pays 400 in June.", "from": "his"}], "tolerated": []}}
    merged, _t, record = m.with_operator({"x": [{"find": "in May", "accept": ["in June"], "start": 18, "end": 24}]}, [doc], adds)
    return merged["x"][0]["accept_sentences"] == ["The fund pays 400 in June."] and len(record["disputes"]) == 1


def check_page_order_changes(m):
    """A document's changes in the document's order, whatever order the reply listed them in."""
    raw = 'CHANGE: "for a year" -> "for two years"\nREASON: a.\nCHANGE: "pays 400" -> "pays 600"\nREASON: b.\nANSWER: edit'
    c = m.item({"id": "t1", "split": "test", "text": DOC}, raw)
    return [x["reason"] for x in c["changes"]] == ["b.", "a."]


def check_wide_sentence(m):
    """A sentence inside a change that spans two: its box opens with the whole changed span, and Python takes that span."""
    got = node(m, """PAGE;const z={id:"z",segments:[["keep","A one. B two."]],spans:[[0,6],[7,13]],sentences:["A one.","B two."],
 changes:[{placed:true,at:[2,8],new:"one; b",span:[0,13],after:"A one; b two."}]};A.items.z={changes:{"0":{verdict:"good"}}};
console.log(JSON.stringify(sentence(z,1)))""")
    it = {"spans": [[0, 6], [7, 13]]}
    return got == {"text": "A one; b two.", "span": [0, 13]} and m.found_span(it, 1, {"span": [0, 13]}) == (0, 13) \
        and m.found_span(it, 1, {"span": [2, 13]}) == (7, 13) and m.found_span(it, 1, None) == (7, 13)


def check_prefill(m):
    """A box opens with his earlier answers in it: a tapped sentence with the change he called right, a second change of
    a sentence with the first."""
    got = node(m, """PAGE;const c=D.items.find(x=>x.id==="l1");A.items.l1={changes:{"0":{verdict:"good"}}};
const z={id:"z",segments:[["keep","The fund pays 400 in May."]],spans:[[0,25]],sentences:["The fund pays 400 in May."],
 changes:[{placed:true,at:[14,17],new:"600",span:[0,25],after:"The fund pays 600 in May."},{placed:true,at:[21,24],new:"June",span:[0,25],after:"The fund pays 400 in June."}]};
A.items.z={changes:{"0":{verdict:"good"}}};const r=[sentence(c,0).text,opening(z,1)];A.items.z.changes["0"]={verdict:"better",text:"The fund pays 650 in May."};r.push(opening(z,1));
console.log(JSON.stringify(r))""")
    return got == ["The fund pays 600 in May.", "The fund pays 600 in June.", "The fund pays 650 in June."]


def check_convert(m):
    """The old page's fixes in the new form: the sentence with his words put in, his reason kept, read as before."""
    v = page(m)
    old = {"schema": "output-quality-answers-v1", "set": "old", "when": {"fix.l1": 5}, "ratings_test_only": {"t1": {"place": True}},
           "fixes_training_only": {"l1": {"changes": [{"wrong": "ask the clerk.", "right": "ask the clerk today.", "why": "Say when."}]},
                                   "l2": {"none": True}}}
    new = m.convert_v1(old, v)
    got = m.read_answers(new, REPLIES, v)
    pairs = {p["id"]: p["fixed"] for p in got["pairs_training_only"]}
    return new["test_only"] == {} and new["old_ratings_test_only_unread"] == {"t1": {"place": True}} and new["when"] == {"l1": 5} \
        and pairs == {"l1": 'CHANGE: "clerk." -> "clerk today."\nREASON: Say when.\nANSWER: edit', "l2": "ANSWER: no change"}


# ---- his answers in the key --------------------------------------------------------------------------------------

FAULT = {"find": "400", "accept": ["600"], "start": 14, "end": 17}


def check_key_merge(m):
    """A sentence he wrote counts as right, a change he called harmless leaves a clean document alone; the frozen key
    is not touched."""
    docs = [{"id": "x", "text": DOC}, {"id": "y", "text": DOC}]
    keys = {"x": [dict(FAULT)], "y": []}
    adds = {"x": {"accept": [{"span": [0, 25], "text": "The fund pays six hundred in May.", "from": "better"}], "tolerated": []},
            "y": {"accept": [], "tolerated": [{"before": "Receipts are kept for a year.", "after": "Receipts are kept for one year.", "from": "either"}]}}
    merged, tolerated, record = m.with_operator(keys, docs, adds)
    six, one = DOC.replace("400", "six hundred"), DOC.replace("a year", "one year")
    return not m.fixed(docs[0], keys["x"][0], six) and m.fixed(docs[0], merged["x"][0], six) and "accept_sentences" not in keys["x"][0] \
        and not m.left_alone(docs[1], one) and m.left_alone(docs[1], one, tolerated["y"]) and len(record["merged"]) == 2 \
        and m.score_reply(docs[1], 'CHANGE: "a year" -> "one year"\nREASON: x.\nANSWER: edit', [], tolerated["y"])[0]["left_alone"] == 1


def check_key_dispute(m):
    """Harmless, he says, where the key plants a fault: listed, and nothing changes."""
    docs = [{"id": "x", "text": DOC}]
    adds = {"x": {"accept": [], "tolerated": [{"before": "The fund pays 400 in May.", "after": "The fund pays 400 in June.", "from": "either"}]}}
    _merged, tolerated, record = m.with_operator({"x": [dict(FAULT)]}, docs, adds)
    return tolerated == {} and record["disputes"][0]["why"].startswith("harmless")


def check_lenient(m):
    """Case and punctuation aside, nothing else; never for a fault in them."""
    d = {"id": "x", "text": DOC}
    marks = {"find": "The club", "accept": ["the club"], "start": 26, "end": 34}
    return m.fixed(d, FAULT, DOC.replace("400 in", "600 In"), True) and not m.fixed(d, FAULT, DOC.replace("400 in", "600 In")) \
        and not m.fixed(d, FAULT, DOC.replace("400", "six hundred"), True) and not m.fixed(d, marks, DOC, True) \
        and m.left_alone(d, DOC.replace("May.", "May;"), lenient=True) and not m.left_alone(d, DOC.replace("May.", "June."), lenient=True)


def check_report_key(m):
    raws = replies_of(m)
    a, b = m.report(raws, "test"), m.report(raws, "test", {}, True)
    return a["key"] == "frozen" and b["key"] == "frozen+operator+case and punctuation aside" and a["edits"] == b["edits"]


# ---- the page's script -------------------------------------------------------------------------------------------

def node(m, script, also=()):
    """The page's own script with a stand-in for the browser, and `script` around it; what it prints last."""
    text = m.build(page(m), also=also)
    text = m.web_page(text) if "WEB;" in script else text
    code = text[text.rindex("<script>") + 8:text.rindex("</script>")]
    data = text[text.index('id="data">') + 10:]
    start = """const EL=()=>({style:{},appendChild(x){this.lastChild=x},remove(){},focus(){},select(){},querySelectorAll:()=>[],set textContent(v){this.t=v},get textContent(){return DATA}});
const DATA=%s,KEEP={},STATUS=EL(),HEARD={};
globalThis.document={getElementById:i=>i==="s"?STATUS:EL(),createElement:EL,body:EL(),addEventListener:(k,f)=>HEARD[k]=f,visibilityState:"hidden"};
globalThis.window={scrollTo(){}};
globalThis.localStorage={getItem:k=>KEEP[k]||null,setItem:(k,v)=>{KEEP[k]=v}};
const REAL=setTimeout,wait=n=>new Promise(r=>REAL(r,n));
""" % json.dumps(data[:data.index("</script>")])
    with tempfile.TemporaryDirectory() as t:
        p = Path(t) / "p.js"
        p.write_text(start + script.replace("WEB;", "PAGE;").replace("PAGE;", code.replace('"use strict";', "") + "\n"), encoding="utf-8")
        r = subprocess.run(["node", str(p)], capture_output=True, timeout=60)
    return json.loads(r.stdout.decode("utf-8").strip().splitlines()[-1]) if not r.returncode else r.stderr.decode()


def check_done(m):
    """A screen is done with a verdict, the reason rated where there is one, his words where he chose to write, and a
    sentence he tapped changed."""
    got = node(m, """PAGE;const c=D.items.find(x=>x.id==="l1"),s=screens([c]),r=[],last=s[s.length-1];
r.push(done(s[0]));A.items.l1={changes:{"0":{verdict:"good"}}};r.push(done(s[0]));A.items.l1.changes["0"].reason="right";r.push(done(s[0]));
A.items.l1.changes["0"].verdict="better";A.items.l1.changes["0"].text=" ";r.push(done(s[0]));
A.items.l1.missed="yes";A.items.l1.found={"3":{text:c.sentences[3]}};r.push(done(last));A.items.l1.found["3"].text="Ask the clerk now.";r.push(done(last));
A.items.l1.missed="no";r.push(done(last));console.log(JSON.stringify([s.length,r]))""")
    return got == [3, [False, False, True, False, False, True, True]]


def check_screens(m):
    """One screen per change and one for what was missed; an unreadable reply has that one alone."""
    got = node(m, """PAGE;console.log(JSON.stringify(screens(D.items).map(x=>[x.c.id,x.i])))""")
    return got == [["t1", 0], ["t1", -1], ["l1", 0], ["l1", 1], ["l1", -1], ["t2", -1], ["l2", 0], ["l2", -1]]


def web(m, kept, act="", get=0, fail=0, cache="false", here=None, also=(), use="({doc:DOCS})", msg="x", pend=()):
    """A page with that kept in its store: {written, the most writes at once, tries, A, the status line}."""
    return node(m, """
const KEPT=%s;let sets=[],open=0,most=0,tries=0;
const DOCS=p=>({get:async()=>{await wait(%d);return {exists:p in KEPT,data:()=>KEPT[p],metadata:{fromCache:%s}}},
 set:async d=>{tries++;open++;most=Math.max(most,open);await wait(100);open--;if(tries<=%d)throw Error(%s);KEPT[p]=d;sets.push([p,JSON.parse(d.json)])}});
window.claude={use:async()=>%s};globalThis.setTimeout=(f,n)=>REAL(f,n>=100?10:n);
const HERE=%s;if(HERE)KEEP["shimmer-"+"%s"]=JSON.stringify(HERE);KEEP["shimmer-"+"%s"+"-pending"]=%s;
WEB;(async()=>{await wait(40);%s;await wait(600);console.log(JSON.stringify({sets:sets,most:most,tries:tries,A:A,status:STATUS.t}));process.exit(0)})();
""" % (json.dumps(kept), get, cache, fail, json.dumps(msg), use, json.dumps(here), m.set_id(page(m)), m.set_id(page(m)),
       json.dumps(json.dumps(list(pend))), act), also)


OLD = {"changes": {"0": {"verdict": "good", "reason": "right"}}, "found": {"1": {"text": "The club pays all the rest of it."}}, "missed": "yes"}


def store(m, at=10, s=None, test=None, training=None):
    return {"tier0/answers": {"json": json.dumps({"set": s or m.set_id(page(m)), "at": at,
                                                  "test_only": test or {"t1": {"changes": {"0": {"verdict": "bad", "reason": "wrong"}}}},
                                                  "training_only": training or {"l1": OLD}})}}


TAP = 'mine("t1").changes[0]={verdict:"good"};touch("t1","c0");mine("l1").missed="no";touch("l1","m")'


def check_web_merge(m):
    """A tap made before the store answered wipes nothing that was kept, and is kept itself."""
    w = web(m, store(m), TAP, get=90)
    last = w["sets"][-1][1]
    return last["test_only"] == {"t1": {"changes": {"0": {"verdict": "good"}}, "found": {}}} \
        and last["training_only"] == {"l1": dict(OLD, missed="no")} and w["A"]["items"]["t1"] == last["test_only"]["t1"] \
        and web(m, store(m))["A"]["items"].get("l1") == OLD


def check_web_newer(m):
    """Each answer whole: one this device gave and the store has not taken is this device's, null included, until the
    store takes it; every other answer is the store's. An old copy brings back no sentence taken away and joins no
    reason to a verdict it was not given."""
    old = {"test_only": {"t1": {"changes": {"0": {"verdict": "good", "reason": "right"}}}},
           "training_only": {"l1": dict(OLD, found={"1": {"text": "Old copy."}})}, "when": {"t1": 999, "l1": 999}}
    a = web(m, store(m, test={"t1": {"changes": {"0": {"verdict": "bad"}}}}, training={"l1": dict(OLD, found={"1": None})}), here=old)
    here = {"test_only": {"t1": {"changes": {"0": {"verdict": "either"}}}}, "training_only": {}, "when": {"t1": 1}}
    b = web(m, store(m), 'await wait(400);A.pend=KEEP["shimmer-"+D.set+"-pending"]', here=here, pend=["t1|c0"])
    return a["A"]["items"]["t1"]["changes"]["0"] == {"verdict": "bad"} and a["A"]["items"]["l1"]["found"] == {"1": None} \
        and b["sets"][-1][1]["test_only"]["t1"]["changes"]["0"] == {"verdict": "either"} and b["A"]["pend"] == "[]"


def check_web_emptied(m):
    """A sentence tapped away is null, and stays away through the merge."""
    w = web(m, store(m), 'mine("l1").found["1"]=null;touch("l1","f1")')
    return w["sets"][-1][1]["training_only"]["l1"]["found"] == {"1": None} and w["sets"][-1][1]["training_only"]["l1"]["changes"] == OLD["changes"]


OTHER = ('KEPT["tier0/answers"]={json:JSON.stringify({set:D.set,at:Date.now()+1e6,test_only:{t1:{changes:{},found:{"0":{text:"Other."}}}},'
         'training_only:{}})};')


def check_web_two(m):
    """Two devices: what the other wrote after this page read the store is kept beside what this one writes."""
    last = web(m, store(m), OTHER + TAP)["sets"][-1][1]["test_only"]["t1"]
    return last["found"] == {"0": {"text": "Other."}} and last["changes"]["0"]["verdict"] == "good"


def check_web_refused(m):
    """A write the store refuses as invalid is not tried again; the answers are shown to copy by hand."""
    w = web(m, {}, TAP, fail=99, msg="invalid_argument: too large")
    t = json.loads(m.TEXT.read_text(encoding="utf-8"))
    return w["tries"] == 1 and w["status"] == t["refused"] and t["refused"] != t["copy_by_hand"]


def check_web_other(m):
    """Another page's answers stay where they are, unless that page is named as one with the same cards; a document
    that holds no answers is taken."""
    mine = m.set_id(page(m))
    a, b = web(m, store(m, s="another"), TAP), web(m, store(m, s="another"), also=("another",))
    old = {"tier0/answers": {"json": json.dumps({"set": "another", "ratings_test_only": {}, "fixes_training_only": {}})}}
    c = web(m, old, TAP)
    return {x[0] for x in a["sets"]} == {"tier0/answers-" + mine} and b["A"]["items"]["l1"] == OLD and "reason" not in a["A"]["items"]["t1"]["changes"]["0"] \
        and {x[0] for x in c["sets"]} == {"tier0/answers"}


def check_web_one(m):
    w = web(m, {}, TAP + ';for(const n of [60,120])REAL(()=>touch("t1","c0"),n)')
    return w["sets"] and w["most"] == 1


def check_web_retry(m):
    w, c = web(m, {}, TAP, fail=2), web(m, {}, TAP, fail=99)
    t = json.loads(m.TEXT.read_text(encoding="utf-8"))
    return len(w["sets"]) >= 1 and w["tries"] >= 3 and w["status"] == t["saved"] and c["status"] == t["not_saved"]


def check_web_cached(m):
    """A copy from this device's own cache is not the store's word: nothing is written on it."""
    return web(m, store(m), TAP, cache="true")["tries"] == 0


def check_web_none(m):
    w = web(m, {}, TAP, use="null")
    return w["tries"] == 0 and w["status"] == json.loads(m.TEXT.read_text(encoding="utf-8"))["saved"]


def check_web_hidden(m):
    """Going away saves at once, without the wait, and reads the store first."""
    w = web(m, store(m), 'globalThis.setTimeout=()=>0;' + OTHER + TAP + ';HEARD.visibilitychange()')
    return len(w["sets"]) == 1 and w["sets"][0][1]["test_only"]["t1"]["found"] == {"0": {"text": "Other."}}


def check_web_opens(m):
    """A store that does not answer holds the page ten seconds at most."""
    return web(m, {}, 'A.seen=view===home&&current===""', get=5000)["A"].get("seen") and "setTimeout(open,10000)" in m.WEB


def check_web_local(m):
    """The browser keeps what the copy button gives, and reads it back."""
    here = {"test_only": {"t1": GOOD}, "training_only": {}, "when": {"t1": 5}}
    w = web(m, {}, 'A.back=JSON.stringify(A.items);' + TAP + ';A.kept=JSON.parse(KEEP["shimmer-"+D.set]).training_only', here=here, use="null")
    return json.loads(w["A"]["back"]) == {"t1": GOOD} and w["A"]["kept"]["l1"]["missed"] == "no"


def check_web_page(m):
    text = m.web_page(m.build(page(m)))
    return text.startswith("<title>") and "Content-Security-Policy" not in text and "<html" not in text and 'use("db")' in text \
        and ':root[data-theme="dark"]' in text and "tier0/answers" in text


# ---- the run ------------------------------------------------------------------------------------------------------

class Backend:
    def __init__(self, text="ANSWER: no change", tokens=5):
        self.text, self.tokens, self.asked = text, tokens, []

    def count_prompt(self, system, user):
        return 10

    def max_context(self):
        return 100

    def generate(self, system, user, n):
        self.asked.append((system, user))
        return {"text": self.text, "output_tokens": self.tokens, "payload": "rendered"}


def asked(m, backend, room=20):
    said = []
    with tempfile.TemporaryDirectory() as t:
        m.ask_all(backend, [{"id": "t01", "split": "test", "user": "u", "user_sha256": m.sha("u"), "max_new_tokens": room}], t,
                  lambda line, flush: said.append(json.loads(line[len("SHIMMER_ITEM "):])))
        kept = (Path(t) / "replies.jsonl").read_text(encoding="utf-8").count("\n")
    return said[0], kept


def check_ask(m):
    row, kept = asked(m, Backend())
    cut, _ = asked(m, Backend(tokens=20))
    over, _ = asked(m, Backend(), room=95)
    none, _ = asked(m, Backend(text=None))
    return row["ok"] and row["text"] and kept == 1 and cut["length_reached_allowance"] and not over["ok"] \
        and over["error"] == "prompt_over_context" and not none["ok"]


def check_ask_prompts(m):
    with tempfile.TemporaryDirectory() as t:
        p = Path(t) / "p.json"
        p.write_text(json.dumps({"prompts": [{"id": "a", "user": "changed", "user_sha256": m.sha("u")}]}), encoding="utf-8")
        try:
            m.read_prompts(p)
            return False
        except SystemExit:
            return True


def check_spec(m):
    """The spec passes the launch tool's own form check."""
    import rp_launch
    spec = m.build_spec("NVIDIA A40", 0.5, "tier0-1", "0" * 64, 60, 40, m.model.config())
    return rp_launch.check_spec(spec) == [] and spec["items_expected"] == 40 and spec["command"][-1].endswith("pod_tier0.py") \
        and spec["max_usd_per_gpu_hour"] > 0.5


def check_code_ships(m):
    """Every module the pod's two files import from the package is in the package."""
    return all((ROOT / c).is_file() for c in m.CODE) and {"tools/runpod/pod_model.py", "tools/loop/light_remote.py",
                                                        "tools/runpod_jobs/pod_common.py"} <= set(m.CODE)


def check_second(m):
    docs = m.documents("second")
    keys = m.key(docs)
    good = {d["id"]: answer_of(m, d, keys.get(d["id"], [])) for d in docs}
    r = m.report(dict(good, **replies_of(m)), "held_out")["criteria"]["right"]
    return len(docs) == 55 and set(keys) == {d["id"] for d in docs} - {"u27"} and (r["passed"], r["of"]) == (74, 74) \
        and sum(not f for f in keys.values()) == 19 and len(m.prompts_value()["prompts"]) == 40 and len(m.prompts_value("second")["prompts"]) == 55 and len(m.prompts_value("all")["prompts"]) == 95


def check_other_place(m):
    d = next(d for d in m.documents("second") if d["id"] == "u36")
    faults = m.key([d])["u36"]
    return [m.fixed(d, faults[0], d["text"].replace(a, b)) for a, b in (("for two weeks", "for four weeks"), ("29 May", "15 May"), ("no work", "some work"))] == [True, True, False]


def second_refused(m, docs):
    try:
        m.check_second(m.documents(), docs)
    except ValueError:
        return True
    return False


def check_second_apart(m):
    docs = m.documents("second")
    n = next(n for n, d in enumerate(docs) if d["origin"] == "human")
    page_ = next(d["source"] for d in m.documents() if d["origin"] == "human")
    return second_refused(m, [*docs[:n], dict(docs[n], source=page_), *docs[n + 1:]])


def check_second_balance(m):
    return second_refused(m, m.documents("second")[1:])


def check_jury_second(m):
    ids = {p["id"].split(".")[0] for p in m.prompts(dict(jury_replies(m), u01=m.oqs.COPY))}
    return "u01" in ids and "t01" in ids and not any(p["id"].startswith("t") for p in m.prompts({"u01": m.oqs.COPY}))


# ---- the jury --------------------------------------------------------------------------------------------------

def jury_replies(m):
    """The test set put right, but: one reply unreadable, one faulty and one clean document left alone, one training reply."""
    raws = replies_of(m.oqs)
    raws["t03"], raws["t04"] = "no answer line", m.oqs.COPY
    raws["l05"] = m.oqs.COPY
    return raws


def says(m, asked, **jurors):
    """Every juror's verdict on these prompts and on the controls, where the right answer is no."""
    asked = asked + ([] if any("order" in p for p in asked) else m.controls(jury_replies(m)))
    return [{"prompt": p["id"], "juror": j, "user_sha256": p["user_sha256"], "text": f(p)} for j, f in jurors.items() for p in asked]


def yes(p):
    return "yes"


def check_jury_test_only(m):
    ids = {p["id"].split(".")[0] for p in m.prompts(jury_replies(m))}
    return ids <= {d["id"] for d in m.oqs.documents("test")} and "t03" not in ids and "t01" in ids


def check_jury_blind(m):
    raws = jury_replies(m)
    users = [p["user"] for p in m.prompts(raws) + m.pair_prompts(raws, dict(raws, t01=m.oqs.COPY))]
    return len(users) > 50 and not any(w in u for u in users for w in ("t01", "Qwen", "before\n", "REVIEW B\nafter", "phi-4"))


def check_jury_shows(m):
    u = next(p["user"] for p in m.prompts(jury_replies(m)) if p["id"] == "t06.place")
    return "[-fell-]" in u and "{+rose+}" in u and m.form()["questions"]["place"] in u


def check_jury_other_text(m):
    raws = jury_replies(m)
    rows = says(m, m.prompts(raws), a=yes, b=yes)
    rows[0]["user_sha256"] = "0" * 64
    try:
        m.score(raws, rows)
    except ValueError:
        return True
    return False


def check_jury_missing(m):
    raws = jury_replies(m)
    asked = m.prompts(raws)
    bad = 0
    for rows in (says(m, asked, a=yes, b=yes)[1:], says(m, asked, a=yes)):
        try:
            m.score(raws, rows)
        except ValueError:
            bad += 1
    return bad == 2


def check_jury_all(m):
    raws = jury_replies(m)
    r = m.score(raws, says(m, m.prompts(raws), a=yes, b=lambda p: "no"))
    return r["shares"]["a"]["place"] == 0.9 and r["shares"]["b"]["place"] < 0.5 and r["rows"]["t01"]["place"] == 0


def check_jury_rows(m):
    """Unreadable is no; nothing changed is yes on a clean document and no on a faulty one."""
    raws = jury_replies(m)
    r = m.score(raws, says(m, m.prompts(raws), a=yes, b=yes))["rows"]
    return [set(r[i].values()) for i in ("t03", "t04", "t05", "t01")] == [{0}, {0}, {1}, {1}]


def check_jury_each(m):
    """Each juror's figures stand apart from the jury's, in the score and in the comparison: one juror who says yes to
    all and one who says no to all give the jury no on all and the first juror yes."""
    raws = jury_replies(m)
    before = m.score(raws, says(m, m.prompts(raws), a=lambda p: "no", b=lambda p: "no"))
    after = m.score(raws, says(m, m.prompts(raws), a=yes, b=lambda p: "no"))
    got = m.compare(before, after)
    return after["juror_rows"]["a"]["t01"]["place"] == 1 and after["rows"]["t01"]["place"] == 0 \
        and got["place, a alone"]["better"] > 0 and got["place"]["better"] == 0 and got["place, b alone"]["better"] == 0


def check_jury_none(m):
    raws = jury_replies(m)
    r = m.score(raws, says(m, m.prompts(raws), a=yes, b=lambda p: "none"))
    return r["rows"]["t01"]["place"] == 0 and len(r["no_answer"]["b"]) == len(m.prompts(raws))


def check_kappa(m):
    return m.kappa([(1, 1)] * 5 + [(0, 0)] * 5) == 1 and m.kappa([(1, 1)] * 9 + [(1, 1)]) is None and abs(m.kappa([(1, 1), (1, 0), (0, 1), (0, 0)])) < 1e-9


def check_jury_unknown(m):
    raws = {"u27": m.oqs.COPY, "u01": m.oqs.COPY}
    r = m.score(raws, [dict(x) for x in says(m, m.prompts(raws), a=yes, b=yes) if not x["prompt"].endswith("control")])
    return r["rows"]["u27"]["place"] is None


def check_control(m):
    """The reason shown is another document's, the changes its own."""
    raws = {i: x.replace("It is wrong.", "Because of %s." % i) for i, x in jury_replies(m).items()}
    rows = m.controls(raws)
    return 5 < len(rows) <= 20 and all("Because of %s." % p["id"].split(".")[0] not in p["user"] and "Because of t" in p["user"] for p in rows)


def control_replies(m):
    return {i: x.replace("It is wrong.", "Because of %s." % i) for i, x in jury_replies(m).items()}


def check_control_rows(m):
    raws = control_replies(m)
    rows = [{"prompt": p["id"], "juror": j, "user_sha256": p["user_sha256"], "text": "yes"} for j in "ab" for p in m.prompts(raws) + m.controls(raws)]
    return m.score(raws, rows)["control"]["a"] == {"n": len(m.controls(raws)), "yes": 1}


def check_measured(m):
    k = m.agreement({"a.place": 1, "b.place": 1}, {"a": {"place": True}, "b": {"place": True}})["place"]
    return k["kappa"] is None and not k["measured"]


def check_jury_no_reason(m):
    raws = dict(jury_replies(m), t01='CHANGE: "3 changes across" -> "2 changes across"\nANSWER: edit')
    asked = m.prompts(raws)
    ids = {p["id"] for p in asked}
    r = m.score(raws, says(m, asked, a=yes, b=yes))
    return "t01.place" in ids and "t01.reason_belongs" not in ids and r["rows"]["t01"]["reason_belongs"] == 0


def check_jury_operator(m):
    raws = jury_replies(m)
    r = m.score(raws, says(m, m.prompts(raws), a=yes, b=yes), {"t01": {"place": True}, "t02": {"place": False}, "t05": {"unchanged": True}})
    k = r["with_the_operator"]["jury"]
    return (k["place"]["n"], k["place"]["agreed"], k["unchanged"]["n"]) == (2, 1, 1)


def two_runs(m):
    after = jury_replies(m)
    before = dict(after, **{i: m.oqs.COPY for i in ("t01", "t02", "t06")})
    before["t07"] = "no answer line"
    return before, after


def likes(asked, run):
    return lambda p: "AB"[p["order"].index(run)]


def check_pairs(m):
    b, a = two_runs(m)
    asked = m.pair_prompts(b, a)
    r = m.pairs(b, a, says(m, asked, x=likes(asked, "after"), y=likes(asked, "after")))
    return r["count"] == {"before": 0, "after": 4, "tie": 16} and r["documents"]["t07"] == "after"


def check_pairs_place(m):
    """A juror that always takes the first prefers nothing."""
    b, a = two_runs(m)
    asked = m.pair_prompts(b, a)
    return m.pairs(b, a, says(m, asked, x=lambda p: "A", y=lambda p: "A"))["count"] == {"before": 0, "after": 1, "tie": 19}


def check_pairs_agree(m):
    b, a = two_runs(m)
    asked = m.pair_prompts(b, a)
    return m.pairs(b, a, says(m, asked, x=likes(asked, "after"), y=likes(asked, "before")))["count"] == {"before": 0, "after": 1, "tie": 19}


def spell(w):
    return {"Yes": [1], "No": [2], " Yes": [3, 1]}.get(w, [8, 9])


def check_verdict(m):
    v = [m.verdict(c, ["yes", "no"], spell)[0] for c in ([0, .6, .3, .1], [0, .2, .7, .1], [.4, .3, .1, .2])]
    return v == ["yes", "no", "none"]


def check_first_word(m):
    return m.token_ids(spell, "yes") == [1]


def check_jury_pin(m):
    """The pod fetches the packages and the jurors' files, every one by its SHA-256, and no other model."""
    pin = {"assets": {"sha256": "a", "members": {"wheels/x": {}, "hf_cache/hub/models--q/x": {}}}, "models": ["q"]}
    v = m.view(pin)
    names = set(v["assets"]["members"])
    files = [f for j in v["models"] for f in j["files"].values()]
    return "wheels/x" in names and not any("models--q" in n for n in names) and len(v["models"]) == 2 \
        and len(names) == 1 + 2 + len(files) and all(len(f["sha256"]) == 64 and f["bytes"] > 0 for f in files) \
        and not any("qwen" in j["model_id"].lower() for j in v["models"])


def check_jury_job(m):
    v = m.prompts_value(jury_replies(m.jury))
    spec = m.t0.build_spec("NVIDIA A40", 0.5, "jury-1", "0" * 64, 60, 9, m.t0.model.config(), m.CODE[0])
    return v["asked_by"] == 2 and spec["command"][-1].endswith("pod_jury.py") and all((ROOT / c).is_file() for c in m.CODE)


def check_jury_code(m):
    return {"tools/runpod_jobs/pod_jury.py", "tools/runpod_jobs/jury_ask.py", "tools/runpod_jobs/tier0_ask.py", "config/tier0_jury.json"} <= set(m.CODE)


def jury_cfg(*jurors):
    real = json.loads((ROOT / "config" / "tier0_jury.json").read_text(encoding="utf-8"))
    return dict(real, jurors=[dict(real["jurors"][0], **j) for j in jurors])


def stops(f):
    try:
        f()
    except SystemExit:
        return True
    return False


def check_jury_family(m):
    """A juror is refused when its family, model id or base model holds a barred family's name or alias, in any case."""
    def bad(**j):
        return stops(lambda: m.seated(jury_cfg(dict({"name": "x"}, **j))))
    return not stops(lambda: m.jurors()) and not bad() \
        and bad(family="Mistral") and bad(family="qwen") and bad(family="Mixtral") \
        and bad(model_id="someone/Qwen2.5-32B-bnb-4bit") and bad(model_id="someone/QwQ-32B-bnb-4bit") \
        and bad(model_id="someone/Mixtral-8x7B-bnb-4bit") and bad(model_id="someone/Ministral-8B-bnb-4bit") \
        and bad(model_id="someone/Codestral-22B-bnb-4bit") \
        and bad(base_model="mistralai/Mixtral-8x22B-Instruct-v0.1") and bad(base_model="Qwen/QwQ-32B") \
        and bad(base_model="mistralai/Ministral-8B-Instruct-2410") and bad(base_model="mistralai/Codestral-22B-v0.1")


def check_jury_family_declared(m):
    """A juror with no family or no base model declared is refused."""
    return stops(lambda: m.seated(jury_cfg({"name": "x", "family": ""}))) \
        and stops(lambda: m.seated(jury_cfg({"name": "x", "base_model": ""}))) and not stops(lambda: m.seated(jury_cfg({"name": "x"})))


def writer_root(t, writer="unsloth/Qwen2.5-7B-Instruct-bnb-4bit", reason=None):
    """A folder with the real jury config and a writer and reason model of our choosing."""
    root = Path(t)
    (root / "config").mkdir(exist_ok=True)
    for name in ("tier0_jury.json", "output_quality_ogl.json", "final_models.json"):
        (root / "config" / name).write_text((ROOT / "config" / name).read_text(encoding="utf-8"), encoding="utf-8")
    final = json.loads((root / "config" / "final_models.json").read_text(encoding="utf-8"))
    final["producer"]["model_id"] = writer
    (root / "config" / "final_models.json").write_text(json.dumps(final), encoding="utf-8")
    if reason is not None:
        (root / "config" / "output_quality_ogl.json").write_text(json.dumps({"reason": reason}), encoding="utf-8")
    return root


def check_jury_writer_barred(m):
    """The bar is the writer's own config's: a writer of no barred family seats no jury, on the laptop and the pod alike."""
    with tempfile.TemporaryDirectory() as t:
        good = not stops(lambda: m.jurors(writer_root(t)))
    with tempfile.TemporaryDirectory() as t:
        other = stops(lambda: m.jurors(writer_root(t, writer="meta-llama/Llama-3.1-8B-Instruct")))
    with tempfile.TemporaryDirectory() as t:
        qwq = not stops(lambda: m.jurors(writer_root(t, writer="Qwen/QwQ-32B")))
    return good and other and qwq


def check_jury_old_config(m):
    """The two-judge config of 11 December 2026 (Phi 4 and Mistral Small) no longer seats a jury."""
    old = subprocess.run(["git", "show", "b68bdf6a:config/tier0_jury.json"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    cfg = json.loads(old.stdout)
    now = json.loads((ROOT / "config" / "tier0_jury.json").read_text(encoding="utf-8"))
    jurors = [dict(j, base_model=j["model_id"]) for j in cfg["jurors"]]
    return [j["name"] for j in cfg["jurors"]] == ["phi-4", "mistral-small"] and stops(lambda: m.seated(dict(
        cfg, jurors=jurors, barred_families=now["barred_families"])))


def check_jury_old_verdicts(m):
    """Verdicts of the old jury still score and compare among themselves: the figures read jurors from the verdicts."""
    raws = jury_replies(m)
    r = m.score(raws, says(m, m.prompts(raws), **{"phi-4": yes, "mistral-small": yes}))
    new = m.score(raws, says(m, m.prompts(raws), **{"phi-4": yes, "glm-4-32b": yes}))
    same = m.compare(r, r)
    try:
        m.compare(r, new)
        mixed = True
    except ValueError:
        mixed = False
    return r["jurors"] == ["mistral-small", "phi-4"] and r["rows"]["t01"]["place"] == 1 and same["place"]["n"] > 0 and not mixed


def check_jury_new_entry(m):
    """The new juror loads: a family that is not barred, its revision pinned, every file with its size and SHA-256, its
    weights 4-bit and under half a 48 GB card, and the reason model's files still pinned among the retired."""
    cfg = json.loads((ROOT / "config" / "tier0_jury.json").read_text(encoding="utf-8"))
    seats = m.jurors()
    glm = next(j for j in seats if j["name"] == "glm-4-32b")
    weights = sum(f["bytes"] for n, f in glm["files"].items() if n.endswith(".safetensors"))
    reason = json.loads((ROOT / "config" / "output_quality_ogl.json").read_text(encoding="utf-8"))["reason"]
    return [j["name"] for j in seats] == ["phi-4", "glm-4-32b"] and len(glm["revision"]) == 40 \
        and all(len(f["sha256"]) == 64 and f["bytes"] > 0 for f in glm["files"].values()) \
        and weights < 24e9 and "bnb-4bit" in glm["model_id"] and glm["license"] == "MIT" \
        and any(r["model_id"] == reason["model_id"] and r["revision"] == reason["revision"] for r in cfg["retired"])


class Tok:
    def __init__(self):
        self.seen = []

    def apply_chat_template(self, turns, tokenize, add_generation_prompt):
        return "<|assistant|>"

    def encode(self, text, add_special_tokens):
        self.seen.append(text)
        return {"Yes": [1], "No": [2]}.get(text, [7, 8, 9])


def check_jury_tail(m):
    """A juror's declared prompt tail follows the rendered turn, and only that juror's."""
    with tempfile.TemporaryDirectory() as t:
        tok, p = Tok(), {"id": "t01.place", "user": "u", "user_sha256": "s", "answers": ["yes", "no"]}
        m.sit("glm", "sys", tok, lambda ids: [0, .9, .1, 0, 0, 0, 0, 0, 0, 0], [p], t, emit=lambda *a, **k: None, tail="\n")
        m.sit("phi", "sys", tok, lambda ids: [0, .9, .1, 0, 0, 0, 0, 0, 0, 0], [p], t, emit=lambda *a, **k: None)
        rendered = [x for x in tok.seen if x.startswith("<|assistant|>")]
        rows = [json.loads(x) for x in (Path(t) / "verdicts.jsonl").read_text(encoding="utf-8").splitlines()]
    return rendered == ["<|assistant|>\n", "<|assistant|>"] and [r["text"] for r in rows] == ["yes", "yes"]


def check_jury_rendered(m):
    """Each verdict row records the juror's prompt tail and the SHA-256 of the whole rendered prompt, tail included."""
    import hashlib
    with tempfile.TemporaryDirectory() as t:
        tok, p = Tok(), {"id": "t01.place", "user": "u", "user_sha256": "s", "answers": ["yes", "no"]}
        m.sit("glm", "sys", tok, lambda ids: [0, .9, .1, 0, 0, 0, 0, 0, 0, 0], [p], t, emit=lambda *a, **k: None, tail="\n")
        m.sit("phi", "sys", tok, lambda ids: [0, .9, .1, 0, 0, 0, 0, 0, 0, 0], [p], t, emit=lambda *a, **k: None)
        rows = [json.loads(x) for x in (Path(t) / "verdicts.jsonl").read_text(encoding="utf-8").splitlines()]
    sha = [hashlib.sha256(x.encode("utf-8")).hexdigest() for x in ("<|assistant|>\n", "<|assistant|>")]
    return [r.get("rendered_sha256") for r in rows] == sha and [r.get("prompt_tail") for r in rows] == ["\n", ""] \
        and all(r["user_sha256"] == "s" for r in rows)


def check_jury_reason_barred(m):
    """No jury sits while the training reasons' writer falls under no barred family, by its id, base model or family."""
    with tempfile.TemporaryDirectory() as t:
        good = not stops(lambda: m.jurors(writer_root(t)))
    with tempfile.TemporaryDirectory() as t:
        other = stops(lambda: m.jurors(writer_root(t, reason={"model_id": "google/gemma-2-27b-it", "base_model": "google/gemma-2-27b",
                                                              "family": "Gemma"})))
    with tempfile.TemporaryDirectory() as t:
        mixtral = not stops(lambda: m.jurors(writer_root(t, reason={"model_id": "someone/Mixtral-8x7B-bnb-4bit"})))
    return good and other and mixtral


def check_jury_pod_bar(m):
    """The pod's view seats the jurors through the same bar, and its package carries the writers' configs it reads."""
    return {"config/final_models.json", "config/output_quality_ogl.json"} <= set(m.CODE)


# ---- D-1490 and D-1491: CHANGE lines with no new words, the Markdown reading, the Markdown input ---------------------

MD_DOC = "Steps\n\n- Walk to the gate.\n- Wait for the bel.\n\n## Fees\n\n3. Pay at the door."


def check_no_new_words(m):
    """A CHANGE line that quotes words and gives none to put there is no edit: alone it refuses the reply under its own
    reason; beside a change that can be read it is counted in `unread` and the reply is read."""
    alone = m.from_reply("x", DOC, 'CHANGE: "pays 400 in May"\nREASON: The sum is wrong.\nANSWER: edit', markdown=False)
    both, _ = m.from_reply("x", DOC, 'CHANGE: "400" -> "600"\nREASON: The sum is wrong.\nCHANGE: "for a year"\nREASON: Too short.\n'
                                     "ANSWER: edit", markdown=False)
    return (alone == (None, "change_without_new_words") and both is not None
            and both["unread"] == {"change_without_new_words": 1} and [c["new"] for c in both["changes"]] == ["600"])


def check_markdown_switch(m):
    """The Markdown reading is off as shipped, on only when the file says "on", and any other value is refused."""
    with tempfile.TemporaryDirectory() as t:
        on, bad = Path(t) / "on.json", Path(t) / "bad.json"
        on.write_text('{"markdown_quotes": "on"}', encoding="utf-8")
        bad.write_text('{"markdown_quotes": "yes"}', encoding="utf-8")
        try:
            m.markdown_quotes(bad)
            refused = False
        except m.Refused:
            refused = True
        return m.markdown_quotes() is False and m.markdown_quotes(on) is True and refused


def check_markdown_mark(m):
    """Under the Markdown reading a quote's own line mark, another bullet than the document's, is not looked for, and
    the one the new words repeat is no part of them: the document keeps its mark. Off, the quote has no place."""
    reply = 'CHANGE: "* Wait for the bel." -> "* Wait for the bell."\nREASON: A letter is missing.\nANSWER: edit'
    on, _ = m.from_reply("x", MD_DOC, reply, markdown=True)
    off, _ = m.from_reply("x", MD_DOC, reply, markdown=False)
    return (on["proposed"] == MD_DOC.replace("bel.", "bell.") and on["changes"][0]["start"] >= 0
            and off["changes"][0]["start"] == -1)


def check_markdown_gap(m):
    """Under the Markdown reading a quote may leave out a line mark between two of its words; off, it has no place."""
    reply = 'CHANGE: "the gate. Wait for the bel." -> "the gate. Wait for the bell."\nREASON: A letter.\nANSWER: edit'
    on, _ = m.from_reply("x", MD_DOC, reply, markdown=True)
    off, _ = m.from_reply("x", MD_DOC, reply, markdown=False)
    return on["changes"][0]["old"] == "the gate.\n- Wait for the bel." and off["changes"][0]["start"] == -1


def check_markdown_run_on(m):
    """Under the Markdown reading a quote that runs past its line is read on to the next labelled line; off, the line
    names no new words."""
    reply = 'CHANGE: "Walk to the gate.\n- Wait for the bel." -> "Walk to the gate.\n- Wait for the bell."\nREASON: r\nANSWER: edit'
    on, _ = m.from_reply("x", MD_DOC, reply, markdown=True)
    off = m.from_reply("x", MD_DOC, reply, markdown=False)
    return on is not None and on["proposed"] == MD_DOC.replace("bel.", "bell.") and off == (None, "change_without_new_words")


PAGE = ("<h2>Fees</h2><p>You pay once.</p><ul><li>by card</li><li><p>by cash</p></li></ul><table><tr><td>x</td></tr></table>"
        '<ol start="3"><li>Ask at the desk.</li><li>Wait.</li></ol><h3>Help</h3><p>Ring us.</p>')


def check_md_page(m):
    """A page's own structure gives the marks: headings, bullets, numbered steps from the list's own start; a table is
    left out, as the plain text leaves it out."""
    blocks = m.marked_blocks(PAGE)
    text = "\n\n".join(t for _k, t in blocks)
    kinds, how = m.kinds_of(text, blocks)
    return m.marked(text, kinds) == ("## Fees\n\nYou pay once.\n\n- by card\n\n- by cash\n\n3. Ask at the desk.\n\n4. Wait.\n\n"
                                     "### Help\n\nRing us.") and how == {"same": 8}


def check_md_near(m):
    """A paragraph with a planted fault takes its block's mark when it is near alike; one that is no block stays plain."""
    blocks = m.marked_blocks(PAGE)
    kinds, how = m.kinds_of("Fees\n\nYou pay onse.\n\nby card\n\nSomething the page never said at all.", blocks)
    return kinds == [("h2",), ("p",), ("ul", 1, 1), None] and how == {"same": 2, "near": 1, "unmatched": 1}


def check_md_held_out(m):
    """A held-out document of the set is refused by id."""
    held = m.oqs.documents("test")[0]
    try:
        m.build({"documents": []}, None, training=[dict(held, source={"url": "x"})], keys={})
        return False
    except SystemExit:
        return True


def check_md_key(m):
    """Each form's key is placed in its own text; a fault that does not stand once there refuses the document."""
    got = m.placed_key([{"find": "pays 400", "accept": ["pays 600"]}], "- The fund pays 400 in May.")
    return got and got[0]["start"] == 11 and m.placed_key([{"find": "a b", "accept": ["c"]}], "a b and a b") is None


def check_md_prompts(m):
    """Both forms of every document are asked, by the same prompt form; the key is in no prompt."""
    value = {"documents": [{"id": "dev-1", "side": "development", "plain": "A\n\nB", "markdown": "## A\n\nB",
                            "key_plain": [{"find": "B"}], "key_markdown": [{"find": "B"}]}]}
    got = m.prompts_of(value)
    return ([p["id"] for p in got["prompts"]] == ["dev-1@plain", "dev-1@markdown"] and "## A" in got["prompts"][1]["user"]
            and "find" not in json.dumps(got))


def check_md_score(m):
    """The score counts both forms, the Markdown one under both readings, and pairs them."""
    plain, text = "Steps\n\nWait for the bel. Then go in.", "Steps\n\n- Wait for the bel. Then go in."
    value = {"documents": [{"id": "dev-1", "side": "development", "plain": plain, "markdown": text, "marked": True,
                            "key_plain": [{"find": "bel.", "accept": ["bell."], "start": 20, "end": 24}],
                            "key_markdown": [{"find": "bel.", "accept": ["bell."], "start": 22, "end": 26}]}]}
    raws = {"dev-1@plain": 'CHANGE: "the bel." -> "the bell."\nREASON: r\nANSWER: edit',
            "dev-1@markdown": 'CHANGE: "* Wait for the bel." -> "* Wait for the bell."\nREASON: r\nANSWER: edit'}
    got = m.score(value, raws)
    f = got["forms"]
    return (f["plain"]["faults_put_right"]["count"] == 1 and f["markdown"]["faults_put_right"]["count"] == 0
            and f["markdown, Markdown-aware reading"]["faults_put_right"]["count"] == 1 and got["label"].startswith("quick look"))


def check_salvage(m):
    """A reply with content that cannot be read in full is a parser failure, its quoted places and reasons kept, one
    plain line on why, the raw reply kept; only a reply with nothing labelled or quoted is gibberish (D-1496)."""
    raw = 'CHANGE: "pays 400 in May"\nREASON: The sum is wrong.\nANSWER: edit'
    got = m.salvage(DOC, raw, "change_without_new_words")
    junk = m.salvage(DOC, "zzkq wqv ppl", "no_answer_line")
    return (got["kind"] == "parser_failure" and got["raw"] == raw and got["reason"].startswith("Not read in full: ")
            and got["flagged"] == [{"words": "pays 400 in May", "start": 9, "end": 24, "reason": "The sum is wrong."}]
            and junk["kind"] == "gibberish")


def check_salvage_row(m):
    """An unreadable row carries what was salvaged, for the page; the report lists gibberish and parser failures apart."""
    row, _ = m.score_reply({"id": "x", "text": DOC}, 'CHANGE: "pays 400 in May"\nREASON: Wrong.\nANSWER: edit', [], markdown=False)
    return row["answered"] == 0 and row["salvage"]["kind"] == "parser_failure" and len(row["salvage"]["flagged"]) == 1


def rule(module, old, new):
    return module, old, new


Q, F, S, P, A, J = "output_quality", "output_quality_faith", "output_quality_set", "output_quality_page", "tier0_ask", "rp_tier0"
U, K, PJ, RJ = "output_quality_jury", "jury_ask", "pod_jury", "rp_jury"
M = "tier0_markdown"
CHECKS = [
    ("a change that is not where it says", check_placed, Q, 'and before[c["start"]:c["end"]] == c["old"]}', "}"),
    ("accepting all gives the proposal", check_applies, Q, 'whole(made is not None and alike_texts(made, o["proposed"]))', "whole(True)"),
    ("rejecting all gives the document", check_rejects, Q, "whole(back is not None and alike_texts(back, before))", "whole(True)"),
    ("an empty change", check_empty, Q, 'empty = {c["id"] for c in changes if not c["old"] and not c["new"]}', "empty = set()"),
    ("a change that changes nothing", check_noop, Q, 'noop = {c["id"] for c in changes if c["old"] == c["new"] and c["old"]}', "noop = set()"),
    ("overlapping changes", check_overlap, Q, 'return max(a["start"], b["start"]) < min(a["end"], b["end"]) or any(', "return any("),
    ("an insertion inside another change", check_overlap_inside, Q, 'y["start"] < x["start"] < y["end"]', "False"),
    ("a change wider than needed is reported", check_width, Q, "kept > WIDE_SHARE * n", "False"),
    ("a change with no place is a miss", check_form_miss, Q, 'if c["start"] >= 0 and not any(overlap(c, k) for k in taken):', "if True:"),
    ("the new words on the next line", check_form_next_line, Q, r"(\S.*(?:\n\s*(?:-+>|→|=+>).+)?)$", r"(\S.*)$"),
    ("the lines decide", check_form_lines_decide, Q, 'if out["changes"] and "<text>" not in raw.lower():', 'if said["answer"] == alike.EDIT and "<text>" not in raw.lower():'),
    ("two changes on the same words", check_form_overlap, Q, " and not any(overlap(c, k) for k in taken):", ":"),
    ("a reason that only repeats the change", check_reason_repeats, Q, "return bool(cut) and all(x[:1] in CLOSES and x[-1:] in CLOSES[x[:1]] for x in sides)", "return False"),
    ("a list above is the reason", check_list_is_reason, Q, 'if len(loose) == len(out["changes"]) == 1 and not any(r["text"] for r in out["reasons"]):', "if False:"),
    ("a list above is kept", check_list_kept, Q, 'out["loose"] = loose', 'out["loose"] = []'),
    ("the document said again is no reason", check_no_echo, Q, "if flat(x).casefold() not in whole", "if x"),
    ("a miss is not leaving it alone", check_miss_not_alone, S, ' and not output["changes"]}', "}"),
    ("the edit figures read the new form", check_edit_figures, S, "whole_reply(d, raws[d[\"id\"]])", "raws[d[\"id\"]]"),
    ("a reason points at a real change", check_reason_real, Q, "real = placed - noop - empty", "real = set(ids)"),
    ("a reason names no unknown change", check_reason_unknown, Q, ' or set(r["changes"]) - set(ids)])', "])"),
    ("a reason whose change has no place", check_reason_misplaced, Q, "real = placed - noop - empty", "real = set(ids) - noop - empty"),
    ("every change has a reason that speaks", check_change_reason, Q, 'set(ids) - {i for r in said for i', 'set(ids) - {i for r in reasons for i'),
    ("a form with no links is not scored on them", check_no_links, Q, 'linked = o.get("links_stated", True)', "linked = True"),
    ("a quote stands word for word", check_quotes, Q, r'r"(?<!\w)%s(?!\w)" % re.escape(p), flat(text)', 're.escape(p), flat(text)'),
    ("evidence is never the new wording", check_quotes, Q, "if not evidence and any(", "if any("),
    ("a quote from another input counts", check_quotes_other_input, Q, 'sources = [before, *(o.get("inputs") or {}).values()]', "sources = [before]"),
    ("a comment stands on something", check_anchor, Q, 'before[c["start"]:c["end"]].strip() or any(', "True or any("),
    ("text outside the changes", check_outside, Q, "edits += sum(not x for x in inside[i1:i2])", "pass"),
    ("text added outside the changes", check_outside, Q, "edits += j2 - j1", "pass"),
    ("each check is apart", check_apart, Q, 'n, d = sum(g["passed"] for g in got), sum(g["of"] for g in got)', "n, d = 2, 2"),
    ("a malformed output is refused", check_bad_output, Q, "good = type(v) is int", "good = True"),
    ("a reply's changes and reasons are read", check_reply, Q, '"changes": [last] if last else []', '"changes": []'),
    ("a reply's marks do not hide its lines", check_reply_marks, Q, 'ARROW = re.compile(r"\\s*(?:-+>|→|=+>)', 'ARROW = re.compile(r"\\s*(?:-+>|=+>)'),
    ("a CHANGE line is read in single quotes or none", check_reply_quotes, Q, "    if not close:\n        return text, \"\"\n", "    if not close:\n        return \"\", \"\"\n"),
    ("a remark is no part of the new words", check_reply_quotes, Q, "at = ends[0] if last else ends[-1]", "return text[1:].strip('\"'), ''"),
    ("an apostrophe closes nothing", check_reply_quotes, Q, "            and not re.match(r\"\\w\", text[m.start() + 1:m.start() + 2])]", "            ][:1]"),
    ("a remark is the reason where there is none", check_reply_remark, Q, "        if cid not in given:\n", "        if True:\n"),
    ("a REASON line does not hide the diff", check_reply_reason_alone, Q, '    if out["changes"]:\n        loose', "    if lines:\n        loose"),
    ("a text built from the lines is counted apart", check_reply_built, Q, '    if o.get("text_built"):', "    if False:"),
    ("a reply's misplaced change has no place", check_reply_misplaced, Q, "hits[0] if len(hits) == 1 else (-1, -1)", "hits[0] if hits else (0, 1)"),
    ("a reply that changed more than it said", check_reply_says_less, Q, 'sides.append((*built, o["proposed"]) if built else None)', "pass"),
    ("a reply with no CHANGE line is diffed", check_reply_diff, Q, 'out["links_stated"] = False', "pass"),
    ("a reply that cannot be read", check_reply_unreadable, Q, 'elif said["answer"] == alike.FAILURE:', 'elif False:'),
    ("a real .docx reads whole", check_docx, Q, 'before += text if state in ("keep", "del") else ""', 'before += text if state == "keep" else ""'),
    ("a .docx with a quiet edit", check_docx_original, Q, '    elif not same_lines(before, original):\n        o["before"] = original\n', ""),
    ("a .docx with no original is not scored on it", check_docx_no_original, Q, 'unread["original"] = "not given"', "pass"),
    ("an empty revision in a .docx", check_docx_empty, Q, 'self.pieces.append(("", inner))     # a revision that holds nothing', "pass"),
    ("a revision that writes the same", check_docx_noop, Q, 'noop = {c["id"] for c in changes if c["old"] == c["new"] and c["old"]}', "noop = set()"),
    ("a deletion inside an insertion", check_docx_nested, Q, 'changes += [dict(c, id=c["id"] + "+") for c in changes if c["id"] in both]', "pass"),
    ("a .docx comment that hangs nowhere", check_docx_comment, Q, '"start": place[a] if good else -1, "end": place[b] if good else -1', '"start": 0, "end": 3'),
    ("a new paragraph in a .docx", check_docx_paragraph, Q, 'kinds = {"ins" if c.tag in INS else "del" for c in mark if c.tag in REVISION} if mark is not None else set()', "kinds = set()"),
    ("the review builder's .docx, inside its headings", check_docx_builder, Q, "return rows[i][1], rows[i + len(want) - 1][2]", "return None"),
    ("what a .docx holds unread is counted", check_docx_unread, Q, "unread = {k: v for k, v in d.unread.items() if v}", "unread = {}"),
    ("faithful, stubborn and fragile are told apart", check_faithful, F, 'spans = case["control"] if way.startswith("control") else case["spans"]', 'spans = case["spans"]'),
    ("an unstable mark gets no case", check_unstable, F, 'if base is None or verdict(base, change, change["start"]) != "same":', "if base is None:"),
    ("a model error is no change of mind", check_faith_error, F, 'row[way] = "error" if got is None else', 'row[way] = "gone" if got is None else'),
    ("a reason that cites the changed words", check_cites_itself, F, "            return None\n        wide", "            pass\n        wide"),
    ("the evidence goes from every input", check_whole_input, F, '{n: perturbed(t, spans.get(n, []), put) for n, t in sources.items()}', '{n: perturbed(t, spans.get(n, []), put) if n == "before" else t for n, t in sources.items()}'),
    ("no call over the limit", check_calls, F, "if max_calls is not None and need > max_calls:", "if False:"),
    ("the evidence can be replaced by a declared text", check_replaced, F, '(replacements or {}).get(case["quote"], FILLER)', "FILLER"),
    ("a synthetic document stays in the test set", check_synthetic, S, '(d["split"] not in HELD_OUT or d.get("mark") != MARK)', 'False'),
    ("a source page is on one side", check_whole_split, S, 'if urls["test"] & urls["training"]:', "if False:"),
    ("both sides are balanced by kind", check_balance, S, 'if count["test"] != count["training"]:', "if False:"),
    ("the documents file tells no answer", check_tells, S, 'if set(d) & {"planted", "clean", "fault", "faults"}:', "if False:"),
    ("no prompt is made from the key", check_key_unread, S, 'form = _read("prompt.json")\n', 'form = _read("prompt.json")\n    _read("planted.json")\n'),
    ("a perfect and a broken set of replies", check_report, S, "row = {c: 0 for c in (\"answered\", *CHECKS)}", "row = {c: 1 for c in (\"answered\", *CHECKS)}"),
    ("a missing reply counts as wrong", check_missing_fails, S, 'for d in docs:\n        rows[d["id"]], output', 'for d in [x for x in docs if x["id"] in raws]:\n        rows[d["id"]], output'),
    ("a fault is put right in its place", check_fixed_place, S, 'wants = [" ".join([*before, w]).strip() + glue + " ".join(behind) for w', 'wants = [w for w'),
    ("a reply that ties no reason fails there", check_unlinked_fails, S, 'int(not output["changes"]) if c in', 'None if c in'),
    ("the interval is paired and reproducible", check_paired, S, "rng = random.Random(seed)", "rng = random.Random()"),
    ("the interval leaves out the far draws", check_paired, S, "percentile(means, 0.025)", "percentile(means, 0.0)"),
    ("the comparison is over the same documents", check_compare, S, 'if before["documents"] != after["documents"]:', "if False:"),
    ("the comparison is over the test set", check_test_only, S, 'or r["split"] not in (*HELD_OUT, "held_out")', ""),
    ("the sign test is two-sided", check_sign, S, "return min(1.0, 2 * sum(", "return min(1.0, sum("),
    ("the interval is printed", check_line, S, '95%% interval %s, better', 'interval hidden%.0s, better'),
    ("every accepted wording counts", check_other_wordings, S, 'for w in fault["accept"]]', 'for w in fault["accept"][:1]]'),
    ("one criterion over all twenty", check_report, S, 'row["right"] = row["fault_fixed"] if faults else row["left_alone"]', 'row["right"] = row["fault_fixed"]'),
    ("every reply is kept, with what went wrong", check_ask, A, "ok=text is not None and not error", "ok=True"),
    ("a prompt is the one its hash names", check_ask_prompts, A, "if sha(p['user']) != p['user_sha256']:", "if False:"),
    ("the launch spec is one the launch tool takes", check_spec, J, "disk_gb=cfg['disk_gb']", "disk_gb=0"),
    ("the pod gets what it imports", check_code_ships, J, "'tools/runpod/pod_model.py', ", ""),
    ("the jury sees the test set only", check_jury_test_only, U, "batches = [oqs.documents(s) for s in oqs.HELD_OUT]", "batches = [oqs.documents(), oqs.documents('second')]"),
    ("the second batch repeats no page", check_second_apart, S, 'raise ValueError("a source page in both batches")', "pass"),
    ("the second batch is balanced", check_second_balance, S, 'raise ValueError("the second batch is not balanced by kind")', "pass"),
    ("the second batch's key fits", check_second, S, 'value = {k: value[k] + more[k] for k in ("clean", "faults")}', "pass"),
    ("a batch is judged whole", check_jury_second, U, 'for docs in batches if set(replies)', 'for docs in batches[:1] if set(replies)'),
    ("a fault put right at another place", check_other_place, S, "    if any(fixed(doc, other, after, lenient) for other in fault.get(\"or\", [])):\n        return True\n", ""),
    ("what is not known has no value", check_jury_unknown, U, "if i in keys else None", "if i in keys else 0"),
    ("small letters in the form", check_form_small, Q, '(\\S.*(?:\\n\\s*(?:-+>|→|=+>).+)?)$", re.M | re.I)', '(\\S.*(?:\\n\\s*(?:-+>|→|=+>).+)?)$", re.M)'),
    ("the words on the line under CHANGE", check_form_under, Q, "(?:\\n(?![^\\w\\n]*(?:CHANGE|REASON|NOTE|ANSWER)\\b)[ \\t]*)?(\\S", "(\\S"),
    ("a bare no change", check_form_bare, Q, 'if said["why"] == "no_answer_line" and BARE.search(raw):', "if False:"),
    ("the control swaps the reason", check_control, U, "dict(x, reasons=given, unsaid=False)", "dict(x, unsaid=False)"),
    ("the control is reported apart", check_control_rows, U, 'share([int(v == "yes") for v in m.values()])', "0"),
    ("a kappa that is none is not measured", check_measured, U, "k is not None and k >= ENOUGH", "True"),
    ("a reply with no reason is not asked of it", check_jury_no_reason, U, "if q not in OF_REASONS or page.says_why(c)", "if True"),
    ("the jury does not know whose it is", check_jury_blind, U, '"REVIEW A\\n" + texts[order[0]]', '"REVIEW A\\n" + order[0] + "\\n" + texts[order[0]]'),
    ("the jury sees the changes", check_jury_shows, U, '"del": "[-%s-]"', '"del": "%s"'),
    ("a verdict is on this very text", check_jury_other_text, U, 'r["user_sha256"] != p["user_sha256"] or ', ""),
    ("no verdict is missing", check_jury_missing, U, "any(set(m) != set(want) for m in out.values())", "False"),
    ("the jury is two at least", check_jury_missing, U, "len(jurors) < 2 or ", ""),
    ("yes only when all say yes", check_jury_all, U, "int(all(v ==", "int(any(v =="),
    ("each juror read alone beside the jury", check_jury_each, U,
     'out["%s, %s alone" % (q, j)] = oqs.paired(*({i: r["juror_rows"][j][i][q]', 'out["%s, %s alone" % (q, j)] = oqs.paired(*({i: r["rows"][i][q]'),
    ("an unreadable reply is no", check_jury_rows, U, 'if c["unreadable"]:\n            return 0', 'if c["unreadable"]:\n            return 1'),
    ("nothing changed is read from the key", check_jury_rows, U, "int(keys[i] == [])", "1"),
    ("no answer is no yes", check_jury_none, U, 'r["text"] if r["text"] in p["answers"] else None', '"yes"'),
    ("kappa takes chance out", check_kappa, U, "chance = a * b + (1 - a) * (1 - b)", "chance = 0"),
    ("the jury beside the operator", check_jury_operator, U, 'sum(x == y for x, y in pairs), "kappa"', 'len(pairs), "kappa"'),
    ("the better run, document by document", check_pairs, U, 'out[i] = "after" if a[i]["unreadable"] else "before"', 'out[i] = "tie"'),
    ("a pair is asked in both orders", check_pairs_place, U, '(("before", "after"), ("after", "before"))', '(("before", "after"), ("before", "after"))'),
    ("a preference is every juror's", check_pairs_agree, U, 'if len(each) == 1 else "tie"', 'if True else "tie"'),
    ("a juror that does not answer", check_verdict, K, "if not first + second >= 0.5 or first == second:", "if first == second:"),
    ("the likelier answer", check_verdict, K, "answers[0] if first > second else answers[1]", "answers[0]"),
    ("the first word only", check_first_word, K, "for t in ids if len(t) == 1", "for t in ids"),
    ("the pod fetches the jurors alone", check_jury_pin, PJ, "if n.startswith('wheels/')", ""),
    ("the jury's launch", check_jury_job, RJ, "'asked_by': len(jurors)", "'asked_by': 1"),
    ("the jury's pod gets what it imports", check_jury_code, RJ, ", *t0.CODE)", ")"),
    ("no juror of a barred family", check_jury_family, K, "for alias in (f, *v['aliases'])", "for alias in (f,)"),
    ("no juror named for a barred family", check_jury_family, K, "barred_by(cfg, m['family'], m['model_id'], m['base_model'])", "barred_by(cfg, m['family'])"),
    ("no juror on a barred base model", check_jury_family, K, "m['model_id'], m['base_model'])", "m['model_id'])"),
    ("a juror declares its family and base model", check_jury_family_declared, K, "if not m.get('family') or not m.get('base_model') or ", "if "),
    ("the writer's own config sets the bar", check_jury_writer_barred, K,
     "        if not barred_by(cfg, *names):\n            raise SystemExit('the %s", "        if False:\n            raise SystemExit('the %s"),
    ("the old two-judge config seats no jury", check_jury_old_config, K, " or barred_by(cfg, m['family'], m['model_id'], m['base_model'])", ""),
    ("the old jury's verdicts still score, apart", check_jury_old_verdicts, U, ' or before["jurors"] != after["jurors"]', ""),
    ("the new juror loads, pinned", check_jury_new_entry, K, "    return cfg['jurors']\n\n\ndef jurors", "    return cfg['jurors'][:1]\n\n\ndef jurors"),
    ("a juror's prompt tail", check_jury_tail, K, "add_generation_prompt=True) + tail", "add_generation_prompt=True)"),
    ("a verdict names its whole rendered prompt", check_jury_rendered, K,
     "rendered_sha256=hashlib.sha256(rendered.encode('utf-8')).hexdigest())", "rendered_sha256=p['user_sha256'])"),
    ("the training reasons' writer is barred", check_jury_reason_barred, K, "[r['model_id'], r.get('base_model'), r.get('family')]", "['qwen']"),
    ("the pod reads the writers' configs", check_jury_pod_bar, RJ, "'config/final_models.json',\n        'config/output_quality_ogl.json', ", ""),
    ("the page shows what was said", check_page_loose, P, ' + output.get("loose", [])', ""),
    ("all forty, the five first, then a test and a training one in turn", check_page_order, P, "order += rest[n:n + 1] + training[n:n + 1]", "order += rest[n:n + 1]"),
    ("the five he did first come first", check_page_order, P, 'first = sorted((d for d in test if d["id"] in FIRST), key=lambda d: FIRST.index(d["id"]))', "first = []"),
    ("a document is on one side or none", check_page_side, P, 'if doc.get("split") not in SIDES:\n        raise ValueError("document %s: on no side" % doc["id"])', "if False:\n        pass"),
    ("the page asks nothing of the network, and no reply breaks it", check_page_safe, P, '.replace("<", "\\\\u003c")', ""),
    ("the page is blind", check_page_blind, P, "text=text, batch=BATCH, set=set_id(value)", 'text=text, batch=BATCH, model="qwen", set=set_id(value)'),
    ("what the text really changed is shown", check_page_segments, P, 'return marked(output["before"], output["proposed"])', 'return [["keep", output["before"]]]'),
    ("a change in its whole sentence", check_page_sentence, P, 'a, b = covering(spans, x["start"], x["end"])', 'a, b = x["start"], x["end"]'),
    ("the document in sentences", check_sentences, P, "if m.group(1).isupper() or m.group(1).isdigit():", "if True:"),
    ("an edit it did not name is listed", check_page_unsaid, P, '"placed": True, "unsaid": True', '"placed": True, "unsaid": False'),
    ("an edit beside a listed change is that change", check_page_fold, P, '            c.update(start=a, end=b, old=before[a:b], new=new)', "            pass"),
    ("an unreadable reply has no change screen", check_page_unreadable, P, '"unchanged": False, "unreadable": True}', '"unchanged": False, "unreadable": False}'),
    ("the page says whose output it is", check_page_says_writer, P, 'text = text or json.loads(TEXT.read_text(encoding="utf-8"))', "text = {'title': 'x'}"),
    ("only the words that differ", check_short, P, "at = d[\"end\"]\n    if", "at = None\n    if"),
    ("his answers stay on their side", check_page_sides, P, 'if any(items.get(i, {}).get("side") != "test" for i in test) or any(items.get(i, {}).get("side") != "training" for i in training):', "if False:"),
    ("his answers are from this page", check_page_other_set, P, 'if answers.get("set") != set_id(value):', "if False:"),
    ("an answer the page does not give", check_page_other_set, P, 'if v.get("verdict") not in (None, *VERDICTS)', "if False"),
    ("his fix is put into the form", check_pair_built, P, "if old.strip() and oq.place_of(text, old) == core:", "if True:"),
    ("a change he called right is taken", check_pair_built, P, '            steps.append(("point", ch["at"][0], ch["at"][1], ch["new"], said))', "            pass"),
    ("nothing to change is no change", check_pair_none, P, '    if alike_same(after, text):\n        return "ANSWER: no change", [], None\n', ""),
    ("a test document is never a pair", check_pair_test_never, P, "for i, a in sorted(training.items()):", "for i, a in sorted({**training, **test}.items()):"),
    ("an unfinished answer is no pair", check_pair_unfinished, P, 'if finished and (v.get("verdict") not in VERDICTS or (ch["reason"] and v.get("reason") not in REASONS)):', "if False:"),
    ("a reason from the kind of error", check_pair_reason, P, "said or kinds", "said"),
    ("a fix with no reason is named", check_pair_reason, P, "            lacking.append(old)", "            pass"),
    ("the first wording is the target", check_pair_also, P, "steps.append((\"whole\", a, b, his[0],", "steps.append((\"whole\", a, b, his[-1],"),
    ("words taken out are a change", check_pair_delete, P, '        s, e = min(s, d["start"]), max(e, d["end"])', "        pass"),
    ("a fix over a change he called right is one answer", check_pair_layered, P, "out = [x for x in out if x not in inside]", "pass"),
    ("a test sentence counts only as it finally reads", check_key_final, P, "final = wording(text, out, *span)", 'final = x["new"]'),
    ("a sentence keeping the planted words is never right", check_key_keeps, S, 'if keeps_fault(by_id[i]["text"], f, a["span"], a["text"]):', "if False:"),
    ("changes in the document's order", check_page_order_changes, P, '    changes.sort(key=lambda x: (not x["placed"], x["at"][0], x["at"][1]))', "    pass"),
    ("a tapped sentence opens with his answers", check_prefill, P, "steps(c,got(c.id),c.changes.length)", "[]"),
    ("a second change opens with the first", check_prefill, P, "const st=steps(c,got(c.id),i);", "const st=[];"),
    ("a sentence taken away is no answer", check_pair_also, P, "his = texts(f) if f else []         #", "his = texts(f)         #"),
    ("the old page's fixes are converted", check_convert, P, "start, end = oq.place_of(plain(text), plain(wrong.rstrip(ENDS)))", "pass"),
    ("the old page's fixes take no model change", check_convert, P, 'enumerate([] if answer.get("from_v1") else it["changes"])', 'enumerate(it["changes"])'),
    ("a screen is done when its reason is rated", check_done, P, "&&(!ch.reason||REASONS.includes(v.reason))", ""),
    ("a better wording has words", check_done, P, '&&(v.verdict!=="better"||!!(v.text||"").trim())', ""),
    ("a tapped sentence is changed", check_done, P, "written(v,x.c.sentences[n])", "true"),
    ("one screen per change", check_screens, P, "c.changes.forEach((x,i)=>r.push({c:c,n:n,i:i}));", ""),
    ("a tap before the store answers wipes nothing", check_web_merge, P, "if(old)A=merge(old,A);", ""),
    ("an answer this device gave stands until the store takes it", check_web_newer, P, 'pending.has(id+"|"+k)||', ""),
    ("every other answer is the store's, whole", check_web_newer, P, "ax===undefined?bx:ax", "bx===undefined?ax:bx"),
    ("a taken answer is no longer this device's", check_web_newer, P, "for(const [k,v] of sent)if(pending.get(k)===v)pending.delete(k);", ""),
    ("a sentence taken away stays away", check_web_emptied, P, "pending.set(id+\"|\"+k,", "(()=>0)(id+\"|\"+k,"),
    ("two devices keep each other's answers", check_web_two, P, "const v=take(p+n,(x[f]||{})[n],(y[f]||{})[n]);if(v!==undefined)r[f][n]=v", "r[f][n]=(y[f]||{})[n]"),
    ("a sentence in a wider change opens with all of it", check_wide_sentence, P, "while(out&&grew)", "while(false)"),
    ("Python takes the wider span", check_wide_sentence, P, "        return tuple(span)\n", "        pass\n"),
    ("every write reads the store first", check_web_hidden, P, "const g=read(await fresh(ref));if(ours(g))A=merge(had(g),A);", ""),
    ("a refused write is not tried again", check_web_refused, P, 'remote=refused(e)?"refused":"bad"', 'remote="bad"'),
    ("another page's answers are not written over", check_web_other, P, 'at=db.doc("tier0/answers-"+D.set);', ""),
    ("an older page's answers are taken", check_web_other, P, "||D.also.includes(g.set)", ""),
    ("a store with no answers is taken", check_web_other, P, "&&!none(g)", ""),
    ("one write at a time", check_web_one, P, "if(busy||!dirty||!ref||", "if(!dirty||!ref||"),
    ("a write that fails is tried again", check_web_retry, P, 'if(dirty)later(remote==="bad"?5000:1500)', ""),
    ("a cached copy is not read", check_web_cached, P, 'if(s.metadata&&s.metadata.fromCache)throw Error("cached");', ""),
    ("with no store the browser keeps them", check_web_none, P, "onsave=()=>{};tell();", ""),
    ("going away saves at once", check_web_hidden, P, 'if(document.visibilityState==="hidden")push()', ""),
    ("the page opens in ten seconds at most", check_web_opens, P, "setTimeout(open,10000);", ""),
    ("the browser keeps the answers in their own form", check_web_local, P, "localStorage.setItem(KEY,out())", "localStorage.setItem(KEY,JSON.stringify(A))"),
    ("the web page is a body alone", check_web_page, P, 'text.index("<title>"):', "0:"),
    ("a sentence he wrote counts", check_key_merge, S, 'if any(oq.flat(s) in flat for s in fault.get("accept_sentences", [])):', "if False:"),
    ("a harmless change is put back", check_key_merge, S, 'flat = flat.replace(oq.flat(t["after"]), oq.flat(t["before"]))', "pass"),
    ("the frozen key is not written", check_key_merge, S, "out = {i: [dict(f) for f in fs] for i, fs in keys.items()}", "out = keys"),
    ("harmless on a planted fault is a dispute", check_key_dispute, S, 'if any(a0 < f["end"] and f["start"] < a1 for f in faults', "if any(False for f in faults"),
    ("case and punctuation aside, never for a fault in them", check_lenient, S, "if lenient and not marks_only(fault):", "if lenient:"),
    ("the key is named in the report", check_report_key, S, '"key": "+".join(', '"key": "frozen" or "+".join('),
    ("a CHANGE line with no new words is named", check_no_new_words, Q, 'return None, af.NO_NEW_WORDS if empty else said["why"]', 'return None, said["why"]'),
    ("a CHANGE line with no new words is counted", check_no_new_words, Q, '        out["unread"] = {af.NO_NEW_WORDS: len(empty)}\n', "        pass\n"),
    ("the Markdown reading is off unless the file says on", check_markdown_switch, Q, 'if value not in ("off", "on"):', "if False:"),
    ("a quote's line mark is not looked for", check_markdown_mark, Q, "        words = af.without_mark(words).strip()\n", "        pass\n"),
    ("a mark the new words repeat is no part of them", check_markdown_mark, Q, "            new = af.without_mark(new.strip())\n", "            pass\n"),
    ("the Markdown reading is the switch's alone", check_markdown_mark, Q, "    if start < 0 and markdown:", "    if start < 0:"),
    ("a mark may stand between quoted words", check_markdown_gap, Q, 'rule = (MARKED_GAP if markdown else r"\\s+").join(', 'rule = r"\\s+".join('),
    ("a quote across a line break is read on", check_markdown_run_on, Q, "change = change_of(m.group(1)) or (change_of(run_on(prose, m)) if markdown else None)", "change = change_of(m.group(1))"),
    ("the page's structure gives the marks", check_md_page, M, 'return indent + ("%d. " % kind[1] if kind[0] == "ol" else "- ")', 'return indent + "- "'),
    ("a list's own start is kept", check_md_page, M, 'int(start) - 1 if start.isdigit() else 0', "0"),
    ("a paragraph in a list item is the item", check_md_page, M, "kind = self.kind if inside else (tag,)", "kind = (tag,)"),
    ("a near paragraph takes its block's mark", check_md_near, M, "same = near if len(near) == 1 else []", "same = []"),
    ("a held-out document is refused", check_md_held_out, M, 'ogl.need(d["id"] not in held, "a held-out document: %s" % d["id"])', "pass"),
    ("a fault not once in the Markdown text refuses", check_md_key, M, '        if any(text.count(x["find"]) != 1 for x in each):\n            return None\n', ""),
    ("both forms are asked", check_md_prompts, M, "        for f in FORMS:\n", "        for f in FORMS[:1]:\n"),
    ("the Markdown form is scored under the Markdown reading too", check_md_score, M, '("markdown, Markdown-aware reading", "markdown", True)', '("markdown, Markdown-aware reading", "markdown", False)'),
    ("only a reply with nothing labelled or quoted is gibberish", check_salvage, Q, "kind = PARSER_FAILURE if changes or flagged or labelled else GIBBERISH", "kind = GIBBERISH"),
    ("a quoted place is kept with its reason", check_salvage, Q, '            flagged.append({"words": words, "start": start, "end": end, "reason": reason})\n', "            pass\n"),
    ("an unreadable row carries its salvage", check_salvage_row, S, "unchanged=False, salvage=rescued), None", "unchanged=False), None"),
]


def command_lines():
    """The command lines run and refuse to write over a file."""
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        (t / "o.json").write_text(json.dumps(out([ONE], proposed=DOC.replace("400", "600"))), encoding="utf-8")
        argv = [sys.executable, "-B", "-X", "utf8", str(HERE / "output_quality.py"), "json", "--output", str(t / "o.json"), "--out", str(t / "r.json")]
        a, b = (subprocess.run(argv, capture_output=True).returncode for _ in range(2))
        marked(t)
        (t / "before.txt").write_text(ORIGINAL, encoding="utf-8")
        c = subprocess.run([*argv[:5], "docx", "--marked", str(t / "m.docx"), "--original", str(t / "before.txt"), "--out", str(t / "d.json")],
                           capture_output=True).returncode
        m = fresh(S)
        (t / "replies.jsonl").write_text("".join(json.dumps({"id": i, "text": x}) + "\n" for i, x in replies_of(m).items()), encoding="utf-8")
        tool = [sys.executable, "-B", "-X", "utf8", str(HERE / "output_quality_set.py")]
        d = subprocess.run([*tool, "score", "--replies", str(t / "replies.jsonl"), "--out", str(t / "s.json")], capture_output=True).returncode
        e = subprocess.run([*tool, "compare", "--before", str(t / "s.json"), "--after", str(t / "s.json"), "--out", str(t / "c.json")],
                           capture_output=True).returncode
        f = subprocess.run([sys.executable, "-B", "-X", "utf8", str(HERE / "output_quality_page.py"), "--replies", str(t / "replies.jsonl"),
                            "--out", str(t / "p.html")], capture_output=True).returncode
        return (a, b, c, d, e, f) == (0, 2, 0, 0, 0, 0)


def main():
    results = [("the set: 20 and 20, its key fits", check_set(fresh(S))), ("the command lines", command_lines())]
    for name, check, module, old, new in CHECKS:
        try:
            results.append((name, bool(check(fresh(module)))))
        except Exception as exc:  # noqa: BLE001
            results.append(("%s (%s: %s)" % (name, type(exc).__name__, exc), False))
        try:
            got = bool(check(fresh(module, old, new)))
        except Exception as exc:  # noqa: BLE001 - with its rule out a check may crash; that is no pass
            got = False
            print("with '%s' taken out: %s" % (name, type(exc).__name__))
        results.append((name + ": fails with the rule taken out", not got))
    for name, ok in results:
        if not ok:
            print("FAIL " + name)
    bad = sum(not ok for _n, ok in results)
    print("%d of %d checks pass" % (len(results) - bad, len(results)))
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
