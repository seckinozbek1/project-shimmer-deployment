"""Paired review: one narrow call per (unit, rule) pair, with the arithmetic in Python.

H1 settled the question this module exists to answer. With no review framing at
all, only figures and a question, the local producer scored 5 of 30 on plain
arithmetic and the local auditor 9 of 30, against 27 of 30 for the cloud model on
identical cases. No amount of prompting fixes a 17 percent adder. So the model is
never asked to add anything here. Python computes; the model is shown the computed
values and asked only whether the discrepancy is material and how to state it.

The computation is mechanical and domain-free (S5). Three things make that possible
without any domain vocabulary in this file:

  * A UNIT ALGEBRA over the unit strings the operator's own document uses. "TRY/t"
    is {TRY: 1, t: -1}; multiplying it by "t" gives "TRY". So a stated value in TRY
    can be checked against a quantity in t times a price in TRY/t, and the check is
    proposed by dimensional consistency, not by knowing what wheat costs.
  * LABEL CONTAINMENT for sums. A scalar whose label words are a superset of a
    column's label words is that column's stated total, so the column is summed and
    compared. Nothing here knows the word for "total" in any language; it knows that
    "total declared area" contains "area".
  * BOUNDS READ FROM THE RULE'S OWN TEXT, when the rule states them. A rule that
    states no numbers yields no band comparison, and the pair still gets its call.

Deliberate limit, recorded rather than hidden: a band that lives in the reference
corpus rather than in the rule text is not extracted here. Those pairs are computed
as far as the figures allow (the ratio is computed and shown) and the model judges
against the retrieved passages, which is the same job it had before, on one pair
instead of a whole document.
"""

from __future__ import annotations

import json
import math
import re
import unicodedata
from collections import defaultdict
from pathlib import Path

import document_layers
import finding_record
import localization
import pairing_map
import relation_checks

_ROOT = Path(__file__).resolve().parent.parent
_RENAME_TOLERANCE_CACHE: float | None = None
# Fallback used only when the config file is missing or malformed, so a corrupted
# or deleted config/rename_tolerance.json degrades to a documented default rather
# than to a crash or to silent fabrication resuming unnoticed.
_RENAME_TOLERANCE_FALLBACK = 0.02


def rename_tolerance() -> float:
    """The relative tolerance for rename corroboration, read from
    config/rename_tolerance.json (operator-editable, R7).

    Deliberately NOT paired_review.REL_TOLERANCE: that constant tests whether two
    figures are the same number to within floating-point noise (1e-6), and this
    question is different in kind: whether a new label's value is close enough to
    a vanished label's value to be plausibly the same fact. See
    docs/fix/STEP_G1_REPORT.md for why the two must not share a constant.
    """
    global _RENAME_TOLERANCE_CACHE
    if _RENAME_TOLERANCE_CACHE is not None:
        return _RENAME_TOLERANCE_CACHE
    value = _RENAME_TOLERANCE_FALLBACK
    try:
        cfg = json.loads(
            (_ROOT / "config" / "rename_tolerance.json").read_text(encoding="utf-8"))
        candidate = cfg.get("rename_rel_tolerance")
        if isinstance(candidate, (int, float)) and candidate >= 0:
            value = float(candidate)
    except Exception:
        value = _RENAME_TOLERANCE_FALLBACK
    _RENAME_TOLERANCE_CACHE = value
    return value

# R6: every currency symbol Unicode defines (general category Sc), as one character
# class. Computed, not listed: which characters are currency symbols is whatever the
# Unicode database says, so no currency is named here.
_CURRENCY_SYMBOLS = "".join(
    chr(i) for i in range(0x20, 0x10000) if unicodedata.category(chr(i)) == "Sc")
_SYM = "[" + re.escape(_CURRENCY_SYMBOLS) + "]"
# A letter in any script: \w minus digits and the underscore.
_LETTER = r"[^\W\d_]"

# A number with optional grouped thousands and an optional decimal tail. It may be
# PRECEDED by a currency symbol attached to it or by a short all-caps code and a
# space, and it may be FOLLOWED by a unit token. The unit is whatever token the
# document uses; nothing is recognised from a list. A prefix outranks a following
# word: in "<symbol>105 per year" the figure is in that currency and "per" is prose,
# which is exactly what a currency prefix is for. Measured before this: such a
# figure read as 105 with unit "per", and "<symbol>7,000" read with no unit at all.
_QUANTITY = re.compile(
    r"(?:(?P<code>(?<![^\W\d_])[A-Z]{2,4})[   ]+|(?P<sym>" + _SYM + r")[   ]?)?"
    # READING-A (issue #281 gap 3): the whole run of digits and marks is one token, so
    # "1.234.567" and "1.234,5" are read (or refused) whole by norm_number, never cut
    # into two figures at the second mark. A space groups only after a lead of one to
    # three digits and before exactly three, as before.
    r"(?P<num>-?(?:\d{1,3}(?:[   ]\d{3}(?!\d))+|\d+)(?:[.,]\d+)*)"
    r"[   ]*(?P<unit>(?:" + _LETTER + r"|%)(?:[^\W_]|[/%·^-])*"
    r"(?:\s*/\s*" + _LETTER + r"[^\W_%]*)?)?"
)
# How many words a unit written in prose may run to. A phrase is a unit only when
# the document writes it after a figure at least twice (unit_phrases).
UNIT_PHRASE_MAX_WORDS = 3
_UNIT_WORD = re.compile(r"[   ]+(" + _LETTER + r"+)")
_LABEL_LINE = pairing_map._LABEL_LINE
_TABLE_SEP = pairing_map._TABLE_SEP

# Relative tolerance for "these two figures are the same number". Anything inside it
# is rounding, not a discrepancy.
REL_TOLERANCE = 1e-6
ABS_TOLERANCE = 1e-9

# Job C: an ISO date, optionally with a time, exactly as the document writes one
# ("2026-06-01" or "2026-06-01 09:00" or "...09:00:00"). Nothing looser: a
# calendar written any other way (a month name, a slash-separated date, an
# ordinal) is not matched, so a document that states a date differently gets
# no duration check rather than a misread one. The two rules this job answers
# (a fault window, a service interval) both compare a gap in hours or days,
# never in minutes or seconds, so seconds are accepted but not required and
# never read.
_ISO_DATETIME = re.compile(
    r"\b(\d{4})-(\d{2})-(\d{2})(?:[ T](\d{2}):(\d{2})(?::(\d{2}))?)?\b")

# READING-A (issue #281 gap 2): the date forms a label line can write that the reader
# above does not read, found by their shape alone so no month name or locale is named:
# three numeric parts joined by one repeated mark (a day, a month and a year in some
# order), a one- or two-digit number and a four-digit one on either side of a word, and
# an ISO date and time carrying a zone. A line carrying one gets no duration check and
# says so (DATE_FORM_NOT_READ); which order its parts run in is never guessed.
_NUMERIC_DATE = re.compile(r"(?<![\d.,/-])(\d{1,4})([./-])(\d{1,2})\2(\d{1,4})(?!\d|[.,/-]\d)")
_WORD_DATE = re.compile(
    r"(?<!\d)\d{1,2}\.?[ \t]+" + r"[^\W\d_]{3,}\.?,?[ \t]+\d{4}(?!\d)"
    r"|(?<![^\W\d_])[^\W\d_]{3,}\.?[ \t]+\d{1,2},?[ \t]+\d{4}(?!\d)")
_ZONED_ISO = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(?::\d{2})?(?:\.\d+)?(?:Z|[+-]\d{2}:?\d{2})")
DATE_FORM_NOT_READ = "date_form_not_read"
# Gap 16: a date pair is compared as a duration only; which date comes first is not checked.
DATE_ORDER_NOT_CHECKED = "date_order_not_checked"


def _numeric_date_plausible(a, b, c):
    """True when three numeric parts can be a calendar date: a four-digit year first
    with a month and a day after it, or a day and a month (either order) before a two-
    or four-digit year."""
    try:
        x, y, z = int(a), int(b), int(c)
    except ValueError:
        return False
    if len(a) == 4:
        return len(c) <= 2 and 1 <= y <= 12 and 1 <= z <= 31
    return len(a) <= 2 and len(c) in (2, 4) and 1 <= x <= 31 and 1 <= y <= 31 and min(x, y) <= 12


def other_date_forms(text):
    """Every date `text` writes in a form other than the ISO one _parse_iso_datetime
    reads, as written, in order (READING-A, issue #281 gap 2)."""
    text = str(text or "")
    found = []
    for m in _NUMERIC_DATE.finditer(text):
        if _ISO_DATETIME.fullmatch(m.group(0)) or not _numeric_date_plausible(
                m.group(1), m.group(3), m.group(4)):
            continue
        found.append((m.start(), m.group(0)))
    for pattern in (_WORD_DATE, _ZONED_ISO):
        found += [(m.start(), m.group(0)) for m in pattern.finditer(text)]
    return [form for _start, form in sorted(found)]


def unread_date_lines(unit_text):
    """The label lines of a unit whose value writes a date other_date_forms finds, as
    (label words, number of such dates): the dates no duration check reads."""
    import pairing_map as _pm
    out = []
    for line in (unit_text or "").splitlines():
        m = _LABEL_LINE.match(line)
        if not m:
            continue
        label = _pm._norm_label(m.group(1))
        forms = other_date_forms(m.group(2))
        if label and forms:
            out.append((label, len(forms)))
    return out


# READING-A (issue #281 gap 3, D-667): which mark ends a number's whole part and which
# groups its thousands is decided from the number's own form; failing that, from forms
# in the same text that decide it (separator_convention); failing that, from the
# operator's declaration in config/number_reading.json. A number none of them decides
# is refused with this reason, recorded where the review reads it, never read by one
# locale's habit and never cut into two figures.
AMBIGUOUS_SEPARATOR = "ambiguous_separator"
NUMBER_READING_PATH = _ROOT / "config" / "number_reading.json"
# The relation a figure-reading refusal row names in the pairing map's relation_refusals.
FIGURE_READING = "figure_reading"
# separator_convention's value for a text whose numbers decide the marks two ways.
CONFLICT = "conflict"
_MARKS = (",", ".")
_SPACE_MARKS = (" ", " ", " ")
_NUMBER_READING_CACHE = None


def number_reading_declaration():
    """The declared reading of a number its form and its text leave undecided: a map
    {",": role, ".": role} giving the roles "group" and "decimal" one each, or None,
    meaning refuse. Read from config/number_reading.json (`undecided_single_mark`); a
    missing, unreadable or malformed file refuses, the one reading no locale owns."""
    global _NUMBER_READING_CACHE
    if _NUMBER_READING_CACHE is None:
        declared = {}
        try:
            value = json.loads(NUMBER_READING_PATH.read_text(encoding="utf-8")).get(
                "undecided_single_mark")
            if (isinstance(value, dict) and set(value) == set(_MARKS)
                    and sorted(value.values()) == ["decimal", "group"]):
                declared = dict(value)
        except (OSError, ValueError, AttributeError):
            declared = {}
        _NUMBER_READING_CACHE = declared
    return dict(_NUMBER_READING_CACHE) or None


def _number_parts(token):
    """(sign, digit runs, marks) of a number token, or None when it is not digits and
    marks only. Every space mark is written as one plain space."""
    t = str(token).strip()
    for s in _SPACE_MARKS:
        t = t.replace(s, " ")
    sign = ""
    if t.startswith("-"):
        sign, t = "-", t[1:]
    pieces = re.split(r"([ ,.])", t)
    digits, marks = pieces[0::2], pieces[1::2]
    if not digits or not all(d.isdigit() for d in digits):
        return None
    return sign, digits, marks


def _grouped(digits):
    """True when digit runs are a whole part grouped in thousands: a lead of one to
    three digits, then runs of exactly three."""
    return 1 <= len(digits[0]) <= 3 and all(len(d) == 3 for d in digits[1:])


def _form_roles(digits, marks):
    """The roles the number's own form gives its point and comma: {mark: "group" or
    "decimal"}; "undecided" for one point or one comma before exactly three digits after
    a lead of one to three digits not starting with zero (1,234 or 1.234); "malformed"
    when no reading fits (1.234.5, 1,23,456)."""
    kinds = [m for m in _MARKS if m in marks]
    if not kinds:
        return {} if len(digits) == 1 or _grouped(digits) else "malformed"
    last = max(i for i, m in enumerate(marks) if m != " ")
    if len(kinds) == 2:
        # Both marks: the one that stands once, last, ends the whole part.
        decimal = marks[last]
        if marks.count(decimal) != 1 or last != len(marks) - 1 or not _grouped(digits[:-1]):
            return "malformed"
        return {decimal: "decimal", next(m for m in _MARKS if m != decimal): "group"}
    mark = kinds[0]
    if marks.count(mark) > 1 or last != len(marks) - 1:
        # A decimal mark stands once and ends the number: a repeated mark, or one
        # followed by a space group, groups, and every run must show it.
        return {mark: "group"} if _grouped(digits) else "malformed"
    whole = digits[:-1]
    if not (len(whole) == 1 or _grouped(whole)):
        return "malformed"
    lead = whole[0]
    if len(digits[-1]) != 3 or (len(whole) == 1 and len(lead) > 3) or lead.startswith("0"):
        # Not three digits after it, a whole part too long for a thousands lead, or a
        # lead of zero: the mark can only end the whole part.
        return {mark: "decimal"}
    return "undecided"


def _value(sign, whole, fraction=""):
    try:
        return float(sign + "".join(whole) + ("." + fraction if fraction else ""))
    except ValueError:
        return None


def read_number(token, convention=None):
    """(value, refusal reason) for one number token; the reason is None when it is read.

    Decided in this order, never by one locale's habit: the number's own form (both
    marks, a repeated mark, a mark not before three digits, a zero or long lead); then
    `convention`, the roles forms in the same text decide (separator_convention, whose
    CONFLICT refuses); then the operator's declaration (number_reading_declaration).
    A form no reading fits, or one none of the three decides, is refused as
    AMBIGUOUS_SEPARATOR. A token that is not a number reads (None, None)."""
    parts = _number_parts(token)
    if parts is None:
        return None, None
    sign, digits, marks = parts
    roles = _form_roles(digits, marks)
    if roles == "malformed":
        return None, AMBIGUOUS_SEPARATOR
    if roles == "undecided":
        if convention == CONFLICT:
            return None, AMBIGUOUS_SEPARATOR
        mark = next(m for m in marks if m != " ")
        declared = convention or number_reading_declaration() or {}
        if declared.get(mark) not in ("group", "decimal"):
            return None, AMBIGUOUS_SEPARATOR
        roles = {mark: declared[mark]}
    if "decimal" not in roles.values():
        return _value(sign, digits), None
    return _value(sign, digits[:-1], digits[-1]), None


def separator_convention(text):
    """The roles of the point and the comma as `text` itself decides them. A number there
    written with both marks, or with one mark repeated in thousands groups, decides both
    (a text groups with one mark and ends the whole part with the other). Returns
    {",": role, ".": role}, None when no number there decides, or CONFLICT when two of
    its numbers decide them differently."""
    found = set()
    for m in _QUANTITY.finditer(str(text or "")):
        parts = _number_parts(m.group("num"))
        if parts is None:
            continue
        _sign, digits, marks = parts
        if not (all(k in marks for k in _MARKS) or any(marks.count(k) > 1 for k in _MARKS)):
            continue
        roles = _form_roles(digits, marks)
        if isinstance(roles, dict):
            found.update(k for k, role in roles.items() if role == "group")
    if not found:
        return None
    if len(found) > 1:
        return CONFLICT
    group = found.pop()
    return {group: "group", next(k for k in _MARKS if k != group): "decimal"}


def norm_number(token, convention=None):
    """'1 254 000', '1,254,000', '1.254.000' and '1254000' are the same number.
    None when the token is no number or its marks are refused (read_number says why);
    `convention` is the roles the token's own text decides (separator_convention)."""
    return read_number(token, convention)[0]


def _unit_token(part):
    """The characters of a unit token that carry meaning: letters in any script,
    the percent sign and currency symbols. Digits and punctuation are dropped
    (m2 -> m). It was `[^A-Za-z%]`, which cut an accented unit at the accent and
    dropped a currency symbol entirely, so a currency amount had no unit at all."""
    return "".join(ch for ch in str(part)
                   if ch.isalpha() or ch == "%" or unicodedata.category(ch) == "Sc")


def unit_exponents(unit_str):
    """A unit string as a map of token to exponent. 'kes/qm' -> {'kes': 1, 'qm': -1}.

    Purely syntactic: the tokens are whatever the operator's document writes.
    """
    if not unit_str:
        return {}
    text = str(unit_str).strip().rstrip(".,;")
    exponents = defaultdict(int)
    for sign, part in _split_unit(text):
        token = _unit_token(part)
        if token:
            exponents[token] += sign
    return {k: v for k, v in exponents.items() if v}


def _split_unit(text):
    out, sign = [], 1
    for part in re.split(r"([/·*])", text):
        if part == "/":
            sign = -1
            continue
        if part in ("·", "*"):
            sign = 1
            continue
        if part.strip():
            out.append((sign, part.strip()))
            sign = 1
    return out


def _same_unit(a, b):
    return unit_exponents(a) == unit_exponents(b)


def _multiply(a, b):
    out = defaultdict(int)
    for k, v in unit_exponents(a).items():
        out[k] += v
    for k, v in unit_exponents(b).items():
        out[k] += v
    return {k: v for k, v in out.items() if v}


def _divide(a, b):
    out = defaultdict(int)
    for k, v in unit_exponents(a).items():
        out[k] += v
    for k, v in unit_exponents(b).items():
        out[k] -= v
    return {k: v for k, v in out.items() if v}


def _unit_str(exponents):
    """Render an exponent map as a unit string, EXPONENTS INCLUDED.

    The first version dropped the magnitude, so {kes: 1, qm: -2} rendered as
    "kes/qm", the same string as {kes: 1, qm: -1}. Two different units then
    compared equal, and a price per unit divided by a quantity was accepted as a
    price per unit and checked against a price band: a false finding built out of
    a rendering bug. Found by R1's first band run on the operator's document, not by
    reading. Rendering the exponent makes the function injective on exponent maps,
    which is the property every comparison here relies on."""
    if not exponents:
        return ""

    def _render(token, power):
        return token if power == 1 else "%s^%d" % (token, power)

    num = [_render(k, v) for k, v in sorted(exponents.items()) if v > 0]
    den = [_render(k, -v) for k, v in sorted(exponents.items()) if v < 0]
    head = "*".join(num) or "1"
    return head + ("/" + "*".join(den) if den else "")


# ---------------------------------------------------------------------------
# Job C: a gap between two timestamps, computed in Python, never guessed at.
#
# Two of the device rules ("acknowledged within the standard fault window",
# "must not exceed the standard service interval") say "state the two
# timestamps and the gap between them", which is an instruction to compute,
# not to judge, but nothing in this pipeline subtracted two dates before this.
# The shape is read structurally, the same discipline reference_tables.py
# already holds for a range: a label line's own words are what connect it to
# the rule, never a hardcoded word like "last" or "next", and more than the
# expected count of dates in play is refused rather than picked from.


def _parse_iso_datetime(token):
    """One ISO date, optionally timed, as a (datetime, has_time) pair, or None.

    Refuses rather than guesses: a token with no match, or a malformed one
    (day 32, month 13) that datetime itself rejects, yields None. Never reads
    a second candidate out of a longer string; the caller decides how many
    dates a piece of text may hold."""
    import datetime as _dt
    m = _ISO_DATETIME.fullmatch(token.strip())
    if not m:
        return None
    year, month, day, hour, minute, second = m.groups()
    try:
        if hour is not None:
            return (_dt.datetime(int(year), int(month), int(day), int(hour),
                                 int(minute), int(second or 0)), True)
        return (_dt.datetime(int(year), int(month), int(day)), False)
    except ValueError:
        return None


def _label_lines_with_dates(unit_text):
    """Every `label: value` line whose value is EXACTLY one or EXACTLY two ISO
    datetimes, as ((label_words, described_words), [datetime, ...], has_time).
    A value carrying any other number of dates, or a date alongside other
    non-date text this function cannot separate cleanly, is not returned:
    ambiguous material yields no candidate rather than a guessed one.

    Each line gives (label words, described words, the label as written). The two word-sets are the two INDEPENDENT routes by which a rule can name
    this pair, kept apart rather than unioned (see the end of this docstring),
    and the way described_words is drawn is the whole point of this function.

    The words are taken PER DATE, from the window of text running from the
    previous date (or the start of the value) up to this date, and for a
    two-date line only the INTERSECTION of the two windows is kept. A word
    that describes what the pair IS appears beside both dates; a word that
    distinguishes one date FROM the other appears beside only one. On the
    device corpus's own service record, "Service record: last calibration
    visit <date>, next calibration visit logged <date>", the windows are
    {last, calibration, visit} and {next, calibration, visit, logged}, and
    the intersection is {calibration, visit}: exactly the concept the rule
    names, with the ordinal markers "last" and "next" excluded because they
    are how the document tells its two dates apart, not what the rule is
    about.

    This replaces taking the whole post-date remainder as one undifferentiated
    bag, which was noise collection rather than matching: it dragged "last",
    "next" and "record" in as though the rule had stated them, and no rule
    ever would, so the pair could never be named however the tokeniser was
    tuned. The narrowing is structural, by position relative to the figures,
    and carries no word list: nothing here knows that "last" is an ordinal,
    only that it sits beside one date and not the other.

    A ONE-date line keeps its whole window, since there is no second window
    to intersect with and the remainder genuinely describes that one date
    (the device corpus's "Fault logged: <date>" lines, whose own labels
    already carry the vocabulary, are unaffected either way)."""
    import pairing_map as _pm
    out = []
    for line in (unit_text or "").splitlines():
        m = _LABEL_LINE.match(line)
        if not m:
            continue
        label = _pm._norm_label(m.group(1))
        if not label:
            continue
        value = m.group(2).strip()
        matches = list(_ISO_DATETIME.finditer(value))
        if not matches or len(matches) > 2:
            continue
        parsed = []
        ok = True
        for mm in matches:
            got = _parse_iso_datetime(mm.group(0))
            if got is None:
                ok = False
                break
            parsed.append(got)
        if not ok or len(parsed) != len(matches):
            continue
        # One window per date: from the end of the previous date (or the
        # start of the value) to the start of this one.
        windows = []
        cursor = 0
        for mm in matches:
            windows.append(set(_pm._norm_label(value[cursor:mm.start()])))
            cursor = mm.end()
        described = set.intersection(*windows) if len(windows) > 1 else windows[0]
        # Two INDEPENDENT routes to naming this pair, kept apart rather than
        # unioned: the line's own label, and the words the value uses to
        # describe its dates. A rule that names either has named the pair.
        # Unioning them required a rule to state BOTH, which the device
        # corpus's own D05 never does: its label is "Service record" and the
        # rule says "service interval", so "record" alone blocked a pair
        # whose description ("calibration visit") the rule states outright.
        # The third entry is the label as this line writes it, for its word order.
        out.append(((set(label), described, m.group(1)),
                    [p[0] for p in parsed], all(p[1] for p in parsed)))
    return out


def _in_document_order(words, text):
    """`words` in the order they first stand in `text`, read by the one tokeniser."""
    import pairing_map as _pm

    tokens = _pm._norm_label(text or "")
    first = {word: len(tokens) - i for i, word in enumerate(reversed(tokens))}
    return sorted(words, key=lambda word: (first.get(word, len(tokens) + 1), word))


