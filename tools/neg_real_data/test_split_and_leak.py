"""The split by whole document and the leak check, on made-up rows: no real name, no network. Each refusal and each
detector is shown firing on a planted fault and silent on a sound row; `without` removes a guard and shows that the
refusal was its doing."""
import copy
import json
import pathlib
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).parent))

import leak_check as lc  # noqa: E402
import split_rows as sr  # noqa: E402
from test_neg_real_data import GOOD  # noqa: E402

@pytest.fixture(autouse=True)
def few_shuffles(monkeypatch):
    monkeypatch.setattr(lc, "SHUFFLES", 20)



def text(n, size=12):
    """Words no other n shares."""
    return " ".join("t%dq%d" % (n, k) for k in range(size))


def row(n, label="edit", group="uk-bill-1", data="set_a", **more):
    out = copy.deepcopy(GOOD)
    out["provenance"]["document_id"] = group
    out["provenance"]["proposers"] = {"1": "opposition"}
    out.update(id="%s-%03d-1" % (data, n), split_group=group, label=label, question="amendment", debate_group=n,
               training={"allowed": True}, outcome_heard_in_speeches=False, clause={"heading": "Time", "unit": "clause"},
               before=text(n), after=text(n) + (" " + text(n + 5000) if label == "edit" else ""),
               amendments=[{"number": str(n), "where": "Clause 1", "text": text(n + 1000), "explanatory_statement": "It."}],
               speeches=[{"speaker": "Person_1", "role": "member", "text": text(n + 2000)}])
    out.update(more)
    return out


def plan(train=("uk-bill-1",), test=(), used=()):
    return {"documents": [{"group": g, "side": s, "reason": "because"} for s, gs in (("train", train), ("test", test)) for g in gs],
            "used_in_training": list(used)}


TWO = plan(test=("uk-bill-2",))


def rows():
    return [row(1), row(2, "no-change"), row(3, group="uk-bill-2", data="set_b")]


# ---- the split ----------------------------------------------------------------

def test_whole_documents_go_to_one_side_the_same_each_time():
    sides, left_out = sr.split(rows(), TWO)
    assert [r["id"] for r in sides["train"]] == ["set_a-001-1", "set_a-002-1"]
    assert [r["id"] for r in sides["test"]] == ["set_b-003-1"] and not left_out
    assert sr.split(rows()[::-1], TWO)[0]["test"] == sides["test"] and sr.empty_notes(sides) == []


def test_a_row_barred_from_training_is_left_out_of_both_sides():
    sides, left_out = sr.split(rows() + [row(4, training={"allowed": False, "why_not": ["x"]})], TWO)
    assert len(sides["train"]) == 2 and sum(left_out.values()) == 1


def test_the_committed_plan_trains_the_one_bill_and_leaves_the_test_side_empty():
    committed = json.loads(sr.PLAN.read_text(encoding="utf-8"))
    assert sr.read_plan(committed) == {"uk-bill-3737": "train"}
    sides, _ = sr.split([row(1, group="uk-bill-3737")], committed)
    assert len(sides["train"]) == 1 and "TEST SIDE IS EMPTY" in sr.empty_notes(sides)[0]
    assert len(sr.empty_notes({"train": [], "test": []})) == 2


@pytest.mark.parametrize("bad, says", [
    (plan(test=("uk-bill-1",)), "both sides"),
    (plan(test=("uk-bill-2",), used=("uk-bill-2",)), "used in training"),
    ({"documents": [{"group": "uk-bill-1", "side": "train", "reason": " "}], "used_in_training": []}, "no reason"),
    ({"documents": [{"group": "uk-bill-1", "side": "dev", "reason": "x"}], "used_in_training": []}, "no id or side"),
])
def test_a_bad_plan_is_refused(bad, says):
    with pytest.raises(sr.Refused, match=says):
        sr.split(rows(), bad)


def test_the_real_bill_cannot_be_moved_to_the_test_side():
    moved = json.loads(sr.PLAN.read_text(encoding="utf-8"))
    moved["documents"][0]["side"] = "test"
    with pytest.raises(sr.Refused, match="used in training"):
        sr.read_plan(moved)


