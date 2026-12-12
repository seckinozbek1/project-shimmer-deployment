"""Gate check: the issue 309 pilot over tools/diff_check.py (D-1577): the 30-pair builder, the scorer, the pod prompts and the
pod's one-forward-pass decision. No model anywhere: every decision below is a PRE-AUTHORED STUB, so only what Python does around
the answers is proven. Each proof is neutralise, fail, restore, pass (scripts/effect_proof.py).

Run: py -3.12 -X utf8 tools/diff_check_pilot_checks.py
"""
import contextlib
import importlib.util
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT / "scripts", ROOT / "tools", ROOT / "tools" / "runpod_jobs", ROOT / "tools" / "runpod"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import choice_decision  # noqa: E402
import diff_ask  # noqa: E402
import diff_check  # noqa: E402
import diff_check_pilot as pilot  # noqa: E402
from effect_proof import prove_effect  # noqa: E402

PILOT = ROOT / "benchmark" / "dev_cases" / "legal_change_pilot"
CONFIG = diff_check.load_config()
_spec = importlib.util.spec_from_file_location("build_legal_change_pairs", ROOT / "benchmark" / "dev_cases" / "build_legal_change_pairs.py")
builder = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(builder)


def _replay(td):
    out = Path(td) / "replay.json"
    return out, diff_check.replay_prompts(PILOT / "pairs.json", out, CONFIG)


def _decision(label, p):
    """A decision of the check's own shape: `label` carries probability p, the rest share what is left."""
    rest = (1 - p) / 2
    return {"schema": choice_decision.SCHEMA, "declared_mass": 0.9, "undeclared_top": None,
            "answers": [{"label": a["label"], "surface": a["surface"], "token_id": n,
                         "probability": p if a["label"] == label else rest} for n, a in enumerate(CONFIG["answers"])]}


def _decisions(prompts, labels, miss=(), weak=(), false=(), silent=()):
    """Stub decisions: Yes on the planted kind of every planted pair except `miss` (No) and `weak` (Yes under the threshold);
    clean pairs No, except `false` (Yes on their first question) and `silent` (no decision at all)."""
    out, first = {}, {}
    for p in prompts:
        pair, kind = p["item_id"], p["rule_id"]
        want = labels[pair]
        if pair in silent:
            continue
        if want == "clean":
            first.setdefault(pair, p["prompt_id"])
            yes = pair in false and first[pair] == p["prompt_id"]
            out[p["prompt_id"]] = _decision("yes" if yes else "no", 0.9995)
        elif kind == want:
            out[p["prompt_id"]] = _decision("no" if pair in miss else "yes", 0.99 if pair in weak else 0.9995)
        else:
            out[p["prompt_id"]] = _decision("no", 0.9995)
    return out


def _pairs_of(labels, kind, n):
    return [i for i in sorted(labels) if labels[i] == kind][:n]


def observe_score():
    labels = pilot.load_labels()
    with tempfile.TemporaryDirectory(prefix="diff_pilot_chk_") as td:
        path, replay = _replay(td)
        miss = _pairs_of(labels, "widened_scope", 2)
        weak = _pairs_of(labels, "one_way_ban", 1)
        clean = _pairs_of(labels, "clean", 9)
        decisions = _decisions(replay["prompts"], labels, miss=miss, weak=weak, false=clean[:1], silent=clean[1:2])
        s = pilot.score(PILOT / "pairs.json", path, decisions, labels, model="stub-model")
    return {"questions": s["questions"], "detected": [s["detected"], s["planted"]],
            "per_kind": {k: v["detected"] for k, v in s["per_kind"].items()},
            "false": [s["false_flags"], s["clean"], s["clean_with_no_decision"]],
            "rates": [round(s["false_flag_rate"], 4), round(s["false_flag_rate_full_coverage"], 4)],
            "bar": [s["bar_checks"], s["bar_met"]], "model": s["model"],
            "table_widened": s["diff_check_table"]["widened_scope"]["missed"]}


