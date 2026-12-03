"""Gate proofs for the ontology switch's relations mode in the passage pair step (INFRA-058 draft,
D-1096): checks 809 to 816 of scripts/verify_session1.py. Executed on fixtures with a fixture
constitution, never the real ontology/ stores, no model: the judge is a stand-in. Each proof is
neutralised, fails, is restored and passes.

    809 off          the switch off or absent is the passage pair step byte for byte
    810 boot         the boot refusals stop pipeline.main with exit 9 before any model call
    811 graph        the document graph is structural and deterministic
    812 mix          the mixing rule: inside the limit, at most graph_pairs graph places, no duplicate
    813 unseen       the model never sees who proposed a pair
    814 stores       neither mode opens ontology/stores or ontology/versions, and nothing there changes
    815 arms         the two arms differ only in their pairs (stand-in judge)
    816 store state  an empty and a populated store give identical findings with the switch off
"""

from __future__ import annotations

import ast
import contextlib
import contextvars
import copy
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

import doc_graph  # noqa: E402
import ontology_runtime  # noqa: E402
import pairing_map  # noqa: E402
import passage_pairs  # noqa: E402
import relation_extract  # noqa: E402

PROOFS = []

TEXT = """# Fixture register

The register lists the widgets held by the store this year.

## Part 1 Counts

The store holds twelve blue widgets in the north room today.
The north room also keeps four green widgets for repair work.

### Repairs

Repairs on the green widgets finish within ten days of arrival.

## Part 2 Moves

The store holds nine blue widgets in the north room today.
Moves between rooms are written down on the same day.

## Part 3 Notes

Notes on the widgets are kept for five years after a move.

## Part 4 Staff

Refer to part 1 for the widgets the staff count each month.
Two people count the widgets at the end of every month.
"""
# The same document with its words changed and its headings and declared references kept.
TEXT_OTHER_WORDS = (TEXT.replace("widgets", "parcels").replace("blue", "red").replace("store", "depot")
                    .replace("north room", "east hall").replace("people", "clerks"))
PATTERNS = {"patterns": [{"name": "fixture-reference", "regex": r"refer to\s+(part [0-9]+)", "target_group": 1}]}
AMENDMENT = {"id": "INFRA-058", "kind": ontology_runtime.AMENDMENT_KIND, "operator_approved": True,
             "change": {"modes_allowed": ["relations"]}}
RULE = {"id": "CONV-T01", "compare": "passages", "rule": "fixture rule", "severity": "required"}
# The row keys of a passage pair review in the reply form as on the lead tip before this change.
ROW_KEYS = {"passages", "pairs", "made", "reused", "failed", "unreadable", "one_order_only", "failed_beside_flag",
            "cross_unit_kept", "refused", "ranked_by", "stopped", "raised", "not_asked",
            "split"}       # D-1277 review B1: the shipped split's stamp and no-space cut count
PREPARED_KEYS = {"units", "items", "pairs", "ranked_by", "raised", "not_split", "context", "split"}
MARK_KEYS = {"ontology", "proposals", "judged_by_proposer"}


