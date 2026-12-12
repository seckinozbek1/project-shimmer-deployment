#!/usr/bin/env python3
"""Executed proofs of the public correction pairs (output_quality_public.py): invented notices and passages, no network.

    py -3.12 -X utf8 tools/output_quality_public_checks.py

Every check passes as built and fails with its one rule taken out of the source.
"""
from __future__ import annotations

import os
import sys
import tempfile
from collections import Counter
from pathlib import Path

os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
sys.path.insert(0, str(Path(__file__).resolve().parent))
from output_quality_checks import fresh  # noqa: E402
import output_quality_set as oqs  # noqa: E402
import output_quality_train as built  # noqa: E402
import train_ask  # noqa: E402

P = "output_quality_public"
NOTICE = """[FR Doc No: 2031-00002]

SUPPLEMENTARY INFORMATION:

    In FR Doc. 2031-00001 of May 1, 2031, there were errors that are
identified and corrected in this correcting document.
    On page 101, we inadvertently used the word ``recieve'' in Sec.
1.10.
    The word ``tow'' should have been ``two''; it is a typographical
error.

List of Subjects in 1 CFR Part 1

    1. In Sec.  1.10, remove the word ``recieve'' and add, in its place,
the word ``receive''.
    2. In Sec.  1.11, remove ``tow'' and add ``two'' in its place.
    3. In Sec.  1.12, add the words ``at once'' after the words ``shall
file''.
    4. In Sec.  1.13, remove the words ``the the''.
[FR Doc. 2031-00002 Filed 5-1-31; 8:45 am]
"""
PASSAGE = "A member who wishes to recieve the plan shall file a notice with the clerk before the meeting begins."


def stops(act, why):
    try:
        act()
    except (Exception, SystemExit) as exc:  # noqa: BLE001
        return why in str(exc)
    return False


def check_swaps(m):
    """The four forms of instruction give their old and new words."""
    got = [(a, b) for a, b, _w in m.swaps(NOTICE)]
    return got == [("recieve", "receive"), ("tow", "two"), ("shall file", "shall file at once"), ("the the", "")]


def check_corrected(m):
    """The corrected document is the one the notice names, never the notice itself."""
    return m.corrected_numbers(NOTICE) == ["2031-00001"]


def check_reason(m):
    """The reason is the notice's own sentence of error that names the words; none where no sentence says so."""
    one = m.reason_of(NOTICE, "recieve", "receive")
    plain = NOTICE.replace("inadvertently used", "used").replace("should have been ``two''; it is a typographical\nerror",
                                                                   "is now written ``two'' in the final text")
    none = m.reason_of(plain, "tow", "two")
    return one == "On page 101, we inadvertently used the word “recieve” in Sec. 1.10." and none is None


def check_renumbering(m):
    """Numbers, amounts and references alone are dropped; a change of words is kept."""
    return (m.renumbering("paragraph (b)(3) of this section", "paragraph (c)(3) of this section")
            and m.renumbering("13 U.S.C. 1342", "31 U.S.C. 1342") and m.renumbering("$330 billion", "$330 million")
            and m.renumbering("from ten measures", "from 11 measures") and m.renumbering("Tables 41 and 42", "Tables 42 and 43")
            and not m.renumbering("may file", "must file") and not m.renumbering("specified the Part", "specified in the Part"))


def check_target(m):
    """The target is the prompt form's reply, and Python's own reader builds the corrected passage from it."""
    s = PASSAGE.index("recieve")
    before, after, target = m.pair_row("x", PASSAGE, [(s, s + 7, "receive")], ["The word was misspelled."])
    return after == PASSAGE.replace("recieve", "receive") and target == (
        'CHANGE: "recieve" -> "receive"\nREASON: The word was misspelled.\nANSWER: edit')


def check_unique_place(m):
    """A CHANGE line's old words grow until they stand once in the passage."""
    text = "The fee is ten coins. The fee is due at once."
    s = text.index("fee", 5)
    got = m.pair_row("x", text, [(s, s + 3, "charge")], ["r"])
    return not isinstance(got, str) and got[2].startswith('CHANGE: "coins. The fee is due" -> "coins. The charge is due"') \
        and got[1] == "The fee is ten coins. The charge is due at once."


