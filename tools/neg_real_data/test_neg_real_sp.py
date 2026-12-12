"""Tests of source sp on made-up fixtures: no real name, no network, no written data."""
import copy
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))

import build_sp as b  # noqa: E402
import check_provenance as cp  # noqa: E402
import parse_sp as p  # noqa: E402
from pseudonyms import Names  # noqa: E402
from test_neg_real_data import GOOD, RULES  # noqa: E402

LABELS = ["1", "2", "3", "3A", "4"]


def said(name, *texts, member=1):
    return (f'<p id="orscontributions_M{member}"><div><strong><a name="{member}" href="/x">{name}</a></strong></div></p>'
            + "".join(f'<p class="or-contribution-box">{t}</p>' for t in texts))


PAGE = (
    said("The Convener", "Amendment 1, in the name of Ann Sample, is grouped with amendments 2 to 3A.", member=9)
    + said("Ann Sample (Anytown) (Aa)", "Amendment 1 is needed. " * 4, "Amendment 2 is too.", member=1)
    + said("The Minister for Samples (Max Example)", "I cannot support amendment 1.", member=2)
    + said("Ann Sample", "I press amendment 1.", member=1)
    + said("The Convener", "The question is, that amendment 1 be agreed to. Are we agreed?", "<b>Members:</b> No.",
           "There will be a division.", "<b>For</b>", "Sample, Ann (Anytown) (Aa)", "The result of the division is: For 2, Against 5, Abstentions 0.",
           "<span>Amendment</span>", "<span>1 disagreed to.</span>", member=9)
    + '<p class="or-contribution-box">Amendments 2 and 3 moved\u2014[Ann Sample]\u2014and agreed to.</p>'
    + '<p class="or-contribution-box">Amendment 3A, by agreement, withdrawn.</p><p class="or-contribution-box">Amendment 4 not moved.</p>'
    + said("Bob Late", "Said after the decision.", member=3))


def test_a_report_is_read_into_groups_speeches_decisions_and_divisions():
    groups, decided, divided, people = p.read_report([("u", "2000-01-01", PAGE)], LABELS)
    assert [(g["opener"], g["members"]) for g in groups] == [("1", ["1", "2", "3", "3A"])]
    assert [(s["name"], len(s["paragraphs"])) for s in groups[0]["speeches"]] == [("Ann Sample", 2), ("Max Example", 1), ("Ann Sample", 1)]
    assert decided == {"1": ["Disagreed"], "2": ["Agreed"], "3": ["Agreed"], "3A": ["Withdrawn"], "4": ["Not moved"]}
    assert divided == {"1": {"for": 2, "against": 5, "abstentions": 0}}
    assert people[1]["party"] == "Aa" and people[1]["seat"] == "Anytown" and b.MINISTER.match(people[2]["office"])


def test_a_quotation_and_what_follows_it_belong_to_the_speech_but_a_printed_vote_does_not():
    page = (said("The Convener", "Amendment 1, in the name of Ann Sample, is in a group on its own.", member=9)
            + said("Ann Sample", "The line reads") + "<p>\u201cthe words quoted\u201d</p><p >and it goes on.</p>"
            + '<p>For</p><p class="or-contribution-box">Other, Cy (Anytown) (Aa) Late, Bob (Upper Anytown) (Bb)</p><p>Back to the committee</p>'
            + said("The Convener", "Thank you.", member=9) + "<p>and the chair goes on.</p>")
    groups, *_ = p.read_report([("u", "2000-01-01", page)], LABELS)
    assert [s["paragraphs"] for s in groups[0]["speeches"]] == [["The line reads", "\u201cthe words quoted\u201d", "and it goes on."]]