def date_pair_for_rule(unit_text, rule_text):
    """(earlier, earlier_label, later, later_label, has_time) for the ONE date
    pair this rule's own words connect to in this unit, or None.

    Two shapes, tried in order, EXACTLY one of which may match:

      - ONE label line whose value holds two dates (UNIT-VETCH's "Service
        record: last calibration visit 2026-01-01, next calibration visit
        logged 2026-06-01"): its connecting words (the label's own words
        UNIONED with the value's own words, dates removed, so "calibration
        visit" reaches the test even when the outer label "Service record"
        does not share the rule's vocabulary) must be named by the rule,
        word containment, and the two dates are read in the order the
        document writes them.
      - TWO SEPARATE label lines, each holding one date, whose connecting
        words together satisfy the rule (UNIT-TEASEL's "Fault logged:" /
        "Fault acknowledged:"): both must be named by the rule, and exactly
        two such single-date lines may be named, or the pair is refused as
        ambiguous (which one goes with the rule is not decidable by field
        matching alone once a third candidate exists).

    A date the value line cannot resolve to a single unambiguous datetime, a
    unit with no date-bearing line the rule names, or a unit where the rule
    names three or more single-date lines all yield None: refuse rather than
    pick one. The gap is never assumed to run forward; a pair where the
    second date precedes the first is still returned (compute_checks reads
    the gap as an absolute duration, never a signed one, since which entry
    the document lists first is not a claim about order)."""
    import pairing_map as _pm

    candidates = _label_lines_with_dates(unit_text)
    if not candidates:
        return None
    # The rule's own words, read by pairing_map._norm_label: the SAME
    # function needed_fields and _label_lines_with_dates' own connecting
    # words already go through. This used to be a second, independent raw
    # split, disagreeing with _norm_label on the exact axis that mattered:
    # the device corpus's own D05 rule says "logged calibration visits" and
    # the document's value line says "calibration visit", and only a split
    # that folds the plural on BOTH sides can ever equate the two.
    rule_words = set(_pm._norm_label(rule_text or ""))

    def _named(routes):
        """The rule names this pair when it names EITHER route: the line's own
        label, or the words the value uses to describe its dates. Either on
        its own is a complete naming; requiring both meant a rule had to
        restate the document's wrapper label as well as its subject."""
        label_words, described = routes[:2]
        return ((bool(label_words) and label_words <= rule_words)
                or (bool(described) and described <= rule_words))

    def _display(routes):
        """The human-readable field name for a matched line: its own label
        where it has one, else the words describing its dates, in the order the
        document writes them. The first two routes are sets, built for matching; joining
        a set changes its word order between processes, and the scorer compares labels as
        exact text, so the order is read from the third entry, the label as its line
        writes it. A caller's two-entry routes fall back to the unit's text."""
        label_words, described = routes[:2]
        written = routes[2] if len(routes) > 2 else unit_text
        return " ".join(_in_document_order(label_words or described, written))

    two_date_lines = [(routes, dts, has_time) for routes, dts, has_time in candidates
                      if len(dts) == 2 and _named(routes)]
    one_date_lines = [(routes, dts[0], has_time) for routes, dts, has_time in candidates
                      if len(dts) == 1 and _named(routes)]

    if two_date_lines and one_date_lines:
        return None  # both shapes matched: ambiguous, refuse rather than pick
    if len(two_date_lines) > 1:
        return None  # more than one same-line pair the rule names: ambiguous
    if two_date_lines:
        routes, (d1, d2), has_time = two_date_lines[0]
        name = _display(routes)
        return (d1, name + " (first)", d2, name + " (second)", has_time)
    if len(one_date_lines) == 2:
        (r1, d1, t1), (r2, d2, t2) = one_date_lines
        return (d1, _display(r1), d2, _display(r2), t1 and t2)
    return None  # zero, or three-or-more, single-date lines the rule names


# ---------------------------------------------------------------------------
# reading the figures out of a unit


def extract_fields(unit_text, known_units=None, *, refusals=None):
    """Named numeric fields from a unit: scalars from `label: value` lines, and
    columns from any table with a separator row.

    Deterministic. The chain allows a small local call with a strict JSON schema
    where the unit is not a table, but on material that labels its own fields a
    parser is exact and free, and an exact free answer beats a sampled one from a
    model that cannot add.

    `known_units` (R6) is the document's own unit vocabulary, so a multi-word unit
    the document writes more than once is read whole. None means "this unit's own
    text", which is self-contained and byte-identical for every existing caller.

    Returns (scalars, columns) where scalars maps a label tuple to (value, unit)
    and columns maps a label tuple to a list of (value, unit).

    READING-A (issue #281 gap 3): every number is read under the marks the unit's own
    text decides (separator_convention). A label line whose figure is refused
    (read_number) carries no scalar, and a column with a refused cell carries no
    figures at all (a sum or a hole over the rest would be read as wrong); each goes
    to `refusals` as {"field", "figure", "reason"} when a list is given. A refused run
    that is a written date (other_date_forms) is a date, not a figure, and is not
    listed here.
    """
    if known_units is None:
        known_units = unit_phrases(unit_text)
    convention = separator_convention(unit_text)

    def _refused(label, tokens, written):
        dates = other_date_forms(written)
        for token in tokens:
            if refusals is not None and not any(token in d for d in dates):
                row = {"field": " ".join(label), "figure": token, "reason": AMBIGUOUS_SEPARATOR}
                if row not in refusals:
                    refusals.append(row)

    scalars, columns, row_counts = {}, defaultdict(list), defaultdict(int)
    refused_columns = set()
    for line in (unit_text or "").splitlines():
        m = _LABEL_LINE.match(line)
        if not m:
            continue
        label = pairing_map._norm_label(m.group(1))
        if not label:
            continue
        refused = []
        q = first_quantity(m.group(2), known_units, convention=convention, refused=refused)
        if q is not None:
            scalars[label] = q
        _refused(label, refused, m.group(2))

    # Issue #281 gap 14: a column where a merged cell repeats its value (the line the .docx
    # reader writes after the table) gives no figures, so no sum counts one value twice and no
    # hole is read in it; merged_columns names it for the refusal record.
    merged_by_table = document_layers.merged_columns_by_table(unit_text or "")
    for block_index, block in enumerate(pairing_map._table_blocks(unit_text or "")):
        merged = merged_by_table[block_index] if block_index < len(merged_by_table) else set()
        if len(block) < 3 or not _TABLE_SEP.match(block[1]):
            continue
        raw_headers = [c.strip() for c in block[0].strip().strip("|").split("|")]
        # header_label strips the unit parenthetical BEFORE normalising, so a
        # three-letter unit does not leak into the label and break every containment
        # test downstream (pairing_map.header_label explains the failure it fixes).
        headers = [pairing_map.header_label(c) for c in raw_headers]
        # A table states its unit once, in the header: "Area (ha)". The cells then
        # carry bare numbers. Without this the column has no unit, nothing can be
        # compared against a scalar that does have one, and every sum check is
        # silently impossible.
        header_units = [_header_unit(c) for c in raw_headers]
        block_rows = len(block) - 2
        body_cells = []
        for row in block[2:]:
            cells = [c.strip() for c in row.strip().strip("|").split("|")]
            body_cells.append(cells)
            for i, (header, header_unit, cell) in enumerate(zip(headers, header_units, cells)):
                if not header or i in merged:
                    continue
                refused = []
                q = first_quantity(cell, convention=convention, refused=refused)
                if refused:
                    _refused(header, refused, cell)
                    if not all(any(t in d for d in other_date_forms(cell)) for t in refused):
                        refused_columns.add(header)
                if q is None:
                    continue
                value, unit = q
                columns[header].append((value, unit or header_unit))
        # A column counts toward the hole check ONLY if it is a measurement column:
        # it declares a unit in its header, or EVERY one of its non-empty cells
        # parses as a figure. This is the same standard reference_tables.parse_table
        # uses to call a column "value", and the two should not disagree.
        #
        # Two corpora were needed to get it right. An identifier column whose cells
        # carry no digit at all ("P-A", "P-B") parsed zero values and was reported as
        # "filled in 0 of N rows"; the first fix admitted any column that parsed at
        # least one figure, and the second negotiation corpus then produced a false
        # amendment from a 13-row TEXT column in which exactly one cell happened to
        # contain a number (the "401" inside a plan name), reported as "1 values
        # against 13 rows". One incidental figure does not make a column of prose a
        # column of measurements. A blank cell is still a hole: blanks are not
        # counted as non-empty, so a column of ten figures and three blanks still
        # reports ten of thirteen, which is the case the check exists for.
        for i, (header, header_unit) in enumerate(zip(headers, header_units)):
            if not header or i in merged:
                continue
            cells = [row[i] for row in body_cells if i < len(row) and row[i].strip()]
            if header_unit or (cells and all(first_quantity(c, convention=convention) is not None
                                             for c in cells)):
                row_counts[header] += block_rows
    for header in refused_columns:
        columns.pop(header, None)
        row_counts.pop(header, None)
    return scalars, dict(columns), dict(row_counts)


def merged_columns(unit_text):
    """The labels of the measurement columns extract_fields leaves out because a merged cell
    repeats its value in them (issue #281 gap 14): a column whose header declares a unit or
    whose cells carry a figure. A text column with merged cells is no sum's column and is not
    named."""
    out = []
    merged_by_table = document_layers.merged_columns_by_table(unit_text or "")
    for block_index, block in enumerate(pairing_map._table_blocks(unit_text or "")):
        merged = merged_by_table[block_index] if block_index < len(merged_by_table) else set()
        if not merged or len(block) < 3 or not _TABLE_SEP.match(block[1]):
            continue
        raw_headers = [c.strip() for c in block[0].strip().strip("|").split("|")]
        body = [[c.strip() for c in row.strip().strip("|").split("|")] for row in block[2:]]
        for i in sorted(merged):
            if i >= len(raw_headers):
                continue
            header = pairing_map.header_label(raw_headers[i])
            if header and header not in out and (_header_unit(raw_headers[i]) or any(
                    i < len(row) and first_quantity(row[i]) is not None for row in body)):
                out.append(header)
    return out


def _header_unit(raw_header):
    """The unit a table header declares for its column, e.g. 'Area (ha)' -> 'ha'."""
    m = re.search(r"\(([^)]{1,16})\)\s*$", str(raw_header or "").strip())
    if not m:
        return ""
    candidate = m.group(1).strip()
    ok = re.fullmatch(r"(?:" + _LETTER + r"|%|" + _SYM + r")(?:[^\W_]|[/%·*-])*", candidate)
    return candidate if ok else ""


def _match_unit(m, text, known_units=()):
    """The unit of one _QUANTITY match, honouring a prefix and a known phrase."""
    if m.group("sym"):
        return m.group("sym")
    if m.group("code"):
        return m.group("code")
    unit = (m.group("unit") or "").strip()
    if not unit or not known_units or not re.fullmatch(_LETTER + r"+", unit):
        return unit
    # Extend a one-word unit into the longest following phrase the document itself
    # uses as a unit: a two-word unit is read whole only when the phrase is in
    # known_units, which unit_phrases fills from phrases that recur after figures.
    best, pos, words = unit, m.end(), [unit]
    for _ in range(UNIT_PHRASE_MAX_WORDS - 1):
        w = _UNIT_WORD.match(text, pos)
        if not w:
            break
        words.append(w.group(1))
        pos = w.end()
        phrase = " ".join(words)
        if phrase in known_units:
            best = phrase
    return best


def first_quantity(text, known_units=(), *, convention=None, refused=None):
    """The first (value, unit) in a cell or value string, or None.

    READING-A: a first number whose marks are refused (read_number) ends the reading
    with None, never falling through to a later figure the value does not lead with;
    its token goes to `refused` when a list is given. `convention` is
    separator_convention of the text the value stands in."""
    text = str(text or "")
    for m in _QUANTITY.finditer(text):
        value, reason = read_number(m.group("num"), convention)
        if reason:
            if refused is not None:
                refused.append(m.group("num"))
            return None
        if value is None:
            continue
        return (value, _match_unit(m, text, known_units))
    return None


def quantities(text, known_units=(), *, convention=None, refused=None):
    """Every (value, unit, start, end) in a string, in order. READING-A: a number
    whose marks are refused is left out, its token added to `refused` when a list is
    given; `convention` defaults to what the string itself decides
    (separator_convention)."""
    text = str(text or "")
    if convention is None:
        convention = separator_convention(text)
    out = []
    for m in _QUANTITY.finditer(text):
        value, reason = read_number(m.group("num"), convention)
        if reason and refused is not None:
            refused.append(m.group("num"))
        if value is None:
            continue
        out.append((value, _match_unit(m, text, known_units), m.start(), m.end()))
    return out


def unit_phrases(text):
    """Multi-word units the document itself uses: a phrase of up to
    UNIT_PHRASE_MAX_WORDS letter-words following a figure in at least two places.
    Self-validating in the same sense as reference_tables.resolve_unit: one
    occurrence is prose, two is the document's own vocabulary."""
    text = str(text or "")
    seen = defaultdict(int)
    for m in _QUANTITY.finditer(text):
        if m.group("sym") or m.group("code"):
            continue
        unit = (m.group("unit") or "").strip()
        if not unit or not re.fullmatch(_LETTER + r"+", unit):
            continue
        pos, words = m.end(), [unit]
        for _ in range(UNIT_PHRASE_MAX_WORDS - 1):
            w = _UNIT_WORD.match(text, pos)
            if not w:
                break
            words.append(w.group(1))
            pos = w.end()
            seen[" ".join(words)] += 1
    return {phrase for phrase, n in seen.items() if n >= 2}


def bounds_from_rule(rule_text):
    """Numeric bounds the rule states in its own text, as (low, high, unit) or None.

    Only fires when the rule carries at least two numbers sharing a unit, which is
    what a stated band looks like. A rule that states no numbers yields nothing and
    no band comparison is attempted, which is the honest outcome rather than a
    guessed one.
    """
    return bounds_reading(rule_text)[0]


# READING-A (issue #281 gap 15): a band read from a rule's own prose is taken only
# when the rule states exactly two figures, both in the band's measure. More figures
# in that measure, figures in another measure or with none beside them (another role:
# a year, a count, a clause number), or a figure whose marks are refused leave which
# two bound the band undecided, so the band is refused on the record, never formed
# from the smallest and the largest.
BAND_READING = "rule_band"
BAND_TOO_MANY_FIGURES = "band_too_many_figures"
BAND_MIXED_ROLES = "band_mixed_roles"


def bounds_reading(rule_text):
    """((low, high, unit) or None, refusal reason or None) for the band a rule states.

    No refusal where the rule states no band at all (no measure holds two figures and
    no figure is refused), which is the old honest outcome of no band comparison."""
    refused = []
    found = [(value, unit) for value, unit, _, _ in quantities(rule_text, refused=refused)]
    by_unit = defaultdict(list)
    for value, unit in found:
        by_unit[_unit_str(unit_exponents(unit))].append(value)
    banded = [unit for unit, values in by_unit.items() if unit and len(values) >= 2]
    if refused and len(found) + len(refused) >= 2:
        return None, AMBIGUOUS_SEPARATOR
    if not banded:
        return None, None
    unit = banded[0]
    if len(found) > 2:
        return None, (BAND_TOO_MANY_FIGURES if len(by_unit) == 1 else BAND_MIXED_ROLES)
    values = by_unit[unit]
    return (min(values), max(values), unit), None


# ---------------------------------------------------------------------------
# the arithmetic, in Python


def band_direct(scalars, columns):
    """Every figure of a unit a reference band can apply to, as [(label tuple, (value,
    unit))]: the scalars, then each column's cells under a row label."""
    direct = list(scalars.items())
    for label, values in sorted(columns.items()):
        for i, value_unit in enumerate(values):
            direct.append((label + ("row%d" % (i + 1),), value_unit))
    return direct


def _band_comparisons(scalars, columns, low, high, bound_unit):
    """Every comparison a band supports, as (relation, computed, agrees, stated_field,
    basis, labels).

    Shared by the rule-stated band and the reference-table band so the two can
    never drift into comparing different things. A value inside the band yields
    nothing for a direct comparison and an agreeing check for a ratio, exactly as
    the rule-stated path always did."""
    out = []
    for label, (value, unit) in band_direct(scalars, columns):
        if _unit_str(unit_exponents(unit)) != bound_unit:
            continue
        if value > high:
            relation, agrees = "above_band", False
        elif value < low:
            relation, agrees = "below_band", False
        else:
            # IN RANGE IS STILL COMPUTED. This branch used to emit nothing for a
            # value inside its band, which plan_calls then read as "nothing could be
            # computed for this pair" and sent to the model. The first corpus with
            # one figure per unit made 35 calls for 29 pairs because of it: Python
            # had decided every one of those values was fine and asked anyway. An
            # agreeing check, the same idiom the ratio branch below already uses,
            # marks the pair settled and costs no call.
            relation, agrees = "ratio_out_of_range", True
        out.append((relation, value, agrees, " ".join(label),
                    "%s against the range" % " ".join(label), (label,)))
    items = sorted(scalars.items())
    for la, (va, ua) in items:
        for lb, (vb, ub) in items:
            if la == lb or vb == 0:
                continue
            if _unit_str(_divide(ua, ub)) != bound_unit:
                continue
            ratio = va / vb
            if ratio > high:
                relation, agrees = "above_band", False
            elif ratio < low:
                relation, agrees = "below_band", False
            else:
                relation, agrees = "ratio_out_of_range", True
            out.append((relation, round(ratio, 6), agrees, "",
                        "%s divided by %s" % (" ".join(la), " ".join(lb)), (la, lb)))
    return out


