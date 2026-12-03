"""Executed proofs of benchmark/baselines/causal_score_rows.py (CAUSAL_LOCAL_ARMS_PREREG_20261202.md section 10 item 3,
sections 4 and 5, R6), on invented fixtures only: the adapters' own synthetic items, a stand-in model with
pre-authored replies (scripts/causal_probe_checks.py), no item of either set, no key of either set, no model.

The whole chain runs once on the fixtures (two staged parts per form, judged apart, merged, scoped, labelled, rows,
compare, report, decide, rule 21, summary). Then each proof is: every case passes, one rule is neutralised and
exactly its case fails, the rule is restored and every case passes again:
  setup failure refused (rule 20), B1 undecided A, B1 unparsed F, E refused A, E unparsed F, at the allowance F,
  QS takes the outcome of its source arm, rule 20 wrong class for a non-answer, QS against B1 is the primary and an
  E comparison is refused as QS, "incomplete: n of N" with no word, the 0/0 F1 resample count, the floors.
Sanity (operator): answers equal to gold give full marks; a constant answer gives the floor; the same answers under
B1, E and QS give the same figures and swapping arms swaps them.
Run: py -3.12 -X utf8 scripts/causal_score_rows_checks.py"""
from __future__ import annotations

import contextlib
import copy
import json
import shutil
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
for _p in (ROOT / "scripts", ROOT / "benchmark" / "baselines", ROOT / "benchmark" / "adapters"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import causal_score_rows as csr  # noqa: E402

csr.setup(ROOT)
import budgeted_score as bs  # noqa: E402
import causal_probe as cp  # noqa: E402
import causal_probe_checks as cpc  # noqa: E402
from common import cli as adapter_cli  # noqa: E402
from common import compare as cmp  # noqa: E402
from common import mapping  # noqa: E402

SEED = 20261202


@contextlib.contextmanager
def _folder():
    path = Path(tempfile.mkdtemp(prefix="causal_score_rows_checks_"))
    try:
        yield path
    finally:
        shutil.rmtree(path, ignore_errors=True)


def _write(path, value):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(value, indent=1), encoding="utf-8")


def _staged(folder, value, arm, part):
    """One staged prompts file: the prompts of one form, every other item (two parts per form)."""
    prompts = [p for p in value["prompts"] if p["arm"] == arm]
    prompts = prompts[part::2]
    path = folder / "staged" / ("%s_%d" % (arm, part)) / "replay_prompts.json"
    _write(path, dict(value, prompts=prompts, prompt_count=len(prompts)))
    return path


