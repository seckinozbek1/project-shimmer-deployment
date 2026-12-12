#!/usr/bin/env python3
"""Fixture checks of tools/neg_alike_score.py (lane C of the beta, G-20261211-1325). Invented items and replies only:
no answer key, set, saved reply or score is read. Each rule is executed as it stands, then once more with the rule
taken out, and that second run must fail. The last two run the old scorer, unedited, on an invented item to show the
steps it gives to the system arm alone.

    py -3.12 -X utf8 tools/neg_alike_score_checks.py

Exit 0 every check holds, 1 otherwise.
"""
from __future__ import annotations

import importlib.util
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SEED = "fixture"
GOOD = "The change answers the concern raised in the debate. It keeps the duty on the Board."


def fresh(name="neg_alike_score"):
    """A new copy of the module, so a rule taken out never leaks into the next check."""
    spec = importlib.util.spec_from_file_location(name + "_fixture", HERE / (name + ".py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


# ---- fixtures ---------------------------------------------------------------------------------------------------

BEFORE = "The Board may inspect a harbour once in each year and shall publish its report."
AFTER = "The Board must inspect a harbour twice in each year and shall publish its report."


def items(changed=1, unchanged=3):
    return ([{"id": "c%d" % n, "label": "edit", "before": BEFORE, "after": AFTER,
              "speeches": [{"speaker": "SECRET NAME", "role": "SECRET ROLE", "date": "2026-01-01",
                                   "text": "Once is too little.\n\nSo SECRET WITHDRAWN I sit."}],
              "amendments": [{"number": "SECRET NUMBER", "where": "Line 1", "text": "Leave out may and insert must.",
                              "lead_sponsor": "SECRET SPONSOR", "explanatory_statement": "SECRET STATEMENT"}],
              "decisions": [{"outcome": "SECRET DECISION"}], "outcome_heard_in_speeches": True,
              "provenance": {"outcome_phrases_left": ["secret withdrawn"]}, "label_reason": "SECRET REASON",
              "a_field_added_later": "SECRET LATER"} for n in range(changed)]
            + [{"id": "u%d" % n, "label": "no-change", "before": BEFORE, "after": BEFORE} for n in range(unchanged)])


def edit(text=AFTER, prose=GOOD):
    return "%s\nANSWER: edit\n<text>%s</text>" % (prose, text)


def keep(prose=GOOD):
    return "%s\nANSWER: no change" % prose


def arm(name="A", raws=None, rows=None, **kw):
    base = {"schema": "neg-alike-arm-v1", "arm": name, "model": "m", "model_family": "fam", "retrieval": "off",
            "steps": []}
    return dict(base, rows=rows if rows is not None else [{"id": i, "raw": r} for i, r in (raws or {}).items()], **kw)


def right_arm(name="A", **kw):
    return arm(name, {"c0": edit(), "u0": keep(), "u1": keep(), "u2": keep()}, **kw)


def refused(m, code, fn):
    try:
        fn()
    except m.Refused as exc:
        return exc.code == code
    return False


def verdicts(m, arms, say, readers=("r1", "r2"), rows=None, **kw):
    if rows is None:
        scored, _left, replies = m.read_arms(items(), arms)
        rows = m.blind_pack(scored, replies, SEED)
    return dict({"schema": m.VERDICT_SCHEMA, "instructions_sha256": "0" * 64,
                 "readers": [{"id": r, "family": "other"} for r in readers],
                 "verdicts": [{"row": r["row"], "answer_sha256": r["answer_sha256"], "reader": who,
                               "fits": say(r, who)} for r in rows for who in readers]}, **kw)


def printed(rep, m):
    return "\n".join(m.lines(rep))


# ---- 1. every arm alike -----------------------------------------------------------------------------------------

def check_steps(m):
    """An arm with a step the other lacks is refused and named; the same steps on both are scored."""
    ok = m.report(items(), [right_arm("A", steps=["retry"]), right_arm("B", steps=["retry"])])
    for odd in (["retry", "fill_labels"], ["retry", "retry"]):
        try:
            m.report(items(), [right_arm("A", steps=["retry"]), right_arm("B", steps=odd)])
            return False
        except m.Refused as exc:
            if exc.code != m.EXIT_UNALIKE or ("fill_labels" in odd and "B: fill_labels" not in str(exc)):
                return False
    return set(ok["arms"]) == {"A", "B"}


def check_processed(m):
    """A row that holds a field beside the raw reply, or a reply already read into fields, is refused."""
    filled = arm("B", rows=[{"id": "c0", "raw": edit(), "label_filled": "no change"}])
    parsed = arm("B", rows=[{"id": "c0", "raw": {"answer": "edit"}}])
    silent = dict(right_arm("B"))
    del silent["steps"]
    return (refused(m, m.EXIT_UNALIKE, lambda: m.report(items(), [right_arm(), filled]))
            and refused(m, m.EXIT_UNALIKE, lambda: m.report(items(), [right_arm(), parsed]))
            and refused(m, m.EXIT_INPUT, lambda: m.report(items(), [right_arm(), silent])))


def check_name_blind(m):
    """The same replies score the same whatever the arm is called."""
    rep = m.report(items(), [right_arm("system"), right_arm("B1"), right_arm("cloud")])["arms"]
    keys = ("decision", "edits", "language")
    return all({k: rep[a][k] for k in keys} == {k: rep["B1"][k] for k in keys} for a in rep)


def check_missing_wrong(m):
    """A row an arm does not hold, a blank one and an unreadable one are wrong and counted by reason."""
    d = m.report(items(), [arm("A", {"u0": "", "u1": "Nothing said about an answer."})])["arms"]["A"]["decision"]
    return (d["items"], d["right"], d["answers"]["failure"]) == (4, 0, 4) and \
        d["reasons"] == {"missing": 2, "empty": 1, "no_answer_line": 1}


# ---- 2. language and logic ----------------------------------------------------------------------------------------

BROKEN = {
    "Effect : 's wet: wet wet its wet round wet that limit.": ["repeated_word", "stray_mark"],
    "the Board would be told.": ["starts_small"],
    "It would.": ["too_short"],
    "The Board would be told (and then decide.": ["broken_marks"],
    "The Board would then be told and so": ["no_end_mark"],
    "The Board acts now. The Board acts now. The Board acts now.": ["repeated_sentence"],
    "The Board , too, would be told.": ["stray_mark"],
    "The duty duty duty stays.": ["repeated_word"],
    "": ["no_prose"]}
WHOLE = (GOOD, "Accept the change:\n- The Board keeps its duty,\n  as the Member asked.\n- It costs nothing more.",
         "The duty in section 4.2 stays, e.g. for a harbour.",
         "# Advice\nYes. " + GOOD, "**The reasons**\n" + GOOD + " **It is fair.**")


def check_language(m):
    """Each broken example has exactly its own faults, whole sentences have none."""
    return all(m.language_faults(x) == want for x, want in BROKEN.items()) and not any(m.language_faults(x) for x in WHOLE)


def check_label_lines(m):
    """A label line is no prose in any arm, numbered or not, and still no answer."""
    r = m.read_reply(GOOD + "\nCONFLICT: conflict\n2. STANCE: counter\nQUOTE: \"as it is\"\n3. ANSWER: no change", BEFORE)
    return r["prose"] == GOOD and r["answer"] == m.NO_CHANGE and \
        m.read_reply(GOOD + "\nSTANCE: accept", BEFORE)["why"] == "no_answer_line"


def check_behind_labels(m):
    """What stands behind a label is checked: gibberish is a fault, a copied quote and a short label are not."""
    def faults(line):
        return m.report(items(), [arm("A", {"c0": edit(prose=GOOD + "\n" + line)})])["arms"]["A"]["rows"][0]["language_faults"]
    return (faults("QUOTE: zib zab zob") == ["quote_not_in_record"] and faults('QUOTE: "Once is too little."') == []
            and faults("QUOTE: not sure") == faults("STANCE: not sure") == []
            and faults("STANCE: accept zib zab zob") == ["text_behind_a_label"])


def check_unreadable_prose(m):
    """Good sentences with no readable answer are not well formed; one stock sentence everywhere shows as one prose."""
    rep = m.report(items(), [arm("A", {"c0": GOOD}), right_arm("B")])["arms"]
    return rep["A"]["language"]["well_formed"] == 0 and rep["B"]["language"]["different_proses"] == 1


def check_apart(m):
    """Two arms, one well written and senseless, one broken and sensible: each figure moves alone, and no figure of
    the report joins them."""
    a = right_arm("A")
    bad = "wet wet wet"
    b = arm("B", {"c0": edit(prose=bad), **{"u%d" % n: keep(bad) for n in range(3)}})
    v = verdicts(m, [a, b], lambda r, who: "yes" if bad in r["answer"] else "no")
    rep = m.report(items(), [a, b], verdicts=v, seed=SEED)["arms"]
    blocks = {"decision", "edits", "language", "logic", "rows", "floors", "model", "retrieval"}
    return ((rep["A"]["language"]["share"], rep["A"]["logic"]["share"]) == (1, 0)
            and (rep["B"]["language"]["share"], rep["B"]["logic"]["share"]) == (0, 1)
            and rep["A"]["decision"] == rep["B"]["decision"] and set(rep["A"]) == blocks)


def check_logic_missing(m):
    """No verdicts: the logic figure is printed as missing."""
    return "logic: MISSING" in printed(m.report(items(), [right_arm()]), m)


def check_split(m):
    """One reader's yes against the other's no is no, and is counted as a split."""
    a = right_arm()
    v = verdicts(m, [a], lambda r, who: "yes" if who == "r1" else "no")
    g = m.report(items(), [a], verdicts=v, seed=SEED)["arms"]["A"]["logic"]
    return (g["fits"], g["read"], g["split"]) == (0, 4, 4)


def check_every_reader(m):
    """Verdicts that leave one arm's row to fewer readers are refused, and so is one reader alone."""
    arms = [right_arm("A"), right_arm("B")]
    short = verdicts(m, arms, lambda r, who: "yes")
    short["verdicts"].pop()
    return refused(m, m.EXIT_INPUT, lambda: m.report(items(), arms, verdicts=short, seed=SEED))


def check_one_reader(m):
    a = right_arm()
    one = verdicts(m, [a], lambda r, who: "yes", readers=("r1",))
    return refused(m, m.EXIT_INPUT, lambda: m.report(items(), [a], verdicts=one, seed=SEED))


def check_text_read(m):
    """A verdict on another text than the arm's answer is refused."""
    a = right_arm()
    v = verdicts(m, [a], lambda r, who: "yes")
    v["verdicts"][0]["answer_sha256"] = "1" * 64
    return refused(m, m.EXIT_INPUT, lambda: m.report(items(), [a], verdicts=v, seed=SEED))


def check_blind(m):
    """The readers' rows hold the earlier text, what was said and proposed, and nothing that tells arm or outcome."""
    plain = arm("SECRET ARM", {"c0": keep(), "u0": keep()})
    scored, _left, replies = m.read_arms(items(), [plain])
    rows = m.blind_pack(scored, replies, SEED)
    text = json.dumps(rows)
    return all(x in text for x in (BEFORE, "Once is too little", "Leave out may")) and not any(
        x in text for x in ("SECRET", AFTER, "no-change", "role", "sponsor", "decision", "number")) and \
        all(set(r) == {"row", "before", "record", "answer", "answer_sha256"} for r in rows)


def check_seed(m):
    """The seed makes the row names and the order: another seed gives others, and verdicts under it are refused."""
    a = right_arm()
    scored, _left, replies = m.read_arms(items(), [a])
    packs = [[r["row"] for r in m.blind_pack(scored, replies, "s%d" % n)] for n in range(8)]
    orders = {tuple(r["answer_sha256"] + r["before"] for r in m.blind_pack(scored, replies, "s%d" % n)) for n in range(8)}
    v = verdicts(m, [a], lambda r, who: "yes")
    return len({x for p in packs for x in p}) == 32 and len(orders) > 1 and \
        refused(m, m.EXIT_INPUT, lambda: m.report(items(), [a], verdicts=v, seed="another"))


def check_denominators(m):
    """Two good answers, one unreadable and one missing: every figure is over all four items."""
    raws = {"c0": edit(), "u0": keep(), "c1": GOOD + "\nANSWER: perhaps\n<text>%s</text>" % AFTER}
    a, rows = arm("A", raws), items(2, 2)
    scored, _left, replies = m.read_arms(rows, [a])
    v = verdicts(m, [a], lambda r, who: "yes", rows=m.blind_pack(scored, replies, SEED))
    b = m.report(rows, [a], verdicts=v, seed=SEED)["arms"]["A"]
    d, e, g, t = b["decision"], b["edits"], b["language"], b["logic"]
    return ((d["items"], d["right_share"], d["changed"]["share"], d["unchanged"]["share"]) == (4, 0.5, 0.5, 0.5)
            and (e["changed_items"], e["mean_f1"]) == (2, 0.5) and abs(e["pooled_f1_all_items"] - 2 / 3) < 1e-9
            and (g["items"], g["share"]) == (4, 0.5) and (t["items"], t["share"], t["read"]) == (4, 0.5, 2))


def check_own_family(m):
    """A reader of an arm's own model family is named beside the figure."""
    a = right_arm(model_family="other")
    rep = m.report(items(), [a], verdicts=verdicts(m, [a], lambda r, who: "yes"), seed=SEED)
    return "own model family" in printed(rep, m)


# ---- 3. only what changed ---------------------------------------------------------------------------------------

def check_edit_f1(m):
    """Worked by hand: before to after deletes 2 words and inserts 2. The right text earns 1; one of the two changes
    earns 2*2/(4+2); the right words in the wrong place earn less than the right text; a copy earns 0."""
    def mean(text):
        return m.report(items(1, 0), [arm("A", {"c0": edit(text)})])["arms"]["A"]["edits"]["mean_f1"]
    half = BEFORE.replace("may", "must")
    moved = BEFORE.replace("may inspect a harbour once", "inspect a must harbour twice")
    return (mean(AFTER) == 1 and abs(mean(half) - 2 / 3) < 1e-9 and 0 < mean(moved) < 1 and mean(BEFORE) == 0)


def check_needless(m):
    """Edits to an unchanged clause lower the figure over all items and are counted."""
    a = arm("A", {"c0": edit(), "u0": edit(BEFORE + " Indeed it shall.")})
    e = m.report(items(1, 1), [a])["arms"]["A"]["edits"]
    return e["mean_f1"] == 1 and e["needless_word_edits_on_unchanged_items"] == 3 and \
        abs(e["pooled_f1_all_items"] - 8 / 11) < 1e-9


# ---- 4. the floors ----------------------------------------------------------------------------------------------

def check_copy_floor(m):
    """Copying the input: every unchanged item right, balanced one half, edit F1 nothing, printed with every arm."""
    rep = m.report(items(1, 3), [right_arm()])
    d, text = rep["floor_copy"]["decision"], printed(rep, m)
    return (d["right_share"], d["balanced"], rep["floor_copy"]["edits"]["mean_f1"]) == (0.75, 0.5, 0) and \
        'FLOOR, always answering "no change" (the input copied): balanced 0.500, edit F1 0.000 (right 3 of 4)' in text \
        and rep["arms"]["A"]["floors"]["copy"]["gain"]["balanced"] == 0.5


def check_edit_floor(m):
    """An arm that edits everything by one word gains nothing over always edit, however the set is mixed, and its
    plain share is printed beside the better floor's, after the leading figures."""
    rows = items(9, 1)
    rep = m.report(rows, [arm("A", {r["id"]: edit(r["before"] + " zib") for r in rows})])
    text, f = printed(rep, m), rep["arms"]["A"]["floors"]
    return (set(f["always_edit"]["gain"].values()) == {0} and f["copy"]["gain"]["balanced"] == 0
            and "right_share" not in f["copy"]["gain"] and "plain share right 0.900, the better floor's 0.900" in text
            and 'FLOOR, always answering "edit" (one word added): balanced 0.500, edit F1 0.000 (right 9 of 10)' in text
            and "one unchanged row moves balanced by 0.500" in text and text.index("leading:") < text.index("plain share"))


def check_empty_edit(m):
    """An edit with an empty text is no answer, also where the clause is as good as empty."""
    return all(m.read_reply(GOOD + "\nANSWER: edit\n<text> </text>", x)["why"] == "edit_without_text" for x in ("", BEFORE))


def check_retrieval_floor(m):
    """With its run without retrieval the gain is shown; without one the floor is printed as missing; an arm of
    another model is no such run."""
    on = right_arm("A", retrieval="on")
    off = arm("A0", {"u0": keep()}, without_retrieval_of="A")
    both, alone = m.report(items(), [on, off]), m.report(items(), [on])
    floor = both["arms"]["A"]["floors"]["without_retrieval"]
    return (floor.get("arm") == "A0" and floor["unanswered"] == 3 and abs(floor["gain"]["balanced"] - 5 / 6) < 1e-9
            and "over the run without retrieval: MISSING" in printed(alone, m)
            and refused(m, m.EXIT_INPUT, lambda: m.report(items(), [on, dict(off, model="another")])))


# ---- 5. "no change" is an answer --------------------------------------------------------------------------------

def check_no_change(m):
    """"No change" is right on an unchanged item and wrong on a changed one."""
    d = m.report(items(1, 1), [arm("A", {"c0": keep(), "u0": keep()})])["arms"]["A"]["decision"]
    return d["changed"]["right"] == 0 and d["unchanged"]["right"] == 1


def check_not_sure(m):
    """"Not sure" is right on neither, and is counted apart from "no change" and from unreadable answers."""
    raw = GOOD + "\nANSWER: not sure"
    d = m.report(items(1, 1), [arm("A", {"c0": raw, "u0": raw})])["arms"]["A"]["decision"]
    return d["right"] == 0 and d["answers"] == {"edit": 0, "no_change": 0, "not_sure": 2, "failure": 0}


def check_page_decides(m):
    """An edit that changes nothing is "no change"; "no change" with a rewritten clause is unreadable."""
    raws = {"c0": edit(BEFORE), "u0": keep() + "\n<text>%s</text>" % AFTER}
    d = m.report(items(1, 1), [arm("A", raws)])["arms"]["A"]["decision"]
    return d["right"] == 0 and d["reasons"] == {"edit_that_changes_nothing": 1, "no_change_with_another_text": 1}


def check_always_no_change(m):
    """An arm that always says "no change" is shown to gain nothing over the floor, on any figure."""
    a = arm("A", {i["id"]: keep() for i in items(1, 9)})
    gain = m.report(items(1, 9), [a])["arms"]["A"]["floors"]["copy"]["gain"]
    return set(gain.values()) == {0}


LEFT = [({"label": "deferred"}, "its label is deferred"), ({"label": "uncertain"}, "its label is uncertain"),
        ({"training": {"allowed": False}}, "barred from training"), ({"question": "stand part"}, "nothing was proposed"),
        ({"amendments": []}, "nothing was proposed"), ({"before": " "}, "no text to edit"),
        ({"label": "no-change"}, "its label and its two texts disagree"),
        ({"after": BEFORE}, "its label and its two texts disagree")]


def check_labels(m):
    """Each kind of row that cannot be scored is left out of every arm under its own reason, the rest scored."""
    for change, why in LEFT:
        rep = m.report(items() + [dict(items()[0], id="x", **change)], [right_arm()])
        if (rep["items"], rep["left_out"]) != (4, {why: 1}) or "1, " + why not in printed(rep, m):
            return False
    return True


def check_changes(m):
    """The different changes stand beside the rows, and the rows other amendments also changed are counted."""
    rows = items(3, 3)
    rows[0]["other_amendments_also_changed_the_text"] = True
    return "3 changed (1 different changes, 1 also changed by other amendments), 3 unchanged (1 different)" in printed(
        m.report(rows, [right_arm()]), m)


# ---- the command line, and the old scorer ------------------------------------------------------------------------

def check_bad_inputs(m):
    """Every malformed input is refused, never a crash; a lone surrogate in a reply is read."""
    a = right_arm()
    good = verdicts(m, [a], lambda r, who: "yes")
    bad = [lambda: m.report(items() + ["text"], [a]), lambda: m.report(items(), [dict(a, rows=["text"])]),
           lambda: m.report(items(), [dict(a, rows="text")]), lambda: m.report(items(), ["text"]),
           lambda: m.report(items(), [dict(a, rows=[{"id": ["c0"], "raw": ""}])]),
           lambda: m.report(items(), [dict(a, without_retrieval_of=["A"])])]
    for change in ({"readers": ["r1", "r2"]}, {"readers": None}, {"verdicts": ["yes"]}, {"verdicts": {}},
                   {"verdicts": [{"row": ["x"], "reader": ["r1"]}]}):
        bad.append(lambda change=change: m.report(items(), [a], verdicts=dict(good, **change), seed=SEED))
    odd = arm("A", {"c0": edit(prose=GOOD + " \ud800"), "u0": keep()})
    v = verdicts(m, [odd], lambda r, who: "yes")
    return all(refused(m, m.EXIT_INPUT, f) for f in bad) and \
        m.report(items(), [odd], verdicts=v, seed=SEED)["arms"]["A"]["logic"]["fits"] == 2


def check_cli():
    m = fresh()
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        rows = items()
        rows[0]["speeches"][0]["text"] += "\u2028\ud800"
        text = "\n".join(json.dumps(i, ensure_ascii=False).replace("\ud800", "\\ud800") for i in rows)
        (t / "items.jsonl").write_text(text, encoding="utf-8")
        (t / "latin.json").write_bytes(b"\xff\xfe{")
        a, b = right_arm("A"), right_arm("B", steps=["fill_labels"])
        for name, value in (("a.json", a), ("b.json", b), ("v.json", verdicts(m, [a], lambda r, who: "yes"))):
            (t / name).write_text(json.dumps(value), encoding="utf-8")
        base = ["--items", str(t / "items.jsonl"), "--seed", SEED, "--arm", str(t / "a.json")]
        score = ["score", *base, "--verdicts", str(t / "v.json"), "--out", str(t / "r.json")]
        codes = (m.main(["pack", *base, "--out", str(t / "p.jsonl")]), m.main(score), m.main(score),
                 m.main(["score", *base, "--arm", str(t / "b.json"), "--out", str(t / "u.json")]),
                 m.main(["score", *base, "--arm", str(t / "latin.json"), "--out", str(t / "u.json")]))
        return codes == (0, 0, m.EXIT_INPUT, m.EXIT_UNALIKE, m.EXIT_INPUT) and not (t / "u.json").exists() and \
            json.loads((t / "r.json").read_text(encoding="utf-8"))["arms"]["A"]["logic"]["share"] == 1


def old_fixture(sc):
    """One invented negotiation: the party advised (PA) has a position on the first proposal and none on the second,
    and neither has PB on the second; the reply says "conflict" on both and gives no reasons."""
    item = {"item_id": "fx", "part": "P", "round": 2, "persona": {"id": "PA", "kind": "single", "red_lines": []},
            "parties": [{"id": "PA", "kind": "single"}, {"id": "PB", "kind": "single"}],
            "previous_index": [{"id": "A1"}], "round_index": [{"id": "A1"}],
            "articles": [{"id": "A1", "title": "t", "agreed": False, "paragraphs": [{"id": "PAR-1", "text": "words"}],
                          "proposals": [{"id": "P1", "text": "one"}, {"id": "P2", "text": "two"}]}],
            "positions": [{"id": "POS-1", "party": "PA", "round": 1, "article": "A1", "proposal": 1, "quote": "no"}]}
    key = {"item_id": "fx", "part": "P", "round": 2, "post_cutoff": False, "approach_targets": [], "alignment": {},
           "articles": {"A1": {"state": "open", "next_text": ""}},
           "proposals": {p: {"article": "A1", "conflict": c, "fate": "kept", "advanced": None, "red_line": False,
                             "supported_earlier": False} for p, c in (("P1", "conflict"), ("P2", "not_stated"))}}
    piece = {"conflict": "conflict", "stance": "reject", "reasons": []}
    reply = {"proposals": {p: dict(piece, id=p) for p in ("P1", "P2")}, "state": {}, "alignment": {}, "approach": [],
             "trades": []}
    return item, key, reply


def check_old_scorer():
    """Measured, not argued: one reply, given once as B1 and once as the system, in the old scorer's own order of
    calls (its system branch). The system's conflict labels and its checked-pieces rate come out better."""
    sys.path.insert(0, str(HERE))
    import score_neg_advisor as sc
    item, key, reply = old_fixture(sc)
    plain = sc.item_parts(item, key, reply, given=reply, open_stance=False)
    stepped, _counts = sc.system_python(item, reply)
    kept, trail = sc.withhold(item, stepped, {})
    system = sc.item_parts(item, key, kept, given=reply, open_stance=False)
    only = sum(v for (truth, said), v in plain["M1"].items() if truth == said)
    with_step = sum(v for (truth, said), v in sc.item_parts(item, key, stepped, given=reply,
                                                         open_stance=False)["M1"].items() if truth == said)
    return (only, with_step) == (1, 2) and trail["kept"] == 0 and \
        (plain["M8"]["pieces"], plain["M8"]["pass"]) == (2, 0) and system["M8"]["pieces"] == 0


def check_old_branch():
    """The old report itself gives those steps to the arm named `system` and to no other: the same saved reply under
    two arm names, its own step replaced by a counter."""
    import score_neg_advisor as sc
    item, key, reply = old_fixture(sc)
    calls, original = [], sc.system_python
    sc.system_python = lambda it, r: (calls.append(1), original(it, r))[1]
    answers = {"rows": [{"form": "advice", "group": g, "item_id": "fx", "reply": reply, "audit": {}}
                        for g in ("b1", "system_advice")]}
    try:
        out = []
        for arms in ({"B1": (answers, "b1")}, {"system": (answers, "system_advice")}):
            calls.clear()
            sc.report({"fx": item}, {"fx": key}, arms, resamples=10, article_link=False, audit_marked=False)
            out.append(len(calls))
    finally:
        sc.system_python = original
    return out == [0, 1]


# ---- every rule, then the rule taken out --------------------------------------------------------------------------

def put(name, value):
    return lambda m: setattr(m, name, value)


def no_split(m):
    m.fits = lambda said: any(v == "yes" for v in said.values())


def no_reading_rule(m):
    original = m.read_reply
    m.read_reply = lambda raw, before: dict(original(raw, before), answer="no_change" if not raw or "ANSWER" not in raw
                                            else original(raw, before)["answer"])


def told_the_arm(m):
    original, seen = m.score_arm, []

    def favoured(items_, replies):
        out = original(items_, replies)
        seen.append(1)
        if len(seen) == 1:   # the first arm gets a step the others do not
            out["decision"]["right"] += 1
        return out
    m.score_arm = favoured


def page_ignored(m):
    original = m.read_reply
    m.read_reply = lambda raw, before: dict(original(raw, before), why=None)


def joined(m):
    original = m.language_faults
    m.language_faults = lambda prose: original("The Board acts on it.")


def whole_text(m):
    """Every word of the clause scored instead of what changed."""
    m.edits = lambda before, after: (set(), {-1: after.split()})


def no_needless(m):
    original = m.edits
    m.edits = lambda before, after: original(before, after) if "Indeed" not in after else (set(), {})


def leaking(m):
    original = m.blind_pack
    m.blind_pack = lambda items_, replies, seed: [dict(r, arm=list(replies)) for r in original(items_, replies, seed)]


def silent(m):
    original = m.lines
    m.lines = lambda rep: [x for x in original(rep) if "MISSING" not in x and "own model family" not in x]


def floor_hidden(m):
    original = m.lines
    m.lines = lambda rep: [x for x in original(rep) if not x.startswith("FLOOR")]


def source(old, new):
    """The rule taken out of the source itself; a line that is no longer there stops the run."""
    def take_out(m):
        text = (HERE / "neg_alike_score.py").read_text(encoding="utf-8")
        if text.count(old) != 1:
            raise SystemExit("a removal no longer matches the source: " + old)
        exec(compile(text.replace(old, new), str(HERE / "neg_alike_score.py"), "exec"), m.__dict__)
    return take_out




CHECKS = [
    ("an arm with a step of its own is refused", check_steps, put("check_alike", lambda arms: None)),
    ("a row already processed is refused", check_processed, put("processed_fields", lambda row: [])),
    ("the arm's name changes nothing", check_name_blind, told_the_arm),
    ("a missing or unreadable answer is wrong", check_missing_wrong, no_reading_rule),
    ("broken prose is found, whole prose passes", check_language, put("sentence_faults", lambda s: [])),
    ("a label line is no prose", check_label_lines, lambda m: setattr(m, "_LABEL_LINE", m._ANSWER_LINE)),
    ("language and logic stay apart", check_apart, joined),
    ("missing verdicts are stated", check_logic_missing, silent),
    ("a split is no", check_split, no_split),
    ("every reader reads every row", check_every_reader, put("require_every_reader", lambda out, readers: None)),
    ("one reader is not enough", check_one_reader, put("MIN_READERS", 1)),
    ("a verdict holds for the text read", check_text_read, put("check_text_read", lambda v, s: None)),
    ("the readers' rows are blind", check_blind, leaking),
    ("a reader of the arm's own family is named", check_own_family, silent),
    ("only what changed is scored", check_edit_f1, whole_text),
    ("needless edits cost", check_needless, no_needless),
    ("the copy floor is printed", check_copy_floor, floor_hidden),
    ("a missing retrieval floor is stated", check_retrieval_floor, silent),
    ("no change is right or wrong by the record", check_no_change, put("decision_right", lambda label, a: a == "no_change")),
    ("no change is right or wrong, refused as an answer", check_no_change, put("decision_right", lambda label, a: a == "edit")),
    ("not sure is no answer", check_not_sure, put("decision_right", lambda label, a: a in ("no_change", "not_sure"))),
    ("the page decides", check_page_decides, page_ignored),
    ("always no change gains nothing", check_always_no_change, put("copy_floor", lambda items_: {
        "decision": {"balanced": 0, "right_share": 0}, "edits": {"mean_f1": 0, "pooled_f1_all_items": 0}})),
    ("rows with no settled truth are left out and counted", check_labels, put("left_out_reason", lambda r: None)),
    *[("a row is left out: " + why, check_labels, source(old, "if False:")) for why, old in (
        ("barred", 'if isinstance(r.get("training"), dict) and r["training"].get("allowed") is not True:'),
        ("nothing proposed", 'if r.get("question") == "stand part" or r.get("amendments") == []:'),
        ("no text", 'if not r["before"].strip() or not r["after"].strip():'),
        ("a label its texts contradict", 'if same(r["before"], r["after"]) == (r["label"] == CHANGED):'))],
    ("different changes are counted", check_changes, source('"different": len({', '"different": len(rows) or len({')),
    ("other amendments' edits are counted", check_changes, source('is True for r in items.values())', 'is None for r in items.values())')),
    ("unreadable rows stay in: the edit F1", check_denominators, source("            per_item.append(score)", "            per_item.extend([score] if r['answer'] != FAILURE else [])")),
    ("unreadable rows stay in: the pooled edit F1", check_denominators, source("        pooled.update(hit", "        if r['answer'] != FAILURE: pooled.update(hit")),
    ("unreadable rows stay in: the decision", check_denominators, source("        total[label] += 1", "        total[label] += r['answer'] != FAILURE")),
    ("unreadable rows stay in: the share right", check_denominators, source('"right_share": share(sum(right.values()), n)', '"right_share": share(sum(right.values()), n - counts[FAILURE])')),
    ("unreadable rows stay in: language", check_denominators, source('"well_formed": clean, "share": share(clean, n)', '"well_formed": clean, "share": share(clean, n - counts[FAILURE])')),
    ("unreadable rows stay in: logic", check_denominators, source('"share": share(good, len(items))', '"share": share(good, len(read))')),
    ("an unreadable text earns no edit F1", check_denominators, source('return dict(out, why="answer_not_readable")', 'return dict(out, why="answer_not_readable", text=blocks[0] if blocks else None)')),
    ("the pack's seed counts", check_seed, source('sha("\\0".join((seed, arm, item_id)))', 'sha("\\0".join((arm, item_id)))')),
    *[("the pack keeps out " + f, check_blind, source(old, new)) for f, old, new in (
        ("the decisions", '"proposed": proposed}', '"proposed": proposed, "decisions": item.get("decisions")}'),
        ("the role", '{"speaker": who, "text"', '{"speaker": who, "role": s.get("role"), "text"'),
        ("the speaker", '{"speaker": who, "text"', '{"speaker": s.get("speaker"), "text"'),
        ("the sponsor", 'for f in ("where", "text") if isinstance(a', 'for f in ("where", "text", "lead_sponsor") if isinstance(a'),
        ("told outcomes", "if not told or (phrases", "if True or (phrases"),
        ("the label", '"record": record_of(item),', '"record": record_of(item), "label": item["label"],'))],
    ("text behind a label is checked", check_behind_labels, put("label_faults", lambda labels, item: set())),
    ("a quote must be in the record", check_behind_labels, source('faults.add("quote_not_in_record")', 'pass')),
    ("an unreadable reply is not well formed", check_unreadable_prose, source('["no_readable_answer"] if', '[] if')),
    ("a stock sentence shows", check_unreadable_prose, source('"different_proses": len(proses)', '"different_proses": n')),
    ("a heading is no sentence", check_language, put("HEADING_WORDS", 0)),
    ("a short sentence beside a whole one passes", check_language, source("if all(sentence_split.size(s) < 3", "if any(sentence_split.size(s) < 3")),
    ("unclosed marks are found", check_language, put("mark_faults", lambda s: [])),
    ("a numbered label is read", check_label_lines, source('_ANSWER_LINE = re.compile(r"(?im)^[^\\w\\n]*(?:\\d+[.)][^\\w\\n]*)?answer', '_ANSWER_LINE = re.compile(r"(?im)^[^\\w\\n]*answer')),
    ("always editing gains nothing", check_edit_floor, put("edit_floor", lambda items_: {
        "decision": {"balanced": 0, "right_share": 0, "right": 0, "items": 1}, "edits": {"mean_f1": 0, "pooled_f1_all_items": 0}})),
    ("the plain share is not held against a floor", check_edit_floor, source('FIGURES = (("balanced"', 'FIGURES = (("right_share", ("decision", "right_share")), ("balanced"')),
    ("an empty edit is no answer", check_empty_edit, source('(blocks[0].strip() if blocks else "") or None', 'blocks[0].strip() if blocks else None')),
    ("an item that is no object is refused", check_bad_inputs, source("        if not isinstance(r, dict):", "        if False:")),
    ("readers that are no objects are refused", check_bad_inputs, source("not all(isinstance(x, dict) for x in value[f])", "False")),
    ("a lone surrogate is read, a malformed input refused", check_bad_inputs, put("sha", lambda text: __import__("hashlib").sha256(text.encode("utf-8")).hexdigest())),
]


def main():
    results = []
    for name, check, take_out in CHECKS:
        results.append((name, check(fresh())))
        m = fresh()
        take_out(m)
        try:
            got = check(m)
        except Exception as exc:  # noqa: BLE001 - a crash is a failed check only where the rule is "no crash"
            got = not (check is check_bad_inputs)
            print("removal of '%s' raised %s" % (name, type(exc).__name__))
        results.append((name + ": fails with the rule taken out", got is False))
    results.append(("command line: pack, score, no overwrite, unalike refused with no file", check_cli()))
    results.append(("old scorer: the same reply scores better as the system", check_old_scorer()))
    results.append(("old scorer: its report gives the step to the system alone", check_old_branch()))
    for name, ok in results:
        print("%s %s" % ("PASS" if ok else "FAIL", name))
    failed = sum(not ok for _n, ok in results)
    print("%d of %d checks pass" % (len(results) - failed, len(results)))
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
