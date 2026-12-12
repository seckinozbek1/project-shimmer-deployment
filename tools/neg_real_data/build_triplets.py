"""Build negotiation triplets from one bill: earlier text, what was said, later text.

Every text field is source text or Python's own extraction of it. The label is
computed from the recorded decision and the difference between the two prints;
where the records disagree, or the effect may lie in a later stage, the row is
marked uncertain with the reason.
"""
import argparse
import collections
import datetime
import difflib
import json
import pathlib
import re
import statistics

import check_provenance
import parse_debate
import parse_print
from fetch_sources import Cache, clean_html, load_all
from pseudonyms import Names, load_recogniser

HERE = pathlib.Path(__file__).parent
LICENSE = check_provenance.license_of("uk_parliament")
MIN_MENTION_CHARS = 300
EVIDENCE = re.compile(r"(?m)^Examination of Witness(?:es)?$")


# ---- amendments -------------------------------------------------------------

def ref_of(label):
    """The reference for a printed label; a lettered Lords number such as 147A stays text."""
    hit = re.match(r"^(NC|NS)?(\d+)([A-Z]*)$", label)
    if not hit:
        return None
    number = hit.group(2) + hit.group(3)
    return {"NC": "nc", "NS": "ns", None: "am"}[hit.group(1)], number if hit.group(3) else int(number)


def label_of(ref):
    return {"nc": "NC", "ns": "NS", "am": "", "clause": "Clause ", "schedule": "Schedule "}[ref[0]] + str(ref[1])


class Amendment:
    def __init__(self, raw):
        self.raw, self.label = raw, raw["marshalledListText"]
        self.ref = ref_of(self.label)
        detail = raw["detail"]
        # The API's own list view carries the page and line; the full record carries every line.
        rows = [(clean_html(r.get("hangingIndentation") or "") + " " + clean_html(r["text"])).strip()
                for r in detail.get("amendmentLines") or []]
        head = clean_html((raw.get("summaryText") or [""])[0])
        self.where = head.split("\n")[0]
        self.text = "\n".join(([] if rows and rows[0][:20] == head[:20] else [head]) + rows).strip()
        self.note = clean_html(detail.get("explanatoryText") or "")
        self.new = raw["amendmentType"] == "AddClauseOrSchedule" or bool(
            re.match(r"(?:After|Before) (?:Clause|Schedule) \d+, insert the following (?:new )?(?:Clause|Schedule)\b", head, re.I))
        # The Lords number every amendment alike, so a new schedule is known by its words.
        self.new_kind = "ns" if (self.ref or "")[:1] == ("ns",) or "new Schedule" in head else "nc"
        self.replaces = bool(re.match(r"Leave out (?:Clause|Schedule) \d+\b", head))
        page = re.search(r"\bpage (\d+)", head)
        line = re.search(r"\blines? (\d+)", head)
        self.page = raw.get("pageNumber") or (int(page.group(1)) if page else None)
        self.line = raw.get("lineNumber") or (int(line.group(1)) if line else None)
        hit = re.search(r"\b(Clause|Schedule) (\d+)\b", head)
        self.target = (hit.group(1).lower(), int(hit.group(2))) if hit and not self.new else None
        self.el = None

    @property
    def title(self):
        """The heading of a new clause or schedule."""
        for row in self.text.split("\n")[1:]:
            row = row.strip(" “”\"")
            if row and not (self.new_kind == "ns" and row.lower().startswith("schedule")):
                return row
        return ""

    def inserted(self):
        """The words the amendment puts in, or [] when it only takes words out."""
        if self.new:
            return parse_print.words("\n".join(self.text.split("\n")[1:]))
        hit = re.search(r"\b(?:insert|substitute)\b", self.text)
        # A new clause is named by its heading until the print gives it a number.
        return parse_print.words(re.sub(r"(?i)\b(sections?|schedule) \([A-Z][^()]*\)", r"\1",
                                        self.text[hit.end():])) if hit else []

    def taken_out(self):
        """The quoted words the amendment leaves out, when it quotes them."""
        hit = re.search(r"\bleave out “(.+?)”(?: and insert|$|\n)", self.text)
        return parse_print.words(hit.group(1)) if hit else []


def find_phrase(phrase, words):
    n = len(phrase)
    return sum(words[i:i + n] == phrase for i in range(len(words) - n + 1)) if n else 0


def coverage(phrase, words):
    """Share of the phrase's word runs (five words) found in the text."""
    n = min(5, len(phrase))
    if not n:
        return 0.0
    grams = {tuple(words[i:i + n]) for i in range(len(words) - n + 1)}
    runs = [tuple(phrase[i:i + n]) for i in range(len(phrase) - n + 1)]
    return sum(r in grams for r in runs) / len(runs)


