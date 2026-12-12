"""Read committee debates (Hansard JSON) into debate groups, speeches and decisions.

A group opens when a Member moves an amendment or a new clause, or when the
Chair proposes that a clause or schedule stand part. The Chair's own list says
what else is debated with it. Formal record lines close or decide a question.
Nothing here judges meaning: every step is a fixed form of words.
"""
import html
import re

MOVE = re.compile(r"^I beg to move,? (?:Government )?amendment (?:No\. )?(\d+),")
SECOND = re.compile(r"^I beg to move,? That the (clause|schedule) be read a Second time", re.I)
STAND = re.compile(r"^Question (?:proposed|put), That the (clause|schedule)(?:, as amended,)? "
                   r"(?:stand part of the Bill|be the \w+ schedule to the Bill)", re.I)
AGAIN = re.compile(r"^(?:Question|Amendment|Motion)\b.{0,40}\b(?:again proposed|proposed \(this day\))", re.I)
VOTED = re.compile(r"^Amendment proposed: (\d+),")
HEADING = re.compile(r"^(New [Cc]lause|New [Ss]chedule|Clause|Schedule) (\d+)$")
LISTED = re.compile(r"(?:With this it will be convenient to (?:discuss|consider)|that with this we are (?:considering|discussing))", re.I)
MADE = re.compile(r"^Amendments? made: (\d+),")
AMENDMENT_LINE = re.compile(r"^(?:Government )?[Aa]mendment (\d+), in (?:clause|schedule|title)\b")
ADDED = re.compile(r"^Brought up, read the First and Second time, and added to the Bill", re.I)
ADDED_LATER = re.compile(r"^New (clause|schedule) (\d+) accordingly read a Second time,? and added to the Bill", re.I)
FORMAL = re.compile(
    r"^(?:Amendment \d+ (?:agreed to|negatived)|Amendments? (?:made|proposed)|Amendment, by leave|Clause, by leave|"
    r"Schedule, by leave|Motion, by leave|Question (?:proposed|put|accordingly|\(this day\)|again)|"
    r"(?:Clauses?|Schedules?|New clause|New schedule) \d+[\w ,]*?(?:ordered to stand part|agreed to|added to the Bill)|"
    r"Brought up|Ordered,|Sitting suspended|On resuming|Adjourned|The Committee divided|Bill, as amended|"
    r"Written evidence|Committee rose|In the Chair|Division No)", re.I)
WITHDRAWN = re.compile(r"^(Amendment|Clause|Schedule|Motion), by leave, withdrawn", re.I)
AGREED = re.compile(r"^Amendment (\d+) (agreed to|negatived)")
PUT_AMENDMENT = re.compile(r"^Question put,? That the (amendment be made|(?:clause|schedule) be read a Second time)", re.I)
PUT_AND = re.compile(r"^Question put and (agreed to|negatived)", re.I)
STOOD = re.compile(r"^(Clauses?|Schedules?) ([\d, toand]+?)(?:,? (?:as amended|accordingly))*,? (?:ordered to stand part|agreed to)", re.I)
CLOSES = re.compile(r"^(?:Amendment \d+ (?:agreed to|negatived)|(?:Amendment|Clause|Schedule|Motion), by leave|"
                    r"Question put|(?:Clauses?|Schedules?) \d)", re.I)
END = re.compile(r"^(?:Written evidence (?:reported|to be reported)|Committee rose|Adjourned till)", re.I)
REPORT = re.compile(r"^Question proposed, That the Chair do report", re.I)
NOT_SPEECH_TAGS = ("hs_Amendment", "hs_CL", "hs_8Clause", "hs_7SmCaps", "hs_3Main", "hs_6f", "hs_76", "hs_2")


def clean(value):
    value = re.sub(r"<span[^>]*column-number[^>]*>\s*</span>", "", value)
    value = html.unescape(re.sub(r"<[^>]+>", "", value)).replace("\r", "")
    return re.sub(r"[ \t\xa0]+", " ", value).strip()


def numbers(text, widest=60):
    """'25 to 27, 40 and 41' as a list of numbers in reading order.

    A range longer than `widest` names none of its members."""
    out = []
    for a, b in re.findall(r"(\d+)(?:\s*(?:to|-)\s*(\d+))?", text):
        if not b:
            out.append(int(a))
        elif 0 < int(b) - int(a) < widest:
            out += range(int(a), int(b) + 1)
    return out


