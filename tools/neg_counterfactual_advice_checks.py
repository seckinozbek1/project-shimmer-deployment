#!/usr/bin/env python3
"""Fixture checks of the counterfactual step in the negotiation advice prompt (issue #312, D-1163), carried onto
the lead tip cfbe24fe (from cf312/build 6adabfbb). Python only, on the invented item of config/neg_reading_sample.json; no real item,
key or reply, no model, nothing launched. Temporary files only, outside the repository.

  1. off (the shipped config/neg_advisor_counterfactual.json, and a missing file): every advice prompt, the advice
     schema and parse_advice are byte for byte those of neg_advisor.py at the base commit (cfbe24fe, before the step); no prompt is marked;
  2. on (a fixture declaration naming system_advice): the system advice prompt carries the instruction once and still
     ends with the proposal-id checklist; the b1 prompt is unchanged; the schema asks if_rejected in every proposal
     entry; parse_advice keeps it (cut at 300 characters) only for a marked prompt and changes no other field;
  3. refusals: a wrong schema, a group outside b1 and system_advice, a renamed field, another cap, an instruction not
     naming the field, a non-boolean switch, and a named group under a method other than plain;
  4. wiring: a prompts file built by `build`, rebuilt by `rebuild`, read by `answers_from_texts` and `audit_prompts`,
     with the step on and off (the on file marks only system_advice prompts, its schema asks if_rejected, its answers
     keep the field; the off file is unmarked and its answers keep nothing);
  5. a missing declaration is off unread, an off or unparseable one never crashes an off run, a malformed one asking
     for the step is refused.
Off is held to pinned SHA-256 digests of the prompts and the plain schema (the bytes before the step), so the checks
need no git history and run in a snapshot clone.
Neutralised (each must fail, then restored and passing): the switch ignored (the step always on), the field read for
an unmarked prompt, and each wiring line removed in a copy of neg_advisor.py (build, rebuild, reader switch,
audit_prompts, schema_of).

    py -3.12 -X utf8 tools/neg_counterfactual_advice_checks.py
"""
from __future__ import annotations