def compute_checks(scalars, columns, *, rule_text="", row_counts=None,
                   needed=None, present_labels=None, reference_bands=(),
                   vocabulary=None, unit_labels=None, unit_text="",
                   duration_bound=None, refusals=None, unit_id="", rule_id=""):
    """Every comparison the figures themselves support. The model computes nothing.

    Four families, each proposed mechanically:
      sum_mismatch      a column summed against the scalar whose label contains the
                        column's label words
      product_mismatch  a scalar against the product of two fields whose units
                        multiply to the scalar's unit
      ratio_out_of_range / above_band / below_band
                        a ratio of two fields against bounds the RULE ITSELF states
      unit_mismatch     (RELATIONS-A) a stated total, or a figure a band applies
                        to, written in another measure than its column's or its
                        band's, by a decimal prefix on the same base; the figure is
                        converted and its sum or band is read in that measure. One
                        that does not convert is refused into `refusals`
      date_window       (Job C) the gap between two timestamps this unit states,
                        against a bound read from the reference corpus's own
                        prose, when the rule names a date pair AND a bound is
                        supplied (duration_bound); no duration is computed
                        without both, and neither is guessed at
    """
    checks = []

    # A column that parsed fewer values than its table has rows has a hole in it.
    # This is how a blank cell becomes a finding rather than a silence: the table
    # itself says how many rows there are, so the absence is measurable.
    for col_label, expected in sorted((row_counts or {}).items()):
        got = len(columns.get(col_label, []))
        if expected and got < expected:
            checks.append({
                "relation": "missing_field",
                "computed": got, "computed_unit": "values",
                "stated": expected, "stated_unit": "rows",
                "agrees": False,
                "basis": "%s is filled in %d of %d rows" % (" ".join(col_label), got, expected),
                "stated_field": " ".join(col_label),
            })

    # A field the RULE names, that this unit does not carry at all.
    #
    # Presence is judged against the unit's own LABELS, not against the numeric
    # maps. A field whose value is text ("Region: <name>") is present but has no
    # number, and checking the numeric maps reported every such field as missing
    # on every unit. That was 8 false positives out of 18 on the operator's
    # document before this was fixed.
    present = set(present_labels) if present_labels is not None else (
        set(scalars) | set(columns or {}))
    for label in sorted(needed or ()):
        if label in present:
            continue
        checks.append({
            "relation": "missing_field",
            "computed": 0, "computed_unit": "values",
            "stated": 1, "stated_unit": "required",
            "agrees": False,
            "basis": "the rule names %s and this unit does not carry it" % " ".join(label),
            "stated_field": " ".join(label),
        })

    for col_label, values in sorted(columns.items()):
        if len(values) < 2:
            continue
        col_unit = values[0][1]
        if not col_unit:
            # A column with no unit anywhere is an identifier column, not a
            # measurement. Summing parcel numbers would be arithmetic about nothing.
            continue
        if not all(_same_unit(u, col_unit) for _, u in values):
            continue
        total = math.fsum(v for v, _ in values)
        for label, (value, unit) in sorted(scalars.items()):
            if not set(col_label) < set(label):
                continue
            if not _same_unit(unit, col_unit):
                # RELATIONS-A: written in another measure; read below.
                continue
            checks.append({
                "relation": "sum_mismatch",
                "computed": round(total, 6), "computed_unit": col_unit,
                "stated": value, "stated_unit": unit,
                "agrees": _close(total, value),
                "basis": "sum of %d values under %s" % (len(values), " ".join(col_label)),
                "stated_field": " ".join(label),
                # Reader check RC1: the reader is told WHICH values were added.
                "addend_field": " ".join(col_label),
                "addends": [v for v, _ in values],
            })

    # RELATIONS-A: a stated total written in another measure than its column.
    checks.extend(relation_checks.column_unit_checks(scalars, columns, unit_id=unit_id,
                                                     refusals=refusals))

    items = sorted(scalars.items())
    for i, (la, (va, ua)) in enumerate(items):
        for lb, (vb, ub) in items[i + 1:]:
            product_unit = _multiply(ua, ub)
            if not product_unit:
                continue
            for lc, (vc, uc) in items:
                if lc in (la, lb):
                    continue
                if unit_exponents(uc) != product_unit:
                    continue
                computed = va * vb
                checks.append({
                    "relation": "product_mismatch",
                    "computed": round(computed, 6), "computed_unit": _unit_str(product_unit),
                    "stated": vc, "stated_unit": uc,
                    "agrees": _close(computed, vc),
                    "basis": "%s times %s" % (" ".join(la), " ".join(lb)),
                    "stated_field": " ".join(lc),
                    # Reader check RC1: the two factors, named and with their values.
                    "factor_fields": [" ".join(la), " ".join(lb)],
                    "factors": [va, vb],
                })

    bounds, band_refused = bounds_reading(rule_text)
    if band_refused:
        # READING-A (gap 15): the rule's own band is not decided by its figures; on the
        # record once per rule, at no part (the rule's text, not the unit, is unread).
        relation_checks._refuse(refusals, "", rule_id, BAND_READING, band_refused,
                                figures=[v for v, _u, _s, _e in quantities(rule_text)])
    if bounds:
        low, high, bound_unit = bounds
        # A band can sit on a VALUE, not only on a ratio. A rule saying a
        # figure must lie inside a range is the commonest kind there is, and
        # the first version only ever compared ratios, so a direct band was
        # never checked at all. Found by a gate check, not by reading.
        direct = list(scalars.items())
        for label, values in sorted(columns.items()):
            for i, value_unit in enumerate(values):
                direct.append((label + ("row%d" % (i + 1),), value_unit))
        # R6: a band the rule STATES applies to the fields the rule NAMES, when it
        # names any this unit carries. It used to apply to every figure in the unit
        # sharing the bound's unit of measure. Measured on the first negotiation
        # corpus: a rule reading "the year one increase must sit inside 15% to 20%"
        # was compared against the general wage increase total and the year two,
        # three and four increases, five false band records on one unit, one of
        # which reached the deliverable as an amendment. This is the same rule R1
        # established for a band read off a reference table (the rule must name the
        # range column), which was never applied to a band the rule states itself.
        # A rule that names no field of this unit keeps the old behaviour, because
        # otherwise it could never fire at all.
        named_here = {lbl for lbl in (needed or ()) if lbl in scalars or lbl in columns}
        if named_here:
            direct = [(lbl, v) for lbl, v in direct
                      if lbl in named_here or lbl[:-1] in named_here]
        # RELATIONS-A: a named figure written in another measure than the band.
        for check in relation_checks.band_unit_checks(
                direct, low, high, bound_unit, unit_id=unit_id, rule_id=rule_id, refusals=refusals,
                refuse_labels=named_here):
            check.pop("_labels", None)
            checks.append(check)
        for label, (value, unit) in direct:
            if _unit_str(unit_exponents(unit)) != bound_unit:
                continue
            if value > high:
                relation, agrees = "above_band", False
            elif value < low:
                relation, agrees = "below_band", False
            else:
                continue
            checks.append({
                "relation": relation,
                "computed": value, "computed_unit": bound_unit,
                "stated": None, "stated_unit": bound_unit,
                "band_low": low, "band_high": high,
                "agrees": agrees,
                "basis": "%s against the range the rule states" % " ".join(label),
                "stated_field": " ".join(label),
            })
        for la, (va, ua) in items:
            for lb, (vb, ub) in items:
                if la == lb or vb == 0:
                    continue
                ratio_unit = _divide(ua, ub)
                if _unit_str(ratio_unit) != bound_unit:
                    continue
                ratio = va / vb
                if ratio > high:
                    relation, agrees = "above_band", False
                elif ratio < low:
                    relation, agrees = "below_band", False
                else:
                    relation, agrees = "ratio_out_of_range", True
                checks.append({
                    "relation": relation,
                    "computed": round(ratio, 6), "computed_unit": bound_unit,
                    "stated": None, "stated_unit": bound_unit,
                    "band_low": low, "band_high": high,
                    "agrees": agrees,
                    "basis": "%s divided by %s" % (" ".join(la), " ".join(lb)),
                    "stated_field": "",
                })

    # R1: a band that lives in the reference corpus's own TABLE, not in the rule.
    # The rule points at the table; reference_tables matched this unit to a row and
    # read (low, high, unit) off it. The comparison below is the same one the
    # rule-stated path makes, so a table band and a rule band are judged alike, and
    # the finding cites the reference PASSAGE the band came from rather than
    # whatever excerpt happened to be in the prompt.
    for band in reference_bands or ():
        low, high, bound_unit = band["low"], band["high"], band["unit"]
        # RELATIONS-A: a figure written in another measure than the table's band,
        # citing the passage the band came from, as every table band does.
        for check in relation_checks.band_unit_checks(
                band_direct(scalars, columns), low, high, bound_unit, unit_id=unit_id, rule_id=rule_id,
                refusals=refusals,
                refuse_labels={lbl for lbl in (needed or ()) if lbl in scalars or lbl in columns}):
            check["ref_id"] = band.get("ref_id") or ""
            check["band_row"] = band.get("row_label") or ""
            labels = check.pop("_labels", ())
            if check["relation"] == "below_band":
                # The same low-side condition every table band's low side gets.
                import reference_tables

                used = set(band.get("key_labels") or ()) | set(labels)
                condition, verdict = reference_tables.low_side_condition(
                    rule_text, vocabulary, used, unit_labels)
                if verdict == "model":
                    check["conditional_on"] = [" ".join(c) for c in condition]
            checks.append(check)
        for relation, computed, agrees, stated_field, basis, labels in _band_comparisons(
                scalars, columns, low, high, bound_unit):
            check = {
                "relation": relation,
                "computed": computed, "computed_unit": bound_unit,
                "stated": None, "stated_unit": bound_unit,
                "band_low": low, "band_high": high,
                "agrees": agrees,
                "basis": "%s against %s in the reference corpus" % (
                    basis, band.get("row_label") or "the matched row"),
                "stated_field": stated_field,
                "ref_id": band.get("ref_id") or "",
                "band_row": band.get("row_label") or "",
            }
            if relation == "below_band":
                # The low side can carry a condition the figures alone cannot
                # settle. Whether it does is decided from the rule's own named
                # fields against this comparison's fields, never from prose.
                import reference_tables

                used = set(band.get("key_labels") or ()) | set(labels)
                condition, verdict = reference_tables.low_side_condition(
                    rule_text, vocabulary, used, unit_labels)
                if verdict == "model":
                    check["conditional_on"] = [" ".join(c) for c in condition]
            checks.append(check)

    # Job C: two of the device rules say "state the two timestamps and the
    # gap between them", an instruction to compute, not to judge. The rule
    # must both connect to a date pair this unit states (date_pair_for_rule,
    # refusing rather than guessing on any ambiguity) AND have a bound the
    # caller found in the reference corpus's own prose (duration_bound,
    # reference_tables.scalar_bound_from_entries, computed once per rule by
    # the caller the same way reference_bands already is): with only one of
    # the two, nothing is computed and the pair still gets its call, the same
    # honest outcome bounds_from_rule already gives a rule with no bound.
    if duration_bound is not None and unit_text:
        # READING-A (gap 2): a label line writing a date in a form the reader does not
        # read gets no check, and says so rather than staying silent.
        for label, _count in unread_date_lines(unit_text):
            relation_checks._refuse(refusals, unit_id, rule_id, "date_window",
                                    DATE_FORM_NOT_READ, fields=[" ".join(label)])
        pair = date_pair_for_rule(unit_text, rule_text)
        if pair is not None:
            earlier, earlier_label, later, later_label, has_time = pair
            bound_value, bound_unit, bound_ref = duration_bound
            gap_seconds = abs((later - earlier).total_seconds())
            gap_by_unit = {"hours": gap_seconds / 3600.0, "days": gap_seconds / 86400.0}
            # The gap unit must match the bound's own unit exactly (hours or
            # days, the only two either device rule states); a bound in a
            # unit this reader does not recognise computes nothing rather
            # than converting through an assumed calendar.
            if bound_unit in gap_by_unit:
                gap = gap_by_unit[bound_unit]
                agrees = gap <= bound_value or _close(gap, bound_value)
                checks.append({
                    "relation": "date_window",
                    "computed": round(gap, 6), "computed_unit": bound_unit,
                    "stated": bound_value, "stated_unit": bound_unit,
                    "agrees": agrees,
                    "basis": "%s to %s, %s in the reference corpus" % (
                        earlier_label, later_label,
                        ("a %s gap" % bound_unit)),
                    "stated_field": earlier_label,
                    "ref_id": bound_ref,
                    # READING-A (gap 16): the gap is a duration; which date comes first
                    # is not checked, and the record says so.
                    "order_checked": False,
                })
                relation_checks._refuse(refusals, unit_id, rule_id, "date_window",
                                        DATE_ORDER_NOT_CHECKED,
                                        fields=[earlier_label, later_label])
    return checks


def _close(a, b):
    if a is None or b is None:
        return False
    if abs(a - b) <= ABS_TOLERANCE:
        return True
    scale = max(abs(a), abs(b), 1e-12)
    return abs(a - b) / scale <= REL_TOLERANCE


def disagreements(checks):
    """Only the computed comparisons that do NOT agree."""
    return [c for c in checks if not c.get("agrees")]


# ---------------------------------------------------------------------------
# the judging call


def adjacent_units(unit, unit_texts):
    """The unit immediately before and after `unit`, by index, or None for either.

    docs/api/UNIT_CONTEXT_DESIGN.md, option B: the narrowest addition that can
    catch a provision that is only wrong, or only sound, beside its neighbor,
    without giving back wide mode's whole-document framing. `unit_texts` is
    whatever map the caller already built (pipeline.py's unit_text, keyed by
    unit_id, every value carrying "index" since the order fix). This function
    does not care about the map's keys, only its values' own "index" field:
    it scans for the two values whose index is exactly one less and one more
    than `unit`'s own, so it works identically whether the caller's dict
    happens to be keyed by unit_id, by index, or by anything else.

    A unit missing "index" (a caller on the old, pre-fix shape, or a
    hand-built fixture that never set it) returns (None, None) for both
    rather than guessing from list position: this function has exactly one
    source of truth for adjacency, index, and no fallback that could point at
    the wrong unit while looking like it worked.
    """
    idx = unit.get("index")
    if idx is None:
        return None, None
    prev_unit = next((u for u in (unit_texts or {}).values()
                      if isinstance(u, dict) and u.get("index") == idx - 1), None)
    next_unit = next((u for u in (unit_texts or {}).values()
                      if isinstance(u, dict) and u.get("index") == idx + 1), None)
    return prev_unit, next_unit


def resolve_unless(rule, rules_by_id, fields_present):
    """Resolve a rule's conditional suspensions against the registry and the unit.

    Returns (suspended, detail). `suspended` is True when a condition holds, so
    the rule does not fire on this unit. `detail` lists every condition with what
    it resolved to, so a reader can see why a rule did or did not apply.

    TWO EDGES, both settled here rather than left to shape alone:

    1. A FIELD NAMED LIKE A RULE. The parser decides kind by shape, so a document
       field literally called "conv-status" parses as a rule condition. Registry
       MEMBERSHIP settles it: a rule-shaped target naming no rule the registry
       holds is re-read as a field condition, which is the correct reading for
       such a field and costs nothing when the target really was a typo.

    2. A RULE CONDITION NAMING A RULE THAT DOES NOT EXIST. After edge 1 that can
       only be a target matching nothing at all. It resolves to UNRESOLVED, and
       an unresolved condition NEVER suspends: a suspension that cannot be
       checked must not silently switch the rule off. The detail says so, so the
       operator can see a dangling reference rather than a rule quietly not
       firing.
    """
    detail = []
    suspended = False
    have = {pairing_map._norm_label(label) for label in (fields_present or [])}
    for cond in (rule.get("unless") or []):
        target = str(cond.get("target") or "").strip().lower()
        kind = cond.get("kind")
        if kind == "rule":
            known = any(target in (str(r.get("id") or "").lower(),
                                   str(r.get("category") or "").lower())
                        for r in (rules_by_id or {}).values())
            if not known:
                # Edge 1: re-read as a field before calling it unresolved.
                if pairing_map._norm_label(target) in have:
                    detail.append({"target": target, "kind": "field",
                                   "resolved": "present", "suspends": True,
                                   "note": "rule-shaped target names no rule; "
                                           "read as a field the unit carries"})
                    suspended = True
                    continue
                detail.append({"target": target, "kind": "rule",
                               "resolved": "unresolved", "suspends": False,
                               "note": "names no rule in the registry and no "
                                       "field on this unit; an unresolved "
                                       "condition never suspends"})
                continue
            # A known rule: the suspension depends on that rule, which this
            # function does not evaluate. Reported, never assumed either way.
            detail.append({"target": target, "kind": "rule",
                           "resolved": "known", "suspends": False,
                           "note": "resolved to a rule in the registry; the "
                                   "qualifying rule travels in the payload and "
                                   "the judgement is the model's, not Python's"})
            continue
        present = pairing_map._norm_label(target) in have
        detail.append({"target": target, "kind": "field",
                       "resolved": "present" if present else "absent",
                       "suspends": present})
        if present:
            suspended = True
    return suspended, detail


def build_pair_payload(*, unit, rule, checks, refs=None, source_rule_id="",
                       unit_texts=None, document_units=None, qualifying_rules=None):
    """The work payload for one (unit, rule) pair.

    Carries the computed values and NOT the arithmetic. The model is asked whether
    the discrepancy is material and how to state it for a reader; it is never asked
    what the figures add up to, because H1 measured that it cannot do it.

    unit_texts (docs/api/UNIT_CONTEXT_DESIGN.md, option B): when given, the
    immediately preceding and following unit's own text is attached under
    NEW, SEPARATELY NAMED fields (preceding_unit_text/following_unit_text),
    never merged into document_text. This is the operator's own requirement,
    proven here rather than asserted: a model reading this payload can tell
    the unit it is judging from its neighbors by FIELD NAME ALONE, before
    reading a single word of content, because "document_text" (what is being
    judged, unchanged, still exactly one unit's own text, this function's
    contract to every existing caller is unbroken) and
    "preceding_unit_text"/"following_unit_text" (what surrounds it) are
    different keys carrying different, non-overlapping strings; a payload
    dict has no way to let two fields collide into one, so this separation
    holds by construction, not by convention. neighbor_note states in words
    what the field names already state in structure: read the neighbors for
    whether they bear on this unit, do not judge the neighbors themselves,
    do not cite them as the passage under review. Absent when unit_texts is
    not given (every existing caller of this function before today), so the
    contract change is additive: a caller that does not opt in sees no new
    fields at all, not empty ones.

    document_units (docs/api/UNIT_CONTEXT_DESIGN.md, option D, already built
    into the wide-mode payload at pipeline.py's document_units block, reused
    here rather than duplicated): the ordered id/title list for the whole
    document, when given, under "document_map", with structure_note stating
    plainly it is orientation, not evidence: titles only, no unit's own text,
    nothing here answers what a neighbor SAYS, only where it sits.
    """
    disagree = disagreements(checks)
    payload = {
        "task": "paired_review",
        "document_id": unit["unit_id"],
        "document_name": unit.get("title") or unit["unit_id"],
        "unit_id": unit["unit_id"],
        "document_text": unit.get("text", ""),
        "rule_id": rule["id"],
        "rule_text": rule.get("rule", ""),
        # A rule this one is suspended by, carried WITH it. A model asked about
        # an exception in isolation from the rule it qualifies gives the wrong
        # answer however well it reads, so when this rule declares
        # [unless: CONV-X] the text of CONV-X travels in the same payload. Empty
        # for the ordinary case, so a pair with no qualifying rule is unchanged.
        "qualified_by": [
            {"rule_id": q.get("id"), "rule_text": q.get("rule", ""),
             "source_rule_id": q.get("category")}
            for q in (qualifying_rules or []) if q],
        "evaluate_against": [rule["id"]],
        "computed_comparisons": [
            {
                "relation": c["relation"],
                "computed_value": c["computed"],
                "computed_unit": c["computed_unit"],
                "stated_value": c["stated"],
                "stated_unit": c["stated_unit"],
                "stated_field": c.get("stated_field", ""),
                "basis": c["basis"],
                "band_low": c.get("band_low"),
                "band_high": c.get("band_high"),
            }
            for c in disagree
        ],
        "arithmetic_note": (
            "The comparisons above were computed in code from this unit's own "
            "figures. Do not recompute them and do not perform any arithmetic. "
            "Decide only whether the difference is material under the rule, and "
            "write one explanation a person can read."
        ),
    }
    if source_rule_id:
        payload["source_rule_id"] = source_rule_id
    if refs:
        payload["reference_index_excerpt"] = refs
    if unit_texts is not None:
        prev_unit, next_unit = adjacent_units(unit, unit_texts)
        if prev_unit is not None:
            payload["preceding_unit_text"] = prev_unit.get("text", "")
        if next_unit is not None:
            payload["following_unit_text"] = next_unit.get("text", "")
        if prev_unit is not None or next_unit is not None:
            payload["neighbor_note"] = (
                "preceding_unit_text and following_unit_text, when present, are the "
                "units immediately before and after the one you are judging (document_text "
                "above), given so you can tell whether either one changes what this unit "
                "means, for example because one creates an exception the other's own text "
                "does not state, or because one contradicts what this unit states. They "
                "are context, not evidence: do not evaluate them against the rule, do not "
                "cite them as the passage under review, and do not treat anything they say "
                "as this unit's own statement. Your evaluation is still about document_text "
                "alone, against rule_text alone."
            )
    if document_units:
        payload["document_map"] = [
            {"unit_id": u.get("unit_id"), "title": u.get("title", "")}
            for u in document_units
        ]
        payload["structure_note"] = (
            "document_map lists every unit in this document, in order, by id and title "
            "only: no unit's own text is in it. It is orientation, not evidence, for "
            "seeing where the unit you are judging sits in the document's overall shape. "
            "Do not treat it as a summary of what any unit says, and do not cite it as a "
            "source: it names units, it does not describe their content."
        )
    return payload


# Reader check RC1: the fields a check carries that say WHICH figures were added
# (a sum) or multiplied (a product), copied onto the Finding record.
# RELATIONS-A adds the three figures of a rate (named, with their values) and, for a
# copy or a carry, the other unit the compared figure was read from and its label.
RELATION_DETAIL_FIELDS = ("addend_field", "addends", "factor_fields", "factors",
                          "rate_fields", "rate_figures", "compared_unit_id", "compared_field")


_NO_UNIT_REF = object()


def unit_ref_for(doc, unit_id):
    """The unit's own passage (or None, unplaced) when phase 5.5 placed this
    document's units (doc["_unit_refs"]); otherwise the marker that keeps the
    old citation, for a caller that never placed units."""
    if not isinstance(doc, dict) or "_unit_refs" not in doc:
        return _NO_UNIT_REF
    return (doc.get("_unit_refs") or {}).get(unit_id)


def attach_compared_unit_refs(checks, doc):
    """RELATIONS-A: a copy or carry compares a figure read from ANOTHER unit; that
    unit's own passage, when phase 5.5 placed it (doc["_unit_refs"]), is cited as
    where the compared figure came from (`ref_ids`, so `compared_with_refs`), never
    as the finding's location. A check that already carries a compared passage, or
    names no other unit, or whose other unit Python could not place, is unchanged."""
    for check in checks or ():
        other = check.get("compared_unit_id") if isinstance(check, dict) else None
        if not other or check.get("ref_ids") or check.get("ref_id"):
            continue
        ref = unit_ref_for(doc, other)
        if ref and ref is not _NO_UNIT_REF:
            check["ref_ids"] = [str(ref)]
    return checks


def finding_from_check(*, unit_id, rule, check, source_rule_id="", refs=None,
                       explanation="", unit_ref=_NO_UNIT_REF):
    """A typed Finding record built from a COMPUTED comparison.

    The values in the record are the ones Python computed. Whatever the model says
    about materiality lands in `explanation` and nowhere else, so a wrong sentence
    can never change a figure.

    unit_ref (S2 checker A8): passed by the paired review, the REF-* of the unit's
    own passage as Python placed it, or None when Python could not place it. Then
    the record cites that passage alone (`ref`, `source_refs`), or nothing at the
    document level, and a passage a compared figure came from (a reference table,
    a duration bound) is carried apart in `compared_with_refs`. Not passed, the
    citation is exactly what it was (the excerpt refs, or the compared passage).
    """
    # R1: a band read off a reference table cites THAT passage. Anything else
    # cites whatever excerpt happened to be in the prompt, which is not what the
    # finding actually rests on.
    band_ref = str(check.get("ref_id") or "")
    # R6: a prior-version check carries every citation of the earlier statement
    # (a line and a summary table may both state it). Existing checks carry no
    # ref_ids, so their citation is byte-identical to before.
    compared = [str(r) for r in (check.get("ref_ids") or []) if r] or ([band_ref] if band_ref else [])
    if unit_ref is _NO_UNIT_REF:
        cited = compared or list(refs or [])
    else:
        cited = [str(unit_ref)] if unit_ref else []
    item = {
        "ref": (cited or ["document-level"])[0],
        "kind": "finding",
        "confidence": "CONFIDENT",
        "rule_id": rule["id"],
        "unit_id": unit_id,
        "relation": check["relation"],
        "record_verdict": "ok" if check.get("agrees") else "irregular",
        "value_a": check["computed"],
        "unit_a": check["computed_unit"] or "1",
        "source_refs": cited,
        "explanation": explanation or _default_explanation(check),
    }
    if check.get("computed") is None:
        # R6: absent_since_prior has nothing to state as value_a; the earlier
        # figure travels as value_b below. An empty value_a is omitted, never None.
        item.pop("value_a")
        item.pop("unit_a")
    # A low-side result the rule qualifies is carried with its condition named, so
    # nothing downstream can promote it to a settled irregularity behind the
    # operator's back. Flat, per INFRA-037: an array of scalars.
    if check.get("conditional_on"):
        item["conditional_on"] = list(check["conditional_on"])
    if check.get("stated") is not None:
        item["value_b"] = check["stated"]
        item["unit_b"] = check["stated_unit"] or "1"
    elif check.get("band_low") is not None or check.get("band_high") is not None:
        # refine R2: report the bound that was actually CROSSED. This used to take
        # band_high unconditionally, so a below_band finding stated the top of the
        # range as the figure it fell short of, which is the wrong number in the
        # one sentence a reader checks.
        bound = (check.get("band_low") if check["relation"] == "below_band"
                 else check.get("band_high"))
        if bound is None:
            bound = check.get("band_high") if check.get("band_high") is not None \
                else check.get("band_low")
        item["value_b"] = bound
        item["unit_b"] = check["computed_unit"] or "1"
    if source_rule_id:
        item["source_rule_id"] = source_rule_id
    # R6 / INFRA-044: the optional comparison fields, set whenever the check carries
    # them. field_label is set for EVERY relation with a named field, so a consumer
    # can join a band record to a prior record on (unit_id, field_label).
    if check.get("stated_field"):
        item["field_label"] = str(check["stated_field"])
    if check.get("delta") is not None:
        item["delta"] = check["delta"]
    if check.get("band_distance_change") is not None:
        item["band_distance_change"] = check["band_distance_change"]
    # Reader check RC1: what was added or multiplied, named, as flat scalars.
    for key in RELATION_DETAIL_FIELDS:
        if check.get(key) not in (None, "", []):
            item[key] = check[key]
    # Reader check RC2: a citation that names where the COMPARED figure came from
    # (a reference table, a prior statement, a duration bound) is kept apart from
    # the unit's own passage, so the amendment can say which is which.
    if compared:
        item["compared_with_refs"] = list(compared)
    # S2a: the explanation says who wrote it. A sentence a judging model supplied
    # is marked as the model's; with none, Python writes the plain sentence from
    # the figures it computed (the same sentence an amendment leads with), so the
    # reader never meets the internal comparison basis as prose.
    if explanation:
        item["explanation_by"] = finding_record.WRITTEN_BY_MODEL
    elif str(check.get("relation") or "") not in finding_record.PRIOR_RELATIONS:
        item["explanation"] = computed_sentence(item)
    return item


def _default_explanation(check):
    relation = str(check.get("relation") or "")
    if relation in finding_record.PRIOR_RELATIONS:
        field = check.get("stated_field") or "the field"
        if relation == "unchanged_from_prior":
            return "%s is %s %s, unchanged from the earlier document." % (
                field, check["computed"], check["computed_unit"])
        if relation == "absent_since_prior":
            return "%s was %s %s in the earlier document and is not stated here." % (
                field, check["stated"], check["stated_unit"])
        sentence = "%s is %s %s, changed from %s %s in the earlier document (delta %+g %s)." % (
            field, check["computed"], check["computed_unit"], check["stated"],
            check["stated_unit"], check.get("delta") or 0.0, check["computed_unit"])
        if check.get("band_distance_change") is not None:
            direction = "toward" if relation == "moved_toward" else (
                "away from" if relation == "moved_away" else "relative to")
            sentence += " It moved %s the band the rule states (%s to %s), by %+g %s." % (
                direction, check.get("band_low"), check.get("band_high"),
                check["band_distance_change"], check["computed_unit"])
        return sentence
    # S2a: every other relation is explained by computed_sentence, written from
    # the typed record once it exists (finding_from_check). The comparison
    # `basis` is an internal label for the arithmetic, never reader prose: read
    # as prose it produced "measured value against the range against Sodium in
    # the reference corpus gives ..." and "0 values against a stated 1 required".
    return ""


def _key_part(value):
    """A value as part of a set key. A model's reply can hold a list or an object in any
    field, and a key must not stop the run."""
    return value if value is None or isinstance(value, (str, int, float)) else json.dumps(value, sort_keys=True, default=str)