LIST = r"\d+(?:(?:\s*,\s*|\s+and\s+|\s+to\s+|,\s+and\s+)\d+)*"
REFS = [
    ("nc", re.compile(r"\bnew clauses? (" + LIST + ")", re.I)),
    ("ns", re.compile(r"\bnew schedules? (" + LIST + ")", re.I)),
    ("am", re.compile(r"\bamendments? (" + LIST + ")", re.I)),
    ("clause", re.compile(r"(?<!new )\bclauses? (" + LIST + ")", re.I)),
    ("schedule", re.compile(r"(?<!new )\bschedules? (" + LIST + r")(?!\s+(?:to|of)\s+the)", re.I)),
]


def refs(text, widest=60):
    """Every amendment, new clause, clause and schedule of this Bill a text names."""
    out = []
    for kind, pattern in REFS:
        for hit in pattern.finditer(text):
            if kind in ("clause", "schedule") and re.match(r"\s*(?:to|of) (?:the [A-Z]|that Act)", text[hit.end():]):
                continue
            for n in numbers(hit.group(1), 60 if kind == "am" else widest):
                if (kind, n) not in out:
                    out.append((kind, n))
    return out


def listed(paragraphs):
    """What the Chair's grouping statement names: amendments, new clauses, stand parts."""
    out, stand_here, started = [], False, False
    for text in paragraphs:
        hit = LISTED.search(text)
        if hit:
            started = True
            text = text[hit.end():]
        elif not started:
            continue
        elif not re.match(r"(?:Government )?(?:new )?(?:amendments?|clauses?|schedules?) \d", text, re.I):
            continue
        if re.search(r"\bclause stand part", text):
            stand_here = True
        # Only the naming part counts, not the amendment's own words.
        head = re.split(r", in (?:clause|schedule|title)\b|\u2014|“|:", text.lstrip(" :"), maxsplit=1)[0]
        for ref in refs(head):
            if ref not in out:
                out.append(ref)
    return out, stand_here


class Group:
    def __init__(self, opener, sitting, index):
        self.opener, self.sitting, self.index = opener, sitting, index
        self.members, self.speeches, self.sittings = [opener], [], [sitting["no"]]
        self.closed = False

    def add(self, ref):
        if ref not in self.members:
            self.members.append(ref)


def speaker_of(item):
    """(name, role) as Hansard prints it; the role only when one is printed."""
    raw = item.get("AttributedTo") or ""
    name = re.sub(r"\s*\((?:Lab|Con|LD|SNP|Lab/Co-op|PC|Green|Reform|Ind|DUP)\)\s*$", "", raw).strip()
    hit = re.match(r"^(The [^(]+)\((.+)\)$", name)
    if hit:
        return hit.group(2).strip(), hit.group(1).strip()
    hit = re.match(r"^([^(]+)\(([^()]+)\)$", name)
    if hit:
        return hit.group(1).strip(), ""
    return name, ""


