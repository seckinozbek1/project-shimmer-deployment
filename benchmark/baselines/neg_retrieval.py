#!/usr/bin/env python3
"""The retrieval record of the quote-checked Shimmer plus retrieval arm (QSR), negotiation attempt 4 (D-1151;
docs/loop/stages/NEG_DEV_ATTEMPT4_PREREG.md B4).

Per proposal of an advisor item, Python looks up passages from the item's declared structure (NEG-STRUCTURE-A),
never a model, never an embedding, never a word list:

  (a) the earlier draft of the proposal's wording: the round-before version the item carries under
      `earlier_wordings` (neg_advisor.EARLIER_FIELD, put there at build time by `neg_advisor.py build --earlier` from a
      v2 build's own `earlier_wordings` field, D-1018), by proposal id; newest round first (one version is declared);
  (b) the red lines of the party advised on the proposal's article: each of its positions marked RED LINE on that
      article (on the proposal's number or on the whole article), newest round first, and, for a red line whose
      declared source is `earlier_rounds` (red-line rule v2), the passages that source rests on: the advised party's
      positions on record on the same article and proposal in rounds before the red line's own, newest first.

Order: (a) then (b), as declared; a text already taken is not taken twice (one whitespace collapse and NFC, the
quote gate's normalisation). At most `max_passages` (3) a proposal and `max_chars` (1,200) characters a passage: a
longer text is cut after its last sentence end by form (one of . ! ? and their full-width forms, followed by white
space or the end) within the cap (READER-GAPS-A); a text with no such end within the cap is refused on the record
(`refused_no_sentence_end`), never cut mid-sentence. Each passage carries the id `R<proposal id>.<n>`. A proposal
with none shows the declared none text and is counted (`empty`).

    earlier --set <set folder> --out <earlier.json>     a set's builds' earlier wordings, by item id (role S)
    record  --prompts <prompts.json> --out <record.json> the record of every retrieval prompt, ids and counts

`earlier` reads from each build file only its `earlier_wordings` field (texts by proposal id), never a key field.
Files are refused inside the repository. Development, exposed.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

RECORD_SCHEMA = "neg-retrieval-record-v1"
EARLIER_SCHEMA = "neg-earlier-wordings-v1"
EARLIER_FIELD = "earlier_wordings"
SOURCE_EARLIER_ROUNDS = "earlier_rounds"
SENTENCE_END = re.compile(r"[.!?。！？](?=\s|$)")
PASSAGE_ID = "R%s.%d"


def norm(text):
    """The quote gate's one normalisation: Unicode NFC, then runs of white space as one space."""
    return " ".join(unicodedata.normalize("NFC", str(text or "")).split())


def cut(text, max_chars):
    """(text, cut, refused): the text whole when it fits; else up to its last sentence end within the cap; refused
    when no sentence end lies within the cap."""
    text = norm(text)
    if len(text) <= max_chars:
        return text, False, False
    ends = [m.end() for m in SENTENCE_END.finditer(text[:max_chars + 1]) if m.end() <= max_chars]
    if not ends:
        return None, False, True
    return text[:ends[-1]].rstrip(), True, False


def _article_number(pid, item):
    for a in item.get("articles") or []:
        for n, p in enumerate(a["proposals"], 1):
            if p["id"] == pid:
                return a["id"], n
    return None, None


def _applies(position, article, number):
    return position.get("article") == article and position.get("proposal") in (None, number)


def candidates(item, pid):
    """[(kind, label values, text)] of one proposal, in declared order, before caps."""
    import neg_advisor as na
    article, number = _article_number(pid, item)
    if article is None:
        raise ValueError("refused: %s is not a proposal of item %s" % (pid, item.get("item_id")))
    out = []
    earlier = (item.get(EARLIER_FIELD) or {}).get(pid)
    if isinstance(earlier, str) and earlier.strip():
        out.append(("earlier_draft", {"{round}": int(item["round"]) - 1}, earlier))
    persona = item["persona"]
    red = set(persona.get("red_lines") or [])
    mine = [p for p in item.get("positions") or [] if p["party"] == persona["id"]]
    lines = sorted((p for p in mine if p["id"] in red and _applies(p, article, number)),
                   key=lambda p: (-int(p["round"]), p["id"]))
    for p in lines:
        out.append(("red_line", {"{position}": p["id"], "{round}": p["round"]}, p["quote"]))
        if na.red_line_source(persona, p["id"]) == SOURCE_EARLIER_ROUNDS:
            before = sorted((q for q in mine if q["id"] != p["id"] and _applies(q, article, number)
                             and int(q["round"]) < int(p["round"])), key=lambda q: (-int(q["round"]), q["id"]))
            for q in before:
                out.append(("red_line_source", {"{position}": q["id"], "{round}": q["round"]}, q["quote"]))
    return out


