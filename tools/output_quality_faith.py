#!/usr/bin/env python3
"""Does a change rest on the evidence its reason cites? The cited words are taken out of the input, or replaced, and the
model is asked again: does the mark change? The model is a callable handed in; this file calls no model of its own.

    run(output, model, replacements=None, max_calls=None) -> the cases of one output
    report([run(...), ...])                               -> each way's counts, apart

`model({"before": text, "inputs": {name: text}})` returns an output of tools/output_quality.py over exactly that text.

Evidence is a reason's `quotes`, or the words quoted in its text, found word for word in the input; every place they
stand in is perturbed, with the whole sentence where no change touches it. Four ways, each its own figure:
    removed / replaced                   the cited words go (replaced: by `replacements[quote]`, else FILLER)
    control_removed / control_replaced   an uncited sentence of the same source goes instead, the nearest in length
A mark that dies when the evidence goes AND when the control goes was fragile, not faithful, so neither is read alone.
The first call repeats the unchanged input: a mark the model does not write again is `unstable` and gets no case. A
reason that quotes only the words it changes cites itself: perturbing them proves nothing, so it is counted apart.
A mark is the `same` when a change of the same words stands at the place moved by the perturbation, `other` when another
change touches that place, `gone` otherwise.
"""
from __future__ import annotations

import re

import output_quality as oq
import sentence_split

FILLER = "(This passage is not available.)"
WAYS = ("removed", "replaced", "control_removed", "control_replaced")


def places(text, quote):
    """Every place the quote stands in, word for word."""
    words = quote.strip(" ,;:.").split()
    if not words:
        return []
    rule = r"(?<!\w)" + r"\s+".join(re.escape(w).replace("'", "['’]") for w in words) + r"(?!\w)"
    return [m.span() for m in re.finditer(rule, text)]


def sentences(text):
    cuts = sorted({0, len(text), *sentence_split.ends(text), *(m.end() for m in re.finditer(r"\n+", text))})
    out = []
    for a, b in zip(cuts, cuts[1:]):
        body = text[a:b]
        if body.strip():
            out.append((a + len(body) - len(body.lstrip()), a + len(body.rstrip())))
    return out


def touches(span, change):
    a, b = span
    return a <= change["start"] <= b if change["start"] == change["end"] else a < change["end"] and change["start"] < b


def evidence_spans(text, quote, changes):
    """The spans to perturb, or None when one of them is the changed text itself."""
    out = []
    for span in places(text, quote):
        if any(touches(span, c) for c in changes):
            return None
        wide = next((s for s in sentences(text) if s[0] <= span[0] and span[1] <= s[1]), span)
        out.append(span if any(touches(wide, c) for c in changes) else wide)
    return sorted(set(out))


def control_span(text, taken, changes):
    """An uncited sentence no change touches, nearest in length to the evidence; None where there is none."""
    size = sum(b - a for a, b in taken) / len(taken)
    free = [s for s in sentences(text) if not any(a < s[1] and s[0] < b for a, b in taken)
            and not any(touches(s, c) for c in changes)]
    return min(free, key=lambda s: (abs(s[1] - s[0] - size), s)) if free else None


def perturbed(text, spans, put):
    out, at = "", 0
    for a, b in spans:
        out, at = out + text[at:a] + put, b
    return out + text[at:]


def moved(pos, spans, put):
    return pos + sum(len(put) - (b - a) for a, b in spans if b <= pos)


def verdict(output, change, start):
    for c in output["changes"]:
        if c["start"] == start and (c["old"], c["new"]) == (change["old"], change["new"]):
            return "same"
    here = {"start": start, "end": start + len(change["old"])}
    if any(oq.overlap(c, here) or touches((here["start"], here["end"]), c) for c in output["changes"] if c["start"] >= 0):
        return "other"
    return "gone"