def carried(amendment, before, after):
    """Did this amendment's words arrive between the two texts? (yes, how)"""
    phrase = amendment.inserted()
    if not phrase:
        gone = amendment.taken_out()
        if gone:
            return find_phrase(gone, after) < find_phrase(gone, before), "the words left out are found less often"
        cut = [b - a for op, a, b, _, _ in difflib.SequenceMatcher(None, before, after, autojunk=False).get_opcodes()
               if op in ("delete", "replace")]
        return max(cut, default=0) >= 3, "a run of words was taken out"
    if len(phrase) < 8:
        return find_phrase(phrase, after) > find_phrase(phrase, before), "inserted words found more often"
    now, then = coverage(phrase, after), coverage(phrase, before)
    return now >= 0.5 and now > then, f"{now:.0%} of the inserted word runs found, {then:.0%} before"


# ---- decisions --------------------------------------------------------------

API_WORD = {"Agreed": "made", "Withdrawn": "not made", "Negatived": "not made", "NegativedOnDivision": "not made",
            "NotCalled": "not made", "NotMoved": "not made", "NotSelected": "not made", "Disagreed": "not made",
            "WithdrawnBeforeDebate": "not made", "AgreedOnDivision": "made", "DisagreedOnDivision": "not made"}


def decision(amendment, hansard):
    api = API_WORD.get(amendment.raw["decision"])
    said = hansard.get(amendment.ref) or []
    spoken = {"made" if w.startswith(("Agreed", "Added")) else "not made" for w in said}
    if len(spoken) > 1 or (api and spoken and spoken != {api}):
        outcome = "records disagree"
    else:
        outcome = api or (next(iter(spoken)) if spoken else None) or "not recorded"
    return {"amendment": amendment.label, "bills_api": amendment.raw["decision"],
            "hansard": "; ".join(said) or None, "outcome": outcome}


# ---- units of text ----------------------------------------------------------

class Texts:
    """The three prints, and a unit's text in each.

    `settled(el, amendments)` stands in for a missing third print: it returns why a
    refused change may still show later, or "" when the record rules that out.
    """

    def __init__(self, before, after, report, settled=None):
        self.before, self.after, self.report, self.settled = before, after, report, settled

    @staticmethod
    def plain(el):
        """Words for comparison: cross-references masked, the unit's own number left out."""
        if el is None:
            return None
        if isinstance(el, list):
            return Texts.plain(el[0]) + [w for e in el[1:] for w in parse_print.words(parse_print.render(e, masked=True))]
        lines = parse_print.render(el, masked=True).split("\n")
        lines[0] = re.sub(r"^(?:Schedule )?\w+\s+", "", lines[0], count=1)
        return parse_print.words("\n".join(lines))

    def later(self, el, print_):
        return parse_print.match(el, self.before, print_)

    def widen(self, el):
        """The unit, or the nearest one around it, that both prints hold."""
        while el is not None:
            if self.before.is_unit(el):
                other, how = self.later(el, self.after)
                if other is not None:
                    return el, other, how
            el = el.getparent()
        return None, None, "none"

    def fresh_parts(self, el):
        """(what is new in a later-print element, whether something old was met).

        A new heading can wrap provisions the earlier print already held. Those
        are not new, so reading stops at the first of them.
        """
        if el.get("GUID") in self.before.by_guid:
            return [], True
        if not any(self.after.is_unit(d) and d.get("GUID") in self.before.by_guid for d in el.iter()
                   if isinstance(d.tag, str)):
            return [el], False
        heads, got, met = [], [], False
        for child in el:
            if not isinstance(child.tag, str):
                continue
            if parse_print.tag(child) in ("num", "heading"):
                heads.append(child)
                continue
            new, met = self.fresh_parts(child)
            got += new
            if met:
                break
        return (heads + got if got else []), True

    def inserted_after(self, other, made):
        """The new provisions printed straight after a unit that these amendments put there."""
        cur = other
        while cur is not None and not self.is_top(cur):
            following = [e for e in cur.itersiblings() if isinstance(e.tag, str)]
            fresh = []
            for e in following:
                new, met = self.fresh_parts(e)
                fresh += new
                if met:
                    break
            if fresh:
                bag = [w for a in made for w in a.inserted()]
                kept = []
                for e in reversed(fresh):       # a heading or its number goes with what stands under it
                    if parse_print.tag(e) in ("num", "heading"):
                        if kept:
                            kept.insert(0, e)
                    elif coverage(parse_print.words(parse_print.render(e)), bag) >= 0.5:
                        kept.insert(0, e)
                return kept
            if following:
                break
            cur = cur.getparent()
        return []

    @staticmethod
    def is_top(el):
        eid = el.get("eId") or ""
        return bool(parse_print.TOP_SECTION.match(eid) or parse_print.TOP_SCHEDULE.match(eid))

    def next_unit(self, el):
        """The unit that follows in the earlier print, inside the same clause or schedule."""
        cur = el
        while cur is not None and not self.is_top(cur):
            for e in cur.itersiblings():
                if isinstance(e.tag, str):
                    for d in e.iter():
                        if isinstance(d.tag, str) and self.before.is_unit(d):
                            return d
            cur = cur.getparent()
        return None

    def new_unit(self, print_, title, kind):
        pool = (print_.clauses if kind == "nc" else print_.schedules).values()
        want = parse_print.plain_heading(title)
        hits = [e for e in pool if want and parse_print.plain_heading(print_.heading(e)) == want
                and e.get("GUID") not in self.before.by_guid]
        return hits[0] if len(hits) == 1 else None


