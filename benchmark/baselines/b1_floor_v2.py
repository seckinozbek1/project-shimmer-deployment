#!/usr/bin/env python3
"""B1's comparator floor counted over the items a B1 pass holds (D-1142).

beta_read.b1_arm (beta_read.py SHA-256 eed0f5d1..., pinned through fallback_read, quote_read and newpools_read)
gives every set item no B1 pass holds (a bundle whose run never finished, reason "missing") the label ABSTAIN, and
then hands choice_read.choose_group an "abstain" count that holds those items too. D-241's floor (doc_judge
BAR_MAX_B1_ABSTAIN, 5 percent: "the section 5.4 parse floor") is a floor on B1's own unreadable answers; an item
with no B1 reply is not an answer of B1. On a set with unfinished bundles (np_sem: 7 of 81 tables not run on the
first read, NEWPOOLS_PREREG section 24) every group is then "past the abstain floor" whatever B1 answered, and the
B1 arm is refused, although NEWPOOLS_PREREG sections 3 and 24 say the unfinished items count wrong, n of N, with a
figure written. That is a reading fault, not a result.

This module imports beta_read.py unchanged (through fallback_read, which holds it to its pin) and replaces, in this
process only, the one function beta_read.b1_arm with b1_arm_v2, which differs in one place: the figures given to
choice_read.choose_group (the same rule, unchanged) count abstentions and items over the items some B1 pass holds,
"missing" items left out of both. Everything else is as before:

- the measure each group is chosen by is still the full-coverage figure over every set item (missing items ABSTAIN,
  counted wrong);
- the rows the arm returns are the same rows (missing items ABSTAIN, so wrong and not answered, D-871 coverage
  beside), and the same "empty" reasons;
- a group no pass holds any item of is no comparator; a group whose parse failures alone pass the floor is no
  comparator, as before (if both are, the arm is refused as before).

The group record says, per group, the items held, the abstentions among them and the items missing. Before any
read a known sample is read: a synthetic two-group B1 with 3 of 20 items missing and none unreadable must be
refused by the pinned floor and chosen by this one, and one with 3 of 20 held items unparsed must be refused by
both; else the read stops with no score.

Figures read with this module are a re-scoring of saved runs; the report's schema names this file's SHA-256.

    py -3.12 -X utf8 benchmark/baselines/b1_floor_v2.py newpools [--paper-map M] [--article-map M] fallback|quote read ARGS...
        ARGS are newpools_read's own (readings np_cd, np_st, np_sem); quote gives arms (a) to (d)
"""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import fallback_read as fr  # noqa: E402  (unchanged; it holds beta_read to its pin)

beta_read = fr.beta_read
metrics = beta_read.metrics

SCHEMA = "b1-floor-v2"
BETA_READ_SHA256 = "eed0f5d1d15c826aeddcaecdb2c8aa6219e48afe43e7eef9dbc510a87fe40c67"
OLD_B1_ARM = beta_read.b1_arm
NOTE = ("B1's comparator floor (D-241) counted over the items a B1 pass holds, missing items left out of it and still "
        "counted wrong; a re-scoring of saved runs (D-1142)")


def own_sha256():
    return hashlib.sha256(Path(__file__).read_bytes()).hexdigest()


def pinned_beta():
    got = hashlib.sha256(Path(beta_read.__file__).read_bytes()).hexdigest()
    if got != BETA_READ_SHA256:
        raise ValueError("beta_read.py is not the pinned file (SHA-256 %s...)" % BETA_READ_SHA256[:8])


def floor_figures(benchmark, setting, rows, empty):
    """The figures choose_group reads: the full-coverage measure over every row, and the abstain floor over the
    rows some pass holds (items whose empty reason is beta_read.MISSING left out). A group holding no item gets
    abstain 1 over 0 items, so it is no comparator."""
    full = beta_read._group_figures(benchmark, setting, rows)
    held = [r for r in rows if empty.get(r["item_id"]) != beta_read.MISSING]
    abstain = sum(1 for r in held if r["label"] == metrics.ABSTAIN)
    return dict(full, abstain=abstain if held else 1, items=len(held), set_items=full["items"],
                set_abstain=full["abstain"], missing=len(rows) - len(held))


