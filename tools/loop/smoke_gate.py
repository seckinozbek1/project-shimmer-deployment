#!/usr/bin/env python3
"""Pre-launch smoke gate (draft rule 32; ROOT_CAUSE_EMPTY_UNREADABLE_20261203.md).

Every paid run is preceded by a small real smoke run (a few items, the same prompts, the same machine kind). This
gate reads the fetched replies of that smoke run with the bound reader (benchmark/baselines/bare_model.py's own
last-balanced-object reader, the one causal_probe.read_fields and the B1 parser use; nothing is re-implemented
or edited) and counts, per reply:

  empty          no text, or only white space, or the backend reported failure
  unreadable     text with no JSON object, an invalid object, or a last object that is not a JSON object
  cut            the output length reached the declared allowance (bare_model.length_reached), or the record
                 says so (length_reached_allowance true)
  missing_field  a required field (--require, dotted path, repeatable) absent, null or an empty string/list in the
                 object read
  refused        the row carries refused true (the engine or a gate refused the reading of the fields)
  incomplete     the rule 28 completeness spec (--spec, with --input NAME=PATH) reports red lines

The gate exits 0 only when every category is at or under its threshold (0 by default; --max CATEGORY=N, or
--max-all N). Exit 1 means a category is over (nothing paid may start), 2 a call fault. Output is counts only:
never an item id, a reply text, a label or a key.

Reply forms (--reply-form): "json" (the default, as above) and "tier0" (D-1530), the Tier 0 CHANGE:/REASON:/ANSWER:
lines. In the tier0 form a reply is readable exactly when the project's own reader, tools/output_quality.from_reply (the
one output_quality_set.score_reply calls, its D-1496 and D-1500 salvage included), reads it; nothing is parsed here.
The document the reply was about is not in the replies file: `before` is the reply row's own `before` text when it has
one, else the reply's <text> block, else empty, so the form of the reply is checked and its agreement with a document is
not. A tier0 reply has no fields: --require is not used, and the record says which form it was read in.

The "meaning" form (D-1537, the checker of the writer's changes): a reply is a verdict row, readable exactly when the job's
own reader, tools/tier0_meaning.row_problem, finds nothing against it (its text a declared answer, its probabilities over the
declared letters, the text the answer those probabilities give). It needs no batch.

The "reason" form (the Mistral-Small reason writer, D-1533): a reply is readable exactly when the job's own reader,
tools/output_quality_ogl.reason_problem (the one `assemble` keeps a reason by), finds nothing against it. That reader
judges a reply against its document, so this form needs the batch the prompts were made from (--batch BATCH.json); a
reply whose id is in no document of the batch is unreadable. The record names the form and the batch's own sha256.

The "rules" form (the guideline rule writer, D-1533; prompts of tools/tier0_guidelines.py prompt --kind rules): a reply is
readable exactly when tools/tier0_guidelines.readable holds, the reading `accept` itself starts from (text, a CATEGORY
line and a RULE line); the refusals that follow it (overlap, names, support, the category asked) are `accept`'s and are
not counted here. It needs no batch.

Replies file: JSON Lines, or one JSON object {"replies": [...]}; each reply a mapping with
  text (str or null), ok (bool, default true), output_tokens (int), max_new_tokens (int, the allowance),
  length_reached_allowance (bool, optional), refused (bool, optional).
Nothing is written unless --out is given (refused when it exists).

    py -3.12 -X utf8 tools/loop/smoke_gate.py --replies SMOKE_REPLIES.jsonl --require answer --require fields.statement
        [--max-all 0] [--max refused=2] [--spec SPEC.json --input NAME=PATH ...] [--out COUNTS.json]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CATEGORIES = ("empty", "unreadable", "cut", "missing_field", "refused", "incomplete")
SCHEMA = "smoke-gate-counts-v1"
EXIT_PASS, EXIT_OVER, EXIT_FAULT = 0, 1, 2
MISSING = object()


class Fault(Exception):
    """The call or the replies file is wrong (exit 2); nothing was judged."""


def bound_reader():
    """bare_model, the bound parser module (imported, never copied or changed)."""
    base = str(ROOT / "benchmark" / "baselines")
    if base not in sys.path:
        sys.path.insert(0, base)
    import bare_model
    return bare_model


FORMS = ("json", "tier0", "reason", "rules", "meaning")


def tier0_reader():
    """output_quality, the project's own Tier 0 reply reader (imported, never copied or changed)."""
    tools = str(ROOT / "tools")
    if tools not in sys.path:
        sys.path.insert(0, tools)
    import output_quality
    return output_quality


def tier0_readable(reply, oq):
    """True when the project's reader reads this reply: from_reply gives an output, whatever it then scores."""
    raw, before = reply.get("text"), reply.get("before")
    if not isinstance(before, str):
        blocks = oq.alike._TEXT.findall(raw)
        before = blocks[0].strip() if len(blocks) == 1 else ""
    try:
        return oq.from_reply(str(reply.get("id", "x")), before, raw)[0] is not None
    except Exception:  # noqa: BLE001 - a reply the reader cannot take at all is not read
        return False


