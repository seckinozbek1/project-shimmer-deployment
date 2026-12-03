"""Which system "Shimmer" is: the one key `system` in config/shimmer_system.json (QUOTE-CHECKED-A, D-1150, D-1152).

The key has two values:

- `quote_checked` (shipped): Shimmer is the pipeline (arm B3), a Python quote gate, and the bare open model
  (arm B1) where the gate does not hold, on the same items. Phase A: the two arms run in one light run and are
  composed after they ran by the rule of arm (d) of NEWPOOLS (benchmark/baselines/quote_read.py, held to the
  SHA-256 the config names). This module holds no copy of that rule: `gate` and `compose_rows` call
  quote_read's own `quote_gate_detail` and `build_quote_arm`. A single product run (launcher, desk) is the
  pipeline part only until the in-run step (phase B) is ratified. Phase B is built behind the one optional key
  `in_run_step` of quote_checked (absent or "off" as shipped): `in_run_decision` turns it on only under the
  ratifying amendment, and scripts/quote_checked_step.py runs it inside the pipeline.
- `frozen_baseline`: plain Shimmer, the pipeline alone at the frozen commit the config names, for reproducing
  recorded figures only. It is never composed, and a light run under it is refused at any other commit.

The choice was selected on these test sets (NEWPOOLS, after their results were seen); confirmatory evidence
must come from items not yet used. Every reader prints that line beside the system's name.

The file is read at call time, never typed in. An unreadable file, a schema other than shimmer-system-v1, a
`system` value that is not declared, an unknown key at any level, or a rule source whose bytes differ from the
declared SHA-256 is refused; `boot` prints one line and exits 9 before anything else runs. No environment
variable selects the system. Python only, no model, no network.
"""
from __future__ import annotations

import hashlib
import importlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "config" / "shimmer_system.json"
SCHEMA = "shimmer-system-v1"
REFUSED_EXIT = 9
QUOTE_CHECKED = "quote_checked"
FROZEN_BASELINE = "frozen_baseline"
ARMS = ("B3", "B1")
TOP_KEYS = ("schema", "system", "systems")
ENTRY_KEYS = {
    QUOTE_CHECKED: {"name", "arms", "compose", "rule_source", "rule_source_sha256", "decision", "selected", "phase"},
    FROZEN_BASELINE: {"name", "arms", "commit", "tag", "decision", "use"},
}
# Phase B (docs/QUOTE_CHECKED_SYSTEM_DELTA_DRAFT.md): quote_checked may carry the one optional key `in_run_step`,
# "off" or "on"; absent is off, which is the shipped state (phase A, byte for byte). "on" runs the in-run step of
# scripts/quote_checked_step.py inside one product run, and the pipeline refuses it at boot (exit 9) unless
# config/constitution.json holds the operator-approved amendment that ratifies it (`in_run_ratified`).
OPTIONAL_ENTRY_KEYS = {QUOTE_CHECKED: {"in_run_step"}, FROZEN_BASELINE: set()}
IN_RUN_KEY = "in_run_step"
IN_RUN_VALUES = ("off", "on")
# What the ratifying amendment's `change` names, read as text (no amendment id is written here: the id moves to
# the next free one if another append comes first). Its kind is the draft's.
IN_RUN_AMENDMENT_KIND = "system_composition"
IN_RUN_AMENDMENT_NAMES = ("config/shimmer_system.json", QUOTE_CHECKED, "doc_judge", "audit/quote_gate.json")
COMPOSE = "quote_gate_and_fallback"
SELECTED_LINE = ("selected on these test sets (NEWPOOLS, after their results were seen); confirmatory evidence must "
                 "come from items not yet used")


class Refused(RuntimeError):
    """A one-line refusal of the system declaration; never carries document text."""


def _path(path):
    return Path(path) if path is not None else CONFIG_PATH


