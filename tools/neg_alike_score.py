#!/usr/bin/env python3
"""Negotiation advice scored alike for every arm (lane C of the beta, entry G-20261211-1325). It stands beside
tools/score_neg_advisor.py and tools/score_negotiation.py, edits neither, and recomputes no figure of theirs.

    py -3.12 -X utf8 tools/neg_alike_score.py pack  --items ITEMS.jsonl --arm ARM.json [--arm ...] --seed S --out PACK.jsonl
    py -3.12 -X utf8 tools/neg_alike_score.py score --items ITEMS.jsonl --arm ARM.json [--arm ...]
        [--verdicts VERDICTS.json --seed S] --out REPORT.json

No model is called and no reader is run.

ITEMS    one JSON object a line, as tools/neg_real_data/build_triplets.py writes them. A row is scored when its
         label is settled (edit or no-change), it is not barred from training, an amendment was proposed (a debate
         that a clause stand part proposes nothing), there is text before and after (a new clause has none to edit)
         and its label agrees with its two texts. Every other row is left out of every arm alike and counted under
         its reason. A row that does not say one of these things is taken as scoreable on it.
ARM      {"schema": "neg-alike-arm-v1", "arm", "model", "model_family", "retrieval": "on" | "off",
          "without_retrieval_of": the arm this one repeats without retrieval (only with retrieval off),
          "steps": [every step between the model and this file, in order, retries included; [] for none],
          "rows": [{"id", "raw": the model's reply as it wrote it}]}
REPLY    free text, and in it
             ANSWER: edit | no change | not sure
         and for an edit the whole new clause between <text> and </text>. Everything else is the prose a person
         reads. The label lines of any arm (CONFLICT:, STANCE:, QUOTE:) are no sentences; what stands behind
         them is checked by its own rule.

1. EVERY ARM ALIKE. The scorer reads the raw reply itself, through one function that is never told which arm it
   reads. Two arms whose declared steps differ are refused (exit 3), and so is a row that holds anything but the
   raw reply (a field Python already set, removed or filled). A refusal names the arm and the step and no figure is
   written. A missing or unreadable answer counts as wrong in every arm (rule 20) and is counted by reason. A raw
   reply edited by a step nobody declared cannot be seen from here.

2. LANGUAGE AND LOGIC APART, never one number. `language` is Python reading the form of the prose: is it made of
   whole, readable sentences? A grammatical sentence that means nothing passes it; the count of different proses
   beside it shows a stock sentence. A label holds a few words, a quote must stand in the item's record where the
   item holds one, and a reply with no readable answer is not well formed. `logic` is whether the advice
   fits the item, and comes only from recorded readers' verdicts:
   {"schema": "neg-alike-verdicts-v1", "instructions_sha256", "readers": [{"id", "family"}],
    "verdicts": [{"row", "answer_sha256", "reader", "fits": "yes" | "no", "why": optional}]}
   `pack` writes the blind rows: the earlier text, what was said and what was proposed, with no arm, label, later
   text, decision, role, sponsor or speaker's name, and without the paragraphs the data marks as telling the outcome.
   The words of a speech may still give its side away. At least two readers, the same readers on
   every row of every arm, one verdict each, on the exact text read; they must all say yes, a split is no. Without
   verdicts the logic figure is stated as missing.

3. ONLY THE CHANGE IS SCORED. Edit F1 over whitespace words, case kept: the edits from `before` to the arm's text
   against the edits from `before` to `after`. A deleted word counts by its place; an inserted word counts by its
   place and order. Copying the clause earns 0. Edit F1 and not Excision Score (arXiv 2510.21537): the paper's text
   does not settle its SARI counts, its 0/0 cases (frequent in short clauses) or the n-grams that span a cut, so a
   version built from the paper alone could differ from the authors' and still carry their name.

4. FLOORS beside every figure: the input copied unchanged, an edit to every item (the text and one word more), both
   scored by the arms' own function, and the same model without retrieval. A floor that was not run is printed as
   MISSING. The leading figures are `balanced` and the edit F1: each floor gets 0.5 and about 0.

5. "NO CHANGE" IS AN ANSWER: right when the record says nothing changed, wrong when it did. It is a claim that can
   be wrong. "Not sure" is an abstention: it claims nothing and is never right here. This replaces, for this score
   only, the justified abstention bonus of rule 31 (D-1310), which is neither computed nor printed. The plain share
   right follows the mix of the set (always "no change" or always "edit" may score high), so it is printed after the
   leading figures beside the better floor's. `balanced` is the mean of the shares right on changed and on unchanged
   items; the report says how far one row of each moves it, and how many different changes the rows hold.

No interval is given: items of one document are not independent, and the resampling unit is not declared yet.

Exit 0 scored or packed, 2 an input refused, 3 arms not treated alike.
"""
from __future__ import annotations

