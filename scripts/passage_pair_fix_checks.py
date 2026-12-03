"""Gate checks 840 to 843: the ContraDoc fix set of D-1277, each proof neutralise, fail, restore, pass
(scripts/effect_proof.py). No model, no provider, no key: invented decisions, a stand-in judge and
fixture texts in temporary folders. Nothing here is a figure on any set.

840 (fix 1) config/semantic_thresholds.json declares passage_pair 0.95 with its note (D-887, D-918,
    D-910, D-1277, measured before fixes 2 and 3). On the real phase 5.5 with the shipped config and
    the shipped threshold, a pair both orders call contradicts above it becomes a record JUDGE posts
    under payload.doc_id equal to the document, which records.is_typed_record reads and
    mapping.classify turns into FLAG for the fixture rule's operator id; a pair below it stays
    unsettled and keeps nothing.
841 (fix 2) a stop with no white space after it ends a sentence before an uppercase letter when the
    word joined to it is lowercase and at least the declared number of letters long
    (config/passage_pairs.json sentence_end); initials, decimals, short words, capitalised tokens and
    dotted ids stay whole; any script with case; sentence_split.ends alone is unchanged.
842 (fix 3) with the declared coverage every passage gets its best neighbour and its adjacent passage
    before the global ranking fills the rest, the limit grows with the passage count under the declared
    cap, no passage is left in no pair while the cap allows, and the counts stand on the row; with no
    coverage the pairs are the global ranking exactly, with numpy and without.
843 (fix 6) VERIFIER's own figure relations in a free reply are held to judged_item_refusal's figure
    branch before they keep record_verdict: one with no figure loses it (no typed record), counted on
    the result and the bus post; one with figures, VERIFIER's other items and another agent's items
    are unchanged.
"""
import contextlib
import json
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
for path in (str(ROOT / "scripts"), str(ROOT / "benchmark" / "adapters"), str(ROOT / "benchmark" / "baselines")):
    if path not in sys.path:
        sys.path.insert(0, path)

import agent_wrapper  # noqa: E402
import choice_decision as cd  # noqa: E402
import paired_review  # noqa: E402
import passage_pairs  # noqa: E402
import sentence_split  # noqa: E402
from common import mapping, records  # noqa: E402
from effect_proof import prove_effect  # noqa: E402

DOC_ID = "batch_sheet"                  # honest_output_checks.mocked_run's document
CDOC_ID = "CONV-CDOC-01"                # the fixture rule's operator id (its category, upper-cased)
SPEC = mapping.Spec("fixture", {mapping.FLAG: "flagged", mapping.CLEAR: "clear", mapping.UNDECIDED: None}, {})
NOTE_NAMES = ("D-887", "D-918", "D-910", "D-1277")


def _proofs(proofs):
    """Run every (name, observe, expected, neutralise) proof; (status, count)."""
    done = []
    for name, observe, expected, neutralise in proofs:
        done.append(prove_effect(name=name, validate=lambda: passage_pairs.CONFIG_PATH.is_file(), observe=observe,
                                 check=lambda o=observe, e=expected: ("PASS" if o() == e() else "FAIL", name),
                                 neutralise=neutralise))
    return "PASS", len(done)


@contextlib.contextmanager
def _thresholds_without(family):
    """config/semantic_thresholds.json as shipped with `family` taken out, in a temporary file that
    choice_decision.threshold reads at call time."""
    data = json.loads(cd.THRESHOLDS_PATH.read_text(encoding="utf-8"))
    data[cd.THRESHOLDS_SECTION].pop(family, None)
    with tempfile.TemporaryDirectory(prefix="shimmer_thresholds_") as td:
        path = Path(td) / "semantic_thresholds.json"
        path.write_text(json.dumps(data), encoding="utf-8")
        with patch.object(cd, "THRESHOLDS_PATH", path):
            yield path


# ---------- 840: the passage_pair threshold -----------------------------------------------------------

