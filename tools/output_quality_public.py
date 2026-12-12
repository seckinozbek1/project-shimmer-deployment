#!/usr/bin/env python3
"""Public correction pairs for the small training run's second source (D-1463): a short passage as published, the
passage corrected, and the reason in the publisher's own words.

    py -3.12 -X utf8 tools/output_quality_public.py build --data FOLDER [--uk-bill N ...] [--seed-cache DIR ...]
        [--offline] [--us-limit N]

Two sources, nothing else fetched:
  US   Federal Register correcting amendments since 2018 (www.federalregister.gov, its public API and full text). The
       notice's own instruction gives the words before and after ("remove ``A'' and add ``B''", "``A'' is corrected to
       read ``B''"); the passage is the paragraph of the corrected rule, as the Federal Register printed it, that holds
       the wrong words once; the reason is the notice's own sentence that says what was wrong. US government work,
       public domain.
  UK   Amendments agreed to a bill whose explanatory statement says by its form that it corrects wording (bills-api.
       parliament.uk). The change is placed in the bill print exactly or refused (tools/tier0_public/
       edit_reason_pairs.py); the reason is the member's statement as published. Open Parliament license.

Every word of a pair is human: the passage and the new words are the publisher's, the reason is the publisher's
sentence copied whole; Python only finds, places and applies. A pair is kept only where the change is wording or fact a
general writer could learn: by form, a change of numbering or cross-reference alone, an amending instruction, a
consequential or probing amendment and a statement of policy are dropped, each counted by its reason. No pair may share
a document or twelve words in a row with a held-out document of benchmark/baselines/output_quality (the test side).
The split is by source document, drawn by the seed.

FOLDER gets the cache (cache/), and:
  rows.jsonl            every kept pair in the exact form tools/output_quality_train.py --second reads:
                        {id, provenance, written_by, user, target}; the target is the prompt form's own reply
                        (CHANGE, REASON, ANSWER: edit), checked by Python to rebuild the corrected passage
  rows_training.jsonl, rows_development.jsonl   the same rows, split by source document
  sources.jsonl         per row: split, source, source document, source URL, license, published date, the passage
                        before and after, the changes, the reason and who wrote it
  report.json           counts kept and dropped by reason, per source; licenses
"""
from __future__ import annotations