def world(folder):
    """The whole chain on the stand-in pass; returns the paths and outputs the cases read."""
    builds = cpc._builds(folder)
    value = cp.build([builds[n] for n in cp.DATASETS], folder / "prompts.json")
    cpc.StandIn.table = cpc._table(builds)
    cpc.StandIn.fields_text = {i: v["fields_text"] for i, v in value["items"].items()}
    staged = {arm: [_staged(folder, value, arm, k) for k in (0, 1)] for arm in ("b1", "fields")}
    runs, judged = {}, {}
    with patch("decoding_policy.usage_fields", cpc._usage):
        for arm, files in staged.items():
            for k, f in enumerate(files):
                run = folder / "runs" / ("%s_%d" % (arm, k))
                cp.run(f, run, backend_factory=cpc.StandIn, reader=cpc.READER, run_id="rows-%s-%d" % (arm, k))
                runs[(arm, k)] = run
                judged[(arm, k)] = folder / "judged" / ("%s_%d" % (arm, k))
                cp.judge(f, run, judged[(arm, k)])
    w = {"folder": folder, "builds": builds, "staged": staged, "judged": judged}
    w["merge"] = csr.merge([judged[("b1", k)] for k in (0, 1)], [judged[("fields", k)] for k in (0, 1)], folder / "merged")
    for form in ("b1", "fields"):
        csr.replies([(staged[form][k], runs[(form, k)]) for k in (0, 1)], form, folder / ("replies_%s.json" % form))
    w["sets"] = {}
    for ds in cp.DATASETS:
        adapter = csr.M["adapters"][ds]
        n = len(json.loads((builds[ds] / "items.json").read_text(encoding="utf-8"))["items"])
        d = folder / "score" / ds
        csr.scope(ds, builds[ds] / "items.json", staged["b1"], staged["fields"], n, d / "items.json", d / "scope.json")
        _write(d / "b1_labels.json", adapter_cli.label(adapter, d / "items.json", "B1", folder / "merged" / "b1"))
        _write(d / "e_labels.json", cmp.label_fields(adapter, d / "items.json", folder / "merged" / ("answers_%s.json" % ds)))
        rc = csr.rows(ds, d / "items.json", builds[ds], d / "b1_labels.json", d / "e_labels.json",
                      folder / "replies_b1.json", folder / "replies_fields.json", d)
        read = lambda p: json.loads(Path(p).read_text(encoding="utf-8"))  # noqa: E731
        for a in ("qs", "e"):
            _write(d / ("compare_%s.json" % a), cmp.compare(adapter, read(d / ("%s_scored.json" % a)),
                                                            read(d / "b1_scored.json"), builds[ds]))
        for a in ("b1", "e", "qs"):
            _write(d / ("report_%s.json" % a), cmp.report(adapter, read(d / ("%s_scored.json" % a)), builds[ds]))
        bs.main(["score", "--rows", str(d / "budgeted_rows.jsonl"), "--seed", str(SEED), "--gold-upper-bound",
                 "--out", str(d / "budgeted.json")])
        w["sets"][ds] = {"dir": d, "rows": rc, "n": n}
    for arm in (csr.QS, csr.E):
        a = arm.lower()
        csr.decide({ds: w["sets"][ds]["dir"] / ("compare_%s.json" % a) for ds in cp.DATASETS},
                   {ds: w["sets"][ds]["dir"] / "scope.json" for ds in cp.DATASETS},
                   {ds: w["sets"][ds]["rows"]["held_both_replies"] for ds in cp.DATASETS}, arm,
                   folder / ("decision_%s.json" % a))
    csr.summary({ds: w["sets"][ds]["dir"] for ds in cp.DATASETS}, builds, {},
                {arm: folder / ("decision_%s.json" % arm.lower()) for arm in (csr.QS, csr.E)},
                {ds: w["sets"][ds]["dir"] / "budgeted.json" for ds in cp.DATASETS},
                folder / "merged" / "merge_counts.json", folder / "summary.json")
    w["summary"] = json.loads((folder / "summary.json").read_text(encoding="utf-8"))
    return w


# ---------------------------------------------------------------------------
# cases


def _refused(function):
    try:
        function()
    except csr.Refused:
        return True
    return False


def _row(basis, cls, label):
    return {"basis": basis, "class": cls, "label": label}


def _correct(label, gold):
    return label == gold


def case_setup_failure(w):
    b1_dir = w["folder"] / "judged_setup_copy"
    if b1_dir.exists():
        shutil.rmtree(b1_dir)
    shutil.copytree(w["judged"][("b1", 0)], b1_dir)
    doc = next((b1_dir / "b1").iterdir())
    (doc / mapping.B1_SETUP_FAILURE_FILE).write_text('{"kind": "invented"}', encoding="utf-8")
    out = w["folder"] / "merged_setup_copy"
    shutil.rmtree(out, ignore_errors=True)
    ok = _refused(lambda: csr.merge([b1_dir], [], out))
    shutil.rmtree(out, ignore_errors=True)
    return ok


def case_b1_undecided_a(_w):
    return csr.b1_outcome(_row("b1_label", mapping.UNDECIDED, mapping.ABSTAIN), "yes", False, _correct) == "A"


def case_b1_unparsed_f(_w):
    return csr.b1_outcome(_row("b1_parse_failure", mapping.ABSTAIN, mapping.ABSTAIN), "yes", False, _correct) == "F"


def case_e_refused_a(_w):
    return csr.e_outcome(_row("fields_refused", mapping.ABSTAIN, mapping.ABSTAIN), "yes", False, _correct) == "A"


def case_e_unparsed_f(_w):
    return (csr.e_outcome(_row("fields_unparsed", mapping.ABSTAIN, mapping.ABSTAIN), "yes", False, _correct) == "F"
            and csr.e_outcome(_row("fields_missing", mapping.ABSTAIN, mapping.ABSTAIN), "yes", False, _correct) == "F")


def case_allowance_f(_w):
    return (csr.b1_outcome(_row("b1_label", mapping.CLEAR, "yes"), "yes", True, _correct) == "F"
            and csr.e_outcome(_row("fields_computed", mapping.CLEAR, "yes"), "yes", True, _correct) == "F"
            and csr.b1_outcome(_row("b1_label", mapping.CLEAR, "yes"), "yes", False, _correct) == "C")