def observe_declared():
    section = json.loads(cd.THRESHOLDS_PATH.read_text(encoding="utf-8"))[cd.THRESHOLDS_SECTION]
    note = section.get("_passage_pair_note") or {}
    said = json.dumps(note)
    return {"value": cd.threshold("passage_pair"), "family": passage_pairs.load_config()["decision"]["threshold_family"],
            "note_keys": sorted(note), "names": [n for n in NOTE_NAMES if n in said],
            "before_fixes": "(2) and (3)" in str(note.get("measured_on") or "")}


def expected_declared():
    return {"value": 0.95, "family": "passage_pair",
            "note_keys": ["development_figures", "development_set", "error_rate_on_development", "label", "measured_on",
                          "rule", "source_decision"],
            "names": list(NOTE_NAMES), "before_fixes": True}


def _decision(top, confidence, threshold):
    """A settled-or-not decision over the declared answers, as call_choice hands it back."""
    labels = [a["label"] for a in passage_pairs.load_config()["decision"]["answers"]]
    rows = [{"label": top, "surface": "x", "token_id": 1, "probability": confidence}] + [
        {"label": label, "surface": "x", "token_id": 2 + i, "probability": (1 - confidence) / 2}
        for i, label in enumerate(l for l in labels if l != top)]
    return cd.settle({"schema": cd.SCHEMA, "answers": rows, "declared_mass": .99}, threshold)


def _cdoc_run(confidence):
    """The real phase 5.5 and 6 on the mocked run (honest_output_checks.mocked_run) with a fixture
    [compare: passages] rule whose operator id is CDOC_ID, the shipped passage pair config and the
    shipped threshold: the stand-in judge says contradicts at `confidence` on the pair holding both
    fixture passages and does not at 0.99 on any other. Its records read from the bus as the B3
    reader reads them, and the item's class."""
    import honest_output_checks as hoc
    import pair_judge_checks as pjc
    seen = []

    def call_choice(self, prompt, answers, threshold):
        seen.append(threshold)
        both = pjc.QUAY_A in prompt and pjc.QUAY_B in prompt
        decision = _decision("contradicts" if both else "does not", confidence if both else .99, threshold)
        return agent_wrapper.CallResult(self.backend, "fixture-judge", "", parsed=decision)
    rule = dict(pjc.COMPARE_RULE, category=CDOC_ID.lower())
    text = "\n".join((hoc.DOC_TEXT, "## Entry Quay", "", pjc.QUAY_A, "", pjc.QUAY_B, ""))
    with tempfile.TemporaryDirectory() as td, patch.object(agent_wrapper.AgentWrapper, "call_choice", call_choice), \
            patch.object(passage_pairs, "embed", lambda items: None):
        run = hoc.mocked_run(Path(td), style_guardian=False, text=text, rules=hoc.RULES + [rule])
        folder = Path(run["run_dir"])
        rows = json.loads(next(folder.rglob("pairing_map.json")).read_text(encoding="utf-8"))[DOC_ID]["passage_pairs"]
        posts = []
        for line in (folder / "logs" / "agent_bus.jsonl").read_text(encoding="utf-8").splitlines():
            body = (json.loads(line) if line.strip() else {}).get("body") or {}
            payload = body.get("payload") if isinstance(body.get("payload"), dict) else {}
            if any(isinstance(i, dict) and i.get("relation") == "contradiction" for i in payload.get("items") or []):
                posts.append([payload.get("agent"), payload.get("doc_id")])
        read = records.read_bus(folder, DOC_ID)
    pairs = [r for r in read["records"] if r.get("relation") == "contradiction"]
    item = mapping.classify(SPEC, CDOC_ID, {"records": read["records"], "failure": False, "pairing_refusals": [],
                                            "judging_calls": [], "rule_map": {}, "rule_map_status": mapping.RULE_MAP_MISSING})
    return {"thresholds": sorted(set(seen), key=str), "kept": [r["kept"] for r in rows],
            "unsettled": [r.get("unsettled") for r in rows], "no_threshold": [r.get("no_threshold") for r in rows],
            "posted_by": posts, "typed": [records.is_typed_record(r) for r in pairs],
            "records": [[r.get("source_rule_id"), r.get("written_by"), r.get("envelope_agent"), r.get("record_verdict")]
                        for r in pairs],
            # D-1277 review N5: the two fixture passages are the record's quotes, and Python's mark is on it
            "quotes": [[r.get("quote") == pjc.QUAY_A, r.get("quote_b") == pjc.QUAY_B] for r in pairs],
            "text_screened": [r.get("text_screened") for r in pairs],
            "class": item["class"], "basis": item["basis"]}