def load(path=None) -> dict:
    """The declaration, checked whole (module docstring); Refused otherwise."""
    p = _path(path)
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise Refused("config/shimmer_system.json is not readable (%s)" % type(exc).__name__)
    if not isinstance(data, dict) or set(data) != set(TOP_KEYS):
        raise Refused("config/shimmer_system.json holds exactly the keys %s" % ", ".join(TOP_KEYS))
    if data["schema"] != SCHEMA:
        raise Refused("config/shimmer_system.json schema is not %s" % SCHEMA)
    systems = data["systems"]
    if not isinstance(systems, dict) or set(systems) != set(ENTRY_KEYS):
        raise Refused("config/shimmer_system.json declares exactly the systems %s" % ", ".join(sorted(ENTRY_KEYS)))
    for name, entry in systems.items():
        if not isinstance(entry, dict) or not (ENTRY_KEYS[name] <= set(entry) <= ENTRY_KEYS[name] | OPTIONAL_ENTRY_KEYS[name]):
            raise Refused("system %s declares exactly the keys %s" % (name, ", ".join(sorted(ENTRY_KEYS[name]))))
        if IN_RUN_KEY in entry and entry[IN_RUN_KEY] not in IN_RUN_VALUES:
            raise Refused("system %s: %s is off or on" % (name, IN_RUN_KEY))
        arms = entry["arms"]
        if not isinstance(arms, list) or not arms or len(set(arms)) != len(arms) or not set(arms) <= set(ARMS):
            raise Refused("system %s: arms are B3 and B1" % name)
    qc = systems[QUOTE_CHECKED]
    if sorted(qc["arms"]) != sorted(ARMS) or qc["compose"] != COMPOSE or qc["selected"] != SELECTED_LINE:
        raise Refused("system quote_checked runs B3 and B1, composes by %s and carries the selection line" % COMPOSE)
    fb = systems[FROZEN_BASELINE]
    if not (isinstance(fb["commit"], str) and len(fb["commit"]) == 40):
        raise Refused("system frozen_baseline names its full commit")
    if data["system"] not in systems:
        raise Refused("system %r is not declared (%s)" % (data["system"], ", ".join(sorted(systems))))
    return data


def current(path=None) -> str:
    return load(path)["system"]


def declared(name=None, path=None) -> dict:
    data = load(path)
    return dict(data["systems"][name or data["system"]])


def config_sha256(path=None) -> str:
    return hashlib.sha256(_path(path).read_bytes()).hexdigest()


def record(path=None) -> dict:
    """What a run or a report carries about the system it ran under."""
    data = load(path)
    name = data["system"]
    entry = data["systems"][name]
    out = {"system": name, "name": entry["name"], "config_sha256": config_sha256(path), "decision": entry["decision"]}
    if name == QUOTE_CHECKED:
        out.update(selected=entry["selected"], phase=entry["phase"])
    else:
        out.update(commit=entry["commit"], use=entry["use"])
    return out


def boot_refusal(path=None):
    """The refusal line, or None when the declaration holds (the rule source included)."""
    try:
        load(path)
        rule_module(path)
    except Refused as exc:
        return str(exc)
    return None


def boot(path=None, stream=None) -> str:
    """Read the key once at start. A refusal is printed and the process exits 9 here, before anything runs."""
    problem = boot_refusal(path)
    if problem is not None:
        print("shimmer_system refused: %s" % problem, file=stream or sys.stderr, flush=True)
        raise SystemExit(REFUSED_EXIT)
    return current(path)


# ---------------------------------------------------------------------------
# the rule: quote_read's own code, held to its declared bytes


def rule_module(path=None):
    """benchmark/baselines/quote_read.py, imported unchanged, refused when its bytes differ from the declaration."""
    entry = load(path)["systems"][QUOTE_CHECKED]
    source = (ROOT / entry["rule_source"]).resolve()
    if not source.is_file():
        raise Refused("the rule source %s is missing" % entry["rule_source"])
    if hashlib.sha256(source.read_bytes()).hexdigest() != entry["rule_source_sha256"]:
        raise Refused("the rule source %s is not the declared file (SHA-256 %s...)"
                      % (entry["rule_source"], entry["rule_source_sha256"][:8]))
    folder = str(source.parent)
    if folder not in sys.path:
        sys.path.insert(0, folder)
    module = importlib.import_module(source.stem)
    if Path(module.__file__).resolve() != source:
        raise Refused("the rule module imported is not %s" % entry["rule_source"])
    return module


def composing_rule(path=None):
    name = current(path)
    if name != QUOTE_CHECKED:
        raise Refused("system %s is not composed: recorded figures are reproduced by the pinned readers" % name)
    return rule_module(path)


