"""Read one bill of source sp: its prints and amendment lists (PDF text) and its Official Report (HTML).

Nothing here judges meaning: every step is a fixed form of words or a place on
the page. The files read are untrusted data and are only ever parsed.
"""
import html as html_
import re

from parse_lords import key as label_key

NUM = r"\d+[A-Z]{0,3}"
LIST = rf"{NUM}(?:(?:\s*,\s*and\s+|\s*,\s*|\s+and\s+|\s+to\s+){NUM})*"
DECIDED = re.compile(
    rf"^Amendments? ({LIST})(?:,? moved\s*\u2014.*?\u2014\s*and)?(?:,)? ?"
    r"(agreed to|disagreed to|not moved|by agreement, withdrawn|withdrawn|not called)\.?$")
GROUPED = re.compile(
    rf"\bAmendments? ({NUM}),? (?:in the name of|from) [^.]*?,? (?:is|are) "
    rf"(?:grouped with amendments? ({LIST})|in a group on (?:its|their) own|the only amendments? in the group)", re.I)
QUESTION = re.compile(rf"\bthe question is, that amendments? ({LIST})\b", re.I)
DIVIDED = re.compile(r"result of the (?:division|vote)[^:]*is: For (\d+), Against (\d+), Abstentions (\d+)")
OUTCOME = {"agreed to": "Agreed", "disagreed to": "Disagreed", "not moved": "Not moved",
           "by agreement, withdrawn": "Withdrawn", "withdrawn": "Withdrawn", "not called": "Not called"}
CHAIR = re.compile(r"Convener|Presiding Officer")
PLACE = re.compile(r"^(?:Before|After|In|Leave out|As an amendment|At end|Divide|Move|Schedule|Long title|Transpose)\b", re.I)
LIST_FOOT = re.compile(r"^(?:Session \d|SP Bill \d|\d+$)")
LIST_HEAD = re.compile(r"^(?:(?:Before|After) )?(?:Sections?|Schedules?|Long Title)\b[ \dA-Za-z]{0,8}$", re.I)


def spread(text, labels):
    """'25 to 27 and 40A' as labels; a range takes what the list holds between its ends."""
    out = []
    for a, b in re.findall(rf"({NUM})(?:\s+to\s+({NUM}))?", text):
        got = [a] if not b else sorted({x for x in labels if label_key(a) <= label_key(x) <= label_key(b)}, key=label_key)
        out += [x for x in got if x not in out]
    return out


def named(text, labels):
    """Every amendment a text names, in reading order."""
    out = []
    for hit in re.finditer(rf"\bamendments? ({LIST})\b", text, re.I):
        out += [x for x in spread(hit.group(1), labels) if x not in out]
    return out


# ---- the Official Report ------------------------------------------------------

EVENT = re.compile(r'<p id="orscontributions_(\w+)">(.*?)</strong>|<p(?: class="or-(?:contribution-box|bill-section)"[^>]*)?\s*>(.*?)</p>', re.S)
# How a vote is printed, name by name: never a speech.
VOTE = re.compile(r"^(?:For|Against|Abstentions?|Did not vote)$|^[\w\u2019' -]+, [\w\u2019'. -]+ \([^()]+\) \([^()]+\)")


def plain(fragment):
    return re.sub(r"\s+", " ", html_.unescape(re.sub(r"<[^>]+>", "", fragment))).strip()


def speaker_of(printed):
    """(name, office, party) of a speaker as printed."""
    hit = re.match(r"^(The [^(]+)\((.+)\)$", printed)
    if hit:
        return hit.group(2).strip(), hit.group(1).strip(), ""
    name, *notes = re.split(r"\s*\(", printed)
    notes = [n.strip(" )") for n in notes]
    return name.strip(), "", notes[-1] if len(notes) > 1 else ""


def seat_of(printed):
    notes = re.findall(r"\(([^()]+)\)", printed)
    return notes[0] if len(notes) > 1 and not printed.startswith("The ") else ""


def events(page):
    """The report as a list of speaker lines and paragraphs."""
    out = []
    for m in EVENT.finditer(page):
        if m.group(1):
            who = re.search(r'<a name="(\d+)"', m.group(2))
            out.append({"speaker": plain(m.group(2)), "member_id": int(who.group(1)) if who else None, "id": m.group(1)})
        elif text := plain(m.group(3)):
            out.append({"text": text})
    # A record line is sometimes printed in pieces: "Amendment" / "16 disagreed to."
    joined = []
    for e in out:
        if "text" in e and joined and re.fullmatch(rf"Amendments?(?: {NUM})?|Amendments? {NUM} moved", joined[-1].get("text", "")):
            joined[-1] = {"text": joined[-1]["text"] + " " + e["text"]}
        else:
            joined.append(e)
    return joined