def test_a_sentence_that_tells_the_outcome_is_cut_and_a_request_is_kept():
    for told in ("On that note, I withdraw amendment 11.", "I seek agreement to withdraw amendment 2.", "I will be seeking permission to withdraw amendment 1.",
                 "In not pressing the amendment, I thank the minister.", "On that basis, I will not press amendment 3.", "I press amendment 1.",
                 "It is good to hear that Person_003 will not press amendment 3.", "I will not be moving them.", "I am pressing it."):
        assert b.cut_outcome("It is needed. " + told) == ("It is needed.", [told]), told
    for kept in ("I ask Person_001 not to press amendment 1.", "If Person_001 is happy not to press them, I will work with him.",
                 "I urge Person_004 not to press amendment 3 or to move amendment 4.", "I move amendment 1.", "It is a pressing need."):
        assert b.cut_outcome(kept) == (kept, []), kept


def test_rows_that_mix_accepted_and_refused_amendments_can_be_left_out():
    rows = [{"decisions": [{"outcome": x} for x in xs]} for xs in (["made"], ["made", "not made"], ["not made", "not recorded"])]
    assert b.unmixed(rows) == [rows[0], rows[2]]


def test_a_list_gives_each_amendment_its_sponsor_and_only_its_own_words():
    got = p.read_list(["Title\nSection 1\nAnn Sample\n1\nIn section 1, page 2, line 4, at end insert\u2014\n<(3) New\n44B\nIn section words.>\n"
                       "Session 6 (2000)\nSP Bill 1\nSection 2\nBob Example\nSupported by: Ann Sample, Cy Other\n*2\n"
                       "In section 2, page 3, leave out lines 1 to 3\nCy Other\n2A As an amendment to amendment 2, line 1, at end insert <x>"])
    assert {k: v["sponsor"] for k, v in got.items()} == {"1": "Ann Sample", "2": "Bob Example", "2A": "Cy Other"}
    assert got["1"]["text"].endswith("In section words.>") and got["2"]["text"] == "In section 2, page 3, leave out lines 1 to 3"


def prints(*rows):
    """One page of a print: (x, bold, text) rows, every fifth numbered in the margin."""
    spans = [(200, 50, 11, "Italic", "header")]
    for n, (x, bold, text) in enumerate(rows, 1):
        spans.append((x, 100 + 13 * n, 11, "Bold" if bold else "Roman", text))
        if n % 5 == 0:
            spans.append((36, 99 + 13 * n, 9, "Italic", str(n)))
    return p.Print([spans], "An Act")


HEAD = [(72, False, "An Act of sample"), (72, True, "1 Time")]
ONE = [*HEAD, (86, False, "(1) The owner must send a plan within two months."), (86, False, "(2) The plan must be kept safe."),
       (86, False, "(3) The owner may ask for help.")]
CHANGED = [*HEAD, (86, False, "(1) The owner must send a plan within nine months."), (86, False, "(2) The plan must be kept safe."),
           (86, False, "(2A) A copy must be shown to every tenant who asks to see it."), (86, False, "(3) The owner may ask for help.")]


def test_a_print_is_cut_into_provisions_by_number_and_line():
    one = prints(*ONE)
    assert [u["key"] for u in one.units] == [("start", "", ""), ("1", "", ""), ("1", "", "1"), ("1", "", "2"), ("1", "", "3")]
    assert one.bad_lines == 0 and one.units[one.where[1, 4]]["text"].startswith("(2)")


def row_of(label, text, outcome, before=ONE, after=CHANGED, last=None):
    a = b.Amendment(label, "Ann Sample", text)
    before, after = prints(*before), prints(*after)
    here, there, _ = b.place(a, before, after, [a] if outcome == "made" else [])
    final = prints(*last) if last else None
    final = [final.units[final.index[u["key"]]] for u in here if u["key"] in final.index] if final else None
    return b.label_row([a], [{"amendment": label, "outcome": outcome}], here, there, final)[0]


