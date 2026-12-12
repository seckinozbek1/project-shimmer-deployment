#!/usr/bin/env python3
"""The jury of open models over saved replies to the held-out documents: what it is asked, and the figures of what it answered.

    py -3.12 -X utf8 tools/output_quality_jury.py score   --replies R.jsonl --verdicts V.jsonl [--ratings OPERATOR.json] --out J.json
    py -3.12 -X utf8 tools/output_quality_jury.py compare --before J.json --after J.json --out C.json
    py -3.12 -X utf8 tools/output_quality_jury.py pairs   --before R.jsonl --after R.jsonl --verdicts V.jsonl --out P.json

The models run on a rented machine (tools/runpod_jobs/rp_jury.py). The jury never sees a reply to the training set: its
verdicts choose, weight or correct no training data. It is told no model, run or document id. A verdict is the model's
own probability of yes against no as the first word of its answer, no threshold tuned; one that puts under half its
probability on either word has not answered. The jury says yes when every juror does. Up to 20 more prompts show a reply with
another document's reason: each juror's share of yes to them is reported (none belongs). A missing verdict, or one given to
another text, stops the figures. `--ratings` is tools/output_quality_page.py's record of the operator's answers: his first
pass alone (D-1488); a review layer's approved items never enter the agreement, --approved-layer is refused here.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import output_quality_page as page  # noqa: E402
import output_quality_review as review  # noqa: E402
import output_quality_set as oqs  # noqa: E402
import tier0_guidelines as guidelines  # noqa: E402

SCHEMA = "output-quality-jury-report-v1"
CONTROLS = 20
OF_REASONS = ("reason_belongs", "reason_logical")       # no, unasked, where a reply gives no reason
ENOUGH = 0.4                                            # the kappa under which a question is not measured
ASKED = ("place", "reasonable", "makes_sense", "reason_belongs", "reason_logical")
NO_RATINGS = "no operator ratings in the jury's form: kappa not computable"


def form():
    """The jury's form: the real set's, read now, also while a dry run reads a made-up set (output_quality_dummy.py)."""
    return json.loads((oqs.REAL_HOME / "jury.json").read_text(encoding="utf-8"))


def shown(f, card):
    """One reply as a juror reads it: what the operator's page shows, in plain text."""
    marks = {"keep": "%s", "del": "[-%s-]", "ins": "{+%s+}"}
    lines = [f["document"] + ":", "".join(marks[k] % t for k, t in card["segments"]), "", f["said"] + ":"]
    if card["unchanged"]:
        lines.append(f["unchanged_said"])
    for n, c in enumerate(card["changes"], 1):
        lines.append('%s %d: "%s" -> "%s"' % (f["change"], n, c["old"], c["new"]))
        if not c["placed"]:
            lines.append(f["no_place"])
        if c["unsaid"]:
            lines.append(f["unsaid"])
        elif c["reasons"]:
            lines.append(f["reason"] + " " + " ".join(c["reasons"]))
        elif not card["loose"]:
            lines.append(f["no_reason"])
    return "\n".join([*lines, *(f["reason"] + " " + t for t in card["loose"]), *(f["remark"] + " " + t for t in card["notes"])])


def held(replies):
    """The held-out documents these replies are to: the test set, the second batch, or both, each batch whole. A reply to
    a training document is left out here, so nothing the jury says reaches it."""
    batches = [oqs.documents(s) for s in oqs.HELD_OUT]
    if set(replies) - {d["id"] for d in oqs.documents() + batches[1]}:
        raise ValueError("a reply to no document of the set")
    return [d for docs in batches if set(replies) & {d["id"] for d in docs} for d in docs]


def cards(replies):
    return {d["id"]: page.card(d, replies.get(d["id"])) for d in held(replies)}


def row(i, user, answers, **kw):
    guidelines.refuse_rules(user, "judge")       # D-1497: the judges never see the learned rules
    return dict(kw, id=i, user=user, user_sha256=oqs.sha(user), answers=answers)