SCORE = {"questions": {"flag": 19, "clear": 96, "unsettled": 1, "no_decision": 4}, "detected": [18, 21],
         "per_kind": {"dropped_condition": 7, "one_way_ban": 6, "widened_scope": 5},
         "false": [1, 9, 1], "rates": [0.1111, 0.2222],
         "bar": [{"detection": True, "per_kind": True, "false_flag": False}, False], "model": "stub-model", "table_widened": 2}


def observe_unsettled():
    """A weak Yes and a tie are outcomes of their own, never a failed call and never a flag."""
    return {"weak": pilot.outcome_of(_decision("yes", 0.99), CONFIG), "tie": pilot.outcome_of(_decision("yes", 1 / 3), CONFIG),
            "strong": pilot.outcome_of(_decision("yes", 0.9995), CONFIG), "no": pilot.outcome_of(_decision("no", 0.9995), CONFIG),
            "unclear": pilot.outcome_of(_decision("cannot tell", 0.9995), CONFIG), "none": pilot.outcome_of(None, CONFIG)}


UNSETTLED = {"weak": "unsettled", "tie": "unsettled", "strong": "flag", "no": "clear", "unclear": "unsettled", "none": "no_decision"}


def observe_model_from_record():
    rows = [{"id": "d1", "model": "record-model", "text": "I am some-other-model", "decision": _decision("no", 0.9)},
            {"id": "d2", "model": "record-model", "text": "model: yet-another", "decision": _decision("yes", 0.9)}]
    with tempfile.TemporaryDirectory(prefix="diff_pilot_chk_") as td:
        path = Path(td) / "decisions.jsonl"
        path.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
        try:
            decisions, model = pilot.read_decisions(path)
        except diff_check.DiffCheckRefused:
            decisions, model = {}, "refused"
        rows[1]["model"] = "second-model"
        path.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
        try:
            pilot.read_decisions(path)
            two = "read"
        except diff_check.DiffCheckRefused:
            two = "refused"
    return {"model": model, "n": len(decisions), "two_models": two}


MODEL = {"model": "record-model", "n": 2, "two_models": "refused"}


def observe_prompts():
    import rp_diff
    with tempfile.TemporaryDirectory(prefix="diff_pilot_chk_") as td:
        try:
            _, replay = _replay(td)
        except diff_check.DiffCheckRefused:
            return "replay refused: its question is not the check's"
        value = rp_diff.prompts_value(replay, CONFIG)
    pairs = diff_check.load_set(PILOT / "pairs.json")["pairs"]
    first = pairs[0]
    own = [q["text"] for q in diff_check.questions(diff_check.align(first["source"], first["proposed"], CONFIG)[0], [], CONFIG)]
    rows = value["prompts"]
    return {"n": len(rows), "item_first_pair_is_the_checks_own": [r["user"] for r in rows if r["item"] == first["id"]] == own,
            "hashes": all(r["user_sha256"] == diff_check._sha(r["user"]) for r in rows),
            "answers": [a["label"] for a in rows[0]["answers"]], "forward_pass_only": {r["max_new_tokens"] for r in rows} == {0},
            "no_label": not any(w in r["user"] for r in rows for w in ("planted", "clean control"))}


PROMPTS = {"n": 120, "item_first_pair_is_the_checks_own": True, "hashes": True, "answers": ["yes", "no", "cannot tell"],
           "forward_pass_only": True, "no_label": True}


def observe_judge_model():
    registry = json.loads((ROOT / "config" / "agent_registry.json").read_text(encoding="utf-8"))["agents"]
    other = dict(registry, JUDGE=dict(registry["JUDGE"], model="some/other-model"))
    try:
        diff_ask.judge_juror(registry=other)
        refused = False
    except SystemExit:
        refused = True
    try:
        model = diff_ask.judge_juror(registry=registry)["model_id"]
    except SystemExit:
        model = "refused"
    return {"model": model, "other_model_refused": refused}