def test_labels_come_from_the_decision_and_the_prints():
    swap = "In section 1, page 1, line 3, leave out <two> and insert <nine>"
    add = "In section 1, page 1, line 4, at end insert\u2014\n<(   ) A copy must be shown to every tenant who asks to see it.>"
    assert row_of("1", swap, "made") == "edit" and row_of("2", add, "made") == "edit"
    assert row_of("1", swap, "made", after=ONE) == "uncertain"
    assert row_of("1", swap, "not made") == "uncertain"            # another amendment changed it
    assert row_of("2", add, "not made") == "no-change"             # the provision itself is the same
    assert row_of("3", "In section 1, page 1, line 5, leave out <may> and insert <must>", "not made", after=ONE, last=ONE) == "no-change"
    assert row_of("1", swap, "not made", after=ONE, last=CHANGED) == "uncertain"
    assert row_of("1", swap, "records disagree") == "uncertain"


def test_who_proposed_and_how_well_that_guesses_the_label():
    people = {1: {"name": "Ann Sample", "office": "", "party": "Aa"}, 2: {"name": "Max Example", "office": "The Minister for Samples ", "party": ""},
              3: {"name": "Cy Other", "office": "", "party": "Bb"}}
    cfg = {"governing": ["Bb"]}
    assert [b.proposer(n, people, cfg) for n in ("Ann Sample", "Max Example", "Cy Other", "Nobody")] == \
        ["opposition (Aa)", "government", "government backbench", "not recorded"]
    rows = [{"amendments": [{"lead_sponsor": w}], "label": y} for w, y in
            (("P1", "edit"), ("P1", "edit"), ("P1", "edit"), ("P2", "no-change"), ("P2", "no-change"), ("P2", "edit"), ("P3", "edit"))]
    assert b.leave_one_out(rows) == {"proposers": 3, "share_right": round(4 / 7, 3)}


def test_a_whole_stage_gives_rows_with_no_name_and_a_sound_origin():
    groups, decided, divided, people = p.read_report([("https://www.parliament.scot/x", "2000-01-01", PAGE)], LABELS)
    words = {"1": "In section 1, page 1, line 3, leave out <two> and insert <six>", "2": "In section 1, page 1, line 4, leave out <safe>",
             "3": "In section 1, page 1, line 5, leave out <may>", "3A": "As an amendment to amendment 3, at end insert <x>"}
    got = {"amendments": {k: b.Amendment(k, "Ann Sample", v) for k, v in words.items()}, "groups": groups, "decisions": decided,
           "divisions": divided, "people": people, "before": prints(*ONE), "after": prints(*ONE), "final": None}
    names = Names(copy.deepcopy(RULES))
    for n, who in people.items():
        names.person(who["name"], "speaker", n)
    cfg = {"dataset": "sp_0", "document_id": "sp-0", "license_url": "https://www.parliament.scot/l", "governing": [],
           "prints": dict.fromkeys(("start", "stage2", "final"), "https://www.parliament.scot/p")}
    rows, skipped = b.build_stage(cfg, {"stage": "stage2", "lists": []}, got, names, {2}, "2000-01-02")
    assert [(r["label"], [s["role"] for s in r["speeches"]]) for r in rows] == [("no-change", ["proposer", "minister"])]
    assert [x["text"] for x in rows[0]["provenance"]["outcome_lines_cut"]] == ["I press amendment 1."]
    assert "Sample" not in str(rows) and not cp.reasons(rows[0]) and rows[0]["provenance"]["source"] == "sp"
    assert skipped["no speech names it"] == 2 and skipped["an amendment to an amendment, or not in the lists"] == 1


def test_the_license_line_must_be_exact_and_the_host_its_own():
    row = copy.deepcopy(GOOD)
    row["provenance"].update(license=b.LICENSE, license_line=b.LINE, source_urls=["https://www.parliament.scot/x"])
    assert cp.reasons(row) == []
    row["provenance"]["source_urls"] = ["https://www.example.org/x"]
    assert cp.reasons(row)
    row["provenance"].update(source_urls=["https://www.parliament.scot/x"], license_line="from sp")
    assert cp.reasons(row)
