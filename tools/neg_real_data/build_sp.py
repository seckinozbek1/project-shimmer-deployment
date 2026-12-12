"""Build negotiation triplets from one bill of source sp: stage 2 and stage 3.

The rules are build_triplets' own (what carried means, cutting the outcome, the
proposer table, the provenance check); this file adds the reading of sp's
record (parse_sp). The bill's own config and all its data stay in the data folder.
Run it with python -I: what it reads was downloaded.
"""
import argparse
import collections
import json
import pathlib
import re
import sys
import types

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import build_lords  # noqa: E402
import build_triplets as bt  # noqa: E402
import check_provenance  # noqa: E402
import parse_print  # noqa: E402
import parse_sp  # noqa: E402
from fetch_sources import Cache  # noqa: E402
from pseudonyms import Names, load_recogniser  # noqa: E402

LICENSE = check_provenance.license_of("scottish_parliament")
LINE = check_provenance.license_line(LICENSE)
MINISTER = re.compile(r"^The (?:Cabinet Secretary|Deputy First Minister|First Minister|Minister|Lord Advocate|Solicitor)")
OFFICES = [r"Cabinet Secretary for [A-Z][\w-]+(?:(?:,| and| for)* [A-Z][\w-]+)*"]
MADE = {"Agreed": "made", "Disagreed": "not made", "Withdrawn": "not made", "Not moved": "not made", "Not called": "not made"}
# The mover, or someone naming the mover, saying what becomes of an amendment. Asking a mover not to press is argument, and stays.
FILL = r"(?:\s+(?:will|shall|would|like|wish|want|intend|seek|seeking|ask|am|was|be|is|has|have|happy|content|agreement|permission|leave|"\
       r"going|to|not|do|does|now|also|therefore|then|just|with|the|your|committee[\u2019']s|convener|and|simply|prepared|decided)|[\u2019'](?:ll|m|d)){0,9}"
TOLD = re.compile(
    rf"\b(?:I|we|Person_\d+){FILL}\s+(?:withdraw|withdrawn|withdrawing|press|pressing)\s+(?:with\s+)?(?:(?:(?:my|the|these|those|this|that|both|all|any|her|his|of)\s+)*amendments?|it|them)\b|"
    rf"\b(?:I|we|Person_\d+){FILL}\s+not(?:\s+be)?\s+(?:move|moving|press|pressing)\b|"
    r"\b[Ii]n not (?:pressing|moving)\b|\bme to press (?:my|the) amendments?\b|\b(?:seek|ask for|request)(?:ing)? (?:\w+ ){0,3}to withdraw\b")
ASKED = re.compile(r"\b(?:ask(?! for| permission| leave)|urge|encourage|invite)\b|\b[Ii]f Person_\d+[^.]*$")
UNREAD = "not yet read by a person for personal accounts; the license does not cover personal data"


class Amendment:
    """One amendment as the list prints it. Its words stand between < and >."""

    def __init__(self, label, sponsor, text):
        self.label, self.sponsor, self.text = label, sponsor, text
        head = text.split("\n")[0]
        self.where = re.split(r"\s*(?:\u2014|<)", head)[0]
        self.new = bool(re.match(r"(?:After|Before) (?:section|schedule)\b[^,]*, insert", head, re.I))
        self.to_another = head.startswith("As an amendment")
        page, line = re.search(r"\bpage (\d+)", text), re.search(r"\blines? (\d+)", text)
        self.page = int(page.group(1)) if page else None
        self.line = int(line.group(1)) if line else None
        hit = re.match(r"Leave out section (\w+)", head, re.I)
        self.whole = hit.group(1) if hit else None

    def inserted(self):
        hit = re.search(r"\binsert\s*\u2014?\s*<(.*)>", self.text, re.S)
        return parse_print.words(re.sub(r"^\s*\(\s*\)", "", hit.group(1))) if hit else []

    def taken_out(self):
        hit = re.search(r"\bleave out <(.+?)>", self.text, re.S)
        return parse_print.words(hit.group(1)) if hit else []