import argparse
import difflib
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import pairing_map  # noqa: E402
import sentence_split  # noqa: E402

ARM_SCHEMA = "neg-alike-arm-v1"
VERDICT_SCHEMA = "neg-alike-verdicts-v1"
REPORT_SCHEMA = "neg-alike-report-v1"
EXIT_INPUT, EXIT_UNALIKE = 2, 3
COPY_FLOOR = "floor: input copied unchanged"
EDIT_FLOOR = "floor: an edit to every item"
CHANGED, UNCHANGED = "edit", "no-change"
LEFT_OUT = ("deferred", "uncertain")
EDIT, NO_CHANGE, NOT_SURE, FAILURE = "edit", "no_change", "not_sure", "failure"
# The answer words, after the one tokeniser. A form outside the list is a format failure, never guessed at.
ANSWERS = {"edit": EDIT, "change": EDIT, "no change": NO_CHANGE, "no change needed": NO_CHANGE,
           "not sure": NOT_SURE, "unsure": NOT_SURE}
ARM_FIELDS = {"schema", "arm", "model", "model_family", "retrieval", "without_retrieval_of", "steps", "rows"}
ROW_FIELDS = {"id", "raw"}
MIN_READERS = 2
NO_CHANGE_NOTE = ('"No change" is an answer: right when the record shows no change, wrong when it shows one. '
                  '"Not sure" is an abstention: it claims nothing and is never right here. Rule 31\'s abstention '
                  "bonus is not part of this score.")
NO_INTERVAL = "no interval: items of one document are not independent and the resampling unit is not declared yet"
_ANSWER_LINE = re.compile(r"(?im)^[^\w\n]*(?:\d+[.)][^\w\n]*)?answer[^\w\n]*:(.*)$")
_LABEL_LINE = re.compile(r"(?im)^[^\w\n]*(?:\d+[.)][^\w\n]*)?(?:answer|conflict|stance|quote)[^\w\n]*:.*$")
_OTHER_LABEL = re.compile(r"(?im)^[^\w\n]*(?:\d+[.)][^\w\n]*)?(conflict|stance|quote)[^\w\n]*:(.*)$")
LABEL_WORDS = 3         # the most words a CONFLICT or STANCE label holds
HEADING_WORDS = 8       # a longer "heading" is read as prose
_TEXT = re.compile(r"(?is)<text>(.*?)</text>")
_LIST_MARK = re.compile(r"^\s*(?:[-*•#>]+|\d+[.)])\s+")


class Refused(Exception):
    def __init__(self, message, code=EXIT_INPUT):
        super().__init__(message)
        self.code = code


def sha(text):
    return hashlib.sha256(text.encode("utf-8", "surrogatepass")).hexdigest()


def same(a, b):
    """Two texts with the same words in the same order, white space aside."""
    return a.split() == b.split()


def share(n, d):
    return n / d if d else None


# ---- inputs -----------------------------------------------------------------------------------------------------

def left_out_reason(r):
    """Why a row is not scored, or None (the module docstring's rule)."""
    if r["label"] in LEFT_OUT:
        return "its label is %s" % r["label"]
    if isinstance(r.get("training"), dict) and r["training"].get("allowed") is not True:
        return "barred from training"
    if r.get("question") == "stand part" or r.get("amendments") == []:
        return "nothing was proposed"
    if not r["before"].strip() or not r["after"].strip():
        return "no text to edit"
    if same(r["before"], r["after"]) == (r["label"] == CHANGED):
        return "its label and its two texts disagree"
    return None


def check_items(rows):
    """({id: scored item}, {reason: rows left out}); refused on a row that cannot be read as one."""
    items, left_out, seen = {}, Counter(), set()
    for r in rows:
        if not isinstance(r, dict):
            raise Refused("an item is not an object")
        i = r.get("id")
        if not isinstance(i, str) or not i or i in seen:
            raise Refused("an item has no id, or an id twice: %r" % (i,))
        seen.add(i)
        if r.get("label") not in (CHANGED, UNCHANGED, *LEFT_OUT):
            raise Refused("item %s: label %r is not declared" % (i, r.get("label")))
        if r["label"] not in LEFT_OUT and not all(isinstance(r.get(f), str) for f in ("before", "after")):
            raise Refused("item %s: before and after must be texts" % i)
        why = left_out_reason(r)
        if why:
            left_out[why] += 1
        else:
            items[i] = r
    if not items:
        raise Refused("no item can be scored; left out: %s" % (dict(left_out) or "none"))
    return items, dict(left_out)