def prompts(replies):
    """One prompt per reply and question. A reply that cannot be read is asked nothing."""
    f, out = form(), []
    for i, c in cards(replies).items():
        if c["unreadable"]:
            continue
        for q in ["unchanged"] if c["unchanged"] else [q for q in ASKED if q not in OF_REASONS or page.says_why(c)]:
            question = f["unchanged_question"] if q == "unchanged" else f["questions"][q]
            out.append(row("%s.%s" % (i, q), "\n\n".join([f["intro"], shown(f, c), question + " " + f["answer"]]), ["yes", "no"]))
    return out


def controls(replies):
    """Up to CONTROLS replies shown with another document's reason in the place of their own: does it belong? No. A
    juror that says yes to these says yes to anything."""
    f, out = form(), []
    seen = [c for c in cards(replies).values() if not c["unreadable"] and any(x["reasons"] for x in c["changes"])]
    for c, other in list(zip(seen, seen[1:] + seen[:1]))[:CONTROLS]:
        given = next(x["reasons"] for x in other["changes"] if x["reasons"])
        if c is other or any(given == x["reasons"] for x in c["changes"]):
            continue
        swapped = dict(c, changes=[dict(x, reasons=given, unsaid=False) for x in c["changes"]], loose=[], notes=[])
        out.append(row(c["id"] + ".control", "\n\n".join([f["intro"], shown(f, swapped), f["questions"]["reason_belongs"] + " " + f["answer"]]),
                       ["yes", "no"]))
    return out


def pair_prompts(before, after):
    """Two prompts per document, the two runs' replies in both orders. Not asked where one cannot be read or where the
    two read the same."""
    f, out, a, b = form(), [], cards(before), cards(after)
    if set(a) != set(b):
        raise ValueError("the two runs are not over the same documents")
    for i in a:
        texts = {"before": shown(f, a[i]), "after": shown(f, b[i])}
        if a[i]["unreadable"] or b[i]["unreadable"] or texts["before"] == texts["after"]:
            continue
        for n, order in enumerate((("before", "after"), ("after", "before")), 1):
            user = "\n\n".join([f["pair_intro"], "REVIEW A\n" + texts[order[0]], "REVIEW B\n" + texts[order[1]], f["pair_question"]])
            out.append(row("%s.pair%d" % (i, n), user, ["A", "B"], order=list(order)))
    return out


def read_verdicts(asked, rows):
    """{juror: {prompt id: the answer, or None where it gave none}}, one verdict of every juror on every prompt. A run's
    rows may hold the verdicts on other prompts too: the five questions and the pairs travel in one file."""
    want, out, jurors = {p["id"]: p for p in asked}, {}, {r["juror"] for r in rows}
    for r in rows:
        p, mine = want.get(r["prompt"]), out.setdefault(r["juror"], {})
        if p is None:
            continue
        if r["user_sha256"] != p["user_sha256"] or r["prompt"] in mine:
            raise ValueError("a verdict on another text, or given twice")
        mine[r["prompt"]] = r["text"] if r["text"] in p["answers"] else None
    if len(jurors) < 2 or any(set(m) != set(want) for m in out.values()):
        raise ValueError("a verdict is missing, or there is one juror only")
    return out


def all_yes(votes):
    return int(all(v == "yes" for v in votes))


def kappa(pairs):
    """Cohen's kappa of [(a, b)]; None where one answer is all there is, since chance then explains everything."""
    n = len(pairs)
    if not n:
        return None
    a, b = sum(x for x, _ in pairs) / n, sum(y for _, y in pairs) / n
    chance = a * b + (1 - a) * (1 - b)
    return None if chance == 1 else (sum(x == y for x, y in pairs) / n - chance) / (1 - chance)


