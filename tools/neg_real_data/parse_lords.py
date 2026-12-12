"""Read Lords debates (Hansard JSON) into debate groups, speeches and decisions.

Lords Hansard prints a heading for each amendment moved, "Moved by" and the
mover, the amendment's words, the speeches, and a formal line with the outcome.
It does not print which amendments were debated together, so an amendment joins a
group when one of its sponsors, or a minister, names it there. Nothing here
judges meaning: every step is a fixed form of words.
"""
import re

from parse_debate import Group, clean

NUM = r"\d+[A-Z]{0,4}"
LIST = rf"{NUM}(?:(?:\s*,\s*and\s+|\s*,\s*|\s+and\s+|\s+to\s+){NUM})*"
HEAD = re.compile(rf"^Amendments? ({LIST})(?P<sub> \(to Amendment)?")
CLAUSE = re.compile(r"^(Clause|Schedule) (\d+)\b")
STAND = re.compile(r"^Debate on whether (Clause|Schedule) (\d+) should stand part")
RESUMED = re.compile(rf"^Debate on Amendment ({NUM}) resumed")
ADJOURNED = re.compile(r"^Debate on Amendment .* adjourned")
DECIDED = re.compile(rf"^Amendments? ({LIST})(?: \(to Amendment {NUM}\))?(?:, as amended,)? (agreed|disagreed|withdrawn|not moved)\b")
STOOD = re.compile(r"^(Clauses?|Schedules?) ([\d, toand]+?)(?:, as amended,)? agreed")
WORD = {"agreed": "Agreed", "disagreed": "Disagreed", "withdrawn": "Withdrawn", "not moved": "Not moved"}
NAMED = re.compile(rf"\bamendments? ({LIST})\b", re.I)
PARTY = re.compile(r"\s*\((?:Lab|Con|LD|CB|GP|PC|UUP|DUP|Non-Afl|Lab Co-op|Ind Lab|Bishops|Ind|SDLP|[A-Z][\w-]{0,3}(?: [A-Z][\w-]+)?)\)\s*$")
PEER = re.compile(r"^(?:The )?(?:Lord|Lady|Baroness|Viscount|Earl|Duke|Marquess|Countess|Archbishop|Bishop)\b(?! in Waiting)")
CHAIR = re.compile(r"Deputy Speaker|Deputy Chair|Lord Speaker|Chairman of Committees")
MINISTER = re.compile(r"Secretary of State|Minister|Whip|in Waiting|Leader of the House|Lord Privy Seal|Advocate-General")
RECORD_TAGS = ("hs_Procedure", "hs_Question", "hs_DebateType")


def key(label):
    """The order of the marshalled list, where 147A stands after 147 and 111ZA before 111A."""
    hit = re.match(r"^(\d+)([A-Z]*)$", label)
    letters = hit.group(2)
    # A run of Zs puts a number before the plain letters: 111ZA, 111A, 111B.
    return int(hit.group(1)), [(0 if c == "Z" else ord(c)) for c in letters]


def ref(label):
    return "am", int(label) if label.isdigit() else label


def spread(text, labels, widest=None):
    """'25 to 27 and 40A' as references in reading order; a range takes what the list holds between its ends."""
    out = []
    for a, b in re.findall(rf"({NUM})(?:\s+to\s+({NUM}))?", text):
        if not b:
            out.append(a)
            continue
        inside = sorted((x for x in labels if key(a) <= key(x) <= key(b)), key=key)
        if not widest or len(inside) <= widest:
            out += inside
    return [ref(x) for x in out]


def named(text, labels, widest=None):
    """Every amendment a text names."""
    out = []
    for hit in NAMED.finditer(text):
        for r in spread(hit.group(1), labels, widest):
            if r not in out:
                out.append(r)
    return out


def speaker_of(item):
    """(name, office) as Hansard prints it."""
    raw = PARTY.sub("", (item.get("AttributedTo") or "").strip())
    hit = re.match(r"^(.+?) \((.+)\)$", raw)
    if hit and PEER.match(hit.group(2)):
        return hit.group(2).strip(), hit.group(1).strip()
    if hit and PEER.match(hit.group(1)):
        return hit.group(1).strip(), hit.group(2).strip()
    return raw, ""


def division(value):
    """A division's record: '1|17:28|304|160|Division on Amendment 49|Amendment 49 agreed.||0|0'."""
    part = value.split("|")
    if len(part) < 6 or not (part[2].isdigit() and part[3].isdigit()):
        return None
    hit = DECIDED.match(part[5].strip())
    return (hit.group(1), WORD[hit.group(2)], {"contents": int(part[2]), "not_contents": int(part[3])}) if hit else None