def changes(items):
    """Rows beside different changes, and the changed rows that also hold other amendments' edits."""
    out = {}
    for label in (CHANGED, UNCHANGED):
        rows = [r for r in items.values() if r["label"] == label]
        out[label] = {"rows": len(rows), "different": len({(" ".join(r["before"].split()), " ".join(r["after"].split()))
                                                           for r in rows})}
    out["edit_rows_also_changed_by_others"] = sum(
        r["label"] == CHANGED and r.get("other_amendments_also_changed_the_text") is True for r in items.values())
    return out


def processed_fields(row):
    """The fields of an arm's row beside the raw reply: each is a step already applied to this arm."""
    return sorted(set(row) - ROW_FIELDS)


def check_arm(arm, known_ids):
    """{id: raw reply or None} of one arm file; refused when it is malformed or its rows were already processed."""
    if not isinstance(arm, dict) or arm.get("schema") != ARM_SCHEMA:
        raise Refused("an arm file is not a %s" % ARM_SCHEMA)
    name = arm.get("arm")
    if not isinstance(name, str) or not name or name in (COPY_FLOOR, EDIT_FLOOR):
        raise Refused("an arm has no name, or the floor's")
    extra = sorted(set(arm) - ARM_FIELDS)
    if extra:
        raise Refused("arm %s: undeclared fields %s" % (name, ", ".join(extra)))
    for f in ("model", "model_family"):
        if not isinstance(arm.get(f), str) or not arm[f]:
            raise Refused("arm %s: %s is missing" % (name, f))
    if arm.get("retrieval") not in ("on", "off"):
        raise Refused("arm %s: retrieval must be on or off" % name)
    if not isinstance(arm.get("without_retrieval_of"), (str, type(None))):
        raise Refused("arm %s: without_retrieval_of is not a name" % name)
    if arm.get("without_retrieval_of") and arm["retrieval"] != "off":
        raise Refused("arm %s: it stands for a run without retrieval and used it" % name)
    if not isinstance(arm.get("steps"), list) or not all(isinstance(s, str) and s for s in arm["steps"]):
        raise Refused("arm %s: its steps after the model are not declared ([] for none)" % name)
    if not isinstance(arm.get("rows"), list) or not all(isinstance(r, dict) and isinstance(r.get("id"), str)
                                                        for r in arm["rows"]):
        raise Refused("arm %s: its rows are not a list of objects with an id" % name)
    out = {}
    for row in arm["rows"]:
        done = processed_fields(row)
        if done:
            raise Refused("arm %s: a row holds %s beside the raw reply, so a step was already applied to this arm"
                          % (name, ", ".join(done)), EXIT_UNALIKE)
        if row["id"] not in known_ids or row["id"] in out:
            raise Refused("arm %s: a row of an unknown item, or an item twice: %r" % (name, row.get("id")))
        if row.get("raw") is not None and not isinstance(row["raw"], str):
            raise Refused("arm %s: a reply is not the text the model wrote" % name, EXIT_UNALIKE)
        out[row["id"]] = row.get("raw")
    return out


def check_alike(arms):
    """Every arm's declared steps are the same list, or the comparison is refused naming the arm and its steps."""
    if all(a["steps"] == arms[0]["steps"] for a in arms):
        return
    common = set.intersection(*(set(a["steps"]) for a in arms))
    odd = ["%s: %s" % (a["arm"], ", ".join(s for s in a["steps"] if s not in common))
           for a in arms if set(a["steps"]) - common]
    raise Refused("arms not treated alike, no figure written. Steps the others did not get: "
                  + ("; ".join(odd) or "the same steps in another order or number"), EXIT_UNALIKE)


# ---- one reply, read without knowing its arm ------------------------------------------------------------------

def read_reply(raw, before):
    """{answer, text, prose, labels, why} of one raw reply. An answer that cannot be read is a failure with its reason."""
    out = {"answer": FAILURE, "text": None, "prose": "", "labels": [], "why": None}
    if raw is None:
        return dict(out, why="missing")
    blocks = _TEXT.findall(raw)
    rest = _TEXT.sub("\n", raw)
    said = {ANSWERS.get(" ".join(pairing_map.words(v, join_hyphens=False))) for v in _ANSWER_LINE.findall(rest)}
    out["prose"] = _LABEL_LINE.sub("", rest).strip()
    out["labels"] = [(k.lower(), v) for k, v in _OTHER_LABEL.findall(rest)]
    if not raw.strip():
        return dict(out, why="empty")
    if "<text>" in rest.lower() or "</text>" in rest.lower():
        return dict(out, why="text_not_closed")
    if len(blocks) > 1:
        return dict(out, why="several_texts")
    if not said:
        return dict(out, why="no_answer_line")
    if len(said) > 1 or None in said:
        return dict(out, why="answer_not_readable")
    answer = said.pop()
    text = (blocks[0].strip() if blocks else "") or None
    if answer == EDIT and text is None:
        return dict(out, why="edit_without_text")
    if answer == NO_CHANGE and text is not None and not same(text, before):
        return dict(out, why="no_change_with_another_text")
    if answer == EDIT and same(text, before):
        # It says edit and changes nothing: what stands on the page decides.
        return dict(out, answer=NO_CHANGE, why="edit_that_changes_nothing")
    return dict(out, answer=answer, text=text if answer == EDIT else None)