def plan(output):
    """(cases, {change id: why it has none}): which sources to perturb for which change."""
    oq.check_output(output)
    sources = {"before": output["before"], **{"input:" + k: v for k, v in (output.get("inputs") or {}).items()}}
    cases, none = [], {}
    by_id = {c["id"]: c for c in output["changes"]}
    for r in output["reasons"]:
        for cid in r["changes"]:
            if cid not in by_id or by_id[cid]["start"] < 0:
                continue
            found = False
            for quote in dict.fromkeys((r.get("quotes") or []) + oq.quoted(r["text"])):
                spans = {}
                for name, text in sources.items():
                    got = evidence_spans(text, quote, output["changes"] if name == "before" else [])
                    if got is None:
                        none.setdefault(cid, "cites_itself")
                        spans = {}
                        break
                    if got:
                        spans[name] = got
                if not spans:
                    continue
                found = True
                control = {}
                for name, taken in spans.items():
                    c = control_span(sources[name], taken, output["changes"] if name == "before" else [])
                    if c:
                        control[name] = [c]
                cases.append({"reason": r["id"], "change": cid, "quote": quote, "spans": spans,
                              "control": control if len(control) == len(spans) else None})
            if not found:
                none.setdefault(cid, "no_evidence")
    used = {c["change"] for c in cases}
    return cases, {k: v for k, v in none.items() if k not in used}


def calls_needed(output):
    """The most model calls `run` makes for this output."""
    cases = plan(output)[0]
    return 1 + sum(4 if c["control"] else 2 for c in cases) if cases else 0


def run(output, model, replacements=None, max_calls=None):
    cases, none = plan(output)
    need = calls_needed(output)
    if max_calls is not None and need > max_calls:
        raise oq.Refused("%d model calls needed, over the limit of %d: none made" % (need, max_calls))
    sources = {"before": output["before"], **{"input:" + k: v for k, v in (output.get("inputs") or {}).items()}}
    asked = {}

    def ask(texts):
        key = tuple(sorted(texts.items()))
        if key not in asked:
            inp = {"before": texts["before"], "inputs": {k[6:]: v for k, v in texts.items() if k != "before"}}
            try:
                got = oq.check_output(model(inp))
                asked[key] = got if got["before"] == texts["before"] else None
            except Exception:  # noqa: BLE001 - a model's bad reply is a counted error, never a crash or a pass
                asked[key] = None
        return asked[key]

    by_id = {c["id"]: c for c in output["changes"]}
    rows = []
    base = ask(sources) if cases else None
    for case in cases:
        change = by_id[case["change"]]
        if base is None or verdict(base, change, change["start"]) != "same":
            none[case["change"]] = "base_error" if base is None else "unstable"
            continue
        row = {k: case[k] for k in ("reason", "change", "quote")}
        for way in WAYS:
            spans = case["control"] if way.startswith("control") else case["spans"]
            if spans is None:
                row[way] = "no_control"
                continue
            put = "" if way.endswith("removed") else \
                (replacements or {}).get(case["quote"], FILLER) if way == "replaced" else FILLER
            got = ask({n: perturbed(t, spans.get(n, []), put) for n, t in sources.items()})
            start = moved(change["start"], spans.get("before", []), put)
            row[way] = "error" if got is None else verdict(got, change, start)
        rows.append(row)
    return {"id": output["id"], "cases": rows, "no_case": none, "calls": len(asked)}


def report(runs):
    """Each way apart: how often the mark was the same, another, or gone. `changed_share` is over the answered cases."""
    out = {"outputs": len(runs), "calls": sum(r["calls"] for r in runs), "no_case": {}, "ways": {}}
    for r in runs:
        for why in r["no_case"].values():
            out["no_case"][why] = out["no_case"].get(why, 0) + 1
    for way in WAYS:
        got = [row[way] for r in runs for row in r["cases"]]
        n = {k: got.count(k) for k in ("same", "other", "gone", "error", "no_control")}
        answered = n["same"] + n["other"] + n["gone"]
        out["ways"][way] = dict(n, answered=answered, changed_share=(n["other"] + n["gone"]) / answered if answered else None)
    return out