def dedupe(items):
    """One finding per (unit_id, rule_id, relation, basis of the comparison)."""
    seen, out = set(), []
    for item in items or []:
        key = (item.get("unit_id"), item.get("rule_id"), item.get("relation"),
               item.get("value_a"), item.get("value_b"))
        if item.get("relation") in finding_record.PRIOR_RELATIONS:
            # R6: two fields of one unit may hold the same figure under the same
            # rule (two terms both unchanged at 45 kes). They are two records.
            key += (item.get("field_label"),)
        if item.get("relation") in finding_record.TEXT_RELATIONS:
            # INFRA-046: no figures to tell two contradictions of one unit apart;
            # their passages do, in either order and whatever their spacing or case.
            key += tuple(sorted((_squash(item.get("quote")), _squash(item.get("quote_b")))))
            # INFRA-047: one sentence repeated in two other units is two records.
            key += (item.get("compared_unit_id"),)
        key = tuple(_key_part(part) for part in key)
        if key in seen:
            continue
        seen.add(key)
        out.append(item)
    return out


BAND_RELATIONS = ("above_band", "below_band", "ratio_out_of_range")


def _absence_check(label):
    """The computed check for a declared required field a unit in scope lacks
    (D, option 2). Same shape as compute_checks' own missing_field check, so
    finding_from_check mints it the same way: Python's 0 of 1 required."""
    return {"relation": "missing_field", "computed": 0, "computed_unit": "values",
            "stated": 1, "stated_unit": "required", "agrees": False,
            "basis": "the rule declares %s required and this unit does not carry it" % " ".join(label),
            "stated_field": " ".join(label)}


def refuses_judged_absence(item, rule, fields_present):
    """True when a judged item claims a field is MISSING from a unit that
    Python has already parsed as carrying it.

    Where Python can settle it, Python settles it: the same discipline that
    already makes the arithmetic outrank the model, applied to the one claim a
    judged-absence call can make that Python can disprove outright.

    A judged-absence call asks the model whether a scoped rule's requirement
    applies to one unit and is met, because the rule declares no required field
    and the condition has to be read from its text. The unit is in scope
    BECAUSE it carries the field the scope declares. So a missing_field verdict
    on such a unit contradicts the very fact that put it in scope: the unit
    could not have been paired at all if the field were absent.

    THREE refusals, and the first two are about FORM, not truth.

    0. A missing_field claim with NO QUOTE is refused. An absence claim is the
       one claim the document itself can refute, and the one the model invents
       most; a quote is what makes it checkable at all. Required here, at the
       point of judging, and deliberately NOT in the contract's "required" list:
       putting it there would mark every finding of every past run a violation,
       including the 62 published on 2026-09-11. A contract applies from the
       commit that introduces it.

    1. A missing_field claim that names NO field is refused as malformed. Not
       because Python disproves it, but because it is not checkable: nothing
       can confirm it, cite it, or score it, and the operator's own D07-shaped
       rule already requires a finding to state the entry and the figures it
       concerns. This is the discipline the verifiability gate applies when it
       downgrades an affirmative finding that cites nothing. A model that spots
       a real absence and does not say which field is refused too: naming the
       field is the minimum for the claim to exist as a claim.

    2. A claim that DOES name a field is refused when the unit demonstrably
       carries that field, which Python has already parsed into fields_present.

    Inference about WHICH field an unnamed claim means is deliberately not
    attempted. Two such heuristics were tried and both suppressed a legitimate
    answer in gate check 209's fixture, whose rule is scoped on `device` and
    says "a device entry states a fault only when the fault window in the
    glossary allows it": a missing_field answer there is about the fault, not
    the device label. A third heuristic would have been a guess dressed as a
    rule.

    Measured on the clean twin (2026-09-12, run 479f3219): 9 of the 11 false
    positives were judged absences and ALL NINE named no field, while seven of
    them asserted a calibration authority signature missing from entries whose
    own parsed fields list it. On the flawed twin the same refusal removes the
    SPRUCE and VETCH items, which the scorer had counted as catches: the model
    emits a near-identical wrong sentence on both twins (on VETCH, that the
    document "does not mention the next calibration visit" when the entry
    states it in plain words), so those were coincidences that scored, not
    detections. Long-range recall falls 3/3 to 1/3 and the clean twin's false
    positives fall 11 to 2. Both numbers are reported as they are.

    Structural and domain-free: it knows no field name of its own, reads the
    rule's own scope declaration and the unit's own parsed labels through the
    one shared tokeniser, and touches only the missing_field relation."""
    if not isinstance(item, dict):
        return False
    if str(item.get("relation") or "") != "missing_field":
        return False
    if not str(item.get("quote") or "").strip():
        # An ABSENCE claim must show the words it rests on. This is the one
        # relation where the model invents most, and the one a quote can
        # actually check: the document itself refutes a false absence. A claim
        # with no quote cannot be checked against the text at all, so it is
        # refused for the same reason a claim naming no field is.
        #
        # FORWARD ONLY, and deliberately so: the requirement lives here, at the
        # point a reply is judged, and not in the contract's `required` list.
        # Putting it in `required` would mark every finding of every past run a
        # contract violation, including 62 already published on 2026-09-11.
        # A contract applies from the commit that introduces it.
        return True
    stated = item.get("stated_field") or item.get("field_label")
    claimed = pairing_map._norm_label(stated) if stated else ()
    if not claimed:
        # Names no field: not checkable, so not a finding.
        return True
    # Names a field: refuse only if the unit carries that very field.
    have = {pairing_map._norm_label(label) for label in (fields_present or [])}
    return claimed in have


def _squash(text):
    """Whitespace-folded, lowercased text, for comparing a quote against a unit
    without being defeated by a line break or a doubled space."""
    return " ".join(str(text or "").split()).lower()


def quote_not_in_unit(item, unit_text):
    """True when a finding quotes words that do NOT appear in the unit it is about.

    The claim a model makes about ABSENCE is the one claim it can make that the
    document itself refutes, and until now nothing checked it. Measured on the
    2026-09-11 clean twin: the model asserted that the document "does not
    mention the next calibration visit" for UNIT-VETCH, whose entry reads
    "Service record: last calibration visit 2026-01-01, next calibration visit
    logged 2026-03-15". It said the same thing, almost word for word, about the
    flawed twin. Nothing caught it, because the claim was checked for shape and
    never against the text.

    The contract now asks for a `quote`: the exact words the finding rests on,
    copied from the unit text the model was shown (that same text is sent to it
    as `document_text`). This compares the quote against the unit, folding
    whitespace and case so a line break cannot defeat it, and nothing else: no
    model, no embedding, no second call.

    Deliberately narrow. A finding with NO quote is not refused here, because
    the field is optional in the contract and most relations are settled by
    arithmetic that needs no quote; requiring one everywhere would turn every
    existing finding into a violation, which is not a measurement, it is a
    migration. Only a quote that is present AND absent from the unit is refused,
    which is the case the model can get wrong and Python can prove."""
    if not isinstance(item, dict):
        return False
    quote = item.get("quote")
    if not quote or not str(quote).strip():
        return False
    if not str(unit_text or "").strip():
        # No text to check against: unanswerable, so never a refusal.
        return False
    return _squash(quote) not in _squash(unit_text)


def absence_plans(unit, rule_ids, rules_by_id, present, *, required_fields_for=None):
    """D, option 2, Python first: for every rule paired on this unit that declares
    a scope, a plan per declared required field the unit does not carry
    (kind absence_computed, no call: Python decides), and for a scoped rule that
    declares NO required field, one narrow question for the model on this unit
    alone (kind absence_judged), since the requirement's condition then has to be
    read from the rule's text. A scoped rule's text-named fields are never
    requirements. Returns (plans, scoped rule ids)."""
    required_fields_for = required_fields_for or pairing_map.required_declaration
    plans, scoped = [], []
    for rule_id in rule_ids:
        rule = rules_by_id.get(rule_id)
        if not rule or not pairing_map.scope_declaration(rule):
            continue
        scoped.append(rule_id)
        required = required_fields_for(rule)
        if required:
            for label in sorted(required):
                if label not in present:
                    plans.append({"unit": unit, "rule": rule, "checks": [_absence_check(label)],
                                  "kind": "absence_computed"})
        else:
            plans.append({"unit": unit, "rule": rule, "checks": [], "kind": "absence_judged"})
    return plans, scoped


DURATION_RELATIONS = ("date_window",)
# The plans that put a question to a model on a unit's text alone (no computed figure).
MODEL_QUESTION_PLANS = ("absence_judged", "uncomputable")
HEADING_ONLY_UNIT = "the unit carries only its heading: no text to judge"


def plan_calls(units_by_id, pairs, rules_by_id, vocabulary, *, needed_fields_for=None,
               reference_bands_for=None, known_units=None, required_fields_for=None,
               duration_bound_for=None, suspension_sink=None, relation_refusal_sink=None,
               unasked_sink=None):
    """One judging call per DISTINCT computed disagreement, not per pair.

    Found by measuring the plan at H7 rather than by reading the code. A sum or a
    product does not depend on which rule is being applied: compute_checks ignores
    the rule text except to read bounds out of it. So a unit with one arithmetic
    mismatch and ten paired rules was producing that same mismatch ten times and
    asking the model about it ten times. On the operator's document that was 40
    calls and a projected 52 to 57 minutes, SLOWER than the 40.3 minute wide run
    paired mode replaced, which would have made the whole step a regression.

    The fix follows the arithmetic. Rule-independent checks (sums, products,
    missing fields) are computed ONCE per unit and judged once, attributed to a
    rule that names the fields involved. Only band checks, which read their bounds
    from a rule's own text, are computed per rule.

    RELATIONS-A: the rate, copy and carry checks read a rule's own words (which
    figures it names, which column and key), so they are computed per rule, each
    distinct check once, attributed to a rule that produced it; a plan whose rule
    produced any of them (agreeing or not) is settled. The unit mismatch of a
    stated total is rule-independent, computed with the sums. A comparison any of
    them could not decide is written to `relation_refusal_sink` (additive, like
    suspension_sink; None keeps no record).

    Returns a list of call specs: {unit, rule, checks, kind}.
    """
    needed_fields_for = needed_fields_for or (lambda text: set())
    by_unit = {}
    for unit_id, rule_id in pairs:
        # P2 (a): a rule declaring `[compare: passages]` is asked of pairs of passages, never of
        # a unit (passage_pairs); a unit plan would ask it twice.
        if (rules_by_id.get(rule_id) or {}).get("compare"):
            continue
        by_unit.setdefault(unit_id, []).append(rule_id)

    plans = []
    suspensions = []  # (unit, rule) pairs a conditional suspension took out
    for unit_id, rule_ids in by_unit.items():
        unit = units_by_id.get(unit_id)
        if unit is None:
            continue
        figure_refusals = []
        scalars, columns, row_counts = extract_fields(unit.get("text", ""), known_units,
                                                      refusals=figure_refusals)
        # Issue #281 gap 14: a sum over a column with merged cells is refused, visibly.
        for label in merged_columns(unit.get("text", "")):
            relation_checks._refuse(relation_refusal_sink, unit_id, "", relation_checks.SUM,
                                    relation_checks.SUM_OVER_MERGED_CELLS, field=" ".join(label))
        # READING-A (gap 3): a figure whose marks are refused is on the record at its unit.
        for row in figure_refusals:
            relation_checks._refuse(relation_refusal_sink, unit_id, "", FIGURE_READING,
                                    row["reason"], fields=[row["field"]], figures=[row["figure"]])
        present = pairing_map.unit_fields(unit.get("text", ""))
        # A rule whose conditional suspension holds on THIS unit does not fire
        # here. Without this the declaration parsed, travelled and drew a graph
        # edge while suspending nothing, which looks built and is not. The
        # suspension is per unit, so the same rule can be suspended on one entry
        # and in force on the next, which is what CONV-D01 actually says.
        suspended_here = []
        for rule_id in list(rule_ids):
            rule = rules_by_id.get(rule_id)
            if not rule or not rule.get("unless"):
                continue
            is_suspended, detail = resolve_unless(rule, rules_by_id, present)
            if is_suspended:
                suspended_here.append({"unit_id": unit_id, "rule_id": rule_id,
                                       "detail": detail})
        if suspended_here:
            rule_ids = [r for r in rule_ids
                        if r not in {s["rule_id"] for s in suspended_here}]
            suspensions.extend(suspended_here)
        # D, option 2: declared absences first (Python decides, or the model is
        # asked on this unit alone); a scoped rule contributes nothing to the
        # text-derived needed set, so a glossary label its text mentions is never
        # a requirement of an entry.
        declared, scoped_rule_ids = absence_plans(unit, rule_ids, rules_by_id, present,
                                                  required_fields_for=required_fields_for)
        plans.extend(declared)
        needed_union = set()
        for rule_id in rule_ids:
            rule = rules_by_id.get(rule_id)
            if rule and rule_id not in scoped_rule_ids:
                needed_union |= needed_fields_for(rule.get("rule", ""))

        # Rule-independent: computed once for the unit. date_window is excluded
        # for the same reason BAND_RELATIONS is: it depends on a specific
        # rule's own text (which date pair it names) and a duration_bound this
        # call was not given, so it is never actually produced here (an empty
        # rule_text names nothing, and duration_bound defaults to None), but
        # the exclusion is made explicit rather than relying on that silently.
        shared = [c for c in compute_checks(scalars, columns, rule_text="",
                                            row_counts=row_counts, needed=needed_union,
                                            present_labels=present, unit_id=unit_id,
                                            refusals=relation_refusal_sink)
                  if c["relation"] not in BAND_RELATIONS
                  and c["relation"] not in DURATION_RELATIONS]
        seen = set()
        for check in disagreements(shared):
            key = (check["relation"], check.get("basis"), check.get("computed"),
                   check.get("stated"))
            if key in seen:
                continue
            seen.add(key)
            if check["relation"] == relation_checks.UNIT:
                # D-198 (open item 76): a unit mismatch belongs to the rule whose
                # declaration reads its label or measure, never to the sum rule.
                chosen, why = relation_checks.measure_rule(check, rule_ids, rules_by_id)
                if chosen is None:
                    relation_checks._refuse(relation_refusal_sink, unit_id, "", relation_checks.UNIT,
                                            why, fields=[str(check.get("stated_field") or "")],
                                            units=[check.get("stated_unit"), check.get("computed_unit")])
                    continue
            else:
                chosen = _rule_for_check(check, rule_ids, rules_by_id, needed_fields_for)
            plans.append({"unit": unit, "rule": rules_by_id.get(chosen),
                          "checks": [check], "kind": "computed"})

        # Rule-dependent: a band lives in a rule's own text, or (R1) in a table in
        # the reference corpus that the rule points at, or (Job C) a duration
        # bound lives in the reference corpus's own prose, so each is computed
        # per rule. settled_rule_ids tracks every rule this loop reached a
        # verdict for, agreeing or not: an AGREEING band or duration (a value
        # in range, a gap inside its window) is still Python having answered
        # the question, and must not fall through to the uncomputable check
        # below, which cannot see either bound (both are external to the
        # rule's own text: a reference-table row and a reference-corpus
        # sentence, neither reachable from compute_checks(rule_text=...)
        # alone). Found while proving Job C: an out-of-range table band
        # DISAGREES and used to double-book (a correct "band" plan plus a
        # spurious "uncomputable" one asking the model the same question a
        # second time), a pre-existing defect in the R1 mechanism this
        # tracking now also closes, not only Job C's own new duration path.
        settled_rule_ids = set()
        # RELATIONS-A: each distinct rate, copy or carry check once, with the
        # rules that produced it, in rule order.
        related = {}
        for rule_id in rule_ids:
            rule = rules_by_id.get(rule_id)
            if not rule:
                continue
            text_of_rule = rule.get("rule", "")
            produced = (relation_checks.rate_checks(
                            scalars, text_of_rule, unit_text=unit.get("text", ""), unit_id=unit_id,
                            rule_id=rule_id, refusals=relation_refusal_sink)
                        + relation_checks.copy_checks(
                            unit, text_of_rule, units_by_id, rule_id=rule_id,
                            refusals=relation_refusal_sink, known_units=known_units)
                        + relation_checks.carry_checks(
                            unit, text_of_rule, units_by_id, rule_id=rule_id,
                            refusals=relation_refusal_sink, known_units=known_units))
            if produced and rule_settled_by(produced, text_of_rule, present, needed_fields_for):
                settled_rule_ids.add(rule_id)
            for check in produced:
                key = (check["relation"], check.get("stated_field"), check.get("computed"),
                       check.get("stated"), check.get("compared_unit_id"))
                related.setdefault(key, (check, []))[1].append(rule_id)
        for check, producers in related.values():
            if check.get("agrees"):
                continue
            chosen = _rule_for_check(check, producers, rules_by_id, needed_fields_for)
            plans.append({"unit": unit, "rule": rules_by_id.get(chosen), "checks": [check],
                          "kind": "computed"})
        band_unit_seen = set()
        for rule_id in rule_ids:
            rule = rules_by_id.get(rule_id)
            if not rule:
                continue
            bands = (reference_bands_for(unit.get("text", ""), rule)
                     if reference_bands_for else ())
            duration_bound = (duration_bound_for(rule) if duration_bound_for else None)
            rule_checks = compute_checks(scalars, columns,
                                         rule_text=rule.get("rule", ""),
                                         row_counts=row_counts,
                                         # R6: the band branch needs to know which
                                         # fields THIS rule names, or a stated band
                                         # is applied to every same-unit figure in
                                         # the unit. Only BAND_RELATIONS and
                                         # DURATION_RELATIONS are kept below, so the
                                         # missing_field checks this now also
                                         # computes are discarded here and still
                                         # come from the shared pass above.
                                         needed=needed_fields_for(rule.get("rule", "")),
                                         present_labels=present,
                                         reference_bands=bands,
                                         vocabulary=vocabulary,
                                         unit_labels=present,
                                         unit_text=unit.get("text", ""),
                                         duration_bound=duration_bound,
                                         unit_id=unit_id, rule_id=rule_id,
                                         refusals=relation_refusal_sink)
            band = [c for c in rule_checks if c["relation"] in BAND_RELATIONS]
            if band:
                settled_rule_ids.add(rule_id)
            for check in disagreements(band):
                plans.append({"unit": unit, "rule": rule, "checks": [check],
                              "kind": "band"})
            # RELATIONS-A: a figure in another measure than this rule's band, once
            # per unit and figure however many rules carry a band for it.
            for check in rule_checks:
                if not check.get("band_unit_mismatch"):
                    continue
                settled_rule_ids.add(rule_id)
                key = (check.get("stated_field"), check.get("stated"), check.get("stated_unit"))
                if key in band_unit_seen:
                    continue
                band_unit_seen.add(key)
                # D-198 (open item 76): attributed to the rule whose declaration
                # reads the figure's label or measure, or refused; the band rule
                # keeps its own band record (above_band, below_band) either way.
                chosen, why = relation_checks.measure_rule(check, rule_ids, rules_by_id)
                if chosen is None:
                    relation_checks._refuse(relation_refusal_sink, unit_id, rule_id, relation_checks.UNIT,
                                            why, fields=[str(check.get("stated_field") or "")],
                                            units=[check.get("stated_unit"), check.get("computed_unit")])
                    continue
                plans.append({"unit": unit, "rule": rules_by_id.get(chosen), "checks": [check],
                              "kind": "band"})
            duration = [c for c in rule_checks if c["relation"] in DURATION_RELATIONS]
            if duration:
                settled_rule_ids.add(rule_id)
            for check in disagreements(duration):
                plans.append({"unit": unit, "rule": rule, "checks": [check],
                              "kind": "duration"})

        # A rule that is BOTH scoped (absence_plans already declared its
        # absence_judged plan, unconditionally, before this loop ran) AND
        # settled here by a band or duration verdict: the Python-computed
        # answer is strictly better (it costs no call and cites real
        # figures, where absence_judged asks the model a now-redundant
        # generic question), so the declared absence_judged plan for this
        # (unit, rule) is dropped in favor of it. Found alongside the
        # pre-existing R1 double-booking this fix already closes for the
        # unscoped case: not yet observed on the device corpus (D04's and
        # D05's duration checks do not currently succeed there), but latent
        # the moment either rule's wording gap closes, so it is closed here
        # rather than shipped half-fixed. A scoped rule's absence_computed
        # plans (a declared required field genuinely missing) are never
        # touched: that is Python having already decided a different,
        # narrower question this loop does not re-ask.
        for rule_id in set(scoped_rule_ids) & settled_rule_ids:
            plans = [p for p in plans
                    if not (p["unit"] is unit and p["rule"].get("id") == rule_id
                            and p["kind"] == "absence_judged")]

        # A pair where nothing at all could be computed still needs the model, on
        # the text, for one unit against one rule.
        if not shared:
            for rule_id in rule_ids:
                rule = rules_by_id.get(rule_id)
                if rule is None or rule_id in scoped_rule_ids:
                    continue  # a scoped rule's question was planned above
                if rule_id in settled_rule_ids:
                    continue  # a band or duration verdict was planned above
                if not compute_checks(scalars, columns, rule_text=rule.get("rule", ""),
                                      row_counts=row_counts, needed=set(),
                                      present_labels=present):
                    plans.append({"unit": unit, "rule": rule, "checks": [],
                                  "kind": "uncomputable"})
        # D-S57 item 1 (lane/auditor): a unit that carries nothing but its heading has no text for a
        # model to judge, so neither model question is asked of it; each one not asked is recorded.
        if not pairing_map.carries_content(unit.get("text", "")):
            kept = []
            for plan in plans:
                if plan["unit"] is unit and plan["kind"] in MODEL_QUESTION_PLANS and plan["rule"] is not None:
                    if unasked_sink is not None:
                        unasked_sink.append({"unit_id": unit_id, "rule_id": plan["rule"].get("id"),
                                             "kind": plan["kind"], "reason": HEADING_ONLY_UNIT})
                    continue
                kept.append(plan)
            plans = kept
    # SEVEN-A: the suspension evidence leaves this function.
    #
    # It was accumulated here and discarded, which is the same reading-not-effect
    # shape TWO-E documents: the suspension CHANGED the plan (the important half,
    # and gated by check 237) but its RECORD reached nobody, so a scorer reading
    # the run could not tell a rule that was never assigned from one deliberately
    # withdrawn for this unit. Those are different facts and only one of them is
    # a coverage gap.
    #
    # Carried by an additive SINK rather than a changed return shape, the idiom
    # ensure_amendments_for_findings already uses for the same reason: a dozen
    # callers unpack this return, most of them in the gate, and changing its
    # shape to fix a reporting gap would be a worse trade. None (every caller
    # before today) means no tracking and byte-identical behaviour.
    #
    # This is EVIDENCE ONLY. SEVEN's three-state scoring is not built here.
    if suspension_sink is not None:
        suspension_sink.extend(suspensions)
    return [pl for pl in plans if pl["rule"] is not None]


def rule_settled_by(produced, rule_text, present, needed_fields_for):
    """D-198: whether the rate, copy or carry checks a rule produced answer everything the
    rule names on this unit. A rule that also names a label of the unit no such check
    read still asks something Python did not compute, so its other plans stay (the
    uncomputable model call included); only the comparison itself is settled."""
    named = {tuple(lb) for lb in needed_fields_for(rule_text) or () if tuple(lb) in present}
    read = set()
    for check in produced:
        read |= relation_checks.labels_read(check)
    return named <= read