def decision_right(label, answer):
    """"No change" is right on an unchanged item and wrong on a changed one; an abstention is never right."""
    return answer == (EDIT if label == CHANGED else NO_CHANGE)


# ---- only what changed ------------------------------------------------------------------------------------------

def edits(before, after):
    """(deleted word places, {place: inserted words}): the word edits that turn `before` into `after`. A place is
    the last kept word of `before` in front of the inserted words (-1 at the start)."""
    a, b = before.split(), after.split()
    deleted, inserted, kept = set(), {}, -1
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == "equal":
            kept = i2 - 1
            continue
        deleted.update(range(i1, i2))
        if j2 > j1:
            inserted.setdefault(kept, []).extend(b[j1:j2])
    return deleted, inserted


def edit_size(e):
    return len(e[0]) + sum(len(w) for w in e[1].values())


def edit_hits(want, got):
    """How many word edits the two share: the same word deleted, or the same word inserted in the same place and
    order."""
    hits = len(want[0] & got[0])
    for place, words in want[1].items():
        match = difflib.SequenceMatcher(None, words, got[1].get(place, []), autojunk=False)
        hits += sum(m.size for m in match.get_matching_blocks())
    return hits


def f1(hits, want, got):
    return 2 * hits / (want + got) if want + got else None


# ---- the form of the prose --------------------------------------------------------------------------------------

def sentences(text):
    cuts = [0, *sentence_split.ends(text), len(text)]
    return [text[a:b].strip() for a, b in zip(cuts, cuts[1:]) if text[a:b].strip()]


def paragraphs(prose):
    """[(text, True for a heading)]: the prose's paragraphs, list entries and headings, each on one line, its mark
    set aside. A heading is a short line marked as one (#, or bold from end to end)."""
    out, joined = [], False
    for line in prose.splitlines():
        mark, body = _LIST_MARK.match(line), _LIST_MARK.sub("", line).strip()
        heading = bool(re.match(r"\s*#+\s|\s*(?:\*\*|__).+(?:\*\*|__):?\s*$", line)) \
            and len(pairing_map.words(body)) <= HEADING_WORDS
        if body and joined and not mark and not heading:
            out[-1] = (out[-1][0] + " " + body, False)
        elif body:
            out.append((body, heading))
        joined = bool(body) and not heading
    return out


def word_faults(s):
    """What is wrong inside a line, whether or not it is a sentence."""
    words, faults = pairing_map.words(s), []
    if re.search(r"\s[,;.:!?](?:\s|$)", s):
        faults.append("stray_mark")
    top = max(Counter(words).values(), default=0)
    if any(a == b == c for a, b, c in zip(words, words[1:], words[2:])) or (top >= 4 and top > 0.3 * len(words)):
        faults.append("repeated_word")
    return faults


def mark_faults(s):
    """Marks opened and not closed, or a character that was lost."""
    if "\ufffd" in s or any(s.count(o) != s.count(c) for o, c in ("()", "[]", "\u201c\u201d")) or s.count('"') % 2:
        return ["broken_marks"]
    return []


def sentence_faults(s):
    """Why one sentence does not begin and end as one, by its form alone (no word is read for meaning)."""
    faults = []
    if next((c for c in s if c.isalnum()), "").islower():
        faults.append("starts_small")
    last = s.rstrip("\"')]*_\u201d\u2019\u00bb")[-1:]
    if last != ":" and last not in sentence_split.terminators():
        faults.append("no_end_mark")
    return faults


def language_faults(prose):
    """The faults of a reply's prose; none means it is made of well-formed sentences, at least one of three words."""
    faults, every = set(), []
    for para, heading in paragraphs(prose):
        faults.update(mark_faults(para))    # of the whole paragraph: a quotation may run over two sentences
        if heading:
            faults.update(word_faults(para))
            continue
        for s in sentences(para):
            every.append(s)
            faults.update(word_faults(s) + sentence_faults(s))
    if not every:
        return sorted(faults | {"no_prose"})
    if all(sentence_split.size(s) < 3 for s in every):
        faults.add("too_short")
    if max(Counter(tuple(pairing_map.words(s)) for s in every).values()) >= 3:
        faults.add("repeated_sentence")
    return sorted(faults)