def check_place_once(m):
    """Words standing twice in the corrected document are refused, not guessed."""
    return m.place(["a recieve b", "c recieve d"], "recieve", 1) == "the words stand in the corrected document more than once" \
        and m.place(["a recieve b"], "recieve") == (0, 2, 9)


def candidate(m, passage=PASSAGE, group="2031-00001", doc="2031-00002", word="recieve", new="receive"):
    s = passage.index(word)
    return {"source": "us", "document": doc, "group": group, "passage": passage, "edits": [(s, s + len(word), new)],
            "reasons": ["The word was misspelled."], "url": "https://www.federalregister.gov/x", "published": "2031-05-02",
            "license": m.US_LICENSE, "reason_by": m.US_BY, "corrected_document": group}


def check_held_out(m):
    """A passage with twelve words of a held-out (test side) document is dropped and counted."""
    held = oqs.documents("held_out")[0]["text"]
    words = held.split()
    stolen = " ".join(words[:14]) + " recieve it."
    drops = {"us": Counter(), "uk": Counter()}
    rows, _s = m.rows_of([candidate(m), candidate(m, stolen, "g2", "d2")], drops)
    return [r["id"] for r in rows] == ["us-2031-00002"] and drops["us"]["shares twelve words with a held-out document"] == 1


def check_form(m):
    """The rows are in the exact form the training builder's second source reads, and pass it once declared."""
    drops = {"us": Counter(), "uk": Counter()}
    rows, sources = m.rows_of([candidate(m)], drops)
    declared = {"tag": m.TAG, "decision": m.DECISION}
    got = built.second_rows(rows, declared)
    return got == rows and rows[0]["written_by"] == "human" and sources[0]["license"] == m.US_LICENSE \
        and sources[0]["reason_written_by"].startswith("human") and rows[0]["user"] == oqs.prompt_of(oqs._read("prompt.json"), PASSAGE)


def check_split(m):
    """The split is by source document: every passage of one document lands on one side."""
    drops = {"us": Counter(), "uk": Counter()}
    cands = [candidate(m, PASSAGE.replace("member", "member %d" % i), "one-document", "n%d" % i) for i in range(12)]
    cands += [candidate(m, PASSAGE.replace("member", "person %d" % i), "doc-%d" % i, "k%d" % i) for i in range(12)]
    _r, sources = m.rows_of(cands, drops)
    one = {s["split"] for s in sources if s["source_document"] == "one-document"}
    return len(one) == 1 and len({s["split"] for s in sources}) == 2


def check_hosts(m):
    """Nothing is fetched from a host off the list: the refusal comes before any request."""
    with tempfile.TemporaryDirectory() as tmp:
        cache = m.Cache(Path(tmp) / "c", offline=True)
        return stops(lambda: cache.get("https://example.org/page"), "not an allowed host") \
            and stops(lambda: cache.get("https://www.federalregister.gov/api/v1/x"), "not in the cache")


def check_uk_kind(m):
    """A statement that corrects wording by its form is kept; consequential, probing and policy ones are dropped."""
    import edit_reason_pairs as erp
    return (m.uk_kind("This amendment makes a minor drafting change.", erp.TITLED) is None
            and m.uk_kind("This amendment is consequential on amendment 2.", erp.TITLED) == "consequential or probing"
            and m.uk_kind("This amendment would require the Secretary of State to publish a plan.", erp.TITLED)
            == "a change of policy or substance, by the statement's form")


def check_trains(m):
    """With the second source declared, the training file carries the rows and the pod's own check accepts it."""
    drops = {"us": Counter(), "uk": Counter()}
    rows, _s = m.rows_of([candidate(m)], drops)
    value = {"schema": train_ask.SCHEMA, "form_sha256": oqs.prompts_value("all")["form_sha256"], "min_pairs": 1,
             "recipe": {},  # a real training file always carries its recipe; absent loss_weighting reads per_row
             "second_source": {"tag": m.TAG, "decision": m.DECISION},
             "rows": [dict(r, held_aside=False) for r in rows] + [dict(id="op1", provenance="operator", written_by="human",
                                                                       user="u", target="t", held_aside=True)]}
    value["sha256"] = train_ask.digest(value)
    return train_ask.check_file(value, oqs.prompts_value("all")) is value


