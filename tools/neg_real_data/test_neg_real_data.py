"""Tests on made-up fixtures: no real name, no network, no written data."""
import copy
import json
import pathlib
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).parent))

import build_triplets as bt  # noqa: E402
import check_provenance as cp  # noqa: E402
import fetch_sources as fs  # noqa: E402
import parse_debate as pd  # noqa: E402
import parse_print as pp  # noqa: E402
from pseudonyms import Names  # noqa: E402

RULES = json.loads((pathlib.Path(__file__).parent / "pseudonym_rules.json").read_text(encoding="utf-8"))


# ---- provenance: the check must refuse ----------------------------------------

GOOD = {
    "split_group": "uk-bill-1",
    "provenance": {
        "author_kind": "human", "model_written": False, "license": bt.LICENSE,
        "license_line": cp.license_line(bt.LICENSE),
        "source_urls": ["https://hansard-api.parliament.uk/debates/debate/x.json"],
        "date_read": "2026-12-11", "document_id": "uk-bill-1",
        "field_origins": {"before": "source text", "after": "source text",
                          "speeches": "source text, names replaced by Python",
                          "amendments": "Python extraction of source text",
                          "label": "Python, from the recorded decision and the text difference"}},
}


def test_a_sound_row_passes():
    assert cp.reasons(GOOD) == []


@pytest.mark.parametrize("path, value", [
    (("author_kind",), "model"), (("author_kind",), None), (("model_written",), True), (("model_written",), None),
    (("license",), "CC BY-NC 4.0"), (("license",), None), (("license_line",), "from Parliament"),
    (("source_urls",), []), (("source_urls",), ["https://example.org/x"]),
    (("source_urls",), ["http://bills-api.parliament.uk/x"]),
    (("source_urls",), ["https://bills-api.parliament.uk.example.org/x"]),
    (("date_read",), None), (("document_id",), ""), (("document_id",), "uk-bill-2"),
    (("field_origins", "after"), "written by a model"), (("field_origins", "label"), "a model's judgement"),
    (("field_origins", "speeches"), None),
])
def test_a_row_with_a_bad_origin_is_refused(path, value):
    row = copy.deepcopy(GOOD)
    place = row["provenance"]
    for key in path[:-1]:
        place = place[key]
    place[path[-1]] = value
    assert cp.reasons(row)


def test_a_row_without_provenance_is_refused():
    assert cp.reasons({"split_group": "uk-bill-1"}) == ["no provenance"]


def test_one_bad_row_fails_the_whole_file(tmp_path):
    bad = copy.deepcopy(GOOD)
    bad["provenance"]["author_kind"] = "model"
    good_file, mixed, empty = tmp_path / "g.jsonl", tmp_path / "m.jsonl", tmp_path / "e.jsonl"
    good_file.write_text(json.dumps(GOOD) + "\n", encoding="utf-8")
    mixed.write_text(json.dumps(GOOD) + "\n" + json.dumps(bad) + "\n", encoding="utf-8")
    empty.write_text("", encoding="utf-8")
    assert cp.main([str(good_file)]) == 0
    assert cp.main([str(mixed)]) == 1
    assert cp.main([str(empty)]) == 1


# ---- cache --------------------------------------------------------------------

def test_the_cache_serves_stored_bytes_and_refuses_changed_ones(tmp_path):
    cache = fs.Cache(tmp_path)
    cache.put("https://bills-api.parliament.uk/a", b"{}")
    again = fs.Cache(tmp_path, offline=True)
    assert again.json("https://bills-api.parliament.uk/a") == {}
    with pytest.raises(fs.CacheError):
        again.get("https://bills-api.parliament.uk/b")
    (tmp_path / again.index["https://bills-api.parliament.uk/a"]["file"]).write_bytes(b"[]")
    with pytest.raises(fs.CacheError):
        fs.Cache(tmp_path, offline=True).get("https://bills-api.parliament.uk/a")


# ---- debates ------------------------------------------------------------------

def say(order, text, by=None, member=None, kind="Contribution", tag="hs_Para"):
    return {"ItemType": kind, "ItemId": order, "OrderInSection": order, "HRSTag": tag, "AttributedTo": by,
            "MemberId": member, "Value": text}


def sitting(*items):
    return [{"no": 5, "SittingDate": "2024-12-03T00:00:00", "source_url": "u", "Title": "t", "debate": {"Items": list(items)}}]