def parse(sittings):
    """(groups, decisions, stood, leftovers) of one committee stage."""
    groups, decisions, stood, left = [], {}, {}, []
    group, heading, pending, vote, speech = None, None, None, None, None

    def decide(ref, word):
        if ref:
            decisions.setdefault(ref, [])
            if word not in decisions[ref]:
                decisions[ref].append(word)

    for sitting in sittings:
        mode, ended, speech = "record", False, None
        for item in sitting["debate"]["Items"]:
            hrs = item.get("HRSTag") or ""
            if item["ItemType"] == "Division":
                word = "Negatived on division" if "negatived" in item["Value"] else "Agreed on division"
                if vote:
                    decide(vote, word)
                vote = None
                mode, speech = "record", None
                continue
            if item["ItemType"] != "Contribution" or hrs == "hs_ColumnNumber" or ended:
                continue
            by = item.get("AttributedTo")
            paragraphs = [clean(p) for p in re.split(r"(?:\r?\n){2,}", item["Value"])]
            paragraphs = [p for p in paragraphs if p]
            if not paragraphs:
                continue
            chair = by == "The Chair"
            if by:
                speech = None
                if not chair and group is not None and mode != "closed":
                    mode = "speech"
                elif not chair and group is None:
                    mode = "none"
            if chair:
                refs_listed, stand_here = listed(paragraphs)
                if group is not None and (refs_listed or stand_here):
                    for ref in refs_listed:
                        group.add(ref)
                    if stand_here and heading:
                        group.add(heading)
                    mode = "speech"
            for text in paragraphs:
                head = HEADING.match(text)
                if END.match(text):
                    if text.lower().startswith(("written", "committee rose")):
                        ended = True
                    mode, speech = "record", None
                    break
                if head:
                    kind = {"new clause": "nc", "new schedule": "ns"}.get(head.group(1).lower(), head.group(1).lower())
                    pending = (kind, int(head.group(2)))
                    if kind in ("clause", "schedule"):
                        heading = pending
                    mode, speech = "record", None
                    continue
                hit = MOVE.match(text)
                opener = ("am", int(hit.group(1))) if hit else None
                if not opener and SECOND.match(text) and pending and pending[0] in ("nc", "ns"):
                    opener = pending
                if not opener and STAND.match(text) and heading:
                    if text.lower().startswith("question put"):
                        mode, vote, speech = "record", None, None
                        if group is not None:
                            group.closed = True
                        continue
                    opener = heading
                if opener:
                    group = Group(opener, sitting, item["OrderInSection"])
                    groups.append(group)
                    mode, speech, vote = "speech", None, None
                    if STAND.match(text):
                        mode = "await"
                        continue
                if REPORT.match(text):
                    group, mode, speech = None, "none", None
                    continue
                if AGAIN.match(text):
                    if group is not None:
                        mode, group.closed = "await", False
                        if sitting["no"] not in group.sittings:
                            group.sittings.append(sitting["no"])
                    continue
                hit = MADE.match(text)
                if hit:
                    decide(("am", int(hit.group(1))), "Agreed")
                    mode, speech = "made", None
                    if group is not None:
                        group.closed = True
                    continue
                if mode == "made":
                    hit = AMENDMENT_LINE.match(text)
                    if hit:
                        decide(("am", int(hit.group(1))), "Agreed")
                        continue
                if ADDED.match(text):
                    decide(pending, "Added to the Bill")
                    mode, speech = "record", None
                    continue
                hit = ADDED_LATER.match(text)
                if hit:
                    decide(("nc" if hit.group(1).lower() == "clause" else "ns", int(hit.group(2))), "Added to the Bill")
                    mode, speech = "record", None
                    continue
                if FORMAL.match(text):
                    speech = None
                    if group is not None and CLOSES.match(text):
                        group.closed = True
                    hit = VOTED.match(text)
                    if hit:
                        vote = ("am", int(hit.group(1)))
                    hit = AGREED.match(text)
                    if hit:
                        decide(("am", int(hit.group(1))), "Agreed" if hit.group(2) == "agreed to" else "Negatived")
                    if WITHDRAWN.match(text) and group is not None:
                        decide(group.opener, "Withdrawn")
                    if PUT_AMENDMENT.match(text) and group is not None and not vote:
                        vote = group.opener
                    hit = PUT_AND.match(text)
                    if hit and group is not None and group.opener[0] in ("am", "nc", "ns") and hit.group(1) == "negatived":
                        decide(group.opener, "Negatived")
                    hit = STOOD.match(text)
                    if hit:
                        for n in numbers(hit.group(2)):
                            stood[(hit.group(1).lower().rstrip("s"), n)] = text
                    mode = "await" if text.lower().startswith(("sitting suspended", "on resuming", "ordered,")) else "record"
                    continue
                if chair or hrs.startswith(NOT_SPEECH_TAGS) or mode in ("made",):
                    continue
                if mode in ("record", "await"):
                    # Record text that follows a decision, not something said.
                    continue
                if mode == "none" or group is None or group.closed:
                    left.append({"sitting": sitting["no"], "reason": "said when no question was open", "chars": len(text),
                                 "item": item["ItemId"]})
                    continue
                if not by and speech is None:
                    if not group.speeches:
                        continue
                    speech = group.speeches[-1] if group.speeches[-1]["sitting"] == sitting["no"] else None
                    if speech is None:
                        continue
                if speech is None:
                    name, role = speaker_of(item)
                    speech = {"member_id": item.get("MemberId"), "name": name, "role": role,
                              "sitting": sitting["no"], "date": sitting["SittingDate"][:10], "item": item["ItemId"],
                              "order": item["OrderInSection"], "url": sitting["source_url"], "paragraphs": []}
                    group.speeches.append(speech)
                    if sitting["no"] not in group.sittings:
                        group.sittings.append(sitting["no"])
                speech["paragraphs"].append(text)
    return groups, decisions, stood, left