import argparse
import difflib
import hashlib
import html
import json
import re
import sys
import urllib.parse
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
for _p in (HERE, HERE / "neg_real_data", HERE / "tier0_public"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
import fetch_sources  # noqa: E402
import output_quality as oq  # noqa: E402
import output_quality_set as oqs  # noqa: E402
import output_quality_train as built  # noqa: E402

SCHEMA = "output-quality-public-pairs-v1"
TAG = "public-corrections-d1463"       # the rows' provenance; config/tier0_training.json second_source declares it
DECISION = "D-1463"
SEED = 1463
DEV_ONE_IN = 5                          # one source document in five goes to the development side
HOSTS = {"www.federalregister.gov", "bills-api.parliament.uk", "www.legislation.gov.uk"}
FR = "https://www.federalregister.gov/api/v1"
BILLS = "https://bills-api.parliament.uk/api/v1"
SINCE = "2018-01-01"
MAX_WORDS, MIN_WORDS, MAX_REASON_WORDS = 150, 6, 90
PER_DOCUMENT = 10                       # at most this many pairs from one source document, in the notice's order
US_LICENSE = "US government work, public domain (17 U.S.C. 105)"
US_BY = "human, the agency's correction notice in the Federal Register"
UK_BY = "human, the member's explanatory statement"

# ---- fetching: the allowed hosts alone, politely, cache first --------------------------------------------------------


class Cache:
    """fetch_sources.Cache over one writable folder and any read-only seed folders; a host off the list is refused
    before any request."""

    def __init__(self, folder, seeds=(), offline=False, pause=1.0, resting=()):
        self.main = fetch_sources.Cache(folder, offline=offline, pause=pause)
        self.seeds = [fetch_sources.Cache(s, offline=True) for s in seeds]
        self.resting = set(resting)     # hosts read from the cache alone: one that asked us to slow down

    def get(self, url):
        host = urllib.parse.urlsplit(url).hostname
        if host not in HOSTS:
            raise fetch_sources.CacheError("not an allowed host: %s" % host)
        for c in self.seeds:
            if url in c.index:
                return c.get(url)
        if host in self.resting and url not in self.main.index:
            raise fetch_sources.CacheError("not in the cache (host resting): " + url)
        return self.main.get(url)

    def json(self, url):
        return json.loads(self.get(url))


def api(path, **params):
    query = []
    for k, v in params.items():
        for one in v if isinstance(v, list) else [v]:
            query.append((k, one))
    return FR + path + "?" + urllib.parse.urlencode(query)


# ---- text -----------------------------------------------------------------------------------------------------------

QUOTES = str.maketrans({"“": '"', "”": '"', "‘": "'", "’": "'", "\xa0": " "})


def fr_text(raw):
    """The words of a Federal Register full-text page: tags and page marks out, its ``quotes'' kept as printed."""
    text = html.unescape(re.sub(r"<[^>]+>", "", raw.decode("utf-8", "replace")))
    return re.sub(r"(?m)^\s*\[\[Page \d+\]\]\s*$", "", text)


def flat(text):
    return re.sub(r"\s+", " ", text).strip()


def unbreak(text):
    """A word broken at a hyphen across two printed lines, whole again."""
    return re.sub(r"-\n\s*(?=\w)", "-", text)


def paragraphs(text):
    """A full text's paragraphs, each on one line: a new paragraph at a blank or indented line; a line ending in a
    hyphen joins the next with no space, as the printed word."""
    out, cur = [], []
    for line in text.splitlines():
        if not line.strip() or line.startswith("    "):
            if cur:
                out.append(cur)
            cur = [line.strip()] if line.strip() else []
        else:
            cur.append(line.strip())
    if cur:
        out.append(cur)
    joined = []
    for lines in out:
        s = ""
        for x in lines:
            s += x if s.endswith("-") and x[:1].isalnum() else (" " + x if s else x)
        joined.append(flat(s))
    return [p for p in joined if p]


def curly(text):
    """The Federal Register's ``quotes'' as the printed quotation marks."""
    return text.replace("``", "“").replace("''", "”")


def sentences(text):
    return [s for s in re.split(r"(?<=[a-z0-9)\]'”][.])\s+(?=[A-Z“(])", flat(text)) if s]


def words_rule(words):
    rule = r"\s+".join(re.escape(w) for w in words.split())
    if re.match(r"\w", words):
        rule = r"(?<!\w)" + rule
    if re.search(r"\w$", words):
        rule += r"(?!\w)"
    return re.compile(rule)


# ---- what a notice changes ------------------------------------------------------------------------------------------

Q = r"``(?P<%s>[^`]{1,400}?)''"
WORDS = r"(?:(?:the|a)\s+)?(?:\w+\s+){0,2}?"
SWAPS = [
    ("replace", re.compile(r"remov(?:e|ing)\s+" + WORDS + Q % "a" + r"\s*(?:wherever it appears\s*)?,?\s*and(?:,\s*[^`.,]{1,40},)?\s+(?:by\s+)?"
                           r"(?:add(?:ing)?|insert(?:ing)?)\s*(?:,?\s*in\s+(?:its|their)\s+place,?\s*)?" + WORDS + Q % "b")),
    ("replace", re.compile(Q % "a" + r"\s+(?:is|are)\s+(?:being\s+)?(?:corrected|revised|amended|changed)\s+to\s+read\s+" + Q % "b")),
    ("replace", re.compile(r"(?:correct(?:ing)?|revis(?:e|ing)|chang(?:e|ing))\s+" + WORDS + Q % "a" + r"\s+to\s+(?:read\s+)?" + Q % "b")),
    ("replace", re.compile(Q % "a" + r",?\s+should\s+(?:read|be)\s+" + Q % "b")),
    ("after", re.compile(r"add(?:ing)?\s+" + WORDS + Q % "b" + r"\s+(?:immediately\s+)?after\s+" + WORDS + Q % "a")),
    ("before", re.compile(r"add(?:ing)?\s+" + WORDS + Q % "b" + r"\s+(?:immediately\s+)?before\s+" + WORDS + Q % "a")),
    ("cut", re.compile(r"remov(?:e|ing)\s+" + WORDS + Q % "a" + r"(?![^.]{0,160}\b(?:add|adding|insert|inserting|read|replac\w*)\b)")),
]


def swaps(notice):
    """[(old words, new words, the places named just before)] the notice's instructions give, each once; a place is a
    page or a section number printed in the 300 characters before the instruction."""
    text = flat(unbreak(notice))
    found, seen = [], set()
    for kind, rule in SWAPS:
        for m in rule.finditer(text):
            a = inside(m.group("a"))
            b = inside(m.group("b")) if kind != "cut" else ""
            if kind == "cut" and any(f[0] == a for f in found):
                continue        # the words are replaced by another instruction, not removed
            new = {"replace": b, "cut": "", "after": a + ("" if b[:1] in ",.;:)" else " ") + b,
                   "before": b + " " + a}[kind]
            if a and a != new and (a, new) not in seen:
                seen.add((a, new))
                found.append((a, new, places(text[max(0, m.start() - 300):m.start()])))
    return found


def inside(quoted):
    """Quoted words without the closing stop, comma or semicolon the Federal Register's style sets inside the quotation
    marks. A colon stays: it opens what follows, and a passage without that is refused."""
    return flat(quoted).rstrip(".,;").rstrip()


def places(text):
    """The pages and section numbers a stretch of a notice names."""
    return set(re.findall(r"\bpages? (\d{3,6})", text)) | set(re.findall(r"(?:Sec\.|\u00a7|[Ss]ection)\s*(\d+\.\d+[\w-]*)", text))


def own_number(notice):
    m = re.search(r"\[FR Doc(?:\.| No:)\s*(\d{4}-\d{4,6})", notice)
    return m.group(1) if m else None


def corrected_numbers(notice):
    """The document numbers the notice names as the one it corrects, in order; its own left out."""
    own = own_number(notice)
    got = []
    for m in re.finditer(r"\bFR\s+(?:Doc\.?\s+(?:No\.?\s*)?)?(\d{4}-\d{4,6})\b", flat(notice)):
        if m.group(1) != own and m.group(1) not in got:
            got.append(m.group(1))
    return got


MONTH = r"(January|February|March|April|May|June|July|August|September|October|November|December) (\d{1,2}), (\d{4})"


def cited(notice):
    """[(date, volume, page)] of each 'Month D, YYYY ... (NN FR PPPP)' the notice prints."""
    text, out = flat(notice), []
    for m in re.finditer(r"(\d{2,3}) FR (\d{3,6})", text):
        dates = list(re.finditer(MONTH, text[max(0, m.start() - 160):m.start()]))
        if dates:
            d = dates[-1]
            month = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
                     "November", "December"].index(d.group(1)) + 1
            item = ("%s-%02d-%02d" % (d.group(3), month, int(d.group(2))), int(m.group(1)), int(m.group(2)))
            if item not in out:
                out.append(item)
    return out