def label_faults(labels, item):
    """The faults behind the label lines: a label longer than a label, and a quote that is not in the item's record.
    An item that holds no record cannot show it: its quotes are checked as words alone."""
    faults = set()
    record = [item["before"]] + [t for x in record_of(item).values() for e in x for t in e.values() if isinstance(t, str)]
    record = [" %s " % " ".join(pairing_map.words(t)) for t in record]
    for name, value in labels:
        words = pairing_map.words(value)
        if name != "quote":
            if len(words) > LABEL_WORDS:
                faults.add("text_behind_a_label")
        elif words and words != ["not", "sure"]:
            if "speeches" in item or "amendments" in item:
                if not any(" %s " % " ".join(words) in t for t in record):
                    faults.add("quote_not_in_record")   # Python compares copied words, never a meaning
            else:
                faults.update(word_faults(value) + mark_faults(value))
    return faults


# ---- the readers' verdicts --------------------------------------------------------------------------------------

def blind_row(seed, arm, item_id):
    return sha("\0".join((seed, arm, item_id)))[:16]


def _list(value):
    return value if isinstance(value, list) else []


def record_of(item):
    """What a reader may see of an item beside its earlier text: the words said and the words proposed. Named field by
    field, so nothing the data adds later can slip in. A paragraph holding a phrase the data says still tells the
    outcome is kept out, and every paragraph when the data does not say which phrase."""
    told = item.get("outcome_heard_in_speeches")
    proof = item.get("provenance") if isinstance(item.get("provenance"), dict) else {}
    phrases = [p.lower() for p in _list(proof.get("outcome_phrases_left")) if isinstance(p, str)]
    said, people = [], {}
    for s in _list(item.get("speeches")):
        if not isinstance(s, dict) or not isinstance(s.get("text"), str):
            continue
        parts = [p for p in s["text"].split("\n\n")
                 if not told or (phrases and not any(x in p.lower() for x in phrases))]
        if parts:
            who = people.setdefault(str(s.get("speaker")), "Speaker %d" % (len(people) + 1))
            said.append({"speaker": who, "text": "\n\n".join(parts)})
    proposed = [{f: a[f] for f in ("where", "text") if isinstance(a.get(f), str)}
                for a in _list(item.get("amendments")) if isinstance(a, dict)]
    return {"said": said, "proposed": proposed}


def blind_pack(items, replies, seed):
    """The rows readers see, in an order the seed hides. `record_of` and the earlier text, and the raw reply."""
    rows = []
    for arm, raws in replies.items():
        for i, item in items.items():
            if read_reply(raws.get(i), item["before"])["answer"] != FAILURE:
                rows.append({"row": blind_row(seed, arm, i), "before": item["before"], "record": record_of(item),
                             "answer": raws[i], "answer_sha256": sha(raws[i])})
    return sorted(rows, key=lambda r: r["row"])


def check_verdicts(value, expected):
    """{blind row: {reader: yes or no}}. `expected` is {blind row: answer sha256} over every arm."""
    if not isinstance(value, dict) or value.get("schema") != VERDICT_SCHEMA:
        raise Refused("the verdicts are not a %s" % VERDICT_SCHEMA)
    if not re.fullmatch(r"[0-9a-f]{64}", str(value.get("instructions_sha256"))):
        raise Refused("the verdicts do not name the one instruction text every reader had")
    for f in ("readers", "verdicts"):
        if not isinstance(value.get(f), list) or not all(isinstance(x, dict) for x in value[f]):
            raise Refused("the verdicts' %s are not a list of objects" % f)
    if not all(isinstance(r.get(f), str) and r[f] for r in value["readers"] for f in ("id", "family")):
        raise Refused("a reader's name or model family is not given")
    readers = [r["id"] for r in value["readers"]]
    if len(set(readers)) < MIN_READERS or len(set(readers)) != len(readers):
        raise Refused("at least %d different readers are needed" % MIN_READERS)
    out = {row: {} for row in expected}
    for v in value["verdicts"]:
        row, reader = v.get("row"), v.get("reader")
        if not isinstance(row, str) or row not in expected or reader not in readers:
            raise Refused("a verdict on an unknown row, or by an unknown reader: %s, %s" % (row, reader))
        check_text_read(v, expected[row])
        if v.get("fits") not in ("yes", "no"):
            raise Refused("a verdict is neither yes nor no: %s" % row)
        if reader in out[row]:
            raise Refused("two verdicts of one reader on one row: %s, %s" % (row, reader))
        out[row][reader] = v["fits"]
    require_every_reader(out, readers)
    return out


