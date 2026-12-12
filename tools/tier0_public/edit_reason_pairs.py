"""Edit and reason pairs from public bills: the text before, an exact change, and the member's printed statement.

Nothing here fetches: it reads bill prints (Akoma Ntoso XML, or the HTML that carries page and line marks) and
amendment records already on disk. Every change is located by page and line and applied in Python; whatever cannot
be placed exactly is refused with its reason. All words are human; no model writes any field.
"""
import hashlib
import re

from lxml import etree, html

MARK = re.compile("([^]*)")
SKIP = {"authorialnote", "meta", "toc", "style", "script"}
BLOCK = {"heading", "subheading", "p", "section", "subsection", "paragraph", "subparagraph", "level", "hcontainer",
         "part", "chapter", "quotedstructure", "tr", "intro", "wrapup", "content", "div", "h1", "h2", "h3", "h4",
         "blockquote", "td", "item", "listintroduction"}
PLAIN = str.maketrans({"\u201c": '"', "\u201d": '"', "\u2018": "'", "\u2019": "'", "\u2014": "--", "\u2013": "-",
                       "\xa0": " "})
PLACE = re.compile(r"page (\d+), line (\d+),?\s*(.*)$", re.S | re.I)
TITLED = re.compile(r"\b(?:[Tt]he )?(?:Lord|Lady|Baroness|Viscount|Earl|Duke|Bishop|Countess|Mr|Mrs|Ms|Dr|Sir|Dame)"
                    r" (?!Chancellor|Speaker|Advocate|President|Privy)(?:of )?[A-Z][\w'-]+(?: [A-Z][\w'-]+)*"
                    r"(?: of [A-Z][\w'-]+(?: [A-Z][\w'-]+)*)?")
NOT_A_REASON = [("consequential", re.compile(r"\bconsequential\b|^see (?:the )?(?:amendment|explanat|clause|my )", re.I)),
                ("probing", re.compile(r"\bprob(?:e|es|ing)\b", re.I))]
PURPOSE = re.compile(r"\b(?:because|in order to|so that|so as to|to avoid|to prevent|to protect|to reduce|to improve"
                     r"|would otherwise|otherwise|as currently drafted|given that|since)\b", re.I)


class Refused(ValueError):
    """The change cannot be placed exactly."""


def plain(text):
    return re.sub(r"[ \t]+", " ", text.translate(PLAIN))


def name_of(el):
    return etree.QName(el).localname.lower() if isinstance(el.tag, str) else ""


class Print:
    """A bill print as units of text, with the place of every printed line."""

    def __init__(self, data):
        if b"<html" in data[:200].lower():
            self.root = html.fromstring(data.decode("utf-8-sig", "replace"))
        else:
            self.root = etree.fromstring(data, etree.XMLParser(resolve_entities=False, no_network=True, huge_tree=True))
        self.at = {}
        for el in self.root.iter():
            line = self.line_of(el)
            if line:
                self.at.setdefault(line, el if isinstance(el.tag, str) else el.getparent())

    @staticmethod
    def line_of(el):
        if el.tag is etree.ProcessingInstruction:
            return (el.text or "").strip() if el.target == "L" else None
        if isinstance(el.tag, str) and el.get("data-line") and el.get("data-page"):
            return el.get("data-page") + "-" + el.get("data-line")
        return None

    @staticmethod
    def unit(el):
        """The smallest provision above `el`: a subsection or a schedule paragraph, else its whole clause."""
        while el is not None:
            eid = (el.get("id") or el.get("eId") or "") if isinstance(el.tag, str) else ""
            last = eid.split("__")[-1]
            if re.match(r"^(?:sec|subsec)_", last) or (last.startswith("para_") and "sched_" in eid
                                                       and "subsec" not in eid and eid.count("para_") == 1):
                return el
            el = el.getparent()
        return None

    def text(self, el):
        """(text, {line: start}) of an element."""
        out = []

        def walk(node):
            line = self.line_of(node)
            if line:
                out.append("" + line + "")
            if not isinstance(node.tag, str):
                return
            name = name_of(node)
            if name in SKIP or "display:none" in (node.get("style") or "").replace(" ", ""):
                return
            if name in BLOCK:
                out.append("\n")
            out.append(re.sub(r"\s+", " ", (node.get("startQuote") or "") + (node.text or "")))
            for child in node:
                walk(child)
                out.append(re.sub(r"\s+", " ", child.tail or ""))
            if name == "num" or (node.get("class") or "") == "num":
                out.append(" ")
            out.append(node.get("endQuote") or "")

        walk(el)
        # A number stands on its provision's own line: the breaks between the two go.
        raw = re.sub("((?:[ \n]|[^]*)*)", lambda m: m.group(1).replace("\n", ""),
                     plain("".join(out)))
        text, lines, pos = "", {}, 0
        for hit in list(MARK.finditer(raw)) + [None]:
            for ch in raw[pos:hit.start()] if hit else raw[pos:]:
                if ch in " \n" and (not text or text[-1] == "\n" or (ch == " " and text[-1] == " ")):
                    continue
                text += ch
            if hit:
                lines[hit.group(1)] = len(text)
                pos = hit.end()
        return text, lines