def observe_pair_kept():
    return {"above": _cdoc_run(.99), "below": _cdoc_run(.90)}


def expected_pair_kept():
    return {"above": {"thresholds": [0.95], "kept": [1], "unsettled": [0], "no_threshold": [None],
                      "posted_by": [["JUDGE", DOC_ID]], "typed": [True],
                      "records": [[CDOC_ID, "model", "JUDGE", "irregular"]], "quotes": [[True, True]], "text_screened": [True],
                      "class": mapping.FLAG, "basis": "irregular"},
            "below": {"thresholds": [0.95], "kept": [0], "unsettled": [2], "no_threshold": [None],
                      "posted_by": [], "typed": [], "records": [], "quotes": [], "text_screened": [],
                      "class": mapping.CLEAR, "basis": "silent"}}


def run_840():
    return _proofs([
        ("passage_pair declared with its note", observe_declared, expected_declared,
         lambda: _thresholds_without("passage_pair")),
        ("a pair above the threshold is a typed FLAG posted by JUDGE", observe_pair_kept, expected_pair_kept,
         lambda: _thresholds_without("passage_pair")),
        ("the kept pair is typed only once screened", observe_pair_kept, expected_pair_kept,
         lambda: patch.object(paired_review, "mark_screened", lambda item: item)),
    ])


# ---------- 841: a sentence end with no white space after the stop -----------------------------------

SENTENCES = {
    "joined": "The first clause ends right here.The second clause starts after it.",
    "greek": "Αυτή είναι η πρώτη πρόταση εδώ.Αυτή είναι η δεύτερη πρόταση μας.",
    "cyrillic": "Это первое предложение стоит здесь.Второе предложение идёт следом.",
    "question": "Did the first clause end right here?Then the second clause follows it.",
    "lowercase_after": "The first clause ends right here.the second clause starts after it.",
    "initials": "The author J.R.Tolkien wrote this rather long book.",
    "decimal": "The measured rate rose to 3.5 percent this year.",
    "short_word": "Read the note e.g.The text below still matters.",
    "two_letters": "Nothing ends where it is.Then the clause goes on.",
    "capitalised": "The agency named NASA.The rest stays one sentence here.",
    "dotted_id": "The long setting named config.Value.mode stays whole in this line.",
    "all_capitals": "Open the attached quarterly report.PDF before the meeting starts.",
    "call": "The helper then runs obj.Method(arg) once for every row here.",
    "wide": "今日は晴れでした。明日は雨が降るでしょう。",
}


def observe_split():
    out = {}
    for name, text in SENTENCES.items():
        found = [p["text"] for p in passage_pairs.passages(text)]
        out[name] = [len(found), "".join(found).replace(" ", "") == text.replace(" ", "")]
    out["ends alone"] = sentence_split.ends(SENTENCES["joined"])
    out["declared"] = passage_pairs.no_space_min_letters()
    return out


def expected_split():
    two, one = [2, True], [1, True]
    return {"joined": two, "greek": two, "cyrillic": two, "question": two, "lowercase_after": one, "initials": one, "decimal": one,
            "short_word": one, "two_letters": one, "capitalised": one, "dotted_id": one, "all_capitals": one, "call": one,
            "wide": two,
            "ends alone": [], "declared": 3}


def observe_declaration():
    """The same text under a config handed in with the key absent (old ends only; D-1277 review N2:
    the config passed is the one read) and with a value that is no whole number."""
    shipped = passage_pairs.load_config()
    absent = {k: v for k, v in shipped.items() if k != "sentence_end"}
    without = len(passage_pairs.passages(SENTENCES["joined"], absent))
    refused = []
    for bad in (0, 2.5, "3", True):
        try:
            passage_pairs.no_space_min_letters(dict(shipped, sentence_end={"no_space_min_letters": bad}))
            refused.append(False)
        except ValueError:
            refused.append(True)
    return {"absent": without, "shipped": len(passage_pairs.passages(SENTENCES["joined"])), "refused": refused}


