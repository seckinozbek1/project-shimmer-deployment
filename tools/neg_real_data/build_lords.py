"""Build negotiation triplets from a bill's Lords Committee and Report stages.

The rows, the label rules and the provenance check are build_triplets' own. This
file adds what is different in the Lords: its record (parse_lords), who proposed
what, the last point at which a refused change could still return, and cutting
the sentences in which a peer tells who he or she is.
"""
import argparse
import collections
import json
import pathlib
import re

import build_triplets as bt
import check_provenance
import parse_debate
import parse_lords
import parse_print
from fetch_sources import BILLS, HANSARD, Cache, amendments, clean_html, sittings
from pseudonyms import CAP, Names

HERE = pathlib.Path(__file__).parent

# First-person life and office, and declared interests: they name the speaker to anyone who looks.
POST = (r"(?:vice-)?(?:chair(?:man|woman)?|president|general secretary|deputy leader|leader|director|minister|secretary of state|"
        r"trustee|owner|partner|founder|chief executive|ceo|councillor|professor|lecturer|lawyer|barrister|solicitor|judge|"
        r"teacher|doctor|nurse|mp|commissioner|adviser|fellow|mayor|patron|ambassador|shareholder|farmer|engineer|"
        r"journalist|editor|employer|organiser|official|shop steward|rep|member of)")
IDENTITY = re.compile(
    r"\binterests?\b[^.]{0,40}\bregister\b|\bregister of (?:lords[’'] )?interests\b|\b(?:declare|declared|declaring|remind)\b[^.]{0,50}\binterests?\b|"
    r"\b(?:non-financial|financial) interests?\b|"
    rf"\b(?:I|we) (?:(?:also|once|then|now|myself|still) )?(?:am|was|were|have been|had been|became|served as|worked as|used to be)"
    rf"(?:,? [\w\u2019]+ [\w\u2019]+ ago,?| previously| formerly| also| once| for \w+ years)? (?:an?|the|one of the) (?:[\w\u2019-]+ ){{0,4}}{POST}\b|"
    r"\bI (?:chaired?|founded|co-founded|grew up|was born|used to (?:be|work|run)|started my|worked (?:for|as|at|in)|employ(?:ed)? \w+|"
    r"ran (?:a|an|my)|run (?:a|an|my)|served (?:as|on|in)|spent \w+ years)\b|"
    rf"\b(?:[Aa]s|[Ss]peaking as) (?:an?|the) (?:former|past|ex-?|current|serving|retired|lifelong|vice-)|\bin my (?:role|time|capacity|days|former|previous|own (?:business|company|firm|case)) ?(?:as|at|in)?\b|"
    r"\bmy (?:late |own |eldest |youngest |younger |older |elder )?(?:wife|husband|son|sons|daughter|daughters|mother|father|brother|sister|"
    r"grand\w+|parents|children|family|company|firm|business|employees|constituency|constituents|local \w+|home (?:town|city)|"
    r"maiden speech|valedictory|career|registered)\b|\bwhen I (?:was|worked|chaired|ran|started|left|first|joined|led)\b", re.I)
# Ranks and offices so few hold that they point at one person.
LORDS_OFFICES = [
    r"(?:Lord )?(?:Arch)?[Bb]ishop of [A-Z]\w+(?: and [A-Z]\w+)?", r"right reverend Prelate", r"most reverend Primate",
    r"(?:noble|gallant) (?:and \w+ )*(?:Earl|Viscount|Duke|Marquess)", r"noble and (?:learned|gallant|right reverend) (?:Lord|Baroness|friend)",
    r"(?:Government |Opposition )?Chief Whip", r"Lord Privy Seal", r"Lord Speaker", r"(?:Deputy )?Leader of the (?:House of Lords|House)",
]

# "Lord Sample of Upper Anytown", spoken of by others.
PEER_OF = re.compile(rf"\b((?:Lord|Lady|Baroness|Viscount) {CAP}) of ((?:The )?{CAP}(?: {CAP})?)")


