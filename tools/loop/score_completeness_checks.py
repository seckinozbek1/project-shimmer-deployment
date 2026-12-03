#!/usr/bin/env python3
"""Proofs of tools/loop/score_completeness.py (rule 28: log, metric, trace before any figure; rule 29: full text).

On invented fixtures shaped like the three measurements' records (no real reply, prompt, key or item is opened):
dev36 (neg_advisor answers rows with position_checks, pass folders with replay_measurement.json, audit and
position_retries reply records, attempt 3 local and prompts files, cloud answers), ContraDoc n41 (rows_capture and
cloud rows JSON lines, a quote_read report) and causal (judge B1 label files, answers_<set>.json, pass folders, the
composed rows and counts), each checked under its shipped spec in tools/loop/score_completeness_specs/.

  complete         each of the three complete fixtures passes (status complete, exit 0); ContraDoc's rule 29 lines
                   are notes (4 arms), not red, while its spec reports rule 29
  missing_record   one cloud raw record removed: "LOG cloud: 1 of 36 items have no raw record"
  missing_field    position_checks.counts removed from one new Shimmer record: the required-field red line
  measure_input    reply.proposals removed from every B1 reply: "METRIC a_M1_sym: no figure for arm B1"
  raw_entry        an unsupported drop whose raw reply records lack the entry: "(raw_entry_missing)"; the same drop
                   given back by the unsupported retry's record passes (the chain)
  call_record      one per-call reply record file deleted: "(no_reply_record)" and TEXT below 36 of 36
  trace            the drop counters add up (quotes refilled, unsupported drops, relabels); a quote report not
                   supplied is a TRACE red line; causal: an E record removed is a LOG red line
  absent           a declared never-run list is counted, not red; an absent id outside the set is red
  no_ids           no item id reaches the printed lines or the result file
  cli              exit 0 complete, 3 incomplete, 2 for a bad spec

Each is run as built, with one line of the module neutralised (must fail), restored and run again (passes).
    py -3.12 -X utf8 tools/loop/score_completeness_checks.py
"""
from __future__ import annotations

import contextlib
import copy
import io
import json
import shutil
import sys
import tempfile
import types
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "score_completeness.py"
SPECS = HERE / "score_completeness_specs"
IDS36 = ["fx-%02d" % k for k in range(36)]
P26 = IDS36[:26]


def load(patch=None):
    text = SOURCE.read_text(encoding="utf-8")
    if patch:
        old, new = patch
        if text.count(old) != 1:
            raise AssertionError("neutralisation anchor not found once: %r" % old[:60])
        text = text.replace(old, new)
    m = types.ModuleType("score_completeness_under_test")
    m.__file__ = str(SOURCE)
    exec(compile(text, str(SOURCE), "exec"), m.__dict__)
    return m


def wj(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value), encoding="utf-8")
    return path


def wl(path, rows):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    return path


def spec(name):
    return json.loads((SPECS / (name + ".json")).read_text(encoding="utf-8"))


# ---------------------------------------------------------------------------- dev36 fixture

def advice(i):
    return {"proposals": {"P-1": {"conflict": "conflict", "stance": "accept", "basis_quote": "invented words",
                                  "reasons": ["POS-1"]},
                          "P-2": {"conflict": "no_conflict", "stance": "reject"}}}


