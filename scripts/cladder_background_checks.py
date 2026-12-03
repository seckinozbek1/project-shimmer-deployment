"""Module check: CLadder with background (D-1339), benchmark/adapters/cladder/background.py.

No model and no data: the items are the CLadder adapter's own invented fixture
(benchmark/adapters/cladder/fixtures/synthetic_items.json) and an invented metadata file written here, so
nothing here reads a release row, an answer key or a reply. Every build goes through the frozen adapter
(adapter.py, unchanged) and the adapters' own `build`.

1. Switch off: the derive step writes nothing new into the text; a build from the records it returns is
   byte for byte the registered build, and adapter.py keeps the digest of the plan's freeze table.
2. Switch on: every document's one part starts with its own model's sentence and a line feed, followed by
   exactly the registered text; the leakage check's documents (common/leakage.py reads them through the
   same frozen adapter) hold the same text as the bundle.
3. No model id and no graph id (nor any other NEVER_IN_A_BUNDLE value) appears anywhere in the build.
4. A model id with no background refuses the whole file on the record: exit 2, no derived file, a refusal
   record with the count and the missing model id.
5. The review counts: an unfilled verdict is refused, and a flagged sentence is counted with its items.

Each is neutralise, fail, restore, pass (scripts/effect_proof.py).
"""
from __future__ import annotations