JUDGE = {"model": "unsloth/phi-4-bnb-4bit", "other_model_refused": True}


def observe_pod_decision():
    """diff_ask.decision_of on a char-level stand-in tokenizer: the answer with the likeliest first token wins."""
    encode = lambda text: [ord(c) for c in text]  # noqa: E731
    answers = CONFIG["answers"]

    def favouring(char):
        def chances(ids):
            return [10.0 if i == ord(char) else 0.0 for i in range(256)]
        return chances
    out = {}
    for char in ("Y", "N", "U"):
        d = diff_ask.decision_of("A question.\n", answers, encode, favouring(char), choice_decision.decide,
                                 choice_decision.bind, choice_decision.declare)
        out[char] = [d["top"], round(d["confidence"], 3)]
    return out


POD_DECISION = {"Y": ["yes", 1.0], "N": ["no", 1.0], "U": ["cannot tell", 1.0]}


def observe_builder():
    pairs, labels = builder.build()
    kinds = {}
    for v in labels.values():
        kinds[v] = kinds.get(v, 0) + 1
    changed = sum([c["change"] for c in diff_check.align(p["source"], p["proposed"], CONFIG)] == ["changed"] for p in pairs)
    loaded = diff_check.load_set(PILOT / "pairs.json")
    return {"n": len(pairs), "kinds": kinds, "deterministic": (pairs, labels) == builder.build(),
            "changed_in_one_sentence": changed, "keys": sorted(pairs[0]), "expected_empty": all(p["expected"] == [] for p in loaded["pairs"]),
            "label_in_text": any(w in p["source"] + p["proposed"] for p in pairs for w in ("dropped_condition", "one_way_ban", "widened_scope", "clean"))}


BUILDER = {"n": 30, "kinds": {"dropped_condition": 7, "one_way_ban": 7, "widened_scope": 7, "clean": 9}, "deterministic": True,
           "changed_in_one_sentence": 30, "keys": ["expected", "id", "proposed", "source"], "expected_empty": True, "label_in_text": False}


def observe_head():
    return [builder.build()[1]["lc%02d" % i] for i in range(1, 8)]


def observe_committed():
    with contextlib.redirect_stdout(io.StringIO()):
        return builder.main(["--check"])


def observe_prereg_hashes():
    text = (ROOT / "docs" / "loop" / "stages" / "drafts" / "B_LEGALCHANGE_PREREG_20261213.md").read_text(encoding="utf-8")
    return {"pairs": pilot.file_sha(PILOT / "pairs.json") in text, "labels": pilot.file_sha(PILOT / "planted_labels.json") in text,
            "bar": pilot.file_sha(PILOT / "bar.json") in text, "easy_limit": "pairs are easy" in text}


def observe_package_list():
    """The file list of the packed pod package (the committed code files and the inputs, as rp_work.pack lists them): the pilot's
    pairs file and planted labels are never in it, by name."""
    import rp_diff
    import rp_tier0
    import rp_work
    with tempfile.TemporaryDirectory(prefix="diff_pilot_pack_") as td:
        names = (*rp_tier0.KEPT, "prompts.json")
        for n in names:
            (Path(td) / n).write_bytes(b"{}")
        listing, _package = rp_work.pack("HEAD", rp_diff.CODE + rp_tier0.CODE, {n: str(Path(td) / n) for n in names})
    return sorted(n for n in json.loads(listing)["files"] if Path(n).name in ("pairs.json", "planted_labels.json"))


