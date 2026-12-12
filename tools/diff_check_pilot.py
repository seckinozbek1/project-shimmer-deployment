#!/usr/bin/env python3
"""Counts for the issue 309 pilot over tools/diff_check.py's own decisions (D-1577: no second flag step). No model, no network.

diff_check asks one narrow question per declared kind of each changed sentence and settles each answer against its threshold;
this file reads the saved decisions of a pass over the pilot's prompts and counts, per pair:

  planted pair   detected: its planted kind settled Yes; any_flag: some kind settled Yes; wrong_kind: a flag on another kind
  clean pair     false flag: some kind settled Yes
  every question flagged (settled Yes), cleared (settled No), unsettled (an outcome of its own: `cannot be settled`, a tie or
                 under the threshold; it is no flag and no failure) or no decision (no reply at all: the failed call)

Rule 20: no answer is dropped. A planted pair without a settled Yes on its kind is a miss. The full-coverage false-flag figure also
counts a clean pair with a question that has no decision at all; an unsettled answer is not that. The strict figure is printed beside
it. The only reader of planted_labels.json. The model is read from each decision's own record row, never from reply text.
Label: pilot, planted cases only, not real-world coverage; the pairs are easy and that is a limit.

    py -3.12 -X utf8 tools/diff_check_pilot.py --set pairs.json --prompts P --decisions decisions.jsonl --labels planted_labels.json
"""
import argparse
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "scripts")]
import choice_decision  # noqa: E402
import diff_check  # noqa: E402

PILOT = ROOT / "benchmark" / "dev_cases" / "legal_change_pilot"
LABEL = "pilot, planted cases only, not real-world coverage; the pairs are easy"
CLEAN = "clean"
FLAG, CLEAR, UNSETTLED, NO_DECISION = "flag", "clear", "unsettled", "no_decision"


def file_sha(path):
    return diff_check._sha(Path(path).read_text(encoding="utf-8"))


def load_labels(path=PILOT / "planted_labels.json"):
    return json.loads(Path(path).read_text(encoding="utf-8"))["labels"]


def load_bar(path=PILOT / "bar.json"):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _model_of(row):
    return row.get("model")


def read_decisions(path):
    """({prompt_id: decision}, model): the decisions file's rows are the record's: {id, model, decision}. One model only."""
    decisions, models = {}, set()
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if line.strip():
            row = json.loads(line)
            if isinstance(row.get("decision"), dict):
                decisions[row["id"]] = row["decision"]
            models.add(_model_of(row))
    if len(models) > 1:
        raise diff_check.DiffCheckRefused("the decisions come from more than one model: %s" % sorted(map(str, models)))
    return decisions, (models.pop() if models else None)


def outcome_of(decision, config):
    """flag, clear, unsettled or no_decision for one question's decision (the check's own settle and flag label)."""
    if not decision:
        return NO_DECISION
    settled = choice_decision.settle(decision, config["threshold"])
    if not settled["settled"]:
        return UNSETTLED
    if settled["decided"] == config["flag_label"]:
        return FLAG
    kind = {a["label"]: a["class"] for a in config["answers"]}.get(settled["decided"])
    return CLEAR if kind == "CLEAR" else UNSETTLED


def _share(n, d):
    return None if not d else n / d


def _labelled_set(set_path, labels):
    value = diff_check.load_set(set_path)
    for pair in value["pairs"]:
        pair["expected"] = [] if labels[pair["id"]] == CLEAN else [labels[pair["id"]]]
    return value


def score(set_path, prompts_path, decisions, labels, bar=None, model=None, config=None):
    config, bar = config or diff_check.load_config(), bar or load_bar()
    prompts = json.loads(Path(prompts_path).read_text(encoding="utf-8"))["prompts"]
    per_pair, totals = {}, {FLAG: 0, CLEAR: 0, UNSETTLED: 0, NO_DECISION: 0}
    for p in prompts:
        kind = diff_check.RED_LINE if p["rule_id"].startswith(diff_check.RED_LINE + "-") else p["rule_id"]
        got = outcome_of(decisions.get(p["prompt_id"]), config)
        totals[got] += 1
        row = per_pair.setdefault(p["item_id"], {"flagged": set(), "no_decision": 0, "unsettled": 0})
        if got == FLAG:
            row["flagged"].add(kind)
        elif got == NO_DECISION:
            row["no_decision"] += 1
        elif got == UNSETTLED:
            row["unsettled"] += 1
    kinds = sorted({v for v in labels.values() if v != CLEAN})
    planted = sorted(i for i, v in labels.items() if v != CLEAN)
    clean = sorted(i for i, v in labels.items() if v == CLEAN)
    seen = lambda i: per_pair.get(i, {"flagged": set(), "no_decision": 0, "unsettled": 0})  # noqa: E731
    hit = [i for i in planted if labels[i] in seen(i)["flagged"]]
    per = {}
    for kind in kinds:
        ids = [i for i in planted if labels[i] == kind]
        got = [i for i in ids if i in hit]
        per[kind] = {"n": len(ids), "detected": len(got), "detection": _share(len(got), len(ids))}
    false = [i for i in clean if seen(i)["flagged"]]
    failed = [i for i in clean if seen(i)["no_decision"] and i not in false]
    strict, full = _share(len(false), len(clean)), _share(len(false) + len(failed), len(clean))
    detection = _share(len(hit), len(planted))
    checks = {"detection": detection is not None and detection >= bar["detection_min"],
              "per_kind": all(v["detection"] is not None and v["detection"] >= bar["per_kind_detection_min"] for v in per.values()),
              "false_flag": full is not None and full <= bar["false_flag_max"]}
    with tempfile.TemporaryDirectory(prefix="diff_pilot_") as td:
        labelled = Path(td) / "labelled_set.json"
        labelled.write_text(json.dumps(_labelled_set(set_path, labels)), encoding="utf-8")
        table = diff_check.score(labelled, prompts_path, decisions, config)
    return {"label": LABEL, "model": model, "threshold": config["threshold"], "questions": totals,
            "planted": len(planted), "detected": len(hit), "detection_rate": detection, "per_kind": per,
            "any_flag_on_planted": sum(bool(seen(i)["flagged"]) for i in planted),
            "wrong_kind_flags": sum(bool(seen(i)["flagged"] - {labels[i]}) for i in planted),
            "clean": len(clean), "false_flags": len(false), "false_flag_rate": strict,
            "clean_with_no_decision": len(failed), "false_flag_rate_full_coverage": full,
            "diff_check_table": table["per_kind"], "bar": bar, "bar_checks": checks, "bar_met": all(checks.values())}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    for name in ("--set", "--prompts", "--decisions", "--labels"):
        ap.add_argument(name, required=True)
    a = ap.parse_args(argv)
    decisions, model = read_decisions(a.decisions)
    print(json.dumps(score(a.set, a.prompts, decisions, load_labels(a.labels), model=model), indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
