"""Where a sentence ends, in any script, decided by the text's form (D-668, READING-A).

passage_pairs used to end a sentence only at `.`, `!` or `?` followed by white space and a
capital or a digit, so a line in Chinese or Japanese (no space after `。`), Hindi (`।`), Arabic
(`؟`), Greek (`;`) or Armenian (`։`) was one passage, and its short sentences under the word
floor were dropped. No language and no locale is named here. What is read is the form:

- a sentence TERMINATOR is a character whose Unicode name says it is a full stop, a question
  mark, an exclamation mark or a danda, in any script (`terminators`), an inverted opening mark
  (Spanish `¿`) and a combining or modifier mark left out;
- after a NARROW terminator (and any closing quotes or brackets) a sentence ends where white
  space is followed, past any opening quote or bracket, by a digit or by a letter that is not
  lowercase (a capital, or a letter of a script with no case): "e.g. the" stays one sentence;
- after a WIDE terminator (East Asian width wide or fullwidth, the form of `。` and `！`) a
  sentence ends at once, with or without white space, since those scripts put no space there;
- a word is the one tokeniser's (`pairing_map.words`); a run of wide characters counts as one
  word for every two of its characters, since those scripts write no space between words.

For ASCII text the ends are exactly the ones the old pattern found, and the word count is the
same. One more end, apart from `ends` (D-1277 fix (2)): `no_space_ends` finds a narrow stop with
no white space after it, an uppercase letter at once after it and a lowercase word of at least a
declared number of letters before it ("word.Next"); its caller declares that number in config,
and a caller that declares none gets `ends` alone. A stretch of more than `LONGEST` characters in which no end is found is text Python cannot
split: it is refused on the record (`refusal`), never handed on as one sentence; why is
`no_sentence_end` (no terminator in it: Thai, or a script whose stop has no such name) or
`sentence_end_not_decided` (a terminator Python could not decide on, as before a lowercase
letter in a script whose letters are all lowercase).
"""
from __future__ import annotations

import functools
import sys
import unicodedata

import pairing_map

# Measured on every Markdown file under benchmark/ (1317 files, 16 November 2026): the longest
# passage any of them gives is far below this, so nothing shipped is refused (check 498).
LONGEST = 1200
NO_END, NOT_DECIDED = "no_sentence_end", "sentence_end_not_decided"
_NAMES = ("FULL STOP", "QUESTION MARK", "EXCLAMATION MARK", "DANDA")
_NOT_NAMES = ("INVERTED", "COMBINING", "MODIFIER")
# The old pattern's quote and bracket marks, kept so ASCII text ends where it always did.
_OLD_CLOSING = "\"')]" + chr(0x201D) + chr(0x2019)
_OLD_OPENING = "\"'([" + chr(0x201C) + chr(0x2018)


@functools.lru_cache(maxsize=1)
def terminators() -> frozenset:
    """Every sentence terminator of the Basic and Supplementary Multilingual Planes, by name."""
    found = set()
    for code in range(min(sys.maxunicode, 0x1FFFF) + 1):
        name = unicodedata.name(chr(code), "")
        if any(n in name for n in _NAMES) and not any(n in name for n in _NOT_NAMES):
            found.add(chr(code))
    return frozenset(found)


def _wide(ch) -> bool:
    return unicodedata.east_asian_width(ch) in ("W", "F")


def _closing(ch) -> bool:
    """A closing quote or bracket: an ASCII one of the old pattern's, or any other character of
    a closing or quote punctuation class (a quote mark closes in one script and opens in another,
    so its place, right after the terminator, decides)."""
    if ch.isascii():
        return ch in _OLD_CLOSING
    return ch in _OLD_CLOSING or unicodedata.category(ch) in ("Pe", "Pf", "Pi")


def _opening(ch) -> bool:
    """An opening quote or bracket, or an inverted opening mark (`¿`, `¡`)."""
    if ch.isascii():
        return ch in _OLD_OPENING
    return (ch in _OLD_OPENING or unicodedata.category(ch) in ("Ps", "Pi", "Pf")
            or (unicodedata.category(ch) == "Po" and "INVERTED" in unicodedata.name(ch, "")))


def _starts(ch) -> bool:
    """A character a sentence may start with after a narrow terminator: a digit, or a letter
    that is not lowercase (the old pattern's capital, widened to every script's)."""
    return ch.isdigit() or (ch.isalpha() and unicodedata.category(ch) != "Ll")