def _rule_for_check(check, rule_ids, rules_by_id, needed_fields_for):
    """Attribute a rule-independent finding to a rule that names its field.

    The comparison is the same whichever rule prompted it, but the finding has to
    cite one, and the honest one is a rule that actually mentions the field the
    comparison is about. Falls back to the first paired rule when none does.
    """
    field = str(check.get("stated_field") or "")
    words = {w for w in field.lower().split() if w}
    basis_words = {w for w in str(check.get("basis") or "").lower().split() if w}
    # Scored by OVERLAP, not by containment. Containment was too strict to ever
    # fire: a sum finding on "total declared extent" was being compared against a
    # rule that names the column "extent", and {total, declared, extent} is not a
    # subset of {extent, plot}, so every finding fell through to the first paired
    # rule regardless of what any rule said. Found by a gate check.
    best, best_score = None, 0
    first = None
    for rule_id in rule_ids:
        rule = rules_by_id.get(rule_id)
        if not rule:
            continue
        if first is None:
            first = rule_id
        flat = {w for label in needed_fields_for(rule.get("rule", "")) for w in label}
        if not flat:
            continue
        score = len(flat & words) * 2 + len(flat & basis_words)
        if score > best_score:
            best, best_score = rule_id, score
    return best or first


# ---------------------------------------------------------------------------
# R6: the same field in an EARLIER VERSION of the document
#
# A negotiation is reviewed round by round, and the question about round N is
# never only "is this inside the mandate" but "what moved since round N-1, which
# way, what held, and what was dropped". The earlier version is a role the
# operator declares (the manifest's `prior` list); nothing here infers it. Its
# figures are read exactly as the document under review's are (label lines and
# single-value table columns), matched by label word-set EQUALITY, and every
# record cites the paragraph of the earlier version the figure came from. A match
# with no citation, a tie, a unit mismatch or a disagreement between the bands
# that would orient the move is REFUSED and written down, never minted. The
# records are ok-verdict by construction (INFRA-044): movement is information,
# not an irregularity, so none of them ever becomes an amendment.


def prior_index(prior_text, ref_for_paragraph, known_units=()):
    """Every figure an earlier version states, with the REF-* of its paragraph.

    Reads the FULL text rather than the reference index's excerpts on purpose:
    an excerpt is capped (reference_builder.PROSE_EXCERPT_CHARS) and would drop
    label lines and table rows. The paragraphs are split exactly as
    ReferenceIndex.index_document splits them, so paragraph i (1-based) is the
    entry whose location["paragraph"] == i, and `ref_for_paragraph(i)` returns
    that entry's REF-* id or "" when none is on file.
    """
    import reference_builder
    import reference_tables

    paras = [p.strip() for p in reference_builder._PARA_RE.split(prior_text or "") if p.strip()]
    units = pairing_map.split_units(prior_text or "")

    def _slug_of(unit):
        uid = unit.get("unit_id", "")
        return uid.split("-", 1)[1] if "-" in uid else ""

    lines, tables, uncited = [], [], 0
    for i, para in enumerate(paras, start=1):
        ref = str(ref_for_paragraph(i) or "")
        if not ref:
            uncited += 1
        slug = next((_slug_of(u) for u in units if para in u.get("text", "")), "")
        scalars, _, _ = extract_fields(para, known_units=known_units)
        for label, (value, unit) in scalars.items():
            lines.append({"label": label, "value": value,
                          "unit": _unit_str(unit_exponents(unit)) if unit else "",
                          "ref_id": ref, "paragraph": i, "unit_slug": slug,
                          "source": "line"})
        for table in reference_tables.parse_tables(para, ref_id=ref, document_id="",
                                                   known_units=known_units):
            tables.append({"table": table, "ref_id": ref, "paragraph": i, "unit_slug": slug})
    return {"lines": lines, "tables": tables, "paragraph_count": len(paras),
            "uncited_paragraphs": uncited}


# Every refusal of a change record carries `reason_kind`, one of these, beside the human
# `reason` sentence (D-042): a scorer reads the kind, never the sentence. Written where
# the refusal is made (here, reference_tables.prior_values_for_scalars and
# pipeline._prior_comparison) and copied into review_data.json by
# pipeline._prior_refusals_for; prior_refusal_checks.py holds the list and the copy.
PRIOR_REFUSAL_KINDS = (
    "possible_rename",             # a newcomer in the section within rename_tolerance(), same unit
    "possible_successor",          # an unclaimed newcomer in the section in the same unit
    "possible_successor_no_unit",  # the same, where neither figure carries a unit
    "tie",                         # differing earlier statements, or a tie between table rows
    "reverse_tie",                 # several document labels match one table row
    "no_citation",                 # the earlier statement has no REF id on file
    "unit_mismatch",               # the two figures' units differ, or one is empty
    "disagreeing_bands",           # two or more distinct bands orient the change
    "no_key_column",               # an earlier table with no key column identifying its rows
    "value_column_count",          # an earlier table without exactly one value column
    "no_rule",                     # no paired rule to cite for the comparison
    "orphan",                      # (prior_orphans) the earlier heading has no counterpart
)


def prior_lookup(index, scalars, unit_slug):
    """The earlier figure for each of this unit's labelled fields, or a refusal.

    A label may be stated more than once in the earlier version (a line and a
    summary table, or the same label under two headings). Agreement is fine and
    every citation is kept; disagreement is narrowed to the earlier unit whose
    heading slug matches this unit's, and a disagreement that survives that is a
    tie and is refused. An earlier statement with no citation on file is refused
    too: a record that cannot cite its source is not written.
    """
    import reference_tables

    candidates, refused = {}, []
    for entry in index.get("lines", []):
        if entry["label"] in scalars:
            candidates.setdefault(entry["label"], []).append(entry)
    for t in index.get("tables", []):
        hits, table_refused = reference_tables.prior_values_for_scalars(t["table"], scalars)
        for label, hit in hits.items():
            candidates.setdefault(label, []).append(
                {**hit, "unit_slug": t["unit_slug"], "source": "table", "paragraph": t["paragraph"]})
        for r in table_refused:
            # A whole-table refusal carries an empty label; it is kept so the operator
            # can see why a table of the earlier version supplied no figure at all.
            refused.append({"label": r.get("label", ""), "reason": r["reason"],
                            "reason_kind": r.get("reason_kind", ""),
                            "ref_ids": [r["ref_id"]] if r.get("ref_id") else []})

    def _distinct(cands):
        return {(round(c["value"], 9), c["unit"]) for c in cands}

    hits = {}
    for label, cands in sorted(candidates.items()):
        chosen = cands if len(_distinct(cands)) == 1 else [
            c for c in cands if c.get("unit_slug") and c["unit_slug"] == unit_slug]
        if len(_distinct(chosen)) != 1:
            refused.append({"label": " ".join(label),
                            "reason": "tie: %d differing earlier statements" % len(_distinct(cands)),
                            "reason_kind": "tie",
                            "ref_ids": sorted({c["ref_id"] for c in cands if c.get("ref_id")})})
            continue
        refs = sorted({c["ref_id"] for c in chosen if c.get("ref_id")})
        if not refs:
            refused.append({"label": " ".join(label),
                            "reason": "no citation on file for the earlier statement",
                            "reason_kind": "no_citation",
                            "ref_ids": []})
            continue
        first = chosen[0]
        hits[label] = {"value": first["value"], "unit": first["unit"], "ref_ids": refs,
                       "source": first["source"], "row_label": first.get("row_label", "")}
    return hits, refused


def _band_distance(value, low, high):
    return 0.0 if low <= value <= high else min(abs(value - low), abs(value - high))


def prior_checks(scalars, hits, bands_by_label):
    """One comparison per field the earlier version also states.

    unchanged_from_prior    the same figure, within the arithmetic tolerance
    moved_toward            a different figure, and exactly one band from a paired
    moved_away              rule that NAMES the field orients it: the relation is
                            the SIGN of the change in distance to that band
    changed_from_prior      a different figure with no single band to orient it
                            (no band, or a change that leaves the distance as it was)

    `agrees` is True on every check on purpose: it is the signal plan_calls uses
    to buy a judging call and finding_from_check uses to set the verdict, and a
    movement is information, not an irregularity (INFRA-044).
    """
    checks, refused = [], []
    for label, (value, unit) in sorted(scalars.items()):
        hit = hits.get(label)
        if hit is None:
            continue
        ue = _unit_str(unit_exponents(unit))
        if not ue or ue != hit["unit"]:
            refused.append({"label": " ".join(label), "reason": "units differ or are empty",
                            "reason_kind": "unit_mismatch",
                            "ref_ids": list(hit["ref_ids"])})
            continue
        same = _close(value, hit["value"])
        check = {
            "relation": "unchanged_from_prior" if same else "changed_from_prior",
            "computed": value, "computed_unit": ue,
            "stated": hit["value"], "stated_unit": ue,
            "delta": 0.0 if same else round(value - hit["value"], 6),
            "agrees": True,
            "basis": "%s against the same field in the earlier document" % " ".join(label),
            "stated_field": " ".join(label),
            "ref_id": hit["ref_ids"][0], "ref_ids": list(hit["ref_ids"]),
        }
        bands = [b for b in (bands_by_label.get(label) or []) if b.get("unit") == ue]
        spans = {(b["low"], b["high"]) for b in bands}
        if len(spans) == 1:
            low, high = next(iter(spans))
            change = round(_band_distance(value, low, high)
                           - _band_distance(hit["value"], low, high), 6)
            check["band_distance_change"] = change
            check["band_low"], check["band_high"] = low, high
            check["band_rule_id"] = bands[0].get("rule_id", "")
            if not same and change < 0:
                check["relation"] = "moved_toward"
            elif not same and change > 0:
                check["relation"] = "moved_away"
        elif len(spans) > 1:
            refused.append({"label": " ".join(label),
                            "reason": "bands disagree: %d spans" % len(spans),
                            "reason_kind": "disagreeing_bands",
                            "ref_ids": list(hit["ref_ids"])})
        checks.append(check)
    return checks, refused


MOVED_SUCCESSOR_REASON = (
    "possible rename with a moved value, not a confirmed withdrawal: "
    "'%s' (%g) vanished and '%s' (%g) is newly stated in the same "
    "section in the same unit of measure; whether it is the same term "
    "is not decided here")
UNITLESS_SUCCESSOR_REASON = (
    "possible rename of a figure with no unit, not a confirmed withdrawal: "
    "'%s' (%g) vanished and '%s' (%g) is newly stated in the same section; neither figure carries a "
    "unit of measure, so the unit cannot tell them apart, and whether it is the "
    "same term is not decided here")


def possible_successor(unit, candidates, claimed):
    """S2b item 5: the first label newly stated in this section, in the same unit
    of measure as a vanished label, that no value-corroborated rename has claimed;
    (label, value) or None. Structural only (no word meaning is read): it says a
    successor is POSSIBLE, which is enough to refuse calling the vanished label
    withdrawn. `candidates` are (label, value, unit) as absent_checks builds them.

    S2 checker A9: two figures with NO unit of measure count as the same measure
    here. That is deliberate and differs from the value-corroborated rename test,
    which needs a unit: there a unit is what makes two close values comparable,
    while here a missing unit only means the unit cannot tell the figures apart,
    and a withdrawal the structure cannot rule out is refused, never minted. The
    caller gives that case its own refusal reason (UNITLESS_SUCCESSOR_REASON)."""
    def measure(u):
        return _unit_str(unit_exponents(u)) if u else ""
    for cand_label, cand_val, cand_unit in candidates:
        if cand_label in claimed or measure(cand_unit) != measure(unit):
            continue
        return cand_label, cand_val
    return None


def _table_row_figures(table):
    """[(label, value, unit)] of a table with key columns and exactly one value column: each
    row's key cell, normalised, as the label of the figure in that row. The one reader of a table
    row as a stated term, for the earlier version's tables and the current document's alike."""
    import reference_tables

    keys = [i for i in reference_tables.key_column_indexes(table)
            if i != table.get("unit_column")]
    values = [i for i, k in enumerate(table["kinds"]) if k == "value"]
    if not keys or len(values) != 1:
        return []
    out = []
    for row in table["rows"]:
        q = first_quantity(row[values[0]])
        if q is None:
            continue
        for k in keys:
            label = pairing_map._norm_label(row[k])
            if label:
                unit = reference_tables._accept_cell_unit(
                    q[1], table["header_units"][values[0]]
                    or (row[table["unit_column"]].strip()
                        if table.get("unit_column") is not None else ""))
                out.append((label, q[0], _unit_str(unit_exponents(unit)) if unit else ""))
    return out


def table_row_labels(text, known_units=()):
    """The row labels the tables of `text` state, read as an earlier version's tables are read
    (`prior_index`, `_table_row_figures`). `absent_checks` tests an earlier table's rows against
    the labels of the document under review, so a row still standing must be among them: label
    lines and table headers alone made every unchanged row read as withdrawn."""
    import reference_builder
    import reference_tables

    labels = set()
    for para in reference_builder._PARA_RE.split(text or ""):
        for table in reference_tables.parse_tables(para.strip(), ref_id="", document_id="",
                                                   known_units=known_units):
            labels |= {label for label, _value, _unit in _table_row_figures(table)}
    return labels


def absent_checks(index, present_labels, unit_slug, scalars=None, hits=None):
    """A field the earlier version stated under THIS unit's heading that no unit
    of the document under review states any more: absent_since_prior.

    Attached to the unit whose heading slug the earlier statement sat under, so
    a term dropped from one section is reported against that section. A dropped
    term whose earlier heading has no counterpart here is not silently lost: the
    caller reports it as a refusal. The earlier figure travels as value_b; there
    is no value_a, because there is nothing to state. Returns (checks, refused):
    a dropped term whose earlier statement has no citation on file is refused.

    G2 (the rename fabrication fix): exact label matching cannot tell a genuine
    withdrawal from a field that was merely reworded, because a rewording changes
    the normalised label tuple and the two look identical to a membership test
    (docs/fix/STEP_F1_REPORT.md, STEP_F2_REPORT.md). Before minting, a vanished
    label is checked against every label THIS unit states that the earlier version
    did not (`scalars` minus `hits`, i.e. "new since prior, same section"): if one
    of those carries a value within `rename_tolerance()` of the vanished label's
    value, in the same unit, the mint is refused instead, naming both labels and
    both values. `scalars`/`hits` are optional and default to no corroboration
    pool, so a caller that does not yet pass them keeps today's behaviour rather
    than crashing; every real caller (pipeline._prior_comparison) passes both.
    """
    import reference_tables

    scalars = scalars or {}
    hits = hits or {}
    candidates = [(lbl, val, unit) for lbl, (val, unit) in scalars.items()
                  if lbl not in hits]

    def _rename_candidate(label, value, unit):
        ue = _unit_str(unit_exponents(unit)) if unit else ""
        for cand_label, cand_val, cand_unit in candidates:
            cue = _unit_str(unit_exponents(cand_unit)) if cand_unit else ""
            if cue != ue or not ue:
                continue
            scale = max(abs(value), abs(cand_val), 1e-12)
            if abs(value - cand_val) / scale <= rename_tolerance():
                return cand_label, cand_val
        return None

    # S2b, item 5 (the rename refusal, general form). A label renamed between
    # rounds whose VALUE ALSO MOVED was still minted as withdrawn: the value test
    # above finds no newcomer within rename_tolerance(), and nothing else stood
    # between the vanished label and an absent_since_prior record. Whether a
    # newcomer is the same term under a new name is a question about what words
    # mean, and no measured decision for it exists yet (WORDS-A: never a keyword
    # table, never one method alone; the measurement is S5's, on S3's rename
    # probes). What the structure CAN say is whether a successor is possible: a
    # label newly stated in the same section, in the same unit of measure, that
    # no value-corroborated rename has already claimed. While one exists the
    # withdrawal is not confirmed and is refused, naming both labels and both
    # values; refusing is always allowed, fabricating a withdrawal never is. A
    # label with no possible successor (no unclaimed newcomer in that unit of
    # measure in its section) is still minted as withdrawn. (possible_successor)

    seen, checks, refused = set(), [], []
    entries = list(index.get("lines", []))
    for t in index.get("tables", []):
        for label, value, unit in _table_row_figures(t["table"]):
            entries.append({"label": label, "value": value, "unit": unit,
                            "ref_id": t["ref_id"], "unit_slug": t["unit_slug"]})
    # The newcomers a value-corroborated rename already accounts for: each is one
    # vanished label's successor and cannot also stand in for another.
    claimed = set()
    for entry in entries:
        if entry["label"] in present_labels or entry.get("unit_slug") != unit_slug:
            continue
        rename = _rename_candidate(entry["label"], entry["value"], entry["unit"])
        if rename is not None:
            claimed.add(rename[0])
    for entry in entries:
        label = entry["label"]
        if label in present_labels or label in seen:
            continue
        if entry.get("unit_slug") != unit_slug:
            continue
        seen.add(label)
        # Every earlier statement of the dropped term is cited (a line and a summary
        # table may both state it), as long as they agree on the figure.
        same = [e for e in entries if e["label"] == label
                and _close(e["value"], entry["value"]) and e["unit"] == entry["unit"]]
        refs = sorted({e["ref_id"] for e in same if e.get("ref_id")})
        if not refs:
            # A dropped term with no citation on file is refused like any other
            # uncited earlier statement: a record that cannot cite its source is not
            # written, and the refusal says why.
            refused.append({"label": " ".join(label),
                            "reason": "no citation on file for the earlier statement",
                            "reason_kind": "no_citation",
                            "ref_ids": []})
            continue
        rename = _rename_candidate(label, entry["value"], entry["unit"])
        if rename is not None:
            # A label newly stated in this section carries a value close enough to
            # the vanished label's to be plausibly the same fact under a new name.
            # Exact matching cannot tell a rename from a withdrawal
            # (docs/fix/STEP_F1_REPORT.md), so this is refused rather than minted:
            # refusing is always allowed, fabricating an absence never is.
            cand_label, cand_val = rename
            refused.append({
                "label": " ".join(label),
                "reason": (
                    "possible rename, not a confirmed withdrawal: '%s' (%g) vanished "
                    "but '%s' (%g) is newly stated in the same section within %.0f%% "
                    "of the same value" % (
                        " ".join(label), entry["value"],
                        " ".join(cand_label), cand_val,
                        rename_tolerance() * 100)),
                "reason_kind": "possible_rename",
                "ref_ids": refs,
            })
            continue
        moved = possible_successor(entry["unit"], candidates, claimed)
        if moved is not None:
            cand_label, cand_val = moved
            template = MOVED_SUCCESSOR_REASON if entry["unit"] else UNITLESS_SUCCESSOR_REASON
            refused.append({
                "label": " ".join(label),
                "reason": template % (" ".join(label), entry["value"],
                                      " ".join(cand_label), cand_val),
                "reason_kind": ("possible_successor" if entry["unit"]
                                else "possible_successor_no_unit"),
                "ref_ids": refs,
            })
            continue
        checks.append({
            "relation": "absent_since_prior",
            "computed": None, "computed_unit": entry["unit"],
            "stated": entry["value"], "stated_unit": entry["unit"],
            "agrees": True,
            "basis": "%s is stated in the earlier document and not here" % " ".join(label),
            "stated_field": " ".join(label),
            "ref_id": refs[0],
            "ref_ids": refs,
        })
    return checks, refused


def prior_findings(unit, rule_ids, rules_by_id, checks, *, needed_fields_for,
                   source_rule_id_for, agent, all_rules_by_id=None):
    """Typed ok-verdict records for the comparisons, each citing a rule.

    A band-oriented check cites the rule whose band oriented it. Any other check
    cites the paired rule that names its field, falling back to the first paired
    rule (_rule_for_check). An absent_since_prior check may cite ANY registry rule
    that names the dropped field, because by definition no rule naming it can
    have paired with a unit that no longer carries it. A check with no rule to
    cite is not minted: a Finding needs a registry CONV-*.

    item_id is set EXPLICITLY. make_envelope derives one from (agent, kind, ref,
    idx) only when absent, and two envelopes for the same agent would otherwise
    collide on it and one record would silently supersede the other.
    """
    if not checks:
        return []
    out = []
    for check in checks:
        rid = check.get("band_rule_id") if check.get("band_rule_id") in rules_by_id else None
        if rid is None and check.get("relation") == "absent_since_prior":
            # The dropped field is, by definition, carried by no unit here, so no
            # rule naming it can have paired with this unit: look across the whole
            # registry for a rule that names it BEFORE falling back to the unit's
            # first paired rule. `needed_fields_for` must test against a vocabulary
            # that includes the earlier version's labels for this to find anything.
            field = pairing_map._norm_label(check.get("stated_field") or "")
            for cand_id, cand in sorted((all_rules_by_id or rules_by_id).items()):
                if field and field in needed_fields_for(cand.get("rule", "")):
                    rid = cand_id
                    break
        if rid is None and rule_ids:
            rid = _rule_for_check(check, rule_ids, rules_by_id, needed_fields_for)
        rule = (rules_by_id.get(rid) or (all_rules_by_id or {}).get(rid)) if rid else None
        if rule is None:
            continue
        item = finding_from_check(unit_id=unit["unit_id"], rule=rule, check=check,
                                  source_rule_id=source_rule_id_for(rule["id"]),
                                  refs=check.get("ref_ids") or [])
        item["item_id"] = "%s:prior:%s:%s:%s" % (
            agent, unit["unit_id"], pairing_map._slug(check["stated_field"]), check["relation"])
        item["provenance"] = "computed"
        out.append(item)
    return out


def pairs_from_map(pairing, *, cap_per_unit=None, not_unit_rules=()):
    """The (unit_id, rule_id) pairs the map decided, optionally capped per unit. `not_unit_rules`
    are rules asked of no unit (a declared `compare`): they take no place under the cap.

    H4 measured 80 pairs on the operator's document and H3 measured 78 to 85
    seconds for a local call, which is about 106 minutes for one document. The cap
    is the lever, and it is explicit rather than hidden: the pairs a cap drops are
    reported so a run never quietly reviews less than it claims.
    """
    pairs, dropped = [], []
    for entry in pairing.get("units", []):
        paired = [p["rule_id"] for p in entry.get("paired", []) if p["rule_id"] not in not_unit_rules]
        keep = paired if cap_per_unit is None else paired[:cap_per_unit]
        for rid in keep:
            pairs.append((entry["unit_id"], rid))
        dropped.extend((entry["unit_id"], rid) for rid in paired[len(keep):])
    return pairs, dropped


# ---------------------------------------------------------------------------
# a computed finding must reach the deliverable even if every model call fails


def _repair_unit_id(unit_id, unit_texts):
    """One narrow, structural second chance when unit_id is not a unit_texts key.

    The contract now tells a convention-review agent to copy its unit_id from
    document_units (pipeline.py's own payload addition), and both wide-mode
    agents were changed to receive that list, so this should fire rarely. It
    exists for whatever a model still gets wrong: nothing about a contract is
    enforced, only asked for.

    The check is a boundary check, not a guess: a document-content identifier
    an agent invents instead (its reading of "the unit's own id") is, by
    construction, written INSIDE the unit's own text (that is what made it an
    identifier the agent could name at all), so unit_id appearing verbatim,
    case-insensitively, inside exactly one unit's text is real corroborating
    evidence, the same shape of evidence the rest of this module already
    trusts (label containment, most-specific-wins). Two or more units
    containing the same string, or none, is refused rather than guessed: a
    wrong repair would silently attach the wrong passage to a finding, worse
    than the honest fallback it would replace. No domain vocabulary here (S5):
    the test is string containment over the operator's own document, nothing
    is read from a list this file owns.

    Returns (resolved_unit_id, unit_record) on a single unambiguous match,
    or (None, None) when unit_id is falsy, already a direct key, or the match
    is zero-or-many.
    """
    if not unit_id or not isinstance(unit_texts, dict) or unit_id in unit_texts:
        return None, None
    needle = str(unit_id).strip().lower()
    if not needle:
        return None, None
    hits = [(uid, rec) for uid, rec in unit_texts.items()
           if isinstance(rec, dict) and needle in str(rec.get("text") or "").lower()]
    if len(hits) != 1:
        return None, None
    return hits[0]


