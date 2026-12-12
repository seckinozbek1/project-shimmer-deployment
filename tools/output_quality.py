#!/usr/bin/env python3
"""General output quality, the first gate (record 5.13): deterministic checks over one marked output, whatever the
document is about. No model is called. Each check has its own count and rate; nothing is ever added across checks.

    py -3.12 -X utf8 tools/output_quality.py json --output OUT.json [--output ...] --out REPORT.json
    py -3.12 -X utf8 tools/output_quality.py docx --marked M.docx [--original O.docx|O.txt] [--proposed P.txt]
        [--frame] --out REPORT.json

OUTPUT  {"schema": "output-quality-output-v1", "id", "before": the document's text,
         "proposed": the whole proposed text, or null where none was given,
         "inputs": {name: other text the model was shown} (optional),
         "changes":  [{"id", "start", "end", "old", "new"}]   places are characters of `before`, -1 where it has none,
         "comments": [{"id", "start", "end", "text"}],
         "reasons":  [{"id", "text", "changes": [change ids], "quotes": [evidence, word for word]}],
         "links_stated": false where the form ties no reason to a change,
         "rejected", "accepted": the two texts a real .docx gives (read_docx writes them)}

Checks that pass or fail, one figure each:
  placed             a change's `old` stands at its place in the document
  applies            accepting every change gives exactly the proposed text
  rejects            rejecting every change gives exactly the document
  not_empty / not_noop / not_overlapping
  reason_to_change   a reason names at least one change that is placed and really changes something, and no unknown one
  change_has_reason  a change is named by at least one reason that says something
  quotes_in_input    every quote stands word for word in the input; quoted words of a reason or a comment may instead
                     be the change's new wording (counted beside)
  comments_anchored  a comment says something and stands on text, or on an insertion's place
  outside_untouched  words outside the changes that stayed as they were

Reported, never failed:
  width              a change that writes again at least WIDE_WORDS words it keeps, over WIDE_SHARE of its old words
  reason_names       whether a reason's words include a changed word of its own change, or only of another change (form
                     only: a hint; no word is read for its meaning)

What cannot be told is "not scoreable" with its reason, never a pass. A comment in a .docx whose range covers a change
is read as that change's reason: Word holds no other link. Neighbouring w:del and w:ins are one change. --frame: the
original may stand inside Shimmer's own headings. Blank lines are not compared in a .docx. Formatting revisions, table
row revisions, text boxes and parts outside the body are counted, not read.

THE REPLY FORM (benchmark/baselines/output_quality/prompt.json), per mistake, then one ANSWER line:
    CHANGE: "the words as they stand" -> "the new words"
    REASON: one sentence
    ANSWER: edit | no change
Python builds the new text from the CHANGE lines; words that are not in the document or stand in it several times have no
place (-1) and change nothing. The lines decide, whatever the ANSWER says; no line and no readable ANSWER cannot be read.
The first form is read too: a reply's own <text> is what it changed, so `applies` and `outside_untouched` hold the lines to
it (in the new form there is nothing to hold them to); so is NOTE: "the words" -> a remark. Any quotation mark or none is
read. A remark behind the new words is the reason where no REASON line follows. A REASON that only writes a change again
says nothing. What else the reply says is kept in `loose`, shown and not scored; where one change has no reason and one
such thing was said, that is its reason.
"""
from __future__ import annotations

import argparse
import difflib
import json
import re
import sys
import zipfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for _p in (str(ROOT / "scripts"), str(ROOT / "tools")):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import answer_form as af  # noqa: E402
import neg_alike_score as alike  # noqa: E402
import pairing_map  # noqa: E402

SCHEMA = "output-quality-output-v1"
REPORT_SCHEMA = "output-quality-report-v1"
WIDE_WORDS, WIDE_SHARE = 3, 0.5
FIELDS = {"schema", "id", "before", "proposed", "inputs", "changes", "comments", "reasons", "links_stated", "rejected",
          "accepted", "unread", "text_built", "loose", "reply_rules"}
QUOTED = re.compile(r'“([^“”]*)”|"([^"]*)"|«([^«»]*)»')


class Refused(ValueError):
    pass


# ---- one output -----------------------------------------------------------------------------------------------

def _rows(o, name, fields, optional=()):
    rows = o.get(name)
    if not isinstance(rows, list) or not all(isinstance(r, dict) for r in rows):
        raise Refused("%s is not a list of objects" % name)
    for r in rows:
        if set(fields) - set(r) or set(r) - set(fields) - set(optional):
            raise Refused("a row of %s has not the fields %s" % (name, ", ".join(fields)))
        for k, v in r.items():
            if k in ("start", "end"):
                good = type(v) is int
            elif k in ("changes", "quotes"):
                good = isinstance(v, list) and all(isinstance(x, str) for x in v)
            else:
                good = isinstance(v, str)
            if not good:
                raise Refused("%s: %s is not of its type" % (name, k))
    if len({r["id"] for r in rows}) != len(rows):
        raise Refused("%s: an id twice" % name)
    return rows