def ends(line: str) -> list:
    """The offsets in `line` where a sentence ends and the next begins, in order."""
    stops = terminators()
    out, i, n = [], 0, len(line)
    while i < n:
        if line[i] not in stops:
            i += 1
            continue
        j = i
        while j < n and line[j] in stops:
            j += 1
        wide = _wide(line[j - 1])
        while j < n and _closing(line[j]):
            j += 1
        k = j
        while k < n and line[k].isspace():
            k += 1
        if wide:
            if k < n:
                out.append(k)
        elif k > j and k < n:
            # one opening mark at most, then a letter; or a digit with no mark before it
            if _opening(line[k]):
                if k + 1 < n and line[k + 1].isalpha() and unicodedata.category(line[k + 1]) != "Ll":
                    out.append(k)
            elif _starts(line[k]):
                out.append(k)
        i = max(j, i + 1)
    return out


def _word_before(line: str, at: int, min_letters: int) -> bool:
    """True when the text joined to the stop at `at` (back to white space, past any opening
    quote or bracket) is one lowercase word of at least `min_letters` letters: lowercase
    letters of any script with case (Unicode category Ll), nothing else. An initial, a figure,
    a capital or a dotted run ("e.g", "J.R", "a.b") is no such word."""
    start = at
    while start > 0 and not line[start - 1].isspace():
        start -= 1
    while start < at and _opening(line[start]):
        start += 1
    word = line[start:at]
    return len(word) >= min_letters and all(unicodedata.category(ch) == "Ll" for ch in word)


def _word_after(line: str, at: int) -> bool:
    """True when the stretch from `at` to white space, closing punctuation at its end set aside,
    is one word that starts a sentence: letters only, and past its first letter lowercase as its
    second (a capitalised word, or one letter). So a dotted id ("Part.part"), a call
    ("Method(arg)"), a figure and an all-capitals token ("PDF") are no sentence start (D-1277
    review N4)."""
    end = at
    while end < len(line) and not line[end].isspace():
        end += 1
    while end > at and not line[end - 1].isalnum():
        end -= 1
    word = line[at:end]
    return bool(word) and word.isalpha() and (len(word) == 1 or unicodedata.category(word[1]) == "Ll")


def no_space_ends(line: str, min_letters) -> list:
    """D-1277 fix (2): the offsets where a sentence ends at a narrow stop with NO white space after
    it. It ends there only when an uppercase letter (Unicode Lu or Lt, any script with case)
    follows the stop at once and the text joined to the stop before it is a lowercase word of at
    least `min_letters` letters (`_word_before`), and the stretch after it is one capitalised word
    (`_word_after`). So "word.Next" ends, while initials ("J.R.Name"), decimals ("3.5"), a short
    word ("e.g.The", "is.It"), a capitalised or mixed token, a dotted id ("name.Part.part"), a call
    ("obj.Method(arg)") and an all-capitals token ("report.PDF") stay whole. Still cut, since form
    cannot tell them from a sentence end: "self.Name", "example.Com", "etc.The". Structure only, never a signal. `min_letters` is declared in config
    (config/passage_pairs.json sentence_end.no_space_min_letters); None or 0 finds none, so a
    caller that declares nothing gets `ends` alone."""
    if not min_letters:
        return []
    stops = terminators()
    out, i, n = [], 0, len(line)
    while i < n:
        if line[i] not in stops:
            i += 1
            continue
        j = i
        while j < n and line[j] in stops:
            j += 1
        if (j < n and not _wide(line[j - 1]) and unicodedata.category(line[j]) in ("Lu", "Lt")
                and _word_before(line, i, min_letters) and _word_after(line, j)):
            out.append(j)
        i = j
    return out


def size(text: str) -> int:
    """How many words `text` holds: the one tokeniser's words, a hyphen separating, each run of
    wide characters counting one word per two characters (at least one)."""
    count = 0
    for word in pairing_map.words(text, join_hyphens=False):
        wide = sum(1 for ch in word if _wide(ch))
        count += max(1, wide // 2) if wide else 1
    return count


def refusal(piece: str):
    """None when `piece` is a sentence Python may hand on; else why it cannot be split."""
    if len(piece) <= LONGEST:
        return None
    stops = terminators()
    return NOT_DECIDED if any(ch in stops for ch in piece) else NO_END