def test_groups_speeches_and_decisions_are_read_from_the_record():
    groups, decided, stood, left = pd.parse(sitting(
        say(1, "Good morning.", "Ann Example (Anytown) (Lab)", 1),
        say(2, "<em>Clause 4</em>", tag="hs_8Clause"),
        say(3, "I beg to move amendment 7, in clause 4, page 1, line 2, leave out “three”.", "Ann Example", 1),
        say(4, "With this it will be convenient to discuss the following:\r\n\r\nAmendment 8, in clause 5, page 2, "
               "line 1, leave out “clause 99”.\r\n\r\nNew clause 2\u2014Title.", "The Chair"),
        say(5, "It is needed.", "Ann Example", 1),
        say(6, "It goes on.", None),
        say(7, "I beg to ask leave to withdraw the amendment.\r\n\r\n<em>Amendment, by leave, withdrawn.</em>\r\n\r\n"
               "Question proposed, That the clause stand part of the Bill.", "Ann Example", 1),
        say(8, "The clause is good.\r\n\r\nQuestion put and agreed to.\r\n\r\nClause 4 accordingly ordered to stand "
               "part of the Bill.", "Bob Sample", 2),
        say(9, "Amendments made: 9, in clause 6, page 3, line 1, leave out “a”.\r\n\r\nAmendment 10, in "
               "clause 6, page 3, line 2, leave out “b”."),
    ))
    assert [g.opener for g in groups] == [("am", 7), ("clause", 4)]
    assert groups[0].members == [("am", 7), ("am", 8), ("nc", 2)]
    assert [s["paragraphs"] for s in groups[0].speeches][1] == ["It is needed.", "It goes on."]
    assert groups[1].speeches[0]["paragraphs"] == ["The clause is good."]
    assert decided[("am", 7)] == ["Withdrawn"]
    assert decided[("am", 9)] == decided[("am", 10)] == ["Agreed"]
    assert ("clause", 4) in stood
    assert len(left) == 1


def test_a_wide_range_of_clauses_does_not_name_each_one():
    assert ("clause", 63) in pd.refs("clauses 62 to 69")
    assert pd.refs("clauses 62 to 69", widest=3) == []
    assert pd.refs("new clause 5 and clause 6") == [("nc", 5), ("clause", 6)]


# ---- prints and labels ----------------------------------------------------------

def make_print(*clauses):
    body = "".join(f'<section GUID="{g}" eId="sec_{n}"><num>{n}</num><heading>{h}</heading>'
                   f'<subsection GUID="{g}s" eId="sec_{n}__subsec_1"><num><?L 1-{n}?>(1)</num><content><p>{t}</p>'
                   f'</content></subsection></section>' for g, n, h, t in clauses)
    return pp.Print(f'<akomaNtoso xmlns="{pp.AKN[1:-1]}"><body>{body}</body></akomaNtoso>'.encode())


def amendment(number, where, decision="Agreed", kind="EditBillBody", lines=()):
    return bt.Amendment({"marshalledListText": number, "summaryText": [where], "amendmentType": kind, "decision": decision,
                         "detail": {"amendmentLines": [{"text": t} for t in lines]}})


BEFORE = make_print(("g1", 1, "Time", "The limit is three months."))
SAME = make_print(("g9", 1, "New one", "Words."), ("g1", 2, "Time", "The limit is three months."))
CHANGED = make_print(("g1", 1, "Time", "The limit is six months."))
WHERE = "Clause 1, page 1, line 1, leave out “three” and insert “six”"


def label(api, hansard, after, report):
    texts = bt.Texts(BEFORE, after, report)
    a = amendment("7", WHERE, api)
    bt.locate(a, BEFORE)
    el, other, _ = texts.widen(a.el)
    decisions = [bt.decision(a, {("am", 7): hansard} if hansard else {})]
    return bt.label_row([a], decisions, texts, el, other, [])[0]


def test_labels_come_from_the_decision_and_the_text():
    assert label("Agreed", ["Agreed"], CHANGED, CHANGED) == "edit"
    assert label("Withdrawn", ["Withdrawn"], SAME, SAME) == "no-change"      # only the clause number moved
    assert label("NoDecision", ["Withdrawn"], SAME, SAME) == "no-change"


def test_a_row_is_uncertain_where_the_records_disagree():
    assert label("Agreed", ["Withdrawn"], CHANGED, CHANGED) == "uncertain"
    assert label("Agreed", ["Agreed"], SAME, SAME) == "uncertain"            # agreed, no change
    assert label("Withdrawn", ["Withdrawn"], CHANGED, CHANGED) == "uncertain"
    assert label("Withdrawn", ["Withdrawn"], SAME, CHANGED) == "uncertain"   # it may show at report stage
    assert label("NoDecision", None, SAME, SAME) == "uncertain"