def locate(amendment, before):
    if amendment.new or not amendment.target:
        return
    top = before.target(*amendment.target)
    el = before.at(amendment.page, amendment.line) if amendment.page and amendment.line else None
    if el is not None and before.top_of(el) is top:
        amendment.el = before.unit_of(el)
    else:
        amendment.el = top


def full_words(el):
    if isinstance(el, list):
        return [w for e in el for w in full_words(e)]
    return parse_print.words(parse_print.render(el))


def not_carried(made, el, other):
    """The agreed amendments whose words did not arrive in this unit."""
    before, after = full_words(el), full_words(other)
    return [a.label for a in made if not carried(a, before, after)[0]]


# ---- labels -----------------------------------------------------------------

def label_row(amendments, decisions, texts, el, other, elsewhere):
    """(label, why, label on the committee record alone, the unit used)."""
    outcome = {d["amendment"]: d["outcome"] for d in decisions}
    if any(o == "records disagree" for o in outcome.values()):
        return "uncertain", "the Bills API and Hansard record different decisions", "uncertain"
    made = [a for a in amendments if outcome[a.label] == "made"]
    lost = [a for a in amendments if outcome[a.label] == "not made"]
    if amendments and amendments[0].new:
        a = amendments[0]
        later = texts.new_unit(texts.after, a.title, a.new_kind)
        report = texts.new_unit(texts.report, a.title, a.new_kind) if texts.report else None
        if made:
            if later is None:
                return "uncertain", "recorded as added to the Bill, but not found in the later print", "uncertain"
            ok, how = carried(a, [], parse_print.words(parse_print.render(later)))
            return ("edit", f"added to the Bill, and in the later print ({how})", "edit") if ok else \
                ("uncertain", f"added to the Bill, but its words do not match the later print ({how})", "uncertain")
        if not lost:
            return "uncertain", "no decision is recorded for it", "uncertain"
        if later is not None:
            return "uncertain", "recorded as not added, but the later print has a clause with its heading", "uncertain"
        if report is not None:
            ok, how = carried(a, [], parse_print.words(parse_print.render(report)))
            if ok:
                return "deferred", f"not added in committee, but in the report-stage print ({how})", "no-change"
            return "uncertain", "the report-stage print has a clause with its heading but other words", "no-change"
        if texts.report is None and texts.settled:
            open_ = texts.settled(None, [a])
            return ("uncertain", "not added, but " + open_, "no-change") if open_ else \
                ("no-change", "not added, and no such clause at any later point of the record", "no-change")
        return "no-change", "not added in committee, and no such clause in the committee or report-stage print", "no-change"

    before, after = texts.plain(el), texts.plain(other)
    changed = before != after
    if other is None and made:
        gone = [a for a in made if a.replaces]
        if gone and not (len(gone[0].inserted()) >= 8):
            return "edit", "agreed, and the clause or schedule is not in the later print", "edit"
        return "uncertain", "agreed, but its place was not found in the later print", "uncertain"
    if other is None:
        return "uncertain", "its place was not found in the later print", "uncertain"
    if made:
        missing = not_carried(made, el, other)
        if not changed:
            return "uncertain", "an amendment is recorded as agreed but the text did not change", "uncertain"
        if missing:
            return "uncertain", f"agreed, but the words of {', '.join(missing)} were not found in the later print", "uncertain"
        return "edit", "agreed, and the amendment's words are in the later print", "edit"
    if amendments and not lost:
        return "uncertain", "no decision is recorded for the amendment", "uncertain"
    what = "not agreed" if amendments else "stood part, no amendment was the subject of this debate"
    if changed:
        by = ", ".join(elsewhere) or "none located"
        return "uncertain", f"{what}, but the text changed (agreed amendments debated elsewhere: {by})", "uncertain"
    if texts.report is None:
        open_ = texts.settled(el, lost) if texts.settled else "no report-stage print to check"
        return ("uncertain", f"{what}, text unchanged; {open_}", "no-change") if open_ else \
            ("no-change", f"{what}, the text is the same in both prints, and no later point of the record could change it", "no-change")
    last = texts.later(el, texts.report)[0]
    final = texts.plain(last)
    if final is None:
        return "uncertain", f"{what}, text unchanged in committee; the unit is not in the report-stage print", "no-change"
    if final != before:
        for a in lost:
            if len(a.inserted()) >= 8 and carried(a, full_words(el), full_words(last))[0]:
                return "deferred", f"not agreed in committee; the words of {a.label} are in the report-stage print", "no-change"
        return "uncertain", f"{what}, text unchanged in committee, but changed at report stage", "no-change"
    return "no-change", f"{what}, and the text is the same in the committee and report-stage prints", "no-change"


# ---- speeches ---------------------------------------------------------------

def select(group, wanted, refs=parse_debate.refs):
    """The paragraphs of a group's speeches about one target, by what they name."""
    out, following = [], False
    for speech in group.speeches:
        following, keep = False, []
        for text in speech["paragraphs"]:
            named = [r for r in refs(text, widest=3) if r in group.members]
            if any(r in wanted for r in named):
                following = True
            elif named:
                following = False
            if following:
                keep.append(text)
        if keep:
            out.append(dict(speech, paragraphs=keep))
    return out