def cut_outcome(text):
    """(the text without the sentences that announce the outcome, those sentences)."""
    text, cut = bt.cut_outcome(text)
    kept = []
    for sentence in bt.SENTENCE.split(text) if text else []:
        told = any(not ASKED.search(sentence[:hit.end()]) for hit in TOLD.finditer(sentence))
        (cut if told else kept).append(sentence)
    return (" ".join(kept), cut) if cut else (text, cut)


def unmixed(rows):
    """The rows whose amendments were not some accepted and some refused."""
    return [r for r in rows if len({d["outcome"] for d in r["decisions"] if d["outcome"] != "not recorded"}) < 2]


def full(units):
    return parse_print.words("\n".join(u["text"] for u in units))


def same(one, two):
    return [parse_sp.compare(u["text"]) for u in one] == [parse_sp.compare(u["text"]) for u in two]


def scopes(print_, later, at):
    """(units here, units there), from the narrowest to the widest, around the unit at `at`."""
    key = print_.units[at]["key"]
    there = later.index.get(key)
    if there is not None:
        yield [print_.units[at]], [later.units[there]]
        # The same with whatever stands before the next provision both prints hold.
        for j in range(at + 1, len(print_.units)):
            end = later.index.get(print_.units[j]["key"])
            if end is not None and end > there:
                yield print_.units[at:j], later.units[there:end]
                break
    for size in (2, 1):
        yield [u for u in print_.units if u["key"][:size] == key[:size]], [u for u in later.units if u["key"][:size] == key[:size]]


def place(a, print_, later, made):
    """(units before, units after, scope) of an amendment, or None where the bill text has no such place."""
    if a.whole:
        here = [u for u in print_.units if u["sec"] == a.whole]
        return (here, [u for u in later.units if u["sec"] == a.whole], "whole section") if here else None
    at = print_.where.get((a.page, a.line))
    if at is None:
        return None
    found = list(zip(scopes(print_, later, at), ("provision", "provision and what was added after it", "inserted section", "section")
                     if print_.units[at]["key"] in later.index else ("inserted section", "section")))
    if made:
        for (here, there), name in found:
            if there and not same(here, there) and all(bt.carried(m, full(here), full(there))[0] for m in made):
                return here, there, name
    key = print_.units[at]["key"]
    there = later.index.get(key)
    return [print_.units[at]], [later.units[there]] if there is not None else [], "provision"


def label_row(mine, decisions, here, there, last):
    """(label, why). last: the same provisions in the final print, or None where `there` is the final print."""
    out = {d["amendment"]: d["outcome"] for d in decisions}
    if "records disagree" in out.values():
        return "uncertain", "the record gives two decisions"
    made = [a for a in mine if out[a.label] == "made"]
    if not made and "not recorded" in out.values():
        return "uncertain", "no decision is recorded"
    if mine[0].new:
        later = full(there)
        carried = bt.carried(mine[0], full(here), later)[0]
        if made:
            return ("edit", "agreed, and its words are in the later print") if carried else \
                ("uncertain", "agreed, but its words were not found in the later print")
        if carried:
            return "uncertain", "not agreed, but its words are in the later print"
        if last is not None and bt.carried(mine[0], full(here), full(last))[0]:
            return "deferred", "not agreed at this stage, but its words are in the final print"
        return "no-change", "not agreed, and its words are in no later print"
    if made:
        if mine[0].whole and not there:
            return "edit", "agreed, and the section is not in the later print"
        if not there or same(here, there):
            return "uncertain", "agreed, but the text did not change"
        missing = [a.label for a in made if not bt.carried(a, full(here), full(there))[0]]
        return ("uncertain", "agreed, but not found in the later print: " + ", ".join(missing)) if missing else \
            ("edit", "agreed, and its words are in the later print")
    if not there:
        return "uncertain", "not agreed, but its place was not found in the later print"
    if not same(here, there):
        return "uncertain", "not agreed, but the text changed by another amendment"
    if last is not None and not (last and same(here, last)):
        if last and any(len(a.inserted()) >= 8 and bt.carried(a, full(here), full(last))[0] for a in mine):
            return "deferred", "not agreed at this stage, but its words are in the final print"
        return "uncertain", "not agreed, unchanged at this stage, but changed at the next"
    return "no-change", "not agreed, and the text is the same in every later print"


