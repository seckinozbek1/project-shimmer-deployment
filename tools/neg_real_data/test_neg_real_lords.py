"""Tests of the Lords stages on made-up fixtures: no real name, no network, no written data."""
import pathlib
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).parent))

import build_lords as bl  # noqa: E402
import build_triplets as bt  # noqa: E402
import parse_lords as pl  # noqa: E402
from pseudonyms import Names  # noqa: E402
from test_neg_real_data import BEFORE, CHANGED, RULES, SAME, WHERE, amendment, make_print, sitting  # noqa: E402

LABELS = ["1", "2", "3", "4", "4A", "4B", "4ZA", "5", "6"]


def line(order, text, tag="hs_para", by=None, member=None, kind="Contribution"):
    return {"ItemType": kind, "ItemId": order, "OrderInSection": order, "HRSTag": tag, "AttributedTo": by,
            "MemberId": member, "Value": text}


def read(*items):
    return pl.parse(sitting(*[line(n, *i) for n, i in enumerate(items, 1)]), LABELS)


def test_a_lords_debate_is_read_into_groups_speeches_and_decisions():
    groups, decided, stood, left, divided = read(
        ("Clause 1: Time", "hs_ClauseHeading"),
        ("Amendment 1", "hs_AmendmentHeading"), ("Moved by", "hs_TabledBy"), ("", "hs_TabledBy", "Lord Sample of Anytown", 1),
        ("<strong>1: </strong>Clause 1, page 1, leave out “three”", "Amendment"),
        ("My Lords, it is needed.", "hs_para", "Lord Sample of Anytown (Con)", 1), ("It goes on.",),
        ("Amendment 2 (to Amendment 1)", "hs_AmendmentHeading"),
        ("I support it.", "hs_para", "The Earl of Example (CB)", 2),
        ("I must inform the Committee of pre-emption.", "hs_para", "The Deputy Speaker (Baroness Chair) (Con)", 9),
        ("Amendment 1 withdrawn.", "hs_Procedure"),
        ("Amendments 3 to 4A not moved.", "hs_Procedure"),
        ("Clause 1, as amended, agreed.", "hs_Procedure"),
        ("A word after the decision.", "hs_para", "Lord Sample of Anytown (Con)", 1),
        ("Debate on whether Clause 7 should stand part of the Bill.", "hs_Procedure"),
        ("I oppose the clause.", "hs_para", "Lord in Waiting/Government Whip (Lord Whip) (Lab)", 3),
        ("Clause 7 agreed.", "hs_Procedure"),
        ("Amendment 5", "hs_AmendmentHeading"),
        ("1|17:28|120|100|Division on Amendment 5|Amendment 5 agreed.||0|0", None, None, None, "Division"),
        ("Amendment 6 disagreed.", "hs_Procedure"),
    )
    assert [g.opener for g in groups] == [("am", 1), ("clause", 7)]
    assert [s["name"] for s in groups[0].speeches] == ["Lord Sample of Anytown", "The Earl of Example"]
    assert len(groups[0].speeches[0]["paragraphs"]) == 2
    assert groups[1].speeches[0]["name"] == "Lord Whip" and pl.MINISTER.search(groups[1].speeches[0]["role"])
    assert decided[("am", 1)] == ["Withdrawn"] and decided[("am", 6)] == ["Disagreed"]
    assert [r for r in decided if decided[r] == ["Not moved"]] == [("am", 3), ("am", 4), ("am", "4ZA"), ("am", "4A")]
    assert decided[("am", 5)] == ["Agreed"] and divided[("am", 5)] == {"contents": 120, "not_contents": 100}
    assert ("clause", 1) in stood and len(left) == 1


def test_a_debate_put_off_goes_on_in_the_next_sitting():
    first = [line(1, "Amendment 1", "hs_AmendmentHeading"), line(2, "First part.", by="Lord A (Con)", member=1),
             line(3, "Debate on Amendment 1 adjourned.", "hs_Procedure"), line(4, "House resumed.", "hs_Procedure")]
    later = [line(5, "Debate on Amendment 1 resumed.", "hs_Procedure"), line(6, "Second part.", by="Lord B (Lab)", member=2),
             line(7, "Amendment 1 withdrawn.", "hs_Procedure")]
    groups, _, _, left, _ = pl.parse(sitting(*first) + [dict(sitting(*later)[0], no=6)], LABELS)
    assert len(groups) == 1 and len(groups[0].speeches) == 2 and groups[0].sittings == [5, 6] and not left