def check_text_read(verdict, answer_sha256):
    if verdict.get("answer_sha256") != answer_sha256:
        raise Refused("a verdict on another text than the arm's answer: %s" % verdict.get("row"))


def require_every_reader(out, readers):
    short = [row for row, said in out.items() if set(said) != set(readers)]
    if short:
        raise Refused("%d rows were not read by every reader: every arm is read alike" % len(short))


def fits(said):
    """The readers' one answer: yes only when all say yes."""
    return all(v == "yes" for v in said.values())


def logic_block(items, rows, verdicts, row_of):
    """Over every item: an answer that could not be read by form had nothing to read and does not fit."""
    read = {i: verdicts[row_of(i)] for i in items if row_of(i) in verdicts}
    for r in rows:
        r["fits"] = fits(read[r["id"]]) if r["id"] in read else None
    good = sum(fits(v) for v in read.values())
    return {"items": len(items), "fits": good, "share": share(good, len(items)), "read": len(read),
            "split": sum(len(set(v.values())) > 1 for v in read.values())}


# ---- one arm, and the report ----------------------------------------------------------------------------------

def score_arm(items, replies):
    """{decision, edits, language, rows} of one set of raw replies. It is never told whose they are."""
    rows, counts, reasons, faults = [], Counter(), Counter(), Counter()
    right, total, pooled = Counter(), Counter(), Counter()
    per_item, needless, clean, proses = [], 0, 0, set()
    for i, item in sorted(items.items()):
        r, label = read_reply(replies.get(i), item["before"]), item["label"]
        ok = decision_right(label, r["answer"])
        total[label] += 1
        right[label] += ok
        counts[r["answer"]] += 1
        if r["why"]:
            reasons[r["why"]] += 1
        want = edits(item["before"], item["after"]) if label == CHANGED else (set(), {})
        got = edits(item["before"], r["text"]) if r["text"] is not None else (set(), {})
        hit, n_want, n_got = edit_hits(want, got), edit_size(want), edit_size(got)
        pooled.update(hit=hit, want=n_want, got=n_got)
        score = f1(hit, n_want, n_got) if label == CHANGED else None
        if label == CHANGED:
            per_item.append(score)
        else:
            needless += n_got
        bad = sorted({*language_faults(r["prose"]), *label_faults(r["labels"], item),
                      *(["no_readable_answer"] if r["answer"] == FAILURE else [])})
        proses.update([r["prose"]] if r["prose"] else [])
        faults.update(bad)
        clean += not bad
        rows.append({"id": i, "label": label, "answer": r["answer"], "why": r["why"], "right": ok, "edit_f1": score,
                     "word_edits": n_got, "language_faults": bad})
    n = len(items)
    changed, unchanged = (share(right[x], total[x]) for x in (CHANGED, UNCHANGED))
    decision = {
        "items": n, "right": sum(right.values()), "right_share": share(sum(right.values()), n),
        "changed": {"items": total[CHANGED], "right": right[CHANGED], "share": changed},
        "unchanged": {"items": total[UNCHANGED], "right": right[UNCHANGED], "share": unchanged},
        "balanced": None if changed is None or unchanged is None else (changed + unchanged) / 2,
        "answers": {a: counts[a] for a in (EDIT, NO_CHANGE, NOT_SURE, FAILURE)},
        "reasons": dict(sorted(reasons.items()))}
    if decision["balanced"] is None:
        decision["balanced_why"] = "the set holds only %s items" % ("unchanged" if changed is None else "changed")
    return {"decision": decision,
            "edits": {"changed_items": len(per_item), "mean_f1": share(sum(per_item), len(per_item)),
                      "pooled_f1_all_items": f1(pooled["hit"], pooled["want"], pooled["got"]),
                      "needless_word_edits_on_unchanged_items": needless},
            "language": {"items": n, "well_formed": clean, "share": share(clean, n), "different_proses": len(proses),
                         "faults": dict(sorted(faults.items()))},
            "rows": rows}


# The figures held against the floors. The plain share right is not one: it follows the mix of the set.
FIGURES = (("balanced", ("decision", "balanced")), ("edit_f1", ("edits", "mean_f1")),
           ("edit_f1_all_items", ("edits", "pooled_f1_all_items")))


def figures(block):
    return {name: block[a][b] for name, (a, b) in FIGURES}


def over(block, floor):
    """Each figure less the floor's; None where either is not defined. Never added together."""
    mine, low = figures(block), figures(floor)
    return {k: None if mine[k] is None or low[k] is None else mine[k] - low[k] for k in mine}