def once(text, want, lo, hi):
    """The one place `want` starts inside [lo, hi), as (start, end)."""
    pattern = re.compile(r"\s+".join(map(re.escape, want.split())))
    spots = [m.span() for m in pattern.finditer(text) if lo <= m.start() < hi]
    if len(spots) != 1:
        raise Refused("words found %d times at the line" % min(len(spots), 2))
    return spots[0]


def inner(text):
    """The words between the first quotation mark and the last."""
    hit = re.search(r'"(.*)"', text, re.S)
    if not hit:
        raise Refused("no quoted words")
    return hit.group(1).strip()


def joined(new):
    return ("" if new[0] in ",.;:)" else " ") + new


def change_of(order, text, lines, page, line):
    """(start, end, new words) of one amendment's printed order inside a unit's text."""
    key = f"{page}-{line}"
    if key not in lines:
        raise Refused("line not in the unit")

    def close(at):
        after = [v for v in lines.values() if v > at]
        end = min(after) if after else len(text)
        while text[end - 1] in " \n":
            end -= 1
        return end

    lo = lines[key]
    hi = close(lo)
    head, _, tail = order.partition("insert")
    new = inner(tail) if tail else ""
    if head.count("leave out") > 1 or re.search(r'"\s*,? and (?:leave out|after|at end)', tail):
        raise Refused("more than one step")
    if "leave out" in head:
        cut = head.split("leave out", 1)[1]
        pair_ = re.match(r'\s*from (first |second )?"([^"]+)" to (?:"([^"]+)"|end of line (\d+))', cut)
        one = re.match(r'\s*"([^"]+)"', cut)
        if pair_ and pair_.group(1):
            raise Refused("words counted, not placed")
        if pair_:
            _, start = once(text, pair_.group(2), lo, hi)
            if pair_.group(3):
                end = once(text, pair_.group(3), start, len(text))[0]
            elif f"{page}-{pair_.group(4)}" in lines:
                end = close(lines[f"{page}-{pair_.group(4)}"])
            else:
                raise Refused("last line not in the unit")
            while start < end and text[start] in " \n":
                start += 1
            return start, end, new + (" " if new and pair_.group(3) else "")
        if one:
            start, end = once(text, one.group(1), lo, hi)
            if not new:     # one space goes with the words
                end += text[end:end + 1] == " "
            return start, end, new
        raise Refused("cut given by lines or provisions")
    if not new:
        raise Refused("no new words")
    after = re.match(r'\s*after "([^"]+)"', head)
    before = re.match(r'\s*before "([^"]+)"', head)
    if after:
        end = once(text, after.group(1), lo, hi)[1]
        return end, end, joined(new)
    if before:
        start = once(text, before.group(1), lo, hi)[0]
        return start, start, new + " "
    if re.match(r"\s*at end", head):
        return hi, hi, ("\n" + new) if tail.lstrip().startswith("--") else joined(new)
    raise Refused("form of order not read")


def order_of(record):
    """(order text, page, line) from an API amendment record."""
    parts = []
    for row in record["amendmentLines"]:
        line = plain(re.sub(r"<[^>]+>", "", (row.get("hangingIndentation") or "") + " " + (row["text"] or ""))).strip()
        if row.get("isImage"):
            raise Refused("holds an image")
        if line and not line.startswith("["):
            parts.append(line)
    text = "\n".join(parts)
    hit = PLACE.search(text)
    if hit:
        return hit.group(3), hit.group(1), hit.group(2)
    if record.get("pageNumber") and record.get("lineNumber"):
        return text, str(record["pageNumber"]), str(record["lineNumber"])
    raise Refused("no page and line")


def statement_of(record):
    raw = (record.get("explanatoryText") or "").strip()
    text = plain(html.fromstring("<div>" + raw + "</div>").text_content()) if raw else ""
    return re.sub(r"\s+", " ", text).strip()


def kind_of(statement):
    """A first sort by form only; whether a statement truly gives a reason is for a reader."""
    for name, pattern in NOT_A_REASON:
        if pattern.search(statement):
            return name
    return "purpose words" if PURPOSE.search(statement) else "no purpose words"


def pair(record, book, bill, most=2500):
    """One row, or Refused."""
    order, page, line = order_of(record)
    statement = TITLED.sub("a member", statement_of(record))
    if not statement:
        raise Refused("no statement")
    el = book.at.get(f"{page}-{line}")
    unit = book.unit(el) if el is not None else None
    if unit is None:
        raise Refused("page and line not in the print")
    text, lines = book.text(unit)
    start, end, new = change_of(order, text, lines, page, line)
    old = text[start:end]
    if len(text) > most:
        raise Refused("unit too long")
    if old == new:
        raise Refused("changes nothing")
    return {"id": f"{bill}-{record['amendmentId']}", "split_group": bill, "order": order, "page": int(page),
            "line": int(line), "before": text, "start": start, "end": end, "old": old, "new": new,
            "after": text[:start] + new + text[end:],
            "reason": statement, "reason_kind_by_form": kind_of(statement),
            "provenance": {"before": "human, bill print", "new": "human, tabled amendment",
                           "reason": "human, member's explanatory statement", "model_text": False,
                           "before_sha256": hashlib.sha256(text.encode()).hexdigest()}}