def case_qs_inherits(w):
    """In the fixture chain the stand-in's E refusal (CLadder source 2) makes QS take B1's label and outcome."""
    d, f = w["sets"]["cladder"]["dir"], w["folder"]
    out = f / "rows_again"
    shutil.rmtree(out, ignore_errors=True)
    csr.rows("cladder", d / "items.json", w["builds"]["cladder"], d / "b1_labels.json", d / "e_labels.json",
             f / "replies_b1.json", f / "replies_fields.json", out)
    rows = [json.loads(x) for x in (out / "budgeted_rows.jsonl").read_text(encoding="utf-8").splitlines()]
    by = {(r["arm"], r["item_id"]): r["outcome"] for r in rows}
    labels = {(r["arm"], r["item_id"]): r for r in rows}
    ids = sorted({r["item_id"] for r in rows})
    qs = {r["item_id"]: r["label"] for r in
          json.loads((out / "qs_labels.json").read_text(encoding="utf-8"))["primary"]["labels"]}
    e = {r["item_id"]: r for r in json.loads((d / "e_labels.json").read_text(encoding="utf-8"))["primary"]["labels"]}
    shutil.rmtree(out, ignore_errors=True)
    # an item whose E reply was refused takes B1's outcome; every QS outcome is B1's or E's
    refused = [i for i in ids if e[i]["basis"] == "fields_refused"]
    return (bool(refused) and all(by[("QS", i)] == by[("B1", i)] for i in refused)
            and all(by[("QS", i)] in (by[("B1", i)], by[("E", i)]) for i in ids) and len(labels) == 3 * len(qs))


def _c2c_labels(build, choose):
    adapter = csr.M["adapters"]["corr2cause"]
    items = mapping.read_items(build / "items.json")
    rows = [mapping._row(adapter.SPEC, i, "X", choose(i["item_id"])) for i in items]
    return {"primary": mapping._labels(adapter.SPEC, "X", rows, [])}


def _gold(build):
    answers, _ = csr.M["metrics"].read_gold(build)
    return {i: a["gold"] for i, a in answers.items()}


def case_rule20(w):
    """A non-answer on a gold-invalid item is read as valid: a false positive, and wrong."""
    adapter = csr.M["adapters"]["corr2cause"]
    build = w["builds"]["corr2cause"]
    gold = _gold(build)
    labels = _c2c_labels(build, lambda i: {"class": mapping.ABSTAIN, "basis": "fields_unparsed"})
    view = csr.scored_view(adapter, labels, gold)
    pairs = [(r["label"], gold[r["item_id"]]) for r in view["primary"]["labels"]]
    s = csr.M["metrics"].class_scores(pairs, "valid")
    invalid = sum(1 for g in gold.values() if g == "invalid")
    return s["fp"] == invalid and s["tp"] == 0 and not any(cmp._correct(adapter)(p, g) for p, g in pairs)


def case_qs_primary(w):
    folder = w["folder"]
    dec = json.loads((folder / "decision_qs.json").read_text(encoding="utf-8"))
    worded = dec["role"] == "primary" and all("QS" in v["comparison"] for v in dec["primary"].values())
    blocks = {ds: w["sets"][ds]["dir"] / "compare_e.json" for ds in cp.DATASETS}
    scopes = {ds: w["sets"][ds]["dir"] / "scope.json" for ds in cp.DATASETS}
    held = {ds: w["sets"][ds]["n"] for ds in cp.DATASETS}
    out = folder / "decision_wrong.json"
    out.unlink(missing_ok=True)
    refused = _refused(lambda: csr.decide(blocks, scopes, held, csr.QS, out))
    out.unlink(missing_ok=True)
    return worded and refused


def case_incomplete(w):
    folder = w["folder"]
    blocks = {ds: w["sets"][ds]["dir"] / "compare_qs.json" for ds in cp.DATASETS}
    scopes = {ds: w["sets"][ds]["dir"] / "scope.json" for ds in cp.DATASETS}
    held = {ds: w["sets"][ds]["n"] for ds in cp.DATASETS}
    held["cladder"] -= 1
    out = folder / "decision_short.json"
    out.unlink(missing_ok=True)
    csr.decide(blocks, scopes, held, csr.QS, out)
    dec = json.loads(out.read_text(encoding="utf-8"))
    out.unlink(missing_ok=True)
    n = w["sets"]["cladder"]["n"]
    return (dec["primary"]["cladder"]["word"] == "incomplete: %d of %d" % (n - 1, n)
            and dec["primary"]["cladder"]["met"] is None and dec["primary"]["corr2cause"]["word"] in ("met", "not met"))


