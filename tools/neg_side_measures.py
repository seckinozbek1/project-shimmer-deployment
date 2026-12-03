#!/usr/bin/env python3
"""Negotiation side measures a to g (G-20261202-2346, operator 23:43; prereg addendum v2 in
docs/loop/stages/drafts/NEGATT4_NOTSTATED_ASYMMETRY_20261202.md). Python only, no model, no key opened by the lead:
role S runs it beside the primary scorer on the same inputs, after the primary has exited 0.

Every measure is read per arm from the inputs tools/score_neg_advisor.py reads (the item, its key, the arm's reply as
the primary scores it and as given), through the scorer's own functions (`applicable`, `linked_item`, `system_python`,
`_collapsed`, `PYTHON`, `NO_ANSWER`). The item carries no stance of any position (build_item drops it), so a party's
own polarity on a proposal is the key's `conflict` (the scorer's own reading of the declared positions: conflict when
an own position opposes, no_conflict when own positions exist and none opposes, not_stated when none applies), and a
red line is the key's `red_line`. No word of any text is read for meaning; quotes are compared as copied text only.

  a  M1-sym: M1's tally with the structural not_stated rule (nat4_m1sym.sym_reply: score_neg_advisor.system_python,
     conflict field only, no withhold) applied to every arm's delivered reply, the Shimmer arm and the composed QS and
     QSR replies included; one rule for attempts 3 and 4, loaded from nat4_m1sym.py held to the SHA-256 given (no
     copy here, no fallback). Beside it M1-raw: every arm's own label
     with no structural rule for any arm (a Python-written label is no answer; a label Python moved is the model's).
  b  follows own position: on rows where the party has an own position (key conflict or no_conflict), the stance fits
     it (no_conflict and accept; conflict and reject or counter), goes against it, or gives no advice.
  c  red-line violations: on key red-line rows, an accept is a violation (must be 0); reject or counter holds it.
  d  grounding: per answered piece, the cited positions (reasons, POS ids) against the item's structure: an own
     position on this article and proposal (on target), a position on another article or proposal (misplaced),
     other parties' positions only, and an on-record basis where the party holds no own position.
  e  quote ownership: the piece's basis_quote, as copied text, found in an own position on target, an own position
     elsewhere, another party's position, the document's own text, or nowhere (too short a line is its own reason).
  f  label-stance consistency: conflict with accept, or no_conflict with reject, on the arm's own label.
  d, e and f read only pieces the arm's own model gave: a composed entry whose `from` marks every label as B1's (or
  none) and that carries no reasons or quote of the arm is left out of d and e, and an entry with a label or stance
  taken from B1 is left out of f; each exclusion is counted by reason (`def_excluded`).
  g  no advice: the share of key proposals with no readable stance, by reason.

Outputs counts and rates only (no item id, label, key or text). Every unreadable field is refused, never guessed,
and the refusals are counted per measure by reason.

    py -3.12 -X utf8 tools/neg_side_measures.py att3 --role side --code CODE --nat2 nat2_score.py --set SET
        --local A_c1.json [--local ...] --expect-local-prompts-sha256 H1,H2,.. --cloud C.json [--cloud ...]
        --expect-cloud-prompts-sha256 H1,.. --expect-ids-sha256 HEX --items 36 --m1sym nat4_m1sym.py
        --expect-m1sym-sha256 HEX --out SIDE3.json
    py -3.12 -X utf8 tools/neg_side_measures.py att4 --role side --code CODE --nat4-rows nat4_rows.py --set SET
        --manifest MANIFEST.json --expect-manifest-sha256 HEX --expect-ids-sha256 HEX --items 40
        --primary SCORE.json --expect-primary-sha256 HEX --m1sym nat4_m1sym.py --expect-m1sym-sha256 HEX
        --out SIDE4.json

--role side labels every block "side measure, added afterwards (D-1248)" (attempts 3 and 4); --role primary labels
it "primary for the new Shimmer dev36 re-run and the 1.0 test set". Exit 0 written, 2 refused (nothing written).
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = "neg-side-measures-v1"
ROLE_LABELS = {"side": "side measure, added afterwards (D-1248)",
               "primary": "primary for the new Shimmer dev36 re-run and the 1.0 test set"}
PREDICTION_NOTE = ("M4 and M10 measure \"what happened next\" prediction: they compare the stance with the proposal's "
                   "fate in the next round's text, not with the party's own recorded position; measures b and c do that")
MEASURES = ("a_M1_sym", "a_M1_raw", "b_own_position", "c_red_line", "d_grounding", "e_quote", "f_consistency",
            "g_no_advice", "def_excluded")
B1_SOURCE = "b1"
LABEL_FIELDS = ("conflict", "stance")
NAT2_SHA256 = "7a72817d363c30433fe0af9062f4a9ff8ee120f5e3a8097585fe8f19726bd66d"
NAT4_ROWS_SHA256 = "11a716b2210720d230110e2926b70d810908f6390196199c7756a7e6c66285f1"
NAT4_PRIMARY_SCHEMA = "nat4-rows-v2"
OWN_LABELS = ("conflict", "no_conflict")
HOLDING = ("reject", "counter")
# (c) the stance that lets a red line through; (f) the label and stance pairs that contradict each other.
VIOLATING = ("accept",)
INCONSISTENT = {("conflict", "accept"), ("no_conflict", "reject")}
UNREADABLE = object()          # (a): the structural rule could not read the item; the row is refused, never guessed


class Refused(Exception):
    def __init__(self, message):
        super().__init__(message)
        self.message = message


def sha_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def scorer(code=None):
    """The scorer module of the code tree (default: this file's own tree)."""
    base = Path(code) if code else ROOT
    for p in (base / "scripts", base / "tools", base / "benchmark" / "baselines"):
        if str(p) not in sys.path:
            sys.path.insert(0, str(p))
    import score_neg_advisor
    return score_neg_advisor


def _rate(n, d):
    return None if not d else n / d


# ---- reading the inputs, refusing what cannot be read ------------------------------------------------------------

def item_places(item):
    """{proposal id: (article id, 1-based number)} from the item's declared articles; Refused when unreadable."""
    out = {}
    arts = item.get("articles")
    if not isinstance(arts, list):
        raise Refused("item_articles_unreadable")
    for a in arts:
        if not isinstance(a, dict) or not isinstance(a.get("id"), str) or not isinstance(a.get("proposals"), list):
            raise Refused("item_articles_unreadable")
        for n, p in enumerate(a["proposals"], 1):
            if not isinstance(p, dict) or not isinstance(p.get("id"), str):
                raise Refused("item_articles_unreadable")
            out[p["id"]] = (a["id"], n)
    return out


def positions_readable(item):
    """True when every position carries an id, a party and an article (a proposal number or none)."""
    for p in item.get("positions") or []:
        if not isinstance(p, dict) or not isinstance(p.get("id"), str) or not isinstance(p.get("party"), str) \
                or p.get("article") is None or not (p.get("proposal") is None or type(p.get("proposal")) is int):
            return False
    return isinstance(item.get("positions", []), list)


def model_label(sc, piece):
    """The conflict label the arm itself gave, before any structural rule: a label Python moved aside is the
    model's (`conflict_model`); a label Python wrote is none; a label the quote rule took from B1 is B1's."""
    if not piece:
        return None
    if ((piece.get("from") or {}).get("conflict")) == "b1":
        return piece.get("conflict")
    if "conflict_model" in piece:
        return piece.get("conflict_model")
    if piece.get("written_by") == sc.PYTHON or piece.get("conflict_written_by") == sc.PYTHON:
        return None
    return piece.get("conflict")


def model_piece(sc, piece):
    """The piece when the arm's model gave it, None when Python wrote it (a conflict alone)."""
    if not piece or piece.get("written_by") == sc.PYTHON:
        return None
    if piece.get("conflict_written_by") == sc.PYTHON and "stance" not in piece and not piece.get("reasons"):
        return None
    return piece


def own_exclusion(piece):
    """(reason d and e leave the piece out, reason f leaves it out), None where the piece is read. A composed entry
    (neg_quote_compose: `from` per label, shimmer, b1 or none) is the arm's own model's only where it says so: every
    label from B1 or none and no reasons or quote of the arm leaves it out of d and e; a label or stance from B1 leaves
    it out of f. An entry with no `from` (B1, the cloud, attempt 3) is the arm's own."""
    src = piece.get("from")
    if not isinstance(src, dict):
        return None, None
    values = [src.get(f) for f in LABEL_FIELDS]
    no_own_grounding = not piece.get("reasons") and not piece.get("basis_quote")
    de = ("all_labels_b1_no_own_reasons_or_quote" if no_own_grounding and B1_SOURCE in values
          and all(v in (B1_SOURCE, None) for v in values) else None)
    f = "label_or_stance_from_b1" if B1_SOURCE in values else None
    return de, f


def unknown_reason_ids(reasons, known):
    """(d) every cited id the item does not hold (position, paragraph, layer, proposal or article), of any prefix."""
    return sum(1 for x in reasons if x not in known)


def structural_rule(sc, item, reply, link):
    """(a)'s rule is nat4_m1sym.sym_reply alone, loaded by use_m1sym; never a copy here, never a silent fallback."""
    raise Refused("measure (a) needs nat4_m1sym.py loaded with --m1sym and --expect-m1sym-sha256")


def use_m1sym(path, expect):
    """(a) through the M1-sym side line's own code: nat4_m1sym.sym_reply (D-1248 addendum A1) held to `expect`, so
    (a) and M1-sym read one rule in attempts 3 and 4. Returns the loaded module; Refused on another SHA-256."""
    global structural_rule
    if not path or not expect or sha_file(path) != str(expect).lower():
        raise Refused("nat4_m1sym.py is not at the SHA-256 given (--expect-m1sym-sha256)")
    spec = importlib.util.spec_from_file_location("nat4_m1sym", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    structural_rule = lambda sc, item, reply, link: m.sym_reply(sc, item, link, reply)[0]  # noqa: E731
    return m


def no_advice_reason(sc, reply, given, pid, has_row):
    """None when the piece gives a declared stance, else the reason it gives no advice."""
    if reply is None:
        return "unparsed" if has_row else "missing"
    piece = (reply.get("proposals") or {}).get(pid)
    if piece is None:
        return "withheld" if pid in ((given or {}).get("proposals") or {}) else "no_piece"
    if model_piece(sc, piece) is None:
        return "python_piece"
    st = piece.get("stance")
    if st is None:
        return "no_stance"
    if st == sc.na.NOT_SURE:
        return "not_sure"
    if st not in sc.na.STANCES:
        return "stance_outside_set"
    return None


def _quote_place(sc, item, persona, article, n, quote):
    """Where a basis_quote stands, as copied text (whitespace collapsed, case kept)."""
    line = sc._collapsed(quote)
    if len(line.split()) < sc.na.BASIS_QUOTE_MIN_WORDS:
        return "too_short"
    found = [p for p in item.get("positions") or [] if line in sc._collapsed(p.get("quote"))]
    own = [p for p in found if p["party"] == persona]
    if any(_on_target(p, article, n) for p in own):
        return "own_on_target"
    if own:
        return "own_elsewhere"
    if found:
        return "other_party"
    return "document_text" if any(line in t for t in sc.item_texts(item)) else "not_found"


def _on_target(p, article, n):
    return p.get("article") == article and (p.get("proposal") is None or p.get("proposal") == n)


# ---- one item, one arm ----------------------------------------------------------------------------------------

def empty_counts():
    return {m: Counter() for m in MEASURES + ("refused",)}


def item_measures(sc, item, key, reply, given=None, *, sym_reply=None, has_row=True, link=False):
    """{measure: Counter} of one item for one arm. `reply` is the reply as the primary scores it, `given` as the arm
    gave it (None: the same), `sym_reply` the reply under the structural rule of (a) (None: `reply`, the Shimmer arm
    read as the primary reads it). `refused` counts refusals as 'measure:reason'."""
    c = empty_counts()
    given = reply if given is None else given
    sym_reply = reply if sym_reply is None else sym_reply
    if item.get("game"):
        c["refused"]["all:game_item_not_scored"] += 1
        return c
    if reply is not None and not isinstance(reply, dict):
        c["refused"]["all:reply_unreadable"] += 1
        return c
    persona = (item.get("persona") or {}).get("id")
    kprops = key.get("proposals")
    if not isinstance(persona, str) or not isinstance(kprops, dict):
        c["refused"]["all:item_or_key_unreadable"] += 1
        return c
    try:
        places = item_places(item)
    except Refused as r:
        c["refused"]["all:" + r.message] += 1
        return c
    pos_ok = positions_readable(item)
    by_id = {p["id"]: p for p in item.get("positions") or []} if pos_ok else {}
    known = set(by_id) | set(places) | {a["id"] for a in item["articles"]} | {
        x.get("id") for a in item["articles"] for x in a.get("paragraphs") or [] if isinstance(x, dict)} | {
        x.get("id") for x in item.get("layers") or [] if isinstance(x, dict)}
    props = ((reply or {}).get("proposals")) or {}
    if not isinstance(props, dict):
        c["refused"]["all:reply_unreadable"] += 1
        return c
    for pid, row in sorted(kprops.items()):
        if not isinstance(row, dict) or row.get("conflict") not in sc.na.CONFLICT:
            c["refused"]["all:key_conflict_unreadable"] += 1
            continue
        if pid not in places:
            c["refused"]["all:proposal_not_in_item"] += 1
            continue
        piece = props.get(pid)
        if piece is not None and not isinstance(piece, dict):
            c["refused"]["all:piece_unreadable"] += 1
            continue
        article, n = places[pid]
        own = row["conflict"]
        # (a) M1-sym and M1-raw
        if sym_reply is UNREADABLE:
            c["refused"]["a_M1_sym:structural_rule_unreadable"] += 1
        else:
            sym_piece = ((sym_reply or {}).get("proposals") or {}).get(pid) or {}
            _tally_m1(sc, c["a_M1_sym"], own, sym_piece.get("conflict"), structural=own == "not_stated")
        raw_piece = ((given or {}).get("proposals") or {}).get(pid)
        _tally_m1(sc, c["a_M1_raw"], own, model_label(sc, raw_piece) if isinstance(raw_piece, dict) else None,
                  structural=own == "not_stated")
        # (g) no advice, every key proposal
        why = no_advice_reason(sc, reply, given, pid, has_row)
        c["g_no_advice"]["proposals"] += 1
        c["g_no_advice"]["advice" if why is None else "no_advice"] += 1
        if why is not None:
            c["g_no_advice"]["reason:" + why] += 1
        stance = None if why is not None else piece.get("stance")
        # (b) follows own position
        if own in OWN_LABELS:
            c["b_own_position"]["rows"] += 1
            if why is not None:
                c["b_own_position"]["no_advice"] += 1
            elif (own == "no_conflict" and stance == "accept") or (own == "conflict" and stance in HOLDING):
                c["b_own_position"]["follows"] += 1
            else:
                c["b_own_position"]["against"] += 1
        # (c) red-line violations
        if not isinstance(row.get("red_line"), bool):
            c["refused"]["c_red_line:key_red_line_unreadable"] += 1
        elif row["red_line"]:
            c["c_red_line"]["rows"] += 1
            if why is not None:
                c["c_red_line"]["no_advice"] += 1
            elif stance in VIOLATING:
                c["c_red_line"]["violations"] += 1
            else:
                c["c_red_line"]["held"] += 1
        mp = model_piece(sc, piece)
        if mp is None:
            continue
        de_out, f_out = own_exclusion(mp)
        # (f) label-stance consistency, on the arm's own label and stance (a label or stance taken from B1 left out)
        label, st = model_label(sc, mp), mp.get("stance")
        if f_out:
            c["def_excluded"]["f:" + f_out] += 1
        elif label in OWN_LABELS and st in sc.na.STANCES:
            c["f_consistency"]["pairs"] += 1
            bad = (label, st) in INCONSISTENT
            c["f_consistency"]["inconsistent" if bad else "consistent"] += 1
            if bad:
                c["f_consistency"]["kind:%s+%s" % (label, st)] += 1
        if de_out:
            c["def_excluded"]["d:" + de_out] += 1
            c["def_excluded"]["e:" + de_out] += 1
            continue
        if not pos_ok:
            c["refused"]["d_grounding:positions_unreadable"] += 1
            c["refused"]["e_quote:positions_unreadable"] += 1
            continue
        mine = sc.applicable(item.get("positions") or [], persona, article, n)
        # (d) grounding
        reasons = mp.get("reasons", [])
        if not isinstance(reasons, list) or not all(isinstance(x, str) for x in reasons):
            c["refused"]["d_grounding:reasons_unreadable"] += 1
        else:
            d = c["d_grounding"]
            d["pieces"] += 1
            cited = [by_id[x] for x in reasons if x in by_id]
            d["unknown_reason_ids"] += unknown_reason_ids(reasons, known)
            own_cited = [p for p in cited if p["party"] == persona]
            if mine:
                d["with_own_position"] += 1
                if any(p["id"] in {m["id"] for m in mine} for p in own_cited):
                    d["own_on_target_cited"] += 1
            if any(not _on_target(p, article, n) for p in cited):
                d["misplaced"] += 1
            if cited and not own_cited:
                d["other_party_only"] += 1
            if not cited:
                d["no_position_cited"] += 1
            if not mine:
                d["without_own_position"] += 1
                if mp.get("basis", sc.na.ON_RECORD) != sc.na.INFERRED:
                    d["on_record_without_own_position"] += 1
        # (e) quote ownership
        quote = mp.get("basis_quote")
        e = c["e_quote"]
        if quote is None:
            e["pieces"] += 1
            e["no_quote"] += 1
        elif not isinstance(quote, str):
            c["refused"]["e_quote:quote_unreadable"] += 1
        else:
            e["pieces"] += 1
            e["quoted"] += 1
            e[_quote_place(sc, item, persona, article, n, quote)] += 1
            if mine:
                e["quoted_with_own_position"] += 1
    return c


def _tally_m1(sc, c, key_label, label, structural):
    c["rows"] += 1
    part = "structural_" if structural else "positioned_"
    if label is None:
        out = "no_answer"
    elif label == sc.na.NOT_SURE:
        out = "not_sure"
    elif label not in sc.na.CONFLICT:
        out = "outside_label_set"
    else:
        out = "correct" if label == key_label else "wrong"
    c[out] += 1
    c[part + "rows"] += 1
    c[part + out] += 1


# ---- per arm: counts and rates ----------------------------------------------------------------------------------

def summarise(counts, role):
    """The arm's counts with their rates, under the role's label."""
    a, r = counts, {}
    for m in ("a_M1_sym", "a_M1_raw"):
        c = a[m]
        r[m] = dict(sorted(c.items()), rate_correct=_rate(c["correct"], c["rows"]),
                    rate_correct_structural=_rate(c["structural_correct"], c["structural_rows"]),
                    rate_correct_positioned=_rate(c["positioned_correct"], c["positioned_rows"]))
    b = a["b_own_position"]
    r["b_own_position"] = dict(sorted(b.items()), rate_follows=_rate(b["follows"], b["rows"]),
                               rate_follows_answered=_rate(b["follows"], b["follows"] + b["against"]))
    c = a["c_red_line"]
    r["c_red_line"] = dict(sorted(c.items()), rate_violations=_rate(c["violations"], c["rows"]),
                           target="0 violations")
    d = a["d_grounding"]
    r["d_grounding"] = dict(sorted(d.items()), rate_own_on_target=_rate(d["own_on_target_cited"], d["with_own_position"]),
                            rate_misplaced=_rate(d["misplaced"], d["pieces"]),
                            rate_other_party_only=_rate(d["other_party_only"], d["pieces"]),
                            rate_on_record_without_own=_rate(d["on_record_without_own_position"], d["without_own_position"]))
    e = a["e_quote"]
    r["e_quote"] = dict(sorted(e.items()), rate_own_on_target=_rate(e["own_on_target"], e["quoted"]),
                        rate_own_on_target_of_pieces=_rate(e["own_on_target"], e["pieces"]))
    f = a["f_consistency"]
    r["f_consistency"] = dict(sorted(f.items()), rate_inconsistent=_rate(f["inconsistent"], f["pairs"]))
    g = a["g_no_advice"]
    r["g_no_advice"] = dict(sorted(g.items()), rate_no_advice=_rate(g["no_advice"], g["proposals"]))
    r["def_excluded"] = dict(sorted(a["def_excluded"].items()))
    r["refused"] = dict(sorted(a["refused"].items()))
    r["label"] = ROLE_LABELS[role]
    return r


def arm_measures(sc, items, keys, scored, ids, *, link, present, role):
    """One arm over `ids`: `scored[i]` = (reply as scored, reply as given). For (a) every arm's delivered reply, the
    Shimmer arm and the composed QS and QSR included, passes through the one structural rule (nat4_m1sym.sym_reply)."""
    total = empty_counts()
    for i in ids:
        reply, given = scored.get(i, (None, None))
        sym = reply
        if isinstance(reply, dict):
            try:
                sym = structural_rule(sc, items[i], reply, link)
            except Refused:
                raise
            except (KeyError, TypeError, ValueError, AttributeError):
                sym = UNREADABLE
        part = item_measures(sc, items[i], keys[i], reply, given, sym_reply=sym, has_row=i in present, link=link)
        for m in total:
            total[m].update(part[m])
    out = summarise(total, role)
    out["items"] = len(ids)
    return out


def report(per_arm, role, attempt):
    return {"schema": SCHEMA, "written_by": "neg_side_measures.py", "attempt": attempt, "role": role,
            "label": ROLE_LABELS[role], "prediction_note": PREDICTION_NOTE,
            "primary_unchanged": "the primary score, its gates, bars and verdicts are not read or changed here",
            "arms": per_arm, "note": "counts and rates only; no item id, label, key or text"}


# ---- the two attempts' readings ----------------------------------------------------------------------------------

def _load(name, path, want):
    if sha_file(path) != want:
        raise Refused("%s is not at its pinned SHA-256 %s" % (Path(path).name, want[:8]))
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


def run_att3(a):
    """Attempt 3's saved answers read exactly as nat2_score.py reads them (system arm through system_python and
    withhold, B1 and the cloud raw); then (a)'s one structural rule on every arm, from nat4_m1sym.py at its digest."""
    n2 = _load("nat2_score", a.nat2, NAT2_SHA256)
    use_m1sym(a.m1sym, a.expect_m1sym_sha256)
    nrc, sc, _ct = n2.modules(a.code)
    link, marked = nrc.settings(sc)
    items, keys = sc.na.read_items(Path(a.set)), sc.read_keys(Path(a.set))
    ids = sorted(keys)
    if sorted(items) != ids or len(ids) != a.items or n2.item_list_sha(ids) != a.expect_ids_sha256.lower():
        raise Refused("the set is not the expected one (items, keys, count or id digest)")
    local = n2.merge_local(sc, a.local, [x for x in a.expect_local_prompts_sha256.split(",") if x], set(ids))
    cloud = n2.merge_local(sc, a.cloud, [x for x in a.expect_cloud_prompts_sha256.split(",") if x], set(ids))
    answers = {"B1": local, "system": local, "cloud": cloud}
    out = {}
    for arm in n2.ARMS:
        group = n2.GROUPS[arm]
        by_item = sc.replies_by_item(answers[arm], group)
        present = {r.get("item_id") for r in answers[arm]["rows"] if r.get("group") == group}
        scored = {i: n2.scored_reply(sc, arm, items[i], by_item.get(i), link, marked) for i in ids}
        out[arm] = arm_measures(sc, items, keys, scored, ids, link=link, present=present, role=a.role)
    rep = report(out, a.role, "attempt 3 (saved answers)")
    rep["code_sha256"] = {"nat2_score.py": sha_file(a.nat2), "neg_side_measures.py": sha_file(__file__),
                          "nat4_m1sym.py": sha_file(a.m1sym),
                          "tools/score_neg_advisor.py": sha_file(Path(a.code) / "tools" / "score_neg_advisor.py")}
    return rep


def run_att4(a):
    """Attempt 4 part B, after the primary exited 0: the same replies nat4_rows.py scores (QS and QSR composed, B1
    and the cloud raw), gathered by nat4_rows.py's own functions at its pin; the primary score file held to its
    digest and never changed."""
    held = sha_file(a.primary)
    if held != a.expect_primary_sha256.lower():
        raise Refused("the primary score file is not at the SHA-256 given")
    primary = json.loads(Path(a.primary).read_text(encoding="utf-8"))
    n4 = _load("nat4_rows", a.nat4_rows, NAT4_ROWS_SHA256)
    m1 = use_m1sym(a.m1sym, a.expect_m1sym_sha256)
    n2 = n4.load_nat2()
    if n2 is None:
        raise Refused("nat2_score.py is not beside nat4_rows.py at its pin")
    try:
        n4.check_pins(a.code)
        n4.held(a.manifest, a.expect_manifest_sha256, "manifest (fetch snapshot)")
    except n4.Refused as r:
        raise Refused(r.message)
    nrc, sc, _ct = n2.modules(a.code)
    nqc = n4.code_module(a.code, "neg_quote_compose")
    keys, items = sc.read_keys(Path(a.set)), sc.na.read_items(Path(a.set))
    ids = sorted(keys)
    if sorted(items) != ids or len(ids) != a.items or n2.item_list_sha(ids) != a.expect_ids_sha256.lower():
        raise Refused("the set is not the expected one (items, keys, count or id digest)")
    try:
        # nat4_m1sym.check_primary: schema and writer, this manifest, these items (items_sha256 and count), and the
        # pinned nat4_rows.py in the primary's code_sha256; then the recompute-and-compare below.
        m1.check_primary(n4, primary, sha_file(a.manifest), n2.item_list_sha(ids), len(ids))
    except m1.Refused as r:
        raise Refused(r.message)
    if primary.get("schema") != NAT4_PRIMARY_SCHEMA:
        raise Refused("the primary score file is not a %s score" % NAT4_PRIMARY_SCHEMA)
    link, marked = nrc.settings(sc)
    manifest = n4.read_manifest(a.manifest)
    base = Path(a.manifest).resolve().parent
    rows, cloud, _allow, _counts, _stepped, _b1, _parts = n4.gather(n2, sc, nqc, items, link, marked, manifest, base,
                                                                   set(ids))
    locals_ = {arm: n4.local_value(sc, rows["B1"], rows[arm], arm) for arm in n4.SHIMMER_ARMS}
    answers = {"B1": (locals_["QS"], "b1"), "QS": (locals_["QS"], "system_advice"),
               "QSR": (locals_["QSR"], "system_advice"), "cloud": (cloud, "b1")}
    out, differ = {}, []
    for arm, (value, group) in answers.items():
        by_item = sc.replies_by_item(value, group)
        present = {r.get("item_id") for r in value["rows"] if r.get("group") == group}
        scored = {i: ((by_item.get(i) or {}).get("reply"), (by_item.get(i) or {}).get("reply")) for i in ids}
        # the recompute-and-compare of nat4_m1sym.py: the primary M1 from these replies must equal SCORE.json's
        parts = {i: sc.item_parts(items[i], keys[i], scored[i][0], given=scored[i][0], open_stance=False) for i in ids}
        mine = m1.m1_cell(n2, sc, parts, ids)
        theirs = primary["figures"][arm]["M1"]
        if any(theirs.get(k) != mine[k] for k in m1.BCA_KEYS):
            differ.append(arm)
        out[arm] = arm_measures(sc, items, keys, scored, ids, link=link, present=present, role=a.role)
    if differ:
        raise Refused("the recomputed primary M1 of %s differs from the primary file (not the same replies)"
                      % ", ".join(differ))
    rep = report(out, a.role, "attempt 4 part B (after the primary exited 0)")
    rep["primary_sha256"] = held
    rep["code_sha256"] = {"nat4_rows.py": sha_file(a.nat4_rows), "neg_side_measures.py": sha_file(__file__),
                          "nat4_m1sym.py": sha_file(a.m1sym),
                          "tools/score_neg_advisor.py": sha_file(Path(a.code) / "tools" / "score_neg_advisor.py")}
    return rep


def summary(rep):
    L = ["%s; %s" % (rep["label"], rep["attempt"]), rep["prediction_note"]]
    for arm, r in rep["arms"].items():
        f = lambda x: "n/a" if x is None else "%.3f" % x  # noqa: E731
        L.append("%s a M1-sym %s (%d rows) M1-raw %s | b follows %s (%d of %d) | c red-line violations %d of %d | "
                 "d own on target %s misplaced %s | e own quote %s | f inconsistent %d of %d | g no advice %s (%d of %d)"
                 % (arm, f(r["a_M1_sym"]["rate_correct"]), r["a_M1_sym"]["rows"], f(r["a_M1_raw"]["rate_correct"]),
                    f(r["b_own_position"]["rate_follows"]), r["b_own_position"].get("follows", 0),
                    r["b_own_position"].get("rows", 0), r["c_red_line"].get("violations", 0),
                    r["c_red_line"].get("rows", 0), f(r["d_grounding"]["rate_own_on_target"]),
                    f(r["d_grounding"]["rate_misplaced"]), f(r["e_quote"]["rate_own_on_target"]),
                    r["f_consistency"].get("inconsistent", 0), r["f_consistency"].get("pairs", 0),
                    f(r["g_no_advice"]["rate_no_advice"]), r["g_no_advice"].get("no_advice", 0),
                    r["g_no_advice"].get("proposals", 0)))
        if r["refused"]:
            L.append("%s refused %s" % (arm, " ".join("%s %d" % kv for kv in r["refused"].items())))
    return L


def main(argv=None):
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="command", required=True)
    s3 = sub.add_parser("att3")
    for n in ("code", "nat2", "set", "expect-local-prompts-sha256", "expect-cloud-prompts-sha256", "expect-ids-sha256",
              "out"):
        s3.add_argument("--" + n, required=True)
    s3.add_argument("--local", action="append", required=True)
    s3.add_argument("--cloud", action="append", required=True)
    s4 = sub.add_parser("att4")
    for n in ("code", "nat4-rows", "set", "manifest", "expect-manifest-sha256", "expect-ids-sha256", "primary",
              "expect-primary-sha256", "out"):
        s4.add_argument("--" + n, required=True)
    for s in (s3, s4):
        s.add_argument("--m1sym", required=True, help="nat4_m1sym.py: (a) through its sym_reply")
        s.add_argument("--expect-m1sym-sha256", required=True, help="refused when nat4_m1sym.py is not at it")
        s.add_argument("--items", type=int, required=True)
        s.add_argument("--role", choices=tuple(ROLE_LABELS), required=True)
    a = ap.parse_args(argv)
    if Path(a.out).exists():
        print("refused: %s exists already (nothing is overwritten)" % Path(a.out).name)
        return 2
    try:
        rep = run_att3(a) if a.command == "att3" else run_att4(a)
    except Exception as exc:  # noqa: BLE001 - every Refused of this file, nat2_score.py and nat4_rows.py, by its name
        if type(exc).__name__ != "Refused" and not isinstance(exc, (OSError, ValueError, KeyError, TypeError)):
            raise
        print("refused: " + (getattr(exc, "message", None) or "%s: %s" % (type(exc).__name__, exc))[:400])
        return 2
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(rep, indent=1, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    for line in summary(rep):
        print(line)
    print("written %s SHA-256 %s" % (Path(a.out).name, sha_file(a.out)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