def dev36(t, raw_lacks=None, retry_gives=None):
    """inputs of a complete dev36 fixture; raw_lacks: an item whose raw reply lacks the dropped entry P-3;
    retry_gives: such an item whose unsupported retry gives it back."""
    t = Path(t)
    for i in IDS36:
        (t / "set" / "build" / i).mkdir(parents=True)
    inputs = {"set": [str(t / "set")], "new": [], "new_pass": [], "att3_local": [], "att3_prompts": [], "cloud": []}
    for k, chunk in enumerate((IDS36[:18], IDS36[18:])):
        folder = t / ("pass%d" % k)
        rows, mrows = [], []
        for i in chunk:
            pid = "p-" + i
            rows.append({"prompt_id": pid, "group": "system_advice", "form": "advice", "item_id": i, "reply": advice(i),
                         "position_checks": {"counts": {"quotes_refilled": 1, "conflict_set_not_stated": 0},
                                             "extra_calls": 2, "conflict_model": {"P-1": "no_conflict"},
                                             "flags": [{"rule": "unsupported", "proposal": "P-3"}]}})
            raw = [{"id": "P-1"}, {"id": "P-2"}] + ([] if i in (raw_lacks, retry_gives) else [{"id": "P-3"}])
            mrows.append({"prompt_id": pid, "form": "advice", "group": "system_advice", "call_id": "c-" + pid})
            wj(folder / "audit" / "model_replies" / ("c-%s.json" % pid),
               {"call_id": "c-" + pid, "backend_ok": True, "reply": {"text": "x " + json.dumps({"proposals": raw})}})
            if i == retry_gives:
                rid = pid + "-retry-unsupported"
                mrows.append({"prompt_id": rid, "form": "retry", "retry": "unsupported", "call_id": "c-" + rid,
                              "derived_from": pid})
                wj(folder / "position_retries" / "audit" / "model_replies" / ("c-%s.json" % rid),
                   {"call_id": "c-" + rid, "backend_ok": True,
                    "reply": {"text": json.dumps({"proposals": [{"id": "P-3"}]})}})
        wj(folder / "replay_measurement.json", {"prompts_sha256": "x", "rows": mrows})
        inputs["new"].append(str(wj(t / ("A_new%d.json" % k), {"schema": "s", "rows": rows})))
        inputs["new_pass"].append(str(folder))
    for k, chunk in enumerate((P26[:13], P26[13:])):
        inputs["att3_prompts"].append(str(wj(t / ("P3_%d.json" % k), {"prompts": [
            {"item_id": i, "group": g} for i in chunk for g in ("b1", "system_advice")]})))
        rows = []
        for i in chunk:
            rows.append({"prompt_id": "b" + i, "group": "b1", "form": "advice", "item_id": i, "reply": advice(i)})
            rows.append({"prompt_id": "s" + i, "group": "system_advice", "form": "advice", "item_id": i,
                         "reply": advice(i), "audit": {"P-1": "supported"}})
        inputs["att3_local"].append(str(wj(t / ("A3_%d.json" % k), {"rows": rows})))
    for k, part in enumerate((IDS36[:4], IDS36[4:])):
        inputs["cloud"].append(str(wj(t / ("C_%d.json" % k), {"rows": [
            {"prompt_id": "c" + i, "group": "b1", "form": "advice", "item_id": i, "reply": advice(i)} for i in part]})))
    return inputs


def edit_json(path, fn):
    v = json.loads(Path(path).read_text(encoding="utf-8"))
    fn(v)
    Path(path).write_text(json.dumps(v), encoding="utf-8")


# ---------------------------------------------------------------------------- ContraDoc and causal fixtures

CD14 = ["cd-%02d" % k for k in range(14)]


def contradoc(t):
    t = Path(t)
    local = [{"item_id": i, "arm": a, "reason": "correct" if k % 3 else "wrong", "reading": "np_cd_n41_14"}
             for k, i in enumerate(CD14) for a in ("a_shimmer", "c_fallback", "d_quote_fallback", "b_b1")]
    cloud = [{"item_id": i, "arm": "e_cloud", "outcome": "C" if k % 4 else "A", "benchmark": "np_cd_n41_14"}
             for k, i in enumerate(CD14)]
    return {"set_ids": [str(wj(t / "set.json", {"contradoc": [{"item_id": i, "document_id": "d" + i} for i in CD14]}))],
            "rows_local": [str(wl(t / "ROWS_LOCAL.jsonl", local))],
            "rows_cloud": [str(wl(t / "ROWS_CLOUD.jsonl", cloud))],
            "quote_report": [str(wj(t / "quote.json", {"sets": [{"quote_counts": {
                "rule2_applied": 3, "rule2_kept_shimmer": 1, "rule2_took_b1": 2, "final_unreadable": 0}}]}))],
            "b3_pairs_report": [str(wj(t / "pairs.json", {"documents_with_kept_pair": 5}))]}