def case_zero_f1(w):
    adapter = csr.M["adapters"]["corr2cause"]
    build = w["builds"]["corr2cause"]
    gold = _gold(build)
    never = _c2c_labels(build, lambda i: {"class": mapping.FLAG, "basis": "fields_computed"})
    right = _c2c_labels(build, lambda i: {"class": mapping.CLEAR if gold[i] == "valid" else mapping.FLAG,
                                          "basis": "fields_computed"})
    z = csr.zero_f1_resamples(adapter, never, right, build)
    ref = cmp.compare(adapter, never, right, build)["primary"]
    return z["a"] > 0 and z["b"] > 0 and z["a"] == z["b"] and (z["low"], z["high"]) == (ref["low"], ref["high"])


def case_floors(_w):
    f = csr.floors({"valid": 3, "invalid": 7}, ["valid", "invalid"], 10)
    return (abs(f["majority_accuracy"] - 0.7) < 1e-12 and f["always_invalid"] == {"accuracy": 0.7, "f1": 0.0}
            and abs(f["always_valid"]["f1"] - 0.6 / 1.3) < 1e-12 and abs(f["always_valid"]["accuracy"] - 0.3) < 1e-12)


def case_summary_safe(w):
    """The summary holds no item id of the fixtures."""
    text = json.dumps(w["summary"])
    ids = [r["item_id"] for ds in cp.DATASETS
           for r in json.loads((w["builds"][ds] / "items.json").read_text(encoding="utf-8"))["items"]]
    return not any(i in text for i in ids) and set(w["summary"]["sets"]) == set(cp.DATASETS)


CASES = [("setup failure refused", case_setup_failure), ("B1 undecided A", case_b1_undecided_a),
         ("B1 unparsed F", case_b1_unparsed_f), ("E refused A", case_e_refused_a), ("E unparsed F", case_e_unparsed_f),
         ("at the allowance F", case_allowance_f), ("QS inherits its source arm", case_qs_inherits),
         ("rule 20 wrong class", case_rule20), ("QS primary, E refused as QS", case_qs_primary),
         ("incomplete n of N", case_incomplete), ("0/0 F1 resamples", case_zero_f1), ("floors", case_floors),
         ("summary builder-safe", case_summary_safe)]


def failing(w):
    return [name for name, fn in CASES if not fn(w)]


def _b1_no_allowance(row, gold, at_allowance, correct):
    return ORIG["b1_outcome"](row, gold, False, correct)


def _b1_undecided_f(row, gold, at_allowance, correct):
    out = ORIG["b1_outcome"](row, gold, at_allowance, correct)
    return "F" if out == "A" else out


def _b1_unparsed_a(row, gold, at_allowance, correct):
    out = ORIG["b1_outcome"](row, gold, at_allowance, correct)
    return "A" if out == "F" and not at_allowance else out


def _e_refused_f(row, gold, at_allowance, correct):
    out = ORIG["e_outcome"](row, gold, at_allowance, correct)
    return "F" if out == "A" else out


def _e_unparsed_a(row, gold, at_allowance, correct):
    out = ORIG["e_outcome"](row, gold, at_allowance, correct)
    return "A" if out == "F" and not at_allowance else out


ORIG = {k: getattr(csr, k) for k in ("b1_outcome", "e_outcome", "floors")}

NEUTRALISED = [
    ("setup failure refused", "setup_failures", lambda dirs: 0),
    ("B1 undecided A", "b1_outcome", _b1_undecided_f),
    ("B1 unparsed F", "b1_outcome", _b1_unparsed_a),
    ("E refused A", "e_outcome", _e_refused_f),
    ("E unparsed F", "e_outcome", _e_unparsed_a),
    ("at the allowance F", "b1_outcome", _b1_no_allowance),
    ("QS inherits its source arm", "source_of", lambda row, bad, e_by: csr.E),
    ("rule 20 wrong class", "scored_view", lambda adapter, labels, gold: labels),
    ("QS primary, E refused as QS", "arm_matches", lambda block, name, a_label: True),
    ("incomplete n of N", "word_for", lambda planned, held, met: "met" if met else "not met"),
    ("0/0 F1 resamples", "is_zero_f1", lambda scores: False),
    ("floors", "floors", lambda counts, names, n: dict(ORIG["floors"](counts, names, n),
                                                       majority_accuracy=min(counts.values()) / n)),
]