def test_a_refused_proposal_whose_words_arrive_at_report_stage_is_deferred():
    words = "The Secretary of State must consult workers before making any such rules."
    where = "Clause 1, page 1, line 1, at end insert “" + words + "”"
    texts = bt.Texts(BEFORE, SAME, make_print(("g1", 1, "Time", "The limit is three months. " + words)))
    a = amendment("7", where, "Withdrawn")
    el, other, _ = texts.widen(BEFORE.target("clause", 1))
    assert bt.label_row([a], [bt.decision(a, {})], texts, el, other, [])[0] == "deferred"


def test_a_clause_is_followed_by_guid_then_by_heading():
    el = BEFORE.target("clause", 1)
    assert pp.match(el, BEFORE, SAME)[1] == "guid"
    moved = make_print(("zz", 4, "Time", "x"))
    assert pp.match(el, BEFORE, moved)[1] == "heading"
    assert pp.match(el, BEFORE, make_print(("zz", 4, "Other", "x")))[1] == "none"


# ---- names ----------------------------------------------------------------------

def test_one_person_keeps_one_pseudonym():
    names = Names(RULES)
    ann = names.person("Ann Example", "speaker", 1)
    assert names.person("Ms Example", "speaker", 1) == ann
    names.learn_seats("the hon. Member for Upper Anytown (Bob Sample)")
    out = names.replace("Ms Example, Ann Example and the hon. Member for Upper Anytown (Bob Sample) met the Prime Minister.")
    assert out.count(ann) == 2
    for gone in ("Example", "Anytown", "Sample", "Prime Minister"):
        assert gone not in out


def test_a_surname_that_is_a_word_is_left_in_ordinary_text():
    names = Names(RULES)
    pid = names.person("Pat Law", "speaker", 3)
    assert names.replace("The law and the Law Commission, said Mr Law.") == f"The law and the Law Commission, said {pid}."


# ---- second reader's findings -----------------------------------------------------

def schedule(*parts):
    """A schedule whose parts are (guid, number, text) or a heading wrapping such paragraphs."""
    def para(g, n, t):
        return f'<paragraph GUID="{g}" eId="sched_1__para_{n}"><num>{n}</num><content><p>{t}</p></content></paragraph>'

    body = ""
    for part in parts:
        if isinstance(part, dict):
            inner = "".join(para(*p) for p in part["parts"])
            body += f'<hcontainer GUID="{part["guid"]}" eId="sched_1__xhdg_x"><heading>{part["heading"]}</heading>{inner}</hcontainer>'
        else:
            body += para(*part)
    return pp.Print(f'<akomaNtoso xmlns="{pp.AKN[1:-1]}"><body><hcontainer GUID="top" eId="sched_1"><num>Schedule 1</num>'
                    f'{body}</hcontainer></body></akomaNtoso>'.encode())


OLD = schedule(("a", 1, "First old words."), ("b", 2, "Second old words."))
NEW_WORDS = "an inspector may enter any workplace at any reasonable hour"


def test_a_new_heading_over_old_provisions_brings_none_of_them_in():
    new = schedule(("a", 1, "First old words."),
                   {"guid": "h", "heading": "Entry", "parts": [("n", 2, NEW_WORDS), ("b", 3, "Second old words.")]})
    texts = bt.Texts(OLD, new, None)
    a = amendment("7", "Schedule 1, page 1, line 1, at end insert \u201c" + NEW_WORDS + "\u201d")
    shown = "\n".join(pp.render(e) for e in texts.inserted_after(new.by_guid["a"], [a]))
    assert "Entry" in shown and NEW_WORDS in shown
    assert "Second old words" not in shown


def test_a_heading_put_over_old_provisions_alone_is_no_insertion():
    new = schedule(("a", 1, "First old words."), {"guid": "h", "heading": "Entry", "parts": [("b", 2, "Second old words.")]})
    assert bt.Texts(OLD, new, None).inserted_after(new.by_guid["a"], [amendment("7", WHERE)]) == []


def test_an_insertion_leaves_out_another_amendments_words_and_finds_the_next_unit():
    other = "a pension scheme must publish its yearly accounts in full"
    new = schedule(("a", 1, "First old words."), ("n", 2, NEW_WORDS), ("m", 3, other), ("b", 4, "Second old words."))
    texts = bt.Texts(OLD, new, None)
    a = amendment("7", "Schedule 1, page 1, line 1, at end insert \u201c" + NEW_WORDS + "\u201d")
    assert [e.get("GUID") for e in texts.inserted_after(new.by_guid["a"], [a])] == ["n"]
    assert texts.next_unit(OLD.by_guid["a"]).get("GUID") == "b"
    assert texts.next_unit(OLD.by_guid["b"]) is None


