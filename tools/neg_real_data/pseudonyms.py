"""Consistent pseudonyms for people, constituencies and identifying offices.

Known names come first (speakers, committee lists, amendment sponsors, witnesses,
Members named beside their seat), then an installed name recogniser when there is
one. The map from pseudonym to name is written beside the data, never in git.
"""
import re

CAP = r"[A-ZÀ-Þ][\w’'.\-]*\w"
JOIN = r"(?: (?:of|and|the|upon|on|in|with|le|y|de|under))*"
SEAT = rf"{CAP}(?:{JOIN} {CAP}(?<!\bI))*"


SHORT = {"Mr", "Mrs", "Ms", "Dr", "Prof", "Rev", "Rt Hon"}
FEMALE = {"baroness", "lady", "countess", "dame", "mrs", "ms", "miss", "duchess", "viscountess"}


def surname(name):
    """The last word of a name; a peer's name stops before the place: 'Jones' in 'Jones of Anytown'."""
    return name.split(" of ")[0].split()[-1]


def sex(title):
    return "f" if title.strip(" .").split()[-1].lower() in FEMALE else "m"


class Names:
    def __init__(self, rules, extra=None):
        self.rules = rules
        extra = extra or {}
        # Only a shortened title takes a full stop; after "the noble Lord." a new sentence begins.
        self.title = "(?:" + "|".join(re.escape(t) + (r"\.?" if t in SHORT else "") for t in
                                      sorted(rules["titles"], key=len, reverse=True)) + ")"
        self.common = set(rules["surnames_that_are_words"])
        self.not_people = {x.lower() for x in rules["not_people"]} | {x.lower() for x in extra.get("not_people", [])}
        self.people, self.seats, self.offices = {}, {}, {}
        self.by_member, self.titled = {}, {}
        self._pattern = None
        for name in extra.get("people", []):
            self.person(name, "hand check")
        for name in extra.get("seats", []):
            self.seat(name)
        for alias, name in extra.get("aliases", {}).items():
            self.alias(alias, name)

    # ---- register
    def base(self, name):
        name = re.sub(r"^The (?=[A-Z])", "", re.sub(r"\s+", " ", name).strip(" ,.;:"))
        while True:
            cut = re.sub(rf"^{self.title}\s+(?:of )?", "", name)
            if cut == name:
                break
            name = cut
        return re.sub(r"\s+(?:MP|MSP|MLA|OBE|CBE|MBE|KC|QC|PC)$", "", name).strip()

    def person(self, name, source, member_id=None):
        base = self.base(name)
        if not base:
            return None
        key = base.lower()
        if member_id and member_id in self.by_member:
            key = self.by_member[member_id]
        elif " " not in base:
            known = [k for k in self.people if " " in k and surname(k) == key] or \
                    [k for k in self.people if " " in k and k.split()[0] == key]
            if member_id:       # two peers may share a surname; a record number tells them apart
                known = [k for k in known if k not in self.by_member.values()]
            if known:
                key = known[0]
        if member_id and member_id not in self.by_member and key in self.by_member.values():
            key = f"{key}#{member_id}"
        row = self.people.setdefault(key, {"id": f"Person_{len(self.people) + 1:03d}", "names": [], "sources": []})
        for form in dict.fromkeys([base, base.replace("'", "\u2019")]):
            if form not in row["names"]:
                row["names"].append(form)
        title = re.match(rf"^(?:The )?({self.title})\s", name.strip())
        if title:
            for form in dict.fromkeys([base, base.replace("'", "\u2019")]):
                who = sex(title.group(1)), surname(form)
                self.titled.setdefault(who, row["id"])
                if form == surname(form) and member_id:     # "Lord Sample" is the peer of just that title
                    self.titled[who] = row["id"]
        if source not in row["sources"]:
            row["sources"].append(source)
        if member_id:
            self.by_member[member_id] = key
        self._pattern = None
        return row["id"]

    def alias(self, alias, name):
        row = self.people.get(self.base(name).lower())
        if row and alias not in row["names"]:
            row["names"].append(alias)

    def seat(self, name):
        name = re.sub(r"[’']s$", "", re.sub(r"\s+", " ", name).strip(" ,.;:"))
        if not name or name.lower() in ("life peer",):
            return None
        self._pattern = None
        return self.seats.setdefault(name, f"Seat_{len(self.seats) + 1:03d}")

    def office(self, name):
        key = re.sub(r"^the ", "", name, flags=re.I)
        return self.offices.setdefault(key, f"Office_{len(self.offices) + 1:03d}")

    # ---- learn from texts
    def learn_seats(self, text):
        """Register Members named by seat: 'Member for X (Name)' and 'Member for X'."""
        for hit in re.finditer(rf"\bMembers? for ({SEAT})(?: \(({CAP}(?: {CAP})+)\))?", text):
            seat = re.split(r",? and the\b", hit.group(1))[0]
            seat = re.sub(r"(?:,? (?:and|the|on|in|of))+$", "", seat)
            self.seat(seat)
            if hit.group(2):
                self.person(hit.group(2), "named beside a seat")

    def learn_titled(self, text):
        """Register a name that follows a title and is not known yet."""
        for hit in re.finditer(rf"\b{self.title} ({CAP}(?: {CAP})?)", text):
            name = re.sub(r"[’']s$", "", hit.group(1))
            if not any(t.lower() in self.not_people for t in name.split()):
                self.person(name, "a title before a name")

    def candidates(self, text, nlp):
        """Names the recogniser proposes, kept only in the shape of a name."""
        out = []
        for ent in nlp(text).ents:
            if ent.label_ != "PERSON":
                continue
            name = re.sub(r"[’']s$", "", ent.text.strip()).strip(" ,.;:’'“”")
            tokens = name.split()
            before = text[max(0, ent.start_char - 12):ent.start_char]
            titled = re.search(rf"{self.title}\s+$", before) or re.match(rf"{self.title}\s", name)
            if not all(re.match(rf"^{CAP}$", t) for t in tokens):
                continue
            if len(tokens) < 2 and not titled:
                continue
            if any(t.lower() in self.not_people for t in tokens) or name.lower() in self.not_people:
                continue
            if re.search(r"(?:Person|Seat|Office)_", name):
                continue
            out.append(name)
        return out

    # ---- replace
    def compile(self):
        forms = []
        for key, row in self.people.items():
            for name in row["names"]:
                forms.append((name, row["id"], "full"))
                if " " in name:
                    forms.append((surname(name), row["id"], "surname"))
        full, short = {}, {}
        for name, pid, kind in forms:
            (full if kind == "full" and " " in name else short).setdefault(name, pid)
        self._full, self._surname = full, short

        def alternatives(names):
            return "|".join(sorted(map(re.escape, names), key=len, reverse=True)) or r"(?!)"

        bare = [n for n in short if n not in self.common]
        t = rf"(?:{self.title}\s+)"
        self._pattern = re.compile(
            rf"\b(?:(?P<office>{'|'.join(self.rules['offices'])})"
            rf"|(?P<seat>{alternatives(self.seats)})"
            rf"|{t}*(?P<full>{alternatives(full)})"
            rf"|(?P<title>{t}+)(?:{CAP}\s+)?(?P<titled>{alternatives(short)})"
            rf"|(?P<bare>{alternatives(bare)}))(?!\w)")

    def replace(self, text):
        if self._pattern is None:
            self.compile()

        def swap(hit):
            if hit.group("office"):
                return self.office(hit.group("office"))
            if hit.group("seat"):
                return self.seats[hit.group("seat")]
            if hit.group("full"):
                return self._full[hit.group("full")]
            if hit.group("titled"):
                same = self.titled.get((sex(hit.group("title")), hit.group("titled")))
                return same or self._surname[hit.group("titled")]
            return self._surname[hit.group("bare")]

        return self._pattern.sub(swap, text)

    def table(self):
        return {
            "people": {r["id"]: {"names": r["names"], "sources": r["sources"]} for r in self.people.values()},
            "seats": {v: k for k, v in self.seats.items()},
            "offices": {v: k for k, v in self.offices.items()},
        }


def load_recogniser():
    """The installed spaCy English model, or None. Nothing is installed."""
    try:
        import os
        os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
        import spacy
        return spacy.load("en_core_web_sm", disable=["lemmatizer", "parser"])
    except Exception:
        return None