def preamble(notice):
    """The notice's own explanation: SUPPLEMENTARY INFORMATION up to its list of subjects or its rule text."""
    text = notice
    i = text.find("SUPPLEMENTARY INFORMATION")
    if i < 0:
        return ""
    ends = [j for j in (text.find(k, i) for k in ("List of Subjects", "Administrative Procedure Act", "Regulatory Analys",
                                                     "Accordingly,", "PART ")) if j > i]
    return text[i + len("SUPPLEMENTARY INFORMATION:"):min(ends) if ends else len(text)]


ERROR = re.compile(r"inadvertent|erroneous|incorrect|\berror|mistak|\bomitted|omission|typograph|misspel|transcri"
                   r"|should (?:have|read|be)\b|instead of|rather than|duplicat|inconsisten|oversight|unintended|\bwrong",
                   re.I)


def reason_of(notice, old, new):
    """The notice's one sentence that says what was wrong, whole and as printed, or None. The sentence says by its form
    that something was in error and quotes the wrong or the right words; nothing else stands in for it."""
    said = [s for p in paragraphs(preamble(notice)) if len(p.split()) > 6 for s in sentences(p)]
    said = [s for s in said if ERROR.search(s) and len(s.split()) <= MAX_REASON_WORDS]
    a, b = old.split(), new.split()
    pieces = [old, new] + [" ".join(a[i1:i2] or b[j1:j2]) for op, i1, i2, j1, j2 in
                           difflib.SequenceMatcher(a=a, b=b, autojunk=False).get_opcodes() if op != "equal"]
    naming = [s for s in said if any(w and re.search(r"``%s[.,;:]?''" % re.escape(w), s) for w in pieces)]
    return curly(naming[0]) if naming else None


# ---- what a change is, by form --------------------------------------------------------------------------------------