def cut_identity(text, by_hand=()):
    """(the text without the sentences in which the speaker says who he or she is, those sentences).

    by_hand: pieces of sentences a reader found that the pattern misses; they live in the data folder."""
    kept, cut = [], []
    for sentence in bt.SENTENCE.split(text):
        (cut if IDENTITY.search(sentence) or any(x in sentence for x in by_hand) else kept).append(sentence)
    return (" ".join(kept), cut) if cut else (text, [])


def reword(why):
    """build_triplets names its stages as the Commons does; a Lords row says the same without them."""
    for old, new in (("committee and report-stage prints", "prints of this stage and the next"),
                     ("committee or report-stage print", "print of this stage or the next"),
                     ("in committee", "at this stage"), ("report-stage print", "next stage's print"),
                     ("at report stage", "at the next stage")):
        why = why.replace(old, new)
    return why


def proposer(a, ministers, governing, parties):
    """Who put the amendment down, by its lead sponsor."""
    sponsors = a.raw.get("sponsors") or []
    if not sponsors:
        return "not recorded"
    lead = sponsors[0]
    if lead.get("memberId") in ministers:
        return "government"
    if lead.get("party") in governing:
        return "government backbench"
    return parties.get(lead.get("party"), "other: " + str(lead.get("party")))


class Stage:
    """One Lords stage, read and ready for build_triplets.build."""

    def __init__(self, cfg, stage, cache):
        self.cfg = dict(cfg, **stage)
        self.got = {
            "before": cache.get(stage["print_before"]["url"]), "after": cache.get(stage["print_after"]["url"]),
            "report": cache.get(stage["print_report"]["url"]) if stage.get("print_report") else None,
            "sittings": sittings(cache, {"hansard": dict(cfg["hansard"], **stage["hansard"])}),
            # An unnumbered one was never on the marshalled list: withdrawn early, or a notice against a clause.
            "amendments": [a for a in amendments(cache, cfg["bill_id"], stage["stage_id"]) if a["marshalledListText"].strip()],
            "index": cache.index,
        }
        self.labels = [a["marshalledListText"] for a in self.got["amendments"]]
        self.groups, self.decisions, self.stood, self.left, self.divisions = parse_lords.parse(self.got["sittings"], self.labels)
        self.found, self.had_recogniser = collections.Counter(), False
        self.reword = reword

    def refs(self, text, widest=None):
        return parse_lords.named(text, self.labels, widest)

    def own_ministers(self):
        return {s["member_id"] for g in self.groups for s in g.speeches
                if s["member_id"] and parse_lords.MINISTER.search(s["role"])}

    def prepare(self, ministers, governing, names, recogniser, by_hand=()):
        self.cut_identity = lambda text: cut_identity(text, by_hand)
        self.ministers, self.names = ministers, names
        sponsors = {bt.ref_of(a["marshalledListText"]): {s["memberId"] for s in a.get("sponsors") or []}
                    for a in self.got["amendments"]}
        self.groups = parse_lords.link_mentions(self.groups, sponsors, ministers, self.labels)
        self.proposer = lambda a: proposer(a, ministers, governing, self.cfg["parties"])
        if self.cfg.get("name_places"):
            for s in [x["name"] for g in self.groups for x in g.speeches] + \
                     [x["name"] for a in self.got["amendments"] for x in a.get("sponsors") or []]:
                for part in re.findall(r" of (.+)$", s):
                    if not any(w.lower() in names.not_people for w in part.split()):
                        names.seat(part)
        for g in self.groups:
            for p in (p for s in g.speeches for p in s["paragraphs"]):
                for who, place in re.findall(PEER_OF, p.replace("’s", "")):
                    if not any(w.lower() in names.not_people for w in place.split()):
                        names.person(f"{who} of {place}", "named with a title")
                        names.seat(place)
        self.had_recogniser, self.found = bt.learn_names(self.got, self.groups, names, recogniser, parse_lords.speaker_of)

    def texts(self):
        return bt.Texts(parse_print.Print(self.got["before"]), parse_print.Print(self.got["after"]),
                        parse_print.Print(self.got["report"]) if self.got["report"] else None)