def copy_floor(items):
    """The input copied unchanged, which is also the answer "no change" on every item, by the arms' own function."""
    block = score_arm(items, {i: "ANSWER: no change" for i in items})
    return {k: block[k] for k in ("decision", "edits")}


def edit_floor(items):
    """An edit to every item that says nothing: its text and one word more, by the arms' own function."""
    block = score_arm(items, {i: "ANSWER: edit\n<text>%s [edited]</text>" % r["before"] for i, r in items.items()})
    return {k: block[k] for k in ("decision", "edits")}


def retrieval_floor(arm, arms, blocks):
    """The same model's run without retrieval, or the plain statement that it is missing."""
    if arm["retrieval"] == "off":
        return {"stated": "not applicable: this arm used no retrieval"}
    twin = [a for a in arms if a.get("without_retrieval_of") == arm["arm"]]
    if len(twin) != 1:
        return {"missing": True, "stated": "MISSING: no run of this arm without retrieval was given"
                if not twin else "MISSING: several runs claim to be this arm without retrieval"}
    if twin[0]["model"] != arm["model"]:
        raise Refused("arm %s is not arm %s without retrieval: another model" % (twin[0]["arm"], arm["arm"]))
    b = blocks[twin[0]["arm"]]
    return {"arm": twin[0]["arm"], "figures": figures(b), "unanswered": b["decision"]["answers"][FAILURE],
            "gain": over(blocks[arm["arm"]], b)}


def read_arms(item_rows, arms):
    """(items, labels left out, {arm: raw replies}) once every arm file is checked and every arm was treated alike."""
    items, left_out = check_items(item_rows)
    known = {r["id"] for r in item_rows}
    replies = {}
    for a in arms:
        raws = check_arm(a, known)
        if a["arm"] in replies:
            raise Refused("two arms of one name: %s" % a["arm"])
        replies[a["arm"]] = raws
    if not replies:
        raise Refused("no arm")
    for a in arms:
        if a.get("without_retrieval_of") and a["without_retrieval_of"] not in replies:
            raise Refused("arm %s repeats an arm that is not here" % a["arm"])
    check_alike(arms)
    return items, left_out, replies


def report(item_rows, arms, *, verdicts=None, seed=None):
    items, left_out, replies = read_arms(item_rows, arms)
    blocks = {name: score_arm(items, r) for name, r in replies.items()}
    floor, always = copy_floor(items), edit_floor(items)
    better = max(x["decision"]["right_share"] for x in (floor, always))
    said = None
    if verdicts is not None:
        if not seed:
            raise Refused("the verdicts need the pack's seed")
        said = check_verdicts(verdicts, {r["row"]: r["answer_sha256"] for r in blind_pack(items, replies, seed)})
    for a in arms:
        name, block = a["arm"], blocks[a["arm"]]
        if said is None:
            block["logic"] = {"missing": True, "stated": "MISSING: no readers' verdicts were given"}
        else:
            block["logic"] = logic_block(items, block["rows"], said, lambda i: blind_row(seed, name, i))
            same_family = sorted(r["id"] for r in verdicts["readers"] if r["family"] == a["model_family"])
            if same_family:
                block["logic"]["readers_of_the_same_family"] = same_family
        block["floors"] = {"copy": {"figures": figures(floor), "gain": over(block, floor)},
                           "always_edit": {"figures": figures(always), "gain": over(block, always)},
                           "right_share_of_the_better": better,
                           "without_retrieval": retrieval_floor(a, arms, blocks)}
        block.update(model=a["model"], retrieval=a["retrieval"])
    return {"schema": REPORT_SCHEMA, "items": len(items), "left_out": left_out, "steps_of_every_arm": arms[0]["steps"],
            "changes": changes(items),
            "floor_copy": dict(floor, name=COPY_FLOOR), "floor_edit": dict(always, name=EDIT_FLOOR),
            "no_change_note": NO_CHANGE_NOTE, "intervals": NO_INTERVAL,
            "arms": blocks}


def _f(v):
    return "none" if v is None else "%.3f" % v


def _row(values):
    return ", ".join("%s %s" % (k, _f(v)) for k, v in values.items())


def _floor(what, block):
    d = block["decision"]
    return "FLOOR, %s: balanced %s, edit F1 %s (right %d of %d)" % (
        what, _f(d["balanced"]), _f(block["edits"]["mean_f1"]), d["right"], d["items"])