def check_output(o):
    if not isinstance(o, dict) or o.get("schema") != SCHEMA or set(o) - FIELDS:
        raise Refused("not an %s" % SCHEMA)
    if not isinstance(o.get("id"), str) or not isinstance(o.get("before"), str):
        raise Refused("an output has an id and the document's text")
    for k in ("proposed", "rejected", "accepted"):
        if not isinstance(o.get(k), (str, type(None))):
            raise Refused("%s is not a text" % k)
    inputs = o.get("inputs") or {}
    if not isinstance(inputs, dict) or not all(isinstance(v, str) for v in inputs.values()):
        raise Refused("inputs are not texts")
    if type(o.get("links_stated", True)) is not bool:
        raise Refused("links_stated is true or false")
    _rows(o, "changes", ("id", "start", "end", "old", "new"))
    _rows(o, "comments", ("id", "start", "end", "text"))
    _rows(o, "reasons", ("id", "text", "changes"), ("quotes",))
    return o


def within(text, c):
    return 0 <= c["start"] <= c["end"] <= len(text)


def overlap(a, b):
    """Two changes that claim the same text, or two insertions at one place (their order is not told)."""
    if a["start"] < 0 or b["start"] < 0:
        return False
    if a["start"] == a["end"] and b["start"] == b["end"]:
        return a["start"] == b["start"]
    return max(a["start"], b["start"]) < min(a["end"], b["end"]) or any(
        x["start"] == x["end"] and y["start"] < x["start"] < y["end"] for x, y in ((a, b), (b, a)))


def overlapping(changes):
    return {x["id"] for i, a in enumerate(changes) for b in changes[i + 1:] if overlap(a, b) for x in (a, b)}


def rebuild(before, changes, field):
    """(the document with each change's place filled by its `field`, the places filled), or None where the changes
    cannot all stand: out of the text, or overlapping."""
    if not all(within(before, c) for c in changes) or overlapping(changes):
        return None
    out, spans, at = "", [], 0
    for c in sorted(changes, key=lambda x: (x["start"], x["end"])):
        out += before[at:c["start"]]
        spans.append((len(out), len(out) + len(c[field])))
        out, at = out + c[field], c["end"]
    return out + before[at:], spans


def apply(before, changes):
    made = rebuild(before, changes, "new")
    return None if made is None else made[0]


def diff_changes(before, after):
    """The changes that turn `before` into `after`, word by word, in this schema; neighbours with only white space
    between them are one change."""
    a, b = re.findall(r"\s+|\S+", before), re.findall(r"\s+|\S+", after)
    runs, at = [], 0
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        old, new = "".join(a[i1:i2]), "".join(b[j1:j2])
        if op != "equal":
            gap = before[runs[-1]["end"]:at] if runs else "x"
            if not gap.strip():
                last = runs[-1]
                last.update(end=at + len(old), old=last["old"] + gap + old, new=last["new"] + gap + new)
            else:
                runs.append({"id": "c%d" % (len(runs) + 1), "start": at, "end": at + len(old), "old": old, "new": new})
        at += len(old)
    return runs


def touched_outside(text, spans, target):
    """(words of `text` outside `spans`, how many word edits outside them turn it into `target`)."""
    words = [(m.group(), m.start(), m.end()) for m in re.finditer(r"\S+", text)]
    inside = [any(s < e and s < w[2] and e > w[1] or s == e and w[1] <= s <= w[2] for s, e in spans) for w in words]
    edits = 0
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, [w[0] for w in words], target.split(), autojunk=False).get_opcodes():
        if op == "equal":
            continue
        left = words[i1 - 1][1] if i1 else 0
        right = words[i2][2] if i2 < len(words) else len(text)
        if i1 < i2:
            edits += sum(not x for x in inside[i1:i2])
        elif not any(s <= right and e >= left for s, e in spans):
            edits += j2 - j1
    return inside.count(False), edits


# ---- quotes -----------------------------------------------------------------------------------------------------

def flat(text):
    return " ".join(text.replace("’", "'").replace("‘", "'").split())


def stands_in(quote, text):
    """Word for word, white space and the form of an apostrophe aside; never inside another word. Where the quote
    leaves words out (...), each part must stand in the text."""
    parts = [p.strip(" ,;:.") for p in re.split(r"…|\.\.\.", flat(quote))]
    parts = [p for p in parts if p]
    return bool(parts) and all(re.search(r"(?<!\w)%s(?!\w)" % re.escape(p), flat(text)) for p in parts)


def quoted(text):
    return [next(g for g in m.groups() if g is not None) for m in QUOTED.finditer(text)]


# ---- the checks -------------------------------------------------------------------------------------------------

def figure(ids, failed):
    ids, failed = list(ids), sorted(set(failed))
    return {"passed": len(ids) - len(failed), "of": len(ids),
            "rate": (len(ids) - len(failed)) / len(ids) if ids else None, "failed": failed}


def cannot(why):
    return {"stated": "not scoreable: " + why}


def whole(ok):
    return figure(["the document"], [] if ok else ["the document"])


def same_lines(a, b):
    return [x for x in a.split("\n") if x.strip()] == [x for x in b.split("\n") if x.strip()]


def changed_words(c):
    gone, come = alike.edits(c["old"], c["new"])
    old = c["old"].split()
    return set(pairing_map.words(" ".join([old[i] for i in gone] + [w for ws in come.values() for w in ws])))