ORIGINAL = """[FR Doc No: 2031-00001]

SUPPLEMENTARY INFORMATION:

    The rule sets out how a ``member'' files a plan with the clerk.

List of Subjects in 1 CFR Part 1

    Sec. 1.10 A ``member'' who wishes to recieve the plan shall file a
notice with the clerk before the meeting begins.
"""


class FakeCache:
    """The Federal Register as a dict of invented pages: no network."""

    def __init__(self, m):
        self.m = m

    def get(self, url):
        if "/full_text/" in url:
            return (NOTICE if "00002" in url else ORIGINAL).encode()
        raise AssertionError("unexpected " + url)

    def json(self, url):
        if "/documents/2031-00001.json" in url:
            return {"raw_text_url": "https://www.federalregister.gov/documents/full_text/text/2031/05/01/2031-00001.txt",
                    "publication_date": "2031-05-01"}
        if "/documents.json" in url and "correcting" in url:
            return {"results": [{"document_number": "2031-00002", "publication_date": "2031-05-02",
                                 "action": "Correcting amendment.", "html_url": "https://www.federalregister.gov/d/2031-00002",
                                 "raw_text_url": "https://www.federalregister.gov/documents/full_text/text/2031/05/02/2031-00002.txt"}]}
        raise AssertionError("unexpected " + url)


def check_us_end_to_end(m):
    """A notice and its corrected rule become a pair whose wrong words are the printed ones, past printed quotes."""
    kept, drops = m.us_rows(FakeCache(m))
    one = [k for k in kept if k["edits"][0][2] == "receive"]
    if len(one) != 1:
        return False
    k = one[0]
    s, e, _n = k["edits"][0]
    return k["passage"][s:e] == "recieve" and "\u201cmember\u201d" in k["passage"] and k["corrected_document"] == "2031-00001"


def check_inside_quotes(m):
    """Punctuation the Federal Register sets inside quotation marks is not part of the words; a replacement is never
    read as a removal."""
    text = ("    1. In Sec. 1.1, remove the words ``taken into note.'' and add in their place the words ``taken into account.''\n"
            "    2. In Sec. 1.2, remove the abbreviation ``Potassium--Pot.'' and, in alphabetical order, add in its place "
            "``Potassium--Potas.''\n")
    got = [(a, b) for a, b, _w in m.swaps(text)]
    return got == [("taken into note", "taken into account"), ("Potassium--Pot", "Potassium--Potas")]


def check_colon(m):
    """An added phrase ending in a colon keeps it, so a passage without the list it opens is refused."""
    got = m.swaps("    1. Amend Sec. 1.1 by adding the phrase ``for any of the following:'' after the words ``admission''.\n")
    text = "The rating starts on admission and continues after it."
    s = text.index("admission")
    new = got[0][1][len("admission"):] if got else ""
    return got and got[0][1] == "admission for any of the following:" and \
        m.pair_row("x", text, [(s, s + 9, "admission" + new)], ["r"]) == "the corrected passage has punctuation twice over"


def check_no_fallback(m):
    """A sentence of error that does not quote the changed words is no reason: the row is dropped, never given a
    page-level sentence instead."""
    text = NOTICE.replace("we inadvertently used the word ``recieve'' in", "we inadvertently made typographical errors in")
    return m.reason_of(text, "recieve", "receive") is None and m.reason_of(NOTICE, "recieve", "receive") is not None


def check_whole_sentence(m):
    """A change that adds or removes a whole sentence is dropped; a change of words inside one is not."""
    return (m.whole_sentence("rulemaking.", "rulemaking. We note that we have finalized a provision for it.")
            and m.whole_sentence("by NPI. We will not contact them again. We", "by NPI. We")
            and not m.whole_sentence("which will would range", "which will range"))