def test_an_amendment_joins_the_debate_where_its_sponsor_or_a_minister_names_it():
    def group(opener, member, text):
        g = pl.Group(opener, {"no": 1}, 1)
        g.speeches.append({"member_id": member, "paragraphs": [text]})
        return g

    body = "It is needed. " * 80
    one = group(("am", 1), 10, body + " I speak also to Amendments 2, 3 and 5.")
    two = group(("am", 4), 20, body + " Amendment 3 is wrong, and so is amendment 4A. " + body)
    short = group(("am", 5), 10, "I beg to move.")
    sponsors = {("am", 2): {10}, ("am", 3): {10}, ("am", "4A"): {30}, ("am", 5): {10}}
    groups = pl.link_mentions([one, two, short], sponsors, set(), LABELS)
    assert one.members == [("am", 1), ("am", 2), ("am", 3), ("am", 5)]
    assert two.members == [("am", 4)]              # named there, but by nobody who put it down
    assert groups == [one, two]                    # a few words to move it are no debate of their own
    pl.link_mentions([two], {("am", "4A"): {30}}, {20}, LABELS)
    assert ("am", "4A") in two.members             # a minister's answer counts


def test_lettered_numbers_keep_their_place():
    assert sorted(["4B", "4", "4ZA", "5", "4A"], key=pl.key) == ["4", "4ZA", "4A", "4B", "5"]
    assert bt.ref_of("147A") == ("am", "147A") and bt.label_of(("am", "147A")) == "147A" and bt.ref_of("NC5") == ("nc", 5)
    assert pl.named("Amendments 2 and 4A, and amendment 5", LABELS) == [("am", 2), ("am", "4A"), ("am", 5)]


@pytest.mark.parametrize("by, name, office", [
    ("Lord Sample of Anytown (Con)", "Lord Sample of Anytown", ""),
    ("The Earl of Example (CB)", "The Earl of Example", ""),
    ("The Minister of State, Office for Tests (Baroness Sample of Anytown) (Lab)", "Baroness Sample of Anytown",
     "The Minister of State, Office for Tests"),
    ("Lord in Waiting/Government Whip (Lord Sample) (Lab)", "Lord Sample", "Lord in Waiting/Government Whip"),
    ("Captain of the Guard and Chief Whip (Lord Sample of Anytown) (Lab Co-op)", "Lord Sample of Anytown",
     "Captain of the Guard and Chief Whip"),
])
def test_the_speaker_and_the_office_are_told_apart(by, name, office):
    assert pl.speaker_of({"AttributedTo": by}) == (name, office)


# ---- names of peers ---------------------------------------------------------------

def test_a_peer_and_the_place_in_the_title_are_hidden():
    names = Names(dict(RULES, titles=RULES["titles"] + ["Earl"], offices=bl.LORDS_OFFICES + RULES["offices"]))
    lord = names.person("Lord Sample of Anytown", "speaker", 1)
    lady = names.person("Baroness Sample of Otherplace", "speaker", 2)
    earl = names.person("The Earl of Example", "speaker", 3)
    irish = names.person("Baroness O'Test of Anytown", "speaker", 4)
    names.seat("Anytown")
    out = names.replace("The noble Lord, Lord Sample of Anytown, and my noble friend Lord Sample answered the noble Baroness, "
                        "Lady Sample, the noble Earl, Lord Example, Lady O’Test and the right reverend Prelate the Bishop of "
                        "Faraway, in Anytown.")
    assert out.count(lord) == 2 and out.count(lady) == 1 and out.count(earl) == 1 and out.count(irish) == 1
    for gone in ("Sample", "Anytown", "Example", "Test", "Faraway", "Prelate", "Earl"):
        assert gone not in out
    assert "Seat_" in out


def test_two_peers_with_one_surname_are_two_people():
    names = Names(dict(RULES))
    longer = names.person("Lord Sample of Anytown", "speaker", 1)
    plain = names.person("Lord Sample", "speaker", 2)
    lady = names.person("Baroness Sample", "speaker", 3)
    assert len({longer, plain, lady}) == 3
    assert names.replace("Lord Sample, Lady Sample and Lord Sample of Anytown") == f"{plain}, {lady} and {longer}"
    assert names.person("Lord Sample of Anytown", "sponsor", 1) == longer


def test_a_new_clause_is_known_by_its_words_too():
    assert amendment("7", "After Clause 22, insert the following Clause\u2014", kind="EditBillBody").new
    assert not amendment("8", "Clause 22, page 1, line 1, after \u201cthe\u201d insert \u201cnew\u201d").new


@pytest.mark.parametrize("sentence", [
    "I declare my interest as set out in the register.", "I was the general secretary of a large union.",
    "As a former minister, I know this well.", "My wife runs a shop.", "When I was first elected, it was otherwise.",
    "I refer the Committee to my entry in the register of interests.", "I chaired the board for a decade.",
])
def test_a_sentence_that_tells_who_speaks_is_cut_and_recorded(sentence):
    kept, cut = bl.cut_identity("The clause is clear. " + sentence)
    assert kept == "The clause is clear." and cut == [sentence]