import copy
import hashlib
import json
import sys
import tempfile
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for _p in (str(ROOT / "scripts"), str(ROOT / "tools"), str(ROOT / "benchmark" / "baselines")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import neg_advisor as na  # noqa: E402

# Bytes before the step (the lead tip cfbe24fe), on the invented item of config/neg_reading_sample.json: SHA-256 of the
# rendered advice prompt (b1 and system_advice render alike under the plain method) and schema_decoding.digest of the
# plain advice schema.
PROMPT_SHA = "6438a44de96bc135e590236fe4be010478db516635d909abef000230151d94d0"
SCHEMA_SHA = "7f71522929ce8dd1c557fd491f9419ef6dbf343bb89fe7220a97953aea991b3d"
GROUPS = ("b1", "system_advice")


def sample_item():
    import neg_reading_check as nrc
    sc = nrc.scorer()
    item, _key = sc.build_item(nrc.sample_build(nrc.load_sample(), sc))
    return item


def declaration(**changes):
    value = json.loads((ROOT / "config" / "neg_advisor_counterfactual.json").read_text(encoding="utf-8"))
    value.update(changes)
    return value


def write(tmp, name, value):
    p = Path(tmp) / name
    p.write_text(json.dumps(value), encoding="utf-8")
    return p


def refused(fn):
    try:
        fn()
    except ValueError:
        return True
    return False


REPLY_EXTRA = "x" * 500


def reply_for(item):
    entries = [{"id": pid, "conflict": "no_conflict", "stance": "accept", "reasons": [],
                "if_rejected": REPLY_EXTRA} for pid in na.proposal_ids_in_order(item)]
    return json.dumps({"proposals": entries, "trades": [], "approach": [], "alignment": [], "state": []})


def part_off(item, results):
    import schema_decoding
    c = na.load_config()
    same = all(hashlib.sha256(na.render_advice(c, item, na.method_of(c, g), g).encode("utf-8")).hexdigest() == PROMPT_SHA
               for g in GROUPS)
    results.append(("1.1 off: b1 and system_advice prompts hold the pinned SHA-256 of the bytes before the step", same))
    results.append(("1.2 off: the advice schema holds the pinned digest, marked or not (the mark is read only when set)",
                    schema_decoding.digest(na.advice_schema(item, na.PLAIN)) == SCHEMA_SHA
                    and schema_decoding.digest(na.schema_of({"form": "advice", "item": item})) == SCHEMA_SHA))
    text = reply_for(item)
    results.append(("1.3 off: parse_advice keeps no if_rejected",
                    na.parse_advice(text, item) == na.parse_advice(text, item, counterfactual=False)
                    and not any("if_rejected" in e for e in na.parse_advice(text, item)["proposals"].values())))
    results.append(("1.4 off: no group is on", not any(na.counterfactual_of(c, g) for g in GROUPS)))
    shipped = json.loads((ROOT / "config" / "neg_advisor_counterfactual.json").read_text(encoding="utf-8"))
    results.append(("1.6 the shipped declaration is whole and off", na.check_counterfactual(shipped)["enabled"] is False))


def part_on(item, tmp, results):
    c = na.load_config()
    saved = na.COUNTERFACTUAL_PATH
    try:
        na.COUNTERFACTUAL_PATH = Path(tmp) / "absent.json"
        off_sys = na.render_advice(c, item, na.method_of(c, "system_advice"), "system_advice")
        off_b1 = na.render_advice(c, item, na.method_of(c, "b1"), "b1")
        results.append(("1.5 a missing declaration is off", not na.counterfactual_of(c, "system_advice")))
        na.COUNTERFACTUAL_PATH = write(tmp, "on.json", declaration(enabled=True))
        instr = na.load_counterfactual()["instruction"]
        on_sys = na.render_advice(c, item, na.method_of(c, "system_advice"), "system_advice")
        on_b1 = na.render_advice(c, item, na.method_of(c, "b1"), "b1")
        results.append(("2.1 on: the system prompt carries the instruction once and ends with the checklist",
                        on_sys.count(instr) == 1 and on_sys.endswith(na.proposal_checklist(c, item))
                        and on_sys.replace("\n" + instr, "", 1) == off_sys))
        results.append(("2.2 on: the b1 prompt is unchanged", on_b1 == off_b1 and not na.counterfactual_of(c, "b1")))
        schema = na.schema_of({"form": "advice", "item": item, "counterfactual": True})
        entries = schema["keys"][0][1]["items"]
        results.append(("2.3 on: every proposal entry asks if_rejected, required, capped at 300",
                        all(["if_rejected", {"type": "string", "max_chars": 300}, True] in e["keys"] for e in entries)
                        and len(entries) == len(na.proposal_ids_in_order(item))))
        text = reply_for(item)
        marked = na.parse_advice(text, item, counterfactual=True)
        plain = na.parse_advice(text, item)
        kept = all(e.get("if_rejected") == REPLY_EXTRA[:300] for e in marked["proposals"].values())
        stripped = copy.deepcopy(marked)
        for e in stripped["proposals"].values():
            e.pop("if_rejected", None)
        results.append(("2.4 on: parse_advice keeps if_rejected cut at 300 for a marked prompt and changes nothing else",
                        kept and stripped == plain))
    finally:
        na.COUNTERFACTUAL_PATH = saved


def part_refusals(tmp, results):
    c = na.load_config()
    bad = [("3.1 wrong schema", declaration(schema="x")), ("3.2 a group outside b1 and system_advice",
           declaration(groups=["judge"])), ("3.3 renamed field", declaration(field="if_not")),
           ("3.4 another cap", declaration(max_chars=400)), ("3.5 instruction without the field",
           declaration(instruction="say what happens")), ("3.6 switch not boolean", declaration(enabled="yes"))]
    for name, value in bad:
        results.append((name + " is refused", refused(lambda v=value: na.check_counterfactual(v))))
    other = copy.deepcopy(c)
    for g in other["models"]:
        if g["group"] == "system_advice":
            g["method"] = na.REASON_FIRST
    results.append(("3.7 a named group under reason_first is refused",
                    refused(lambda: na.counterfactual_of(other, "system_advice", declaration(enabled=True)))))
    held = copy.deepcopy(c)
    for g in held["models"]:
        if g["group"] == "system_advice":
            g["position_checks"] = "on"
    results.append(("3.8 a named group with position_checks on is refused",
                    refused(lambda: na.counterfactual_of(held, "system_advice", declaration(enabled=True)))))


def part_declared(tmp, results):
    """5: absent is off unread; off or unparseable never crashes an off run; a malformed request is refused."""
    saved = na.COUNTERFACTUAL_PATH
    try:
        c = na.load_config()
        na.COUNTERFACTUAL_PATH = Path(tmp) / "absent.json"
        results.append(("5.1 an absent declaration is off", na.load_counterfactual() == {"enabled": False}
                        and not na.counterfactual_of(c, "system_advice")))
        for name, text, ok in (("5.2 malformed but enabled false is off", json.dumps(declaration(enabled=False, field="x")), True),
                               ("5.3 unparseable is off, no crash", "{not json", True),
                               ("5.4 not an object is off", "[1]", True),
                               ("5.5 malformed and asking for the step is refused", json.dumps(declaration(enabled=True, field="x")), False),
                               ("5.6 a non-boolean switch is a request and refused", json.dumps(declaration(enabled="yes")), False)):
            na.COUNTERFACTUAL_PATH = Path(tmp) / "m.json"
            na.COUNTERFACTUAL_PATH.write_text(text, encoding="utf-8")
            results.append((name, (not refused(lambda: na.counterfactual_of(c, "system_advice")) and
                                   not na.counterfactual_of(c, "system_advice")) if ok
                            else refused(lambda: na.counterfactual_of(c, "system_advice"))))
    finally:
        na.COUNTERFACTUAL_PATH = saved


def module_copy(old=None, new=None):
    """A copy of neg_advisor.py run from its own path, with one line replaced when `old` is given (a neutralised wiring)."""
    src = Path(na.__file__).read_text(encoding="utf-8")
    if old is not None:
        if src.count(old) != 1:
            raise ValueError("the line to neutralise is not found exactly once")
        src = src.replace(old, new)
    mod = types.ModuleType("neg_advisor_copy")
    mod.__file__ = na.__file__
    exec(compile(src, na.__file__, "exec"), mod.__dict__)
    return mod


def advice_texts(value):
    return {p["prompt_id"]: reply_for(p["item"]) for p in value["prompts"] if p["form"] == "advice"}


def has_field(schema):
    entries = schema["keys"][0][1]["items"]
    return bool(entries) and all(any(k[0] == "if_rejected" for k in e["keys"]) for e in entries)


def wiring(mod, tmp, results):
    """4: a built prompts file through build, rebuild, answers_from_texts and audit_prompts, step on and off, in `mod`."""
    import neg_advisor_checks as nac
    on_path, off_path = write(tmp, "on.json", declaration(enabled=True)), Path(tmp) / "absent.json"
    saved = mod.COUNTERFACTUAL_PATH
    try:
        with nac.setdir() as root:
            def built(path, name):
                mod.COUNTERFACTUAL_PATH = path
                out = Path(tmp) / name
                mod.build(root, "advice", ["b1", "system_advice"], out)
                return json.loads(out.read_text(encoding="utf-8")), out

            off, off_file = built(off_path, "prompts_off.json")
            on, on_file = built(on_path, "prompts_on.json")
            sysp = lambda v: [p for p in v["prompts"] if p["group"] == "system_advice"]
            b1p = lambda v: [p for p in v["prompts"] if p["group"] == "b1"]
            instr = declaration()["instruction"]
            results.append(("4.1 build off: no prompt marked, no instruction, no if_rejected in any schema",
                            sysp(off) and not any("counterfactual" in p or instr in p["user"] or has_field(mod.schema_of(p))
                                                  for p in off["prompts"])))
            results.append(("4.2 build on: every system_advice prompt marked, carries the instruction once, its schema asks if_rejected",
                            sysp(on) and all(p.get("counterfactual") is True and p["user"].count(instr) == 1
                                             and has_field(mod.schema_of(p)) for p in sysp(on))))
            results.append(("4.3 build on: b1 prompts unmarked and byte for byte the off file's",
                            b1p(on) and [p["user_sha256"] for p in b1p(on)] == [p["user_sha256"] for p in b1p(off)]
                            and not any("counterfactual" in p or has_field(mod.schema_of(p)) for p in b1p(on))))
            mod.COUNTERFACTUAL_PATH = on_path
            again = Path(tmp) / "again_on.json"
            mod.rebuild(on_file, again, config_path=mod.CONFIG_PATH)
            re_on = json.loads(again.read_text(encoding="utf-8"))
            results.append(("4.4 rebuild of the on file keeps the mark on the system_advice prompts alone and the same bytes",
                            all(p.get("counterfactual") is True for p in sysp(re_on)) and not any("counterfactual" in p for p in b1p(re_on))
                            and [p["user_sha256"] for p in re_on["prompts"]] == [p["user_sha256"] for p in on["prompts"]]))
            mod.COUNTERFACTUAL_PATH = off_path
            back = Path(tmp) / "back_off.json"
            mod.rebuild(off_file, back, config_path=mod.CONFIG_PATH)
            re_off = json.loads(back.read_text(encoding="utf-8"))
            results.append(("4.5 rebuild of the off file leaves every prompt unmarked and the same bytes",
                            not any("counterfactual" in p for p in re_off["prompts"])
                            and [p["user_sha256"] for p in re_off["prompts"]] == [p["user_sha256"] for p in off["prompts"]]))
            crossed = []
            for path, file in ((off_path, on_file), (on_path, off_file)):
                mod.COUNTERFACTUAL_PATH = path
                crossed.append(refused(lambda f=file: mod.load_prompts(f)))
            results.append(("4.8 a prompts file is refused when its marks do not match the switch read now (built on, read off; built off, read on)",
                            all(crossed)))
            mod.COUNTERFACTUAL_PATH = on_path
            results.append(("4.10 a build with the switch on and no group it names asked for stops (b1 alone)",
                            refused(lambda: mod.build(root, "advice", ["b1"], Path(tmp) / "b1_only.json"))))
            results.append(("4.9 a prompts file loads under the switch it was built under", all(mod.load_prompts(on_file) and True for _ in (0,))))
            mod.COUNTERFACTUAL_PATH = off_path
            mod.load_prompts(off_file)
            on_rows = mod.answers_from_texts(on, advice_texts(on))["rows"]
            off_rows = mod.answers_from_texts(off, advice_texts(off))["rows"]

            def kept(rows, group):
                return [all("if_rejected" in e for e in r["reply"]["proposals"].values()) and bool(r["reply"]["proposals"])
                        for r in rows if r["group"] == group and r.get("reply")]
            none = lambda rows: not any("if_rejected" in e for r in rows if r.get("reply") for e in r["reply"]["proposals"].values())
            results.append(("4.6 answers_from_texts keeps if_rejected for the marked system_advice reply only, nothing when off",
                            kept(on_rows, "system_advice") and all(kept(on_rows, "system_advice"))
                            and none([r for r in on_rows if r["group"] == "b1"]) and none(off_rows)))
            seen = []
            real = mod.parse_advice
            mod.parse_advice = lambda text, item, **kw: (seen.append(kw.get("counterfactual")), real(text, item, **kw))[1]
            try:
                p_on, p_off = sysp(on)[0], sysp(off)[0]
                mod.audit_prompts(on["config"], p_on, advice_texts(on)[p_on["prompt_id"]])
                mod.audit_prompts(off["config"], p_off, advice_texts(off)[p_off["prompt_id"]])
            finally:
                mod.parse_advice = real
            results.append(("4.7 audit_prompts reads a marked prompt with the step and an unmarked one without", seen == [True, False]))
    finally:
        mod.COUNTERFACTUAL_PATH = saved


WIRING_LINES = (
    ("build stops when on and none marked", "        require_marked(prompts)\n        audit = ", "        audit = "),
    ("build marks the prompt", 'prompt["counterfactual"] = True      # #312, D-1163: marked only when on', "pass"),
    ("rebuild marks the prompt", '            prompt["counterfactual"] = True\n        if arm is not None:',
     '            pass\n        if arm is not None:'),
    ("answers_from_texts reader switch", 'if p.get("counterfactual") is True:    # #312', "if False:    # #312"),
    ("audit_prompts reads the mark", 'counterfactual=prompt.get("counterfactual") is True) if reply is None', "counterfactual=False) if reply is None"),
    ("schema_of reads the mark", 'prompt.get("counterfactual") is True)\n            if prompt["form"] == "advice"',
     'False)\n            if prompt["form"] == "advice"'),
)


def run_all(item, tmp):
    results = []
    try:
        part_off(item, results)
        part_on(item, tmp, results)
        part_refusals(tmp, results)
        part_declared(tmp, results)
        wiring(na, tmp, results)
    except Exception as exc:  # a neutralised build may crash; a crash is a failure
        results.append(("raised %s: %s" % (type(exc).__name__, exc), False))
    return results


def wiring_passes(mod, tmp):
    results = []
    try:
        wiring(mod, tmp, results)
    except Exception as exc:
        return False
    return all(ok for _n, ok in results)


def main():
    item = sample_item()
    with tempfile.TemporaryDirectory() as tmp:
        results = run_all(item, tmp)
        for name, ok in results:
            print(("PASS " if ok else "FAIL ") + name)
        good = all(ok for _n, ok in results)
        # Neutralised: each must fail, then restored and passing.
        neutral = []
        original_of = na.counterfactual_of
        na.counterfactual_of = lambda config, group, declared=None: group == "system_advice"
        neutral.append(("the switch ignored", all(ok for _n, ok in run_all(item, tmp))))
        na.counterfactual_of = original_of
        original_parse = na.parse_advice
        na.parse_advice = lambda text, item, **kw: original_parse(text, item, counterfactual=True)
        neutral.append(("the field read for an unmarked prompt", all(ok for _n, ok in run_all(item, tmp))))
        na.parse_advice = original_parse
        for name, old, new in WIRING_LINES:
            neutral.append(("wiring line removed: " + name, wiring_passes(module_copy(old, new), tmp)))
        for name, passed in neutral:
            print(("NEUTRALISED FAILED (good) " if not passed else "NEUTRALISED STILL PASSED (bad) ") + name)
        restored = all(ok for _n, ok in run_all(item, tmp)) and wiring_passes(module_copy(), tmp)
        print("restored: " + ("PASS" if restored else "FAIL"))
        ok = good and not any(p for _n, p in neutral) and restored
        print("all checks ran clean" if ok else "CHECKS FAILED")
        return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