Q = ["q-%02d" % k for k in range(10)]


def causal(t):
    t = Path(t)
    wj(t / "prompts.json", {"prompts": [{"prompt_id": "%s:%s" % (i, a), "item_id": i} for i in Q for a in ("b1", "fields")]})
    for arm, run in (("b1", "b1_run"), ("fields", "e_run")):
        rows = []
        for i in Q:
            call = "c-%s-%s" % (arm, i)
            rows.append({"prompt_id": "%s:%s" % (i, arm), "item_id": i, "arm": arm, "call_id": call})
            wj(t / run / "audit" / "model_replies" / (call + ".json"),
               {"call_id": call, "backend_ok": True, "reply": {"text": "invented reply"}})
        wj(t / run / "replay_measurement.json", {"rows": rows})
    for k, i in enumerate(Q):
        wj(t / "judge_b1" / "b1" / ("doc" + i) / "labels" / (i + ".json"),
           {"item_id": i, "label": "yes", "abstain": k == 0, "undecided": False, "parse_failure": None,
            "reason": "invented", "benchmark": "cladder"})
    wj(t / "judge_e" / "answers_cladder.json", {"items": [
        {"item_id": i, "answer": "yes", "refused": "no_quantity" if k == 1 else None, "parsed": True}
        for k, i in enumerate(Q)]})
    wj(t / "qs.json", {"rows": [{"item_id": i, "label": "yes"} for i in Q]})
    wj(t / "qs_counts.json", {"counts": {"rule2_applied": 2, "rule2_kept_shimmer": 1, "rule2_took_b1": 1,
                                         "final_unreadable": 0}})
    return {"prompts": [str(t / "prompts.json")], "judge_b1": [str(t / "judge_b1")], "b1_run": [str(t / "b1_run")],
            "judge_e": [str(t / "judge_e" / "answers_cladder.json")], "e_run": [str(t / "e_run")],
            "qs_rows": [str(t / "qs.json")], "quote_report": [str(t / "qs_counts.json")]}


# ---------------------------------------------------------------------------- proofs: observe and expect

def has(lines, text):
    return any(text in line for line in lines)


def observe_complete(m):
    with tempfile.TemporaryDirectory() as d:
        a = m.check(spec("dev36"), dev36(Path(d) / "a"))
        b = m.check(spec("contradoc_n41"), contradoc(Path(d) / "b"))
        c = m.check(spec("causal"), causal(Path(d) / "c"))
    return (a["status"], a["red_lines"], b["status"], b["red_lines"], len(b["amber_lines"]), c["status"], c["red_lines"])


def expected_complete():
    return ("complete", [], "complete", [], 4, "complete", [])


def observe_missing_record(m):
    with tempfile.TemporaryDirectory() as d:
        inp = dev36(d)
        edit_json(inp["cloud"][1], lambda v: v["rows"].pop(5))
        r = m.check(spec("dev36"), inp)
    return r["status"], has(r["red_lines"], "LOG cloud: 1 of 36 items have no raw record"), r["arms"]["cloud"]["missing"]


def expected_missing_record():
    return "incomplete", True, 1


def observe_missing_field(m):
    with tempfile.TemporaryDirectory() as d:
        inp = dev36(d)
        edit_json(inp["new"][0], lambda v: v["rows"][3]["position_checks"].pop("counts"))
        r = m.check(spec("dev36"), inp)
    return r["status"], has(r["red_lines"], "LOG new_shimmer: required field position_checks.counts absent in 1 records")


def expected_missing_field():
    return "incomplete", True


def observe_measure_input(m):
    with tempfile.TemporaryDirectory() as d:
        inp = dev36(d)
        for f in inp["att3_local"]:
            edit_json(f, lambda v: [r["reply"].pop("proposals") for r in v["rows"] if r["group"] == "b1"])
        r = m.check(spec("dev36"), inp)
    return (r["status"], has(r["red_lines"], "METRIC a_M1_sym: no figure for arm B1 (0 of 26 items computable"),
            r["metric"]["a_M1_sym"]["new_shimmer"])