LABEL = re.compile(r"^(?:\([0-9A-Za-z]{1,6}\))+[.,;:]?$")
NUMBERED = re.compile(r"^\d[\d.\-]*(?:\([0-9A-Za-z]{1,6}\))*[.,;:]?$")
REFERS = re.compile(r"^(?:Sec\.|§+|sections?|paragraphs?|part|parts|subpart|clause|subsection|schedule|article|chapter|"
                    r"title|No\.|number|Order|appendix|tables?|line|page|and|or|to|through|U\.S\.C\.|CFR|FR|CY|FY)$", re.I)
NUMBER_WORDS = {"zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve",
                "first", "second", "third", "fourth", "fifth", "hundred", "thousand", "million", "billion", "half"}
CROSS = re.compile(r"cross[- ]?reference|renumber|redesignat|numbering", re.I)


def renumbering(old, new, reason=""):
    """Whether a change is numbering or a cross-reference alone, by form: every word that differs is a paragraph
    label, or a number standing as a reference (after a reference word, or before U.S.C., CFR or FR); or the reason
    says so."""
    if CROSS.search(reason or ""):
        return True
    a, b = old.split(), new.split()
    differing = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(a=a, b=b, autojunk=False).get_opcodes():
        if op != "equal":
            differing += [(t, a[i1 - 1] if i1 else "", a[i2] if i2 < len(a) else "") for t in a[i1:i2]]
            differing += [(t, a[i1 - 1] if i1 else "", a[i2] if i2 < len(a) else "") for t in b[j1:j2]]
    if not differing:
        return False

    def ref(token, _left, _right):
        """A label, a reference word, or any word holding a digit, an amount or a number word."""
        bare = token.strip(".,;:()\u201c\u201d")
        return bool(LABEL.match(token) or re.search(r"\d", token) or REFERS.match(bare) or bare.lower() in NUMBER_WORDS
                    or bare in ("$", "%", "percent", "#") or not re.search(r"\w", bare))
    return all(ref(*d) for d in differing)


def whole_sentence(old, new):
    """Whether a change adds or removes a whole sentence (or more), by form: the words that differ hold a sentence's
    end followed by the start of another, or run from a capital to a stop."""
    a, b = old.split(), new.split()
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(a=a, b=b, autojunk=False).get_opcodes():
        for part in (" ".join(a[i1:i2]), " ".join(b[j1:j2])) if op != "equal" else ():
            if len(part.split()) >= 4 and (re.search(r"[.?!][\u201d)]*\s+[A-Z\u201c(]", part)
                                           or re.match(r"[A-Z\u201c(].*[.?!][\u201d)]*$", part)):
                return True
    return False


INSTRUCTION = re.compile(r"^\d+[a-z]?\.\s+(?:Amend|Revise|Add|Remove|Redesignate|Section|In\s|Effective|Correct)|"
                         r"\bis amended by\b|\bamendatory instruction", re.I)


# ---- a passage and its target ---------------------------------------------------------------------------------------

def place(paras, old, after_at=None):
    """(paragraph index, start, end) of the one place the words stand in the whole corrected document, or a refusal:
    zero or several places, never a guess between them."""
    rule = words_rule(old)
    hits = [(i, m.start(), m.end()) for i, p in enumerate(paras) for m in rule.finditer(p)]
    if not hits:
        return "the words are not in the corrected document"
    if len(hits) != 1:
        return "the words stand in the corrected document more than once"
    return hits[0]


def cut(text, start, end):
    """(passage, start, end): the paragraph, or the sentences around the place up to MAX_WORDS words."""
    if len(text.split()) <= MAX_WORDS:
        return text, start, end
    spans, pos = [], 0
    for s in sentences(text):
        at = text.find(s, pos)
        spans.append((at, at + len(s)))
        pos = at + len(s)
    k = next((n for n, (a, b) in enumerate(spans) if a <= start < b), None)
    if k is None or not spans[k][0] <= end <= spans[k][1] + 1:
        return None
    lo, hi = k, k
    while True:
        grown = False
        for nlo, nhi in ((lo - 1, hi), (lo, hi + 1)):
            if 0 <= nlo and nhi < len(spans) and len(text[spans[nlo][0]:spans[nhi][1]].split()) <= MAX_WORDS:
                lo, hi, grown = nlo, nhi, True
                break
        if not grown:
            break
    a, b = spans[lo][0], spans[hi][1]
    if len(text[a:b].split()) > MAX_WORDS * 2:
        return None
    return text[a:b], start - a, end - a