def expected_declaration():
    return {"absent": 1, "shipped": 2, "refused": [True, True, True, True]}


def run_841():
    return _proofs([
        ("a joined stop ends a sentence", observe_split, expected_split,
         lambda: patch.object(sentence_split, "no_space_ends", lambda line, letters: [])),
        ("initials and short words stay whole", observe_split, expected_split,
         lambda: patch.object(sentence_split, "_word_before", lambda line, at, letters: True)),
        ("a dotted id, a call and capitals stay whole", observe_split, expected_split,
         lambda: patch.object(sentence_split, "_word_after", lambda line, at: True)),
        ("the stops are the named terminators", observe_split, expected_split,
         lambda: patch.object(sentence_split, "terminators", lambda: frozenset())),
        ("the length is the declared one", observe_declaration, expected_declaration,
         lambda: patch.object(passage_pairs, "no_space_min_letters", lambda config=None: None)),
    ])


# ---------- 842: every passage in a pair while the cap allows ------------------------------------------

CLUSTER = [
    "The northern harbour quay lease runs for twenty years from signing.",
    "The northern harbour quay lease runs for ten years from signing.",
    "The northern harbour quay lease was signed by the port authority.",
    "The northern harbour quay lease names the port authority as tenant.",
]
LONE = [
    "Fishing boats unload their catch before dawn on weekdays.",
    "Their catch is sold at the covered market each morning.",
    "The covered market closes early on public holidays.",
    "Public holidays are listed in the annual calendar notice.",
    "The calendar notice is posted at the harbour office door.",
    "Weekdays bring more visitors than the quiet weekends do.",
]


def _items(texts):
    return [{"index": i, "text": t, "unit_id": "u01"} for i, t in enumerate(texts)]


def _covered_config(limit=3, cap=10):
    config = dict(passage_pairs.load_config(), limit=limit)
    config["coverage"] = dict(config["coverage"], limit_cap=cap)
    return config


def _vectors(items):
    """Fixed unit vectors from each passage's words, so the embedding branch runs with no model."""
    import pairing_map
    out = []
    for item in items:
        v = [0.0] * 24
        for w in pairing_map.words(item["text"], join_hyphens=False):
            v[sum(map(ord, w)) % 24] += 1.0
        size = sum(x * x for x in v) ** 0.5 or 1.0
        out.append([x / size for x in v])
    return out


def observe_coverage():
    items = _items(CLUSTER + LONE)
    units = [{"unit_id": "u01", "index": 0, "text": "\n".join(CLUSTER + LONE)}]
    config = _covered_config()
    prepared = passage_pairs.prepare(units, config, embed_with=lambda found: None)
    _, row = passage_pairs.review(prepared, {"id": "CONV-X"}, None, lambda prompt: None, dict(config, form=passage_pairs.REPLY_FORM))
    pairs, counts = passage_pairs.propose_covered(items, passage_pairs.limit_for(config, len(items)), None,
                                                  passage_pairs.coverage_of(config))
    plain = passage_pairs.propose(items, passage_pairs.limit_for(config, len(items)))
    in_plain = {i for p in plain for i in (p["a"], p["b"])}
    numpy_on = passage_pairs.propose_covered(items, 6, _vectors(items), passage_pairs.coverage_of(config))
    with patch.object(passage_pairs, "_numpy", lambda: None):
        numpy_off = passage_pairs.propose_covered(items, 6, _vectors(items), passage_pairs.coverage_of(config))
    return {"limit": passage_pairs.limit_for(config, len(items)), "counts": counts,
            "row": row.get("coverage"), "prepared": prepared.get("coverage"),
            "in_no_pair_plain": len(items) - len(in_plain),
            "best_first": [p["score"] for p in pairs] == sorted((p["score"] for p in pairs), reverse=True),
            "numpy": json.dumps(numpy_on) == json.dumps(numpy_off), "numpy_in_no_pair": (numpy_on[1] or {}).get("passages_in_no_pair")}