def measure(o):
    """Every check on one output, apart."""
    check_output(o)
    before, changes, reasons, comments = o["before"], o["changes"], o["reasons"], o["comments"]
    by_id = {c["id"]: c for c in changes}
    ids, no_original = list(by_id), "original" in (o.get("unread") or {})
    placed = {c["id"] for c in changes if within(before, c) and before[c["start"]:c["end"]] == c["old"]}
    noop = {c["id"] for c in changes if c["old"] == c["new"] and c["old"]}
    empty = {c["id"] for c in changes if not c["old"] and not c["new"]}
    real = placed - noop - empty
    out = {"placed": figure(ids, set(ids) - placed), "not_empty": figure(ids, empty), "not_noop": figure(ids, noop),
           "not_overlapping": figure(ids, overlapping(changes))}

    # A real document's own texts where there is one, else the text rebuilt from the changes.
    from_docx = o.get("rejected") is not None
    made = o["accepted"] if o.get("accepted") is not None else apply(before, changes)
    back = o["rejected"] if from_docx else (rebuild(before, changes, "old") or (None,))[0]
    alike_texts = same_lines if from_docx else (lambda a, b: a == b)
    out["applies"] = cannot("no proposed text was given") if o.get("proposed") is None else \
        whole(made is not None and alike_texts(made, o["proposed"]))
    out["rejects"] = cannot("no original was given") if no_original else whole(back is not None and alike_texts(back, before))

    # Text outside the changes: a marked file's own copy against the document, and the applied changes against the proposal.
    sides = []
    if from_docx and not no_original:
        sides.append((back, [(c["start"], c["end"]) for c in changes], before))
    if o.get("proposed") is not None:
        # A change with no place cannot be applied: what it did to the proposal shows as text touched outside.
        built = rebuild(before, [c for c in changes if within(before, c)], "new")
        sides.append((*built, o["proposed"]) if built else None)
    if not sides:
        out["outside_untouched"] = cannot("nothing to hold the text to")
    elif None in sides:
        out["outside_untouched"] = cannot("the changes overlap")
    else:
        words, moved = (max(x) for x in zip(*(touched_outside(*s) for s in sides)))
        moved = min(moved, words)
        out["outside_untouched"] = {"passed": words - moved, "of": words, "rate": (words - moved) / words if words else None,
                                    "failed": ["%d words" % moved] if moved else []}

    if o.get("text_built"):
        out["applies"] = out["outside_untouched"] = cannot("the text was built from the changes")
    said = [r for r in reasons if r["text"].strip()]
    linked = o.get("links_stated", True)
    if not linked:
        out["reason_to_change"] = out["change_has_reason"] = cannot("this form ties no reason to a change")
    else:
        out["reason_to_change"] = figure([r["id"] for r in reasons], [
            r["id"] for r in reasons if r not in said or not set(r["changes"]) & real or set(r["changes"]) - set(ids)])
        out["change_has_reason"] = figure(ids, set(ids) - {i for r in said for i in r["changes"]})

    sources = [before, *(o.get("inputs") or {}).values()]
    quotes, lost, of_new = [], [], 0
    for who in reasons + comments:
        own = [by_id[i]["new"] for i in who["changes"] if i in by_id] if "changes" in who else [c["new"] for c in changes]
        for n, (q, evidence) in enumerate([(q, True) for q in who.get("quotes") or []] + [(q, False) for q in quoted(who["text"])]):
            name = "%s#%d" % (who["id"], n + 1)
            quotes.append(name)
            if any(stands_in(q, t) for t in sources):
                continue
            if not evidence and any(stands_in(q, t) for t in own):
                of_new += 1
            else:
                lost.append(name)
    out["quotes_in_input"] = dict(figure(quotes, lost), of_the_new_wording=of_new)
    out["comments_anchored"] = figure([c["id"] for c in comments], [
        c["id"] for c in comments if not c["text"].strip() or not within(before, c) or not (
            before[c["start"]:c["end"]].strip() or any(k["start"] == k["end"] == c["start"] for k in changes))])

    wide = []
    for c in changes:
        n = len(c["old"].split())
        kept = n - len(alike.edits(c["old"], c["new"])[0])
        if c["id"] not in noop and kept >= WIDE_WORDS and kept > WIDE_SHARE * n:
            wide.append(c["id"])
    out["width"] = {"reported_only": True, "wide": sorted(wide), "of": len(ids)}
    names = Counter()
    for r in said if linked else []:
        words = set(pairing_map.words(r["text"]))
        hits = {c["id"] for c in changes if words & changed_words(c)}
        names["its own" if hits & set(r["changes"]) else "only another" if hits else "none"] += 1
    out["reason_names"] = {"reported_only": True, **{k: names[k] for k in ("its own", "only another", "none")},
                           "different_reasons": len({flat(r["text"]) for r in said}), "of": len(reasons)}
    return out


SCORED = ("placed", "applies", "rejects", "not_empty", "not_noop", "not_overlapping", "reason_to_change",
          "change_has_reason", "quotes_in_input", "comments_anchored", "outside_untouched")


def pooled(measures):
    """Over several outputs, each check apart: counts added within the one check, and the outputs it could not score."""
    out = {}
    for k in SCORED:
        got = [m[k] for m in measures if "of" in m[k]]
        n, d = sum(g["passed"] for g in got), sum(g["of"] for g in got)
        out[k] = {"passed": n, "of": d, "rate": n / d if d else None, "not_scoreable": len(measures) - len(got)}
    out["width"] = {"reported_only": True, "wide": sum(len(m["width"]["wide"]) for m in measures),
                    "of": sum(m["width"]["of"] for m in measures)}
    return out


# ---- the marked reply form ------------------------------------------------------------------------------------

