#!/usr/bin/env python3
"""Quote-checked Shimmer in the negotiation advice form, composed after the replies exist (negotiation attempt 4,
D-1150, D-1151, D-1152; docs/loop/stages/NEG_DEV_ATTEMPT4_PREREG.md B4 and B5). Python only, no model.

QS and QSR are each one system advice answers file (the group system_advice of the QS or the QSR prompts file),
composed with the SAME B1 answers file by the rule of arm (d). This file holds no copy of that rule: every label goes
through scripts/shimmer_system.compose_rows, which calls benchmark/baselines/quote_read.build_quote_arm held to the
SHA-256 config/shimmer_system.json declares (QUOTE-CHECKED-A), and is refused unless the declared system is
quote_checked. Per proposal id and per scored label (conflict, stance) one row is made, the item its cluster:

- the Shimmer label is unreadable (no entry, no reply object, outside the label set): B1's label if readable, else none;
- Shimmer and B1 readable and different: Shimmer's label if the entry passed the quote gate (neg_quote_gate), else B1's;
- otherwise Shimmer's label.

"not sure" is a readable label on both sides (it is in the label set), never fr.ABSTAIN. The composed answers file is
the system answers file with each system_advice row's reply rewritten: every proposal entry carries, per label, the
label kept, `from` (shimmer or b1; none when neither side gave a readable label), `quote_checked` and `quote_gate` (the
gate's reason), and `not_checked_by_python` when a label kept from Shimmer did not pass the gate (HONEST-OUTPUT-A).
Nothing else in the reply changes; no reply is rewritten on disk, the composed file is new. Counts per label: the
gate's counts, rule 2 applied, kept Shimmer, took B1, B1 taken for an unreadable Shimmer label, both unreadable; with a
gold table (role S, after scoring) also the right and wrong splits and the exact sign test, as quote_read gives them.

    compose --prompts <QS or QSR prompts.json> --system <answers.json> --b1 <B1 answers.json> --out <composed.json>
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for _p in (str(HERE), str(ROOT / "scripts")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

SCHEMA = "neg-quote-composed-v1"
FIELDS = ("conflict", "stance")
SHIMMER, B1 = "shimmer", "b1"
SEP = "|"


def label_sets():
    import neg_advisor as na
    return {"conflict": set(na.ADVICE_CONFLICT), "stance": set(na.ADVICE_STANCES)}


def _rows_by_item(answers, group):
    out = {}
    for r in answers.get("rows") or []:
        if r.get("group") == group and r.get("form") == "advice":
            if r["item_id"] in out:
                raise ValueError("refused: two %s rows for item %s" % (group, r["item_id"]))
            out[r["item_id"]] = r
    return out


def row_id(item_id, pid, field):
    return SEP.join((item_id, pid, field))


def compose(prompts_value, system_answers, b1_answers, gold=None, system_path=None):
    """(composed answers, counts). `prompts_value`: the system arm's prompts file (its config, items and group);
    `gold`: optional {row id: gold label} (scoring side only)."""
    import neg_advisor as na
    import neg_quote_gate as gate
    import shimmer_system
    config = prompts_value["config"]
    prompts = {p["item_id"]: p for p in prompts_value["prompts"] if p.get("form") == "advice"
               and p["group"] == na.METHOD_GROUP}
    s_rows = _rows_by_item(system_answers, na.METHOD_GROUP)
    b_rows = _rows_by_item(b1_answers, "b1")
    if sorted(s_rows) != sorted(prompts) or sorted(b_rows) != sorted(prompts):
        raise ValueError("refused: the system answers, the B1 answers and the system prompts hold other items")
    labels = label_sets()
    gates, units = {}, []
    for i in sorted(prompts):
        if prompts[i]["item"].get("game"):
            raise ValueError("refused: the quote rule composes the article advice form only (item %s is a game)" % i)
        gates[i] = gate.gate_reply(config, prompts[i], s_rows[i].get("reply"))
        for pid in na.proposal_ids_in_order(prompts[i]["item"]):
            units.append((i, pid))
    composed_labels, counts = {}, {}
    for field in FIELDS:
        s_list, b_list, passes = [], [], {}
        for i, pid in units:
            rid = row_id(i, pid, field)
            s_entry = ((s_rows[i].get("reply") or {}).get("proposals") or {}).get(pid) or {}
            b_entry = ((b_rows[i].get("reply") or {}).get("proposals") or {}).get(pid) or {}
            g = (gold or {}).get(rid)
            s_list.append({"item_id": rid, "cluster": i, "gold": g, "label": s_entry.get(field)})
            b_list.append({"item_id": rid, "cluster": i, "gold": g, "label": b_entry.get(field)})
            passes[rid] = gates[i][pid]["passed"]
        rows, rule_counts, coverage = shimmer_system.compose_rows({"rows": s_list, "empty": {}},
                                                                  {"rows": b_list, "empty": {}},
                                                                  labels[field], passes, path=system_path)
        s_by = {r["item_id"]: r["label"] for r in s_list}
        b_by = {r["item_id"]: r["label"] for r in b_list}
        took_unreadable = both_unreadable = 0
        for r in rows:
            final = r["label"] if r["label"] in labels[field] else None
            s_ok, b_ok = s_by[r["item_id"]] in labels[field], b_by[r["item_id"]] in labels[field]
            if final is None:
                source = None
                both_unreadable += 1
            elif s_ok and final == s_by[r["item_id"]]:
                source = SHIMMER
            else:
                source = B1
                took_unreadable += not s_ok
            composed_labels[r["item_id"]] = (final, source)
        if gold is None:
            rule_counts = {k: v for k, v in rule_counts.items() if not k.endswith(("_right", "_wrong"))
                           and not k.startswith("sign_") and k != "by_relation"}
        rule_counts.update(took_b1_for_unreadable_shimmer=took_unreadable, both_unreadable=both_unreadable,
                           coverage=round(coverage, 6))
        counts[field] = rule_counts
    out = copy.deepcopy(system_answers)
    for r in out["rows"]:
        if r.get("group") != na.METHOD_GROUP or r.get("form") != "advice":
            continue
        i = r["item_id"]
        reply = r.get("reply") or {"proposals": {}, "trades": [], "approach": [], "alignment": {}, "state": {},
                                   "unknown_ids": 0}
        reply = dict(reply, proposals=dict(reply.get("proposals") or {}))
        for pid in na.proposal_ids_in_order(prompts[i]["item"]):
            entry = dict(reply["proposals"].get(pid) or {"id": pid})
            g = gates[i][pid]
            sources = {}
            for field in FIELDS:
                final, source = composed_labels[row_id(i, pid, field)]
                if final is None:
                    entry.pop(field, None)
                else:
                    entry[field] = final
                sources[field] = source
            entry.update({"from": sources, "quote_checked": g["passed"], "quote_gate": g["reason"]})
            entry["not_checked_by_python"] = any(s == SHIMMER for s in sources.values()) and not g["passed"]
            reply["proposals"][pid] = entry
        r["reply"] = reply
        r["composed"] = True
    gate_counts = gate.counts([gates[i][pid] for i, pid in units])
    out["composed_by"] = {"schema": SCHEMA, "system": shimmer_system.record(system_path),
                          "rule": "scripts/shimmer_system.compose_rows (quote_read.build_quote_arm)",
                          "gate": gate_counts, "labels": counts, "gold": gold is not None}
    return out, {"gate": gate_counts, "labels": counts}


def _read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def main(argv=None):
    import neg_advisor as na
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], allow_abbrev=False)
    sub = parser.add_subparsers(dest="command", required=True)
    c = sub.add_parser("compose", allow_abbrev=False)
    c.add_argument("--prompts", required=True, type=Path)
    c.add_argument("--system", required=True, type=Path)
    c.add_argument("--b1", required=True, type=Path)
    c.add_argument("--out", required=True, type=Path)
    args = parser.parse_args(argv)
    out_path = na.outside_repository(args.out)
    value = na.read_file(args.prompts)
    composed, counts = compose(value, _read(args.system), _read(args.b1))
    composed["composed_from"] = {k: hashlib.sha256(Path(p).read_bytes()).hexdigest()
                                 for k, p in (("prompts", args.prompts), ("system", args.system), ("b1", args.b1))}
    na._write_json(out_path, composed)
    print(json.dumps(counts, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