def sanity(w):
    """Operator sanity tests on the scored views, compare, report and rule 21, both sets."""
    out = []
    for ds in cp.DATASETS:
        adapter = csr.M["adapters"][ds]
        spec, build = adapter.SPEC, w["builds"][ds]
        gold = _gold(build)
        items = mapping.read_items(build / "items.json")
        names = (spec.labels[mapping.CLEAR], spec.labels[mapping.FLAG])

        def labels(arm, choose, basis):
            rows = [mapping._row(spec, i, arm, {"class": csr.class_of(spec, choose(i["item_id"])), "basis": basis})
                    for i in items]
            return csr.scored_view(adapter, {"primary": mapping._labels(spec, arm, rows, [])}, gold)

        def budget(lab, arm):
            correct = cmp._correct(adapter)
            rows = [{"item_id": r["item_id"], "arm": arm, "benchmark": ds, "gold": gold[r["item_id"]],
                     "outcome": csr.e_outcome(r, gold[r["item_id"]], False, correct)} for r in lab["primary"]["labels"]]
            return bs.score(rows, SEED)[0]["groups"][0]

        def figs(rep):
            return rep["overall"]["value"], (rep.get("bootstrap") or {}).get("value")
        perfect = labels("QS", lambda i: gold[i], "fields_computed")
        acc, f1 = figs(cmp.report(adapter, perfect, build))
        out.append(("full marks %s" % ds, acc == 1.0 and f1 in (None, 1.0) and budget(perfect, "QS")["BA"] == 1.0))
        const = labels("QS", lambda i: names[0], "fields_computed")
        n = len(gold)
        counts = {k: sum(1 for g in gold.values() if g == k) for k in names}
        fl = csr.floors(counts, list(names), n)
        acc, f1 = figs(cmp.report(adapter, const, build))
        ok = abs(acc - counts[names[0]] / n) < 1e-12 and abs(budget(const, "QS")["BA"] - counts[names[0]] / n) < 1e-12
        if f1 is not None:
            ok = ok and abs(f1 - fl["always_" + names[0]]["f1"]) < 1e-12
        out.append(("constant floor %s" % ds, ok))
        mixed = lambda i: names[0] if hash(i) % 3 else names[1]  # noqa: E731
        reps = {}
        for arm in ("B1", "E", "QS"):
            rep = cmp.report(adapter, labels(arm, mixed, "fields_computed"), build)
            rep.pop("arm")
            g = budget(labels(arm, mixed, "fields_computed"), arm)
            reps[arm] = (rep, {k: g[k] for k in ("N", "C", "W", "A", "F", "BA", "coverage", "strict_accuracy")})
        out.append(("same answers same figures %s" % ds, reps["B1"] == reps["E"] == reps["QS"]))
        ab = cmp.compare(adapter, labels("QS", mixed, "x"), labels("B1", lambda i: gold[i], "x"), build)
        ba = cmp.compare(adapter, labels("B1", lambda i: gold[i], "x"), labels("QS", mixed, "x"), build)
        o1, o2 = ab["overall"], ba["overall"]
        ok = (o1["a_correct"], o1["b_correct"], o1["mcnemar_exact_two_sided_p"]) == (o2["b_correct"], o2["a_correct"],
                                                                                     o2["mcnemar_exact_two_sided_p"])
        if "primary" in ab:
            ok = ok and abs(ab["primary"]["difference"] + ba["primary"]["difference"]) < 1e-12
        out.append(("swap arms swaps figures %s" % ds, ok))
    return out


def run_checks():
    with _folder() as folder:
        w = world(folder)
        first = failing(w)
        if first:
            return "FAIL", "failed before neutralising: " + ", ".join(first)
        for name, attr, fake in NEUTRALISED:
            saved = getattr(csr, attr)
            setattr(csr, attr, fake)
            try:
                caught = failing(w)
            finally:
                setattr(csr, attr, saved)
            if caught != [name]:
                return "FAIL", "neutralised %s: expected only its case to fail, got %s" % (attr, caught)
        again = failing(w)
        if again:
            return "FAIL", "restore failed: " + ", ".join(again)
        sane = sanity(w)
        bad = [n for n, ok in sane if not ok]
        if bad:
            return "FAIL", "sanity: " + ", ".join(bad)
        s = w["summary"]
        return "PASS", ("%d cases, %d neutralised (each caught alone) and restored; sanity %d of %d; fixture chain: "
                        "merge %s, words QS %s" % (len(CASES), len(NEUTRALISED), len(sane), len(sane),
                                                   json.dumps(w["merge"]["answers"], sort_keys=True),
                                                   json.dumps({k: v["word"] for k, v in s["decisions"]["QS"]["primary"].items()},
                                                              sort_keys=True)))


if __name__ == "__main__":
    status, text = run_checks()
    print(status, text)
    sys.exit(0 if status == "PASS" else 1)