_Q = r'["“«](.*?)["”»]'
CHANGE_LINE = re.compile(r"^[^\w\n]*(?:\d+[.)][^\w\n]*)?CHANGE[ \t*_]*\d*[ \t*_]*:[ \t*_]*(?:\n(?![^\w\n]*(?:CHANGE|REASON|NOTE|ANSWER)\b)[ \t]*)?(\S.*(?:\n\s*(?:-+>|→|=+>).+)?)$", re.M | re.I)
ARROW = re.compile(r"\s*(?:-+>|→|=+>)\s*|(?<=[\"'”’»`])\s+to\s+(?=[\"'“‘«`])")
CLOSES = {'"': '"”', "“": '”"', "«": "»", "'": "'’", "‘": "’'", "`": "`"}
REASON_LINE = re.compile(r"^[^\w\n]*(?:\d+[.)][^\w\n]*)?REASON[^\w\n]*?\d*[^\w\n]*:[ \t*_]*(.*(?:\n(?![^\w\n]*(?:\d+[.)][^\w\n]*)?(?:CHANGE|REASON|NOTE|ANSWER|QUOTE)\b)[^\n]+)*)", re.M | re.I)
BARE = re.compile(r"^\W*no changes?(?: (?:is |are )?needed)?\W*$", re.M | re.I)
LISTED = re.compile(r"^\s*(?:\d+[.)]|[-*•])\s+(.+)$", re.M)
HEADING = re.compile(r"^\W*reasons?\b[^\n]{0,20}$", re.M | re.I)
SOFT = ("edit_without_text", "no_answer_line", "answer_not_readable")
NOTE_LINE = re.compile(r"^[^\w\n]*(?:\d+[.)][^\w\n]*)?NOTE[^\w\n]*?\d*[^\w\n\"“«]*:[^\w\n\"“«]*%s\s*(?:->|→|=>)\s*(.+)$" % _Q, re.M | re.I)


def side(text, last):
    """(the words, what stands behind them) of one side of a CHANGE line: quoted in any way, or not at all. The old
    words (`last` False) run to the last closing mark, the new ones to the first that ends them, so a remark behind
    the new words is no part of them."""
    text = text.strip().strip("*_").strip()
    close = CLOSES.get(text[:1])
    if not close:
        return text, ""
    ends = [m.start() for m in re.finditer("[%s]" % close, text) if m.start() > 0
            and not re.match(r"\w", text[m.start() + 1:m.start() + 2])]
    if not ends:
        return text[1:], ""
    at = ends[0] if last else ends[-1]
    return text[1:at], text[at + 1:].strip(" .;,*_")


def change_of(line):
    """(old words, new words, remark behind them) of what stands behind CHANGE:, or None where it names no two sides."""
    cut = ARROW.search(line)
    if not cut:
        return None
    old, _ = side(line[:cut.start()], False)
    new, remark = side(line[cut.end():], True)
    return (old, new, remark) if old or new else None


FORM_CONFIG = ROOT / "config" / "output_quality_form.json"
# Between two quoted words, under the Markdown reading: white space that may hold one line mark the quote left out.
MARKED_GAP = r"\s+(?:%s)?" % af.LINE_MARK


def markdown_quotes(path=None):
    """Whether quotes are read Markdown-aware (D-1491): config/output_quality_form.json `markdown_quotes`, "off" as
    shipped, read at call time; any other value, or an unreadable file, is refused."""
    try:
        value = json.loads(Path(path or FORM_CONFIG).read_text(encoding="utf-8")).get("markdown_quotes")
    except (OSError, ValueError) as exc:
        raise Refused("the quote form switch cannot be read: %s" % exc) from exc
    if value not in ("off", "on"):
        raise Refused("markdown_quotes is \"off\" or \"on\", not %r" % (value,))
    return value == "on"


INPUT_FORMS = ("plain", "marks")


def input_form(path=None):
    """The input form of NEW development sets (config/output_quality_form.json `input_form`), read at call time: "plain"
    as shipped (a document is its plain paragraphs), "marks" (each paragraph also carries the block kind of its source
    page: heading level, list item with its list and number, or paragraph; tools/tier0_markdown.py). Never applied to a
    frozen set. Any other value, or an unreadable file, is refused."""
    try:
        value = json.loads(Path(path or FORM_CONFIG).read_text(encoding="utf-8")).get("input_form", "plain")
    except (OSError, ValueError) as exc:
        raise Refused("the input form switch cannot be read: %s" % exc) from exc
    if value not in INPUT_FORMS:
        raise Refused("input_form is \"plain\" or \"marks\", not %r" % (value,))
    return value


def reply_rules(path=None):
    """Whether the reply rules of D-1535 act (config/output_quality_form.json `reply_rules`), read at call time: "off"
    for the frozen scoring of earlier runs, "on" for new runs; any other value, or an unreadable file, is refused. On: a
    change whose before and after are the same is dropped (`no_change_pair`), and a reason quoting words that stand in
    neither the document nor the proposed text is kept and flagged (`reason_quotes_absent`)."""
    try:
        value = json.loads(Path(path or FORM_CONFIG).read_text(encoding="utf-8")).get("reply_rules")
    except (OSError, ValueError) as exc:
        raise Refused("the reply rules switch cannot be read: %s" % exc) from exc
    if value not in ("on", "off"):
        raise Refused("reply_rules is \"off\" or \"on\", not %r" % (value,))
    return value == "on"


MEANING_CONFIG = ROOT / "config" / "tier0_meaning.json"


