#!/usr/bin/env python3
"""Executed proofs of the planted-fault training pairs (output_quality_ogl.py) and their reason job (rp_reason.py,
pod_reason.py, reason_ask.py): invented pages and replies, no network, no RunPod call, no model.

    py -3.12 -X utf8 tools/output_quality_ogl_checks.py

Every check passes as built and fails with its one rule taken out of the source. The invented pages below are fixtures
of these checks alone and never data.
"""
from __future__ import annotations

import copy
import io
import json
import random
import re
import sys
import tempfile
import types
import urllib.error
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE / "runpod_jobs")]
from output_quality_checks import fresh  # noqa: E402
import output_quality_ogl as ogl  # noqa: E402
import output_quality_set as oqs  # noqa: E402
import output_quality_train as built  # noqa: E402

ROOT = HERE.parent
CFG = ogl.config()
NAME = "Open Government License v3.0"      # either spelling is the license's name; the pattern takes both
BATCH_FILE = ROOT / "benchmark" / "baselines" / "output_quality" / "ogl_batch_1.json"

SUBJECTS = ["The office", "Each applicant", "The service", "A tenant", "The team", "Every school", "The council", "A business"]
VERBS = ["must not send", "does not need", "is responsible for", "will check", "can ask for", "should keep", "has to show", "may apply for"]
THINGS = ["the completed application form", "a copy of the latest statement", "the records of every payment",
          "the evidence of identity before approval", "a written decision within twenty days", "the permit for the premises",
          "the original receipts and letters", "an update before the deadline"]


def page(n, url=None):
    """An invented page of whole paragraphs, its sentences made from the lists above by the page's own number."""
    rng = random.Random(n)
    paras = []
    for _ in range(4):
        said = []
        for _ in range(3):
            n1, n2, n3 = ("".join(rng.choice("bcdfghklmnprstvw") + rng.choice("aeiou") for _ in range(4)) for _ in range(3))
            said.append("%s in %s %s %s %s by %s." % (rng.choice(SUBJECTS), n1, rng.choice(VERBS), n2, rng.choice(THINGS), n3))
        paras.append(" ".join(said))
    return {"url": url or "https://www.gov.uk/guidance/invented-%d" % n, "license": CFG["license_attribution"].replace("{name}", NAME), "license_stated": "x",
            "fetched": "2026-12-12", "content_type": "detailed_guide", "kind": "procedure", "title": "t",
            "blocks": ["Invented page %d" % n, *paras]}


def sources(n=40, start=0):
    return {"schema": ogl.SOURCES_SCHEMA, "decision": "D-1463", "fetched": "2026-12-12",
            "pages": [page(i) for i in range(start, start + n)], "skipped": 0}


def held(n=3):
    """Invented documents in the set's form, from invented pages 1000 on."""
    return [{"id": "t%02d" % i, "text": ogl.document_of(page(1000 + i)["blocks"], CFG), "source": {"url": page(1000 + i)["url"]}}
            for i in range(n)]


HELD = held()


def stops(act, why):
    try:
        act()
    except (SystemExit, Exception) as exc:  # noqa: BLE001 - the laptop tools refuse with their own Refused classes
        return why in str(exc)
    return False


def batch(m=ogl, n=40, more=(), held_docs=None):
    s = sources(n)
    s["pages"] += list(more)
    return m.plant(s, CFG, HELD if held_docs is None else held_docs)


# ---- fetch ------------------------------------------------------------------------------------------------------