def change_line(before, start, end, new):
    """(old words, new words) for one CHANGE line: the edited place out to whole words, grown a word on each side until
    it stands once in the passage; None where it never does."""
    s, e = start, end
    while s > 0 and not before[s - 1].isspace():
        s -= 1
    while e < len(before) and not before[e].isspace():
        e += 1
    while oq.place_of(before, before[s:e]) != (s, e):
        if s == 0 and e == len(before):
            return None
        s = before.rfind(" ", 0, max(0, s - 1)) + 1
        right = before.find(" ", e + 1)
        e = len(before) if right < 0 else right
    one = before[:start] + new + before[end:]
    return before[s:e], one[s:e + len(new) - (end - start)]


def rebuilds(oid, before, after, target):
    """Whether Python's reader of a reply builds exactly the corrected passage from the target, one change a line."""
    got, why = oq.from_reply(oid, before, target)
    return why is None and got["proposed"] == after and len(got["changes"]) == target.count("CHANGE: ")


PUNCT_RUN = re.compile(r"[.,;:]\s*[.,;:]|[.;:]\s+(?:and|or|but|shall|must|may)\b")


def pair_row(oid, before, edits, reasons):
    """(before, after, target) of one passage and its changes, or the reason it cannot be one."""
    order = sorted(range(len(edits)), key=lambda k: edits[k][:2])
    edits, reasons = [edits[k] for k in order], [reasons[k] for k in order]
    if any(b[0] < a[1] for a, b in zip(edits, edits[1:])):
        return "two changes overlap"
    after = before
    for s, e, new in reversed(edits):
        after = after[:s] + new + after[e:]
    if any(new.strip() and new.strip() not in after for _s, _e, new in edits):
        return "the corrected passage lacks the published corrected words"
    if len(PUNCT_RUN.findall(after)) > len(PUNCT_RUN.findall(before)):
        return "the corrected passage has punctuation twice over"
    lines = []
    for (s, e, new), reason in zip(edits, reasons):
        pair = change_line(before, s, e, new)
        if pair is None or '"' in pair[0] + pair[1]:
            return "no words that stand once around the change, or a quotation mark in them"
        lines += ['CHANGE: "%s" -> "%s"' % pair, "REASON: " + reason]
    target = "\n".join(lines + ["ANSWER: edit"])
    if not rebuilds(oid, before, after, target):
        return "the reply form cannot carry the change"
    return before, after, target


# ---- the US source --------------------------------------------------------------------------------------------------

def us_notices(cache, limit=None):
    url = api("/documents.json", per_page=1000, order="newest",
              **{"fields[]": ["document_number", "publication_date", "action", "title", "correction_of", "raw_text_url",
                              "html_url", "type"],
                 "conditions[term]": '"correcting amendment"', "conditions[type][]": "RULE",
                 "conditions[publication_date][gte]": SINCE})
    got = cache.json(url)["results"]
    got = [r for r in got if "correct" in (r.get("action") or "").lower()]
    return got[:limit] if limit else got


def original(cache, notice):
    """(document number, its paragraphs, where its rule text starts) for each document the notice corrects."""
    out = []
    for num in corrected_numbers(notice):
        meta = cache.json(api("/documents/%s.json" % num, **{"fields[]": ["raw_text_url", "publication_date"]}))
        out.append((num, meta))
    if not out:
        for date, volume, page in cited(notice):
            found = cache.json(api("/documents.json", per_page=200, **{
                "fields[]": ["document_number", "raw_text_url", "start_page", "end_page", "volume", "publication_date"],
                "conditions[publication_date][is]": date})).get("results", [])
            for r in found:
                if r.get("volume") == volume and (r.get("start_page") or 0) <= page <= (r.get("end_page") or 0):
                    out.append((r["document_number"], r))
    docs = []
    for num, meta in out:
        if not meta.get("raw_text_url"):
            continue
        paras = [curly(x) for x in paragraphs(fr_text(cache.get(meta["raw_text_url"])))]
        at = next((i for i, p in enumerate(paras) if p.startswith("List of Subjects")), None)
        docs.append((num, paras, at))
    return docs