def gate(table, runs, text_dir=None, path=None):
    """({item id: relation of the first passing finding, or "no finding", or "no passing finding"}, any quote field
    seen): quote_read.quote_gate_detail, unchanged."""
    return composing_rule(path).quote_gate_detail(table, runs, text_dir)


def passes_of(detail, path=None) -> dict:
    qr = composing_rule(path)
    return {i: qr.is_pass(v) for i, v in detail.items()}


def compose_rows(system, b1, labels, passes, relations=None, path=None):
    """(rows, counts, coverage) of the composed system: quote_read.build_quote_arm, unchanged. `system` and `b1` are
    {rows, empty}; rows carry item_id, cluster, label and gold."""
    return composing_rule(path).build_quote_arm(system, b1, labels, passes, relations)


def compose_item(s_label, b_label, passed, labels, path=None):
    """The final label of one item, through the same build_quote_arm (no gold is read for the label)."""
    s = {"rows": [{"item_id": "x", "cluster": "x", "label": s_label, "gold": None}], "empty": {}}
    b = {"rows": [{"item_id": "x", "cluster": "x", "label": b_label, "gold": None}], "empty": {}}
    rows, _counts, _cov = compose_rows(s, b, set(labels), {"x": bool(passed)}, path=path)
    return rows[0]["label"]


# ---------------------------------------------------------------------------
# phase B: the in-run step's switch and its boot refusal (docs/QUOTE_CHECKED_SYSTEM_DELTA_DRAFT.md)


def in_run_step(path=None) -> bool:
    """True only when the declared system is quote_checked and it declares `in_run_step: on`. Absent is off."""
    data = load(path)
    return data["system"] == QUOTE_CHECKED and data["systems"][QUOTE_CHECKED].get(IN_RUN_KEY, "off") == "on"


def _change_text(amendment):
    change = amendment.get("change")
    return change if isinstance(change, str) else json.dumps(change, ensure_ascii=False)


def in_run_ratified(constitution_path):
    """The id of the amendment that ratifies the in-run step, or None (also for an unreadable constitution). Only
    operator-approved amendments (`operator_approved` exactly true) whose `change` names config/shimmer_system.json
    are read, and the LAST of them in the constitution's order decides, so a later amendment that revokes or
    amends the system switches the step off: it ratifies only when it is of kind system_composition and its
    `change`, a mapping, names every one of IN_RUN_AMENDMENT_NAMES. A title, reason or note is never read. Read
    only, never written."""
    try:
        amendments = json.loads(Path(constitution_path).read_text(encoding="utf-8")).get("amendments") or []
    except (OSError, ValueError, AttributeError):
        return None
    governing = [a for a in amendments if isinstance(a, dict) and a.get("operator_approved") is True
                 and IN_RUN_AMENDMENT_NAMES[0] in _change_text(a)]
    if not governing:
        return None
    last = governing[-1]
    if last.get("kind") != IN_RUN_AMENDMENT_KIND or not isinstance(last.get("change"), dict):
        return None
    text = _change_text(last)
    return str(last.get("id") or "") if all(name in text for name in IN_RUN_AMENDMENT_NAMES) else None


def in_run_decision(constitution_path, path=None) -> dict:
    """The in-run decision of one product run, made once at start: {system, in_run, ratified_by, refusal}.
    `refusal` is a one-line reason (the run exits 9 before any model call) when the declaration is refused, or
    when quote_checked's in-run step is on and no ratifying amendment is in the constitution, or when the rule
    source is not the declared file. With the step off (shipped) nothing but the declaration is read."""
    out = {"system": None, "in_run": False, "ratified_by": None, "refusal": None}
    try:
        out["system"] = current(path)
        if not in_run_step(path):
            return out
        rule_module(path)
    except Refused as exc:
        out["refusal"] = "shimmer_system refused: %s" % exc
        return out
    ratified = in_run_ratified(constitution_path)
    if ratified is None:
        out["refusal"] = ("shimmer_system refused: quote_checked declares in_run_step on, a new model step in a "
                          "product run (governed structure), and config/constitution.json holds no operator-approved "
                          "amendment ratifying it (docs/QUOTE_CHECKED_SYSTEM_DELTA_DRAFT.md); set it off or ratify")
        return out
    out.update(in_run=True, ratified_by=ratified)
    return out


if __name__ == "__main__":
    name = boot()
    print(json.dumps(record(), indent=1, sort_keys=True))