def computed_finding_items(results, agent=None, *, doc_id=None):
    """The typed items of results Python COMPUTED, never a model's own answer.

    The discriminator is structural and already written at the post: a computed
    paired-review record is posted with backend "paired" and model "python" or
    "python+model" (pipeline.py's paired review, "computed in code from the
    unit's own figures; no model judged these values"), while an agent's own
    reply carries its real backend and model id (local_auditor /
    unsloth/Phi-3.5-..., claude_api, and so on). Nothing here reads an agent
    name: PRACTICE_AUDITOR's judged-absence items are posted under the MODEL's
    backend on purpose, and they are model answers whoever wrote them.

    Run 6f896263 (v7, 2026-09-18) is why this exists. VERIFIER ran for the first
    time with a draft and wrote five typed records, all record_verdict
    "irregular", all with value_a equal to value_b, none computed by anything.
    They were passed to ensure_amendments_for_findings beside the real computed
    findings, and the two whose (unit, rule) no computed amendment already held
    became operator-facing amendments on a clean distractor (RES-CEDAR) and on
    the right unit for a fabricated reason (RES-FIRTH). pipeline.py states the
    invariant "NO amendment is ever taken from the model ... cannot exist by
    construction"; this function is what makes that true at the call site
    instead of hoping a downstream check catches it.
    """
    out = []
    for r in results or []:
        if not isinstance(r, dict) or not r.get("ok"):
            continue
        if agent is not None and r.get("agent") != agent:
            continue
        if doc_id is not None and r.get("doc_id") != doc_id:
            continue
        if str(r.get("backend") or "") != "paired":
            continue
        if not str(r.get("model") or "").startswith("python"):
            continue
        parsed = r.get("parsed")
        items = parsed.get("items") if isinstance(parsed, dict) else None
        if isinstance(items, list):
            out.extend(i for i in items if isinstance(i, dict))
    return out


def cited_refs(passage, refs, compared):
    """An amendment's `ref_ids` at a placed unit: its passage first, then what else it cites,
    a passage a compared figure came from included, each once."""
    out = [passage]
    for ref in list(refs or []) + [str(r) for r in (compared or []) if r]:
        if ref not in out:
            out.append(ref)
    return out


def amendment_from_finding(item, *, document_level="document-level", unit_texts=None,
                           computed_provenance=True, unit_refs=None, rule_texts=None, rule_severity=""):
    """Build an amendment from a typed Finding record, with no model involved.

    rule_severity (open item 25, D-215): the severity the rule declares, which the
    amendment states, since a reader sees it. A rule that declares none keeps `required`,
    the value every amendment carried before.

    unit_refs (S2a, item 5): {unit_id: REF-*} for the units whose own passage
    Python placed in the reference index (unit_passage_refs). Given, an absence
    finding is located at its unit's passage, or at the document level with a
    sentence saying the unit's passage is not known. None keeps the old location.

    unit_texts: the {unit_id: {"text": ..., ...}} map unit_texts_for(doc["text"],
    doc["id"]) already builds in pipeline.py, from the SAME document split that
    produced this finding's own unit_id. Passed in rather than recomputed here,
    since the caller (ensure_amendments_for_findings) already has it once per
    document and this function is called once per finding.

    Console fresh-eyes finding: original_text used to be str(unit_id) (e.g.
    "u09"), not the document's actual passage, even though the operator's own
    instruction is "change THIS passage to THAT", and the text was available
    the whole time, the document is read and split into units before any
    finding is computed, this function simply never received the result. That
    was not a display gap; it was data computed and then dropped before it
    ever reached the record that claims to describe the passage. Fixed at the
    source: when unit_texts has this finding's unit_id, original_text is the
    unit's actual text (the whole unit split_units produced, a section, a
    table row, or a table block, never only the single line the figure sits
    on, since the pipeline does not identify a narrower span than the unit
    itself). Falls back to the unit id, prefixed to say plainly what it is,
    only if unit_texts is not given or does not have this id (a defensive
    path for a caller that has not been updated, not the expected case for a
    real run through pipeline.py).

    Boundary repair (found on a real run against the catalogue_records
    corpus): a direct lookup misses for any finding whose own unit_id was
    written by a wide-mode agent stating the document's own identifier for
    what it was describing (e.g. "CAT-BIRCH") rather than the pipeline's
    split_units id (e.g. "u02-record-cat-birch"). The agent contract and its
    work payload were both changed to close most of this at the source
    (pipeline.py now hands PRACTICE_AUDITOR and STYLE_GUARDIAN the real
    id/title list, and the contract tells them to copy from it), but a
    contract cannot be enforced, only asked for, so this function still
    tries one narrow, structural second chance (_repair_unit_id) before
    falling back: the miss-shaped id, found written inside exactly one
    unit's own text. A single unambiguous match is used, and the amendment
    records unit_id_repaired_to so a reader can tell a repaired lookup from
    a direct one; zero or multiple matches are refused, same fallback as
    before, never guessed.

    H7's first scored run is why this exists. Python computed four arithmetic
    disagreements with certainty, AMENDMENT_DRAFTER then failed its contract
    (outcome=violated, items=0), and because the deliverable is assembled only
    from the drafter's output, review_data.json carried ZERO amendments. Four
    findings that were not in doubt were discarded because a local model could not
    write valid JSON.

    Everything the amendment contract requires is already in the record:
    convention_ref is rule_id, location is the first source_ref, ref_ids are the
    source_refs, and the comment can be written from the computed values. So it is
    written here. A finding the arithmetic is sure of does not get to depend on a
    model call succeeding.
    """
    if not isinstance(item, dict):
        return None
    # finding_record.resolved_rule_id reads whichever of the four names a real
    # agent contract actually uses (rule_id, procedure_id, conv_id,
    # convention_ref), not only the canonical rule_id. Found live: PRACTICE_
    # AUDITOR wrote 5 genuinely irregular findings under procedure_id, this
    # function required rule_id specifically, found none, returned None, and
    # every one of the 5 was silently dropped with no record it had existed.
    rule_id = finding_record.resolved_rule_id(item)
    if not rule_id:
        return None
    # R1: a finding whose rule attaches a condition to this side is NOT something
    # the arithmetic is sure of. The figure is outside the band, but the rule says
    # that alone is not the irregularity, and whether the condition holds is not in
    # the figures. Promoting it here would state as settled exactly the thing the
    # reference corpus says must not be stated as settled. It stays a finding on the
    # bus and reaches the deliverable only if the model's judgement carries it.
    if item.get("conditional_on"):
        return None
    refs = [str(r) for r in (item.get("source_refs") or []) if r]
    location = refs[0] if refs else document_level
    explanation = str(item.get("explanation") or "").strip()
    unit_id = item.get("unit_id")
    # The comment must carry at least one CONV-* and one REF-*, and it is the
    # human-facing sentence, so it says what was computed and what it rests on.
    # The operator's own id goes in the SENTENCE, not only in a field. A reader
    # comparing the review against their own rulebook needs CONV-A02, not the
    # registry's renumbered CONV-007, and a field nobody renders is a field
    # nobody reads. Measured: attribution scored 0 of 5 with the id in a field.
    rule_text = _rule_text(item)
    unit_record = (unit_texts or {}).get(unit_id) if unit_id else None
    repaired_unit_id = None
    if unit_record is None and unit_id:
        repaired_unit_id, unit_record = _repair_unit_id(unit_id, unit_texts)
    # S2a item 5, widened by reader check RC2: an amendment points to the passage
    # of the unit it is about, wherever Python placed that unit in the reference
    # index (unit_passage_refs); a figure it is compared with that comes from
    # elsewhere (a reference table, a duration bound) is cited as such, never
    # as the location. A unit Python could not place sits at the document level
    # and the amendment says so. unit_refs=None keeps the old location.
    placed = unit_refs is not None
    passage = (unit_refs.get(unit_id) if unit_id else None) if placed else None
    if passage:
        refs = cited_refs(passage, refs, item.get("compared_with_refs"))
        location = passage
    elif placed:
        # S2 checker A8: an unplaced unit cites no other unit's (or the corpus's)
        # passage; only a passage a compared figure came from stays, said as such.
        location = document_level
        refs = [str(r) for r in (item.get("compared_with_refs") or []) if r]
    if placed and passage:
        citation = GROUND_AT_PASSAGE % (rule_text, location)
    elif placed:
        citation = GROUND_UNPLACED % rule_text
    else:
        citation = GROUND_CITED % (rule_text, refs[0] if refs else document_level)
    # refine R2: the COMPUTED FIGURES lead, always. They used to be a fallback,
    # used only when no model sentence existed, and the model's sentence usually
    # existed and usually named no figure. Measured on one run's own output: with
    # the arithmetic identical and only this prose differing, recall was 2/9 with
    # the model's sentences and 5/9 with figure-bearing ones, and a true band
    # finding scored as a false positive purely for saying "exceeds the typical
    # yield range" instead of "8.8 t/ha against a stated range of 1.6 to 3.4".
    # CONV-A10-style rules ask for the specific figures in so many words. So the
    # computed sentence is always present and the model's sentence, when there is
    # one and it says something different, follows it rather than replacing it.
    computed = computed_sentence(dict(
        item, unit_title=_unit_title(unit_record),
        _written_tokens=_number_tokens(
            (unit_record.get("text") if isinstance(unit_record, dict) else "") + " "
            + _compared_unit_text(item, unit_texts) + " "
            + str((rule_texts or {}).get(rule_id) or ""))))
    parts = [computed]
    # Reader check round 3 (item 3): a comment that ends with a model's note does
    # not also say "not judged by a model"; it says the figures were computed in
    # code and only the quoted note is a model's.
    model_note_follows = bool(
        computed_provenance and explanation and explanation != computed
        and item.get("explanation_by") == finding_record.WRITTEN_BY_MODEL)
    # v7: this sentence used to be unconditional, so the two amendments built
    # from VERIFIER's fabricated records told the operator they were computed in
    # code and not judged by a model, which was false of both. The provenance a
    # comment states is now the provenance the caller passes; an amendment built
    # from a model's own record says so instead. Reader check RC12: an absence
    # involves no figures, so its sentence says what was checked instead.
    absence = str(item.get("relation") or "") in finding_record.ABSENCE_RELATIONS
    if not computed_provenance:
        parts.append("Reported by the agent named above, not computed in code from this unit's figures.")
    elif model_note_follows:
        parts.append(ABSENCE_PROVENANCE_WITH_NOTE if absence else COMPUTED_PROVENANCE_WITH_NOTE)
    elif absence:
        parts.append(ABSENCE_PROVENANCE)
    else:
        parts.append("Computed in code from the figures in this unit, not judged by a model.")
    parts.append(citation)
    compared = [str(r) for r in (item.get("compared_with_refs") or []) if r and str(r) != location]
    if placed and compared:
        parts.append("The figure it is compared with is taken from %s." % ", ".join(compared))
    if placed and not passage:
        parts.append("The pipeline could not find the passage of unit %s in the "
                     "reference index, so this amendment is placed at the document "
                     "level." % (unit_id or document_level))
    # Reader check RC16: the rule in its own words, quoted, so a reader need not
    # look up what CONV-001 is.
    words = str((rule_texts or {}).get(rule_id) or "").strip()
    if words:
        words = " ".join(words.split())
        parts.append('Rule %s reads: "%s"' % (rule_id, words if len(words) <= 200 else words[:197] + "..."))
    # A sentence a model supplied (the judging call's materiality note, or an
    # optional polish pass) follows last and says it is the model's. Python's own
    # sentence is the computed one above and is not repeated.
    own_sentence = explanation.startswith("Unit %s under rule " % (unit_id or document_level)) \
        or explanation.startswith("Unit %s (" % (unit_id or document_level))
    if explanation and explanation != computed:
        if item.get("explanation_by") == finding_record.WRITTEN_BY_MODEL or not computed_provenance:
            parts.append(model_note(explanation, item.get("explanation_model")))
        elif not own_sentence:
            # Python's own extra sentence (the pairing map's nearest-miss note);
            # its computed sentence, minted before a later stamp, is not repeated.
            parts.insert(1, explanation)
    comment = " ".join(parts)
    unit_text = str(unit_record.get("text") or "").strip() if isinstance(unit_record, dict) else ""
    original_text = unit_text if unit_text else ("unit id %s (text not available)" % (unit_id or document_level))
    amendment = {
        "ref": location,
        "kind": "amendment",
        "confidence": item.get("confidence") or "CONFIDENT",
        "location": location,
        "convention_ref": rule_id,
        "original_text": original_text,
        "proposed_text": None,
        "action": "flag",
        "comment": comment,
        "severity": rule_severity or "required",
        "finding_type": "factual",
        "ref_ids": refs or [],
        # The stamp states WHERE THIS CAME FROM, and suppress_contradicted_
        # amendments exempts "computed_finding" from its arithmetic check. In v7
        # both model-authored amendments carried this stamp, so the guard written
        # for exactly that error never examined either of them.
        "derived_from": "computed_finding" if computed_provenance else "model_finding",
        "finding_unit_id": item.get("unit_id"),
        "finding_rule_id": rule_id,
        # The TYPED record, carried through rather than dropped. finding_type
        # above is a coarse label ("factual"), not the Finding record's own
        # relation, so an amendment used to be the one artifact from which a
        # claim could be located but never checked: UNIT-VETCH scored as
        # "reason unverifiable" on 2026-09-11 for exactly this reason, because
        # it was reachable only through an amendment. The typed fields exist on
        # the item this amendment is built from; they are copied here, never
        # invented, and absent when the item carries none.
        "finding_relation": item.get("relation"),
        "finding_field_label": item.get("field_label"),
        "finding_value_a": item.get("value_a"),
        "finding_unit_a": item.get("unit_a"),
        "finding_value_b": item.get("value_b"),
        "finding_unit_b": item.get("unit_b"),
        # night W7 b: the agent whose Finding this amendment rests on, so the ontology's
        # provenance struct can name it. Absent when the item carries none; never invented.
        # Empty on every amendment from a computed finding: Python wrote it, no agent did
        # (open item 31).
        "agent": item.get("agent"),
    }
    # The boundary repair, recorded rather than silently folded into a normal
    # direct hit: a reader (or the gate) can tell "the passage came from the
    # id the finding stated" from "the passage came from a unit_id the agent
    # wrote that did not match anything, resolved by finding that same string
    # written inside exactly one unit's own text instead." Absent entirely on
    # a direct hit or a genuine miss, never a blank/null placeholder field.
    if repaired_unit_id:
        amendment["unit_id_repaired_to"] = repaired_unit_id
    if item.get("source_rule_id"):
        amendment["source_convention_ref"] = item["source_rule_id"]
    # refine R2: the one thing the arithmetic genuinely cannot produce. Python can
    # say a figure is outside its band; it cannot say what the corrected line
    # should read. Where an optional polish pass supplied that, it is carried;
    # where it did not, the amendment stays a flag with no proposed text, exactly
    # as it always was. `action` is untouched either way: proposing wording is not
    # the same as deciding the change is safe to make.
    proposed = item.get("proposed_text")
    if isinstance(proposed, str) and proposed.strip():
        amendment["proposed_text"] = proposed.strip()
    return amendment


# refine R2: the two fields, and the ONLY two fields, an optional model polish pass
# may write onto a Finding record. Everything else about an amendment (its rule id,
# its location, its refs, its figures) is computed and is not the model's to touch.
# This is enforced by construction in apply_polish rather than checked afterwards:
# the model's output never becomes an amendment, it only ever supplies these two
# values to a record Python already built.
POLISHABLE_FIELDS = ("explanation", "proposed_text")


def apply_polish(item, polished):
    """Merge a polish pass's two fields into a Finding record. Returns a new item.

    Anything else the model returned is DISCARDED here, not validated and rejected
    later, which is the difference between a guard and a design: a model that
    cannot write a field cannot get a field wrong. An empty or missing value
    leaves the record exactly as it was, so a failed or silent call degrades to
    the deterministic template rather than to nothing.
    """
    if not isinstance(item, dict):
        return item
    if not isinstance(polished, dict):
        return dict(item)
    out = dict(item)
    for field in POLISHABLE_FIELDS:
        value = polished.get(field)
        if isinstance(value, str) and value.strip():
            out[field] = value.strip()
            if field == "explanation":
                # S2a: a polished sentence is the model's, and is marked so.
                out["explanation_by"] = finding_record.WRITTEN_BY_MODEL
    return out


# S2a, item 4: the sentences a reader meets, one template per relation, each
# naming the unit, the rule, both figures with their units and the relation in
# plain words. Every template here has a rendering in the second output language
# (tr) in scripts/ui/localization_catalog.js (`_messages`), which the localization
# side gate and honest_output_checks hold. The provenance sentence and the citation
# follow in amendment_from_finding; nothing here says who computed what.
# Reader check RD1/RD6: a model's sentence is quoted and names the model that wrote
# it, as the call that returned it recorded; with no record, it says so
# (finding_record.NOTE_MODEL_NOT_RECORDED, the one copy of that phrase).
# Reader check RD7: the rule and the passage are named apart, so the passage is
# never read as where the rule is written.
GROUND_AT_PASSAGE = "Rule %s; passage %s."
GROUND_CITED = "Rule %s; cited passage %s."
GROUND_UNPLACED = "Rule %s; no passage of this unit could be cited."


def model_note(text, model=None):
    """The labelled, quoted form of a model's sentence inside a comment."""
    return 'A model\'s note (model: %s), not checked by Python: "%s"' % (
        model or finding_record.NOTE_MODEL_NOT_RECORDED, " ".join(str(text).split()).replace('"', "'"))


def stamp_note_writer(item, reply):
    """Record on a computed Finding which model call wrote its note (RD1). Only
    when the record carries a model's sentence; nothing is invented when the
    reply does not say which model it came from."""
    if not isinstance(item, dict) or item.get("explanation_by") != finding_record.WRITTEN_BY_MODEL:
        return item
    if isinstance(reply, dict):
        for field, key in (("explanation_model", "model"), ("explanation_backend", "backend"),
                           ("explanation_call_id", "call_id")):
            if reply.get(key):
                item[field] = str(reply[key])
    return item


# Reader check round 3 (item 2): what became of each judging call's reply, in the
# flat record the computed bus post and the pairing map carry. Every call is
# recorded, including one whose reply was not kept, so a counted call is never
# missing from the bus.
JUDGING_OUTCOMES = {
    "note_kept": "its note is attached to Python's finding",
    "no_note_returned": "it returned no note",
    "no_finding_to_attach": "Python found no disagreement on this unit and rule, so its note was not kept",
    "advisory_not_kept": ("Python's checks for this unit and rule produced no comparison it could settle, so the reply was advisory "
                          "and was kept neither as a finding nor as a note"),
    "reply_failed": "the call failed, so nothing from its reply was kept",
    "judged_absence": ("judged absence: {listed} listed as a model's items, {refused} refused by Python"),
    # D-068: a returned reply on a plan Python could compute nothing for. Before
    # D-068 such a reply was recorded `advisory_not_kept` (the entry above, kept
    # because runs before D-068 carry it and the run analyser counts it).
    "judged_uncomputable": ("judged with no comparison Python could compute: {listed} kept as a "
                            "model's records, {refused} refused by Python"),
    "judged_passage_pair": "it answered a question on two passages",
    "judged_cell_claim": "it answered a question on a claim and a table's cells",
    "judged_case_question": "it answered a narrow question on a multi-round case",
    "cell_claim_request": "it wrote one table tool request before a claim's question; Python ran the calls",
}
# S2 checker round 3 (item 1): a judging call's plan kind that asks for a judged
# absence, never for a note on Python's findings.
JUDGED_ABSENCE_PLAN = "absence_judged"
# D-068: the plan kind where Python could compute nothing for a unit and a rule, so
# the model's answer on the text is the only answer there is.
UNCOMPUTABLE_PLAN = "uncomputable"
# D-068: the field and value a kept answer on such a plan carries, on each record and
# on the body of the bus post that carries the records.
JUDGED_PATH_FIELD = "judged_path"
JUDGED_PATH_UNCOMPUTABLE = "uncomputable"
# P2 (a): a record of a pair of passages, and the plan kind of each call that asked one.
JUDGED_PATH_PASSAGE_PAIR = "passage_pair"
JUDGED_PATH_CELL_CLAIM = "cell_claim"
PASSAGE_PAIR_PLAN = JUDGED_PATH_PASSAGE_PAIR
# P2 (b): the plan kind of each call that asked a claim of a table's cells.
CELL_CLAIM_PLAN = JUDGED_PATH_CELL_CLAIM
# D-S39 item 2: the plan kind of each narrow call on a multi-round case (case_questions).
CASE_QUESTION_PLAN = "case_question"
# D-681: the plan kind of a table tool request (table_tools.REQUEST_PLAN), made before a cell claim's question.
CELL_CLAIM_REQUEST_PLAN = "cell_claim_request"


def judging_call_record(reply, *, agent, unit_id, rule_id, plan_kind, notes_kept, has_note,
                        absence_listed=0, absence_refused=0, judged_listed=0, judged_refused=0):
    """One judging call as a flat record (scalars only): who was asked, about
    what, and what became of the reply. Nothing from the reply's text.

    S2 checker round 3 (item 1): the outcome is decided in this order. A failed
    call is a failed call whatever it was asked; a judged-absence call that
    returned is recorded with the count of its claims Python listed as a model's
    items and the count it refused, which the caller passes once its items are
    known; D-068: a call on a plan Python could compute nothing for that returned
    is recorded the same way, with the records kept and the records refused; only
    then the note outcomes of a call asked for a note."""
    ok = isinstance(reply, dict) and reply.get("ok") is not False
    if not ok:
        outcome = "reply_failed"
    elif plan_kind == JUDGED_ABSENCE_PLAN:
        outcome = "judged_absence"
    elif plan_kind == PASSAGE_PAIR_PLAN:
        outcome = "judged_passage_pair"
    elif plan_kind == CELL_CLAIM_PLAN:
        outcome = "judged_cell_claim"
    elif plan_kind == CASE_QUESTION_PLAN:
        outcome = "judged_case_question"
    elif plan_kind == CELL_CLAIM_REQUEST_PLAN:
        outcome = "cell_claim_request"
    elif notes_kept:
        outcome = "note_kept"
    elif plan_kind == UNCOMPUTABLE_PLAN:
        outcome = "judged_uncomputable"
    elif not has_note:
        outcome = "no_note_returned"
    else:
        outcome = "no_finding_to_attach"
    reply = reply if isinstance(reply, dict) else {}
    return {"call_id": str(reply.get("call_id") or ""), "agent": str(agent or ""),
            "unit_id": str(unit_id or ""), "rule_id": str(rule_id or ""),
            "plan_kind": str(plan_kind or ""), "backend": str(reply.get("backend") or ""),
            "model": str(reply.get("model") or ""), "notes_kept": int(notes_kept or 0),
            "absence_listed": int(absence_listed or 0), "absence_refused": int(absence_refused or 0),
            "judged_listed": int(judged_listed or 0), "judged_refused": int(judged_refused or 0),
            "outcome": outcome}