def late_record(cfg, cache):
    """What happened to the bill after the last print: (clauses named, the words proposed)."""
    third = amendments(cache, cfg["bill_id"], cfg["third_reading_stage_id"])
    texts = [bt.Amendment(a).text for a in third]
    for s in sittings(cache, {"hansard": dict(cfg["hansard"], **cfg["later_hansard"])}):
        texts += [re.sub(r"^\w+: ", "", parse_debate.clean(i["Value"])) for i in s["debate"]["Items"]
                  if (i.get("HRSTag") or "") in ("Amendment", "hs_quote") or re.match(r"^\w+: ", parse_debate.clean(i["Value"]))]
    named = {(k.lower(), n) for t in texts for k, n in re.findall(r"\b(Clause|Schedule) (\d+)\b", t)}
    return named, parse_print.words("\n".join(texts))


def settler(first, texts, named, words):
    """Why a change refused at the last stage with a print may still show later, or ""."""
    def check(el, lost):
        for a in lost:
            if len(a.inserted()) >= 8 and bt.coverage(a.inserted(), words) >= 0.5:
                return f"the words of {a.label} come back later in the record"
        if el is None:
            return ""
        top = texts.before.top_of(el)
        later = texts.later(top, texts.after)[0]
        if later is not None:
            kind, number = (later.get("eId") or "").split("_", 1)
            if ({"sec": "clause", "sched": "schedule"}[kind], number) in named:
                return "a later amendment names its clause"
        old = first.by_guid.get(el.get("GUID"))
        if old is None or bt.Texts.plain(old) != bt.Texts.plain(el):
            return "the Lords had changed it before, so the Commons could still change it, and no print of that is at hand"
        return ""
    return check


def government_guess(rows):
    """How well one rule guesses the label: an edit where the government proposed, else no change."""
    count = collections.Counter((r["label"], "government" in r["provenance"]["proposers"].values())
                                for r in rows if bt.is_proposal(r))
    right, total = count["edit", True] + count["no-change", False], sum(count.values())
    recall = [count[label, gov] / n for label, gov in (("edit", True), ("no-change", False))
              if (n := count[label, True] + count[label, False])]
    return {"edit_by_government": count["edit", True], "edit_by_others_alone": count["edit", False],
            "no_change_by_government": count["no-change", True], "no_change_by_others_alone": count["no-change", False],
            "share_right": round(right / total, 3) if total else None,
            "mean_share_right_per_label": round(sum(recall) / len(recall), 3) if recall else None}