def us_rows(cache, limit=None):
    """(candidates, drops): each candidate a dict ready to become a row."""
    kept, drops = [], Counter()
    for meta in us_notices(cache, limit):
        try:
            notice = fr_text(cache.get(meta["raw_text_url"]))
        except fetch_sources.CacheError as exc:
            if "not in the cache" not in str(exc):
                raise
            drops["notices: not fetched (the host asked us to slow down, or offline)"] += 1
            continue
        found = swaps(notice)
        if not found:
            drops["notices: no change instruction read"] += 1
            continue
        try:
            docs = original(cache, notice)
        except fetch_sources.CacheError as exc:
            if "(404)" not in str(exc) and "not in the cache" not in str(exc):
                raise       # a refusal stops the run: no retry, no other identity
            drops["notices: the corrected document not fetched"] += 1
            continue
        if not docs:
            drops["the corrected document not found"] += len(found)
            continue
        by_passage = {}
        for old, new, where in found:
            reason = reason_of(notice, old, new)
            if reason is None:
                drops["no sentence of the notice says what was wrong"] += 1
                continue
            if renumbering(old, new, reason):
                drops["numbers, amounts or references only"] += 1
                continue
            if whole_sentence(old, new):
                drops["adds or removes a whole sentence"] += 1
                continue
            spot, num = None, None
            for num, paras, at in docs:
                spot = place(paras, curly(old), at)
                if not isinstance(spot, str):
                    break
            if isinstance(spot, str):
                drops[spot] += 1
                continue
            i, s, e = spot
            text = paras_of(docs, num)[i]
            got = cut(text, s, e)
            if got is None:
                drops["passage too long"] += 1
                continue
            passage, ps, pe = got
            if len(passage.split()) < MIN_WORDS:
                drops["passage too short"] += 1
                continue
            if INSTRUCTION.search(passage):
                drops["an amending instruction, not a passage"] += 1
                continue
            if " ".join(passage.split()[:20]) in flat(curly(unbreak(notice))):
                drops["the passage is the notice's own text"] += 1
                continue
            by_passage.setdefault((num, passage), []).append((ps, pe, curly(new), reason))
        for (num, passage), edits in by_passage.items():
            kept.append({"source": "us", "document": meta["document_number"], "group": num, "passage": passage,
                         "edits": [(s, e, n) for s, e, n, _r in edits], "reasons": [r for *_x, r in edits],
                         "url": meta["html_url"], "published": meta["publication_date"], "license": US_LICENSE,
                         "reason_by": US_BY, "corrected_document": num})
    return kept, drops


def paras_of(docs, num):
    return next(p for n, p, _a in docs if n == num)


# ---- the UK source --------------------------------------------------------------------------------------------------

CONSEQUENTIAL = re.compile(r"\bconsequential\b|^see (?:the )?(?:amendment|explanat|new clause)|change made by (?:my|the|an)"
                           r" amendment|\bprob(?:e|es|ing)\b", re.I)
CORRECTS = re.compile(r"\bminor drafting\b|\bdrafting (?:change|error|correction|point|amendment)|\btypographical\b|"
                      r"\bcorrects? (?:an? |the )?(?:error|mistake|incorrect|minor|drafting|typo)|\bused consistently\b|"
                      r"\bconsistent(?:ly)? (?:with|in|throughout)\b|\binto line with\b|\btid(?:y|ies)\b|\bgrammatical\b", re.I)
ORDER = re.compile(r"leave out|insert", re.I)


def uk_kind(statement, titled):
    """None for a statement that says by its form that its amendment corrects wording, else why it is dropped."""
    if not statement:
        return "no explanatory statement"
    if CONSEQUENTIAL.search(statement):
        return "consequential or probing"
    if not CORRECTS.search(statement):
        return "a change of policy or substance, by the statement's form"
    if titled.search(statement):
        return "the statement names a person"
    return None


def uk_license(host):
    """The attribution line the allowed origins declare for a host (benchmark/neg_real_data/allowed_origins.json, read
    through check_provenance), verbatim as the license requires."""
    import check_provenance
    names = [k for k, v in check_provenance.ALLOWED["licenses"].items() if host in v["hosts"]]
    if len(names) != 1:
        raise KeyError("no single allowed license for host %s" % host)
    return check_provenance.license_line(names[0])