def check_punctuation_twice(m):
    """A corrected passage with punctuation twice over, or a stop before a running clause, is refused."""
    text = "The plan is due now. Then the clerk files it."
    s = text.index("now")
    return m.pair_row("x", text, [(s, s + 3, "now.")], ["r"]) == "the corrected passage has punctuation twice over" \
        and not isinstance(m.pair_row("x", text, [(s, s + 3, "today")], ["r"]), str)


class OwnTextCache(FakeCache):
    """The corrected rule's paragraph is printed in the notice too."""

    def get(self, url):
        if "/full_text/" in url and "00002" in url:
            return (NOTICE + "\n    Sec. 1.10 A ``member'' who wishes to recieve the plan shall file a\n"
                    "notice with the clerk before the meeting begins.\n").encode()
        return super().get(url)


def check_own_text(m):
    """A passage the correction notice itself prints is the notice's text, not the rule's: dropped."""
    kept, drops = m.us_rows(OwnTextCache(m))
    return not any(k["edits"][0][2] == "receive" for k in kept) and drops["the passage is the notice's own text"] >= 1


CHECKS = [
    ("the four forms of instruction", check_swaps, P, '("cut", re.compile(', '("cut", re.compile("$^" or '),
    ("the corrected document, not the notice", check_corrected, P, "if m.group(1) != own and", "if"),
    ("the reason is a published sentence of error", check_reason, P,
     "said = [s for s in said if ERROR.search(s) and", "said = [s for s in said if"),
    ("numbering alone is dropped", check_renumbering, P, "    return all(ref(*d) for d in differing)", "    return False"),
    ("the target rebuilds the corrected passage", check_target, P,
     '    if not rebuilds(oid, before, after, target):\n        return "the reply form cannot carry the change"',
     '    if not rebuilds(oid, before, after, target):\n        return "the reply form cannot carry the change"\n    target = target.replace("ANSWER: edit", "ANSWER: no change")'),
    ("old words grow until they stand once", check_unique_place, P,
     "    while oq.place_of(before, before[s:e]) != (s, e):", "    while False:"),
    ("two places are refused", check_place_once, P, "    if len(hits) != 1:", "    if not hits:"),
    ("a colon is kept", check_colon, P, '    return flat(quoted).rstrip(".,;").rstrip()', '    return flat(quoted).rstrip(".,;:").rstrip()'),
    ("held-out text is dropped", check_held_out, P,
     "        if (built.runs(before) | built.runs(after) | built.runs(target)) & taken:", "        if False:"),
    ("the second source's exact form", check_form, P,
     'rows.append({"id": oid, "provenance": TAG,', 'rows.append({"id": oid, "split": 0, "provenance": TAG,'),
    ("split by source document", check_split, P, "split_of(c[\"group\"])", "split_of(oid)"),
    ("only the allowed hosts", check_hosts, P, "        if host not in HOSTS:", "        if False:"),
    ("the UK statement's form", check_uk_kind, P, "    if not CORRECTS.search(statement):", "    if False:"),
    ("the printed words, past printed quotes", check_us_end_to_end, P,
     "        paras = [curly(x) for x in paragraphs(", "        paras = [x for x in paragraphs("),
    ("in-quote punctuation, and no false removal", check_inside_quotes, P, '    return flat(quoted).rstrip(".,;").rstrip()',
     "    return flat(quoted)"),
    ("no page-level fallback reason", check_no_fallback, P, "    return curly(naming[0]) if naming else None",
     "    return curly((naming or said)[0]) if said else None"),
    ("a whole sentence added or removed", check_whole_sentence, P, "                return True\n    return False",
     "                return False\n    return False"),
    ("punctuation twice over", check_punctuation_twice, P,
     "    if len(PUNCT_RUN.findall(after)) > len(PUNCT_RUN.findall(before)):", "    if False:"),
    ("the notice's own text is no passage", check_own_text, P,
     "            if \" \".join(passage.split()[:20]) in flat(curly(unbreak(notice))):", "            if False:"),
    ("written by a human, or no training", check_trains, P,
     '"provenance": TAG, "written_by": "human",', '"provenance": TAG, "written_by": "model",'),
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