def reason_reader():
    """output_quality_ogl, the reason job's own reader (imported, never copied or changed)."""
    tools = str(ROOT / "tools")
    if tools not in sys.path:
        sys.path.insert(0, tools)
    import output_quality_ogl
    return output_quality_ogl


def reason_readable(reply, ogl, batch):
    """True when the job's own reader keeps this reply's reason: reason_problem is None against its document."""
    docs = {d["id"]: d for d in batch["documents"]}
    d = docs.get(reply.get("id"))
    if d is None or d.get("fault") is None:
        return False
    try:
        return ogl.reason_problem(reply.get("text"), d, ogl.config()) is None
    except Exception:  # noqa: BLE001 - a reply the reader cannot take at all is not read
        return False


def meaning_reader():
    """tier0_meaning, the meaning check job's own reader (imported, never copied or changed)."""
    tools = str(ROOT / "tools")
    if tools not in sys.path:
        sys.path.insert(0, tools)
    import tier0_meaning
    return tier0_meaning


def meaning_readable(reply, meaning):
    """True when the job's own reader reads this verdict row: tier0_meaning.row_problem finds nothing against it."""
    try:
        return meaning.smoke_readable(reply)
    except Exception:  # noqa: BLE001 - a row the reader cannot take at all is not read
        return False


def rules_reader():
    """tier0_guidelines, the guideline tool's own reply reader (imported, never copied or changed)."""
    tools = str(ROOT / "tools")
    if tools not in sys.path:
        sys.path.insert(0, tools)
    import tier0_guidelines
    return tier0_guidelines


def rules_readable(reply, tg):
    """True when the guideline tool reads this reply (read_reply gives its text, CATEGORY and RULE lines)."""
    try:
        return bool(tg.readable(reply))
    except Exception:  # noqa: BLE001 - a reply the reader cannot take at all is not read
        return False


def load_replies(path):
    try:
        text = Path(path).read_text(encoding="utf-8")
    except OSError as exc:
        raise Fault("the replies file cannot be read: %s" % type(exc).__name__)
    rows = None
    try:
        whole = json.loads(text)
        if isinstance(whole, dict) and isinstance(whole.get("replies"), list):
            rows = whole["replies"]
        elif isinstance(whole, list):
            rows = whole
        elif isinstance(whole, dict):
            rows = [whole]
    except ValueError:
        rows = []
        for line in text.splitlines():
            if line.strip():
                try:
                    rows.append(json.loads(line))
                except ValueError:
                    raise Fault("a replies line is not JSON")
    if not rows or not all(isinstance(r, dict) for r in rows):
        raise Fault("no replies, or a reply that is not a mapping (an empty smoke run is not a pass)")
    return rows


def dotted(obj, path):
    cur = obj
    for seg in path.split("."):
        if isinstance(cur, dict) and seg in cur:
            cur = cur[seg]
        else:
            return MISSING
    return cur


def present(value):
    if value is MISSING or value is None:
        return False
    if isinstance(value, (str, list, dict)) and len(value) == 0:
        return False
    return not (isinstance(value, str) and not value.strip())


def classify(reply, reader, required, form="json", tier0=None, batch=None):
    """The set of category names one reply falls in (a reply may be in several, never in none when it is clean)."""
    found = set()
    text = reply.get("text")
    if reply.get("ok") is False or not isinstance(text, str) or not text.strip():
        found.add("empty")
    obj = None
    if form == "tier0":
        if "empty" not in found and not tier0_readable(reply, tier0):
            found.add("unreadable")
    elif form == "rules":
        if "empty" not in found and not rules_readable(reply, tier0):
            found.add("unreadable")
    elif form == "reason":
        if "empty" not in found and not reason_readable(reply, tier0, batch):
            found.add("unreadable")
    elif form == "meaning":
        if "empty" not in found and not meaning_readable(reply, tier0):
            found.add("unreadable")
    elif "empty" not in found:
        candidate = reader._last_balanced_object(reader._without_fences(text))
        if candidate is None:
            found.add("unreadable")
        else:
            try:
                obj, _ = reader._loads(candidate)
            except ValueError:
                found.add("unreadable")
            else:
                if not isinstance(obj, dict):
                    found.add("unreadable")
                    obj = None
    allowance, tokens = reply.get("max_new_tokens"), reply.get("output_tokens")
    if reply.get("length_reached_allowance") is True or (
            type(allowance) is int and reader.length_reached({"output_tokens": tokens}, allowance) is True):
        found.add("cut")
    if obj is not None and any(not present(dotted(obj, p)) for p in required):
        found.add("missing_field")
    if reply.get("refused") is True:
        found.add("refused")
    return found