import contextlib
import hashlib
import io
import json
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
for _p in (ROOT / "scripts", ROOT / "benchmark" / "adapters"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from cladder import adapter  # noqa: E402
from cladder import background as bg  # noqa: E402
from common import bundle as bundle_format  # noqa: E402
from common import cli as adapter_cli  # noqa: E402
from common import leakage  # noqa: E402
from effect_proof import prove_effect  # noqa: E402

FIXTURE = ROOT / "benchmark" / "adapters" / "cladder" / "fixtures" / "synthetic_items.json"
ADAPTER = ROOT / "benchmark" / "adapters" / "cladder" / "adapter.py"
FROZEN_ADAPTER_SHA256 = "31b4e91f8aa9a8ec76f006a28a008453ca7c2c78e26ee8f251c90f635d31802d"   # plan section 9
ROWS = json.loads(FIXTURE.read_text(encoding="utf-8"))
SENTENCE = "Invented background %d: X has a direct effect on Y. Y has a direct effect on Z."
METADATA = [{"model_id": r["meta"]["model_id"], "background": SENTENCE % i, "graph_id": r["meta"]["graph_id"]}
            for i, r in enumerate(ROWS, 1)]
NEVER = sorted({str(r[k]) for r in ROWS for k in ("reasoning", "desc_id")} |
               {str(r["meta"][k]) for r in ROWS for k in ("graph_id", "story_id", "model_id", "groundtruth")})


def _sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _tree(folder):
    folder = Path(folder)
    return {p.relative_to(folder).as_posix(): _sha(p) for p in sorted(folder.rglob("*")) if p.is_file()}


def _build(src, out):
    adapter_cli.build(adapter, src, out, development=True, synthetic=True)
    return out


def _quiet(fn, argv):
    """The tool's own printed lines and refusals are kept out of the gate's output."""
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        return fn(argv)


def _write(path, data):
    Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return path


def _bundle_texts(build):
    """{document id: the bundle's document text}, read back from each bundle's context file."""
    return {p.stem: p.read_text(encoding="utf-8")
            for p in sorted(Path(build).glob("*/%s/*.md" % bundle_format.CONTEXT_DIR)) if p.stem == p.parents[1].name}


def _documents(path):
    return {str(d["source_document_id"]): [p["text"] for p in d["parts"]]
            for d in adapter.documents(adapter.read_source(path), {"development": True})}


def observe_off():
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        records, report = bg.apply(json.loads(FIXTURE.read_text(encoding="utf-8")),
                                   bg.read_metadata(_write(tmp / "meta.json", METADATA)))
        derived = _write(tmp / "off.json", records)
        same = _tree(_build(FIXTURE, tmp / "registered")) == _tree(_build(derived, tmp / "off"))
    return {"equal": same, "switch": report["background"], "version": report["version"],
            "adapter_frozen": _sha(ADAPTER) == FROZEN_ADAPTER_SHA256}


def observe_on():
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        meta = _write(tmp / "meta.json", METADATA)
        code = _quiet(bg.main, ["derive", "--input", str(FIXTURE), "--metadata", str(meta), "--background", "on",
                        "--out", str(tmp / "on.json"), "--manifest", str(tmp / "manifest.json"),
                        "--refusal", str(tmp / "refusal.json")])
        registered = _documents(FIXTURE)
        derived = _documents(tmp / "on.json")
        by_id = {adapter._id(r): SENTENCE % i for i, r in enumerate(ROWS, 1)}
        first = all(len(parts) == 1 and parts[0] == by_id[sid] + "\n" + registered[sid][0]
                    for sid, parts in derived.items())
        built = _bundle_texts(_build(tmp / "on.json", tmp / "build_on"))
        leak_docs = adapter.documents(adapter.read_source(tmp / "on.json"), {"development": True})
        leak_same = (sorted(built) == sorted(d["document_id"] for d in leak_docs) and
                     all(leakage.doc_texts(d)[2] in built[d["document_id"]] and
                         by_id[str(d["source_document_id"])] in built[d["document_id"]] for d in leak_docs))
        manifest = json.loads((tmp / "manifest.json").read_text(encoding="utf-8"))
    return {"exit": code, "documents": len(derived), "sentence_first": first, "bundle_equals_leakage_input": leak_same,
            "bundle_documents": len(built), "version": manifest["version"],
            "manifest_holds_no_model_id": not any(v in json.dumps(manifest) for v in NEVER)}


def observe_ids():
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        meta = _write(tmp / "meta.json", METADATA)
        _quiet(bg.main, ["derive", "--input", str(FIXTURE), "--metadata", str(meta), "--background", "on",
                 "--out", str(tmp / "on.json"), "--manifest", str(tmp / "manifest.json"),
                 "--refusal", str(tmp / "refusal.json")])
        build = _build(tmp / "on.json", tmp / "build_on")
        blob = "\n".join(p.read_text(encoding="utf-8", errors="replace") for p in sorted(build.rglob("*")) if p.is_file())
    return {"found": [v for v in NEVER if v in blob], "scanned": len(blob) > 0}


def observe_missing():
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        meta = _write(tmp / "meta.json", [m for m in METADATA if m["model_id"] != "model_marker_004"])
        code = _quiet(bg.main, ["derive", "--input", str(FIXTURE), "--metadata", str(meta), "--background", "on",
                        "--out", str(tmp / "on.json"), "--manifest", str(tmp / "manifest.json"),
                        "--refusal", str(tmp / "refusal.json")])
        record = json.loads((tmp / "refusal.json").read_text(encoding="utf-8")) if (tmp / "refusal.json").exists() else None
        return {"exit": code, "derived_written": (tmp / "on.json").exists(),
                "manifest_written": (tmp / "manifest.json").exists(),
                "record": None if record is None else {k: record.get(k) for k in
                                                       ("refused", "records_missing", "model_ids_missing")}}


def observe_review():
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        meta = _write(tmp / "meta.json", METADATA)
        table, template = tmp / "table.json", tmp / "verdicts.json"
        _quiet(bg.main, ["review", "--input", str(FIXTURE), "--metadata", str(meta), "--table", str(table),
                 "--template", str(template)])
        unfilled = _quiet(bg.main, ["review-count", "--table", str(table), "--verdicts", str(template),
                            "--out", str(tmp / "c0.json")])
        verdicts = json.loads(template.read_text(encoding="utf-8"))
        for i, sid in enumerate(sorted(verdicts["verdicts"])):
            verdicts["verdicts"][sid].update({q: (i == 0 and q == "states_answer") for q in bg.REVIEW_QUESTIONS})
        filled = _write(tmp / "filled.json", verdicts)
        code = _quiet(bg.main, ["review-count", "--table", str(table), "--verdicts", str(filled), "--out", str(tmp / "c1.json")])
        counts = json.loads((tmp / "c1.json").read_text(encoding="utf-8")) if (tmp / "c1.json").exists() else {}
    return {"unfilled_exit": unfilled, "exit": code,
            "counts": {k: counts.get(k) for k in ("sentences", "items", "flagged_sentences", "flagged_items", "stop")}}


def _derive(tmp, meta, refusal="refusal.json"):
    try:
        return _quiet(bg.main, ["derive", "--input", str(FIXTURE), "--metadata", str(meta), "--background", "on",
                                "--out", str(tmp / "on.json"), "--manifest", str(tmp / "manifest.json"),
                                "--refusal", str(tmp / refusal)])
    except Exception as exc:          # an observation, not a crash: the proof sees the error kind
        return "error: " + type(exc).__name__


def observe_unused_empty():
    """B2: an empty entry no record uses is skipped and counted; an empty entry a record uses refuses, with its id."""
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        unused = _write(tmp / "meta_unused.json", METADATA + [{"model_id": "model_marker_unused", "background": "  "}])
        code = _derive(tmp, unused)
        manifest = json.loads((tmp / "manifest.json").read_text(encoding="utf-8")) if (tmp / "manifest.json").exists() else {}
        used = tmp / "used"
        used.mkdir()
        broken = [dict(m, background="") if m["model_id"] == "model_marker_002" else m for m in METADATA]
        code_used = _derive(used, _write(used / "meta.json", broken))
        record = json.loads((used / "refusal.json").read_text(encoding="utf-8")) if (used / "refusal.json").exists() else {}
    return {"exit": code, "unused_empty_entries": manifest.get("unused_empty_entries"),
            "metadata_entries": manifest.get("metadata_entries"), "used_exit": code_used,
            "used_ids": record.get("model_ids_empty_entry")}


def observe_refusal_twice():
    """B1: a second refusal never drops or overwrites the first: it takes the next free name."""
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        meta = _write(tmp / "meta.json", [m for m in METADATA if m["model_id"] != "model_marker_004"])
        first = _derive(tmp, meta)
        before = _sha(tmp / "refusal.json") if (tmp / "refusal.json").exists() else None
        second = _derive(tmp, meta)
        names = sorted(p.name for p in tmp.glob("refusal*.json"))
        kept = before is not None and _sha(tmp / "refusal.json") == before
    return {"exits": [first, second], "refusal_files": names, "first_kept": kept}


def observe_own_id_and_words():
    """B3 and B7: a sentence holding its own graph id stops the review; answer and direction words are counted."""
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        meta = [dict(m, background=m["background"] + " See graph_marker_chain.") if m["model_id"] == "model_marker_001"
                else dict(m, background=m["background"] + " Z is more likely, yes.") if m["model_id"] == "model_marker_002"
                else m for m in METADATA]
        meta = _write(tmp / "meta.json", meta)
        table, template = tmp / "table.json", tmp / "verdicts.json"
        _quiet(bg.main, ["review", "--input", str(FIXTURE), "--metadata", str(meta), "--table", str(table),
                         "--template", str(template)])
        verdicts = json.loads(template.read_text(encoding="utf-8"))
        for sid in verdicts["verdicts"]:
            verdicts["verdicts"][sid].update({q: False for q in bg.REVIEW_QUESTIONS})
        filled = _write(tmp / "filled.json", verdicts)
        code = _quiet(bg.main, ["review-count", "--table", str(table), "--verdicts", str(filled), "--out", str(tmp / "c.json")])
        counts = json.loads((tmp / "c.json").read_text(encoding="utf-8"))
    return {"exit": code, "stop": counts["stop"], "items_own_id_word": counts["items_own_id_word"],
            "answer_words": counts["sentences_with_answer_words"],
            "direction_words": counts["sentences_with_direction_words"]}


@contextlib.contextmanager
def _attr(obj, name, value):
    with patch.object(obj, name, value):
        yield


def _proofs():
    n = len(ROWS)
    return [
        ("switch off builds the registered bundles byte for byte", observe_off,
         {"equal": True, "switch": "off", "version": "graph withheld", "adapter_frozen": True},
         lambda: _attr(bg, "_off", lambda rows: [dict(r, given_info="X. " + r["given_info"]) for r in rows])),
        ("switch on puts the sentence first, and the leakage check reads the bundle's text", observe_on,
         {"exit": 0, "documents": n, "sentence_first": True, "bundle_equals_leakage_input": True,
          "bundle_documents": n, "version": "CLadder with background", "manifest_holds_no_model_id": True},
         lambda: _attr(bg, "_join", lambda sentence, given: given + "\n" + sentence)),
        ("no model id or graph id reaches a bundle", observe_ids, {"found": [], "scanned": True},
         lambda: _attr(bg, "lookup", lambda record, backgrounds: (
             backgrounds.get(bg.model_key(record)) + " " + record["meta"]["model_id"] + " " + record["meta"]["graph_id"]))),
        ("a model id with no background is refused on the record", observe_missing,
         {"exit": bg.EXIT_REFUSED, "derived_written": False, "manifest_written": False,
          "record": {"refused": True, "records_missing": 1, "model_ids_missing": ["model_marker_004"]}},
         lambda: _attr(bg, "lookup", lambda record, backgrounds: backgrounds.get(bg.model_key(record), "Invented filler."))),
        ("the review refuses an unfilled verdict and counts a flagged sentence", observe_review,
         {"unfilled_exit": bg.EXIT_REFUSED, "exit": bg.EXIT_STOP,
          "counts": {"sentences": n, "items": n, "flagged_sentences": 1, "flagged_items": 1,
                     "stop": ["flagged sentences"]}},
         lambda: _attr(bg, "_flagged", lambda verdict: False)),
        ("an unused empty entry is skipped and counted; a used one refuses with its id", observe_unused_empty,
         {"exit": 0, "unused_empty_entries": 1, "metadata_entries": n + 1, "used_exit": bg.EXIT_REFUSED,
          "used_ids": ["model_marker_002"]},
         lambda: _attr(bg, "_render_or_none", bg.render)),
        ("a second refusal takes a new name and the first is kept", observe_refusal_twice,
         {"exits": [bg.EXIT_REFUSED, bg.EXIT_REFUSED], "refusal_files": ["refusal.1.json", "refusal.json"],
          "first_kept": True},
         lambda: _attr(bg, "_free_name", lambda path: Path(path))),
        ("a sentence holding its own id stops the review; answer and direction words are counted",
         observe_own_id_and_words,
         {"exit": bg.EXIT_STOP, "stop": ["own id words"], "items_own_id_word": 1, "answer_words": 1,
          "direction_words": 1},
         lambda: _attr(bg, "_stop_reasons", lambda flagged, own: ["flagged sentences"] if flagged else [])),
    ]


def run_checks():
    results = []
    for name, observe, expected, neutralise in _proofs():
        def check(observe=observe, expected=expected, name=name):
            return ("PASS" if observe() == expected else "FAIL", name)
        results.append(prove_effect(name=name, validate=lambda: FIXTURE.is_file() and len(ROWS) == 11,
                                    observe=observe, check=check, neutralise=neutralise))
    return "PASS", ("%d proofs, each neutralise, fail, restore, pass, on the CLadder adapter's invented fixture and an "
                    "invented metadata file (no model, no data, no answer key): switch off builds the registered "
                    "bundles byte for byte with adapter.py at its frozen digest; switch on puts each model's sentence "
                    "first in the one part and the leakage check reads the bundle's text; no model, graph, story or "
                    "description id reaches a bundle; a missing background refuses the file on the record; the review "
                    "refuses an unfilled verdict and stops on a flagged sentence; an unused empty entry is skipped and "
                    "counted while a used one refuses with its id; a second refusal takes a new name; a sentence holding "
                    "its own id stops the review, and answer and direction words are counted") % len(results)


if __name__ == "__main__":
    print(run_checks())