def proposer(name, people, cfg):
    """Who put the amendment down: government, government backbench, or an opposition party."""
    row = next((p for p in people.values() if p["name"] == name), None)
    if row is None:
        return "not recorded"
    if MINISTER.match(row["office"]):
        return "government"
    party = row["party"]
    return "not recorded" if not party else "government backbench" if party in cfg["governing"] else f"opposition ({party})"


def leave_one_out(rows):
    """How often the commoner label among one proposer's other rows gives this row's label.

    A proposer with no other row, or a tie, falls back on the commoner label of all other rows.
    """
    who = lambda r: " and ".join(sorted({a["lead_sponsor"] for a in r["amendments"]}))  # noqa: E731
    every, own = collections.Counter(r["label"] for r in rows), {}
    for r in rows:
        own.setdefault(who(r), collections.Counter())[r["label"]] += 1
    right = 0
    for r in rows:
        mine, rest = (c - collections.Counter([r["label"]]) for c in (own[who(r)], every))
        top = mine.most_common(2)
        if not top or (len(top) > 1 and top[0][1] == top[1][1]):
            top = rest.most_common(1)
        right += bool(top) and top[0][0] == r["label"]
    return {"proposers": len(own), "share_right": round(right / len(rows), 3) if rows else None}


def richness(rows):
    """How much of a negotiation each row holds, by who speaks and in what order; no meaning is judged."""
    if not rows:
        return {}
    out = collections.Counter()
    for r in rows:
        roles = [s["role"] for s in r["speeches"]]
        first = roles.index("minister") if "minister" in roles else None
        out["proposer_speaks"] += "proposer" in roles or (first is not None and "government" in r["provenance"]["proposers"].values())
        out["minister_speaks"] += first is not None
        out["someone_other_than_proposer_speaks"] += any(x != "proposer" for x in roles)
        out["proposer_speaks_again_after_the_minister"] += first is not None and "proposer" in roles[first + 1:]
        out["three_or_more_speakers"] += len({s["speaker"] for s in r["speeches"]}) >= 3
    sizes = sorted(len(s["text"].split()) for r in rows for s in r["speeches"])
    per = sorted(sum(len(s["text"].split()) for s in r["speeches"]) for r in rows)
    return {"rows": len(rows), **{k: round(v / len(rows), 3) for k, v in out.items()},
            "median_words_per_row": per[len(per) // 2], "median_words_per_speech": sizes[len(sizes) // 2] if sizes else 0}


def build_stage(cfg, stage, got, names, ministers, date_read):
    """Rows of one stage. got: before, after, final (Print or None), amendments, groups, decisions, divisions, people."""
    before, after, final = got["before"], got["after"], got["final"]
    amendments, labels = got["amendments"], list(got["amendments"])
    ids = {p["name"]: i for i, p in got["people"].items()}

    def person(name):
        return names.person(name, "sponsor", ids.get(name))

    def decided(a):
        words = got["decisions"].get(a.label, [])
        kinds = {MADE[w] for w in words}
        return {"amendment": a.label, "record": "; ".join(words) or None, "division": got["divisions"].get(a.label),
                "outcome": "not recorded" if not kinds else kinds.pop() if len(kinds) == 1 else "records disagree"}

    agreed = {a.label: before.where.get((a.page, a.line)) for a in amendments.values() if decided(a)["outcome"] == "made"}
    rows, skipped, taken = [], collections.Counter(), set()
    for gi, group in enumerate(got["groups"], 1):
        targets = {}
        for label in group["members"]:
            a = amendments.get(label)
            if a is None or a.to_another:
                skipped["an amendment to an amendment, or not in the lists"] += 1
            elif label in taken:
                skipped["debated again"] += 1
            elif a.new:
                targets[("new", label)] = [a]
            elif a.whole:
                targets.setdefault(("whole", a.whole), []).append(a)
            elif (a.page, a.line) in before.where:
                targets.setdefault(before.where[a.page, a.line], []).append(a)
            else:
                skipped["no place in the bill's text"] += 1
            taken.add(label)
        shape = types.SimpleNamespace(speeches=group["speeches"], members=group["members"])
        for mine in targets.values():
            mine_labels = [a.label for a in mine]
            primary = group["opener"] in mine_labels
            speeches = group["speeches"] if primary else bt.select(shape, mine_labels, lambda t, widest=None: parse_sp.named(t, labels))
            size = sum(len(p) for s in speeches for p in s["paragraphs"])
            if not speeches or (not primary and size < bt.MIN_MENTION_CHARS):
                skipped["no speech names it"] += len(mine)
                continue
            decisions = [decided(a) for a in mine]
            made = [a for a, d in zip(mine, decisions) if d["outcome"] == "made"]
            if mine[0].new:
                label, why = label_row(mine, decisions, before.units, after.units, final.units if final else None)
                here, scope, bag = [], "new section", mine[0].inserted()
                there = [u for u in after.units if u["key"] not in before.index and bt.coverage(full([u]), bag) >= 0.6] if label == "edit" else []
            else:
                here, there, scope = place(mine[0], before, after, made)
                last = [final.units[final.index[u["key"]]] for u in here if u["key"] in final.index] if final else None
                label, why = label_row(mine, decisions, here, there, last)
            inside = {id(u) for u in here}
            others = [x for x, at in agreed.items() if at is not None and x not in mine_labels and id(before.units[at]) in inside]
            sponsors = {person(a.sponsor) for a in mine}
            out, cut_lines, cut_people = [], [], []
            for s in speeches:
                kept = []
                for p in s["paragraphs"]:
                    text, cut = cut_outcome(names.replace(p))
                    cut_lines += [{"item": s["item"], "text": x} for x in cut]
                    text, cut = build_lords.cut_identity(text) if text else (text, [])
                    cut_people += [{"item": s["item"], "text": x} for x in cut]
                    if text:
                        kept.append(text)
                if kept:
                    who = names.person(s["name"], "speaker", s["member_id"])
                    out.append({"speaker": who, "date": s["date"], "text": "\n\n".join(kept),
                                "role": "minister" if s["member_id"] in ministers else "proposer" if who in sponsors else "member"})
            if not out:
                skipped["no speech left after the cuts"] += len(mine)
                continue
            heard = sorted({m.group(0).lower() for s in out for m in bt.HEARD.finditer(s["text"])})
            before_text, after_text = ("\n".join(u["text"] for u in x) for x in (here, there))
            rows.append({
                "id": f"{cfg['dataset']}-{stage['stage']}-{gi:03d}-{sum(r['debate_group'] == gi for r in rows) + 1}",
                "stage": stage["stage"], "training": {"allowed": False, "why_not": [UNREAD]},
                "debate_group": gi, "split_group": cfg["document_id"],
                "clause": {"number_before": here[0]["sec"] if here else None, "unit": scope, "key": list(here[0]["key"]) if here else None},
                "question": "new clause" if mine[0].new else "amendment", "before": before_text, "speeches": out,
                "speech_link": "the question under debate" if primary else "paragraphs that name this target",
                "debated_together": group["members"],
                "amendments": [{"number": a.label, "where": a.where, "text": a.text, "lead_sponsor": person(a.sponsor)} for a in mine],
                "decisions": decisions, "other_agreed_amendments_in_unit": others,
                "other_amendments_also_changed_the_text": bool(others) and before_text != after_text,
                "outcome_heard_in_speeches": bool(heard), "after": after_text, "label": label, "label_reason": why,
                "provenance": {
                    "source": "sp", "author_kind": "human", "model_written": False,
                    "field_origins": {"before": "source text", "after": "source text", "amendments": "Python extraction of source text",
                                      "speeches": "source text, names replaced by Python",
                                      "label": "Python, from the recorded decision and the text difference"},
                    "license": LICENSE, "license_line": LINE, "license_url": cfg["license_url"],
                    "source_urls": sorted({s["url"] for s in speeches}) + [cfg["prints"][k] for k in ("start", "stage2", "final")] + stage["lists"],
                    "proposers": {a.label: proposer(a.sponsor, got["people"], cfg) for a in mine},
                    "outcome_lines_cut": cut_lines, "identifying_lines_cut": cut_people, "outcome_phrases_left": heard,
                    "date_read": date_read, "document_id": cfg["document_id"]}})
    return rows, dict(skipped)


def learn(names, stages, texts):
    """Register every speaker, sponsor and seat, then the given names, then what the recogniser finds."""
    everyone = []
    for got in stages:
        ids = {p["name"]: i for i, p in got["people"].items()}
        for i, p in got["people"].items():
            names.person(p["name"], "speaker", i)
            everyone.append(p["name"])
            if p["seat"]:
                names.seat(p["seat"])
        for a in got["amendments"].values():
            names.person(a.sponsor, "sponsor", ids.get(a.sponsor))
            everyone.append(a.sponsor)
    for name in dict.fromkeys(everyone):
        given = name.split()[0]
        if given not in names.common and given.lower() not in names.not_people:
            names.alias(given, name)
    for text in texts:
        names.learn_seats(text)
    nlp, found = load_recogniser(), collections.Counter()
    for text in texts if nlp else []:
        found.update(n for n in names.candidates(text, nlp) if n not in names.seats)
    for name in sorted(found, key=lambda n: -len(n.split())):
        names.person(name, "recogniser")
    for text in texts:
        names.learn_titled(text)
    return bool(nlp), found


def pdf(data):
    import fitz
    return fitz.open(stream=data, filetype="pdf")


def spans(document):
    return [[(s["origin"][0], s["origin"][1], s["size"], s["font"], s["text"]) for b in page.get_text("dict")["blocks"]
             for line in b.get("lines", []) for s in line["spans"]] for page in document]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", required=True, help="the bill's data folder, holding config.json and cache/")
    parser.add_argument("--network", action="store_true", help="fetch what the cache lacks")
    parser.add_argument("--extra-names", type=pathlib.Path, help="names found by hand (JSON), never in git")
    args = parser.parse_args()
    data = pathlib.Path(args.data)
    cfg = json.loads((data / "config.json").read_text(encoding="utf-8"))
    cache = Cache(data / "cache", offline=not args.network, pause=2.0)
    prints = {k: parse_sp.Print(spans(pdf(cache.get(u))), cfg["first_words"]) for k, u in cfg["prints"].items()}
    stages = []
    for n, stage in enumerate(cfg["stages"]):
        listed = {}
        for url in stage["lists"]:      # a later list prints an altered amendment as it was put
            listed.update(parse_sp.read_list([p.get_text() for p in pdf(cache.get(url))]))
        listed = {k: Amendment(k, v["sponsor"], v["text"]) for k, v in listed.items()}
        pages = [(r["url"], r["date"], cache.get(r["url"]).decode("utf-8")) for r in stage["report"]]
        groups, decisions, divisions, people = parse_sp.read_report(pages, list(listed))
        stages.append({"amendments": listed, "groups": groups, "decisions": decisions, "divisions": divisions, "people": people,
                       "before": prints["start" if n == 0 else "stage2"], "after": prints["stage2" if n == 0 else "final"],
                       "final": prints["final"] if n == 0 else None})
    rules = json.loads((HERE / "pseudonym_rules.json").read_text(encoding="utf-8"))
    rules["offices"] = OFFICES + rules["offices"]
    extra = args.extra_names or data / "extra_names.json"
    names = Names(rules, json.loads(extra.read_text(encoding="utf-8")) if extra.exists() else None)
    had, found = learn(names, stages, [p for s in stages for g in s["groups"] for x in g["speeches"] for p in x["paragraphs"]])
    ministers = {i for s in stages for i, p in s["people"].items() if MINISTER.match(p["office"])}
    for s in stages:                    # a minister printed once without the office is still a minister
        for i, p in s["people"].items():
            if i in ministers:
                p["office"] = "The Minister"
        for other in stages:            # a member who spoke at one stage only
            for i, p in other["people"].items():
                s["people"].setdefault(i, p)
    read = max(r["fetched_utc"][:10] for r in cache.index.values())
    rows, skipped, raw = [], {}, {}
    for stage, got in zip(cfg["stages"], stages):
        more, skipped[stage["stage"]] = build_stage(cfg, stage, got, names, ministers, read)
        rows += more
        # Every decided amendment, whether or not a row could be made of it.
        raw[stage["stage"]] = {k: dict(v) for k, v in sorted(_by_proposer(got, cfg).items())}
    changes = bt.mark_changes(rows)
    refused = [(r["id"], why) for r in rows if (why := check_provenance.reasons(r))]
    if refused:
        raise SystemExit(f"{len(refused)} rows refused by the provenance check: {refused[:3]}")
    usable = [r for r in rows if bt.is_proposal(r)]
    by = lambda rs: {"rows": len(rs), "labels": dict(collections.Counter(r["label"] for r in rs)),  # noqa: E731
                     "government_or_not": build_lords.government_guess(rs), "proposer_and_label": bt.proposer_table(rs),
                     "per_proposer_leave_one_out": leave_one_out(rs)}
    report = {
        "rows": len(rows), "changes": changes,
        "labels_by_stage": {s["stage"]: dict(collections.Counter(r["label"] for r in rows if r["stage"] == s["stage"])) for s in cfg["stages"]},
        "questions": dict(collections.Counter(r["question"] for r in rows)),
        "uncertain_reasons": dict(collections.Counter(r["label_reason"].split(":")[0] for r in rows if r["label"] == "uncertain")),
        "usable": by(usable), "usable_without_mixed_rows": by(unmixed(usable)), "usable_by_stage": {s["stage"]: by([r for r in usable if r["stage"] == s["stage"]]) for s in cfg["stages"]},
        "decided_amendments_by_proposer": raw, "richness_all_rows": richness(rows),
        "richness_of_debates": richness([r for r in rows if r["speech_link"].startswith("the question")]),
        "amendments_without_a_row": skipped, "divisions": sum(len(s["divisions"]) for s in stages),
        "margin_numbers_that_disagree": {k: p.bad_lines for k, p in prints.items()},
        "name_recogniser": had, "lines_cut": sum(len(r["provenance"]["outcome_lines_cut"]) for r in rows)}
    (data / "triplets.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8", newline="\n")
    (data / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    (data / "name_map.json").write_text(json.dumps(dict(names.table(), recogniser_found=dict(found)), ensure_ascii=False, indent=1), encoding="utf-8")
    (data / "dataset_card.json").write_text(json.dumps(dict(
        bt.CARD, dataset=cfg["dataset"], document_id=cfg["document_id"], source="sp", license=LICENSE, license_line=LINE,
        license_url=cfg["license_url"], license_excludes="personal data, corporate identity and logos, third-party rights; not for "
        "party political purposes or advertising endorsement, and nothing may suggest official status or endorsement",
        known_limits={"proposer_and_label": report["usable"], "people": bt.LIMITS["people"], "training": UNREAD}), indent=1), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=1))


def _by_proposer(got, cfg):
    out = {}
    for label, words in got["decisions"].items():
        if label in got["amendments"]:
            who = proposer(got["amendments"][label].sponsor, got["people"], cfg)
            out.setdefault(who, collections.Counter())["; ".join(words)] += 1
    return out


if __name__ == "__main__":
    main()