def negation_words(path=None):
    """(words, suffixes, number abbreviations) of config/tier0_meaning.json `negation`, lower case; no word is typed in code."""
    try:
        n = json.loads(Path(path or MEANING_CONFIG).read_text(encoding="utf-8"))["negation"]
        return (frozenset(w.casefold() for w in n["words"]), tuple(x.casefold() for x in n["suffixes"]),
                frozenset(w.casefold() for w in n.get("number_abbreviations", [])))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise Refused("the negation words cannot be read: %s" % exc) from exc


def negation_count(text, lists=None):
    """How many tokens of the text are a negation word of the config: one of its words, or ending in one of its suffixes.
    A number abbreviation (No. 5: the word, a full stop, a figure) is no negation."""
    words, suffixes, abbreviations = lists or negation_words()
    plain = flat(text).casefold()
    count = 0
    for m in re.finditer(r"\w+(?:['\u2019]\w+)*", plain):
        t = m.group(0)
        if not (t in words or t.endswith(suffixes)):
            continue
        if t in abbreviations and re.match(r"\.\s*\d", plain[m.end():]):
            continue
        count += 1
    return count


def negation_changed(old, new, lists=None):
    """D-1537: whether the words put in place of the old ones hold a different number of negation words. Two texts that
    differ only by apostrophes (dont, don't) are no change: the repair of a missing apostrophe moves no meaning."""
    lists = lists or negation_words()
    bare = lambda t: re.sub(r"['\u2019]", "", flat(t).casefold())  # noqa: E731
    if bare(old) == bare(new):
        return False
    return negation_count(old, lists) != negation_count(new, lists)


def words_of(text):
    return re.findall(r"\w+", flat(text).casefold())


def quotes_absent(reason, known):
    """Whether a reason quotes (text in quotation marks) a word that is in `known`, the words of the document and of the
    proposed text, in neither."""
    return any(w not in known for q in quoted(reason or "") for w in words_of(q))


def place_of(before, words, markdown=False):
    """(start, end) where the words stand in the document, once and never inside another word; (-1, -1) otherwise.
    `markdown`: a line mark at the start of the words is not looked for, and one may stand between two of them."""
    words = words.strip()
    if markdown:
        words = af.without_mark(words).strip()
    if not words:
        return -1, -1
    rule = (MARKED_GAP if markdown else r"\s+").join(re.escape(w) for w in words.split())
    if re.match(r"\w", words):
        rule = r"(?<!\w)" + rule
    if re.search(r"\w$", words):
        rule += r"(?!\w)"
    hits = [m.span() for m in re.finditer(rule, before)]
    return hits[0] if len(hits) == 1 else (-1, -1)


def only_a_change(text):
    """Whether a reason is nothing but words, an arrow and words: the change written again."""
    cut = ARROW.search(text)
    sides = [text[:cut.start()].strip(), text[cut.end():].strip(" .")] if cut else []
    return bool(cut) and all(x[:1] in CLOSES and x[-1:] in CLOSES[x[:1]] for x in sides)


def loose_of(prose, before):
    """What a reply says outside its lines: each point of a list, or else its free text; no heading, and none of the
    document's own words."""
    for rule in (CHANGE_LINE, REASON_LINE, NOTE_LINE, HEADING):
        prose = rule.sub("\n", prose)
    whole = flat(before).casefold()
    points = [" ".join(m.split()) for m in LISTED.findall(prose)] or [" ".join(" ".join(
        x for x in prose.splitlines() if flat(x).casefold() not in whole).split())]
    return [x for x in points if x]


def built(before, changes):
    """The document with every change that has a place, the first of two that overlap."""
    taken = []
    for c in changes:
        if c["start"] >= 0 and not any(overlap(c, k) for k in taken):
            taken.append(c)
    return apply(before, taken)


LABELLED = re.compile(r"^[^\w\n]*(?:\d+[.)][^\w\n]*)?(?:CHANGE|REASON|NOTE|ANSWER|QUOTE)\b", re.M | re.I)


def run_on(prose, m):
    """What stands behind CHANGE: up to the next labelled line, its line breaks kept: a quote that runs past its line."""
    nxt = LABELLED.search(prose, m.end())
    return prose[m.start(1):nxt.start() if nxt else len(prose)].rstrip()


def change_lines(prose, markdown=False):
    """([(at, (old, new, remark), match)] of the CHANGE lines read, [line] of those that give no new words (D-1490).
    `markdown`: a line that names no two sides is read on to the next labelled line (a quote across a line break)."""
    read, empty = [], []
    for m in CHANGE_LINE.finditer(prose):
        change = change_of(m.group(1)) or (change_of(run_on(prose, m)) if markdown else None)
        if change:
            read.append((m.start(), change, m))
        else:
            empty.append(m.group(0).strip())
    return read, empty


def placed_marked(before, old, new, markdown):
    """(start, end, new words) of a change: its place as quoted; under the Markdown reading, where the quote has no
    place, the place without line marks, and a mark the new words repeat is no part of them either."""
    start, end = place_of(before, old)
    if start < 0 and markdown:
        start, end = place_of(before, old, True)
        if start >= 0 and af.without_mark(old.strip()) != old.strip():
            new = af.without_mark(new.strip())
    return start, end, new


GIBBERISH, PARSER_FAILURE = "gibberish", "parser_failure"
PLAIN_REASON = {
    af.NO_NEW_WORDS: "its CHANGE lines quote words but give no new words to put in their place",
    "edit_without_text": "it says edit but gives no change with both the old and the new words",
    "answer_not_readable": "its ANSWER lines cannot be read as one answer",
    "no_answer_line": "it has no ANSWER line and no CHANGE line",
}


