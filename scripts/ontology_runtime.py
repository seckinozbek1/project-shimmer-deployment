"""The one switch for the ontology at run time: `config/ontology_runtime.json`, read at call time,
OFF as shipped (INFRA-058 draft, docs/loop/stages/drafts/ONTOLOGY_RELATIONS_AMENDMENT_DRAFT_20261129.md;
D-765, D-1096).

    {"schema": "ontology-runtime-v1", "mode": "off", "consumers": [], "delta_id": null, "graph_pairs": 10}

OFF IS TODAY. With the file absent or `mode: "off"`, nothing here acts on a run: the passage pair
step proposes the embedding ranker's pairs exactly as before, no audit record is written and no row
gains a field.

RELATIONS, MEASUREMENT ONLY. `relations` lets a run-scoped graph of the document under review
(scripts/doc_graph.py) propose up to `graph_pairs` of the passage pair step's places. It needs
`delta_id` naming an amendment of `config/constitution.json` that is operator-approved, of kind
`ontology_routing_measurement` and lists `relations` in `change.modes_allowed`, and `consumers`
naming `passage_pair_step`, the one consumer that amendment allows. It reads no trained weights, so
it needs no frozen version. Until that amendment is appended, relations is refused at boot.

GNN IS REFUSED. `gnn` stops the run at boot even with a delta id: no amendment allows trained weights
in a review.

ANYTHING ELSE STOPS THE RUN AT BOOT. A file that cannot be read, an unknown key, a mode outside
off/relations/gnn, an unknown consumer or a graph_pairs that is no whole number inside the passage
pair limit raise `Refused`; `boot` prints the one line and exits 9 before any model call (the
INST-SWITCH-A form). `boot` is called by `run_options.configure`, which `pipeline.main` calls right
after the run folder is made, so main keeps its pinned hash. The switch never ratifies anything and
no agent writes it.

The review reads nothing from ontology/stores/ or ontology/versions/ in either mode; this module reads
the switch, the constitution and the passage pair limit, nothing else.
"""

from __future__ import annotations

import json
import sys
import threading
from contextvars import ContextVar
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# Module values so the proofs can point them at a tempdir.
CONFIG_PATH = ROOT / "config" / "ontology_runtime.json"
CONSTITUTION_PATH = ROOT / "config" / "constitution.json"
PASSAGE_PAIRS_PATH = ROOT / "config" / "passage_pairs.json"

SCHEMA = "ontology-runtime-v1"
AUDIT_SCHEMA = "ontology-runtime-audit-v1"
AUDIT_NAME = "ontology_runtime.json"
OFF, RELATIONS, GNN = "off", "relations", "gnn"
MODES = (OFF, RELATIONS, GNN)
PASSAGE_PAIR_STEP = "passage_pair_step"
CONSUMERS = (PASSAGE_PAIR_STEP,)
AMENDMENT_KIND = "ontology_routing_measurement"
KEYS = ("schema", "mode", "consumers", "delta_id", "graph_pairs")
DEFAULT = {"schema": SCHEMA, "mode": OFF, "consumers": [], "delta_id": None, "graph_pairs": None}
REFUSED_EXIT = 9

# What boot found, for this run's context: {"record", "audit"}. Unset in a fixture or a helper
# that never booted, which then reads the switch at its own call time.
_BOOTED = ContextVar("shimmer_ontology_runtime", default=None)
_AUDIT_LOCK = threading.Lock()


class Refused(RuntimeError):
    """The switch asks for something it may not have: the run must not start."""


def _stop(text):
    return Refused("[ontology-runtime] STOP: " + text)


def _allowing_amendment(delta_id, constitution_path):
    """True when `delta_id` names an operator-approved amendment that allows relations mode."""
    try:
        amendments = json.loads(Path(constitution_path).read_text(encoding="utf-8")).get("amendments") or []
    except (OSError, ValueError, AttributeError):
        return False
    for a in amendments:
        if not (isinstance(a, dict) and a.get("id") == delta_id):
            continue
        change = a.get("change") if isinstance(a.get("change"), dict) else {}
        allowed = change.get("modes_allowed")
        return (a.get("operator_approved") is True and a.get("kind") == AMENDMENT_KIND
                and isinstance(allowed, list) and RELATIONS in allowed)
    return False


def _pair_limit(passage_pairs_path):
    try:
        limit = json.loads(Path(passage_pairs_path).read_text(encoding="utf-8"))["limit"]
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise _stop("the passage pair limit cannot be read (%s)" % type(exc).__name__)
    if isinstance(limit, bool) or not isinstance(limit, int) or limit < 0:
        raise _stop("the passage pair limit is no whole number")
    return limit