def read_report(pages, labels):
    """(groups, decisions, divisions, people) of one stage. pages: [(url, date, html)]."""
    groups, decisions, divisions, people, n = [], {}, {}, {}, 0
    for url, date, page in pages:
        group, speech, chair, vote = None, None, True, None
        for e in events(page):
            if "speaker" in e:
                n += 1
                name, office, party = speaker_of(e["speaker"])
                chair = bool(CHAIR.search(e["speaker"]))
                if not chair and e["member_id"]:
                    old = people.setdefault(e["member_id"], {"name": name, "office": "", "party": "", "seat": ""})
                    old["office"], old["party"] = old["office"] or office, old["party"] or party
                    old["seat"] = old["seat"] or seat_of(e["speaker"])
                speech = None
                if not chair and group is not None:
                    speech = {"member_id": e["member_id"], "name": name, "role": office, "date": date, "url": url,
                              "item": f"{date}-{n}", "paragraphs": []}
                    group["speeches"].append(speech)
                continue
            text = e["text"]
            hit = DIVIDED.search(text)
            if hit:
                vote, speech = {"for": int(hit.group(1)), "against": int(hit.group(2)), "abstentions": int(hit.group(3))}, None
            hit = DECIDED.match(text)
            if hit:
                word = OUTCOME[hit.group(2)]
                for label in spread(hit.group(1), labels):
                    if word not in decisions.setdefault(label, []):
                        decisions[label].append(word)
                    if vote and word in ("Agreed", "Disagreed"):
                        divisions[label] = vote
                    if group and label == group["opener"]:
                        group = None
                vote, speech = None, None
                continue
            if re.match(rf"^Amendments? {LIST} moved\b|^Sections? .*agreed to\.$|^Meeting (?:suspended|closed)", text):
                speech = None
                continue
            if chair:
                hit = GROUPED.search(text)
                if hit:
                    members = [hit.group(1)] + [x for x in spread(hit.group(2) or "", labels) if x != hit.group(1)]
                    group = {"opener": hit.group(1), "members": members, "speeches": [], "date": date}
                    groups.append(group)
                elif QUESTION.search(text):
                    group = None
                continue
            if speech is not None and not VOTE.match(text) and not re.match(r"^Members: |^Back to |^\d\d:\d\d(?: |$)", text):
                speech["paragraphs"].append(text)
    for g in groups:
        g["speeches"] = [s for s in g["speeches"] if s["paragraphs"]]
    return groups, decisions, divisions, people


# ---- the lists of amendments ----------------------------------------------------

def read_list(pages):
    """{label: {"sponsor", "text"}} of one printed list. pages: the text of each page."""
    lines = [x for page in pages for x in (re.sub(r"\s+", " ", y).strip() for y in page.split("\n")) if x]
    # An amendment to an amendment prints its label on the same line as its words.
    lines = [x for y in lines for x in re.sub(rf"^(\*?{NUM}) (?=As an amendment to)", r"\1\n", y).split("\n")]
    starts = []
    for i, line in enumerate(lines[:-1]):
        hit = re.fullmatch(rf"\*?\s*({NUM})\s*\*?", line)
        after = [x for x in lines[i + 1:i + 3] if x != "*"]
        if not hit or not after or not PLACE.match(after[0]):
            continue
        j = i - 1
        while j > 0 and lines[j] == "*":
            j -= 1
        k = j
        floor = max(starts[-1][1] + 1 if starts else 0, j - 4)      # not into the amendment before
        while k > floor and not lines[k].startswith("Supported by:"):
            k -= 1
        if k >= floor and lines[k].startswith("Supported by:"):
            j = k - 1
        # A bare number inside an amendment's own words has no name above it.
        if re.fullmatch(r"[A-Z][\w’'-]+(?: (?:[A-Z][\w’'-]+|[a-z]{2,3}))* [A-Z][\w’'-]+", lines[j]) and not LIST_HEAD.match(lines[j]):
            starts.append((j, i, hit.group(1), lines[j]))
    out = {}
    for n, (_, i, label, sponsor) in enumerate(starts):
        end = starts[n + 1][0] if n + 1 < len(starts) else len(lines)
        body = [x for x in lines[i + 1:end] if not LIST_FOOT.match(x) and x != "*"]
        while len(body) > 1 and not body[-1].endswith(">") and (LIST_HEAD.match(body[-1]) or any(x.endswith(">") for x in body[:-1])):
            body.pop()
        out[label] = {"sponsor": sponsor, "text": "\n".join(body)}
    return out


