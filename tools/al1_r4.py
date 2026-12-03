#!/usr/bin/env python3
"""AL1 scoring revision 4 (D-1222 points 2 and 4; REQ-AL1-SCORE-20261202 revision 4), run by role B beside the pinned
scorers (al1_rows.py b94e0a8e, budgeted_score.py a668d50f, al1_paired.py d951d475), none of them changed.

    py -3.12 -X utf8 al1_r4.py failed --map IDMAP_AL1.json --staged STAGED --base UNFINISHED.json --out UNFINISHED_F.json
    py -3.12 -X utf8 al1_r4.py reasons --reads READS_MAPPED.jsonl --ids UNFINISHED_F.json --arm B3_before [--require abstain]
    py -3.12 -X utf8 al1_r4.py readtime --reads-in READS_MAPPED.jsonl --side before|after --reads-out READS_READTIME.jsonl
    py -3.12 -X utf8 al1_r4.py invent-keys --keys KEY [KEY ...] --out-dir DIR [--seed 20261203]

failed: the item ids (mapped, "<article>:<id>") of the 10 tables whose B3 runs ended semantic_incomplete on both sides
(al1_002, 009, 010, 011, 013, 021, 030, 031, 035, 047; 41 statements; AL1 diagnosis (a)), from each staged bundle's
b1/items.json and the id map, added under B3_before and B3_after to the base unfinished file (every other list
copied). That file, given to `al1_rows.py rows --unfinished`, is the post-hoc F variant (D-1222 point 2): the 41
count F in both B3 arms and, through al1_rows' unfinished-B3 rule, F in both QS arms. Refused unless exactly 41.

reasons: the reader's reason counts of the listed items in one arm of a mapped read; with --require, exit 2 unless
every listed item is there with that reason (D-1222 point 2 rests on prereg lines 255 to 260: a failed SEM-TAB B3 run
reaches the reader as the ABSTAIN label with the reason "abstain").

readtime: the read-time line's reads of one side (D-1222 point 4: the declared B1 arm never ran at the read time).
The B3 rows are copied unchanged; no B1 row is written (al1_rows then gives B1 "no result at the read time", F, on
every item); each QS row is the (d) rule of quote_read.build_quote_arm (dab9b6f4) with B1 absent: Shimmer readable
(reason correct or wrong) keeps Shimmer's label and reason (rule 3; rule 2 needs a readable B1), Shimmer unreadable
gives ABSTAIN with the reason "abstain" (rule 1 with an unreadable B1), which al1_rows counts A only when both parts
end A, so F here. Prints counts only, and how many QS rows differ from the read's own composition (the composed
labels that came from the new B1).

invent-keys: the dry stage's keys. Each key file is copied as JSON with every item's "gold" replaced by a seeded draw
over the gold values the given keys hold (two expected); written to DIR/<the key's parent folder>/<its name>. Never
prints a label. Refused if DIR exists.

Prints counts and digests only, never an id or a label. Exit 0 written or checked; 2 refused.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import sys
from pathlib import Path

FAILED_TABLES = ("al1_002", "al1_009", "al1_010", "al1_011", "al1_013", "al1_021", "al1_030", "al1_031", "al1_035",
                 "al1_047")
FAILED_ITEMS = 41
READABLE = ("correct", "wrong")
KNOWN_REASONS = frozenset({"correct", "wrong", "abstain", "empty", "missing", "outside_label_set", "refused",
                           "unparsed"})
SIDES = ("before", "after")
ARMS = ("B1", "B3_before", "B3_after", "QS_before", "QS_after")
GUARDS = {"failed_count": True, "require": True, "readtime_b1": True, "readtime_rule": True, "keys_labels": True}


class Refused(Exception):
    pass


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read_jsonl(path):
    rows = []
    for k, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if line.strip():
            try:
                rows.append(json.loads(line))
            except ValueError:
                raise Refused("line %d of %s is not JSON" % (k, Path(path).name))
    return rows


def write_once(path, text):
    with open(Path(path), "x", encoding="utf-8", newline="\n") as stream:
        stream.write(text)


def jsonl(rows):
    return "".join(json.dumps(r, sort_keys=True, ensure_ascii=False) + "\n" for r in rows)


# ---------------------------------------------------------------------------


def failed_ids(map_value, staged, tables=FAILED_TABLES, expect=FAILED_ITEMS):
    m = map_value["item_to_mapped"]
    out = []
    for t in tables:
        value = json.loads((Path(staged) / t / "b1" / "items.json").read_text(encoding="utf-8"))
        rows = value.get("items") if isinstance(value, dict) else value
        for r in rows:
            if r["item_id"] not in m:
                raise Refused("an item of bundle %s has no mapping" % t)
            out.append(m[r["item_id"]])
    if len(set(out)) != len(out):
        raise Refused("an item appears twice in the failed tables")
    if GUARDS["failed_count"] and len(out) != expect:
        raise Refused("the failed tables hold %d items, not %d" % (len(out), expect))
    return sorted(out)


def f_variant(base, ids):
    out = {a: sorted(set((base or {}).get(a) or ())) for a in ARMS}
    for a in ("B3_before", "B3_after"):
        out[a] = sorted(set(out[a]) | set(ids))
    return out


def reason_counts(rows, arm, ids):
    want = set(ids)
    counts, seen = {}, set()
    for r in rows:
        if r.get("arm") == arm and r.get("item_id") in want:
            seen.add(r["item_id"])
            counts[r.get("reason")] = counts.get(r.get("reason"), 0) + 1
    return counts, len(want - seen)


def readtime(rows, side):
    """(rows of the read-time line, counts) for one side's mapped read."""
    b3_arm, qs_arm = "B3_" + side, "QS_" + side
    b3 = {}
    qs_in = {}
    for r in rows:
        arm = r.get("arm")
        if arm not in ("B1", b3_arm, qs_arm):
            raise Refused("a row of arm %r in the %s read" % (arm, side))
        if r.get("reason") not in KNOWN_REASONS:
            raise Refused("a row with an unknown reason in the %s read" % side)
        if arm == b3_arm:
            if r["item_id"] in b3:
                raise Refused("an item appears twice in %s" % b3_arm)
            b3[r["item_id"]] = r
        elif arm == qs_arm:
            qs_in[r["item_id"]] = r
    if not b3 or set(qs_in) != set(b3):
        raise Refused("the %s read's QS items are not its B3 items" % side)
    out, counts, changed = [], {}, 0
    for i in sorted(b3):
        s = b3[i]
        out.append(dict(s))
        if s["reason"] in READABLE or not GUARDS["readtime_rule"]:
            q = {"item_id": i, "arm": qs_arm, "reason": s["reason"], "label": s.get("label"), "gold": s.get("gold")}
        else:
            q = {"item_id": i, "arm": qs_arm, "reason": "abstain", "label": "ABSTAIN", "gold": s.get("gold")}
        changed += (qs_in[i].get("label"), qs_in[i].get("reason")) != (q["label"], q["reason"])
        out.append(q)
        counts[q["reason"]] = counts.get(q["reason"], 0) + 1
    if not GUARDS["readtime_b1"]:
        out += [dict(r) for r in rows if r.get("arm") == "B1"]
    return out, dict(items=len(b3), qs_reasons=counts, qs_changed_from_read=changed)


