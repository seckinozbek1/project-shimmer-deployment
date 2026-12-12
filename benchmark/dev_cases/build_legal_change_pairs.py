#!/usr/bin/env python3
"""Builds the 30 (source, proposed) pairs of the issue 309 pilot from legal_change_pilot/templates.json with the seed
declared there. Invented text only. Writes, beside the templates:

  pairs.json           a tools/diff_check.py accuracy set (diff-check-set-v1) with no expected kind: [{id, source, proposed,
                       expected: []}], what diff_check's replay and the pod runner may read
  planted_labels.json  {pair_id: change type or "clean"}, read only by tools/diff_check_pilot.py

    py -3.12 -X utf8 benchmark/dev_cases/build_legal_change_pairs.py [--check]

--check builds in memory and compares with the files on disk (exit 1 on a difference). No model, no network.
"""
import argparse
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent / "legal_change_pilot"
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
TYPES = ("dropped_condition", "one_way_ban", "widened_scope", "clean")


def load_templates(path=HERE / "templates.json"):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def shuffle_order(items, rng):
    items = list(items)
    rng.shuffle(items)
    return items


def sentence(template, a, b):
    """The template filled in, its first letter capital (a role word can open a sentence)."""
    text = template.format(A=a, B=b)
    return text[:1].upper() + text[1:]


def build(templates=None):
    """(pairs, labels): the same seed gives the same bytes."""
    t = templates or load_templates()
    rng = random.Random(t["seed"])
    chosen = []
    for kind in TYPES:
        entries = t[kind]
        if len(entries) < t["counts"][kind]:
            raise ValueError("templates: %s has fewer entries than its count" % kind)
        chosen += [(kind, e) for e in entries[:t["counts"][kind]]]
    pairs, labels = [], {}
    for n, (kind, (src, prop)) in enumerate(shuffle_order(chosen, rng), start=1):
        a, b = rng.choice(t["parties"])
        first, second = rng.sample(t["fillers"], 2)
        doc = "## Clause\n\n%s %s %s\n"
        pid = "lc%02d" % n
        pairs.append({"id": pid,
                      "source": doc % (first, sentence(src, a, b), second),
                      "proposed": doc % (first, sentence(prop, a, b), second), "expected": []})
        labels[pid] = kind
    return pairs, labels


def render(pairs, labels):
    return (json.dumps({"schema": "diff-check-set-v1", "description": "Invented pilot pairs for issue 309; no expected kind (the labels are planted_labels.json, read only by tools/diff_check_pilot.py).", "pairs": pairs}, ensure_ascii=False, indent=2) + "\n",
            json.dumps({"description": "Planted change type per pair. Read only by tools/diff_check_pilot.py.",
                        "labels": labels}, ensure_ascii=False, indent=2) + "\n")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args(argv)
    pairs_text, labels_text = render(*build())
    targets = {HERE / "pairs.json": pairs_text, HERE / "planted_labels.json": labels_text}
    if args.check:
        bad = [p.name for p, text in targets.items() if not p.is_file() or p.read_text(encoding="utf-8") != text]
        print("DIFFERS: " + ", ".join(bad) if bad else "OK: files match the build")
        return 1 if bad else 0
    for path, text in targets.items():
        path.write_text(text, encoding="utf-8", newline="\n")
    print("wrote %d pairs" % len(json.loads(pairs_text)["pairs"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