# R1 (D-S22 item 1 (d)): the three refusals of a claim Python cannot check at all,
# each with its own reason so the pairing map's refusal lists say which one fired.
NO_QUOTE_ABSENCE_RELATION = "absence relation supplies no quote"
NO_FIGURES_FIGURE_RELATION = "figure relation supplies no figures"
ABSENCE_CLAIM_NO_QUOTE = "absence claim supplies no quote"
# D-652 fix 4 (D-657): a refusal for a missing part an answer could supply (a quote for an absence
# claim, figures for a figure relation) is re-asked ONCE, on a unit with no table, and the second
# answer is held to judged_item_refusal unchanged. Every other refusal is final.
REASK_REASONS = (ABSENCE_CLAIM_NO_QUOTE, NO_QUOTE_ABSENCE_RELATION, NO_FIGURES_FIGURE_RELATION)
PRIOR_RELATION_NO_EARLIER_VERSION = "earlier-version relation with no earlier version declared"
# INFRA-046: what Python can check of a contradiction is its two passages, each with its
# own reason. A quote the unit does not hold keeps the reason every answer gets.
QUOTE_NOT_IN_UNIT = "quotes text that does not appear in this unit"
CONTRADICTION_NOT_IRREGULAR = "contradiction not marked irregular"
CONTRADICTION_NEEDS_TWO_QUOTES = "contradiction supplies fewer than two quotes"
CONTRADICTION_NO_UNIT_TEXT = "contradiction with no unit text to check against"
CONTRADICTION_QUOTE_TOO_SHORT = "contradiction quote is too short to be a passage"
CONTRADICTION_SECOND_QUOTE_NOT_IN_UNIT = "contradiction second quote does not appear in this unit"
CONTRADICTION_SAME_PASSAGE = "contradiction quotes one passage twice"
CONTRADICTION_SECOND_UNIT_NOT_CHECKED = "contradiction names a second unit no check read"
# INFRA-048: what Python can check of a claim not met, each with its own reason.
CLAIM_NOT_FROM_CELLS = "claim_not_met comes from no selection of cells"
CLAIM_RULE_NOT_CELLS = "claim_not_met under a rule that does not declare compare cells"
CLAIM_NOT_IRREGULAR = "claim_not_met not marked irregular"
CLAIM_NOT_THE_RULE = "claim_not_met does not state the rule's own claim"
CLAIM_CELLS_NOT_IN_UNIT = "claim_not_met shows cells this unit does not write"
# INFRA-051: the refusals of rule_not_met, each under its own reason.
RULE_NOT_MET_NOT_FROM_RULE_CHECK = "rule_not_met comes from no rule-check decision"
RULE_NOT_MET_PLAN_NOT_UNCOMPUTABLE = "rule_not_met on a plan that was not uncomputable"
RULE_NOT_MET_NOT_IRREGULAR = "rule_not_met not marked irregular"
RULE_NOT_MET_QUOTE_NOT_UNIT = "rule_not_met quotes text that is not this unit's"
# The whitespace-separated words a quote needs to be a passage: the bar and the count G1's
# reader set for evidence (benchmark/baselines/doc_judge.py BAR_EVIDENCE_WORDS, quote.split()),
# before any contradiction was read, with a token holding no letter or digit (a table bar) not
# counted. Text with no spaces between words is refused by it.
PASSAGE_MIN_WORDS = 3


def _carries_value(value) -> bool:
    """True when a field carries a value (a zero counts; None and blank do not)."""
    return value is not None and str(value).strip() != ""


def _is_figure(value) -> bool:
    """True when a value reads as a figure by the readers the paired review already
    uses for figures: a number (norm_number) or an ISO date (_parse_iso_datetime).
    A placeholder string ("N/A", "none") is not a figure; neither is a boolean."""
    if value is None or isinstance(value, bool):
        return False
    if isinstance(value, (int, float)):
        return value == value and value not in (float("inf"), float("-inf"))
    text = str(value).strip()
    number = norm_number(text) if text else None
    if number is not None and number == number and number not in (float("inf"), float("-inf")):
        return True
    return bool(text) and _parse_iso_datetime(text) is not None


def _cells_stand_in(cells, unit_text):
    """True when every line of `cells` stands in the unit: a caption as a line of it, a table row's
    cells together in one row of its tables, whichever columns were left out."""
    rows = [{c.strip() for c in line.strip().strip("|").split("|")} for line in str(unit_text or "").splitlines()
            if pairing_map._TABLE_ROW.match(line)]
    folded = _squash(unit_text)
    lines = [line for line in str(cells or "").splitlines() if line.strip()]
    for line in lines:
        if pairing_map._TABLE_SEP.match(line):
            continue
        if pairing_map._TABLE_ROW.match(line):
            wanted = {c.strip() for c in line.strip().strip("|").split("|")}
            if not any(wanted <= row for row in rows):
                return False
        elif _squash(line) not in folded:
            return False
    return bool(lines)


def _cell_claim_refusal(item, rule, unit_text, selected_cells):
    """INFRA-048: the reason a claim_not_met is refused, or None. Only the cell step passes
    `selected_cells`, so a reply on either judged path that writes the relation is refused, as a
    reply naming a second unit is. Python checks the cells and the claim are what it says they are,
    never that the claim fails."""
    if selected_cells is None or item.get("quote") != selected_cells:
        return CLAIM_NOT_FROM_CELLS
    if (rule or {}).get("compare") != "cells":
        return CLAIM_RULE_NOT_CELLS
    if str(item.get("record_verdict") or "").strip().lower() != "irregular":
        return CLAIM_NOT_IRREGULAR
    if not str(item.get("quote_b") or "").strip() or item.get("quote_b") != (rule or {}).get("rule"):
        return CLAIM_NOT_THE_RULE
    if not _cells_stand_in(item.get("quote"), unit_text):
        return CLAIM_CELLS_NOT_IN_UNIT
    return None


def _rule_check_refusal(item, unit_text, rule_check_plan):
    """INFRA-051: the reason a rule_not_met is refused, or None. Only the rule-check step passes
    `rule_check_plan` (the plan kind its decision was asked on), so a reply on a judged path that
    writes the relation is refused, as a claim_not_met from no cells is. Python checks the plan was
    uncomputable and the quote is the unit's own text, never that the rule is not met."""
    if rule_check_plan is None:
        return RULE_NOT_MET_NOT_FROM_RULE_CHECK
    if rule_check_plan != UNCOMPUTABLE_PLAN:
        return RULE_NOT_MET_PLAN_NOT_UNCOMPUTABLE
    if str(item.get("record_verdict") or "").strip().lower() != "irregular":
        return RULE_NOT_MET_NOT_IRREGULAR
    quote = str(item.get("quote") or "")
    if not quote.strip() or not _squash(unit_text) or _squash(quote) != _squash(unit_text):
        return RULE_NOT_MET_QUOTE_NOT_UNIT
    return None


def judged_item_refusal(item, rule, fields_present, unit_text, *, prior_declared=False,
                        second_unit_text=None, selected_cells=None, rule_check_plan=None):
    """The reason Python refuses one answer a model gave on one unit and one rule,
    or None when it keeps it. The one test for both judged paths (a judged absence,
    and D-068's plan Python could compute nothing for): an absence claim with no
    quote, an absence claim naming no field, an absence claim naming a field the
    unit carries (refuses_judged_absence), and any answer quoting text the unit does
    not contain (quote_not_in_unit, against the same unit text the model was shown).

    R1 (D-S22 item 1 (d)) adds three, tested after those so that every answer
    refused before keeps its reason. Each refuses a claim of a kind Python has
    nothing to check against:
    - an answer with any ABSENCE relation (finding_record.ABSENCE_RELATIONS) and no
      quote: the schema's own `quote` sentence requires one for every absence
      claim, and refuses_judged_absence holds only missing_field to it;
    - an answer with a FIGURE relation (finding_record.figure_relations(), read off
      the declared schema) whose value_a and value_b are neither of them a figure (a
      number or a date, _is_figure);
    - an answer with an EARLIER-VERSION relation (finding_record.PRIOR_RELATIONS)
      when no earlier version is declared for the run (`prior_declared`, which the
      pipeline sets from the same loaded prior documents _prior_comparison runs on;
      a caller that says nothing declares none).

    INFRA-046 adds the checks on a relation in words (finding_record.TEXT_RELATIONS):
    it must be irregular (a passage pair that "does not contradict" says nothing
    Python can check), carry `quote` and `quote_b` as text, have a unit to check them
    against (a blank one fails closed here, unlike quote_not_in_unit), each of at least
    PASSAGE_MIN_WORDS words, both in the unit, at places that do not overlap
    (_two_passages). Python checks the words, never that they contradict: the record
    stays a model's. The second quote is held to the unit alone although the call also
    shows its neighbours; it has its own reason, so the refusals it costs are counted.

    INFRA-047: only the passage pair step, where Python chose both passages, passes
    `second_unit_text`, and then the record must name that other unit in `compared_unit_id`
    and the second quote is held to that unit's text instead. A record naming a second unit
    with no such text, or its own unit, or passing that text with no name, is refused: on
    the two judged paths a model's reply cannot reach across units by writing the field.

    INFRA-048: a claim_not_met is held to `_cell_claim_refusal` alone, and only the cell step
    passes `selected_cells`.

    INFRA-051: a rule_not_met is held to `_rule_check_refusal` alone, and only the rule-check step
    passes `rule_check_plan`."""
    if isinstance(item, dict) and item.get("relation") in finding_record.CELL_RELATIONS:
        return _cell_claim_refusal(item, rule, unit_text, selected_cells)
    if isinstance(item, dict) and item.get("relation") in finding_record.RULE_CHECK_RELATIONS:
        return _rule_check_refusal(item, unit_text, rule_check_plan)
    if refuses_judged_absence(item, rule, fields_present):
        if not str(item.get("quote") or "").strip():
            return ABSENCE_CLAIM_NO_QUOTE
        if not pairing_map._norm_label(item.get("stated_field") or item.get("field_label") or ""):
            return "absence claim names no field"
        return "claims a field absent that this unit carries"
    if quote_not_in_unit(item, unit_text):
        return QUOTE_NOT_IN_UNIT
    relation = str((item or {}).get("relation") or "") if isinstance(item, dict) else ""
    if relation in finding_record.ABSENCE_RELATIONS and not _carries_value(item.get("quote")):
        return NO_QUOTE_ABSENCE_RELATION
    if figure_relation_refusal(item):
        return NO_FIGURES_FIGURE_RELATION
    if relation in finding_record.PRIOR_RELATIONS and not prior_declared:
        return PRIOR_RELATION_NO_EARLIER_VERSION
    if relation in finding_record.TEXT_RELATIONS:
        verdict = str(item.get("record_verdict") or "").strip().lower()
        if verdict == "ok":
            # INFRA-055 (Seckin, 15 November 2026 19:26): a well-formed "does not contradict" answer is
            # kept as that answer. It names no pair: no second unit, and any quote it writes stands
            # in the unit (`quote` was held to quote_not_in_unit above). Python checks only the words.
            # (Parenthesised so each irregular refusal's own line stays the one a check neutralises.)
            if str(item.get("compared_unit_id") or "") or second_unit_text is not None:
                return (CONTRADICTION_SECOND_UNIT_NOT_CHECKED)
            if isinstance(item.get("quote_b"), str) and item["quote_b"].strip() \
                    and quote_not_in_unit({"quote": item["quote_b"]}, unit_text):
                return (CONTRADICTION_SECOND_QUOTE_NOT_IN_UNIT)
            return None
        if verdict != "irregular":
            return CONTRADICTION_NOT_IRREGULAR
        quotes = (item.get("quote"), item.get("quote_b"))
        if not all(isinstance(q, str) and q.strip() for q in quotes):
            return CONTRADICTION_NEEDS_TWO_QUOTES
        # Any field written counts, spaces included: only a real id can name the unit it is read in.
        named = str(item.get("compared_unit_id") or "")
        other = named.strip()
        if bool(named) != (second_unit_text is not None) or (named and other in ("", str(item.get("unit_id") or ""))):
            return CONTRADICTION_SECOND_UNIT_NOT_CHECKED
        if not _squash(unit_text) or (other and not _squash(second_unit_text)):
            return CONTRADICTION_NO_UNIT_TEXT
        if any(sum(1 for w in q.split() if re.search(r"\w", w)) < PASSAGE_MIN_WORDS for q in quotes):
            return CONTRADICTION_QUOTE_TOO_SHORT
        if quote_not_in_unit({"quote": quotes[1]}, second_unit_text if other else unit_text):
            return CONTRADICTION_SECOND_QUOTE_NOT_IN_UNIT
        # Two units cannot overlap; the same words twice still say nothing against each other.
        if (_one_wording(_squash(quotes[0]), _squash(quotes[1])) if other else
                not _two_passages(_squash(quotes[0]), _squash(quotes[1]), _squash(unit_text))):
            return CONTRADICTION_SAME_PASSAGE
    return None


def figure_relation_refusal(item):
    """The figure branch of judged_item_refusal (R1, D-S22 item 1 (d)) on its own: the reason for an
    item whose relation is a FIGURE relation (finding_record.figure_relations()) and whose value_a
    and value_b are neither of them a figure (_is_figure), else None. judged_item_refusal and
    screen_unprompted_figure_relations both read it, so the two hold one test."""
    relation = str(item.get("relation") or "") if isinstance(item, dict) else ""
    if (relation in finding_record.figure_relations()
            and not _is_figure(item.get("value_a")) and not _is_figure(item.get("value_b"))):
        return NO_FIGURES_FIGURE_RELATION
    return None


# D-1277 fix (6): the agents whose own figure relations, written in a free reply no Python plan
# asked for (run_task), are held to the figure branch before they keep record_verdict. VERIFIER's
# task is the draft's fidelity; a figure relation it adds of its own was typed with nothing checked.
UNPROMPTED_FIGURE_AGENTS = ("VERIFIER",)
FIGURE_CHECK_REFUSED_FIELD = "figure_check_refused"


def screen_unprompted_figure_relations(agent, parsed):
    """(parsed, refused): `parsed` (a reply's envelope) with every item of an agent in
    UNPROMPTED_FIGURE_AGENTS that carries record_verdict and that figure_relation_refusal refuses
    left without record_verdict and marked with the reason in FIGURE_CHECK_REFUSED_FIELD, so it is
    no typed record and decides nothing, while it stays in the reply, a model's, shown as before
    (HONEST-OUTPUT-A); `refused` counts them. Any other agent, item or envelope is returned as it
    came. It only ever takes a verdict away: the verifiability gate and every screen after it run
    unchanged."""
    if agent not in UNPROMPTED_FIGURE_AGENTS or not isinstance(parsed, dict) or not isinstance(parsed.get("items"), list):
        return parsed, 0
    items, refused = [], 0
    for item in parsed["items"]:
        why = figure_relation_refusal(item) if isinstance(item, dict) and "record_verdict" in item else None
        if why:
            item = dict({k: v for k, v in item.items() if k != "record_verdict"}, **{FIGURE_CHECK_REFUSED_FIELD: why})
            refused += 1
        items.append(item)
    return (dict(parsed, items=items) if refused else parsed), refused


def reask_eligible(reason, unit_text, reply):
    """True when an answer refused for `reason` on this unit is re-asked once (D-652 fix 4): the
    reason is a missing part the answer could supply (REASK_REASONS), the unit holds no pipe table
    (a structural test, pairing_map._TABLE_ROW; A1's table claims go to the cell step, never here),
    and the reply is a model's own answer, not the rule check's decision (`rule_check`), which
    Python writes from probabilities."""
    if reason not in REASK_REASONS:
        return False
    if isinstance(reply, dict) and reply.get("rule_check"):
        return False
    return not any(pairing_map._TABLE_ROW.match(line) for line in str(unit_text or "").splitlines())


REASK_WORDS = {
    ABSENCE_CLAIM_NO_QUOTE: "an absence claim with no quote",
    NO_QUOTE_ABSENCE_RELATION: "an absence claim with no quote",
    NO_FIGURES_FIGURE_RELATION: "a figure comparison with no figures",
}


def reask_question(reasons):
    """The one re-ask's added instruction: what was missing, and that the same checks hold."""
    said = sorted({REASK_WORDS[r] for r in reasons if r in REASK_WORDS})
    return ("Your previous answer on this unit under this rule was refused, because it gave "
            + " and ".join(said) + ". Answer once more, on the same unit and rule. A claim that "
            "something is ABSENT must set `quote` to the exact words of the unit text above that it "
            "relies on, copied verbatim. A claim comparing two figures must set `value_a` and "
            "`value_b` to the two figures, copied from the unit text. The answer is checked by the "
            "same rules as before; if you cannot quote the unit or give its figures, give no item.")


def _one_wording(first, second):
    """True when two folded quotes are the same words, whatever their punctuation."""
    return re.findall(r"\w+", first) == re.findall(r"\w+", second)


def _two_passages(first, second, text):
    """True when two different quotes stand at places of `text` that do not overlap. The
    same words are one passage, whatever their punctuation; a shared span is one passage;
    so is a quote inside the other, unless the shorter also stands elsewhere. All three
    are folded (_squash)."""
    if _one_wording(first, second):
        return False

    def places(quote):
        found, at = [], text.find(quote)
        while at != -1:
            found.append(at)
            at = text.find(quote, at + 1)
        return found
    return any(a + len(first) <= b or b + len(second) <= a
               for a in places(first) for b in places(second))


def mark_screened(item):
    """The item a judged path keeps, with Python's mark when it is a relation in words,
    which judged_item_refusal has just held to its quotes (finding_record.is_finding)."""
    if item.get("relation") in finding_record.TEXT_RELATIONS:
        return dict(item, **{finding_record.SCREENED_FIELD: True})
    return item


def reply_kept_reason(reply):
    """D-068: None when a judging reply may give records, else why it gives none. Only
    a reply the call marks ok and that did not refuse the task is read; a failed call's
    best-effort object is never a record. The refusal is the wrapper's own test, which also
    reads the reply as written, since a valid envelope is rebuilt without its status."""
    import reply_records
    if not isinstance(reply, dict) or reply.get("ok") is not True:
        return "reply_failed"
    if reply_records.is_refusal(reply.get("parsed"), reply.get("raw_text")):
        return "reply_refused"
    return None


def reply_items(reply):
    """The items a reply carries, as the judged-absence stamping reads them (an
    envelope's `items`, or a bare list), objects only."""
    parsed = reply.get("parsed") if isinstance(reply, dict) else None
    raw = parsed.get("items") if isinstance(parsed, dict) else parsed
    return [i for i in raw if isinstance(i, dict)] if isinstance(raw, list) else []


def plan_rule(item, *, rule_id, source_rule_id):
    """`item` attributed to the rule of the PLAN: every rule-id spelling the reply wrote is
    replaced by the plan's registry id, and the operator's own id is the plan's (left out when
    the rule has none). The plan was one unit against one rule, so a rule the reply names is
    not what was asked (open item 29 (2))."""
    item = {k: v for k, v in item.items()
            if k not in finding_record.RULE_ID_FIELD_ALIASES and k != "source_rule_id"}
    item["rule_id"] = rule_id
    if source_rule_id:
        item["source_rule_id"] = source_rule_id
    return item


def stamp_from_plan(items, *, rule_id, source_rule_id):
    """D-068: answers on a plan Python could compute nothing for, attributed to the
    rule of the PLAN, never to a rule the reply names. The items come from the same
    stamping as a judged absence's (unit, item id and revision set by Python); here
    every rule-id spelling the reply wrote is replaced by the plan's registry id, the
    operator's own id is the plan's (left out when the rule has none), the absence
    path that stamping sets is removed (these are not absences unless the relation
    says so, and then they are model-written, never `computed`), and each record says
    which path kept it."""
    out = []
    for item in items or []:
        if not isinstance(item, dict):
            continue
        item = plan_rule({k: v for k, v in item.items() if k != "absence_path"},
                         rule_id=rule_id, source_rule_id=source_rule_id)
        item[JUDGED_PATH_FIELD] = JUDGED_PATH_UNCOMPUTABLE
        out.append(item)
    return out


def judging_call_counts(calls) -> dict:
    """S2 checker round 3 (item 2): the judging calls split by what they were
    asked. A judged-absence call is never asked for a note on Python's findings,
    and nor is a call on a plan Python computed nothing for (open item 29 (1)), so each
    is counted apart from the calls that could carry one."""
    calls = [c for c in calls or [] if isinstance(c, dict)]
    absence = sum(1 for c in calls if c.get("plan_kind") == JUDGED_ABSENCE_PLAN)
    uncomputable = sum(1 for c in calls if c.get("plan_kind") == UNCOMPUTABLE_PLAN)
    pairs = sum(1 for c in calls if c.get("plan_kind") == PASSAGE_PAIR_PLAN)
    cells = sum(1 for c in calls if c.get("plan_kind") == CELL_CLAIM_PLAN)
    # D-681: a table tool request is counted apart, and its key is written only when one was made.
    requests = sum(1 for c in calls if c.get("plan_kind") == CELL_CLAIM_REQUEST_PLAN)
    return dict({"calls": len(calls), "note_calls": len(calls) - absence - uncomputable - pairs - cells - requests,
                 "absence_calls": absence, "uncomputable_calls": uncomputable, "pair_calls": pairs, "cell_calls": cells},
                **({"request_calls": requests} if requests else {}))


def notes_on_python_findings(records) -> int:
    """S2 checker round 3 (item 2): THE count of model notes kept on Python's
    findings, one per record that carries one. Every file counts with this, so a
    call whose sentence sits on two findings counts two notes everywhere."""
    return sum(1 for r in records or [] if isinstance(r, dict)
               and not finding_record.is_model_written(r)
               and r.get("explanation_by") == finding_record.WRITTEN_BY_MODEL)


@localization.presentation
def judging_call_line(record) -> str:
    """One judging call in a reader's words, in the run's output language."""
    outcome = record.get("outcome")
    if outcome == "judged_absence":
        said = localization.text(JUDGING_OUTCOMES["judged_absence"],
                                 listed=int(record.get("absence_listed") or 0),
                                 refused=int(record.get("absence_refused") or 0))
    elif outcome == "judged_uncomputable":
        said = localization.text(JUDGING_OUTCOMES["judged_uncomputable"],
                                 listed=int(record.get("judged_listed") or 0),
                                 refused=int(record.get("judged_refused") or 0))
    else:
        said = localization.text(JUDGING_OUTCOMES.get(outcome, str(outcome)))
    return localization.text(
        "Judging call {call} on unit {unit} under rule {rule} (model: {model}): {outcome}.",
        call=record.get("call_id") or localization.text(finding_record.NOTE_MODEL_NOT_RECORDED),
        unit=record.get("unit_id") or "?", rule=record.get("rule_id") or "?",
        model=record.get("model") or localization.text(finding_record.NOTE_MODEL_NOT_RECORDED),
        outcome=said)


def note_models(items):
    """The models whose sentences sit in these records as notes (flat, sorted)."""
    return sorted({str(i.get("explanation_model")) for i in items or []
                   if isinstance(i, dict) and i.get("explanation_by") == finding_record.WRITTEN_BY_MODEL
                   and i.get("explanation_model")})


# Reader check RC12: the provenance of a computed ABSENCE, which involves no figure.
ABSENCE_PROVENANCE = ("Checked in code: the field is absent from this unit's text; "
                      "not judged by a model.")
# Reader check round 3 (item 3): the provenance sentence when the comment ends with
# a model's note. Check 269's two sentences stay word for word for every comment
# that carries no model note.
COMPUTED_PROVENANCE_WITH_NOTE = ("The figures were computed in code from this unit; "
                                 "only the note quoted at the end was written by a model.")
ABSENCE_PROVENANCE_WITH_NOTE = ("Checked in code: the field is absent from this unit's text; "
                                "only the note quoted at the end was written by a model.")


def _number_tokens(text):
    return re.findall(r"(?<![\w.])\d+(?:\.\d+)?(?![\w.])", str(text or ""))


def _compared_unit_text(item, unit_texts):
    """RELATIONS-A: the text of the other unit a copy or carry compared a figure from,
    so that figure is written as that unit writes it; "" for every other record."""
    other = item.get("compared_unit_id") if isinstance(item, dict) else None
    record = (unit_texts or {}).get(other) if other else None
    return str(record.get("text") or "") if isinstance(record, dict) else ""


