"""Invented fixtures only: py -3.12 -m pytest tools/tier0_public -q"""
import pathlib
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import edit_reason_pairs as e

PAGE = ("<html><body><div id='sec_1'><h2>Fees</h2><div id='sec_1__subsec_1'><span class='num'>(1)</span>"
        "<p><span data-page='1' data-line='3'>The club may pay a fee of</span><br>"
        "<span data-page='1' data-line='4'> ten coins to a guest who may ask.</span></p></div></div></body></html>").encode()


def run(order, why="<p>So that a guest named by Lord Sample is sure.</p>"):
    record = {"amendmentId": 7, "explanatoryText": why, "amendmentLines": [
        {"text": "Clause 1, page 1, line " + order, "hangingIndentation": None}]}
    return e.pair(record, e.Print(PAGE), "bill-x")


@pytest.mark.parametrize("order, after", [
    ("3, leave out “may” and insert “must”", "The club must pay a fee of ten coins to a guest who may ask."),
    ("4, after “coins” insert “, at once,”", "The club may pay a fee of ten coins, at once, to a guest who may ask."),
    ("3, leave out “a fee of”", "The club may pay ten coins to a guest who may ask."),
    ("4, leave out from “coins” to “who” and insert “to each”", "The club may pay a fee of ten coins to each who may ask."),
    ("4, at end insert “A guest asks once.”", "The club may pay a fee of ten coins to a guest who may ask. A guest asks once."),
])
def test_change(order, after):
    row = run(order)
    assert row["after"] == "(1) " + after
    assert row["before"][row["start"]:row["end"]] == row["old"]


def test_row_says_where_it_comes_from_and_loses_the_name():
    row = run("3, leave out “may” and insert “must”")
    assert "Sample" not in row["reason"] and row["split_group"] == "bill-x" and row["provenance"]["model_text"] is False


@pytest.mark.parametrize("order", ["3, leave out “absent”", "9, leave out “may”", "3, leave out lines 3 to 4",
                                   "3, leave out “may”, leave out “fee”"])
def test_refused(order):
    with pytest.raises(e.Refused):
        run(order)


def test_no_statement_is_refused():
    with pytest.raises(e.Refused):
        run("3, leave out “may”", why="")