def agreement(said, ratings):
    """{question: n, agreed, kappa} of one side's answers ({prompt id: 1 | 0}) and the operator's."""
    out = {}
    for q in (*ASKED, "unchanged"):
        pairs = [(said[i + "." + q], int(r[q])) for i, r in sorted(ratings.items())
                 if type(r.get(q)) is bool and said.get(i + "." + q) is not None]
        k = kappa(pairs)
        out[q] = {"n": len(pairs), "agreed": sum(x == y for x, y in pairs), "kappa": k, "measured": k is not None and k >= ENOUGH}
    return out


def share(values):
    got = [v for v in values if v is not None]
    return sum(got) / len(got) if got else None


def score(replies, rows, ratings=None):
    """Per question the jury's and each juror's share of yes over the whole held-out set. A reply that cannot be read is no on
    every question; one that changed nothing is yes on all five where nothing was wrong, else no (the pre-registration).
    `ratings`: his first pass alone; anything a review layer marked is refused (D-1488)."""
    if ratings is not None:
        review.first_pass_only(ratings)
    asked = prompts(replies)
    votes, control = (read_verdicts(x, rows) for x in (asked, controls(replies)))
    keys = oqs.key(held(replies))
    jury = {p["id"]: all_yes([m[p["id"]] for m in votes.values()]) for p in asked}
    sides = {"jury": jury, **{j: {i: None if v is None else int(v == "yes") for i, v in m.items()} for j, m in votes.items()}}
    seen = cards(replies)

    def value(said, i, c, q):
        if c["unreadable"]:
            return 0
        if c["unchanged"]:
            return int(keys[i] == []) if i in keys else None
        return said.get(i + "." + q) or 0
    docs = {s: {i: {q: value(said, i, c, q) for q in ASKED} for i, c in seen.items()} for s, said in sides.items()}
    return {"schema": SCHEMA, "jurors": sorted(votes), "documents": sorted(seen), "rows": docs["jury"],
            "juror_rows": {j: docs[j] for j in votes},
            "unreadable": sorted(i for i, c in seen.items() if c["unreadable"]),
            "unchanged": sorted(i for i, c in seen.items() if c["unchanged"]),
            "shares": {s: {q: share([r[q] for r in d.values()]) for q in ASKED} for s, d in docs.items()},
            "unchanged_right": {s: sum(v or 0 for i, v in said.items() if i.endswith(".unchanged")) for s, said in sides.items()},
            "no_answer": {j: sorted(i for i, v in m.items() if v is None) for j, m in votes.items()},
            "control": {j: {"n": len(m), "yes": share([int(v == "yes") for v in m.values()])} for j, m in control.items()},
            "jurors_agree": {"n": len(asked), "same": sum(len({m[p["id"]] for m in votes.values()}) == 1 for p in asked)},
            "with_the_operator": None if ratings is None else {s: agreement(said, ratings) for s, said in sides.items()}}


def compare(before, after):
    for r in (before, after):
        if r.get("schema") != SCHEMA:
            raise ValueError("not the jury's report")
    if before["documents"] != after["documents"] or before["jurors"] != after["jurors"]:
        raise ValueError("the two reports are not of the same documents and jurors")
    out = {q: oqs.paired(*({i: r["rows"][i][q] for i in r["documents"]} for r in (before, after))) for q in ASKED}
    # Each juror alone, beside the jury (the pre-registration, section 4: a juror that also wrote training reasons is
    # read apart, and the other juror's figure is the main reading of "does the reason belong").
    for j in before["jurors"]:
        for q in ASKED:
            out["%s, %s alone" % (q, j)] = oqs.paired(*({i: r["juror_rows"][j][i][q] for i in r["documents"]} for r in (before, after)))
    return out


