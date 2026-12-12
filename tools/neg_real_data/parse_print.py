"""Read one bill print (Akoma Ntoso XML) into text units that keep their GUID."""
import re

from lxml import etree

AKN = "{http://docs.oasis-open.org/legaldocml/ns/akn/3.0}"
BLOCKS = {"heading", "subheading", "p", "section", "subsection", "paragraph", "subparagraph", "level",
          "hcontainer", "part", "chapter", "item", "quotedStructure", "tr", "table", "listIntroduction",
          "intro", "wrapUp", "content", "num"}
SKIP = {"authorialNote", "meta", "toc"}
TOP_SECTION = re.compile(r"^sec_\d+[A-Z]*$")
TOP_SCHEDULE = re.compile(r"^sched_\d+[A-Z]*$")


def tag(el):
    return el.tag.split("}")[1] if isinstance(el.tag, str) and "}" in el.tag else ""


def render(el, masked=False):
    """The element's text. With `masked`, cross-references read as one mark."""
    out = []

    def walk(node):
        name = tag(node)
        if name in SKIP:
            return
        if masked and name in ("ref", "rref", "mref"):
            out.append("~ref~")
            return
        if name in BLOCKS:
            # A heading or paragraph that follows a number stays on its line.
            if not (out and out[-1] == "\x00"):
                out.append("\n")
        if name == "quotedStructure":
            out.append(node.get("startQuote") or "")
            out.append("\x00")
        if node.text and isinstance(node.tag, str):
            out.append(node.text)
        for child in node:
            if isinstance(child.tag, str):
                walk(child)
                if tag(child) == "num":
                    out.append(" ")
                    out.append("\x00")
                elif tag(child) == "td":
                    out.append(" | ")
            if child.tail:
                if child.tail.strip() or not (out and out[-1] == "\x00"):
                    out.append(child.tail)
        if name == "quotedStructure":
            out.append(node.get("endQuote") or "")

    # Blocks nested straight inside one another must not break a number from its text.
    def join(parts):
        text, hold = [], False
        for part in parts:
            if part == "\x00":
                hold = True
                continue
            if part == "\n":
                if not hold:
                    text.append("\n")
                continue
            part = re.sub(r"\s+", " ", part)
            if part.strip():
                hold = False
            elif hold:
                continue
            text.append(part)
        return "".join(text)

    walk(el)
    text = join(out)
    lines = [re.sub(r"[ \t]+", " ", line).strip() for line in text.split("\n")]
    text = "\n".join(line for line in lines if line)
    return re.sub(r"\s+([,.;:”’])", r"\1", text)


def words(text):
    return re.findall(r"\w+", text.lower())


class Print:
    def __init__(self, data):
        self.root = etree.fromstring(data, etree.XMLParser(resolve_entities=False, no_network=True, huge_tree=True))
        self.by_guid = {}
        self.clauses, self.schedules = {}, {}
        self.lines = {}
        for el in self.root.iter():
            if el.tag is etree.ProcessingInstruction or not isinstance(el.tag, str):
                if getattr(el, "target", None) == "L":
                    self.lines.setdefault((el.text or "").strip(), el.getparent())
                continue
            if el.get("GUID"):
                self.by_guid[el.get("GUID")] = el
            eid = el.get("eId") or ""
            if TOP_SECTION.match(eid):
                self.clauses[eid[4:]] = el
            elif TOP_SCHEDULE.match(eid):
                self.schedules[eid[6:]] = el

    def target(self, kind, number):
        return (self.clauses if kind == "clause" else self.schedules).get(str(number))

    def at(self, page, line):
        return self.lines.get(f"{page}-{line}")

    @staticmethod
    def is_unit(el):
        """A clause, a section inside inserted text, a schedule paragraph or a schedule."""
        eid = el.get("eId") or ""
        if not eid or not el.get("GUID"):
            return False
        if TOP_SECTION.match(eid) or TOP_SCHEDULE.match(eid):
            return True
        parts = eid.split("__")
        if parts[-1].startswith("sec_") and tag(el) == "section":
            return True
        inner = any(p.startswith(("sec_", "subsec_")) for p in parts)
        return parts[-1].startswith("para_") and not inner and sum(p.startswith("para_") for p in parts) == 1

    def unit_of(self, el, top=False):
        """The nearest enclosing unit, or the whole clause or schedule."""
        found = None
        while el is not None:
            if self.is_unit(el):
                found = el
                if not top:
                    return el
            el = el.getparent()
        return found

    @staticmethod
    def heading(el):
        node = el.find(AKN + "heading")
        return re.sub(r"\s+", " ", "".join(node.itertext())).strip() if node is not None else ""

    @staticmethod
    def number(el):
        node = el.find(AKN + "num")
        return re.sub(r"\s+", " ", "".join(node.itertext())).strip() if node is not None else ""

    def top_of(self, el):
        return self.unit_of(el, top=True)


def plain_heading(text):
    return re.sub(r"[^\w]+", " ", text.lower()).strip()


def match(el, before, after):
    """The same unit in a later print: by GUID, else by number and heading."""
    if el is None:
        return None, "none"
    other = after.by_guid.get(el.get("GUID"))
    if other is not None:
        return other, "guid"
    eid, head = el.get("eId") or "", plain_heading(before.heading(el))
    if TOP_SECTION.match(eid) or TOP_SCHEDULE.match(eid):
        pool = after.clauses if TOP_SECTION.match(eid) else after.schedules
        same = pool.get(eid.split("_", 1)[1])
        if same is not None and head and plain_heading(after.heading(same)) == head:
            return same, "number_and_heading"
        hits = [x for x in pool.values() if head and plain_heading(after.heading(x)) == head]
        if len(hits) == 1:
            return hits[0], "heading"
    return None, "none"