def uk_print(cache, bill, stage):
    """(publication id, bytes) of the latest bill print with a text file published by the stage's first sitting."""
    first = min(x["date"][:10] for x in stage["stageSittings"]) if stage.get("stageSittings") else None
    pubs = cache.json("%s/Bills/%s/Publications" % (BILLS, bill))["publications"]
    best = None
    for p in pubs:
        if p["publicationType"]["name"] != "Bill" or "large print" in p["title"].lower() or not first:
            continue
        files = [f for f in p["files"] if f["contentType"] in ("text/html", "text/xml")]
        if files and p["displayDate"][:10] <= first and (best is None or p["displayDate"] > best[0]["displayDate"]):
            best = (p, sorted(files, key=lambda f: f["contentType"])[0])
    if best is None:
        return None
    p, f = best
    return p["id"], cache.get("%s/Publications/%s/Documents/%s/Download" % (BILLS, p["id"], f["id"]))


def uk_rows(cache, bills):
    import edit_reason_pairs as erp
    kept, drops = [], Counter()
    line = uk_license("bills-api.parliament.uk")
    for bill in bills:
        stages = cache.json("%s/Bills/%s/Stages?Take=40" % (BILLS, bill))["items"]
        for stage in stages:
            base = "%s/Bills/%s/Stages/%s/Amendments" % (BILLS, bill, stage["id"])
            listed, skip = [], 0
            while True:
                page = cache.json("%s?Skip=%d&Take=40" % (base, skip))
                listed += page["items"]
                skip += len(page["items"])
                if not page["items"] or skip >= page["totalResults"]:
                    break
            book = None
            for it in listed:
                order = " ".join(it.get("summaryText") or [])
                if not str(it.get("decision")).startswith("Agreed"):
                    continue        # only an amendment the House agreed to is the corrected text
                if not ORDER.search(order) or len(order) > 300:
                    drops["not a short change of words"] += 1
                    continue
                url = "%s/%s" % (base, it["amendmentId"])
                record = cache.json(url)
                statement = erp.statement_of(record)
                why = uk_kind(statement, erp.TITLED)
                if why:
                    drops[why] += 1
                    continue
                if book is None:
                    got = uk_print(cache, bill, stage)
                    book = erp.Print(got[1]) if got else False
                if not book:
                    drops["no bill print from the allowed hosts"] += 1
                    continue
                try:
                    row = erp.pair(record, book, "uk-bill-%s" % bill)
                except erp.Refused as exc:
                    drops["not placed exactly in the print: %s" % exc] += 1
                    continue
                if renumbering(row["old"], row["new"], statement):
                    drops["numbers, amounts or references only"] += 1
                    continue
                if whole_sentence(row["old"], row["new"]):
                    drops["adds or removes a whole sentence"] += 1
                    continue
                passage, s, e = row["before"].strip(), row["start"], row["end"]
                lead = len(row["before"]) - len(row["before"].lstrip())
                got = place_once(passage, row["before"], s - lead, e - lead)
                if got is None:
                    drops["passage not read again exactly"] += 1
                    continue
                s, e, passage = got
                got = cut(passage, s, e)
                if got is None:
                    drops["passage too long"] += 1
                    continue
                passage, s, e = got
                kept.append({"source": "uk", "document": "%s-%s" % (bill, it["amendmentId"]), "group": "uk-bill-%s" % bill,
                             "passage": passage, "edits": [(s, e, row["new"])], "reasons": [statement], "url": url,
                             "published": min(x["date"][:10] for x in stage["stageSittings"]),
                             "published_basis": "the first sitting of the stage the amendment was agreed at",
                             "license": line, "reason_by": UK_BY, "corrected_document": "bill %s print" % bill})
    return kept, drops


def place_once(passage, before, s, e):
    """(start, end, passage) with the passage's own spaces made single, the place moved with them, or None."""
    raw = before.strip()
    out, mapping = [], []
    for i, ch in enumerate(raw):
        if ch.isspace() and out and out[-1] == " ":
            continue
        out.append(" " if ch.isspace() else ch)
        mapping.append(i)
    text = "".join(out).strip()
    try:
        ns = mapping.index(s) if s < len(raw) else len(text)
        ne = mapping.index(e) if e < len(raw) else len(text)
    except ValueError:
        return None
    return ns, ne, text


# ---- the rows -------------------------------------------------------------------------------------------------------

def split_of(group):
    return "development" if int(hashlib.sha256(("%s:%s" % (SEED, group)).encode()).hexdigest(), 16) % DEV_ONE_IN == 0 \
        else "training"