def lines(rep):
    """The printed report: the set and the floors first, then every arm's figures apart, the leading ones first."""
    d, c = rep["floor_copy"]["decision"], rep["changes"]
    n_changed, n_unchanged = d["changed"]["items"], d["unchanged"]["items"]
    out = ["%d rows scored: %d changed (%d different changes, %d also changed by other amendments), %d unchanged (%d "
           "different)" % (rep["items"], n_changed, c[CHANGED]["different"], c["edit_rows_also_changed_by_others"],
                           n_unchanged, c[UNCHANGED]["different"]),
           "left out: " + ("; ".join("%d, %s" % (n, k) for k, n in sorted(rep["left_out"].items())) or "none"),
           "one unchanged row moves balanced by %s, one changed row by %s"
           % (_f(share(0.5, n_unchanged)), _f(share(0.5, n_changed))),
           rep["no_change_note"], rep["intervals"],
           _floor('always answering "no change" (the input copied)', rep["floor_copy"]),
           _floor('always answering "edit" (one word added)', rep["floor_edit"])]
    for name, b in rep["arms"].items():
        d, e, g, r = b["decision"], b["edits"], b["logic"], b["floors"]["without_retrieval"]
        logic = g.get("stated") or "%d of %d fit the item, %d read, %d split" % (g["fits"], g["items"], g["read"], g["split"])
        if g.get("readers_of_the_same_family"):
            logic += "; a reader is of this arm's own model family"
        out += ["ARM %s" % name,
                "  leading: balanced %s%s, edit F1 %s"
                % (_f(d["balanced"]), " (%s)" % d["balanced_why"] if "balanced_why" in d else "", _f(e["mean_f1"])),
                "  over always no change: " + _row(b["floors"]["copy"]["gain"]),
                "  over always edit: " + _row(b["floors"]["always_edit"]["gain"]),
                "  over the run without retrieval: " + (r.get("stated") or "%s (that run left %d unanswered)"
                                                        % (_row(r["gain"]), r["unanswered"])),
                "  change or not: changed %d of %d, unchanged %d of %d; not sure %d, unreadable or missing %d; plain "
                "share right %s, the better floor's %s"
                % (d["changed"]["right"], d["changed"]["items"], d["unchanged"]["right"], d["unchanged"]["items"],
                   d["answers"][NOT_SURE], d["answers"][FAILURE], _f(d["right_share"]),
                   _f(b["floors"]["right_share_of_the_better"])),
                "  edits: F1 over all rows %s; %d needless word edits on unchanged rows"
                % (_f(e["pooled_f1_all_items"]), e["needless_word_edits_on_unchanged_items"]),
                "  language: %d of %d well formed, %d different proses"
                % (b["language"]["well_formed"], b["language"]["items"], b["language"]["different_proses"]),
                "  logic: " + logic]
    return out


def say(text):
    """Print what the screen cannot show as its code, never a crash."""
    code = sys.stdout.encoding or "utf-8"
    print(text.encode(code, "backslashreplace").decode(code))


# ---- command line ---------------------------------------------------------------------------------------------

def main(argv=None):
    p = argparse.ArgumentParser(description="Negotiation advice scored alike for every arm")
    p.add_argument("command", choices=("pack", "score"))
    p.add_argument("--items", type=Path, required=True)
    p.add_argument("--arm", type=Path, action="append", required=True)
    p.add_argument("--verdicts", type=Path)
    p.add_argument("--seed")
    p.add_argument("--out", type=Path, required=True)
    args = p.parse_args(argv)
    try:
        if args.out.exists():
            raise Refused("the output file exists: %s" % args.out.name)
        item_rows = [json.loads(x) for x in args.items.read_text(encoding="utf-8").split("\n") if x.strip()]
        arms = [json.loads(x.read_text(encoding="utf-8")) for x in args.arm]
        if args.command == "pack":
            if not args.seed:
                raise Refused("a pack needs its seed")
            items, _left, replies = read_arms(item_rows, arms)
            rows = blind_pack(items, replies, args.seed)
            args.out.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8",
                                newline="\n")
            say("%d blind rows; keep the seed away from the readers" % len(rows))
            return 0
        verdicts = json.loads(args.verdicts.read_text(encoding="utf-8")) if args.verdicts else None
        rep = report(item_rows, arms, verdicts=verdicts, seed=args.seed)
        read = [args.items, *args.arm, *([args.verdicts] if args.verdicts else []), Path(__file__)]
        rep["sha256"] = [[x.name, hashlib.sha256(x.read_bytes()).hexdigest()] for x in read]
        args.out.write_text(json.dumps(rep, indent=1) + "\n", encoding="utf-8", newline="\n")
        say("\n".join(lines(rep)))
        return 0
    except (OSError, ValueError) as exc:
        say("refused: an input could not be read: %s" % exc)
        return EXIT_INPUT
    except Refused as exc:
        say("refused: %s" % exc)
        return exc.code


if __name__ == "__main__":
    raise SystemExit(main())