def run_gate(replies, required=(), limits=None, completeness=None, form="json", batch=None):
    """The counts dict. completeness: a callable returning the number of red lines (or None to skip). form: json or
    tier0 (see the top)."""
    if form not in FORMS:
        raise Fault("--reply-form %r is not one of %s" % (form, ", ".join(FORMS)))
    if form == "reason" and not (isinstance(batch, dict) and isinstance(batch.get("documents"), list)):
        raise Fault("the reason form needs the batch the prompts were made from (--batch)")
    reader = bound_reader()
    tier0 = (tier0_reader() if form == "tier0" else reason_reader() if form == "reason"
             else rules_reader() if form == "rules"
             else meaning_reader() if form == "meaning" else None)
    counts = {c: 0 for c in CATEGORIES}
    clean = 0
    for r in replies:
        found = classify(r, reader, required, form, tier0, batch)
        for c in found:
            counts[c] += 1
        clean += 0 if found else 1
    if completeness is not None:
        counts["incomplete"] = int(completeness())
    limits = dict.fromkeys(CATEGORIES, 0) | dict(limits or {})
    over = {c: counts[c] for c in CATEGORIES if counts[c] > limits[c]}
    result = {"schema": SCHEMA, "reply_form": form, "batch_sha256": (batch or {}).get("sha256"), "replies": len(replies), "clean": clean, "counts": counts, "limits": limits,
              "over": over, "status": "PASS" if not over else "FAIL",
              "note": "counts only: no item id, no text"}
    if form == "meaning":
        result["letter_mass"] = letter_mass(replies)
    return result


def letter_mass(replies):
    """The share of the whole probability the checker put on its five answer letters, per reply, as min, mean and max (D-1537):
    a low mass means it answered with something that is no letter. Counts only. None for a reply with no readable probabilities."""
    masses = []
    for r in replies:
        p = r.get("probability")
        try:
            masses.append(sum(float(v) for v in p.values()))
        except (AttributeError, TypeError, ValueError):
            continue
    if not masses:
        return None
    return {"replies": len(masses), "min": min(masses), "mean": sum(masses) / len(masses), "max": max(masses)}


def completeness_runner(spec, inputs):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import score_completeness as sc

    def run():
        try:
            sc.require(spec, inputs)
        except sc.Incomplete as exc:
            return len(exc.result["red_lines"])
        except sc.SpecFault as exc:
            raise Fault("the completeness spec or inputs fault: %s" % exc)
        return 0
    return run


def parse_limits(values, max_all):
    limits = dict.fromkeys(CATEGORIES, int(max_all))
    for v in values or []:
        name, _, n = v.partition("=")
        if name not in CATEGORIES or not n.isdigit():
            raise Fault("--max %r is not CATEGORY=N with a category of %s" % (v, ", ".join(CATEGORIES)))
        limits[name] = int(n)
    return limits


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    ap.add_argument("--replies", required=True)
    ap.add_argument("--require", action="append", default=[], help="dotted path that must be present in the object")
    ap.add_argument("--reply-form", choices=FORMS, default="json", help="json (default), tier0 (D-1530), reason or rules (D-1533)")
    ap.add_argument("--batch", default=None, help="the reason form: the batch (output_quality_ogl.py plant) the prompts came from")
    ap.add_argument("--max", action="append", default=[], help="CATEGORY=N threshold (default 0)")
    ap.add_argument("--max-all", type=int, default=0)
    ap.add_argument("--spec", default=None, help="rule 28 completeness spec")
    ap.add_argument("--input", action="append", default=[], help="NAME=PATH for the spec, repeatable")
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)
    try:
        if a.out and Path(a.out).exists():
            raise Fault("the output exists already (nothing is overwritten)")
        limits = parse_limits(a.max, a.max_all)
        replies = load_replies(a.replies)
        comp = None
        if a.spec:
            inputs = {}
            for v in a.input:
                if "=" not in v:
                    raise Fault("--input %r is not NAME=PATH" % v)
                k, p = v.split("=", 1)
                inputs.setdefault(k, []).append(p)
            comp = completeness_runner(a.spec, inputs)
        batch = None
        if a.batch:
            try:
                batch = json.loads(Path(a.batch).read_text(encoding="utf-8"))
            except (OSError, ValueError):
                raise Fault("the batch cannot be read")
        result = run_gate(replies, a.require, limits, comp, a.reply_form, batch)
    except Fault as exc:
        print("refused: %s" % exc)
        return EXIT_FAULT
    print("smoke_gate: replies %d, clean %d" % (result["replies"], result["clean"]))
    for c in CATEGORIES:
        print("COUNT %s: %d (limit %d)" % (c, result["counts"][c], result["limits"][c]))
    print("%s: %d categories over" % (result["status"], len(result["over"])))
    if a.out:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(json.dumps(result, indent=1, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    return EXIT_PASS if result["status"] == "PASS" else EXIT_OVER


if __name__ == "__main__":
    sys.exit(main())