SENTENCE = re.compile(r"(?<!\bhon\.)(?<!\bMr\.)(?<!\bMs\.)(?<!\bDr\.)(?<!\bNo\.)(?<!\bv\.)(?<=[.!?”])\s+(?=[A-Z“])")
# A Member announcing what becomes of the proposal. A minister asking for it to be withdrawn is argument, and stays.
SPOKEN = re.compile(
    r"\bleave to withdraw\b|\btest the opinion of (?:the|your) \w+|\b(?:I|we)\b[^.?!]*\bdivide the (?:House|Committee)\b|\b(?:I|we)\b[^.?!]*\b(?:"
    r"withdraw(?:ing)? (?:it|them|the|this|these|our|my)\b|"
    r"not (?:going to |intend to |to )?(?:be )?(?:press|push|mov)(?:ing|e)?\b|"
    r"(?:press|push)(?:ing)? (?:it|them|the|this|these|our|any)\b[^.?!]*\b(?:vote|division)\b|"
    r"seek a division\b|(?:will|shall|encourage)\b[^.?!]*\bvot(?:e|ing) (?:for|against|in favour)\b)", re.I)
ASKING = re.compile(r"\b(?:ask|urge|invite|grateful if|hope)\b(?! for your)(?! leave)", re.I)
# Wide on purpose: a phrase that may tell the outcome.
HEARD = re.compile(
    r"\btest the opinion\b|\bdivide the (?:House|Committee)\b|\bwithdraw(?:n|s|ing)?\b|\bnot (?:to )?(?:press|push)\b|\bpress(?:ed|ing)? (?:it|them|the|this|our)\b|\bdivision\b|"
    r"\b(?:to|a|the) vote\b|\bvot(?:e|ing) (?:for|against|in favour)\b|\b(?:reject|resist|oppose|accept|support) "
    r"(?:it|the|this|these|his|her|their|any)(?: \w+)? (?:amendments?|new clauses?)\b|"
    r"\bcommend (?:it|them|the|this|these)\b|\bprobing (?:amendments?|new clauses?)\b", re.I)
GOVERNING = set()


def cut_outcome(text):
    """(the text without the sentences that announce the outcome, those sentences)."""
    kept, cut = [], []
    for sentence in SENTENCE.split(text):
        hit = SPOKEN.search(sentence)
        # Asking counts only where it stands before the withdrawal: "I ask him to withdraw the amendment".
        told = "leave to withdraw" in sentence.lower() or (hit and not ASKING.search(hit.group(0)))
        (cut if told else kept).append(sentence)
    return (" ".join(kept), cut) if cut else (text, [])


# ---- names ------------------------------------------------------------------

def learn_names(got, committee, names, use_recogniser=True, speaker_of=parse_debate.speaker_of):
    """Register every name the records give, then those the recogniser finds."""
    for s in got["sittings"]:
        for item in s["debate"]["Items"]:
            tag = item.get("HRSTag") or ""
            value = parse_debate.clean(item["Value"])
            if tag == "hs_CLMember":
                hit = re.match(r"^†?\s*([^,(]+),\s*([^(]+?)\s*\(([^)]+)\)", value)
                if hit:
                    names.person(f"{hit.group(2)} {hit.group(1)}", "committee list")
                    if not re.search(r"Minister|Secretary|Lord Commissioner|Treasur|Whip", hit.group(3)):
                        names.seat(hit.group(3))
            elif tag == "hs_CLChairman":
                for part in re.sub(r"^.*?:", "", value).split(","):
                    names.person(part.replace("†", "").strip(), "chair")
            elif tag == "hs_CLClerks":
                for part in re.sub(r"Committee Clerks?", "", value).split(","):
                    if part.strip():
                        names.person(part.strip(), "clerk")
            raw = item.get("AttributedTo") or ""
            if raw and raw != "The Chair" and "Members" not in raw and not re.search(r"[Nn]oble Lords?$", raw):
                name, role = speaker_of(item)
                names.person(name, "speaker", item.get("MemberId"))
                hit = re.search(r"\(([^()]+)\) \([^()]+\)$", raw)
                if hit and not role:
                    names.seat(hit.group(1))
            for line in re.findall(r"(?m)^(.*) gave evidence\.?$", value):
                for part in re.split(r",| and ", line):
                    if part.strip():
                        names.person(part.strip(), "witness")
    for a in got["amendments"]:
        for sponsor in a.get("sponsors") or []:
            names.person(sponsor["name"], "sponsor", sponsor.get("memberId"))
            if sponsor.get("house") == "Commons" and sponsor.get("memberFrom"):
                names.seat(sponsor["memberFrom"])
    texts = [p for g in committee for s in g.speeches for p in s["paragraphs"]]
    for text in texts:
        names.learn_seats(text)
    # Full names first, so a bare surname learnt later joins the person it belongs to.
    nlp = load_recogniser() if use_recogniser else None
    found = collections.Counter()
    for text in texts if nlp else []:
        found.update(n for n in names.candidates(text, nlp) if n not in names.seats)
    for name in sorted(found, key=lambda n: -len(n.split())):
        names.person(name, "recogniser")
    for text in texts:
        names.learn_titled(text)
    return bool(nlp), found