# ---- the prints -----------------------------------------------------------------

def page_rows(spans):
    """(the rows of one page, top to bottom, each with its printed line number; how many margin numbers disagree).

    spans: (x, baseline y, size, font, text). The margin prints every fifth line number.
    """
    margin = [(y, int(t)) for x, y, _, _, t in spans if x < 60 and t.strip().isdigit()]
    rows = []
    for x, y, _, font, text in sorted((s for s in spans if s[0] >= 60 and s[4].strip()), key=lambda s: (s[1], s[0])):
        if rows and abs(rows[-1]["y"] - y) <= 2.5:
            rows[-1]["parts"].append((x, text))
        else:
            rows.append({"y": y, "bold": "Bold" in font, "parts": [(x, text)]})
    for r in rows:
        parts = sorted(r.pop("parts"))
        r["x"] = parts[0][0]
        # A number and its text are two pieces; small capitals are pieces of one word and keep their own spaces.
        r["text"] = re.sub(r"\s+", " ", "".join(t + " " if re.fullmatch(rf"\s*[“\"]?\(?{NUM.replace('A-Z', 'A-Za-z')}\)?|\s*\([a-z]+\)", t) else t
                                                 for _, t in parts)).strip()
    anchors = [(min(range(len(rows)), key=lambda i: abs(rows[i]["y"] - y)), n) for y, n in margin] if rows else []
    for i, r in enumerate(rows):
        near = min(anchors, key=lambda a: abs(a[0] - i), default=None)
        r["line"] = near[1] + i - near[0] if near else None
    return rows, sum(rows[i]["line"] != n for i, n in anchors)


class Print:
    """A print cut into provisions: a subsection, or a heading with what stands under it."""

    def __init__(self, pages, first_mark):
        self.units, self.where, self.bad_lines = [], {}, 0
        seen, sec, ins, started, number = {}, "start", "", False, 0
        for spans in pages:
            rows, bad = page_rows([s for s in spans if 75 < s[1] < 765])
            if not started:
                if not any(r["text"].startswith(first_mark) for r in rows):
                    continue
                started = True
            elif not any(s[1] < 70 for s in spans):
                break
            number += 1
            self.bad_lines += bad
            for r in rows:
                text = rest = r["text"]
                if re.match(r"^(?:Session \d|SP Bill \d)", text):
                    continue
                key = None
                if re.match(r"^SCHEDULE\b", text):
                    sec, ins, key = "schedule", "", ("schedule", "", "")
                hit = re.match(rf"^[“\"]?({NUM})\s(?=\S)", text)
                if hit and not key and (r["bold"] or r["x"] < 125) and r["x"] < 135:
                    if r["bold"] and r["x"] < 100 and sec != "schedule":
                        sec, ins = hit.group(1), ""
                    else:
                        ins = hit.group(1)
                    key, rest = (sec, ins, ""), text[hit.end():]
                sub = re.match(rf"^[“\"]?\(({NUM})\)\s", rest)
                if sub and (r["x"] < 150 or key):
                    if r["x"] < 110 and sec != "schedule":
                        ins = ""
                    key = (sec, ins, sub.group(1))
                if key or not self.units:
                    key = key or (sec, ins, "")
                    seen[key] = seen.get(key, 0) + 1
                    if seen[key] > 1:
                        key = (*key, seen[key])
                    self.units.append({"key": key, "sec": key[0], "rows": []})
                self.units[-1]["rows"].append(text)
                if r["line"] is not None:
                    self.where.setdefault((number, r["line"]), len(self.units) - 1)
        for u in self.units:
            u["text"] = "\n".join(u["rows"])
        self.index = {u["key"]: i for i, u in enumerate(self.units)}


def compare(text):
    """Words for comparison: the provision's own number left out, cross-references masked."""
    lines = text.split("\n")
    lines[0] = re.sub(rf"^[“\"]?(?:{NUM}\s)?\s*(?:\({NUM}\)\s)?", "", lines[0])
    text = re.sub(rf"\b(subsections?|sections?|(?:sub-)?paragraphs?) (?:{NUM})?(?:\(\w+\))*", r"\1 ref", "\n".join(lines))
    return re.findall(r"\w+", text.lower())
