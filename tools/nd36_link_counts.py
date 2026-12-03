#!/usr/bin/env python3
"""Read-only link counter for the dev36 negotiation advice (operator orders G-1341 and G-1343, D-1305).

The coherent position block (benchmark/baselines/neg_position_block_coherent.json, texts `own` and `no_own`; the
pinned neg_position_block.json is unchanged) asks the model to put,
in each proposal's "reasons", one of its own POS- ids on that proposal and the PAR- id of the passage of the
proposal's article its advice rests on. This tool counts, over one saved answers file
(neg_advisor.py answers, schema neg-advisor-answers-v1) and the prompts file it was made from
(neg-advisor-prompts-v1, whose prompts carry each item), how often the answered pieces do so. Counts only: no id,
label, quote or text of an item or reply is printed or written.

Per answered piece (an entry in a row's reply "proposals"), by group (system_advice, b1):
  - article_derived: the piece's article is found by Python from the proposal id, as the item's own structure
    places it (the article whose proposal list holds that id; neg_position_checks.proposals_of). This is Python's
    reading, labelled article_source python_item_structure, never the model's.
  - own_available: the advised party has a position applicable to the proposal (neg_position_checks.own_positions,
    the plan's applicable rule: a position naming the proposal, else one on its whole article).
  - own_pos_cited: at least one of those own applicable POS- ids is in the piece's reasons.
  - article_par_cited: at least one passage of the piece's article (its paragraphs, and document layer entries
    placed on that article) is in the reasons.
  - all_three: own_pos_cited, article_par_cited and article_derived together (only possible when own_available).
  - par_and_article_no_own: for a piece with no own position, article_par_cited and article_derived together.
  - other_article_passage_pieces / other_article_passage_ids: passages of ANOTHER article cited, counted and
    flagged, never removed. unplaced_passage_ids: passages placed on no article (a layer entry outside articles).
  - no_reasons: pieces with an empty reasons list.
Rows: advice rows, answered rows (a reply read), unanswered rows.

Reading check (NEG-READING-A style): before any figure, the known sample built here (one invented item, its
prompts and answers in the saved form) is counted with the same code and compared with the declared counts
(SAMPLE_EXPECTED). Any difference stops with exit EXIT_READING and no figures. A prompts file whose SHA-256 is
not the answers file's prompts_sha256 is refused (EXIT_INPUT).

    py -3.12 -X utf8 tools/nd36_link_counts.py --prompts PROMPTS.json --answers ANSWERS.json [--out FILE]

--out must lie outside the repository (neg_advisor.outside_repository). Nothing is written otherwise.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for _p in (str(ROOT / "benchmark" / "baselines"),):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import neg_position_checks as npc  # noqa: E402

SCHEMA = "nd36-link-counts-v1"
PROMPTS_SCHEMA = "neg-advisor-prompts-v1"
ANSWERS_SCHEMA = "neg-advisor-answers-v1"
ARTICLE_SOURCE = "python_item_structure"
EXIT_INPUT = 2
EXIT_READING = 5
PIECE_KEYS = ("pieces", "article_derived", "article_not_derived", "own_available", "own_pos_cited",
              "article_par_cited", "all_three", "par_and_article_no_own", "other_article_passage_pieces",
              "other_article_passage_ids", "unplaced_passage_ids", "no_reasons")
ROW_KEYS = ("advice_rows", "answered_rows", "unanswered_rows")


# ---------------------------------------------------------------------------
# the structure, by Python


def article_of(item):
    """{proposal id: (article id, number)} from the item's own structure (Python's reading)."""
    return {pid: (art, n) for pid, art, n in npc.proposals_of(item)}


def passages_by_article(item):
    """({article id: passage ids}, passage ids placed on no article). A passage is a paragraph of an article or a
    document layer entry (neg_advisor.item_ids); a layer entry belongs to the article it names."""
    arts = {a["id"]: {p["id"] for p in a.get("paragraphs") or []} for a in item.get("articles") or []}
    unplaced = set()
    for e in item.get("layers") or []:
        if e.get("article") in arts:
            arts[e["article"]].add(e["id"])
        else:
            unplaced.add(e["id"])
    return arts, unplaced


def own_ids(item, art, n):
    return {p["id"] for p in npc.own_positions(item, art, n)}


# ---------------------------------------------------------------------------
# the counts


def _zero():
    return dict({k: 0 for k in ROW_KEYS}, **{k: 0 for k in PIECE_KEYS})


def count_piece(c, item, pid, entry, where, passages, unplaced):
    reasons = [str(r) for r in entry.get("reasons") or []]
    c["pieces"] += 1
    if not reasons:
        c["no_reasons"] += 1
    if pid not in where:
        c["article_not_derived"] += 1
        return
    art, n = where[pid]
    c["article_derived"] += 1
    own = own_ids(item, art, n)
    pos_hit = bool(own & set(reasons))
    par_hit = bool(passages.get(art, set()) & set(reasons))
    others = {r for r in reasons for a, ids in passages.items() if a != art and r in ids}
    c["own_available"] += int(bool(own))
    c["own_pos_cited"] += int(pos_hit)
    c["article_par_cited"] += int(par_hit)
    c["all_three"] += int(pos_hit and par_hit)
    c["par_and_article_no_own"] += int(not own and par_hit)
    c["other_article_passage_pieces"] += int(bool(others))
    c["other_article_passage_ids"] += len([r for r in reasons if r in others])
    c["unplaced_passage_ids"] += len([r for r in reasons if r in unplaced])


def counts(prompts_value, answers_value):
    """{group: counts} over the answers' advice rows, each read against its prompt's item."""
    by_id = {p["prompt_id"]: p for p in prompts_value.get("prompts") or []}
    out = {}
    for row in answers_value.get("rows") or []:
        if row.get("form") != "advice":
            continue
        prompt = by_id.get(row.get("prompt_id"))
        if prompt is None:
            raise ValueError("an answers row names a prompt the prompts file does not hold")
        item = prompt["item"]
        if item.get("game"):
            continue
        c = out.setdefault(row.get("group") or "unknown", _zero())
        c["advice_rows"] += 1
        reply = row.get("reply")
        if not isinstance(reply, dict) or not isinstance(reply.get("proposals"), dict):
            c["unanswered_rows"] += 1
            continue
        c["answered_rows"] += 1
        where = article_of(item)
        passages, unplaced = passages_by_article(item)
        for pid, entry in sorted(reply["proposals"].items()):
            count_piece(c, item, pid, entry, where, passages, unplaced)
    return {g: out[g] for g in sorted(out)}


# ---------------------------------------------------------------------------
# the known sample (NEG-READING-A style): read first, a wrong count stops with no figures


def sample_item():
    """One invented item: ALPHA advised, two articles, a layer on A2 and one outside the articles."""
    return {
        "schema": "neg-advisor-item-v1", "item_id": "sample-1", "process": "an invented process", "round": 2,
        "persona": {"id": "ALPHA", "kind": "single", "red_lines": []},
        "parties": [{"id": "ALPHA", "kind": "single"}, {"id": "BETA", "kind": "single"}],
        "articles": [
            {"id": "A1", "title": "First", "paragraphs": [{"id": "PAR-1", "text": "x"}, {"id": "PAR-2", "text": "y"}],
             "proposals": [{"id": "P-A1-1", "text": "p"}, {"id": "P-A1-2", "text": "q"}]},
            {"id": "A2", "title": "Second", "paragraphs": [{"id": "PAR-3", "text": "z"}],
             "proposals": [{"id": "P-A2-1", "text": "r"}]}],
        "layers": [{"id": "PAR-9", "article": "A2", "text": "a note"}, {"id": "PAR-8", "article": None, "text": "n"}],
        "positions": [
            {"id": "POS-1", "party": "ALPHA", "round": 1, "article": "A1", "proposal": 1, "quote": "a"},
            {"id": "POS-2", "party": "BETA", "round": 1, "article": "A1", "proposal": 2, "quote": "b"},
            {"id": "POS-3", "party": "ALPHA", "round": 2, "article": "A2", "proposal": None, "quote": "c"}],
        "round_index": [], "previous_index": [], "trades_on_record": []}


def sample_files():
    """(prompts value, answers value) of the sample in the saved forms."""
    item = sample_item()
    prompts = {"schema": PROMPTS_SCHEMA, "prompts": [
        {"prompt_id": "a0001", "group": "system_advice", "form": "advice", "item_id": "sample-1", "item": item},
        {"prompt_id": "a0002", "group": "b1", "form": "advice", "item_id": "sample-1", "item": item},
        {"prompt_id": "a0003", "group": "b1", "form": "advice", "item_id": "sample-1", "item": item}]}
    system = {"proposals": {
        # own POS-1 and its article's PAR-1: all three
        "P-A1-1": {"id": "P-A1-1", "reasons": ["POS-1", "PAR-1"]},
        # no own position; its article's PAR-2 and PAR-3 of A2 (flagged); BETA's POS-2 is not own
        "P-A1-2": {"id": "P-A1-2", "reasons": ["POS-2", "PAR-2", "PAR-3"]},
        # own POS-3 (whole article), the A2 layer PAR-9 and the unplaced PAR-8
        "P-A2-1": {"id": "P-A2-1", "reasons": ["POS-3", "PAR-9", "PAR-8"]}}}
    b1 = {"proposals": {
        # own POS-1 but only another article's passage
        "P-A1-1": {"id": "P-A1-1", "reasons": ["POS-1", "PAR-3"]},
        "P-A1-2": {"id": "P-A1-2", "reasons": []},
        "P-A2-1": {"id": "P-A2-1", "reasons": ["PAR-3"]}}}
    answers = {"schema": ANSWERS_SCHEMA, "rows": [
        {"prompt_id": "a0001", "group": "system_advice", "form": "advice", "item_id": "sample-1", "reply": system},
        {"prompt_id": "a0002", "group": "b1", "form": "advice", "item_id": "sample-1", "reply": b1},
        {"prompt_id": "a0003", "group": "b1", "form": "advice", "item_id": "sample-1", "reply": None}]}
    return prompts, answers


SAMPLE_EXPECTED = {
    "b1": {"advice_rows": 2, "answered_rows": 1, "unanswered_rows": 1, "pieces": 3, "article_derived": 3,
           "article_not_derived": 0, "own_available": 2, "own_pos_cited": 1, "article_par_cited": 1, "all_three": 0,
           "par_and_article_no_own": 0, "other_article_passage_pieces": 1, "other_article_passage_ids": 1,
           "unplaced_passage_ids": 0, "no_reasons": 1},
    "system_advice": {"advice_rows": 1, "answered_rows": 1, "unanswered_rows": 0, "pieces": 3, "article_derived": 3,
                      "article_not_derived": 0, "own_available": 2, "own_pos_cited": 2, "article_par_cited": 3,
                      "all_three": 2, "par_and_article_no_own": 1, "other_article_passage_pieces": 1,
                      "other_article_passage_ids": 1, "unplaced_passage_ids": 1, "no_reasons": 0}}


def reading_check(expected=None):
    """The names of the sample counts that differ from the declared ones (empty when the reading holds)."""
    expected = SAMPLE_EXPECTED if expected is None else expected
    try:
        got = counts(*sample_files())
    except Exception as exc:  # a reading that raises on the known sample is a reading fault
        return ["raised: %s" % type(exc).__name__]
    bad = sorted(set(got) ^ set(expected))
    for g in sorted(set(got) & set(expected)):
        bad.extend("%s.%s" % (g, k) for k in sorted(set(got[g]) | set(expected[g])) if got[g].get(k) != expected[g].get(k))
    return bad


# ---------------------------------------------------------------------------


def _load(path, schema):
    data = Path(path).read_bytes()
    value = json.loads(data.decode("utf-8"))
    if not isinstance(value, dict) or value.get("schema") != schema:
        raise ValueError("not a %s file" % schema)
    return value, hashlib.sha256(data).hexdigest()


def report(prompts_path, answers_path):
    prompts_value, prompts_sha = _load(prompts_path, PROMPTS_SCHEMA)
    answers_value, answers_sha = _load(answers_path, ANSWERS_SCHEMA)
    if answers_value.get("prompts_sha256") != prompts_sha:
        raise ValueError("the answers file was not made from this prompts file (prompts_sha256 differs)")
    return {"schema": SCHEMA, "article_source": ARTICLE_SOURCE, "prompts_sha256": prompts_sha,
            "answers_sha256": answers_sha, "reading_check": "passed", "counts": counts(prompts_value, answers_value)}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], allow_abbrev=False)
    parser.add_argument("--prompts", required=True, type=Path)
    parser.add_argument("--answers", required=True, type=Path)
    parser.add_argument("--out", type=Path, default=None)
    args = parser.parse_args(argv)
    bad = reading_check()
    if bad:
        print("nd36_link_counts: reading check failed on the known sample (%d counts differ); no figures" % len(bad))
        return EXIT_READING
    try:
        out = None
        if args.out is not None:
            import neg_advisor as na
            out = na.outside_repository(args.out)
        result = report(args.prompts, args.answers)
    except (ValueError, KeyError, OSError) as exc:
        print("nd36_link_counts: refused: %s" % (exc if isinstance(exc, ValueError) else type(exc).__name__))
        return EXIT_INPUT
    text = json.dumps(result, indent=1, sort_keys=True)
    if out is not None:
        out.write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