# ---- rows -------------------------------------------------------------------

def mark_changes(rows):
    """Number each distinct change; rows that share one carry the same number."""
    seen = {}
    for row in rows:
        key = (row.get("_change_key") or (row["before"], row["after"])) if row["before"] or row["after"] else \
            ("no text", *[a["number"] for a in row["amendments"]])
        seen.setdefault(key, []).append(row)
    for n, group in enumerate(seen.values(), 1):
        for row in group:
            row["change_group"] = {"id": n, "rows": len(group)}
    proposals = [r for r in rows if is_proposal(r)]
    return {"distinct_texts_all_rows": len(seen), "proposal_rows": len(proposals),
            "proposal_rows_sharing_a_pair": sum(
                c for c in collections.Counter(r["change_group"]["id"] for r in proposals).values() if c > 1),
            "distinct_proposal_pairs": len({r["change_group"]["id"] for r in proposals}),
            "proposal_rows_where_other_amendments_also_changed_the_text": sum(
                r["other_amendments_also_changed_the_text"] for r in proposals)}


def is_proposal(row):
    """A row on an amendment, with both texts and a settled label."""
    return bool(row["question"] == "amendment" and row["before"] and row["after"] and row["label"] in ("edit", "no-change"))


def proposer(amendment, ministers):
    """Who put the amendment down, by its lead sponsor: government, government backbench or opposition."""
    sponsors = amendment.raw.get("sponsors") or []
    if not sponsors:
        return "not recorded"
    if sponsors[0].get("memberId") in ministers:
        return "government"
    return "government backbench" if sponsors[0].get("party") in GOVERNING else "opposition"


def proposer_table(rows):
    """How far who proposed, and how far who spoke first, gives the label away."""
    table, spoke = {}, {}
    for row in rows:
        if not is_proposal(row):
            continue
        who = " and ".join(sorted(set(row["provenance"]["proposers"].values())))
        for out, key in ((table, who), (spoke, "first speaker " + row["speeches"][0]["role"])):
            out.setdefault(key, {}).setdefault(row["label"], 0)
            out[key][row["label"]] += 1
    total = sum(sum(v.values()) for v in spoke.values())
    labels = collections.Counter(r["label"] for r in rows if is_proposal(r))
    return {"by_proposer": table, "by_role_of_first_speaker": spoke,
            "share_of_labels_guessed_from_proposer":
                round(sum(max(v.values()) for v in table.values()) / total, 3) if total else None,
            "share_of_labels_that_are_the_commoner_label": round(max(labels.values()) / total, 3) if total else None,
            "share_of_labels_guessed_from_first_speaker_role":
                round(sum(max(v.values()) for v in spoke.values()) / total, 3) if total else None}