def b1_arm_v2(benchmark, passes, by_key, set_file, setting, out):
    """beta_read.b1_arm with the comparator floor of floor_figures; rows, empties and the rule otherwise its own."""
    import choice_read
    import judge_read
    import pair_judge
    _sha, listed = beta_read._listed(set_file, benchmark)
    keys = beta_read._keys_of(listed, by_key)
    spec = beta_read.gate_score._adapter(benchmark).SPEC
    raw = {g: [] for g in beta_read.GROUPS}
    for prompts, run in passes:
        value, seen, records = pair_judge.finished_pass(prompts, run)
        for r in judge_read.b1_rows(value, seen, records):
            if r["benchmark"] != benchmark or r["group"] not in raw:
                raise ValueError("a B1 pass holds a prompt of another benchmark or group")
            raw[r["group"]].append(r)
    groups, rows, empties = {}, {}, {}
    for g in beta_read.GROUPS:
        rows[g], empties[g] = beta_read._label_group(raw[g], listed, keys, spec, out, "b1_" + g)
        groups[g] = floor_figures(benchmark, setting, rows[g], empties[g])
    chosen = choice_read.choose_group(benchmark, groups)
    record = {"passes": len(passes), "group": chosen,
              "rule": "B1's comparator rule (D-554, choice_read.choose_group), floor over held items (b1_floor_v2, D-1142)",
              "groups": beta_read._groups_record({g: dict(v, items=v["set_items"], abstain=v["set_abstain"])
                                                  for g, v in groups.items()}, empties),
              "floor": {g: {"held_items": v["items"], "held_abstain": v["abstain"] if v["items"] else 0,
                            "missing": v["missing"]} for g, v in groups.items()}}
    if chosen is None:
        return {"rows": None, "empty": {}, "record": record,
                "no_score": "no B1 group is a comparator: each is past D-241's abstain floor on the items it holds"}
    return {"rows": rows[chosen], "empty": empties[chosen], "record": record, "no_score": None}


# ---------------------------------------------------------------------------
# the known sample


def _sample(missing, unparsed, n=20):
    """Synthetic SciTab two-class rows of two groups: `missing` items no pass holds, `unparsed` held items ABSTAIN."""
    gold = ["supports" if i % 2 else "refutes" for i in range(n)]
    rows, empty = [], {}
    for i in range(n):
        iid = "k%02d" % i
        if i < missing:
            label = metrics.ABSTAIN
            empty[iid] = beta_read.MISSING
        elif i < missing + unparsed:
            label = metrics.ABSTAIN
            empty[iid] = "unparsed"
        else:
            label = gold[i]
        rows.append({"item_id": iid, "cluster": "t%02d" % (i // 4), "label": label, "gold": gold[i]})
    return rows, empty


def known_sample(benchmark="scitab", setting="2-class"):
    """Refused (ValueError) unless the pinned floor refuses a missing-only sample this floor chooses, and both refuse
    a sample whose held items are past the floor. Returns the record."""
    import choice_read
    out = {}
    for name, (missing, unparsed) in (("missing_only", (3, 0)), ("unparsed_past_floor", (0, 3))):
        rows, empty = _sample(missing, unparsed)
        old = choice_read.choose_group(benchmark, {g: beta_read._group_figures(benchmark, setting, rows) for g in beta_read.GROUPS})
        new = choice_read.choose_group(benchmark, {g: floor_figures(benchmark, setting, rows, empty) for g in beta_read.GROUPS})
        out[name] = {"pinned": old, "v2": new}
    if not (out["missing_only"]["pinned"] is None and out["missing_only"]["v2"] in beta_read.GROUPS
            and out["unparsed_past_floor"]["pinned"] is None and out["unparsed_past_floor"]["v2"] is None):
        raise ValueError("known sample of the B1 floor not read as expected: %s" % out)
    return out


def install(qr=None):
    """Replace beta_read.b1_arm (and tag the report schema) in this process only, after the known sample."""
    pinned_beta()
    fr.pinned_source()
    sample = known_sample()
    beta_read.b1_arm = b1_arm_v2
    tag = "%s (%s; b1_floor_v2.py %s)" % (SCHEMA, NOTE, own_sha256())
    fr.SCHEMA = fr.SCHEMA.split(" + ")[0] + " + " + tag
    if qr is not None:
        qr.SCHEMA = qr.SCHEMA.split(" + ")[0] + " + " + tag
    return sample


def uninstall(qr=None):
    beta_read.b1_arm = OLD_B1_ARM
    fr.SCHEMA = fr.SCHEMA.split(" + ")[0]
    if qr is not None:
        qr.SCHEMA = qr.SCHEMA.split(" + ")[0]


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    try:
        if not argv or argv[0] != "newpools":
            raise ValueError("the first word is newpools")
        import newpools_read as npr  # its own pin check runs on import
        npr.register()
        install(npr.qr)
    except Exception as exc:
        print("b1_floor_v2 stopped: %s" % beta_read.refusal_text(exc), file=sys.stderr)
        return 4
    print("b1_floor_v2: %s; known sample read; beta_read.py %s, this file %s"
          % (NOTE, BETA_READ_SHA256[:8], own_sha256()[:8]))
    return npr.main(argv[1:])


if __name__ == "__main__":
    sys.exit(main())