class PilotChecks(unittest.TestCase):
    evidence = []

    def prove(self, name, observe, expected, neutralise):
        PilotChecks.evidence.append(prove_effect(
            name=name, validate=lambda: True, observe=observe,
            check=lambda: ("PASS" if observe() == expected else "FAIL", name), neutralise=neutralise))

    def test_score_counts(self):
        self.prove("score_counts_flags_and_no_decision", observe_score, SCORE, lambda: patch.object(pilot, "outcome_of", lambda d, c: pilot.CLEAR))

    def test_unsettled_is_an_outcome(self):
        self.prove("unsettled_is_an_outcome_not_a_failure", observe_unsettled, UNSETTLED,
                   lambda: patch.object(choice_decision, "settle", lambda d, t: dict(d, settled=True, decided="yes")))

    def test_model_from_record(self):
        self.prove("model_from_the_record_row", observe_model_from_record, MODEL, lambda: patch.object(pilot, "_model_of", lambda row: row.get("text")))

    def test_prompts_are_the_checks_own(self):
        self.prove("pod_prompts_are_diff_checks_own", observe_prompts, PROMPTS,
                   lambda: patch.object(diff_check, "render", lambda config, statement, block: "x"))

    def test_judge_model_is_the_one_loaded(self):
        self.prove("pod_loads_the_judge_model_or_refuses", observe_judge_model, JUDGE,
                   lambda: patch.object(diff_ask, "jurors", lambda root=None: [{"model_id": "some/other-model", "revision": "r"}]))

    def test_pod_decision(self):
        self.prove("pod_decision_from_first_token", observe_pod_decision, POD_DECISION,
                   lambda: patch.object(choice_decision, "probabilities", lambda logits, tokens: ([1 / len(tokens)] * len(tokens), 0.5)))

    def test_builder(self):
        self.prove("builder_counts_text", observe_builder, BUILDER,
                   lambda: patch.object(builder, "sentence", lambda t, a, b: "dropped_condition " + t.format(A=a, B=b)))

    def test_builder_pairs_changed(self):
        self.prove("builder_pairs_changed_sentences", observe_builder, BUILDER, lambda: patch.object(diff_check, "align", lambda s, p, c: []))

    def test_builder_seed(self):
        self.prove("builder_order_from_seed", observe_head, observe_head(), lambda: patch.object(builder, "shuffle_order", lambda items, rng: list(items)))

    def test_committed_equals_build(self):
        with tempfile.TemporaryDirectory(prefix="diff_pilot_chk_") as td:
            self.prove("committed_files_equal_build", observe_committed, 0, lambda: patch.object(builder, "HERE", Path(td)))

    def test_package_leaves_out_pairs_and_labels(self):
        import rp_diff
        self.prove("package_list_leaves_out_pairs_and_planted_labels", observe_package_list, [],
                   lambda: patch.object(rp_diff, "CODE", rp_diff.CODE + ("benchmark/dev_cases/legal_change_pilot",)))

    def test_prereg_records_the_hashes(self):
        self.prove("prereg_records_the_hashes", observe_prereg_hashes, {"pairs": True, "labels": True, "bar": True, "easy_limit": True},
                   lambda: patch.object(pilot, "file_sha", lambda path: "0" * 64))


def check():
    PilotChecks.evidence = []
    result = unittest.TestResult()
    unittest.defaultTestLoader.loadTestsFromTestCase(PilotChecks).run(result)
    if not result.wasSuccessful():
        problems = [str(c).split(" ")[0] + ": " + str(e).strip().splitlines()[-1][:160] for c, e in result.failures + result.errors]
        return "FAIL", "; ".join(problems[:6])
    return "PASS", ("%d proofs, each neutralise, fail, restore, pass, no model and every decision pre-authored: the 30-pair builder is "
                    "seeded and its pairs are single changed sentences, the scorer counts flags, clears, unsettled answers and "
                    "questions with no decision apart (rule 20), reads the model from the record, the pod prompts are diff_check's "
                    "own questions asked of the JUDGE agent's pinned model, the packed package's file list leaves out the pairs and the planted labels, and the prereg records the file hashes" % len(PilotChecks.evidence))


def main():
    status, detail = check()
    for proof in PilotChecks.evidence:
        print(proof["name"], proof["status"])
    print(status, detail)
    return 0 if status == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