def build(cfg, got, extra_names=None, use_recogniser=True, hand=None, lords=None):
    """Rows of one stage. `lords` (build_lords.Stage) carries what its own reader has already read."""
    hand = {"items": {}, "rows": {}, **(hand or {})}
    if lords:
        texts = lords.texts
    else:
        texts = Texts(parse_print.Print(got["before"]), parse_print.Print(got["after"]),
                      parse_print.Print(got["report"]) if got["report"] else None)
    amendments = {}
    for raw in got["amendments"]:
        a = Amendment(raw)
        locate(a, texts.before)
        amendments[a.ref] = a

    evidence = [s for s in got["sittings"] if any(EVIDENCE.search(parse_debate.clean(i["Value"]))
                                                  for i in s["debate"]["Items"])]
    sittings = [s for s in got["sittings"] if s not in evidence]
    if lords:
        groups, hansard, stood, left = lords.groups, lords.decisions, lords.stood, lords.left
        names, had_recogniser, found, ministers = lords.names, lords.had_recogniser, lords.found, lords.ministers
    else:
        groups, hansard, stood, left = parse_debate.parse(sittings)
        names = Names(json.loads((HERE / "pseudonym_rules.json").read_text(encoding="utf-8")), extra_names)
        had_recogniser, found = learn_names(got, groups, names, use_recogniser)
        ministers = {s["member_id"] for g in groups for s in g.speeches if re.search(r"Secretary of State|Minister", s["role"])}
        GOVERNING.clear()
        GOVERNING.update(x["party"] for a in got["amendments"] for x in a.get("sponsors") or []
                         if x.get("memberId") in ministers)
    agreed = [a for a in amendments.values() if decision(a, hansard)["outcome"] == "made" and a.el is not None]
    rows, linked, skipped = [], set(), []
    today = datetime.date.today().isoformat()
    prints = [cfg["print_before"]["url"], cfg["print_after"]["url"]] + \
        ([cfg["print_report"]["url"]] if cfg.get("print_report") else [])
    read = max([r["fetched_utc"][:10] for r in got["index"].values()] or [today])

    for gi, group in enumerate(groups, 1):
        targets = {}          # unit key -> the references that point at it
        for ref in group.members:
            if ref[0] in ("clause", "schedule"):
                el = texts.before.target(*ref)
                key = el.get("GUID") if el is not None else None
            elif ref in amendments:
                a = amendments[ref]
                key = ref if a.new else (a.el.get("GUID") if a.el is not None else None)
            else:
                key = None
            if key is None:
                skipped.append((group.sitting["no"], label_of(ref)))
                continue
            targets.setdefault(key, []).append(ref)
        for key, refs in targets.items():
            primary = group.opener in refs
            speeches = group.speeches if primary else select(group, refs, lords.refs if lords else parse_debate.refs)
            size = sum(len(cut_outcome(p)[0]) if lords else len(p) for s in speeches for p in s["paragraphs"])
            if not speeches or ((lords or not primary) and size < MIN_MENTION_CHARS):
                skipped.append((group.sitting["no"], ", ".join(label_of(r) for r in refs) + ": no speech names it"))
                continue
            mine = [amendments[r] for r in refs if r in amendments]
            decisions = [decision(a, hansard) for a in mine]
            if isinstance(key, tuple):
                el = None
                other = texts.new_unit(texts.after, mine[0].title, mine[0].new_kind) if any(d["outcome"] == "made" for d in decisions) else None
                how, number, elsewhere = "new_clause_heading", label_of(key), []
                before_text, unit = "", "new clause" if mine[0].new_kind == "nc" else "new schedule"
                heading = mine[0].title
            else:
                el, other, how = texts.widen(texts.before.by_guid[key])
                before_parts = []
                swap = [a for a, d in zip(mine, decisions) if a.replaces and d["outcome"] == "made"]
                if el is None:          # gone from the later print: left out, or put in other words
                    el, how = texts.before.by_guid[key], "none"
                if swap and len(swap[0].inserted()) >= 8:
                    new = texts.new_unit(texts.after, swap[0].title, swap[0].new_kind)
                    other, how = (new, "replaced_by_new_clause") if new is not None else (other, how)
                # An agreed insertion may fall just outside the smallest unit: step out until every agreed one is in.
                made = [a for a, d in zip(mine, decisions) if d["outcome"] == "made"]
                if made and other is not None:
                    wider = (el, other, how)
                    while wider[0] is not None:
                        if texts.plain(wider[0]) != texts.plain(wider[1]) and not not_carried(made, *wider[:2]):
                            el, other, how = wider
                            break
                        near = texts.inserted_after(wider[1], made)
                        if near and not not_carried(made, wider[0], [wider[1]] + near):
                            # A free-standing insertion: show the provision on each side of the place.
                            el, other, how = wider[0], [wider[1]] + near, wider[2]
                            before_parts = [el]
                            nxt = texts.next_unit(el)
                            later = texts.later(nxt, texts.after)[0] if nxt is not None else None
                            if later is not None and texts.plain(nxt) == texts.plain(later):
                                before_parts.append(nxt)
                                other.append(later)
                            break
                        wider = texts.widen(wider[0].getparent())
                inserted = bool(before_parts)
                before_parts = before_parts or [el]
                inside = {id(x) for x in el.iter()}
                elsewhere = [a.label for a in agreed if a not in mine and id(a.el) in inside]
                if inserted:
                    old, new = full_words(before_parts), full_words(other)
                    elsewhere = [n for n in elsewhere if carried(amendments[ref_of(n)], old, new)[0]]
                before_text = "\n".join(parse_print.render(e) for e in before_parts)
                top = texts.before.top_of(el)
                unit = "whole clause or schedule" if top is el else "part of a clause or schedule"
                if inserted:
                    unit = "the provisions on either side of an insertion"
                number = re.sub(r"^(sec|sched)_", "", top.get("eId")).split("__")[0]
                number = ("Schedule " if top.get("eId").startswith("sched") else "Clause ") + number
                heading = texts.before.heading(top)
            parts = other if isinstance(other, list) else [other] if other is not None else []
            after_text = "\n".join(parse_print.render(e) for e in parts)
            label, why, committee_label = label_row(mine, decisions, texts,
                                                    before_parts if el is not None and inserted else el, other, elsewhere)
            out_speeches, cut_lines, cut_people = [], [], []
            for s in speeches:
                kept = []
                for p in s["paragraphs"]:
                    text, cut = cut_outcome(names.replace(p))
                    cut_lines += [{"hansard_item": s["item"], "text": c} for c in cut]
                    if lords and text:
                        text, cut = lords.cut_identity(text)
                        cut_people += [{"hansard_item": s["item"], "text": c} for c in cut]
                    if text:
                        kept.append(text)
                body = "\n\n".join(kept)
                role = "minister" if s["member_id"] in ministers else "member"
                if re.search(r"members|noble lords?$", s["name"], re.I):
                    continue        # "Several hon. Members": nobody in particular
                out_speeches.append({"speaker": names.person(s["name"], "speaker", s["member_id"]), "role": role,
                                     "date": s["date"], "text": body})
                linked.add(s["item"])
            out_speeches = [x for x in out_speeches if x["text"]]
            heard = sorted({m.group(0).lower() for x in out_speeches for m in HEARD.finditer(x["text"])})
            row_id = f"{cfg['dataset']}-{gi:03d}-{len([r for r in rows if r['debate_group'] == gi]) + 1}"
            why_not = sorted({hand["items"][str(s["item"])] for s in speeches if str(s["item"]) in hand["items"]}
                             | ({hand["rows"][row_id]} if row_id in hand["rows"] else set()))
            row = {
                "id": row_id,
                "training": {"allowed": not why_not, "why_not": why_not},
                "debate_group": gi,
                "split_group": cfg["document_id"],
                "clause": {"number_before": number, "heading": heading, "unit": unit,
                           "match_method": how, "guid": el.get("GUID") if el is not None else None,
                           "eid_before": el.get("eId") if el is not None else None,
                           "eid_after": [e.get("eId") for e in parts]},
                "question": "new clause" if isinstance(key, tuple) else ("amendment" if mine else "stand part"),
                "before": before_text,
                "speeches": out_speeches,
                "speech_link": "the question under debate" if primary else "paragraphs that name this target",
                "debated_together": [label_of(r) for r in group.members],
                "amendments": [{"number": a.label, "where": a.where, "text": a.text,
                                "lead_sponsor": names.person(a.raw["sponsors"][0]["name"], "sponsor",
                                                             a.raw["sponsors"][0].get("memberId")) if a.raw.get("sponsors") else None,
                                "explanatory_statement": names.replace(a.note)} for a in mine],
                "decisions": decisions + ([{"question": f"{number} stand part", "hansard": stood.get(refs[0])}] if not mine else []),
                "other_agreed_amendments_in_unit": elsewhere,
                "other_amendments_also_changed_the_text": bool(elsewhere) and before_text != after_text,
                "outcome_heard_in_speeches": bool(heard),
                "after": after_text,
                "label": label, "label_reason": why, "label_on_committee_record_alone": committee_label,
                "provenance": {
                    "author_kind": "human", "model_written": False,
                    "field_origins": {"before": "source text", "after": "source text",
                                      "amendments": "Python extraction of source text",
                                      "speeches": "source text, names replaced by Python",
                                      "label": "Python, from the recorded decision and the text difference"},
                    "license": LICENSE, "license_line": check_provenance.license_line(LICENSE),
                    "source_urls": sorted({s["url"] for s in speeches}) + prints + [a.raw["source_url"] for a in mine],
                    "proposers": {a.label: lords.proposer(a) if lords else proposer(a, ministers) for a in mine},
                    "outcome_lines_cut": cut_lines, "outcome_phrases_left": heard,
                    "hansard_item_ids": [s["item"] for s in speeches],
                    "date_read": read, "document_id": cfg["document_id"],
                },
            }
            if lords:
                row["stage"] = cfg["stage"]
                row["provenance"]["identifying_lines_cut"] = cut_people
                row["provenance"]["divisions"] = {a.label: lords.divisions[a.ref] for a in mine if a.ref in lords.divisions}
                row["label_reason"] = lords.reword(why)
                if el is not None and not inserted:
                    row["_change_key"] = (tuple(texts.plain(el)), tuple(texts.plain(other) or ()))
            row["chars"] = {"before": len(before_text), "after": len(after_text),
                            "speeches": sum(len(s["text"]) for s in out_speeches)}
            rows.append(row)

    changes = mark_changes(rows)
    speech_items = {}
    for g in groups:
        for s in g.speeches:
            speech_items[s["item"]] = s
    report = {
        "sittings_used": len(sittings), "evidence_sittings_left_out": len(evidence), "debate_groups": len(groups),
        "amendments": len(amendments), "rows": len(rows),
        "changes": changes, "rows_not_for_training": sum(not r["training"]["allowed"] for r in rows),
        "speech_lines_cut_for_outcome": sum(len(r["provenance"]["outcome_lines_cut"]) for r in rows),
        "rows_with_lines_cut": sum(bool(r["provenance"]["outcome_lines_cut"]) for r in rows),
        "rows_where_the_outcome_may_still_be_heard": sum(r["outcome_heard_in_speeches"] for r in rows),
        "proposer_and_label": proposer_table(rows),
        "labels": dict(collections.Counter(r["label"] for r in rows)),
        "uncertain_reasons": dict(collections.Counter(
            re.sub(r"\(.*\)|words of [\w, ]+ were", "", r["label_reason"]) for r in rows if r["label"] == "uncertain")),
        "edit_rows_where_other_debates_also_changed_the_unit": sum(
            r["label"] == "edit" and bool(r["other_agreed_amendments_in_unit"]) for r in rows),
        "no_change_rows_with_no_bill_text": sum(r["label"] == "no-change" and not r["before"] for r in rows),
        "labels_on_committee_record_alone": dict(collections.Counter(r["label_on_committee_record_alone"] for r in rows)),
        "questions": dict(collections.Counter(r["question"] for r in rows)),
        "decisions_bills_api": dict(collections.Counter(
            d.get("bills_api", "stand part") for r in rows for d in r["decisions"])),
        "outcomes": dict(collections.Counter(d.get("outcome", "stand part") for r in rows for d in r["decisions"])),
        "match_methods": dict(collections.Counter(r["clause"]["match_method"] for r in rows)),
        "speech_links": dict(collections.Counter(r["speech_link"] for r in rows)),
        "speeches_in_debates": len(speech_items), "speeches_linked": len(linked),
        "speech_parts_unlinked": len(left), "unlinked_reasons": dict(collections.Counter(x["reason"] for x in left)),
        "unlinked": left,
        "targets_without_a_row": [list(x) for x in skipped],
        "name_recogniser": "spaCy en_core_web_sm" if had_recogniser else "none installed",
        "top_level_guids": {
            "before": len(texts.before.clauses) + len(texts.before.schedules),
            "found_after": sum(e.get("GUID") in texts.after.by_guid for e in
                               [*texts.before.clauses.values(), *texts.before.schedules.values()]),
            "found_report": sum(e.get("GUID") in texts.report.by_guid for e in
                                [*texts.before.clauses.values(), *texts.before.schedules.values()]) if texts.report else None},
    }
    lengths = [len(json.dumps(r, ensure_ascii=False)) for r in rows]
    core = [sum(r["chars"].values()) for r in rows]
    report["row_chars"] = {"median": int(statistics.median(lengths)), "largest": max(lengths)}
    report["text_chars"] = {"median": int(statistics.median(core)), "largest": max(core)}
    return rows, report, names, found