def expected_measure_input():
    return "incomplete", True, "36 of 36"


def observe_raw_entry(m):
    with tempfile.TemporaryDirectory() as d:
        bad = m.check(spec("dev36"), dev36(Path(d) / "a", raw_lacks=IDS36[30]))
        good = m.check(spec("dev36"), dev36(Path(d) / "b", retry_gives=IDS36[30]))
    return (bad["status"], has(bad["red_lines"], "1 dropped entries cannot be given back from the raw reply records "
                                                 "(raw_entry_missing)"), good["status"])


def expected_raw_entry():
    return "incomplete", True, "complete"


def observe_call_record(m):
    with tempfile.TemporaryDirectory() as d:
        inp = dev36(d)
        (Path(inp["new_pass"][1]) / "audit" / "model_replies" / ("c-p-%s.json" % IDS36[20])).unlink()
        r = m.check(spec("dev36"), inp)
    return (r["status"], has(r["red_lines"], "LOG new_shimmer: 1 answers without their per-call reply record "
                                             "(no_reply_record)"), r["arms"]["new_shimmer"]["text_kept"])


def expected_call_record():
    return "incomplete", True, "35 of 36"


def observe_trace(m):
    with tempfile.TemporaryDirectory() as d:
        a = m.check(spec("dev36"), dev36(Path(d) / "a"))
        inp = contradoc(Path(d) / "b")
        inp.pop("quote_report")
        b = m.check(spec("contradoc_n41"), inp)
        cin = causal(Path(d) / "c")
        edit_json(cin["judge_e"][0], lambda v: v["items"].pop(0))
        c = m.check(spec("causal"), cin)
        c_ok = m.check(spec("causal"), causal(Path(d) / "c2"))
    dr = a["arms"]["new_shimmer"]["drops"]
    return ((dr["quotes_refilled_by_python"], dr["audit_drops_unsupported"], dr["labels_relabelled_by_python"]),
            has(b["red_lines"], "TRACE d_quote_fallback: report quote_report not supplied"),
            has(c["red_lines"], "LOG E: 1 of 10 items have no raw record"),
            c_ok["arms"]["E"]["drops"], c_ok["trace_reports"]["QS.rule2_took_b1"])


def expected_trace():
    return ((36, 36, 36), True, True, {"engine_refusals": 1, "fields_unparsed": 0}, 1)


def observe_absent(m):
    with tempfile.TemporaryDirectory() as d:
        inp = contradoc(Path(d))
        rows = [json.loads(x) for x in Path(inp["rows_cloud"][0]).read_text(encoding="utf-8").splitlines()]
        wl(inp["rows_cloud"][0], rows[1:])
        ok = m.check(spec("contradoc_n41"), inp, {"e_cloud": wj(Path(d) / "abs.json", [CD14[0]])})
        bad = m.check(spec("contradoc_n41"), inp, {"e_cloud": wj(Path(d) / "abs2.json", [CD14[0], "not-in-set"])})
    return ok["status"], ok["arms"]["e_cloud"]["declared_absent"], bad["status"], has(
        bad["red_lines"], "the absent list names 1 items outside")


def expected_absent():
    return "complete", 1, "incomplete", True


def observe_no_ids(m):
    with tempfile.TemporaryDirectory() as d:
        inp = dev36(Path(d) / "a", raw_lacks=IDS36[2])
        edit_json(inp["cloud"][1], lambda v: v["rows"].pop(5))
        r = m.check(spec("dev36"), inp)
        text = "\n".join(m.summary(r)) + json.dumps(r)
        c = m.check(spec("contradoc_n41"), contradoc(Path(d) / "b"))
        text += "\n".join(m.summary(c)) + json.dumps(c)
    return any(i in text for i in IDS36 + CD14), r["status"]


def expected_no_ids():
    return False, "incomplete"