def invent_keys(keys, out_dir, seed):
    out_dir = Path(out_dir)
    if out_dir.exists():
        raise Refused("the output folder exists: written once")
    values = []
    for k in keys:
        value = json.loads(Path(k).read_text(encoding="utf-8"))
        items = value.get("items") if isinstance(value, dict) else None
        if not isinstance(items, list) or not items or any("gold" not in it for it in items):
            raise Refused("a key file holds no items with a gold field")
        values.append(value)
    labels = sorted({it["gold"] for v in values for it in v["items"]})
    if GUARDS["keys_labels"] and len(labels) != 2:
        raise Refused("the keys hold %d gold values, not 2" % len(labels))
    rng = random.Random(seed)
    names = [Path(k).parent.name + "/" + Path(k).name for k in keys]
    if len(set(names)) != len(names):
        raise Refused("two keys share a folder name")
    n = 0
    for name, value in zip(names, values):
        fake = json.loads(json.dumps(value))
        for it in fake["items"]:
            it["gold"] = rng.choice(labels)
            n += 1
        path = out_dir / name
        path.parent.mkdir(parents=True, exist_ok=False)
        write_once(path, json.dumps(fake, indent=2, ensure_ascii=False) + "\n")
    return dict(keys=len(keys), items=n, gold_values=len(labels))