def card(cfg, report, rows):
    base = bt.CARD
    return dict(
        base, fields_not_for_training=base["fields_not_for_training"] + ["stage"],
        dataset=cfg["dataset"], document_id=cfg["document_id"], bill=cfg["bill_title"], license=bt.LICENSE,
        license_line=check_provenance.license_line(bt.LICENSE),
        shares_its_document_with=cfg["shares_its_document_with"],
        sources="bills-api.parliament.uk and hansard-api.parliament.uk only.",
        known_limits={
            "proposer_and_label": report["usable"]["proposer_and_label"],
            "government_or_not": report["usable"]["government_or_not"], "changes": report["changes"],
            "speaker_role": bt.LIMITS["speaker_role"], "outcome_in_speeches": bt.LIMITS["outcome_in_speeches"],
            "people": bt.LIMITS["people"],
            "identity": "Sentences in which a peer tells who he or she is, or declares an interest, are cut by a fixed "
                        "pattern and kept in provenance.identifying_lines_cut. The pattern misses some.",
            "pseudonyms": "Person_, Seat_ and Office_ numbers are this file's own: they do not match those of the Commons file.",
            "debated_together": "Lords Hansard does not print the groupings. An amendment is tied to a debate when one of "
                                "its sponsors, or a minister, names it there; the rest of a grouping may be missing.",
            "after_report": "No print later than Report is at hand. A change refused at Report is no-change only where the "
                            "Lords never changed that text, the third reading and the later messages do not name its clause, "
                            "and the refused words do not come back there; else it is uncertain.",
        })


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True)
    parser.add_argument("--data", required=True)
    parser.add_argument("--network", action="store_true", help="fetch what the cache lacks")
    args = parser.parse_args()
    cfg = json.loads(pathlib.Path(args.config).read_text(encoding="utf-8"))
    data = pathlib.Path(args.data)
    cache = Cache(data / "cache", offline=not args.network)

    def local(name):
        path = data / name
        return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None

    cache.json(f"{BILLS}/Bills/{cfg['bill_id']}")
    cache.json(f"{BILLS}/Bills/{cfg['bill_id']}/Publications")
    rules = json.loads((HERE / "pseudonym_rules.json").read_text(encoding="utf-8"))
    rules["titles"] += cfg["titles"]
    rules["offices"] = LORDS_OFFICES + rules["offices"]
    rules["surnames_that_are_words"] += (local("extra_names.json") or {}).get("surnames_that_are_words", [])
    rules["not_people"] += cfg["not_people"]
    names = Names(rules, local("extra_names.json"))

    stages = [Stage(cfg, s, cache) for s in cfg["stages"]]
    ministers = set().union(*(s.own_ministers() for s in stages))
    governing = {x["party"] for s in stages for a in s.got["amendments"] for x in a.get("sponsors") or []
                 if x.get("memberId") in ministers}
    hand = local("not_for_training.json")
    for s in stages:
        s.prepare(ministers, governing, names, True, (hand or {}).get("sentences", ()))
    named, words = late_record(cfg, cache)

    rows, reports, found = [], {}, collections.Counter()
    first = None
    for s in stages:
        s.texts = s.texts()
        first = first or s.texts.before
        if s.texts.report is None:
            s.texts.settled = settler(first, s.texts, named, words)
        got_rows, reports[s.cfg["stage"]], _, _ = bt.build(
            dict(s.cfg, dataset=f"{cfg['dataset']}-{s.cfg['stage']}"), s.got, hand=hand, lords=s)
        rows += got_rows
        found += s.found
    # build() numbered each stage's changes apart; number them once more over both.
    changes = bt.mark_changes(rows)
    for row in rows:
        row.pop("_change_key", None)
    refused = [(r["id"], why) for r in rows if (why := check_provenance.reasons(r))]
    if refused:
        raise SystemExit(f"{len(refused)} rows refused by the provenance check: {refused[:3]}")
    usable = [r for r in rows if bt.is_proposal(r) and r["training"]["allowed"]]
    report = {
        "rows": len(rows), "changes": changes, "proposer_and_label": bt.proposer_table(rows),
        "labels_by_stage": {n: r["labels"] for n, r in reports.items()},
        "usable": {"rows": len(usable), "labels": dict(collections.Counter(r["label"] for r in usable)),
                   "distinct_changes": len({r["change_group"]["id"] for r in usable}),
                   "proposer_and_label": bt.proposer_table(usable), "government_or_not": government_guess(usable)},
        "identifying_lines_cut": sum(len(r["provenance"]["identifying_lines_cut"]) for r in rows),
        "stages": reports,
    }
    (data / "triplets.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows),
                                         encoding="utf-8", newline="\n")
    (data / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    (data / "dataset_card.json").write_text(json.dumps(card(cfg, report, rows), indent=1), encoding="utf-8")
    (data / "name_map.json").write_text(json.dumps(dict(names.table(), recogniser_found=dict(found)),
                                                   ensure_ascii=False, indent=1), encoding="utf-8")
    brief = {k: v for k, v in report.items() if k != "stages"}
    print(json.dumps(brief, ensure_ascii=False, indent=1))
    for n, r in reports.items():
        print(n, json.dumps({k: v for k, v in r.items() if k not in ("unlinked", "targets_without_a_row", "proposer_and_label")},
                            ensure_ascii=False))


if __name__ == "__main__":
    main()