def _write(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(value if isinstance(value, str) else json.dumps(value), encoding="utf-8")
    return path


def _switch(mode="relations", consumers=("passage_pair_step",), delta_id="INFRA-058", graph_pairs=2, **extra):
    return dict({"schema": ontology_runtime.SCHEMA, "mode": mode, "consumers": list(consumers),
                 "delta_id": delta_id, "graph_pairs": graph_pairs}, **extra)


def _config(limit=6):
    """The shipped passage pair config in the reply form, so the stand-in judge's replies make
    records; a small limit so the graph's places are reached on a small document. The per-passage
    coverage (D-1277 fix (3)) is taken out, so the limit is this fixed one and the ranker's pairs
    the global ranking these proofs were written on; coverage has its own check (842), and
    _relations reads limit_for, which without coverage is this limit."""
    config = copy.deepcopy(passage_pairs.load_config())
    config["form"] = passage_pairs.REPLY_FORM
    config["limit"] = limit
    config.pop("coverage", None)
    return config


def _vectors(items):
    """Fixed vectors from each passage's words, so the embedding branch runs with no model."""
    out = []
    for item in items:
        words = pairing_map.words(item["text"], join_hyphens=False)
        v = [0.0] * 16
        for w in words:
            v[sum(map(ord, w)) % 16] += 1.0
        size = sum(x * x for x in v) ** 0.5 or 1.0
        out.append([x / size for x in v])
    return out


def _ask(prompts):
    def ask(prompt):
        prompts.append(prompt)
        both = "twelve" in prompt and "nine" in prompt
        return json.dumps({"outcome": "contradict" if both else "compatible", "reason": "stand-in"})
    return ask


class Fixture:
    """A tempdir with the switch, the constitution and the pattern file, the module values pointed at
    them for the life of the context, and no boot record from any earlier check."""

    def __init__(self, switch=None, amendments=(AMENDMENT,), patterns=PATTERNS):
        self.tmp = tempfile.TemporaryDirectory(prefix="shimmer_docgraph_")
        root = Path(self.tmp.name)
        self.root = root
        self.switch_path = root / "ontology_runtime.json"
        if switch is not None:
            _write(self.switch_path, switch)
        self.constitution = _write(root / "constitution.json", {"amendments": list(amendments)})
        self.patterns = _write(root / "relation_patterns.json", patterns)
        self.stack = contextlib.ExitStack()

    def __enter__(self):
        self.stack.enter_context(patch.object(ontology_runtime, "CONFIG_PATH", self.switch_path))
        self.stack.enter_context(patch.object(ontology_runtime, "CONSTITUTION_PATH", self.constitution))
        self.stack.enter_context(patch.object(doc_graph, "PATTERNS_PATH", self.patterns))
        self.token = ontology_runtime._BOOTED.set(None)
        return self

    def __exit__(self, *exc):
        ontology_runtime._BOOTED.reset(self.token)
        self.stack.close()
        self.tmp.cleanup()
        return False


def _units(text=TEXT, shuffle=False):
    units = pairing_map.split_units(text)
    return list(reversed(units)) if shuffle else units


def _run(config, text=TEXT, vectors=False):
    """(prepared, records, row, prompts) of one document under the switch the fixture holds."""
    units = sorted(_units(text), key=lambda u: u.get("index", 0))
    prepared = passage_pairs.prepare(units, config, embed_with=_vectors if vectors else (lambda items: None))
    prompts = []
    records, row = passage_pairs.review(prepared, RULE, None, _ask(prompts), config, memo={})
    return prepared, records, row, prompts


def _key(pair):
    return pair["a"], pair["b"]


def _dump(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, default=str)


class DocGraphChecks(unittest.TestCase):
    def prove(self, name, observe, neutralise):
        """Pass, neutralise and fail, restore and pass."""
        observe()
        with neutralise():
            with self.assertRaises(AssertionError, msg="%s survived its neutralisation" % name):
                observe()
        observe()
        PROOFS.append(name)

    # 809 ---------------------------------------------------------------------------------------
    def test_809_off_is_byte_identical(self):
        shipped = json.loads((ROOT / "config" / "ontology_runtime.json").read_text(encoding="utf-8"))

        def outcome(switch, vectors):
            with Fixture(switch=switch):
                prepared, records, row, prompts = _run(_config(), vectors=vectors)
                return prepared, records, row, prompts

        def observe():
            record = ontology_runtime.load(ROOT / "config" / "ontology_runtime.json")
            self.assertEqual((record["mode"], record["consumers"], record["delta_id"]), ("off", [], None))
            for vectors in (False, True):
                absent = outcome(None, vectors)
                off = outcome(shipped, vectors)
                self.assertEqual(_dump(absent), _dump(off))
                prepared, records, row, prompts = off
                self.assertEqual(set(prepared), PREPARED_KEYS)
                self.assertEqual(set(row), ROW_KEYS)
                items = prepared["items"]
                ranked = passage_pairs.propose(items, _config()["limit"], _vectors(items) if vectors else None)
                self.assertEqual(_dump(prepared["pairs"]), _dump(ranked))
                expected = []
                for pair in ranked:
                    a, b = items[pair["a"]]["text"], items[pair["b"]]["text"]
                    expected += [passage_pairs.render(_config(), a, b), passage_pairs.render(_config(), b, a)]
                self.assertEqual(prompts, expected)

        def switch_ignored():
            relations = dict(_switch(), source="file")
            return patch.object(ontology_runtime, "consumer", lambda name: relations)
        self.prove("809:off_byte_identical", observe, switch_ignored)

    # 810 ---------------------------------------------------------------------------------------
    def _main(self, fixture):
        """(exit, reached, model, stderr) of pipeline.main under the fixture switch: `reached` is the
        first statement after the switch's hook, `model` any key load, cost tracker or wrapper."""
        import pipeline

        class Reached(Exception):
            pass

        class ModelCall(Exception):
            pass

        def reached(*a, **k):
            raise Reached()

        def model(*a, **k):
            raise ModelCall()

        err = io.StringIO()
        out_dir = fixture.root / "run"
        argv = ["--non-interactive", "--sensitivity-layer-inactive-override", "--no-redaction-override",
                "--output-dir", str(out_dir)]
        result = {"exit": None, "reached": False, "model": False}
        with patch.dict(os.environ), patch.object(pipeline, "_inst_finder_startup_guard", reached), \
                patch.object(pipeline, "load_api_keys", model), patch.object(pipeline, "_build_wrapper", model), \
                patch.object(pipeline.CostTracker, "open", model), contextlib.redirect_stderr(err):
            try:
                contextvars.Context().run(pipeline.main, argv)
            except SystemExit as exc:
                result["exit"] = exc.code
            except Reached:
                result["reached"] = True
            except ModelCall:
                result["model"] = True
        result["stderr"] = err.getvalue()
        result["audit"] = (out_dir / "audit" / ontology_runtime.AUDIT_NAME).exists()
        return result

    def test_810_boot_refusals_exit_9_before_any_model_call(self):
        import pipeline
        source = (ROOT / "scripts" / "pipeline.py").read_text(encoding="utf-8")
        main = next(n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef) and n.name == "main")
        text = [ast.unparse(s) for s in main.body]
        configure = next(i for i, t in enumerate(text) if t.startswith("run_options.configure("))
        later = [next(i for i, t in enumerate(text) if marker in t) for marker in
                 ("sensitivity_layer.is_active()", "CostTracker.open(", "load_api_keys()", "_build_wrapper(")
                 if any(marker in t for t in text)]
        self.assertTrue(later and configure < min(later), "main does not configure the run before any model step")
        real_constitution = json.loads((ROOT / "config" / "constitution.json").read_text(encoding="utf-8"))
        # the real constitution's amendments, less any that allows relations (none is appended yet)
        without = [a for a in real_constitution.get("amendments") or [] if a.get("kind") != ontology_runtime.AMENDMENT_KIND]
        refused = {
            "relations_without_amendment": dict(switch=_switch(), amendments=without),
            "relations_unapproved": dict(switch=_switch(), amendments=[dict(AMENDMENT, operator_approved=False)]),
            "gnn_with_amendment": dict(switch=_switch(mode="gnn"), amendments=[AMENDMENT]),
            "unknown_key": dict(switch=_switch(mode="off", version="v1")),
            "unknown_consumer": dict(switch=_switch(consumers=("passage_pair_step", "context_route"))),
            "unreadable": dict(switch="{not json"),
        }

        def observe():
            for name, kwargs in refused.items():
                with Fixture(**kwargs) as fixture:
                    got = self._main(fixture)
                self.assertEqual(got["exit"], 9, name)
                self.assertFalse(got["reached"] or got["model"], name)
                self.assertIn("[ontology-runtime] STOP", got["stderr"], name)
                self.assertFalse(got["audit"], name)
            for name, kwargs in {"absent": dict(), "off": dict(switch=_switch(mode="off", consumers=())),
                                 "relations_ratified": dict(switch=_switch())}.items():
                with Fixture(**kwargs) as fixture:
                    got = self._main(fixture)
                self.assertTrue(got["reached"] and got["exit"] is None and not got["model"], name)
                self.assertEqual(got["audit"], name == "relations_ratified", name)

        def hook_dropped():
            return patch.object(ontology_runtime, "boot", lambda ctx: None)
        self.prove("810:boot_refusals", observe, hook_dropped)
        del pipeline

    # 811 ---------------------------------------------------------------------------------------
    def test_811_graph_is_structural_and_deterministic(self):
        def build(text=TEXT, shuffle=False, patterns_path=None):
            units = _units(text, shuffle)
            items = passage_pairs.document_passages(sorted(units, key=lambda u: u["index"]))
            graph = doc_graph.build(units, items, patterns_path)
            return graph, doc_graph.ranked_unit_pairs(graph), doc_graph.propose(graph, items, 40)

        def unit_edges(graph):
            return [e for e in graph["edges"] if e["kind"] != doc_graph.CONTAINS]

        def observe():
            with Fixture() as fixture:
                graph, ranked, proposed = build()
                self.assertEqual(_dump(build()), _dump((graph, ranked, proposed)))
                self.assertEqual(_dump(build(shuffle=True)), _dump((graph, ranked, proposed)))
                self.assertTrue({e["kind"] for e in graph["edges"]} <= {"child", "sibling", "reference", "contains"})
                u = graph["units"]
                tree = {(e["kind"], e["a"], e["b"]) for e in unit_edges(graph) if e["kind"] != "reference"}
                self.assertEqual(tree, {("child", u[0], u[1]), ("child", u[1], u[2]), ("child", u[0], u[3]),
                                        ("child", u[0], u[4]), ("child", u[0], u[5]), ("sibling", u[1], u[3]),
                                        ("sibling", u[3], u[4]), ("sibling", u[4], u[5])})
                patterns, _, _ = relation_extract.load_patterns(fixture.patterns)
                declared = {(r["source"], r["target"]) for r in
                            relation_extract.extract_cross_references(_units(), patterns)}
                self.assertEqual({(e["a"], e["b"]) for e in graph["edges"] if e["kind"] == "reference"},
                                 {tuple(sorted(p, key=u.index)) for p in declared})
                self.assertEqual(declared, {(u[5], u[1])})
                empty = _write(fixture.root / "none.json", {"patterns": []})
                bare, _, _ = build(patterns_path=empty)
                self.assertEqual(unit_edges(bare), [e for e in unit_edges(graph) if e["kind"] != "reference"])
                other, _, _ = build(TEXT_OTHER_WORDS)
                self.assertEqual([(e["kind"], e["a"][:3], e["b"][:3]) for e in unit_edges(other)],
                                 [(e["kind"], e["a"][:3], e["b"][:3]) for e in unit_edges(graph)])
                order = {x: i for i, x in enumerate(u)}
                self.assertEqual(ranked, sorted(ranked, key=lambda r: (r[2], order[r[0]], order[r[1]])))
                self.assertEqual(ranked[0][2], 1)
                self.assertEqual(dict(((a, b), d) for a, b, d in ranked)[(u[2], u[5])], 2)
                self.assertEqual(doc_graph.distances(bare)[(u[2], u[5])], 3)
                self.assertEqual([p["units"] for p in proposed],
                                 [[a, b] for a, b, _ in ranked if [a, b] in [p["units"] for p in proposed]])

        real_extract = relation_extract.extract_cross_references

        def word_edges():
            def extract(units, patterns):
                out = list(real_extract(units, patterns))
                ids = [x["unit_id"] for x in units]
                if any("widgets" in (x.get("text") or "") for x in units):
                    out.append({"type": "references", "method": "pattern", "source": ids[-1], "target": ids[2],
                                "pattern": "shared word"})
                return out
            return patch.object(doc_graph.relation_extract, "extract_cross_references", extract)

        def handed_order():
            return patch.object(doc_graph, "_order", lambda units: [u for u in units])
        self.prove("811:graph_structural", observe, word_edges)
        self.prove("811:graph_deterministic", observe, handed_order)

    # 812 ---------------------------------------------------------------------------------------
    def test_812_mixing_rule(self):
        ranked = [{"a": i, "b": i + 10, "score": 1.0 - i / 100, "figures": False} for i in range(8)]
        graph = [{"a": 3, "b": 13, "score": 0.5, "figures": False, "graph_distance": 1, "units": ["x", "y"]},
                 {"a": 1, "b": 2, "score": 0.4, "figures": False, "graph_distance": 1, "units": ["x", "z"]},
                 {"a": 7, "b": 17, "score": 0.3, "figures": False, "graph_distance": 2, "units": ["y", "z"]},
                 {"a": 4, "b": 5, "score": 0.2, "figures": False, "graph_distance": 2, "units": ["x", "w"]},
                 {"a": 5, "b": 6, "score": 0.1, "figures": False, "graph_distance": 3, "units": ["w", "z"]}]

        def holds(pairs, places, ranked, graph, limit, share):
            keys = [_key(p) for p in pairs]
            self.assertLessEqual(len(pairs), limit)
            self.assertEqual(len(keys), len(set(keys)))
            from_graph = [p for p in pairs if p["proposed_by"] == "graph"]
            self.assertLessEqual(len(from_graph), share)
            self.assertEqual(len(from_graph), places)
            ranked_keys = [_key(p) for p in ranked]
            graph_keys = {_key(p) for p in graph}
            fresh = [_key(p) for p in graph if _key(p) not in set(ranked_keys)]
            head = [k for k in keys if k in set(ranked_keys)]
            self.assertEqual(head, ranked_keys[:len(head)])
            self.assertEqual([_key(p) for p in from_graph], fresh[:len(from_graph)])
            self.assertEqual(len(pairs), min(len(ranked), limit - places) + places)
            for p in pairs:
                expected = "graph" if p in from_graph else "both" if _key(p) in graph_keys else "embedding"
                self.assertEqual(p["proposed_by"], expected)

        def observe():
            for limit, share in ((6, 2), (6, 0), (8, 3), (4, 4), (40, 10)):
                pairs, places = passage_pairs.mix(ranked, graph, limit, share)
                holds(pairs, places, ranked, graph, limit, share)
            none, places = passage_pairs.mix(ranked, [], 6, 2)
            self.assertEqual(([_key(p) for p in none], places), ([_key(p) for p in ranked[:6]], 0))
            self.assertEqual({p["proposed_by"] for p in none}, {"embedding"})
            with Fixture(switch=_switch(graph_pairs=2)):
                prepared, _, row, _ = _run(_config(limit=6))
                self.assertEqual(prepared["ontology"]["graph_places"],
                                 sum(p["proposed_by"] == "graph" for p in prepared["pairs"]))
                self.assertGreater(prepared["ontology"]["graph_places"], 0)
                self.assertLessEqual(len(prepared["pairs"]), 6)
                self.assertEqual([r["proposed_by"] for r in row["proposals"]],
                                 [p["proposed_by"] for p in prepared["pairs"]])

        real_mix = passage_pairs.mix

        def over_limit():
            def mix(ranked, proposed, limit, share):
                pairs, places = real_mix(ranked, proposed, limit + share, share)
                return pairs, places
            return patch.object(passage_pairs, "mix", mix)

        def duplicates():
            def mix(ranked, proposed, limit, share):
                pairs, places = real_mix(ranked, [], limit, share)
                extra = [dict(p, proposed_by="graph") for p in proposed[:share]]
                return pairs[:max(0, limit - len(extra))] + extra, len(extra)
            return patch.object(passage_pairs, "mix", mix)
        self.prove("812:inside_the_limit", observe, over_limit)
        self.prove("812:no_duplicate", observe, duplicates)

    # 813 ---------------------------------------------------------------------------------------
    def test_813_the_model_never_sees_the_source(self):
        real_render = passage_pairs.render

        def observe():
            with Fixture(switch=_switch(graph_pairs=2)):
                prepared, _, row, prompts = _run(_config(limit=6))
            items = prepared["items"]
            self.assertTrue(any(p["proposed_by"] == "graph" for p in prepared["pairs"]))
            expected = []
            for pair in prepared["pairs"]:
                a, b = items[pair["a"]]["text"], items[pair["b"]]["text"]
                expected += [real_render(_config(), a, b), real_render(_config(), b, a)]
            self.assertEqual(prompts, expected)
            for prompt in prompts:
                for word in ("proposed_by", "graph_distance", "document graph", "embedding ranker"):
                    self.assertNotIn(word, prompt)

        def source_shown():
            with Fixture(switch=_switch(graph_pairs=2)):
                prepared = _run(_config(limit=6))[0]
            graph = {frozenset((prepared["items"][p["a"]]["text"], prepared["items"][p["b"]]["text"]))
                     for p in prepared["pairs"] if p["proposed_by"] != "embedding"}

            def render(config, first, second):
                text = real_render(config, first, second)
                return text + "\n(proposed by the document graph)" if frozenset((first, second)) in graph else text
            return patch.object(passage_pairs, "render", render)
        self.prove("813:source_unseen", observe, source_shown)

    # 814 ---------------------------------------------------------------------------------------
    def test_814_the_stores_are_untouched(self):
        import ontology_store
        watched = [Path(ontology_store.OGE_STORES_DIR).resolve(), (ROOT / "ontology" / "versions").resolve(),
                   (ROOT / "ontology" / "stores").resolve()]

        def state():
            out = []
            for base in watched:
                if base.is_dir():
                    out += sorted((str(p), p.stat().st_size, p.stat().st_mtime_ns) for p in base.rglob("*") if p.is_file())
            return out

        def observe():
            before = state()
            opened = _watch_opens(lambda: [_both_modes()])
            hits = [p for p in opened if any(_under(p, base) for base in watched)]
            self.assertEqual(hits, [])
            self.assertEqual(state(), before)

        real_build = doc_graph.build

        def reads_store():
            def build(units, items, patterns_path=None):
                try:
                    with open(Path(ontology_store.OGE_STORES_DIR) / "graph.json", encoding="utf-8") as handle:
                        handle.read()
                except OSError:
                    pass
                return real_build(units, items, patterns_path)
            return patch.object(doc_graph, "build", build)
        self.prove("814:stores_untouched", observe, reads_store)

    # 815 ---------------------------------------------------------------------------------------
    def test_815_the_arms_differ_only_in_pairs(self):
        def observe():
            config = _config(limit=6)
            frozen = _dump(config)
            with Fixture(switch=None):
                off = _run(config, vectors=True)
            with Fixture(switch=_switch(graph_pairs=2)):
                rel = _run(config, vectors=True)
            self.assertEqual(_dump(config), frozen)
            (p_off, r_off, row_off, q_off), (p_rel, r_rel, row_rel, q_rel) = off, rel
            self.assertEqual(_dump(p_off["items"]), _dump(p_rel["items"]))
            self.assertEqual(set(row_rel) - set(row_off), MARK_KEYS)
            self.assertEqual(set(p_rel) - set(p_off), {"ontology"})
            off_keys = {_key(p) for p in p_off["pairs"]}
            rel_keys = {_key(p) for p in p_rel["pairs"]}
            self.assertNotEqual(off_keys, rel_keys)
            items = p_off["items"]

            def by_pair(records):
                return {tuple(int(x) for x in r["item_id"].rsplit("-", 2)[1:]): r for r in records}
            o, r = by_pair(r_off), by_pair(r_rel)
            self.assertTrue(set(o) <= off_keys and set(r) <= rel_keys)
            for key in off_keys & rel_keys:
                self.assertEqual(_dump(o.get(key)), _dump(r.get(key)))
                a, b = items[key[0]]["text"], items[key[1]]["text"]
                self.assertIn(passage_pairs.render(config, a, b), q_off)
                self.assertIn(passage_pairs.render(config, a, b), q_rel)
            self.assertTrue(r, "the stand-in judge kept no record in the relations arm")

        real_record = passage_pairs.record

        def marked_findings():
            def record(first, second, rule_id, source_rule_id, reason):
                item = real_record(first, second, rule_id, source_rule_id, reason)
                if ontology_runtime.consumer("passage_pair_step"):
                    item["proposed_by"] = "graph"
                return item
            return patch.object(passage_pairs, "record", record)
        self.prove("815:arms_differ_only_in_pairs", observe, marked_findings)

    # 816 ---------------------------------------------------------------------------------------
    def test_816_empty_and_populated_stores_give_identical_findings_off(self):
        import ontology_store

        def with_store(populated, switch):
            with tempfile.TemporaryDirectory(prefix="shimmer_docgraph_store_") as tmp:
                stores = Path(tmp) / "stores"
                stores.mkdir()
                if populated:
                    _write(stores / "provisions.jsonl", json.dumps({"record_id": "r1", "scope": "default",
                                                                     "text": "The store holds twelve blue widgets."}) + "\n")
                    _write(stores / "graph.json", {"nodes": [{"id": "u01-part-1-counts"}], "edges": []})
                with patch.object(ontology_store, "OGE_STORES_DIR", stores), Fixture(switch=switch):
                    prepared, records, row, prompts = _run(_config(limit=6))
                return _dump((prepared["pairs"], records, row, prompts))

        def observe():
            for switch in (None, _switch(mode="off", consumers=()), _switch(graph_pairs=2)):
                self.assertEqual(with_store(False, switch), with_store(True, switch))
            self.assertIn("twelve", with_store(True, None))

        real_prepare = passage_pairs.prepare

        def store_read():
            def prepare(units, config, embed_with=None):
                prepared = real_prepare(units, config, embed_with)
                if any(Path(ontology_store.OGE_STORES_DIR).glob("*")):
                    prepared["pairs"] = prepared["pairs"][1:]
                return prepared
            return patch.object(passage_pairs, "prepare", prepare)
        self.prove("816:store_state_unread", observe, store_read)