def test_an_undeclared_document_is_refused_even_on_a_row_left_out():
    with pytest.raises(sr.Refused, match="undeclared"):
        sr.split(rows(), plan())
    with pytest.raises(sr.Refused, match="undeclared"):
        sr.split([row(1), row(2, group="uk-bill-9", training={"allowed": False})], TWO)
    with pytest.raises(sr.Refused, match="undeclared"):
        sr.split([dict(row(1), split_group=None)], TWO)


def test_a_row_naming_two_documents_and_a_repeated_id_are_refused():
    with pytest.raises(sr.Refused, match="two documents"):
        sr.split([dict(row(1), split_group="uk-bill-2")], TWO)
    with pytest.raises(sr.Refused, match="repeats"):
        sr.split([row(1), row(1)], TWO)


@pytest.mark.parametrize("copied", [
    lambda a: {"before": a["before"]},
    lambda a: {"before": a["after"]},                      # the next print of the same bill, under another id
    lambda a: {"amendments": a["amendments"]},
    lambda a: {"speeches": a["speeches"]},
])
def test_a_near_copy_across_the_sides_is_refused(copied, monkeypatch):
    a = row(1)
    b = row(3, group="uk-bill-2", data="set_b", **copied(a))
    with pytest.raises(sr.Refused, match="near-copies"):
        sr.split([a, b], TWO)
    monkeypatch.setattr(lc, "NEAR", 2)                     # without the guard
    assert sr.split([a, b], TWO)[0]["test"]


def test_the_index_list_holds_training_documents_only(monkeypatch):
    all_rows = rows()
    good = sr.index_list(sr.split(all_rows, TWO)[0]["train"])
    assert sr.check_index(good, all_rows, TWO) == 2
    with pytest.raises(sr.Refused, match="twice"):
        sr.check_index(good + good[:1], all_rows, TWO)
    with monkeypatch.context() as m:
        m.setattr(sr, "barred", lambda r: ["barred"] if r["id"] == good[0]["id"] else [])
        with pytest.raises(sr.Refused, match="left out: barred"):
            sr.check_index(good, all_rows, TWO)
    for bad in ({"id": "set_b-003-1", "split_group": "uk-bill-2"}, {"id": "set_b-003-1", "split_group": "uk-bill-1"},
                {"id": "set_b-003-1"}, {"id": "nobody"}):
        with pytest.raises(sr.Refused, match="the index names"):
            sr.check_index(good + [bad], all_rows, TWO)
    monkeypatch.setattr(sr, "side_of", lambda *_: "train")     # without the guard
    assert sr.check_index(good + [{"id": "set_b-003-1", "split_group": "uk-bill-2"}], all_rows, TWO) == 3