def written_tokens(item, unit_texts, rule_texts=None):
    """The numbers a finding's unit (and its rule) write, as written, for the one
    figure formatter (finding_record.figure_text; reader check round 3, item 7). For a
    copy or a carry, the other unit's numbers too (RELATIONS-A)."""
    unit = (unit_texts or {}).get(item.get("unit_id")) if isinstance(item, dict) else None
    rule = str((rule_texts or {}).get(finding_record.resolved_rule_id(item)) or "") if isinstance(item, dict) else ""
    return _number_tokens((unit.get("text") if isinstance(unit, dict) else "") + " "
                          + _compared_unit_text(item, unit_texts) + " " + rule)


def _written(value, tokens):
    """Reader check RD18: a figure as the unit's own text (or its rule) writes it
    ("61", not "61.0") when that number is written there; otherwise None."""
    return finding_record.written_form(value, tokens)


def _figure(value, unit, tokens=None):
    """A figure, its unit after it (a bare ratio's unit "1" is not written). With
    the unit's own number tokens, a figure the text writes is shown as written;
    without them (or for a figure the text does not write) exactly as the typed
    record holds it. The one formatter is finding_record.figure_text."""
    return finding_record.figure_text(value, unit, tokens)


def _rule_text(item):
    """The registry id, and the operator's own id beside it, named as such (RD18)."""
    rule_id = finding_record.resolved_rule_id(item) or "?"
    own = item.get("source_rule_id")
    return ("%s (operator's id %s)" % (rule_id, own)) if own and own != rule_id else str(rule_id)


def relation_clause(item):
    """The relation in plain words, from the typed fields alone (no unit, no rule)."""
    a, b = item.get("value_a"), item.get("value_b")
    tokens = item.get("_written_tokens")
    fa, fb = _figure(a, item.get("unit_a"), tokens), _figure(b, item.get("unit_b"), tokens)
    relation = str(item.get("relation") or "")
    field = str(item.get("field_label") or "").strip()
    irregular = str(item.get("record_verdict") or "").lower() == "irregular"
    if relation == "licence_missing":
        return "a reference the rule requires is not present"
    if relation == "missing_field":
        if str(item.get("unit_b") or "") == "table_row":
            return TABLE_ROW_NOT_READ % field
        if str(item.get("unit_b") or "") == "rows" and a is not None and b is not None:
            return "the field '%s' is filled in %s of %s rows" % (
                field or "named by the rule", a, b)
        if field:
            return "the required field '%s' is not stated in this unit" % field
        return "a required value is absent"
    if a is None:
        return "a required value is absent"
    if b is None:
        return "the computed figure is %s" % fa
    name = field or "value"
    if relation == "above_band":
        clause = "the %s is %s, above the upper bound of %s" % (name, fa, fb)
    elif relation == "below_band":
        clause = "the %s is %s, below the lower bound of %s" % (name, fa, fb)
    elif relation == "ratio_out_of_range":
        clause = "the ratio %s is %s, %s the permitted bound of %s" % (
            name, fa, "outside" if irregular else "within", fb)
    elif relation == "sum_mismatch":
        # Reader check RC1: the addends are named, with their values, so the
        # reader can find them in the unit's passage.
        addends = item.get("addends")
        # The sum of figures written as whole numbers, written the same way (the
        # one formatter, finding_record.value_a_text).
        fa = finding_record.value_a_text(item, tokens)
        what = ("the values under '%s' (%s)" % (
            item.get("addend_field") or "?", finding_record.addends_text(item, tokens))
            if isinstance(addends, list) and addends else "the values listed")
        clause = ("%s add up to %s, but the stated %s is %s" % (what, fa, name, fb)
                  if irregular else
                  "%s add up to %s, matching the stated %s of %s" % (what, fa, name, fb))
    elif relation == "product_mismatch":
        names, values = item.get("factor_fields"), item.get("factors")
        if isinstance(names, list) and isinstance(values, list) and len(names) == len(values) == 2:
            what = "'%s' (%s) times '%s' (%s)" % (names[0], values[0], names[1], values[1])
        else:
            what = "the product of the factors"
        clause = ("%s comes to %s, but the stated %s is %s" % (what, fa, name, fb)
                  if irregular else
                  "%s comes to %s, matching the stated %s of %s" % (what, fa, name, fb))
    elif relation == "date_window":
        clause = "the gap between the two dates is %s, %s the allowed %s" % (
            fa, "longer than" if irregular else "within", fb)
    elif relation == "rate_mismatch":
        # RELATIONS-A: the three figures, named, so the reader can find them.
        # The two figures that give the stated one: a share is the part as a
        # share of the whole; a part is the rate of the whole; a whole is the
        # part at the rate.
        names, values = item.get("rate_fields"), item.get("rate_figures")
        if isinstance(names, list) and isinstance(values, list) and len(names) == len(values) == 3:
            (rn, pn, wn), (rv, pv, wv) = names, [_figure(v, "", tokens) for v in values]
            if field == rn:
                what = "'%s' (%s) as a share of '%s' (%s)" % (pn, pv, wn, wv)
            elif field == pn:
                what = "'%s' (%s) of '%s' (%s)" % (rn, rv, wn, wv)
            else:
                what = "'%s' (%s) at '%s' (%s)" % (pn, pv, rn, rv)
        else:
            what = "the rate the unit states"
        clause = ("%s gives %s, but the stated %s is %s" % (what, fa, name, fb)
                  if irregular else
                  "%s gives %s, matching the stated %s of %s" % (what, fa, name, fb))
    elif relation == "unit_mismatch":
        clause = ("the %s is written as %s, in another measure than the %s its comparison uses; "
                  "read in that measure it is %s" % (name, fb, item.get("unit_a") or "?", fa))
    elif relation == "copy_mismatch":
        source = item.get("compared_unit_id") or "?"
        clause = ("the %s carries %s, but unit %s states its %s as %s" % (
                      name, fb, source, item.get("compared_field") or name, fa)
                  if irregular else
                  "the %s carries %s, matching unit %s" % (name, fb, source))
    elif relation == "carry_mismatch":
        source = item.get("compared_unit_id") or "?"
        clause = ("the %s carries %s, but the values under '%s' in unit %s add up to %s" % (
                      name, fb, item.get("compared_field") or name, source, fa)
                  if irregular else
                  "the %s carries %s, matching what unit %s adds up to" % (name, fb, source))
    else:
        clause = "the computed figure is %s, compared with %s (relation %s)" % (
            fa, fb, relation or "unnamed")
    return clause


def computed_sentence(item):
    """One sentence: the unit, the rule, both figures with units, the relation.

    refine R2's rule stands: the figures lead every comment, whatever a model
    wrote, and the lead names only the bound that was crossed. S2a: the sentence
    is built from the typed fields and nothing else. Reader check RC16: when the
    caller knows the unit's own heading it is named beside the id."""
    unit = item.get("unit_id") or "document-level"
    title = str(item.get("unit_title") or "").strip()
    if title:
        unit = "%s (%s)" % (unit, title)
    return "Unit %s under rule %s: %s." % (unit, _rule_text(item), relation_clause(item))


def _unit_title(unit_record):
    """The unit's own heading, as written (without the markdown hashes). Only a
    heading names a unit: a unit whose text opens with ordinary content has no
    title, and its first line is never presented as one."""
    if not isinstance(unit_record, dict):
        return ""
    title = str(unit_record.get("title") or "").strip()
    if not title:
        lines = [ln for ln in str(unit_record.get("text") or "").splitlines() if ln.strip()]
        title = lines[0] if lines and lines[0].lstrip().startswith("#") else ""
    return title.lstrip("#").strip()


def in_own_unit(ref, unit_id, unit_texts, unit_refs):
    """True when passage `ref`, in either of the document's copies, is a whole paragraph of
    this unit. A stored excerpt may be clipped, so one of PASSAGE_PREFIX_CHARS or more is read
    through that length."""
    raw = str(getattr(unit_refs, "passages", {}).get(ref, ""))
    text = _folded(raw)
    paragraphs = [_folded(p) for p in re.split(r"\n\s*\n", str(((unit_texts or {}).get(unit_id) or {}).get("text") or ""))]
    if len(raw) >= PASSAGE_PREFIX_CHARS:
        return any(p.startswith(text[:PASSAGE_PREFIX_CHARS // 2]) for p in paragraphs)
    return bool(text) and text in paragraphs


def model_item_notes(item, unit_texts, unit_refs, pairing=None):
    """Reader check RD2: plain-words notes on a MODEL-written item, decided by
    Python from what it already knows: whether the passage it cites is its unit's
    own, whether the pairing map found its rule applies to its unit, whether a
    sum it claims names any addends, and whether its unit states its figures."""
    notes = []
    unit_id = item.get("unit_id")
    own = (unit_refs or {}).get(unit_id)
    owner = {ref: uid for uid, ref in (unit_refs or {}).items()}
    for ref in [str(r) for r in (item.get("source_refs") or []) if r][:3]:
        if own and ref == own:
            continue
        other = owner.get(ref)
        if not (other and other != unit_id) and in_own_unit(ref, unit_id, unit_texts, unit_refs):
            continue
        if other and other != unit_id:
            title = _unit_title((unit_texts or {}).get(other)) or other
            notes.append("It cites %s, which is the passage of %s, not this unit's own passage%s." % (
                ref, title, (" (%s)" % own) if own else ""))
        else:
            notes.append("It cites %s, which is not this unit's own passage%s." % (
                ref, (" (%s)" % own) if own else ""))
    rule_id = finding_record.resolved_rule_id(item)
    for entry in (pairing or {}).get("units") or []:
        if entry.get("unit_id") != unit_id:
            continue
        for rejected in entry.get("rejected") or []:
            rid = rejected.get("rule_id") if isinstance(rejected, dict) else None
            if rid and rid == rule_id:
                notes.append("Python's pairing map found that rule %s does not apply to this unit: %s." % (
                    rule_id, str(rejected.get("reason") or "no reason recorded").rstrip(".")))
    if item.get("relation") == "sum_mismatch" and not item.get("addends"):
        notes.append("The model names no addends for this sum.")
    if figures_in_unit(item, unit_texts) is False:
        notes.append("The unit it names does not state these figures.")
    # D-S41: a pair decided from the model's probabilities has no sentence of the model's; the
    # decision and its confidence are Python's to state, from the row that carries them.
    for row in ((pairing or {}).get("passage_pairs") or []) + ((pairing or {}).get("cell_claims") or []):
        note = (row.get("decision_notes") or {}).get(item.get("item_id"))
        if note:
            notes.append(note)
    return notes


# TWO-F. The operator's ruling on what a declared severity DOES.
#
# Before this, a convention's severity was parsed, gated by check 197, carried
# into the registry, rendered in summaries, and DECIDED NOTHING: every computed
# amendment hardcoded "required". An operator writing [advisory] got a correctly
# parsed advisory severity, an amendment marked required, and no error.
#
# The ruling, deliberately narrow and not a wider taxonomy:
#   advisory     produces its FINDING and does NOT produce an amendment. An
#                amendment is a proposed change to the document, and a rule
#                whose own words are "may" or "consider" is not asking for one.
#   required     behaves exactly as it did.
#   recommended  behaves as required. Not separately ruled by the operator;
#                treated this way because "should" is still asking for a change
#                where "may" is not. Recorded rather than asked.
#
# An UNKNOWN severity is refused rather than guessed: see _severity_makes_amendment.
AMENDING_SEVERITIES = ("required", "recommended")
NON_AMENDING_SEVERITIES = ("advisory",)


def _severity_makes_amendment(severity):
    """Does a rule at this severity produce an amendment? (bool, reason).

    An unrecognised severity is REFUSED, not defaulted. Defaulting it either way
    is the failure this whole item exists to fix: a value nobody can act on,
    acted on silently. The refusal names the value and what is recognised."""
    s = str(severity or "").strip().lower()
    if not s:
        # No severity at all is the pre-TWO-F state and the parser's own
        # default path; it amends, which is the behaviour every existing
        # caller and corpus already has.
        return True, "no severity declared; amends, as before this rule existed"
    if s in AMENDING_SEVERITIES:
        return True, "%s: asks for a change, so it proposes one" % s
    if s in NON_AMENDING_SEVERITIES:
        return False, ("%s: the finding stands and is reported, but an amendment "
                       "is a proposed change to the document and an advisory rule "
                       "is not asking for one" % s)
    return None, ("unrecognised severity %r; recognised: %s. Refused rather than "
                  "guessed, because a severity nobody can act on must not be acted "
                  "on silently." % (s, ", ".join(AMENDING_SEVERITIES +
                                                 NON_AMENDING_SEVERITIES)))


def severity_of_rule(rule_id, rules_by_id):
    """The declared severity for a registry rule id, or "" when unknown."""
    rule = (rules_by_id or {}).get(rule_id) or {}
    return str(rule.get("severity") or "").strip().lower()


def ensure_amendments_for_findings(amendments, findings, *, document_level="document-level",
                                   unit_texts=None, refusal_sink=None,
                                   rules_by_id=None, computed_provenance=True,
                                   unit_refs=None):
    """Add an amendment for every irregular Finding not already represented.

    unit_texts: passed straight through to amendment_from_finding (see its own
    docstring): the {unit_id: {"text": ...}} map the caller already built once
    per document from unit_texts_for(doc["text"], doc["id"]), so a computed
    amendment's original_text is the document's actual passage, not its unit
    id. Optional, defaults to None (amendment_from_finding's own fallback),
    for any caller not yet passing it.

    refusal_sink: optional, a list the caller supplies to be appended to (not
    the return value: changing this function's return SHAPE would break every
    existing 2-value-unpack caller, of which there are a dozen, most in the
    gate). Purely additive: None (the default, every caller before today) means
    no tracking, byte-identical behavior. When given, one dict is appended for
    every irregular Finding this function could NOT turn into an amendment,
    with the reason and the item itself, so a caller with bus access (pipeline.
    py) can post a visible refusal rather than the finding simply vanishing.
    Found live: PRACTICE_AUDITOR wrote 5 genuinely irregular findings tonight
    that amendment_from_finding could not build from (before the rule_id-alias
    fix above, none of them named their rule under the one field name this
    function required); every one was dropped with nothing on the bus, in the
    console, or anywhere else saying it had ever existed.

    Returns (amendments, added). An amendment the model wrote is never replaced;
    this only fills gaps, so a working drafter is unaffected and a failed one no
    longer costs the run its findings.
    """
    out = list(amendments or [])
    covered = set()
    for a in out:
        if isinstance(a, dict):
            covered.add((str(a.get("finding_unit_id") or a.get("original_text") or ""),
                         str(a.get("convention_ref") or "")))
    added = 0
    for item in findings or []:
        if not finding_record.is_finding(item):
            continue
        if str(item.get("record_verdict") or "").lower() != "irregular":
            continue
        resolved_rule = finding_record.resolved_rule_id(item)
        key = (str(item.get("unit_id") or ""), str(resolved_rule or ""))
        if key in covered:
            continue
        # TWO-F: the declared severity decides whether this finding becomes an
        # amendment. The FINDING is untouched either way: it was already made,
        # it is already on the bus, and an advisory rule's finding is still
        # reported. Only the amendment is withheld, and visibly.
        if rules_by_id is not None:
            _sev = severity_of_rule(resolved_rule, rules_by_id)
            _amends, _why = _severity_makes_amendment(_sev)
            if _amends is None:
                if refusal_sink is not None:
                    refusal_sink.append({"item": item, "reason": _why,
                                         "unit_id": item.get("unit_id"),
                                         "rule_id": resolved_rule,
                                         "severity": _sev})
                continue
            if not _amends:
                if refusal_sink is not None:
                    refusal_sink.append({"item": item, "reason": _why,
                                         "unit_id": item.get("unit_id"),
                                         "rule_id": resolved_rule,
                                         "severity": _sev,
                                         "finding_stands": True})
                continue
        built = amendment_from_finding(item, document_level=document_level, unit_texts=unit_texts,
                                       computed_provenance=computed_provenance,
                                       unit_refs=unit_refs, rule_severity=severity_of_rule(
                                           finding_record.resolved_rule_id(item), rules_by_id),
                                       rule_texts=({rid: (r or {}).get("rule") for rid, r in rules_by_id.items()}
                                                   if rules_by_id is not None and unit_refs is not None else None))
        if built is None:
            if refusal_sink is not None:
                reason = ("no rule id under any known field name "
                         "(rule_id/procedure_id/conv_id/convention_ref)") if not resolved_rule \
                    else "amendment_from_finding declined this finding"
                refusal_sink.append({"item": item, "reason": reason,
                                     "unit_id": item.get("unit_id"), "rule_id": resolved_rule})
            continue
        out.append(built)
        covered.add(key)
        added += 1
    return out, added


def suppress_contradicted_amendments(amendments, unit_texts, rules_by_id, vocabulary):
    """Drop a model-authored amendment that the arithmetic has already refuted.

    The control run is why this exists. On a document with nothing wrong in it,
    paired review computed zero findings and made zero calls, and AMENDMENT_DRAFTER
    then wrote an amendment claiming the parcel areas did not sum. Python had
    computed that exact sum on that exact unit and found it correct. One invented
    finding on a clean document is the number the answer key says decides whether
    the system is usable.

    The rule is narrow on purpose. An amendment is refused ONLY when all three hold:
    it was not derived from a computed finding, Python actually computed a check for
    its (unit, rule) pair, and every such check AGREED. A claim about something the
    arithmetic cannot decide is untouched, because the model is still the only thing
    that can read a band out of a corpus passage.

    Returns (kept, refused). Each refused amendment is returned with the reason, so
    it is refused loudly rather than vanishing.
    """
    kept, refused = [], []
    for amendment in amendments or []:
        if not isinstance(amendment, dict):
            kept.append(amendment)
            continue
        if amendment.get("derived_from") == "computed_finding":
            kept.append(amendment)
            continue
        unit_id = str(amendment.get("finding_unit_id") or amendment.get("original_text") or "")
        rule_id = str(amendment.get("convention_ref") or "")
        unit = unit_texts.get(unit_id)
        rule = rules_by_id.get(rule_id)
        if unit is None or rule is None:
            kept.append(amendment)
            continue
        scalars, columns, row_counts = extract_fields(unit.get("text", ""))
        present = pairing_map.unit_fields(unit.get("text", ""))
        needed = pairing_map.needed_fields(rule.get("rule", ""), vocabulary)
        checks = compute_checks(scalars, columns, rule_text=rule.get("rule", ""),
                                row_counts=row_counts, needed=needed,
                                present_labels=present)
        # compute_checks returns the unit's sum and product checks whatever the
        # rule is, because those do not depend on it. So a band rule looked
        # "decided" by arithmetic about a completely different field. Only a check
        # whose stated field is one THIS rule names counts as this rule's evidence.
        relevant = [c for c in checks
                    if pairing_map._norm_label(c.get("stated_field") or "") in needed]
        if not relevant:
            kept.append(amendment)          # arithmetic has no opinion on this rule
            continue
        if disagreements(relevant):
            kept.append(amendment)          # arithmetic agrees there is a problem
            continue
        checks = relevant
        refused.append((amendment,
                        "the arithmetic computed %d check(s) for %s on %s and every one "
                        "agreed" % (len(checks), rule_id, unit_id)))
    return kept, refused


def unit_texts_for(document_text, document_id=""):
    """The unit map suppress_contradicted_amendments needs, keyed by unit id."""
    return {u["unit_id"]: u for u in pairing_map.split_units(document_text,
                                                             document_id=document_id)}


def figures_in_unit(item, unit_texts):
    """Reader check RC6: does the unit a record names actually state the record's
    figures? True when every figure it carries is a number written in that unit's
    text, False when one is not, None when there is no unit text or no figure to
    look for. Structural: numbers are read off the text, nothing is interpreted."""
    unit = (unit_texts or {}).get(item.get("unit_id")) if isinstance(item, dict) else None
    figures = [item.get(k) for k in ("value_a", "value_b")
               if isinstance(item.get(k), (int, float)) and not isinstance(item.get(k), bool)]
    if not isinstance(unit, dict) or not figures:
        return None
    written = [float(n) for n in re.findall(r"\d+(?:\.\d+)?", str(unit.get("text") or "").replace(",", ""))]
    return all(any(_close(float(f), w) for w in written) for f in figures)


def _folded(text):
    return " ".join(str(text or "").split())


# Open item 49: the sentence for a field a table has as a row label.
TABLE_ROW_NOT_READ = ("'%s' was not read in this unit: its table has a row with that label, "
                      "and Python reads a table's header, not its rows")

# From this length a stored excerpt may be clipped, and it is compared through it.
PASSAGE_PREFIX_CHARS = 200


class PlacedUnits(dict):
    """{unit_id: REF-*}, with `passages`: {REF-*: excerpt} over all of the document's rows, so
    a reader can tell a citation of the unit's own text in the document's other copy."""

    def __init__(self, placed, passages):
        super().__init__(placed)
        self.passages = passages


def one_claim(placed, unit_texts):
    """`placed` without any passage more than one unit claims: one of them would be wrong,
    and Python cannot say which. Row units share their table's passage, rightly."""
    claims = {}
    for ref in placed.values():
        claims[ref] = claims.get(ref, 0) + 1
    return {unit: ref for unit, ref in placed.items()
            if claims[ref] == 1 or (unit_texts.get(unit) or {}).get("kind") == "row"}


def review_copy(rows):
    """The operational rows of one document's index entries, or all of them when it has
    none. Measured (open item 31, D-265): every saved amendment with no REF id sat on a unit
    opening two passages, this document's two copies, exactly one of them operational."""
    return [r for r in rows if r.get("input_type") == "operational"] or rows


def unit_passage_refs(unit_texts, entries, document_id):
    """{unit_id: REF-*} for every unit whose own passage Python can place (S2a 5).

    Structural only: the unit's first non-empty line (its heading, or the first
    line of a preamble) is compared, whitespace-folded, with the FIRST LINE of
    each of this document's own indexed passages. Exactly one passage opening
    with it places the unit there; none or several leave the unit unplaced, and an
    amendment on it then says so rather than borrowing a passage that is not the
    unit's. A document under review is indexed twice, as grounding and as the target,
    and only the copy under review counts (`review_copy`): the two are one passage."""
    rows = []
    for e in entries or []:
        row = e.as_dict() if hasattr(e, "as_dict") else e
        if isinstance(row, dict) and row.get("document_id") == document_id and row.get("ref_id"):
            rows.append(row)
    passages = [(str(row["ref_id"]), str(row.get("text_excerpt") or "")) for row in review_copy(rows)]
    out = {}
    for unit_id, unit in (unit_texts or {}).items():
        lines = [ln for ln in str((unit or {}).get("text") or "").splitlines() if ln.strip()]
        if not lines:
            continue
        head = _folded(lines[0])
        # S2 checker A8 and adversarial round 2 (b): the heading must be the
        # passage's FIRST LINE exactly, never sit inside another passage and never
        # be the start of a longer heading ("## Lot 1" in "## Lot 12" or in
        # "## Lot 1 - annex").
        hits = sorted({ref for ref, text in passages if head and opens_with(text, head)})
        if len(hits) == 1:
            out[unit_id] = hits[0]
    return PlacedUnits(one_claim(out, unit_texts or {}),
                       {str(r["ref_id"]): str(r.get("text_excerpt") or "") for r in rows})


def opens_with(passage, head):
    """True when the passage's first non-empty line, whitespace-folded within the
    line, is exactly the heading (adversarial round 2 (b): folding the whole
    passage removed its line breaks, so "## Lot 1" opened a passage headed
    "## Lot 1 - annex")."""
    first = next((ln for ln in str(passage or "").splitlines() if ln.strip()), "")
    return bool(head) and _folded(first) == head