def salvage(before, raw, why, markdown=False):
    """What can still be read of a reply that cannot be read in full (D-1496): every CHANGE line with both sides
    (`changes`), every one that only quotes words (`flagged`, placed where they stand once), each with the REASON line
    behind it, one plain line saying why the reply was not read in full, and the raw reply kept. `kind` is "gibberish"
    only where nothing in it is labelled or quoted, by form alone; anything else is a parser failure."""
    text = raw if isinstance(raw, str) else ""
    marks = list(CHANGE_LINE.finditer(text))
    reasons = list(REASON_LINE.finditer(text))
    changes, flagged = [], []
    for n, m in enumerate(marks):
        stop = marks[n + 1].start() if n + 1 < len(marks) else len(text)
        reason = next((r.group(1).strip() for r in reasons if m.end() <= r.start() < stop), "")
        change = change_of(m.group(1)) or (change_of(run_on(text, m)) if markdown else None)
        if change:
            start, end, new = placed_marked(before, change[0], change[1], markdown)
            changes.append({"old": change[0], "new": new, "start": start, "end": end, "reason": reason})
        else:
            words = side(m.group(1), False)[0]
            start, end, _ = placed_marked(before, words, "", markdown)
            flagged.append({"words": words, "start": start, "end": end, "reason": reason})
    labelled = bool(LABELLED.search(text) or QUOTED.search(text))
    kind = PARSER_FAILURE if changes or flagged or labelled else GIBBERISH
    line = PLAIN_REASON.get(why, why or "it could not be read")
    if flagged:
        line += " (%d such lines, %d of them quoting words that stand once in the document)" % (
            len(flagged), sum(f["start"] >= 0 for f in flagged))
    return {"kind": kind, "why": why, "reason": "Not read in full: " + line + ".", "changes": changes, "flagged": flagged,
            "raw": raw}


def from_reply(oid, before, raw, inputs=None, markdown=None, rules=None):
    """(output, why not) of one reply, its ANSWER and <text> read by the scorer's own reader. With no <text> the CHANGE
    lines are the edit: `text_built` says that Python built the text. A CHANGE line that gives no new words is no edit:
    counted in `unread`, and a reply left with nothing to read is refused under that reason. `markdown`: the
    Markdown-aware quote reading (markdown_quotes(), off as shipped, when not given). `rules`: the reply rules of
    D-1535 (reply_rules(), when not given): the output's `reply_rules` says which switch it was read under and the three
    counts; `flagged_no_new_words` (the lines of `unread`) is counted under either switch."""
    markdown = markdown_quotes() if markdown is None else markdown
    rules = reply_rules() if rules is None else rules
    met = {"switch": "on" if rules else "off", "no_change_pair": 0, "reason_quotes_absent": [], "flagged_no_new_words": 0,
           "negation_changed": []}
    said = alike.read_reply(raw, before)
    if said["why"] == "no_answer_line" and BARE.search(raw):
        said = alike.read_reply(raw + "\nANSWER: no change", before)
    if said["answer"] == alike.FAILURE and said["why"] not in SOFT:
        return None, said["why"]
    prose = said["prose"]
    out = {"schema": SCHEMA, "id": oid, "before": before, "proposed": None, "inputs": dict(inputs or {}),
           "changes": [], "comments": [], "reasons": []}
    read, empty = change_lines(prose, markdown)
    if empty:
        out["unread"] = {af.NO_NEW_WORDS: len(empty)}
        met["flagged_no_new_words"] = len(empty)
    lines = sorted(read + [(m.start(), None, m) for m in REASON_LINE.finditer(prose)], key=lambda x: x[0])
    last, remarks = None, {}
    for _at, change, m in lines:
        if change:
            start, end, new = placed_marked(before, change[0], change[1], markdown)
            if rules and flat(change[0]) == flat(new):      # D-1535: the same words on both sides is no change
                met["no_change_pair"] += 1
                last = None
                continue
            last = "c%d" % (len(out["changes"]) + 1)
            # The place's own spelling (a line break in the document), so that only a wrong place fails `placed`.
            out["changes"].append({"id": last, "start": start, "end": end, "old": before[start:end] if start >= 0 else change[0],
                                   "new": new})
            if change[2]:
                remarks[last] = change[2]
        else:
            text = m.group(1).strip()
            out["reasons"].append({"id": "r%d" % (len(out["reasons"]) + 1), "text": "" if only_a_change(text) else text,
                                   "changes": [last] if last else []})
    given = {i for r in out["reasons"] for i in r["changes"]}
    for cid, remark in remarks.items():     # the reason, where it stands on the change's own line
        if cid not in given:
            out["reasons"].append({"id": "r%d" % (len(out["reasons"]) + 1), "text": remark, "changes": [cid]})
    for m in NOTE_LINE.finditer(prose):
        start, end, _ = placed_marked(before, m.group(1), "", markdown)
        out["comments"].append({"id": "n%d" % (len(out["comments"]) + 1), "start": start, "end": end,
                                "text": m.group(2).strip()})
    applied = apply(before, out["changes"])
    if out["changes"] and "<text>" not in raw.lower():
        out.update(proposed=built(before, out["changes"]), text_built=True)
    elif said["answer"] == alike.FAILURE:
        return None, af.NO_NEW_WORDS if empty else said["why"]
    else:
        after = said["text"] if said["text"] is not None else before
        # White space aside: a reply's line breaks are not a change.
        out["proposed"] = applied if applied is not None and alike.same(applied, after) else after
    if out["changes"]:
        loose = loose_of(prose, before)
        if len(loose) == len(out["changes"]) == 1 and not any(r["text"] for r in out["reasons"]):
            out["reasons"] = [{"id": "r1", "text": loose[0], "changes": [out["changes"][0]["id"]]}]
        else:
            out["loose"] = loose
    else:
        # No CHANGE line: Python's word diff of what it rewrote, and its reasons name no change.
        out["changes"] = diff_changes(before, out["proposed"])
        out["links_stated"] = False
        out["reasons"] = [dict(r, changes=[]) for r in out["reasons"]] or (
            [{"id": "r1", "text": prose, "changes": []}] if prose else [])
    if rules:
        known = set(words_of(before)) | set(words_of(out["proposed"] or ""))
        met["reason_quotes_absent"] = [r["id"] for r in out["reasons"] if quotes_absent(r["text"], known)]
        lists = negation_words()
        met["negation_changed"] = [c["id"] for c in out["changes"] if negation_changed(c["old"], c["new"], lists)]    # D-1537
    out["reply_rules"] = met
    quotes = [v.strip().strip("\"'“”«»") for k, v in said["labels"] if k == "quote" and v.strip()]
    if quotes and out["reasons"]:
        out["reasons"][0]["quotes"] = quotes
    return check_output(out), None