def load(config_path=None, constitution_path=None, passage_pairs_path=None):
    """The switch as a validated record, with `source` (`absent` or `file`). Raises `Refused`."""
    path = Path(config_path or CONFIG_PATH)
    if not path.exists():
        return dict(DEFAULT, source="absent")
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise _stop("%s cannot be read (%s); the switch is never guessed" % (path.name, type(exc).__name__))
    if not isinstance(value, dict) or value.get("schema") != SCHEMA:
        raise _stop("%s is not an %s record" % (path.name, SCHEMA))
    unknown = sorted(set(value) - set(KEYS) - {"_comment"})
    if unknown:
        raise _stop("%s has keys the switch does not take: %s" % (path.name, ", ".join(unknown)))
    record = dict(DEFAULT, **{k: value[k] for k in KEYS if k in value})
    if record["mode"] not in MODES:
        raise _stop("mode is %r; it takes %s" % (record["mode"], ", ".join(MODES)))
    consumers = record["consumers"]
    if not (isinstance(consumers, list) and all(isinstance(c, str) and c for c in consumers)):
        raise _stop("consumers is a list of declared names")
    strange = sorted(set(consumers) - set(CONSUMERS))
    if strange:
        raise _stop("consumers names %s; the switch knows only %s" % (", ".join(strange), ", ".join(CONSUMERS)))
    share = record["graph_pairs"]
    if share is not None:
        if isinstance(share, bool) or not isinstance(share, int) or share < 0:
            raise _stop("graph_pairs is a whole number, 0 or more")
        limit = _pair_limit(passage_pairs_path or PASSAGE_PAIRS_PATH)
        if share > limit:
            raise _stop("graph_pairs %d is above the passage pair limit %d" % (share, limit))
    if record["mode"] == GNN:
        raise _stop("mode gnn is refused: no amendment allows trained weights, a frozen version or a "
                    "GNN ranking inside a review (INFRA-058 gnn_mode), whatever delta_id names")
    if record["mode"] == RELATIONS:
        delta = record["delta_id"]
        if not (isinstance(delta, str) and delta.strip()):
            raise _stop("mode relations routes the document graph into a review, governed structure; it "
                        "needs delta_id naming the ratified relations amendment, and none is named")
        if not _allowing_amendment(delta, constitution_path or CONSTITUTION_PATH):
            raise _stop("delta_id %r is not an operator-approved %s amendment of config/constitution.json "
                        "allowing relations; the switch never ratifies anything" % (delta, AMENDMENT_KIND))
        if PASSAGE_PAIR_STEP not in consumers:
            raise _stop("mode relations needs consumers naming %s" % PASSAGE_PAIR_STEP)
        if share is None:
            raise _stop("mode relations needs graph_pairs declared before any measurement")
    return dict(record, source="file")


def boot_refusal(config_path=None, constitution_path=None, passage_pairs_path=None):
    """The one-line refusal, or None when the switch may run."""
    try:
        load(config_path, constitution_path, passage_pairs_path)
    except Refused as exc:
        return str(exc)
    return None


def boot(ctx):
    """Read the switch once at run start. A refusal is printed and the run exits 9 here, before
    any model call. Off writes nothing; relations writes audit/ontology_runtime.json (mode,
    consumers, delta_id, graph_pairs; the passage pair step adds its counts)."""
    try:
        record = load()
    except Refused as exc:
        print(str(exc), file=sys.stderr, flush=True)
        raise SystemExit(REFUSED_EXIT)
    audit = None
    if record["mode"] != OFF:
        audit = Path(ctx.audit_dir()) / AUDIT_NAME
        audit.parent.mkdir(parents=True, exist_ok=True)
        audit.write_text(json.dumps({"schema": AUDIT_SCHEMA, "mode": record["mode"],
                                     "consumers": list(record["consumers"]), "delta_id": record["delta_id"],
                                     "graph_pairs": record["graph_pairs"], "documents": []},
                                    indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    _BOOTED.set({"record": record, "audit": audit})
    return record


def consumer(name):
    """The relations record when `name` is a consumer of relations mode in this run, else None.
    The record boot read, or the switch read now when nothing booted. Raises `Refused`."""
    booted = _BOOTED.get()
    record = booted["record"] if booted else load()
    if record["mode"] == RELATIONS and name in record["consumers"]:
        return record
    return None


def record_document(row):
    """Append one passage pair row's counts to this run's audit file; nothing when no audit file
    was opened at boot (off, or a fixture)."""
    booted = _BOOTED.get()
    path = booted and booted["audit"]
    if not path:
        return None
    with _AUDIT_LOCK:
        value = json.loads(Path(path).read_text(encoding="utf-8"))
        value.setdefault("documents", []).append(row)
        Path(path).write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return path


if __name__ == "__main__":
    print(json.dumps(load(), indent=1))