class Answer(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def client(m, folder, answers, waits=None):
    """A client whose requests are answered from `answers` ({url: text or an HTTP code}) and never leave the laptop."""
    asked = []

    def opener(req):
        asked.append(req.full_url)
        got = answers[req.full_url]
        if isinstance(got, int):
            raise urllib.error.HTTPError(req.full_url, got, "x", {}, None)
        return Answer(got.encode("utf-8"))
    tick = iter(range(10 ** 6))
    c = m.Client(CFG, folder, opener=opener, sleep=(waits.append if waits is not None else lambda s: None),
                 clock=lambda: float(next(tick)) * 0.1)
    return c, asked


def check_host(m):
    with tempfile.TemporaryDirectory() as t:
        c, asked = client(m, t, {})
        return all(stops(lambda u=u: c.get(u), "not a declared host") for u in (
            "https://publications.parliament.uk/x", "https://www.ed.gov/x", "http://www.gov.uk/x", "https://example.org/x")) \
            and asked == []


def check_blocked(m):
    """A refusal of the site stops the fetch at once; it is not retried."""
    with tempfile.TemporaryDirectory() as t:
        c, asked = client(m, t, {"https://www.gov.uk/a": 429, "https://www.gov.uk/b": 403})
        return stops(lambda: c.get("https://www.gov.uk/a"), "refused the fetch (429)") \
            and stops(lambda: c.get("https://www.gov.uk/b"), "refused the fetch (403)") and len(asked) == 2


def check_polite(m):
    """One request a second: the client waits out the rest of the second before the next, and asks nothing twice."""
    with tempfile.TemporaryDirectory() as t:
        waits = []
        c, asked = client(m, t, {"https://www.gov.uk/a": "1", "https://www.gov.uk/b": "2"}, waits)
        got = [c.get("https://www.gov.uk/a"), c.get("https://www.gov.uk/b"), c.get("https://www.gov.uk/a")]
        return got == ["1", "2", "1"] and len(asked) == 2 and waits and min(waits) >= 0.85


def content(body, **more):
    return json.dumps(dict({"title": "t", "locale": "en", "details": {"body": body}}, **more))


def check_license(m):
    """A page is kept only when its public page states the license; its URL, statement and day are recorded."""
    body = "".join("<p>%s</p>" % b for b in page(5)["blocks"])
    stated = "<footer>All content is available under the <a>%s</a>, except where otherwise stated</footer>" % NAME
    with tempfile.TemporaryDirectory() as t:
        c, _ = client(m, t, {"https://www.gov.uk/api/content/guidance/a": content(body), "https://www.gov.uk/guidance/a": stated,
                             "https://www.gov.uk/api/content/guidance/b": content(body), "https://www.gov.uk/guidance/b": "<footer>none</footer>"})
        kept = m.page_of(c, CFG, "detailed_guide", "/guidance/a", "2026-12-12")
        dropped = m.page_of(c, CFG, "detailed_guide", "/guidance/b", "2026-12-12")
    return dropped is None and kept["url"] == "https://www.gov.uk/guidance/a" and kept["fetched"] == "2026-12-12" \
        and NAME in kept["license_stated"] and NAME in kept["license"] and kept["blocks"][0] == "Invented page 5"


def check_tables_out(m):
    blocks = m.blocks_of("<h2>Head</h2><p>One <a href='x'>link</a> here.</p><table><tr><td><p>cell</p></td></tr></table><ul><li>Item</li></ul>")
    return blocks == ["Head", "One link here.", "Item"]


# ---- plant ------------------------------------------------------------------------------------------------------

def check_set_page(m):
    """A page of the set is refused, by its URL."""
    v = batch(m, 10, more=[page(2000, url=HELD[0]["source"]["url"])])
    return v["refused"].get("a page of the set") == 1 and len(v["documents"]) <= 10


def check_set_near(m):
    """A near copy of a document of the set: one run of eight of its words, under another URL, is refused."""
    near = page(1001, url="https://www.gov.uk/guidance/elsewhere")
    return batch(m, 10, more=[near])["refused"].get("a run of 8 words of a document of the set") == 1


def check_set_sentence(m):
    """A page sharing one sentence with a document of the set is refused, though no run of eight words is shared
    elsewhere."""
    one = page(3000)
    said = "Every form must be signed."          # five words: no run of eight to share
    one["blocks"][1] = said + " " + one["blocks"][1]
    v = batch(m, 0, more=[one], held_docs=[dict(HELD[1], text=said)])
    return v["refused"].get("a sentence of a document of the set") == 1 and not v["documents"]


def check_batch_twice(m):
    """The same text twice in the batch: the second is refused."""
    v = batch(m, 10, more=[page(3, url="https://www.gov.uk/guidance/copy")])
    return v["refused"].get("a run of 12 words of a document already in the batch") == 1


def check_reads_back(m):
    """Every planted fault's CHANGE line, read by the writer's own reader, gives back the page's text word for word; a
    batch whose fix does not is refused."""
    v = batch()
    planted = [d for d in v["documents"] if d["fault"]]
    bad = copy.deepcopy(v)
    f = next(d for d in bad["documents"] if d["fault"])["fault"]
    f["new"] = f["new"] + " too"
    bad["sha256"] = ogl.sha(json.dumps({k: x for k, x in bad.items() if k != "sha256"}, sort_keys=True, ensure_ascii=False))
    return planted and all(ogl.reads_back(d["shown"], d["text"], ogl.target_of(d["fault"]["old"], d["fault"]["new"])) for d in planted) \
        and stops(lambda: m.check_batch(bad, HELD), "does not give back the page's text")


def check_clean_share(m):
    v = batch(m, 40)
    clean = sum(d["fault"] is None for d in v["documents"])
    return clean == round(len(v["documents"]) * CFG["clean_share"]) and all(d["shown"] == d["text"] for d in v["documents"] if d["fault"] is None)


def check_kinds(m):
    """Faults of more than one kind, each of the declared kinds, never the same sentence of a document of the set."""
    v = batch(m, 40)
    kinds = {d["fault"]["kind"] for d in v["documents"] if d["fault"]}
    return len(kinds) >= 3 and kinds <= set(CFG["faults"]) and not set(CFG["faults"]) & {"missing_not", "not_too_many", "opposite"}


def check_agreement_pronoun(m):
    """Agreement is planted only after a pronoun that decides the verb, and only where the two agree now; never after a
    noun, where British English takes either verb."""
    text = "They has gone. It is open. The team are here. These were sent."
    got = sorted(text[s:e] + "->" + new for s, e, new in m.sites(text, "agreement", CFG))
    return got == ["is->are", "were->was"]


def check_batch_held(m):
    """check_batch holds a batch apart from the set again: a document whose text is one of the set's is refused."""
    v = batch(m, 5)
    held_now = [dict(HELD[0], text=v["documents"][0]["text"])]
    return stops(lambda: m.check_batch(v, held_now), "the text of a document of the set")


# ---- the kinds of D-1493 ----------------------------------------------------------------------------------------
# Invented sentences, fixtures of these checks alone: for each kind one that holds a place and one that must not.

def switched_on(more):
    """The more kinds with every one planted, to prove each planter's own rule while a kind is off as shipped."""
    return dict(more, kinds={k: dict(v, plant=True) for k, v in more["kinds"].items()})


MORE_CFG = dict(CFG, more=switched_on(ogl.more_kinds()), fault_kinds=list(CFG["faults"]) + list(ogl.more_kinds()["kinds"]))
SHIPPED_CFG = dict(MORE_CFG, more=ogl.more_kinds())
FIX = {
    "direction": ("Visits increased from 1,200 to 1,500 last year.", "Visits increased from 1,500 to 1,200 last year.",
                  ("increased", "decreased")),
    "negation": ("You must not send the form by post.", "You must send no form by post.", ("not", "no")),
    "weekday": ("The office opens on Monday 2 March 2026 at nine.", "The office opens on Tuesday 2 March 2026 at nine.",
                None),
    "chronology": ("The scheme ran from 1 April 2024 to 31 March 2025 in full.",
                   "The scheme ran from 1 April 2025 to 31 March 2024 in full.", ("2025", "2023")),
    "arithmetic": ("Of the forms, 45 out of 90 (50%) were late.", "Of the forms, 45 out of 90 (40%) were late.",
                   ("50", "60")),
    "cross_reference": ("You must reply within 28 days of the letter. If unsure, reply within 28 days of the letter.",
                        "You must reply within 28 days of the letter. You must reply within 28 days to the office.", ("28", "56")),
    "modal": ("Each applicant must send the form today. If unsure, each applicant must send the form today.",
              "Each applicant must send the form today. If unsure, every applicant must send the form today.", ("must", "may")),
    "markdown": ("## Who can apply\n\n1. Fill in the form.\n\n2. Send it to us.", "Who can apply. Fill in the form - then send it.",
                 None),
}


def kind_sites(m, kind):
    """(the places in the sentence that holds one, the places in the one that must hold none)."""
    yes, no, _w = FIX[kind]
    return m.sites(yes, kind, MORE_CFG), m.sites(no, kind, MORE_CFG)


def check_kind(kind):
    def check(m):
        found, none = kind_sites(m, kind)
        yes, _no, want = FIX[kind]
        got = [(yes[s:e], new) for s, e, new in found]
        return bool(found) and not none and (want is None or want in got)
    check.__name__ = "check_kind_" + kind
    return check


def check_direction_years(m):
    """From one year to another is a span of time: a word of change before it is never planted."""
    text = "Sales increased by 5 million from 2019 to 2020, and costs rose from 300 to 400."
    return [(text[s:e], new) for s, e, new in m.sites(text, "direction", MORE_CFG)] == [("rose", "fell")]


def check_weekday_calendar(m):
    """The planted weekday is another day than the date's own, and the date's own was there before."""
    yes = FIX["weekday"][0]
    return all(yes[s:e] == "Monday" and new != "Monday" and new in m.more_kinds()["dates"]["weekdays"]
               for s, e, new in m.sites(yes, "weekday", MORE_CFG))


def check_markdown_lists(m):
    """A heading's space, a bullet's space and a numbered item's number: each planted place reads as Markdown that is
    broken, and nothing is planted in a document with no Markdown marks."""
    text = "## Who can apply\n\n- you live here\n\n1. Fill in the form.\n\n2. Send it to us."
    got = sorted((text[s:e], new) for s, e, new in m.sites(text, "markdown", MORE_CFG))
    return got == [("## Who", "##Who"), ("- you", "-you"), ("2. Send", "1. Send")]


def check_more_read_back(m):
    """Every kind plants on its sentence a fault whose CHANGE line gives back the sentence word for word, with the
    kind's declared name."""
    out = []
    for kind, (yes, _no, _w) in FIX.items():
        f = m.plant_one(yes, kind, MORE_CFG, random.Random(1))
        out.append(f is not None and f["kind"] == kind and f["what"] == MORE_CFG["more"]["kinds"][kind]["what"]
                   and ogl.reads_back(f["faulty"], yes, ogl.target_of(f["old"], f["new"])))
    return all(out)


def check_more_words_in_config(m):
    """No word a planter looks for stands in the code: each is the config's (checks 174 and 22)."""
    more = ogl.more_kinds()
    declared = [w for p in more["direction_pairs"] for w in p] + more["negation"]["auxiliaries"] + more["negation"]["no_before"] \
        + more["dates"]["weekdays"] + more["dates"]["months"] + more["arithmetic"]["out_of"] + more["arithmetic"]["total_words"] \
        + more["periods"]["units"] + more["periods"]["number_words"] + [w for p in more["modal"]["swaps"] for w in p] + more["from_to"]
    funcs = [*m.MORE.values(), m.dates_in, m.one_of, m.figure_of, m.written_like, m.digits_in, m.fault_defs, m.kind_list]
    strings = []

    def walk(code, doc):
        for c in code.co_consts:
            if isinstance(c, str) and c != doc:
                strings.append(c)
            elif isinstance(c, (tuple, frozenset)):
                strings.extend(x for x in c if isinstance(x, str))
            elif hasattr(c, "co_consts"):
                walk(c, None)
    for f in funcs:
        walk(f.__code__, f.__doc__)
    keys = set()

    def names(v):
        if isinstance(v, dict):
            keys.update(v)
            for x in v.values():
                names(x)
    names(more)
    said = " ".join(x for x in strings if x not in keys) + " " + " ".join(str(v) for v in (m.SP, m.EDGE_L, m.EDGE_R))
    return len(funcs) > 10 and not [w for w in declared if re.search(r"(?<![\w])%s(?![\w])" % re.escape(w), said)]


def check_default_five(m):
    """With the more kinds loaded but not named, the plant keeps output_quality_ogl.json's five kinds."""
    cfg = dict(CFG, more=ogl.more_kinds())
    return m.kind_list(cfg) == list(CFG["faults"]) and m.kind_list(MORE_CFG) == MORE_CFG["fault_kinds"] \
        and stops(lambda: m.kind_list(dict(cfg, fault_kinds=["no_such_kind"])), "an undeclared fault kind")


def check_off_kinds(m):
    """A kind declared "plant": false (modal and cross_reference as shipped) has no place and is never planted, though
    its sentence holds one when it is on; the other kinds still are."""
    off = [k for k, v in ogl.more_kinds()["kinds"].items() if v.get("plant") is False]
    s = {"schema": ogl.SOURCES_SCHEMA, "pages": [rich_page(i) for i in range(40)]}
    v = m.plant(s, dict(SHIPPED_CFG, balance=True), HELD)
    kinds = {d["fault"]["kind"] for d in v["documents"] if d["fault"]}
    return set(off) == {"modal", "cross_reference"} and not kinds & set(off) and len(kinds) >= 5 \
        and all(not m.sites(FIX[k][0], k, SHIPPED_CFG) and m.sites(FIX[k][0], k, MORE_CFG) for k in off) \
        and not set(off) & set(m.kind_list(SHIPPED_CFG))


def rich_page(n):
    """An invented page whose paragraphs hold a place for several of the more kinds."""
    p = page(n)
    w = "".join(chr(97 + int(x)) for x in "%03d" % n)       # a word of this page alone, every few words
    p["blocks"] = p["blocks"][:1] + [
        "Visits in %s increased from %d to %d last year. You in %s must not send the form by post." % (w, 100 + n, 200 + n, w),
        "The office in %s opens on Monday 2 March 2026 at %s. The scheme ran in %s from 1 April 2024 to 31 March 2025 "
        "for %s." % (w, w, w, w),
        "Of the forms in %s, %d out of %d (50%%) were late. Reply in %s within 28 days of the letter." % (w, n + 1, 2 * n + 2, w),
        "If you in %s cannot, reply within 28 days of the letter. In %s each applicant must send the form %s, and if "
        "unsure in %s each applicant must send the form %s." % (w, w, w, w, w),
    ] + p["blocks"][1:]
    p["marks"] = [""] * len(p["blocks"])
    return p


def check_balance(m):
    """balance: the kind planted least so far goes first, so no kind runs far ahead; the clean share is kept."""
    s = {"schema": ogl.SOURCES_SCHEMA, "pages": [rich_page(i) for i in range(40)]}
    v = m.plant(s, dict(MORE_CFG, balance=True), HELD)
    got = {}
    for d in v["documents"]:
        if d["fault"]:
            got[d["fault"]["kind"]] = got.get(d["fault"]["kind"], 0) + 1
    clean = sum(d["fault"] is None for d in v["documents"])
    return len(got) >= 6 and max(got.values()) - min(got.values()) <= 2 \
        and clean == round(len(v["documents"]) * CFG["clean_share"])


def check_window_sites(m):
    """window sites: the first run of the page that holds a place of a preferred kind, not the first run."""
    p = page(7)
    p["blocks"] = p["blocks"] + [" ".join(["Visits increased from 120 to 150 last year, as the figures show."] * 5),
                                 " ".join(["Costs rose from 3 to 9 in the same period, as the tables show."] * 5)]
    cfg = dict(MORE_CFG, window="sites", prefer_kinds=["direction"])
    want = lambda t: bool(m.sites(t, "direction", cfg))
    return m.document_of(p["blocks"], cfg, None, want) != m.document_of(p["blocks"], cfg) \
        and m.sites(m.document_of(p["blocks"], cfg, None, want), "direction", cfg)


def check_marks(m):
    """Blocks keep their Markdown marks beside them: headings, bullets, numbers, nested items and a paragraph inside
    an item; the blocks themselves are those of the plain reading."""
    body = ("<h2>Head</h2><p>Para.</p><ul><li>One</li><li><p>Two</p></li></ul><ol><li>First<ul><li>Inner</li></ul></li>"
            "<li>Second</li></ol>")
    blocks, marks = m.blocks_of(body, marks=True)
    return blocks == m.blocks_of(body) == ["Head", "Para.", "One", "Two", "First", "Inner", "Second"] \
        and marks == ["## ", "", "- ", "- ", "1. ", "    - ", "2. "]


def check_markdown_document(m):
    """With markdown on, a document keeps its marks; off, it is the plain blocks as before."""
    p = page(9)
    marks = ["## "] + ["- "] * (len(p["blocks"]) - 1)
    on = m.document_of(p["blocks"], dict(CFG, markdown=True), marks)
    return on.startswith("## ") and "\n\n- " in on and m.document_of(p["blocks"], CFG, marks) == m.document_of(p["blocks"], CFG) \
        and not m.document_of(p["blocks"], CFG, marks).startswith("- ")


def check_form4(m):
    """Form 4 is form 3 with the categories' paragraph before the examples, off as shipped; form 3 is still prompt.json;
    no run of eight words of a document of the set or of the batch stands in form 4."""
    f3, f4 = m.form(3), m.form(4)
    t3, t4 = f3["template"], f4["template"]
    head = t3.split("\n\nExample 1.")[0]
    docs = [d["text"] for d in m.documents() + m.documents("second")]
    docs += [d["shown"] for d in json.loads(BATCH_FILE.read_text(encoding="utf-8"))["documents"]]
    near = ogl.shingles(t4, 8) - ogl.shingles(t3, 8)
    return f3 == m._read("prompt.json") and f4["in_use"] is False and t4.startswith(head) and t4.endswith(t3[len(head):]) \
        and t4.count("{text}") == 1 and len(t4) > len(t3) and not any(near & ogl.shingles(d, 8) for d in docs) \
        and stops(lambda: m.form(5), "form 5 is off") and stops(lambda: m.form(6), "no reply form")


# ---- the reasons ------------------------------------------------------------------------------------------------

def replies_for(v, say):
    out = []
    for d in v["documents"]:
        if d["fault"]:
            user = ogl.prompt_of(CFG, d)
            out.append({"id": d["id"], "text": say(d), "ok": True, "user_sha256": ogl.sha(user)})
    return out


def good(d):
    return 'The words "%s" should read "%s" to agree with the rest of the sentence.' % (d["fault"]["old"], d["fault"]["new"])


def assemble(m, v, say=good, cfg=CFG):
    kept = m.check_batch
    m.check_batch = lambda value, held=None: kept(value, HELD)
    try:
        return m.assemble(v, replies_for(v, say), cfg)
    finally:
        m.check_batch = kept


def check_rows(m):
    """The rows are in the second source's form, pass its reader and the held-out rule, and every planted one carries
    the open model's reason; the clean ones say nothing needs changing."""
    v = batch()
    rows, prov, dropped = assemble(m, v)
    built.second_rows(rows, CFG["second_source"])
    built.no_held_out(rows)
    by = {p["id"]: p for p in prov["rows"]}
    return not dropped and len(rows) == len(v["documents"]) and all(
        ("\nREASON: " in r["target"]) == (by[r["id"]]["fault"] is not None) for r in rows) \
        and all(by[r["id"]]["reason_written_by"] == CFG["reason"]["model_id"] for r in rows if r["target"] != ogl.NO_CHANGE) \
        and all(p["url"] and p["license"] and p["fetched"] for p in prov["rows"])


def check_quote(m):
    """A reason with one quote that is not in the text is dropped."""
    v = batch()
    rows, _p, dropped = assemble(m, v, say=lambda d: 'The text says "a sentence that is nowhere" here.')
    return dropped.get("a quote that is not in the text") == sum(d["fault"] is not None for d in v["documents"]) \
        and all(r["target"] == ogl.NO_CHANGE for r in rows)


def check_quote_of_change(m):
    """A reason with no quote, or whose quotes are all of other words of the text, is dropped: one quote at least must
    be of the changed words."""
    v = batch()
    n = sum(d["fault"] is not None for d in v["documents"])
    other = lambda d: 'The words "%s" are wrong.' % d["shown"].split("\n\n")[0]
    return all(assemble(m, v, say=say)[2].get("no quote of the changed words") == n for say in (
        lambda d: "It is wrong.", lambda d: "This sentence is wrong and the change makes it right.", other))


def check_clean_code_made(m):
    """A clean document's row is code-made and has no reason; a planted one's is the reason model's."""
    v = batch()
    rows, prov, _d = assemble(m, v)
    by = {p["id"]: p for p in prov["rows"]}
    clean = [r for r in rows if r["target"] == ogl.NO_CHANGE]
    return clean and all(r["written_by"] == "code" and by[r["id"]]["reason_written_by"] is None
                         and by[r["id"]]["row_made_by"] == "code" for r in clean) \
        and all(r["written_by"] == CFG["reason"]["model_id"] for r in rows if r["target"] != ogl.NO_CHANGE)


def check_unsure(m):
    v = batch()
    _r, _p, dropped = assemble(m, v, say=lambda d: "UNSURE")
    return dropped.get("unsure") == sum(d["fault"] is not None for d in v["documents"])


def check_one_sentence(m):
    v = batch()
    _r, _p, dropped = assemble(m, v, say=lambda d: "It is wrong. It should be fixed.")
    return dropped.get("more than one sentence") == sum(d["fault"] is not None for d in v["documents"])


def check_other_prompt(m):
    v = batch()
    replies = replies_for(v, good)
    replies[0]["user_sha256"] = "0"
    kept = m.check_batch
    m.check_batch = lambda value, held=None: kept(value, HELD)
    try:
        return stops(lambda: m.assemble(v, replies, CFG), "a reply to another prompt")
    finally:
        m.check_batch = kept


def check_not_claude(m):
    """A reason model named as Claude or Anthropic is refused before any prompt is made."""
    cfg = copy.deepcopy(CFG)
    cfg["reason"]["model_id"] = "anthropic/claude-x"
    return stops(lambda: m.reason_model(cfg), "a Claude or Anthropic model")


def check_pinned(m):
    """The reason model's files are the pinned ones, each with its SHA-256; an unpinned revision is refused."""
    got = m.reason_model(CFG)
    cfg = copy.deepcopy(CFG)
    cfg["reason"]["revision"] = "0" * 40
    return got["files"] and all(len(f["sha256"]) == 64 and f["bytes"] > 0 for f in got["files"].values()) \
        and stops(lambda: m.reason_model(cfg), "not pinned")


def check_writer_declared(m):
    cfg = copy.deepcopy(CFG)
    cfg["second_source"]["written_by"] = "another/model"
    v = batch(n=5)
    return stops(lambda: assemble(m, v, cfg=cfg), "the declared writer is not the reason model")


# ---- the job ----------------------------------------------------------------------------------------------------

def check_view(m):
    """The pod fetches the packages and the reason model's files, every one by its SHA-256, and no other model."""
    pin = {"assets": {"sha256": "a", "members": {"wheels/x": {}, "hf_cache/hub/models--q/x": {}}}, "models": ["q"]}
    v = m.view(pin)
    names = set(v["assets"]["members"])
    files = v["models"][0]["files"]
    return "wheels/x" in names and not any("models--q" in n for n in names) and len(v["models"]) == 1 \
        and v["models"][0]["model_id"] == CFG["reason"]["model_id"] and len(names) == 1 + 1 + len(files)


def check_decoding(m):
    """The pod asks only prompts made with the decoding the config names now."""
    v = {"schema": "output-quality-reason-prompts-v1", "decoding": dict(CFG["reason"]["decoding"])}
    other = dict(v, decoding=dict(v["decoding"], do_sample=True))
    return m.checked(v) is v and stops(lambda: m.checked(other), "not the reason prompts")


def check_failed_prompt(m):
    """A prompt that fails is one row with its error; the others are still asked."""
    with tempfile.TemporaryDirectory() as t:
        prompts = [{"id": i, "split": "training", "user": i, "user_sha256": ogl.sha(i), "max_new_tokens": 9} for i in ("a", "b")]

        def say(user, most):
            if user == "a":
                raise RuntimeError("out of memory")
            return {"text": "fine.", "output_tokens": 2, "payload": "p"}
        m.ask_all(say, prompts, t, emit=lambda *a, **k: None)
        rows = [json.loads(x) for x in (Path(t) / "replies.jsonl").read_text(encoding="utf-8").splitlines()]
    return [r["ok"] for r in rows] == [False, True] and rows[1]["text"] == "fine."


def dry(m, **kw):
    """The dry run on an invented batch, every RunPod call a failure: (lines, spec, records written)."""
    import rp_ledger
    t0 = m.t0
    kept = t0.api.real_client, m.ogl.check_batch

    def no_call(*a, **k):
        raise AssertionError("RunPod was called")
    t0.api.real_client = no_call
    m.ogl.check_batch = lambda value, held=None: kept[1](value, HELD)
    try:
        with tempfile.TemporaryDirectory() as t:
            ctx = t0.core.Ctx(private=Path(t) / "records", alert=lambda *a, **k: None)
            rp_ledger.open_ledger(ctx, 0)
            had = {p: p.read_bytes() for p in ctx.dir.rglob("*") if p.is_file()}
            out = Path(t) / "dry"
            lines = m.dry_run(batch(n=12), out, ctx=ctx, **kw)
            spec = json.loads((out / "work" / "ogl-reason-dry.json").read_text(encoding="utf-8"))
            now = {p: p.read_bytes() for p in ctx.dir.rglob("*") if p.is_file()}
            same = all(now.get(p) == b for p, b in had.items())
            return lines, spec, [p.relative_to(ctx.dir).as_posix() for p in now if p not in had] if same else ["a record changed"]
    finally:
        t0.api.real_client, m.ogl.check_batch = kept


def check_dry_run(m):
    """Prompts, package, spec and cap made, the form check passed, the ledger never written, RunPod not called, the cap
    inside the job's ceiling."""
    import rp_launch
    lines, spec, records = dry(m)
    text = "\n".join(lines)
    return rp_launch.check_spec(spec) == [] and spec["command"][-1].endswith("pod_reason.py") and len(records) == 1 \
        and records[0].startswith("packages/") and 0 < spec["cost_cap_usd"] <= CFG["job"]["max_cost_usd"] \
        and "cost cap: %.2f USD" % spec["cost_cap_usd"] in text and lines[0].startswith("DRY RUN") and lines[-1].startswith("stopped")


def check_dry_ceiling(m):
    """A worst case over the job's ceiling stops the dry run, as it stops a pick."""
    return stops(lambda: dry(m, minutes=600), "over the 2.00 USD this job may cost")


def check_pick_ceiling(m):
    """A pick at the live price: refused when its worst case is over the ceiling, and no fallback card is added."""
    t0 = m.t0
    kept = t0.api.real_client, t0.model.capped
    t0.api.real_client = lambda ctx: types.SimpleNamespace(stock=lambda: {"NVIDIA RTX A5000": 0.3, "NVIDIA A40": 0.4})
    t0.model.capped = lambda ctx, spec: dict(spec, cost_cap_usd=round(spec["minutes"] / 60 * spec["max_usd_per_gpu_hour"], 2))
    try:
        with tempfile.TemporaryDirectory() as t:
            (Path(t) / "prompts.json").write_text(json.dumps({"prompts": [1, 2]}), encoding="utf-8")
            a = types.SimpleNamespace(work=t, launch_id="L", workload="0" * 64, minutes=90)
            m.picked(None, a)
            spec = json.loads((Path(t) / "L.json").read_text(encoding="utf-8"))
            far = stops(lambda: m.picked(None, types.SimpleNamespace(**dict(vars(a), minutes=9000, launch_id="M"))),
                        "over the 2.00 USD")
            return spec["gpu"] == "NVIDIA RTX A5000" and "fallback" not in spec and far and not (Path(t) / "M.json").exists()
    finally:
        t0.api.real_client, t0.model.capped = kept


def check_code(m):
    return {"tools/runpod_jobs/pod_reason.py", "tools/runpod_jobs/reason_ask.py", "tools/runpod_jobs/tier0_ask.py",
            "config/output_quality_ogl.json", "config/tier0_jury.json"} <= set(m.CODE) and all((ROOT / c).is_file() for c in m.CODE)


# ---- the real batch ---------------------------------------------------------------------------------------------

def check_real_batch(m):
    """The committed batch is whole, apart from every one of the set's 95 documents by page, text and near copy, under
    the declared license, and every fault reads back."""
    v = json.loads(BATCH_FILE.read_text(encoding="utf-8"))
    m.check_batch(v)
    guard = ogl.Guard(CFG)
    near = [d["id"] for d in v["documents"] if guard.why(d["url"], d["text"])]
    docs = v["documents"]
    return not near and all(re.search(CFG["license_pattern"], d["license"]) and d["url"].startswith("https://www.gov.uk/") for d in docs) \
        and {d["fault"]["kind"] for d in docs if d["fault"]} <= set(CFG["faults"]) and 150 <= len(docs) <= 300 and 0.10 <= sum(d["fault"] is None for d in docs) / len(docs) <= 0.20


O, RR, PR, RA = "output_quality_ogl", "rp_reason", "pod_reason", "reason_ask"
CHECKS = [
    ("an undeclared host", check_host, O, "need(self.allowed(url),", "need(True,"),
    ("a refusal of the site stops the fetch", check_blocked, O, "need(exc.code not in (401, 403, 429),", "need(True,"),
    ("one request a second", check_polite, O, 'self.sleep(max(0.0, self.cfg["seconds_between_requests"] - (self.clock() - self.last)))', "pass"),
    ("a page that does not state the license", check_license, O, 'if not named:', "if False:"),
    ("tables are left out", check_tables_out, O, 'SKIP = {"table",', 'SKIP = {"x",'),
    ("a page of the set", check_set_page, O, 'if url.rstrip("/") in self.urls:', "if False:"),
    ("a near copy of a document of the set", check_set_near, O, "if shingles(text, self.n) & self.near:", "if False:"),
    ("a sentence of a document of the set", check_set_sentence, O, "if sentences(text) & self.said:", "if False:"),
    ("a text twice in the batch", check_batch_twice, O, "if shingles(text, RUN) & self.mine:", "if False:"),
    ("every fault reads back to the page", check_reads_back, O, 'need(d["shown"] != d["text"] and reads_back(', 'need(d["shown"] != d["text"] or reads_back('),
    ("about one in seven left clean", check_clean_share, O, 'clean = {d["id"] for d in ranked[:round(len(docs) * cfg["clean_share"])]}', "clean = set()"),
    ("faults of the declared kinds", check_kinds, O, "order = kinds_in_order(cfg, rng)\n", "order = list(cfg[\"faults\"])[:1]\n"),
    ("direction: only where the figures agree with the word", check_kind("direction"), O,
     "if sa == sb and a != b and (word in up) == (b > a):", "if sa == sb and a != b:"),
    ("negation: no only before its declared words", check_kind("negation"), O,
     'SP, one_of(neg["no_before"])), text)', 'SP, r"(\\w+)"), text)'),
    ("direction: never over a span of years", check_direction_years, O,
     "if any(year_like(m.group(g), more) for g in (3, 4)):", "if False:"),
    ("weekday: only where the calendar agrees", check_kind("weekday"), O,
     "if m and days.index(m.group(1)) == when.weekday():", "if m:"),
    ("weekday: another day than the date's own", check_weekday_calendar, O,
     "other = days[(when.weekday() + 1 + start % 6) % 7]", "other = days[when.weekday()]"),
    ("chronology: only a span in the right order", check_kind("chronology"), O,
     "if second and first[1] < second[1]:", "if second:"),
    ("arithmetic: only a share that follows from its count", check_kind("arithmetic"), O,
     "if share and 0 < n <= w and abs(s - 100 * n / w) <= 0.5 * 10 ** -dec + 1e-9:", "if share:"),
    ("cross-reference: only a period stated twice", check_kind("cross_reference"), O,
     'if len(ms) < 2 or n in ("1", names[0]):', 'if n in ("1", names[0]):'),
    ("modal: only a modal stated twice", check_kind("modal"), O,
     "for k, ms in seen.items() if len(ms) >= 2]", "for k, ms in seen.items()]"),
    ("modal: the same subject in both statements", check_kind("modal"), O,
     '(" ".join(m.group(1).split()).casefold(), m.group(2), " ".join(m.group(3).split()).casefold())',
     '("", m.group(2), " ".join(m.group(3).split()).casefold())'),
    ("cross-reference: the same words after the period", check_kind("cross_reference"), O,
     ' m.group(3),\n                         " ".join(m.group(4).split()).casefold())', ' m.group(3),\n                         "")'),
    ("markdown: a numbered item only after the one before it", check_markdown_lists, O,
     "if last.get(at) == n - 1 and n > 1:", "if n > 0:"),
    ("markdown: nothing in a plain document", check_kind("markdown"), O,
     'r"^( *)(%s)( )(\\S+)"', 'r"( *)(%s)( )(\\S+)"'),
    ("every more kind reads back", check_more_read_back, O,
     '"what": fault_defs(cfg)[kind]["what"]', '"what": kind'),
    ("the planters' words are the config's", check_more_words_in_config, O,
     'one_of(neg["auxiliaries"])', 'one_of(["must", "will", "do"])'),
    ("the five kinds unless more are named", check_default_five, O,
     'kinds = list(cfg.get("fault_kinds") or cfg["faults"])', "kinds = list(fault_defs(cfg))"),
    ("a kind declared off is never planted", check_off_kinds, O,
     'return [k for k in named_kinds(cfg) if planted_kind(cfg, k)]', "return named_kinds(cfg)"),
    ("an off kind has no place", check_off_kinds, O, "elif kind in MORE and planted_kind(cfg, kind):", "elif kind in MORE:"),
    ("balance by kind", check_balance, O, "order = sorted(order, key=lambda k: planted.get(k, 0))", "order = order"),
    ("the window that holds a preferred kind", check_window_sites, O, "if want is None or want(text):", "if True:"),
    ("blocks keep their Markdown marks", check_marks, O, '("- " if kind == "ul" else "%d. " % n)', '("* " if kind == "ul" else "%d. " % n)'),
    ("Markdown only where the config says so", check_markdown_document, O,
     'if cfg.get("markdown") and marks and', "if marks and"),
    ("form 4 beside form 3, off as shipped", check_form4, "output_quality_set", "if number not in FORM_FILES:", "if False:"),
    ("the batch is held apart again", check_batch_held, O, 'need(not ((shingles(d["text"], RUN) | shingles(d["shown"], RUN)) & taken),', "need(True,"),
    ("the rows are the second source's", check_rows, O, '"written_by": written, "user": user', '"written_by": "human", "user": user'),
    ("a quote not in the text", check_quote, O, 'if any(not (oq.stands_in(q, d["shown"]) or oq.stands_in(q, d["text"])) for q in quotes):', "if False:"),
    ("a reason must quote the changed words", check_quote_of_change, O, 'if not any(about_the_change(q, d["fault"]) for q in quotes):', "if False:"),
    ("a clean row is code-made, with no reason", check_clean_code_made, O, 'target, reason, written = NO_CHANGE, None, CODE_MADE', 'target, reason, written = NO_CHANGE, None, model["model_id"]'),
    ("agreement only where a pronoun decides it", check_agreement_pronoun, O, "if verb.islower() and agrees:", "if verb.islower():"),
    ("agreement never after a noun", check_agreement_pronoun, O, '"|".join(subjects["singular"] + subjects["plural"])', '"[a-z]+"'),
    ("an unsure reason", check_unsure, O, 'if line.upper().strip(" .") == cfg["reason"]["unsure"] or cfg["reason"]["unsure"] in text.upper():', "if False:"),
    ("one sentence", check_one_sentence, O, 'if len(re.findall(r"[.!?](?:\\s|$)", oq.QUOTED.sub(\'""\', line))) > 1:', "if False:"),
    ("a reply to another prompt", check_other_prompt, O, 'need(asked.get(r["id"]) == r.get("user_sha256"),', "need(True,"),
    ("never a Claude model", check_not_claude, O, 'need(not NOT_A_WRITER.search(r["model_id"])', "need(True or NOT_A_WRITER.search(r[\"model_id\"])"),
    ("the reason model's files are pinned", check_pinned, O, "need(files is not None,", "need(True,"),
    ("the declared writer is the reason model", check_writer_declared, O, 'need(declared["written_by"] == model["model_id"],', "need(True,"),
    ("the pod fetches the reason model alone", check_view, PR, "members = {n: v for n, v in pin['assets']['members'].items() if n.startswith('wheels/')}",
     "members = dict(pin['assets']['members'])"),
    ("the pod's decoding is the config's", check_decoding, RA, "or value.get('decoding') != decoding():", ":"),
    ("a failed prompt is a row", check_failed_prompt, RA, "except RuntimeError as exc:", "except ZeroDivisionError as exc:"),
    ("the dry run calls no RunPod and writes no record", check_dry_run, RR,
     "ctx, note = (ctx, None) if ctx is not None else built.dry_ctx(out / 'records', t0.core)", "ctx, note = built.dry_ctx(out / 'records', t0.core)"),
    ("the dry run holds the job's ceiling", check_dry_ceiling, RR, "    within(spec)\n", "\n"),
    ("the pick holds the job's ceiling", check_pick_ceiling, RR, "spec = within(t0.model.capped(", "spec = (t0.model.capped("),
    ("the job ships its code", check_code, RR, "'config/tier0_jury.json', *t0.CODE)", "*t0.CODE)"),
    ("the committed batch", check_real_batch, O, "need(not ((shingles(d[\"text\"], RUN) | shingles(d[\"shown\"], RUN)) & taken),", "need(True,"),
]


def main():
    results = []
    for name, check, module, old, new in CHECKS:
        try:
            results.append((name, bool(check(fresh(module)))))
        except (Exception, SystemExit) as exc:  # noqa: BLE001
            results.append(("%s (%s: %s)" % (name, type(exc).__name__, exc), False))
        if check is check_real_batch:
            continue            # executed on the real file: no rule of it can be taken out without another file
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
