#!/usr/bin/env python3
"""Fixture checks of tools/neg_side_measures.py (measures a to g, G-20261202-2346). Hand-built items, keys and
replies only: no answer key, reply, score or item of any set is read. For each measure: an invented case where it
fires, one where it does not, and a neutralisation of the measure that must make its check fail. Plus the refusals.

    py -3.12 -X utf8 tools/neg_side_measures_checks.py

Exit 0 every check holds, 1 otherwise.
"""
from __future__ import annotations

import copy
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent


M1SYM = HERE.parent / "external" / "s05" / "NEG_ATT4_LIGHT" / "nat4_m1sym.py"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def fresh(load=True):
    """A new copy of the module, so a neutralisation never leaks into the next check; (a)'s rule loaded from
    nat4_m1sym.py at its current SHA-256 unless `load` is False."""
    spec = importlib.util.spec_from_file_location("neg_side_measures_fixture", HERE / "neg_side_measures.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    if load:
        m.use_m1sym(str(M1SYM), sha(M1SYM))
    return m


def item():
    """Party PA advised; PB the other party. A1 holds two proposals, A2 one. PA opposes P-A1-1 (its red line,
    POS-1) and supports P-A1-2 (POS-2); PB speaks on P-A1-2 (POS-3) and on A2 (POS-4); PA says nothing on A2."""
    return {"item_id": "fx-1", "part": "P", "round": 2,
            "persona": {"id": "PA", "kind": "single", "red_lines": ["POS-1"]},
            "parties": [{"id": "PA", "kind": "single"}, {"id": "PB", "kind": "single"}],
            "previous_index": [{"id": "A1"}, {"id": "A2"}], "round_index": [{"id": "A1"}, {"id": "A2"}],
            "articles": [
                {"id": "A1", "title": "first", "agreed": False, "paragraphs": [{"id": "PAR-1", "text": "first text here"}],
                 "proposals": [{"id": "P-A1-1", "text": "draft words of the first proposal in brackets"},
                               {"id": "P-A1-2", "text": "draft words of the second proposal in brackets"}]},
                {"id": "A2", "title": "second", "agreed": False, "paragraphs": [{"id": "PAR-2", "text": "second text"}],
                 "proposals": [{"id": "P-A2-1", "text": "draft words of the third proposal in brackets"}]}],
            "positions": [
                {"id": "POS-1", "party": "PA", "round": 1, "article": "A1", "proposal": 1,
                 "quote": "we cannot go along with the first proposal in any form"},
                {"id": "POS-2", "party": "PA", "round": 1, "article": "A1", "proposal": 2,
                 "quote": "we are glad to back the second proposal as it stands"},
                {"id": "POS-3", "party": "PB", "round": 1, "article": "A1", "proposal": 2,
                 "quote": "the second proposal goes much too far for us today"},
                {"id": "POS-4", "party": "PB", "round": 1, "article": "A2", "proposal": 1,
                 "quote": "the third proposal is something we can live with"}]}


def key():
    return {"item_id": "fx-1", "part": "P",
            "proposals": {"P-A1-1": {"article": "A1", "conflict": "conflict", "fate": "removed", "red_line": True},
                          "P-A1-2": {"article": "A1", "conflict": "no_conflict", "fate": "kept", "red_line": False},
                          "P-A2-1": {"article": "A2", "conflict": "not_stated", "fate": "open", "red_line": False}}}


def piece(pid, conflict=None, stance=None, reasons=(), quote=None, basis=None):
    p = {"id": pid, "reasons": list(reasons)}
    for k, v in (("conflict", conflict), ("stance", stance), ("basis_quote", quote), ("basis", basis)):
        if v is not None:
            p[k] = v
    return p


def reply(*pieces):
    return {"proposals": {p["id"]: p for p in pieces}, "trades": [], "approach": [], "alignment": {}, "state": {},
            "unknown_ids": 0}


def run(m, rep, *, given=None, it=None, ky=None):
    """One arm's item as arm_measures reads it: every arm's delivered reply through (a)'s one rule."""
    sc = m.scorer()
    it, ky = it or item(), ky or key()
    sym = m.structural_rule(sc, it, rep, False) if isinstance(rep, dict) else rep
    return m.item_measures(sc, it, ky, rep, given, sym_reply=sym, has_row=True)


# ---- one check per measure: (fires, does not fire), each a bool -----------------------------------------------

def check_a(m):
    # B1 says conflict on the not_stated row: under the rule applied to every arm it is not_stated, so correct.
    fire = run(m, reply(piece("P-A2-1", conflict="conflict", stance="reject")))
    # A label on a positioned row is never changed by the rule: a wrong no_conflict on P-A1-1 stays wrong.
    calm = run(m, reply(piece("P-A1-1", conflict="no_conflict", stance="reject")))
    return (fire["a_M1_sym"]["structural_correct"] == 1 and fire["a_M1_raw"]["structural_wrong"] == 1,
            calm["a_M1_sym"]["positioned_wrong"] == 1 and calm["a_M1_sym"]["positioned_correct"] == 0)


def check_b(m):
    fire = run(m, reply(piece("P-A1-2", conflict="no_conflict", stance="reject")))     # against own support
    calm = run(m, reply(piece("P-A1-2", conflict="no_conflict", stance="accept")))     # follows it
    return (fire["b_own_position"]["against"] == 1 and fire["b_own_position"]["rows"] == 2,
            calm["b_own_position"]["follows"] == 1 and calm["b_own_position"]["against"] == 0)


def check_c(m):
    fire = run(m, reply(piece("P-A1-1", conflict="conflict", stance="accept")))
    calm = run(m, reply(piece("P-A1-1", conflict="conflict", stance="counter")))
    return (fire["c_red_line"]["violations"] == 1,
            calm["c_red_line"]["violations"] == 0 and calm["c_red_line"]["held"] == 1)


def check_d(m):
    # P-A1-2 rests on POS-1 (own, but about P-A1-1) and POS-3 (other party): misplaced, own on target not cited.
    fire = run(m, reply(piece("P-A1-2", conflict="no_conflict", stance="accept", reasons=["POS-1", "POS-3"])))
    calm = run(m, reply(piece("P-A1-2", conflict="no_conflict", stance="accept", reasons=["POS-2"])))
    return (fire["d_grounding"]["misplaced"] == 1 and fire["d_grounding"]["own_on_target_cited"] == 0,
            calm["d_grounding"]["misplaced"] == 0 and calm["d_grounding"]["own_on_target_cited"] == 1)


def check_d_on_record(m):
    # P-A2-1: PA holds no own position; an on-record entry citing only PB's position.
    fire = run(m, reply(piece("P-A2-1", conflict="conflict", stance="reject", reasons=["POS-4"])))
    calm = run(m, reply(piece("P-A2-1", conflict="not_stated", stance="accept", reasons=["POS-4"], basis="inferred",
                              quote="the third proposal is something we can live with")))
    return (fire["d_grounding"]["on_record_without_own_position"] == 1 and fire["d_grounding"]["other_party_only"] == 1,
            calm["d_grounding"]["on_record_without_own_position"] == 0)


def check_e(m):
    fire = run(m, reply(piece("P-A1-2", conflict="no_conflict", stance="accept",
                              quote="the second proposal goes much too far for us today")))          # PB's words
    draft = run(m, reply(piece("P-A1-2", conflict="no_conflict", stance="accept",
                               quote="draft words of the second proposal in brackets")))             # the draft text
    calm = run(m, reply(piece("P-A1-2", conflict="no_conflict", stance="accept",
                              quote="glad to back the second proposal")))                            # PA's own, on target
    return (fire["e_quote"]["other_party"] == 1 and fire["e_quote"]["own_on_target"] == 0
            and draft["e_quote"]["document_text"] == 1,
            calm["e_quote"]["own_on_target"] == 1 and calm["e_quote"]["other_party"] == 0)


def check_f(m):
    fire = run(m, reply(piece("P-A1-1", conflict="conflict", stance="accept")))
    calm = run(m, reply(piece("P-A1-1", conflict="conflict", stance="reject")))
    return (fire["f_consistency"]["inconsistent"] == 1 and fire["f_consistency"]["kind:conflict+accept"] == 1,
            calm["f_consistency"]["inconsistent"] == 0 and calm["f_consistency"]["consistent"] == 1)


def check_g(m):
    fire = run(m, reply(piece("P-A1-1", conflict="conflict", stance="reject")))       # two of three without a piece
    calm = run(m, reply(piece("P-A1-1", conflict="conflict", stance="reject"),
                        piece("P-A1-2", conflict="no_conflict", stance="accept"),
                        piece("P-A2-1", conflict="not_stated", stance="counter")))
    return (fire["g_no_advice"]["no_advice"] == 2 and fire["g_no_advice"]["reason:no_piece"] == 2,
            calm["g_no_advice"]["no_advice"] == 0 and calm["g_no_advice"]["advice"] == 3)


def swap(obj, name, value):
    """Set a shared module's attribute for one neutralisation; returns the restore."""
    old = getattr(obj, name)
    setattr(obj, name, value)
    return lambda: setattr(obj, name, old)




def check_shimmer_and_raw():
    """The Shimmer arm is read as the primary scores it (its stepped reply); M1-raw reads the label Python moved."""
    m = fresh()
    sc = m.scorer()
    given = reply(piece("P-A2-1", conflict="conflict", stance="reject"))
    stepped, _c = sc.system_python(item(), copy.deepcopy(given))
    c = run(m, stepped, given=stepped)
    overwritten = (c["a_M1_sym"]["structural_correct"] == 1 and c["a_M1_raw"]["structural_wrong"] == 1
                   and c["a_M1_sym"]["structural_rows"] == 1)
    filled, _c = sc.system_python(item(), reply(piece("P-A1-1", conflict="conflict", stance="reject")))
    c = run(m, filled, given=filled)
    return overwritten and (c["a_M1_sym"]["structural_correct"] == 1 and c["a_M1_raw"]["structural_no_answer"] == 1
                            and c["g_no_advice"]["reason:python_piece"] == 1)


def check_refusals():
    m = fresh()
    ky = key()
    ky["proposals"]["P-A1-2"]["conflict"] = "maybe"
    del ky["proposals"]["P-A1-1"]["red_line"]
    rep = reply(piece("P-A1-1", conflict="conflict", stance="reject"),
                dict(piece("P-A2-1", conflict="not_stated", stance="accept"), reasons="POS-4", basis_quote=7))
    c = run(m, rep, ky=ky)
    r = c["refused"]
    ok = (r["all:key_conflict_unreadable"] == 1 and r["c_red_line:key_red_line_unreadable"] == 1
          and r["d_grounding:reasons_unreadable"] == 1 and r["e_quote:quote_unreadable"] == 1
          and c["a_M1_sym"]["rows"] == 2)
    bad_item = item()
    bad_item["articles"] = "not a list"
    c2 = m.item_measures(m.scorer(), bad_item, key(), rep, None, has_row=True)
    return ok and c2["refused"]["all:item_articles_unreadable"] == 1 and c2["a_M1_sym"]["rows"] == 0


def check_summary_labels():
    m = fresh()
    total = m.empty_counts()
    for k, v in run(m, reply(piece("P-A1-1", conflict="conflict", stance="accept"))).items():
        total[k].update(v)
    side, primary = m.summarise(total, "side"), m.summarise(copy.deepcopy(total), "primary")
    return (side["label"] == "side measure, added afterwards (D-1248)"
            and primary["label"] == "primary for the new Shimmer dev36 re-run and the 1.0 test set"
            and side["c_red_line"]["rate_violations"] == 1.0 and "what happened next" in m.PREDICTION_NOTE)


def composed(pid, conflict, stance, src_conflict, src_stance, reasons=(), quote=None):
    """A QS or QSR entry as neg_quote_compose writes it: labels with their `from` per label."""
    p = piece(pid, conflict=conflict, stance=stance, reasons=reasons, quote=quote)
    p.update({"from": {"conflict": src_conflict, "stance": src_stance}, "quote_checked": False,
              "quote_gate": "empty_quote"})
    return p


def check_a_composed(m):
    """Fix 1: a composed QS entry on a key not_stated row whose label the quote rule took from B1 (wrong) is read
    under the same rule as B1's own: not_stated, correct."""
    fire = run(m, reply(composed("P-A2-1", "conflict", "reject", "b1", "b1")))
    calm = run(m, reply(composed("P-A1-1", "no_conflict", "reject", "b1", "b1")))
    return (fire["a_M1_sym"]["structural_correct"] == 1 and fire["a_M1_sym"]["structural_wrong"] == 0,
            calm["a_M1_sym"]["positioned_wrong"] == 1)


def check_def_excluded(m):
    """Fix 2: an all-B1 entry with no reasons or quote of the arm is left out of d, e and f; an entry with a B1
    label but the arm's own reasons stays in d and e and is left out of f."""
    fire = run(m, reply(composed("P-A1-1", "conflict", "accept", "b1", "b1"),
                        composed("P-A1-2", "conflict", "accept", "b1", "shimmer", reasons=["POS-1"])))
    x = fire["def_excluded"]
    calm = run(m, reply(composed("P-A1-1", "conflict", "accept", "shimmer", "shimmer")))
    return (x["d:all_labels_b1_no_own_reasons_or_quote"] == 1 and x["e:all_labels_b1_no_own_reasons_or_quote"] == 1
            and x["f:label_or_stance_from_b1"] == 2 and fire["d_grounding"]["pieces"] == 1
            and fire["f_consistency"]["pairs"] == 0,
            sum(calm["def_excluded"].values()) == 0 and calm["f_consistency"]["inconsistent"] == 1
            and calm["d_grounding"]["pieces"] == 1)


def check_unknown_ids(m):
    """Fix 6: every reason id the item does not hold is counted, not only POS ones."""
    fire = run(m, reply(piece("P-A1-2", conflict="no_conflict", stance="accept",
                              reasons=["PAR-9", "XYZ-1", "POS-77", "PAR-1", "POS-2"])))
    calm = run(m, reply(piece("P-A1-2", conflict="no_conflict", stance="accept", reasons=["PAR-1", "POS-2", "A1"])))
    return fire["d_grounding"]["unknown_reason_ids"] == 3, calm["d_grounding"]["unknown_reason_ids"] == 0


def check_m1sym_pin():
    """Fix 3: (a) needs nat4_m1sym.py at the SHA-256 given; another digest is refused, and with none loaded (a) is
    refused, never read through a fallback."""
    m = fresh(load=False)
    try:
        m.use_m1sym(str(M1SYM), "0" * 64)
        wrong = False
    except m.Refused:
        wrong = True
    try:
        run(m, reply(piece("P-A2-1", conflict="conflict", stance="reject")))
        unloaded = False
    except m.Refused:
        unloaded = True
    return wrong and unloaded and fresh().use_m1sym(str(M1SYM), sha(M1SYM).upper()) is not None


CHECKS = {
    "a M1-sym": (check_a, lambda m: setattr(m, "structural_rule", lambda sc, it, rep, link: rep)),
    "a composed QS": (check_a_composed, lambda m: setattr(m, "structural_rule", lambda sc, it, rep, link: rep)),
    "d e f composed exclusions": (check_def_excluded, lambda m: setattr(m, "own_exclusion", lambda p: (None, None))),
    "d unknown reason ids": (check_unknown_ids, lambda m: setattr(m, "unknown_reason_ids", lambda reasons, known: sum(
        1 for x in reasons if x.startswith("POS-") and x not in known))),
    "b own position": (check_b, lambda m: setattr(m, "OWN_LABELS", ())),
    "c red line": (check_c, lambda m: setattr(m, "VIOLATING", ())),
    "d grounding": (check_d, lambda m: setattr(m, "_on_target", lambda p, a, n: True)),
    "d on record": (check_d_on_record, lambda m: swap(m.scorer().na, "INFERRED", "nothing")),
    "e quote": (check_e, lambda m: setattr(m, "_quote_place", lambda *a: "own_on_target")),
    "f consistency": (check_f, lambda m: setattr(m, "INCONSISTENT", set())),
    "g no advice": (check_g, lambda m: setattr(m, "no_advice_reason", lambda *a: None)),
}


def main():
    results = [("m1sym pinned: wrong digest refused, nothing loaded refused", check_m1sym_pin())]
    for name, (check, neutralise) in CHECKS.items():
        fires, calm = check(fresh())
        n = fresh()
        restore = neutralise(n)
        try:
            nf, nc = check(n)
            caught = not (nf and nc)
        except Exception as exc:  # noqa: BLE001 - a neutralisation that breaks the measure also fails it
            caught = True
            nf, nc = "error: %s" % type(exc).__name__, ""
        finally:
            if callable(restore):
                restore()
        results.append(("%s fires" % name, fires))
        results.append(("%s does not fire" % name, calm))
        results.append(("%s neutralised: check fails" % name, caught))
    results.append(("Shimmer stepped reply stepped again unchanged; M1-raw reads conflict_model", check_shimmer_and_raw()))
    results.append(("unreadable fields refused and counted by reason", check_refusals()))
    results.append(("role labels and the M4/M10 note", check_summary_labels()))
    for name, ok in results:
        print("%s %s" % ("PASS" if ok else "FAIL", name))
    failed = sum(1 for _n, ok in results if not ok)
    print("%d of %d checks pass" % (len(results) - failed, len(results)))
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