def _both_modes():
    for switch in (None, _switch(graph_pairs=2)):
        for vectors in (False, True):
            with Fixture(switch=switch):
                _run(_config(limit=6), vectors=vectors)


def _under(path, base):
    try:
        Path(path).resolve().relative_to(base)
        return True
    except (ValueError, OSError):
        return False


_OPEN_LOG = {"on": False, "paths": []}


def _hook(event, args):
    if _OPEN_LOG["on"] and event == "open" and args and isinstance(args[0], (str, bytes, os.PathLike)):
        _OPEN_LOG["paths"].append(os.fsdecode(args[0]))


_HOOKED = []


def _watch_opens(function):
    """Every path opened while `function` runs (an audit hook, added once per process)."""
    if not _HOOKED:
        sys.addaudithook(_hook)
        _HOOKED.append(True)
    _OPEN_LOG.update(on=True, paths=[])
    try:
        function()
    finally:
        _OPEN_LOG["on"] = False
    return list(_OPEN_LOG["paths"])


TESTS = {
    809: ["test_809_off_is_byte_identical"],
    810: ["test_810_boot_refusals_exit_9_before_any_model_call"],
    811: ["test_811_graph_is_structural_and_deterministic"],
    812: ["test_812_mixing_rule"],
    813: ["test_813_the_model_never_sees_the_source"],
    814: ["test_814_the_stores_are_untouched"],
    815: ["test_815_the_arms_differ_only_in_pairs"],
    816: ["test_816_empty_and_populated_stores_give_identical_findings_off"],
}
DETAIL = {
    809: "the switch absent and the shipped file (off) give the passage pair step byte for byte: the same prepared "
         "record and keys, the ranker's pairs exactly, the same rows and the same prompts, in both rankings",
    810: "relations without the amendment (the real constitution), relations unapproved, gnn with the amendment, an "
         "unknown key, an unknown consumer and an unreadable file each stop pipeline.main with exit 9 at "
         "run_options.configure, before any key load, cost tracker or wrapper, no audit written; absent, off and "
         "relations with a fixture ratified amendment pass boot, relations alone writing audit/ontology_runtime.json",
    811: "the run-scoped graph holds only heading-tree and declared cross-reference edges, the same whatever the "
         "units' order and whatever their words; unit pairs rank by fewest edges, ties in document order",
    812: "the judged set stays inside the limit, at most graph_pairs graph places given to pairs the ranker did not "
         "propose, the ranker's pairs a prefix of its own order, no pair twice, each marked embedding, graph or both",
    813: "every prompt in relations mode is the unchanged template on the two passages, the same as off; who "
         "proposed a pair is never in a prompt",
    814: "neither mode opens a file under ontology/stores or ontology/versions (an audit hook on every open), and "
         "nothing there changes",
    815: "with a stand-in judge the two arms share their passages, config and the records and prompts of every pair "
         "both judge; rows differ only by the marking keys",
    816: "an empty and a populated ontology store give identical pairs, findings, rows and prompts with the switch "
         "absent, off and in relations mode",
}


def check(number):
    PROOFS.clear()
    result = unittest.TestResult()
    unittest.TestSuite(DocGraphChecks(name) for name in TESTS[number]).run(result)
    if not result.wasSuccessful():
        problems = [str(c).split(" ")[0] + ": " + str(e).strip().splitlines()[-1][:240]
                    for c, e in result.failures + result.errors]
        return "FAIL", "; ".join(problems[:3])
    return "PASS", "%s (%d proofs, each neutralised, failed, restored, passed: %s)" % (
        DETAIL[number], len(PROOFS), ", ".join(PROOFS))


def main(argv=None):
    numbers = [int(n) for n in (argv if argv is not None else sys.argv[1:])] or sorted(TESTS)
    worst = 0
    for number in numbers:
        status, detail = check(number)
        print(number, status, detail)
        worst = max(worst, status != "PASS")
    return worst


if __name__ == "__main__":
    raise SystemExit(main())