def record(item, block):
    """{proposals: {pid: [passage]}, index: {pid: [passage ids]}, counts}; each passage {id, kind, label, text, cut}.
    `block` is the advice config's `retrieval` block (neg_advisor.check_retrieval_block)."""
    import neg_advisor as na
    na.check_retrieval_block(block)
    proposals, counts = {}, {"proposals": 0, "empty": 0, "passages": 0, "cut": 0, "refused_no_sentence_end": 0,
                             "duplicates": 0}
    for pid in na.proposal_ids_in_order(item):
        counts["proposals"] += 1
        taken, seen = [], set()
        for kind, values, text in candidates(item, pid):
            if len(taken) >= block["max_passages"]:
                break
            if norm(text) in seen:
                counts["duplicates"] += 1
                continue
            seen.add(norm(text))
            shown, was_cut, refused = cut(text, block["max_chars"])
            if refused:
                counts["refused_no_sentence_end"] += 1
                continue
            counts["cut"] += was_cut
            taken.append({"id": PASSAGE_ID % (pid, len(taken) + 1), "kind": kind,
                          "label": na._fill(block["labels"][kind], values), "text": shown, "cut": was_cut})
        counts["passages"] += len(taken)
        counts["empty"] += not taken
        proposals[pid] = taken
    return {"schema": RECORD_SCHEMA, "item_id": item.get("item_id"), "proposals": proposals,
            "index": {pid: [p["id"] for p in ps] for pid, ps in proposals.items()}, "counts": counts}


def block_text(block, rec):
    """The RETRIEVED PASSAGES block as the advice prompt shows it."""
    lines = [block["head"]]
    for pid, passages in rec["proposals"].items():
        if not passages:
            lines.append("%s: %s" % (pid, block["none"]))
            continue
        lines.append("%s:" % pid)
        lines.extend("- %s (%s): %s" % (p["id"], p["label"], p["text"]) for p in passages)
    return "\n".join(lines)


def passages_by_id(rec, pid=None):
    """{passage id: text} of one proposal (or of every proposal)."""
    return {p["id"]: p["text"] for k, ps in rec["proposals"].items() if pid is None or k == pid for p in ps}


def earlier_from_build(build):
    """One build's earlier wordings ({proposal id: text}), its `earlier_wordings` field alone, checked."""
    value = build.get(EARLIER_FIELD) or {}
    if not isinstance(value, dict) or not all(isinstance(k, str) and k.startswith("P-") and isinstance(v, str)
                                              and v.strip() for k, v in value.items()):
        raise ValueError("refused: a build's earlier_wordings is {proposal id: text}")
    return {k: value[k] for k in sorted(value)}


def earlier_file(set_dir):
    """{schema, items: {item id: {proposal id: text}}} of every build under <set>/build that carries one."""
    items = {}
    for path in sorted((Path(set_dir) / "build").glob("*/build.json")):
        build = json.loads(path.read_text(encoding="utf-8"))
        wordings = earlier_from_build(build)
        if wordings:
            items[build["item_id"]] = wordings
    return {"schema": EARLIER_SCHEMA, "items": items}


def prompts_record(prompts_path):
    """{schema, items: {item id: record}, counts} over every retrieval prompt of a prompts file."""
    import neg_advisor as na
    value = na.read_file(prompts_path)
    config = value["config"]
    items, totals = {}, {}
    for p in value["prompts"]:
        if p.get("form") == "advice" and na.retrieval_of(config, p["group"]) and not p["item"].get("game"):
            rec = record(p["item"], config["advice"]["retrieval"])
            items[p["item_id"]] = {"index": rec["index"], "counts": rec["counts"]}
            for k, v in rec["counts"].items():
                totals[k] = totals.get(k, 0) + v
    totals["items_all_empty"] = sum(1 for r in items.values() if r["counts"]["empty"] == r["counts"]["proposals"])
    return {"schema": RECORD_SCHEMA, "items": items, "counts": totals}


def main(argv=None):
    import neg_advisor as na
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], allow_abbrev=False)
    sub = parser.add_subparsers(dest="command", required=True)
    e = sub.add_parser("earlier", allow_abbrev=False)
    e.add_argument("--set", required=True, type=Path)
    e.add_argument("--out", required=True, type=Path)
    r = sub.add_parser("record", allow_abbrev=False)
    r.add_argument("--prompts", required=True, type=Path)
    r.add_argument("--out", required=True, type=Path)
    args = parser.parse_args(argv)
    out = na.outside_repository(args.out)
    if args.command == "earlier":
        value = earlier_file(args.set)
        na._write_json(out, value)
        print(json.dumps({"items": len(value["items"]),
                          "wordings": sum(len(v) for v in value["items"].values())}))
    else:
        value = prompts_record(args.prompts)
        na._write_json(out, value)
        print(json.dumps(value["counts"], sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