def triplet(before, after, label="edit", who="government", role="minister", others=False, number="1"):
    return {"question": "amendment", "before": before, "after": after, "label": label, "amendments": [{"number": number}],
            "speeches": [{"role": role}], "provenance": {"proposers": {number: who}},
            "other_amendments_also_changed_the_text": others}


def test_rows_that_share_a_change_are_marked_and_counted_once():
    rows = [triplet("a", "b"), triplet("a", "b", others=True), triplet("a", "c"),
            triplet("", "", "no-change", number="NC1"), triplet("", "", "no-change", number="NC2")]
    got = bt.mark_changes(rows)
    assert [r["change_group"]["id"] for r in rows] == [1, 1, 2, 3, 4]
    assert rows[0]["change_group"]["rows"] == 2
    assert got["proposal_rows"] == 3 and got["distinct_proposal_pairs"] == 2
    assert got["proposal_rows_sharing_a_pair"] == 2
    assert got["proposal_rows_where_other_amendments_also_changed_the_text"] == 1


@pytest.mark.parametrize("line", [
    "I beg to ask leave to withdraw the amendment.",
    "We will not press our amendments to a Division now, but we reserve the right to come back.",
    "I am happy not to press either amendment 1 or new clause 2, but I ask the Minister to meet us.",
    "Of course we will withdraw the amendment.", "We will press it to a Division.", "I will press the clause to a vote.",
])
def test_an_announced_outcome_is_cut_and_recorded(line):
    kept, cut = bt.cut_outcome("My hon. Friend is right. " + line)
    assert kept == "My hon. Friend is right." and cut == [line]


@pytest.mark.parametrize("line", [
    "I therefore ask the hon. Member to withdraw the amendment.", "I urge him not to press the amendment to a vote.",
    "The power to withdraw one\u2019s labour matters.", "Members vote in a ballot.",
])
def test_argument_about_the_outcome_is_kept(line):
    assert bt.cut_outcome(line) == (line, [])


def test_wide_phrases_are_still_heard():
    for line in ("I ask him to withdraw it.", "We cannot accept the amendment.", "I commend the amendments.", "a Division"):
        assert bt.HEARD.search(line)
    assert not bt.HEARD.search("The clause is clear.")


def test_the_proposer_comes_from_the_record():
    def put(member, party):
        a = amendment("7", WHERE)
        a.raw["sponsors"] = [{"memberId": member, "party": party}] if member else []
        return a

    bt.GOVERNING.clear()
    bt.GOVERNING.add("Blue")
    assert bt.proposer(put(1, "Blue"), {1}) == "government"
    assert bt.proposer(put(2, "Blue"), {1}) == "government backbench"
    assert bt.proposer(put(3, "Red"), {1}) == "opposition"
    assert bt.proposer(put(None, None), {1}) == "not recorded"


def test_the_proposer_table_shows_what_the_role_gives_away():
    got = bt.proposer_table([triplet("a", "b"), triplet("c", "d"), triplet("e", "e", "no-change", "opposition", "member")])
    assert got["by_proposer"] == {"government": {"edit": 2}, "opposition": {"no-change": 1}}
    assert got["share_of_labels_guessed_from_first_speaker_role"] == 1.0


def test_a_row_marked_not_for_training_is_refused_for_training(tmp_path):
    path = tmp_path / "r.jsonl"
    for mark, expected in ((None, 1), ({"allowed": False}, 1), ({"allowed": True}, 0)):
        row = dict(GOOD, **({"training": mark} if mark else {}))
        path.write_text(json.dumps(row) + "\n", encoding="utf-8")
        assert cp.main([str(path), "--for-training"]) == expected
        assert cp.main([str(path)]) == 0


def test_a_refused_download_stops_and_no_fetched_file_can_be_brought_in(tmp_path, monkeypatch):
    calls = []

    def refuse(request, timeout):
        calls.append(request)
        raise fs.urllib.error.HTTPError(request.full_url, 403, "no", {}, None)

    monkeypatch.setattr(fs.urllib.request, "urlopen", refuse)
    with pytest.raises(fs.CacheError):
        fs.Cache(tmp_path, pause=0).get("https://publications.parliament.uk/x.xml")
    assert len(calls) == 1
    monkeypatch.setattr(sys, "argv", ["fetch_sources.py", "--config", "c", "--data", str(tmp_path), "--add", "u", "f"])
    with pytest.raises(SystemExit):
        fs.main()