def expected_coverage():
    counts = {"passages": 10, "limit": 10, "pairs": 10, "neighbour_pairs": 7, "adjacent_pairs": 1, "ranked_pairs": 2,
              "passages_in_no_pair": 0}
    return {"limit": 10, "counts": counts, "row": counts, "prepared": counts, "in_no_pair_plain": 1, "best_first": True,
            "numpy": True, "numpy_in_no_pair": 0}


def observe_limits():
    shipped = passage_pairs.load_config()
    cover = passage_pairs.coverage_of(shipped)
    return {"shipped": [shipped["limit"], cover], "by_passages": [passage_pairs.limit_for(shipped, n) for n in (5, 20, 30, 45, 60, 61, 400)]}


def expected_limits():
    return {"shipped": [40, {"neighbours": 1, "adjacent": True, "pairs_per_passage": 2, "limit_cap": 60}],
            "by_passages": [40, 40, 60, 60, 60, 60, 60]}


def observe_plain():
    """With no coverage the pairs are the global top `limit` by the score, as before D-1277."""
    items = _items(CLUSTER + LONE)
    tokens = [passage_pairs._tokens(p["text"]) for p in items]
    weights = passage_pairs._weights(tokens)
    scores = sorted((-passage_pairs.similarity(tokens[i], tokens[j], weights), i, j)
                    for i in range(len(items)) for j in range(i + 1, len(items)))
    wanted = [(i, j) for s, i, j in scores if s < 0][:5]
    got = [(p["a"], p["b"]) for p in passage_pairs.propose(items, 5)]
    return {"same": got == wanted, "counts": passage_pairs.propose_covered(items, 5)[1], "pairs": len(got)}


def run_842():
    return _proofs([
        ("every passage in a pair", observe_coverage, expected_coverage,
         lambda: patch.object(passage_pairs, "coverage_of", lambda config: None)),
        ("neighbours and adjacent passages before the ranking", observe_coverage, expected_coverage,
         lambda: patch.object(passage_pairs, "coverage_of", lambda config: {
             "neighbours": 0, "adjacent": False, "pairs_per_passage": 2, "limit_cap": 10})),
        ("the limit grows under the cap", observe_limits, expected_limits,
         lambda: patch.object(passage_pairs, "limit_for", lambda config, passages: config["limit"])),
        ("no coverage is the ranking alone", observe_plain, lambda: {"same": True, "counts": None, "pairs": 5},
         lambda: patch.object(passage_pairs, "propose_covered",
                              lambda items, limit, vectors=None, coverage=None, real=passage_pairs.propose_covered:
                              real(items, limit, vectors, {"neighbours": 1, "adjacent": True, "pairs_per_passage": 2,
                                                           "limit_cap": limit}))),
    ])


# ---------- 843: VERIFIER's own figure relations held to the figure check --------------------------------

def _figure_item(agent, a, b):
    return {"ref": "REF-0001", "paragraph": 1, "finding": "DIVERGENCE", "severity": "high", "reasoning": "stand-in", "kind": "finding",
            "relation": "sum_mismatch", "record_verdict": "irregular", "rule_id": "CONV-001", "unit_id": "u01",
            "value_a": a, "value_b": b, "confidence": "CONFIDENT", "explanation": agent + " says the sum is off."}