def main(argv=None):
    ap = argparse.ArgumentParser(prog="al1_r4.py")
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("failed")
    f.add_argument("--map", required=True)
    f.add_argument("--staged", required=True)
    f.add_argument("--base", required=True)
    f.add_argument("--out", required=True)
    r = sub.add_parser("reasons")
    r.add_argument("--reads", required=True)
    r.add_argument("--ids", required=True)
    r.add_argument("--arm", required=True)
    r.add_argument("--require")
    t = sub.add_parser("readtime")
    t.add_argument("--reads-in", required=True)
    t.add_argument("--side", required=True, choices=SIDES)
    t.add_argument("--reads-out", required=True)
    k = sub.add_parser("invent-keys")
    k.add_argument("--keys", nargs="+", required=True)
    k.add_argument("--out-dir", required=True)
    k.add_argument("--seed", type=int, default=20261203)
    a = ap.parse_args(argv)
    try:
        if a.cmd == "failed":
            map_value = json.loads(Path(a.map).read_text(encoding="utf-8"))
            base = json.loads(Path(a.base).read_text(encoding="utf-8"))
            ids = failed_ids(map_value, a.staged)
            value = f_variant(base, ids)
            write_once(a.out, json.dumps(value, indent=1, sort_keys=True) + "\n")
            print("failed tables %d, items %d; F variant written: %s; sha256 %s" % (
                len(FAILED_TABLES), len(ids), ", ".join("%s %d" % (x, len(value[x])) for x in ARMS), sha(a.out)))
        elif a.cmd == "reasons":
            listed = json.loads(Path(a.ids).read_text(encoding="utf-8"))
            ids = listed.get(a.arm) if isinstance(listed, dict) else listed
            counts, absent = reason_counts(read_jsonl(a.reads), a.arm, ids or [])
            print("reasons %s over %d listed items: %s; absent from the read %d" % (
                a.arm, len(ids or []), ", ".join("%s %d" % kv for kv in sorted(counts.items())) or "none", absent))
            if a.require and GUARDS["require"] and (absent or set(counts) != {a.require}):
                print("al1_r4 refused: not every listed item has the reason %s" % a.require)
                return 2
        elif a.cmd == "readtime":
            rows, counts = readtime(read_jsonl(a.reads_in), a.side)
            write_once(a.reads_out, jsonl(rows))
            print("read-time %s: %d items; B1 rows 0 (declared B1 absent); QS %s; QS rows differing from the read's "
                  "composition %d; written %d rows, sha256 %s" % (
                      a.side, counts["items"], ", ".join("%s %d" % kv for kv in sorted(counts["qs_reasons"].items())),
                      counts["qs_changed_from_read"], len(rows), sha(a.reads_out)))
        else:
            got = invent_keys(a.keys, a.out_dir, a.seed)
            print("invented keys: %(keys)d files, %(items)d items, drawn over %(gold_values)d gold values" % got)
    except (Refused, OSError, ValueError, KeyError) as exc:
        print("al1_r4 refused: %s" % exc)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