def rows_of(candidates, drops):
    """(rows in the second source's form, their sources): the target built and checked, held-out text refused."""
    form = oqs._read("prompt.json")
    held = oqs.documents("held_out")
    taken = set().union(*(built.runs(d["text"]) for d in held))
    rows, sources, seen = [], [], set()
    count, per_group = Counter(), Counter()
    for c in candidates:
        count[c["document"]] += 1
        oid = "%s-%s%s" % (c["source"], c["document"], "" if count[c["document"]] == 1 else "-%d" % count[c["document"]])
        got = pair_row(oid, c["passage"], c["edits"], c["reasons"])
        if isinstance(got, str):
            drops[c["source"]][got] += 1
            continue
        before, after, target = got
        user = oqs.prompt_of(form, before)
        if (built.runs(before) | built.runs(after) | built.runs(target)) & taken:
            drops[c["source"]]["shares twelve words with a held-out document"] += 1
            continue
        if " ".join(before.split()) in seen:
            drops[c["source"]]["the same passage twice"] += 1
            continue
        if per_group[c["group"]] >= PER_DOCUMENT:
            drops[c["source"]]["over %d pairs from one source document" % PER_DOCUMENT] += 1
            continue
        per_group[c["group"]] += 1
        seen.add(" ".join(before.split()))
        rows.append({"id": oid, "provenance": TAG, "written_by": "human", "user": user, "target": target})
        sources.append({"id": oid, "split": split_of(c["group"]), "source": c["source"], "source_document": c["group"],
                        "notice_or_amendment": c["document"], "source_url": c["url"], "license": c["license"],
                        "published": c["published"], **({"published_basis": c["published_basis"]} if c.get("published_basis") else {}),
                        "before": before, "after": after,
                        "changes": [{"old": before[s:e], "new": n} for s, e, n in sorted(c["edits"])],
                        "reason": c["reasons"], "reason_written_by": c["reason_by"],
                        "user_sha256": oqs.sha(user), "target_sha256": oqs.sha(target)})
    built.no_held_out(rows)
    return rows, sources


def report(rows, sources, drops):
    by = {}
    for src in ("us", "uk"):
        mine = [s for s in sources if s["source"] == src]
        by[src] = {"kept": len(mine), "kept_by_split": dict(Counter(s["split"] for s in mine)),
                   "source_documents": len({s["source_document"] for s in mine}),
                   "dropped": dict(sorted(drops[src].items(), key=lambda kv: -kv[1])),
                   "dropped_unit": "one change (an instruction of a notice, or an agreed amendment), unless the reason says notices",
                   "licenses": sorted({s["license"] for s in mine})}
    return {"schema": SCHEMA, "decision": DECISION, "provenance": TAG, "rows": len(rows), "by_source": by,
            "row_form": "output_quality_train.py second source: {id, provenance, written_by, user, target}",
            "second_source_to_declare": {"tag": TAG, "decision": DECISION},
            "note": "every word human and published; Python found, placed and applied the changes and chose the "
                    "notice's sentence by form; the sort into kept and dropped is by form, not read for meaning"}


def write_jsonl(path, rows):
    Path(path).write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8", newline="\n")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="what", required=True)
    b = sub.add_parser("build")
    b.add_argument("--data", type=Path, required=True)
    b.add_argument("--uk-bill", action="append", default=[])
    b.add_argument("--seed-cache", action="append", default=[], type=Path)
    b.add_argument("--offline", action="store_true")
    b.add_argument("--us-limit", type=int)
    b.add_argument("--pause", type=float, default=2.0, help="seconds between two requests")
    b.add_argument("--rest-host", action="append", default=[],
                   help="a host read from the cache alone (one that answered 429: never asked again in this run)")
    a = ap.parse_args(argv)
    fetch_sources.USER_AGENT = "research-data-builder/1.0"
    cache = Cache(a.data / "cache", a.seed_cache, a.offline, a.pause, a.rest_host)
    drops = {"us": Counter(), "uk": Counter()}
    us, drops["us"] = us_rows(cache, a.us_limit)
    uk, drops["uk"] = uk_rows(cache, a.uk_bill)
    rows, sources = rows_of(us + uk, drops)
    split = {s["id"]: s["split"] for s in sources}
    write_jsonl(a.data / "rows.jsonl", rows)
    for side in ("training", "development"):
        write_jsonl(a.data / ("rows_%s.jsonl" % side), [r for r in rows if split[r["id"]] == side])
    write_jsonl(a.data / "sources.jsonl", sources)
    value = report(rows, sources, drops)
    (a.data / "report.json").write_text(json.dumps(value, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(value, indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