def test_the_command_writes_outside_the_repository_and_names_the_empty_side(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(sr, "PLAN", tmp_path / "plan.json")
    sr.PLAN.write_text(json.dumps(plan()), encoding="utf-8")
    src = tmp_path / "triplets.jsonl"
    src.write_text("".join(json.dumps(r) + "\n" for r in rows()[:2]), encoding="utf-8")
    assert sr.main(["--triplets", str(src), "--out", str(tmp_path / "out")]) == 0
    assert "TEST SIDE IS EMPTY" in capsys.readouterr().out
    assert sorted(p.name for p in (tmp_path / "out").iterdir()) == ["retrieval_input.jsonl", "train.jsonl"]
    assert sr.main(["--triplets", str(src), "--check-index", str(tmp_path / "out" / "retrieval_input.jsonl")]) == 0
    assert sr.main(["--triplets", str(src), "--out", str(tmp_path / "out")]) == 1
    assert sr.main(["--triplets", str(src), "--out", str(lc.ROOT / "never_written")]) == 1
    sr.PLAN.write_text(json.dumps(plan(train=(), test=("uk-bill-1",))), encoding="utf-8")
    assert sr.main(["--triplets", str(src), "--check-index", str(tmp_path / "out" / "retrieval_input.jsonl")]) == 1


# ---- the leak check -------------------------------------------------------------

def views(n=60, change=lambda r, edit: r, **more):
    """Sound rows, half of each label, with a fault `change` plants."""
    out = []
    for k in range(n):
        edit = (k * 7919 // 3) % 2 == 0
        out.append(change(row(k, "edit" if edit else "no-change", **more), edit))
    return [lc.view(r) for r in out]


def test_sound_rows_are_flagged_for_nothing_but_the_single_document():
    got = lc.report(views())
    assert got["flags"] == ["one document only"], got["flags"]
    assert got["guesses"] and not got["outcome_told"]["stated"]["rows"]


def speech(r, words):
    r["speeches"][0]["text"] += " " + words
    return r


@pytest.mark.parametrize("words, told", [
    ("Amendment 4 was agreed to.", True), ("Amendment 4 withdrawn.", True), ("The Committee divided.", True),
    ("If the amendment is agreed to, it helps.", False), ("I ask that the amendment be withdrawn.", False),
])
def test_an_outcome_stated_in_the_input_is_found(words, told):
    r = speech(row(1), words)
    assert lc.outcome_told([lc.view(r)])["stated"] == (["set_a-001-1"] if told else [])
    r = row(1)
    r["amendments"][0]["explanatory_statement"] = words
    assert lc.outcome_told([lc.view(r)])["stated"] == (["set_a-001-1"] if told else [])


def test_the_governments_side_is_found():
    assert lc.outcome_told([lc.view(speech(row(1), "This government amendment is minor."))])["government_side_named"]
    assert not lc.outcome_told([lc.view(row(1))])["government_side_named"]


def test_a_target_in_the_input_is_found():
    r = row(1)
    assert lc.target_told([lc.view(r)]) == {"whole": [], "elsewhere": [], "new_words_given": []}
    assert lc.target_told([lc.view(speech(row(1), r["after"]))])["whole"] == ["set_a-001-1"]
    later = row(2, "no-change", before=r["after"], after=r["after"])
    assert lc.target_told([lc.view(r), lc.view(later)])["elsewhere"] == ["set_a-001-1"]
    r["amendments"][0]["text"] = text(5001)
    assert lc.target_told([lc.view(r)])["new_words_given"] == ["set_a-001-1"]
    assert "a target's new wording stands in another row's input" in lc.report([lc.view(row(1)), lc.view(later)])["flags"]


def test_the_same_amendments_under_two_labels_are_found():
    a, b = row(1), row(2, "no-change")
    b["amendments"] = copy.deepcopy(a["amendments"])
    assert lc.alike([lc.view(a), lc.view(b)])["amendments"] == [("set_a-001-1", "set_a-002-1", False)]
    assert "nearly the same amendments under different labels" in lc.report([lc.view(a), lc.view(b)])["flags"]


def test_a_label_all_but_missing_is_flagged_and_teaches_no_guess():
    got = lc.report([lc.view(row(k, "edit" if k else "no-change")) for k in range(20)])
    assert "a label is all but missing" in got["flags"] and got["guesses"] == {}


def planted(name):
    def change(r, edit):
        n = int(r["id"].split("-")[1])
        if name == "which_set":
            r["id"] = r["id"].replace("set_a", "set_a" if edit else "set_b")
        elif name == "stage":
            r["stage"] = "report" if edit else "committee"
        elif name == "row_number":
            r["id"] = "set_a-%03d-1" % (n + (0 if edit else 500))
        elif name == "amendment_number":
            r["amendments"][0]["number"] = str(n + (0 if edit else 500))
        elif name == "proposer":
            r["provenance"]["proposers"]["1"] = "government" if edit else "opposition"
        elif name == "how_the_clause_was_cut":
            r["clause"]["unit"] = "part" if edit else "whole"
        elif name == "two_provisions_shown":
            r["clause"]["unit"] = lc.BESIDE if edit else "whole"
        elif name == "clause_text_length":
            r["before"] += "" if edit else "x" * 500
        elif name == "page_number":
            r["amendments"][0]["where"] = "Clause 1, page %d" % (n + (0 if edit else 500))
        elif name == "speech_count" and not edit:
            r["speeches"] = [dict(s, text=s["text"][:len(s["text"]) // 2]) for s in r["speeches"] * 2]
        elif name == "speeches_length" and not edit:
            speech(r, "x" * 500)
        elif name == "amendment_count" and not edit:
            r["amendments"] = r["amendments"] * 2
        elif name == "amendments_length" and not edit:
            r["amendments"][0]["text"] += "x" * 500
        elif name == "explanatory_statement" and not edit:
            del r["amendments"][0]["explanatory_statement"]
        elif name == "house_by_its_words" and not edit:
            speech(r, "noble")
        elif name == "government_side_named" and edit:
            speech(r, "It is a government amendment")
        elif name == "words_of_the_clause":
            r["before"] += " yes indeed" if edit else " no never"
        return r
    return change


@pytest.mark.parametrize("name", [*lc.FEATURES, "words_of_the_clause"])
def test_each_guess_is_found_when_planted(name):
    got = lc.report(views(change=planted(name)))
    assert got["guesses"]["edit"][name]["flagged"] and "edit is guessed from " + name in got["flags"]


def test_any_field_of_any_number_of_answers_can_be_the_label():
    made = []
    for k in range(90):
        r = row(k, "uncertain", advice={"process": ["ask", "offer", "hold"][k * 7 % 3]})
        del r["label"]
        if r["advice"]["process"] == "hold":
            r["speeches"] *= 2
        made.append(r)
    got = lc.check(made + [row(200)], "advice.process")          # the last row has no such answer
    assert got["usable"]["labels"] == {"ask": 30, "offer": 30, "hold": 30} and set(got["usable"]["guesses"]) == {"ask", "offer", "hold"}
    assert "hold is guessed from speech_count" in got["usable"]["flags"] and set(got) == {"usable", "usable/set_a"}
    with pytest.raises(ValueError, match="no single value"):
        lc.check([row(1)], "amendments")
    assert sr.split(made, plan())[0]["train"] == made             # the split reads no answer


def test_every_feature_has_a_planted_fault():
    plain = [row(k, "edit") for k in range(1)] + [row(1, "no-change")]
    for name in lc.FEATURES:
        read = lc.FEATURES[name][2]
        a, b = (lc.view(planted(name)(copy.deepcopy(r), e)) for r, e in zip(plain, (True, False)))
        assert read(a) != read(b), name


def test_a_value_tied_to_one_label_is_found_where_the_guess_is_too_weak():
    def change(r, edit):
        if edit and int(r["id"].split("-")[1]) % 3:
            r["clause"]["unit"] = lc.BESIDE
        return r
    got = lc.report(views(40, change=change))
    assert got["under_one_label_alone"]["two_provisions_shown"]["True"]["label"] == "edit"
    assert "two_provisions_shown stands under one label alone" in got["flags"]


def test_rows_of_one_debate_or_one_text_are_never_learned_and_guessed_apart():
    a, b, c = row(1), row(2, debate_group=1), row(3, speeches=row(1)["speeches"])
    names = lc.kin([lc.view(r) for r in (a, b, c, row(4))])
    assert names[0] == names[1] == names[2] != names[3]
    seen = []
    groups = ["g%d" % (n // 2) for n in range(40)]

    def learn(xs, ys):
        seen.append(set(xs))
        return lambda x: True
    lc.crossed(list(range(40)), [True] * 40, groups, learn)
    assert all((n in s) == (n + 1 in s) for s in seen for n in range(0, 40, 2))


def test_the_report_holds_no_text(tmp_path):
    src, out = tmp_path / "t.jsonl", tmp_path / "r.json"
    src.write_text("".join(json.dumps(row(k, "edit" if k % 2 else "no-change")) + "\n" for k in range(30)), encoding="utf-8")
    assert lc.main(["--triplets", str(src), "--out", str(out)]) == 1
    said = out.read_text(encoding="utf-8")
    assert set(json.loads(said)) == {"usable", "advice_form", "advice_form/set_a"}
    assert "t1q" not in said and "t1001q" not in said
    with pytest.raises(ValueError, match="inside the repository"):
        lc.main(["--triplets", str(src), "--out", str(lc.ROOT / "never_written.json")])