def parse(sittings, labels):
    """(groups, decisions, stood, leftovers, divisions) of one stage, before mentions are linked."""
    groups, decisions, stood, left, divisions = [], {}, {}, [], {}
    group, pending, speech = None, None, None

    def decide(refs, word):
        nonlocal pending
        for r in refs:
            if word not in decisions.setdefault(r, []):
                decisions[r].append(word)
        if group is not None and group.opener in refs:
            group.closed = True
        if pending and pending[0] in refs:
            pending = None

    for sitting in sittings:
        speech, sub = None, False
        for item in sitting["debate"]["Items"]:
            hrs, by = item.get("HRSTag") or "", item.get("AttributedTo")
            if item["ItemType"] == "Division":
                got = division(item["Value"])
                if got:
                    divisions[ref(got[0])] = got[2]
                    decide([ref(got[0])], got[1])
                speech = None
                continue
            if item["ItemType"] != "Contribution" or hrs == "hs_ColumnNumber":
                continue
            text = clean(item["Value"])
            if hrs == "hs_AmendmentHeading":
                hit = HEAD.match(text)
                # An amendment to an amendment is part of the debate already open.
                sub = bool(hit and hit.group("sub"))
                if hit and not sub:
                    pending = spread(hit.group(1), labels)
                speech = None
                continue
            if hrs in RECORD_TAGS or hrs in ("hs_ClauseHeading", "hs_TabledBy", "Amendment"):
                speech = None
                hit = STAND.match(text)
                if hit:
                    pending = [(hit.group(1).lower(), int(hit.group(2)))]
                hit = RESUMED.match(text)
                if hit:
                    same = [g for g in groups if g.opener == ref(hit.group(1))]
                    if same:
                        group = same[-1]
                        group.closed, pending = False, None
                        if sitting["no"] not in group.sittings:
                            group.sittings.append(sitting["no"])
                hit = DECIDED.match(text) if hrs == "hs_Procedure" else None
                if hit:
                    decide(spread(hit.group(1), labels), WORD[hit.group(2)])
                hit = STOOD.match(text) if hrs == "hs_Procedure" else None
                if hit:
                    for a, b in re.findall(r"(\d+)(?:\s+to\s+(\d+))?", hit.group(2)):
                        for n in range(int(a), int(b or a) + 1):
                            stood[(hit.group(1).lower().rstrip("s"), n)] = text
                    if group is not None and group.opener[0] in ("clause", "schedule"):
                        group.closed = True
                if text.startswith("House resumed"):
                    pending = None
                    if group is not None:
                        group.closed = True
                continue
            paragraphs = [p for p in (clean(p) for p in re.split(r"(?:\r?\n){2,}", item["Value"])) if p]
            if not paragraphs:
                continue
            if by:
                speech = None
                name, office = speaker_of(item)
                if CHAIR.search(by):
                    continue
                if pending:
                    group = Group(pending[0], sitting, item["OrderInSection"])
                    group.members = list(pending)
                    groups.append(group)
                    pending = None
                if group is None or group.closed:
                    left.append({"sitting": sitting["no"], "reason": "said when no question was open",
                                 "chars": sum(map(len, paragraphs)), "item": item["ItemId"]})
                    continue
                speech = {"member_id": item.get("MemberId"), "name": name, "role": office, "sitting": sitting["no"],
                          "date": sitting["SittingDate"][:10], "item": item["ItemId"], "order": item["OrderInSection"],
                          "url": sitting["source_url"], "paragraphs": []}
                group.speeches.append(speech)
                if sitting["no"] not in group.sittings:
                    group.sittings.append(sitting["no"])
            if speech is not None:
                speech["paragraphs"] += paragraphs
    return groups, decisions, stood, left, divisions


def link_mentions(groups, sponsors, ministers, labels, enough=1000):
    """The groups with a real debate, each with the amendments debated in it added.

    An amendment goes to one group: its own when that has a real debate, else the
    group where a sponsor of it, or a minister, names it and most is said of it.
    """
    own = {}
    groups = [g for g in groups if sum(len(p) for s in g.speeches for p in s["paragraphs"]) >= enough]
    for g in groups:
        for r in g.members:
            own.setdefault(r, g)
    weight = {}
    for g in groups:
        for s in g.speeches:
            for p in s["paragraphs"]:
                for r in named(p, labels):
                    if r in sponsors and r not in own:
                        w = weight.setdefault(r, {}).setdefault(id(g), [0, False, g])
                        w[0] += len(p)
                        w[1] |= s["member_id"] in sponsors[r] or s["member_id"] in ministers
    for r, places in weight.items():
        best = max((w for w in places.values() if w[1]), key=lambda w: w[0], default=None)
        if best:
            best[2].add(r)
    return groups