@pytest.mark.parametrize("sentence", [
    "The employer must consult the union.", "I support the amendment.", "It is in the interests of workers.",
    "A chair of the board was asked to resign.", "I am grateful for the Minister\u2019s very full response.",
    "The remedy I am proposing is in the hands of a High Court judge.",
])
def test_argument_is_not_taken_for_identity(sentence):
    assert bl.cut_identity(sentence) == (sentence, [])


# ---- proposers and labels ------------------------------------------------------------

def test_the_lords_proposer_comes_from_the_record():
    def put(member, party):
        a = amendment("7", WHERE)
        a.raw["sponsors"] = [{"memberId": member, "party": party}] if member else []
        return bl.proposer(a, {1}, {"Red"}, {"Crossbench": "crossbench", "Blue": "opposition"})

    assert put(1, "Red") == "government" and put(2, "Red") == "government backbench"
    assert put(3, "Crossbench") == "crossbench" and put(4, "Blue") == "opposition"
    assert put(5, "Green") == "other: Green" and put(None, None) == "not recorded"


def last_stage(first, after, named=(), words=(), where=WHERE, decision="Withdrawn"):
    texts = bt.Texts(BEFORE, after, None)
    texts.settled = bl.settler(first, texts, set(named), list(words))
    a = amendment("7", where, decision)
    bt.locate(a, BEFORE)
    el, other, _ = texts.widen(a.el)
    return bt.label_row([a], [bt.decision(a, {})], texts, el, other, [])[0]


def test_a_change_refused_at_the_last_print_is_settled_only_by_the_later_record():
    assert last_stage(BEFORE, SAME) == "no-change"
    assert last_stage(CHANGED, SAME) == "uncertain"                       # the Lords had changed it before
    assert last_stage(BEFORE, SAME, named=[("clause", "2")]) == "uncertain"   # its number in the later print
    text = "The Secretary of State must consult workers before making any such rules."
    where = "Clause 1, page 1, line 1, at end insert “" + text + "”"
    assert last_stage(BEFORE, SAME, words=bt.parse_print.words(text), where=where) == "uncertain"
    assert last_stage(BEFORE, CHANGED, decision="Agreed") == "edit"


def test_a_clause_left_out_or_replaced_is_followed():
    out = amendment("7", "Leave out Clause 1", kind="DeleteClauseOrSchedule")
    assert out.replaces and out.target == ("clause", 1) and not out.new
    gone = bt.Texts(BEFORE, make_print(("g9", 1, "Other", "Words.")), None)
    el = BEFORE.target("clause", 1)
    assert bt.label_row([out], [bt.decision(out, {})], gone, el, None, [])[0] == "edit"
    new_words = "The limit is six months unless the parties agree to another one."
    swap = amendment("8", "Leave out Clause 1 and insert the following new Clause\u2014",
                     lines=["Leave out Clause 1 and insert the following new Clause\u2014", "“Limit", new_words + "”"])
    after = bt.Texts(BEFORE, make_print(("g9", 1, "Limit", new_words)), None)
    new = after.new_unit(after.after, swap.title, swap.new_kind)
    assert new is not None
    assert bt.label_row([swap], [bt.decision(swap, {})], after, el, new, [])[0] == "edit"
    assert bt.label_row([swap], [bt.decision(swap, {})], after, el, None, [])[0] == "uncertain"


@pytest.mark.parametrize("told", ["I wish to test the opinion of the House.", "I beg leave to withdraw the amendment.",
                                  "I shall divide the House."])
def test_the_lords_ways_of_announcing_an_outcome_are_cut(told):
    assert bt.cut_outcome("The clause is clear. " + told) == ("The clause is clear.", [told])


def test_the_guess_by_government_or_not_is_counted_both_ways():
    def row(label, *who):
        return {"question": "amendment", "before": "a", "after": "b", "label": label,
                "provenance": {"proposers": dict(enumerate(who))}}

    got = bl.government_guess([row("edit", "government"), row("edit", "crossbench"), row("no-change", "crossbench"),
                               row("no-change", "opposition"), row("uncertain", "government")])
    assert got["edit_by_others_alone"] == 1 and got["no_change_by_others_alone"] == 2
    assert got["share_right"] == 0.75 and got["mean_share_right_per_label"] == 0.75


def test_a_piece_of_a_sentence_found_by_hand_is_cut():
    assert bl.cut_identity("The clause is clear. They know the lighthouse keeper.", ["lighthouse"]) == (
        "The clause is clear.", ["They know the lighthouse keeper."])


def test_rows_that_share_a_change_are_one_group_across_stages():
    rows = [dict(question="amendment", before=f"{n} Time", after=f"{n} Time", label="no-change", amendments=[],
                 other_amendments_also_changed_the_text=False, _change_key=("time", "time")) for n in (4, 5)]
    assert bt.mark_changes(rows)["distinct_proposal_pairs"] == 1
    assert rows[0]["change_group"] == rows[1]["change_group"]