def observe_verifier():
    import reply_records_checks as rrc
    agents = {"VERIFIER": "claude_api", "FACT_CHECKER": "claude_api"}
    replies = [json.dumps({"agent": "VERIFIER", "doc_id": "doc-1", "items": [
                   _figure_item("VERIFIER", "n/a", "none"), _figure_item("VERIFIER", 4, 5),
                   {"ref": "REF-0002", "kind": "observation", "paragraph": 2, "finding": "MATCH", "severity": "low",
                    "reasoning": "stand-in", "confidence": "CONFIDENT", "explanation": "the draft matches"}]}),
               json.dumps({"agent": "FACT_CHECKER", "doc_id": "doc-1", "items": [_figure_item("FACT_CHECKER", "n/a", "none")]})]
    with tempfile.TemporaryDirectory(prefix="shimmer_figcheck_") as td, \
            patch.object(rrc.Fixture, "BACKENDS", agents), rrc.backends(claude=replies):
        fx = rrc.Fixture(td)
        results = {name: fx.wrapper(name).run_task(work_payload={"task": "verify_draft_against_source", "document_id": "doc-1"},
                                                   phase="5", doc_id="doc-1") for name in agents}
        posts = {}
        for line in Path(fx.ctx.bus_path()).read_text(encoding="utf-8").splitlines():
            body = (json.loads(line) if line.strip() else {}).get("body") or {}
            if body.get("event") == "AGENT_OUTPUT":
                payload = body.get("payload") or {}
                posts[payload.get("agent")] = {"count": body.get("figure_check_refused"), "items": [
                    [i.get("value_a"), records.is_typed_record(i), i.get(paired_review.FIGURE_CHECK_REFUSED_FIELD)]
                    for i in payload.get("items") or []]}
    return {"posts": posts, "results": {n: [r.get("ok"), r.get("figure_check_refused"),
                                            ["record_verdict" in i for i in (r.get("parsed") or {}).get("items") or []]]
                                        for n, r in results.items()}}


def expected_verifier():
    refused = paired_review.NO_FIGURES_FIGURE_RELATION
    return {"posts": {"VERIFIER": {"count": 1, "items": [["n/a", False, refused], [4, True, None], [None, False, None]]},
                      "FACT_CHECKER": {"count": None, "items": [["n/a", True, None]]}},
            "results": {"VERIFIER": [True, 1, [False, True, False]], "FACT_CHECKER": [True, None, [True]]}}


def run_843():
    return _proofs([
        ("VERIFIER's figure relation with no figure loses record_verdict", observe_verifier, expected_verifier,
         lambda: patch.object(paired_review, "UNPROMPTED_FIGURE_AGENTS", ())),
        ("the figure branch is judged_item_refusal's", observe_verifier, expected_verifier,
         lambda: patch.object(paired_review, "_is_figure", paired_review._carries_value)),
        ("the screen runs in run_task", observe_verifier, expected_verifier,
         lambda: patch.object(paired_review, "screen_unprompted_figure_relations", lambda agent, parsed: (parsed, 0))),
    ])


# ---------- 844: the split is stamped, counted, and a re-reader refuses another split ---------------------

JOINED_DOC = ("The first clause of this record ends right here.The second clause of this record starts after it. "
              "A third sentence follows the other two calmly.")
PLAIN_DOC = "The first clause of this record ends right here. The second clause of this record starts after it."


def observe_stamp():
    """The pair step's prepared record and row carry the split and its no-space cut count; a config
    with no sentence_end (the old split) carries neither."""
    config = passage_pairs.load_config()
    units = [{"unit_id": "u01", "index": 0, "text": JOINED_DOC}]
    prepared = passage_pairs.prepare(units, config, embed_with=lambda found: None)
    _, row = passage_pairs.review(prepared, {"id": "CONV-X"}, None, lambda prompt: None, dict(config, form=passage_pairs.REPLY_FORM))
    old = {k: v for k, v in config.items() if k != "sentence_end"}
    plain = passage_pairs.prepare(units, old, embed_with=lambda found: None)
    return {"prepared": prepared.get("split"), "row": row.get("split"), "passages": len(prepared["items"]),
            "old_split": [plain.get("split"), len(plain["items"])], "stamp": passage_pairs.split_stamp()}


def expected_stamp():
    stamp = {"rule": passage_pairs.SPLIT_NO_SPACE, "no_space_min_letters": 3}
    return {"prepared": dict(stamp, no_space_cuts=1), "row": dict(stamp, no_space_cuts=1), "passages": 3,
            "old_split": [None, 2], "stamp": stamp}


def _caught(function):
    try:
        return function()
    except ValueError as exc:
        return "refused" if "its passages were split as" in str(exc) else "ValueError: " + str(exc)[:80]