def observe_cli(m):
    with tempfile.TemporaryDirectory() as d:
        inp = contradoc(Path(d))
        def args(skip=()):
            return ["--spec", str(SPECS / "contradoc_n41.json")] + [
                x for k, v in inp.items() if k not in skip for p in v for x in ("--input", "%s=%s" % (k, p))]
        with contextlib.redirect_stdout(io.StringIO()):
            ok = m.main(args() + ["--out", str(Path(d) / "res.json")])
            again = m.main(args() + ["--out", str(Path(d) / "res.json")])
            incomplete = m.main(args(skip=("quote_report",)))
            badspec = m.main(["--spec", str(wj(Path(d) / "bad.json", {"schema": "other"}))])
        written = json.loads((Path(d) / "res.json").read_text(encoding="utf-8"))["status"]
    return ok, again, incomplete, badspec, written


def expected_cli():
    return 0, 2, 3, 2, "complete"


PROOFS = ("complete", "missing_record", "missing_field", "measure_input", "raw_entry", "call_record", "trace",
          "absent", "no_ids", "cli")

NEUTRALISATIONS = {
    "missing-record red line": (('    if missing:\n        red.append("LOG %s: %d of %d items have no raw record"',
                                 '    if False:\n        red.append("LOG %s: %d of %d items have no raw record"'),
                                ("missing_record", "trace")),
    "required-field test": (("            if get(rec, f) is MISSING:\n                gaps[f] += 1",
                             "            if False:\n                gaps[f] += 1"), ("missing_field",)),
    "measure floor": (("            if ok < floor:", "            if False:"), ("measure_input",)),
    "raw entry restore": (("        if d not in raw:", "        if False:"), ("raw_entry",)),
    "call record gap": (("            if why:\n                call_gaps[why] += 1",
                         "            if False:\n                call_gaps[why] += 1"), ("call_record",)),
    "report counter red line": (('            red.append("TRACE %s: report %s not supplied',
                                 '            0 and red.append("TRACE %s: report %s not supplied'), ("trace", "cli")),
    "absent outside set": (('    if ab - set(expected):', '    if False:'), ("absent",)),
}


def caught(fn):
    try:
        return fn()
    except Exception as exc:  # a neutralised module may also fail by raising
        return "raised %s" % type(exc).__name__


def run():
    space = globals()
    try:
        m = load()
        first = {n: space["observe_" + n](m) for n in PROOFS}
        broken = {}
        for name, (patch, proofs) in NEUTRALISATIONS.items():
            nm = load(patch)
            broken[name] = {n: caught(lambda n=n: space["observe_" + n](nm)) for n in proofs}
        m = load()
        again = {n: space["observe_" + n](m) for n in PROOFS}
    except Exception as exc:
        return "FAIL", "%s %s" % (type(exc).__name__, str(exc)[:300])
    expected = {n: space["expected_" + n]() for n in PROOFS}
    for n in PROOFS:
        if first[n] != expected[n]:
            return "FAIL", "%s as built: %s" % (n, str(first[n])[:700])
        if again[n] != expected[n]:
            return "FAIL", "%s after restore: %s" % (n, str(again[n])[:400])
    for name, (_patch, proofs) in NEUTRALISATIONS.items():
        for n in proofs:
            if broken[name][n] == expected[n]:
                return "FAIL", "%s still passes when the %s is neutralised" % (n, name)
    return "PASS", ("%d proofs, %d neutralisations, fail, restore, pass, no model, invented records only: the three "
                    "shipped specs pass their complete fixtures; a missing raw record, a missing required field, a "
                    "measure input absent for one arm, a dropped entry the raw replies cannot give back "
                    "(raw_entry_missing), a missing per-call record and a missing quote report are named red lines; "
                    "drop counters add up; declared absences are counted; no item id is printed (%s)"
                    % (len(PROOFS), len(NEUTRALISATIONS), ", ".join(PROOFS)))


if __name__ == "__main__":
    status, detail = run()
    print("score_completeness", status, detail)
    sys.exit(0 if status == "PASS" else 1)