# ---- a real .docx -----------------------------------------------------------------------------------------------

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
INS, DEL = {W + "ins", W + "moveTo"}, {W + "del", W + "moveFrom"}
PLAIN = {W + "tab": "\t", W + "br": "\n", W + "cr": "\n", W + "noBreakHyphen": "-"}
SKIP = {W + "pPr", W + "rPr", W + "tblPr", W + "trPr", W + "tcPr", W + "sectPr", W + "txbxContent",
        "{http://schemas.openxmlformats.org/markup-compatibility/2006}Fallback"}
REVISION = INS | DEL
FORMAT = {W + x for x in ("rPrChange", "pPrChange", "sectPrChange", "tblPrChange", "trPrChange", "tcPrChange")}


def _xml(data):
    from lxml import etree
    return etree.fromstring(data, etree.XMLParser(resolve_entities=False, no_network=True))


class _Docx:
    """The body walked once: pieces [text, keep | ins | del | both, revision number] in order, and where each comment
    begins and ends."""

    def __init__(self, path):
        with zipfile.ZipFile(path) as z:
            names = set(z.namelist())
            body = _xml(z.read("word/document.xml"))
            notes = _xml(z.read("word/comments.xml")) if "word/comments.xml" in names else []
            elsewhere = sum(len([e for e in _xml(z.read(n)).iter() if e.tag in REVISION]) for n in names
                            if re.fullmatch(r"word/(header|footer|footnotes|endnotes)\d*\.xml", n))
        self.pieces, self.opened, self.closed, self.referred = [], {}, {}, set()
        self.unread = {"revisions_outside_the_body": elsewhere,
                       "formatting_revisions": sum(e.tag in FORMAT for e in body.iter()),
                       "table_row_revisions": sum(len([c for c in e if c.tag in REVISION]) for e in body.iter(W + "trPr")),
                       "text_boxes": len(list(body.iter(W + "txbxContent")))}
        self.texts = {c.get(W + "id"): "\n".join("".join(t.text or "" for t in p.iter(W + "t")) for p in c.iter(W + "p"))
                      for c in notes if c.tag == W + "comment"}
        self._walk(body, "keep")

    def _walk(self, e, state):
        if not isinstance(e.tag, str) or e.tag in SKIP:
            return
        if e.tag in (W + "t", W + "delText"):
            self.pieces.append((e.text or "", state))
            return
        if e.tag in PLAIN:
            self.pieces.append((PLAIN[e.tag], state))
            return
        if e.tag == W + "commentRangeStart":
            self.opened[e.get(W + "id")] = len(self.pieces)
        elif e.tag == W + "commentRangeEnd":
            self.closed[e.get(W + "id")] = len(self.pieces)
        elif e.tag == W + "commentReference":
            self.referred.add(e.get(W + "id"))
        own = "ins" if e.tag in INS else "del" if e.tag in DEL else None
        inner = own if own and state == "keep" else "both" if own and own != state else state
        at = len(self.pieces)
        for c in e:
            self._walk(c, inner)
        if own and not any(t for t, _s in self.pieces[at:]):
            self.pieces.append(("", inner))     # a revision that holds nothing
        if e.tag == W + "p":
            mark = e.find(W + "pPr/" + W + "rPr")
            kinds = {"ins" if c.tag in INS else "del" for c in mark if c.tag in REVISION} if mark is not None else set()
            self.pieces.append(("\n", "both" if len(kinds) > 1 else kinds.pop() if kinds else state))