CARD = {
    "split_rule": "A train/test split goes by whole bill. Every row of this file is one document (split_group), "
                  "so all of them go to the same side.",
    "retrieval_rule": "No document chosen for testing may enter a retrieval index, in any version or print.",
    "split_chosen": None,
    "fields_not_for_training": ["provenance", "training", "change_group", "other_amendments_also_changed_the_text", "outcome_heard_in_speeches", "role in speeches and lead_sponsor (they give the proposer away)", "label_reason", "decisions", "other_agreed_amendments_in_unit",
                                "label_on_committee_record_alone", "after and label are targets, never inputs"],
}


LIMITS = {
    "proposer": "Who proposed an amendment nearly gives the label away: the government's are agreed and the "
                "opposition's are not. It is left as it is, and the proposer is kept in provenance only.",
    "speaker_role": "The role printed beside each speech (minister or member) gives the proposer away, "
                    "because the mover speaks first. The words of a speech do so too.",
    "outcome_in_speeches": "Sentences in which a Member announces the outcome are cut and kept in provenance. "
                           "outcome_heard_in_speeches marks rows where other words may still tell it.",
    "how_the_prints_were_fetched": "The print server answered the Python fetcher with a bot challenge (403). The two "
                                   "print files of this bill were then fetched once each with curl, same User-Agent. "
                                   "That is not to be repeated for any bill, and no code path for it is left.",
    "people": "Pseudonyms do not hide who spoke from anyone who searches the public record. Rows with training.allowed "
              "false hold personal accounts or identifying detail and are not for training.",
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True)
    parser.add_argument("--data", required=True)
    parser.add_argument("--network", action="store_true", help="fetch what the cache lacks")
    parser.add_argument("--extra-names", help="names found by hand (JSON); kept in the data folder, never in git")
    parser.add_argument("--hand-list", help="speeches and rows kept out of training (JSON); kept in the data folder, never in git")
    args = parser.parse_args()
    cfg = json.loads(pathlib.Path(args.config).read_text(encoding="utf-8"))
    data = pathlib.Path(args.data)
    cache = Cache(data / "cache", offline=not args.network)
    got = load_all(cfg, cache)
    got["index"] = cache.index
    extra = data / "extra_names.json"
    if args.extra_names:
        extra.write_bytes(pathlib.Path(args.extra_names).read_bytes())
    hand = data / "not_for_training.json"
    if args.hand_list:
        hand.write_bytes(pathlib.Path(args.hand_list).read_bytes())
    rows, report, names, found = build(
        cfg, got, json.loads(extra.read_text(encoding="utf-8")) if extra.exists() else None,
        hand=json.loads(hand.read_text(encoding="utf-8")) if hand.exists() else None)
    refused = [(r["id"], why) for r in rows if (why := check_provenance.reasons(r))]
    if refused:
        raise SystemExit(f"{len(refused)} rows refused by the provenance check: {refused[:3]}")
    out = data / "triplets.jsonl"
    out.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8", newline="\n")
    (data / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    (data / "dataset_card.json").write_text(json.dumps(dict(
        CARD, known_limits=dict(LIMITS, proposer_and_label=report["proposer_and_label"], changes=report["changes"]), dataset=cfg["dataset"], document_id=cfg["document_id"], bill=cfg["bill_title"], license=LICENSE,
        license_line=check_provenance.license_line(LICENSE)), indent=1), encoding="utf-8")
    (data / "name_map.json").write_text(json.dumps(dict(
        names.table(), recogniser_found=dict(found)), ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if k not in ("unlinked", "targets_without_a_row")},
                     ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