def observe_refusal():
    """record_passages and two re-splitting readers (choice_read.placed, fresh_test.placed, with a
    stand-in scorer) on a record of the old split (no stamp), of the current split, of an unknown
    rule, and an old-split record whose text both splits cut alike."""
    import types
    import choice_read
    import doc_judge
    import fresh_test
    current = passage_pairs.split_stamp()
    records_of = {"old": {"text": JOINED_DOC}, "current": {"text": JOINED_DOC, "split": current},
                  "unknown_rule": {"text": PLAIN_DOC, "split": {"rule": "another", "no_space_min_letters": None}},
                  "old_same_cut": {"text": PLAIN_DOC}}
    direct = {name: _caught(lambda r=r: len(passage_pairs.record_passages(r, name))) for name, r in records_of.items()}
    stand_in = types.SimpleNamespace(marked_passages=lambda key, item, sentences, source: {
        "marked": [0], "partner": [1], "references": []})
    readers = {}
    with patch.object(doc_judge, "_score_corpus", lambda: stand_in):
        for name in ("old", "current"):
            texts = {"d1": dict(records_of[name], top_score=0.5)}
            view_rows = [{"document_id": "d1", "item_id": "i1", "pairs": [[0, 1]]}]
            scored = [{"document_id": "d1", "gold": choice_read.FLAG}]
            readers[name] = [
                _caught(lambda: choice_read.placed(view_rows, scored, {"d1": "k"}, "src", texts, texts)[0]["placed"]),
                _caught(lambda: fresh_test.placed(view_rows, scored, {"d1": "k"}, ["src"], texts, texts)[0]["placed"])]
    return {"direct": direct, "readers": readers}


def expected_refusal():
    return {"direct": {"old": "refused", "current": 3, "unknown_rule": "refused", "old_same_cut": 2},
            "readers": {"old": ["refused", "refused"], "current": [1, 1]}}


def observe_relations():
    """Coverage together with relations mode is refused before anything is read; without coverage
    relations mode prepares as before."""
    import ontology_runtime
    relations = {"mode": "relations", "graph_pairs": 2, "source": "fixture"}
    units = [{"unit_id": "u01", "index": 0, "text": PLAIN_DOC}]
    config = passage_pairs.load_config()
    with patch.object(ontology_runtime, "consumer", lambda name: relations):
        refused = _caught(lambda: passage_pairs.prepare(units, config, embed_with=lambda found: None)["raised"])
        refused = "refused" if refused == "ValueError: " + passage_pairs.COVERAGE_WITH_RELATIONS[:80] else refused
    return {"with_coverage": refused, "shipped_switch": ontology_runtime.consumer(passage_pairs.ONTOLOGY_CONSUMER)}


def expected_relations():
    return {"with_coverage": "refused", "shipped_switch": None}


def run_844():
    return _proofs([
        ("the split is stamped and its no-space cuts counted", observe_stamp, expected_stamp,
         lambda: patch.object(sentence_split, "no_space_ends", lambda line, letters: [])),
        ("a record of another split is refused by its re-readers", observe_refusal, expected_refusal,
         lambda: patch.object(passage_pairs, "split_stamp", lambda config=None: dict(passage_pairs.OLD_SPLIT))),
        ("a record whose text both splits cut alike is read", observe_refusal, expected_refusal,
         lambda: patch.object(passage_pairs, "_passages_read",
                              lambda text, letters, real=passage_pairs._passages_read: real(text, letters) if letters else ([], [], 0))),
        ("coverage with relations mode is refused", observe_relations, expected_relations,
         lambda: patch.object(passage_pairs, "coverage_of", lambda config: None)),
    ])


CHECKS = {840: run_840, 841: run_841, 842: run_842, 843: run_843, 844: run_844}


def check(number):
    status, count = CHECKS[number]()
    return status, "%d proofs, each neutralise, fail, restore, pass (D-1277)" % count


if __name__ == "__main__":
    for number in sorted(CHECKS) if len(sys.argv) < 2 else [int(n) for n in sys.argv[1:]]:
        print(number, check(number))