def read_docx(path, oid=None, *, original=None, proposed=None, inputs=None, frame=False):
    """One output from a real .docx. `original`: the document's text before (text_of reads one from a .docx)."""
    d = _Docx(path)
    before, after, changes, run = "", "", [], None
    place, owner, both, vacant = [], {}, set(), set()
    for n, (text, state) in enumerate(d.pieces):
        place.append(len(before))
        if state == "keep":
            if text:
                run = None
        else:
            if run is None or not text:
                # An empty revision is a change of its own, whatever stands beside it.
                fresh = {"id": "c%d" % (len(changes) + 1), "start": len(before), "end": len(before), "old": "", "new": ""}
                changes.append(fresh)
                if text:
                    run = fresh
                else:
                    vacant.add(fresh["id"])
            mine = run if text else changes[-1]
            owner[n] = mine["id"]
            if state == "both":
                both.add(mine["id"])     # struck out inside another's insertion: two claims on one text
            else:
                mine["old" if state == "del" else "new"] += text
        before += text if state in ("keep", "del") else ""
        after += text if state in ("keep", "ins") else ""
        if run:
            run["end"] = len(before)
    place.append(len(before))
    comments, reasons = [], []
    for cid in sorted(set(d.texts) | set(d.opened) | d.referred, key=str):
        text = d.texts.get(cid, "")
        good = cid in d.opened and cid in d.closed and cid in d.referred and d.opened[cid] <= d.closed[cid]
        a, b = (d.opened[cid], d.closed[cid]) if good else (0, 0)
        comments.append({"id": "k" + cid, "start": place[a] if good else -1, "end": place[b] if good else -1, "text": text})
        on = list(dict.fromkeys(owner[n] for n in range(a, b) if n in owner))
        if on:
            reasons.append({"id": "k" + cid + "r", "text": text, "changes": on})
    # Two claims on one text: said as a second change on the same place, so the overlap check counts it.
    changes += [dict(c, id=c["id"] + "+") for c in changes if c["id"] in both]
    unread = {k: v for k, v in d.unread.items() if v}
    o = {"schema": SCHEMA, "id": oid or Path(path).name, "before": before, "proposed": proposed,
         "inputs": dict(inputs or {}), "changes": changes, "comments": comments, "reasons": reasons,
         "rejected": before, "accepted": after, "unread": unread}
    at = framed(before, original) if frame and original is not None else None
    if original is None:
        unread["original"] = "not given"
    elif at:
        s, e = at
        kept = [c for c in changes if s <= c["start"] and c["end"] <= e]
        if len(kept) < len(changes):
            unread["changes_outside_the_original"] = len(changes) - len(kept)
        inside = {c["id"] for c in kept}

        def shift(c):
            return dict(c, start=c["start"] - s, end=min(c["end"], e) - s) if c["start"] >= 0 else c
        o.update(before=before[s:e], rejected=before[s:e], changes=[shift(c) for c in kept], accepted=None,
                 comments=[shift(c) for c in comments if c["start"] < 0 or s <= c["start"] <= e],
                 reasons=[dict(r, changes=[i for i in r["changes"] if i in inside]) for r in reasons
                          if any(i in inside for i in r["changes"])])
    elif not same_lines(before, original):
        o["before"] = original
    return check_output(o)


def framed(text, original):
    """Where the original's lines stand, whole and in order, inside a longer text; None where they do not."""
    want = [x for x in original.split("\n") if x.strip()]
    rows = [(m.group(), m.start(), m.end()) for m in re.finditer(r"[^\n]+", text) if m.group().strip()]
    have = [r[0] for r in rows]
    for i in range(len(have) - len(want) + 1 if want else 0):
        if have[i:i + len(want)] == want:
            return rows[i][1], rows[i + len(want) - 1][2]
    return None


def text_of(path):
    """The text of an original: a .docx with no revision left in it, or a text file."""
    path = Path(path)
    if path.suffix.lower() != ".docx":
        return path.read_text(encoding="utf-8")
    d = _Docx(path)
    if any(s != "keep" for _t, s in d.pieces):
        raise Refused("the original itself holds tracked changes")
    return "".join(t for t, _s in d.pieces)


def lines(rep):
    out = ["%s: %d of %d%s" % (k, v["passed"], v["of"],
                               ", %d outputs not scoreable" % v["not_scoreable"] if v["not_scoreable"] else "")
           for k, v in rep.items() if k in SCORED]
    return out + ["reported only, wide changes: %d of %d" % (rep["width"]["wide"], rep["width"]["of"])]


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = p.add_subparsers(dest="command", required=True)
    j, d = sub.add_parser("json"), sub.add_parser("docx")
    j.add_argument("--output", type=Path, action="append", required=True)
    d.add_argument("--marked", type=Path, required=True)
    d.add_argument("--original", type=Path)
    d.add_argument("--proposed", type=Path)
    d.add_argument("--frame", action="store_true")
    for s in (j, d):
        s.add_argument("--out", type=Path, required=True)
    a = p.parse_args(argv)
    try:
        if a.out.exists():
            raise Refused("the output file exists: %s" % a.out.name)
        if a.command == "json":
            outputs = [check_output(json.loads(x.read_text(encoding="utf-8"))) for x in a.output]
        else:
            outputs = [read_docx(a.marked, original=text_of(a.original) if a.original else None, frame=a.frame,
                                 proposed=text_of(a.proposed) if a.proposed else None)]
        each = [{"id": o["id"], "checks": measure(o), "unread": o.get("unread") or {}} for o in outputs]
        rep = pooled([e["checks"] for e in each])
        a.out.write_text(json.dumps({"schema": REPORT_SCHEMA, "checks": rep, "outputs": each}, indent=1,
                                    ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
        alike.say("\n".join(lines(rep)))
        return 0
    except (OSError, ValueError, KeyError, zipfile.BadZipFile) as exc:
        alike.say("refused: %s" % exc)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