def pairs(before, after, rows):
    """Which run the jury prefers per document: a juror has a preference only where both orders give the same run, the jury
    only where every juror has the same one. One reply that cannot be read loses; all else is a tie."""
    asked = pair_prompts(before, after)
    votes, of = read_verdicts(asked, rows), {p["id"]: p for p in asked}

    def picked(m, i):
        runs = {of[k]["order"]["AB".index(m[k])] if m[k] else None for k in ("%s.pair1" % i, "%s.pair2" % i)}
        return runs.pop() if len(runs) == 1 else None
    a, b, out = cards(before), cards(after), {}
    for i in a:
        if a[i]["unreadable"] != b[i]["unreadable"]:
            out[i] = "after" if a[i]["unreadable"] else "before"
        elif i + ".pair1" not in of:
            out[i] = "tie"
        else:
            each = {picked(m, i) for m in votes.values()}
            out[i] = (each.pop() or "tie") if len(each) == 1 else "tie"
    count = {w: sum(v == w for v in out.values()) for w in ("before", "after", "tie")}
    return {"documents": out, "count": count, "sign_test_p": oqs.sign_test(count["after"], count["before"])}


def jsonl(path):
    return [json.loads(x) for x in Path(path).read_text(encoding="utf-8").splitlines() if x.strip()]


def replies_of(path):
    """{id: text} of a replies file. Refused when any row is marked meaning_filtered (D-1537): the meaning check's filtered
    outputs are never judged, so no jury figure is ever computed on them."""
    rows = jsonl(path)
    marked = [r.get("id") for r in rows if r.get("meaning_filtered")]
    if marked:
        raise review.Refused("refused: %d replies are meaning_filtered outputs (%s); the jury never judges them" % (
            len(marked), ", ".join(map(str, marked[:3]))))
    return {r["id"]: r["text"] for r in rows}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = p.add_subparsers(dest="what", required=True)
    for name, need in (("score", ("replies", "verdicts")), ("compare", ("before", "after")), ("pairs", ("before", "after", "verdicts"))):
        s = sub.add_parser(name)
        for x in (*need, "out"):
            s.add_argument("--" + x, type=Path, required=True)
        if name == "score":
            s.add_argument("--ratings", type=Path)
            s.add_argument("--approved-layer", type=Path, action="append", default=[],
                           help="refused: the agreement with the jury reads his first pass alone (D-1488)")
    a = p.parse_args(argv)
    if a.out.exists():
        print("refused: the output file exists")
        return 2
    if a.what == "score":
        if a.approved_layer:
            print("refused: the agreement with the jury reads his first pass alone, never an approved layer (D-1488)")
            return 2
        ratings = json.loads(a.ratings.read_text(encoding="utf-8")).get("ratings") if a.ratings else None
        if ratings is None:
            # The v2 page writes ratings_test_only (one verdict per change), never the jury's five questions per document;
            # no mapping between the two is made up here.
            print(NO_RATINGS)
        try:
            value = score(replies_of(a.replies), jsonl(a.verdicts), ratings)
        except review.Refused as exc:
            print(exc)
            return 2
        for q in ASKED:
            line = "%s: %s" % (q, ", ".join("%s %.2f" % (s, v[q]) for s, v in value["shares"].items()))
            if ratings is not None:
                k = value["with_the_operator"]["jury"][q]
                line += ", with the operator %d of %d, kappa %s" % (k["agreed"], k["n"], (
                    "none" if k["kappa"] is None else "%.2f" % k["kappa"]) + ("" if k["measured"] else ": not measured"))
            print(line)
        for j, c in value["control"].items():
            print("%s, another document's reason: yes to %s of %d (it belongs to none)" % (
                j, "none asked" if c["yes"] is None else "%.2f" % c["yes"], c["n"]))
    elif a.what == "compare":
        value = compare(*(json.loads(x.read_text(encoding="utf-8")) for x in (a.before, a.after)))
        for q, v in value.items():
            print(oqs.line_of(q, v) if v["n"] else "%s: no document" % q)
    else:
        value = pairs(replies_of(a.before), replies_of(a.after), jsonl(a.verdicts))
        print(value["count"], "sign test p %.4f" % value["sign_test_p"])
    a.out.write_text(json.dumps(value, indent=1) + "\n", encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
