#!/usr/bin/env python3
"""Pre-scoring completeness check (rule 28 of docs/loop/RULES_20261201.md, G-20261203-1324; rule 29 beside it).

Runs inside every scoring runner before any figure. One generic checker, driven by a small declarative spec per
measurement (tools/loop/score_completeness_specs/*.json). It proves, on the records alone and with no model:

  LOG     every arm has a raw record for every item it is expected to answer (answer, labels, quotes, the check
          decisions), each record carries the fields the spec requires, no item twice; a linked per-call reply
          record exists for every answer (and for every retry the pass asked); an entry a check dropped can be
          given back from the raw reply records (the dev36 line (f) case, "raw_entry_missing").
  METRIC  every measure the prereg names, side measures included, has its inputs in at least one record of
          EVERY arm (declared for all arms by the same rule, or the asymmetry carries its reason); a measure that
          would give no figure for an arm is a red line with its cause.
  TRACE   per-arm counts of the items each check dropped or changed (quote-check drops, inferred-label deletions,
          audit drops, refusals), from the records' own fields or a declared report file; a counter whose source
          is absent from every record is a red line (the figure could not be traced).
  TEXT    rule 29: every arm's output is kept as full text per item (a text field, a linked reply record's text,
          or for a composed arm the texts of the arms it is composed from). A spec says whether rule 29 is
          enforced (red line) or reported (counted, not red) while the rule is not yet in force.

Output is counts only: never an item id, a label, a quote or any text. Exit 0 complete, 3 incomplete (the red lines
printed, nothing may be reported), 2 a spec or call fault.

    py -3.12 -X utf8 tools/loop/score_completeness.py --spec tools/loop/score_completeness_specs/dev36.json
        --input set=SET_DIR --input new=A_d01.json --input new=A_d02.json --input new_pass=PASS_d01 ...
        [--absent ARM=IDS.json] [--out RESULT.json]

As a module, a scoring runner calls require(spec_path, inputs, absent) before it computes any figure; it raises
Incomplete (with the red lines) and the runner stops with nothing written.

Spec (schema "score-completeness-spec-v1"):
  name, prereg, rule29 ("enforce" | "report"), items {input, kind, ...}, arms {ARM: {...}}, measures [...],
  report_counts [...]. Item sources (kind): "dir_names" (subfolder names of <input>/<subdir>), "json_path" (a path
  with [] list steps, e.g. "prompts[].item_id"), "jsonl_field" (field of each JSON line), "json_list" (a bare list).
  An arm: records {layout "json_rows" | "jsonl_rows" | "glob_files", input, rows_key, pattern, where, item_field},
  optional items (its own expected item source), required [field paths], text {field | calls | derived_from |
  none}, calls {...} (linked per-call reply records), restore [...], drops [...], optional_reason.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

SCHEMA = "score-completeness-spec-v1"
RESULT_SCHEMA = "score-completeness-result-v1"
MISSING = object()
EXIT_COMPLETE, EXIT_FAULT, EXIT_INCOMPLETE = 0, 2, 3


class SpecFault(Exception):
    """The spec or the call is wrong (exit 2): nothing was checked."""


class Incomplete(Exception):
    """The records are not complete (exit 3); .result holds the counts and red lines."""

    def __init__(self, result):
        super().__init__("%d red lines" % len(result["red_lines"]))
        self.result = result


# ---------------------------------------------------------------------------- paths and reading

def get(obj, path):
    """The value at a dotted path, or MISSING. A key that exists with null counts as present."""
    if path in ("", "."):
        return obj
    cur = obj
    for seg in path.split("."):
        if isinstance(cur, dict) and seg in cur:
            cur = cur[seg]
        else:
            return MISSING
    return cur


def walk(obj, path):
    """Every value at a path whose steps may end in [] (a list expanded)."""
    vals = [obj]
    for seg in path.split("."):
        expand = seg.endswith("[]")
        key = seg[:-2] if expand else seg
        nxt = []
        for v in vals:
            if key:
                v = v.get(key, MISSING) if isinstance(v, dict) else MISSING
            if v is MISSING:
                continue
            if expand:
                nxt.extend(v if isinstance(v, list) else [])
            else:
                nxt.append(v)
        vals = nxt
    return vals


def matches(row, where):
    return isinstance(row, dict) and all(get(row, k) == v for k, v in (where or {}).items())


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def read_jsonl(path):
    out = []
    for line in Path(path).read_text(encoding="utf-8-sig").splitlines():
        if line.strip():
            out.append(json.loads(line))
    return out


def loose_json(text):
    """A reply text read as JSON in form only: whole, else from its first { to its last }; None otherwise."""
    if not isinstance(text, str):
        return None
    for cand in (text, text[text.find("{"): text.rfind("}") + 1] if "{" in text else ""):
        try:
            v = json.loads(cand)
            if isinstance(v, dict):
                return v
        except ValueError:
            continue
    return None


def paths_of(inputs, name, need=True):
    got = inputs.get(name) or []
    if need and not got:
        raise SpecFault("input %s is not given (--input %s=PATH)" % (name, name))
    return [Path(p) for p in got]


def item_ids(src, inputs):
    """The expected item ids from a declared source (never printed)."""
    kind, ids = src.get("kind"), []
    for p in paths_of(inputs, src["input"]):
        if not p.exists():
            raise SpecFault("item source %s: a path does not exist" % src["input"])
        if kind == "dir_names":
            base = p / src.get("subdir", "")
            ids += sorted(d.name for d in base.iterdir() if d.is_dir())
        elif kind == "json_path":
            ids += [v for v in walk(read_json(p), src["path"]) if isinstance(v, str)]
        elif kind == "jsonl_field":
            ids += [r.get(src["field"]) for r in read_jsonl(p) if isinstance(r, dict) and isinstance(r.get(src["field"]), str)]
        elif kind == "json_list":
            ids += [v for v in read_json(p) if isinstance(v, str)]
        else:
            raise SpecFault("unknown item source kind %r" % kind)
    out = sorted(set(ids))
    if src.get("expect_count") is not None and len(out) != src["expect_count"]:
        raise SpecFault("item source %s gives %d items, the spec expects %d" % (src["input"], len(out),
                                                                              src["expect_count"]))
    return out


def arm_records(arm, rec_spec, inputs, faults):
    """{item id: [records]} of one arm from its declared layout; unreadable files counted in faults."""
    layout, by = rec_spec.get("layout"), {}
    field = rec_spec.get("item_field", "item_id")
    rows = []
    for p in paths_of(inputs, rec_spec["input"]):
        try:
            if layout == "json_rows":
                value = read_json(p)
                got = walk(value, rec_spec["rows_key"] + "[]") if rec_spec.get("rows_key") else (
                    value if isinstance(value, list) else [])
                rows += got
            elif layout == "jsonl_rows":
                rows += read_jsonl(p)
            elif layout == "glob_files":
                for f in sorted(p.glob(rec_spec["pattern"])):
                    try:
                        rows.append(read_json(f))
                    except (OSError, ValueError):
                        faults["record_file_unreadable"] += 1
            else:
                raise SpecFault("arm %s: unknown records layout %r" % (arm, layout))
        except (OSError, ValueError):
            faults["records_file_unreadable"] += 1
    for r in rows:
        if not matches(r, rec_spec.get("where")):
            continue
        i = r.get(field)
        if not isinstance(i, str):
            faults["record_without_item_id"] += 1
            continue
        by.setdefault(i, []).append(r)
    return by


# ---------------------------------------------------------------------------- linked per-call records

class Calls:
    """The pass folders of one arm: measurement rows by key and reply records by call_id."""

    def __init__(self, spec, inputs, faults):
        self.spec, self.rows, self.records = spec, {}, {}
        for folder in paths_of(inputs, spec["input"]):
            try:
                m = read_json(folder / spec.get("measurement", "replay_measurement.json"))
            except (OSError, ValueError):
                faults["measurement_unreadable"] += 1
                continue
            for r in walk(m, spec.get("rows_key", "rows") + "[]"):
                if isinstance(r, dict) and isinstance(r.get(spec.get("row_key", "prompt_id")), str):
                    self.rows[r[spec.get("row_key", "prompt_id")]] = r
            for sub in spec.get("record_dirs", ["audit/model_replies"]):
                d = folder / sub
                for p in (sorted(d.glob("*.json")) if d.is_dir() else []):
                    try:
                        rec = read_json(p)
                    except (OSError, ValueError):
                        faults["reply_record_unreadable"] += 1
                        continue
                    if not isinstance(rec, dict) or not rec.get("call_id"):
                        faults["reply_record_without_call_id"] += 1
                        continue
                    self.records[rec["call_id"]] = rec

    def key(self, item, record):
        k = self.spec["key"]
        if k.startswith("field:"):
            v = get(record, k[len("field:"):])
            return v if isinstance(v, str) else None
        if k.startswith("template:"):
            return k[len("template:"):].replace("{item}", item)
        raise SpecFault("calls key %r is neither field: nor template:" % k)

    def text(self, key):
        """(text, None) or (None, reason) for the call of one measurement key."""
        row = self.rows.get(key)
        if row is None:
            return None, "no_measurement_row"
        rec = self.records.get(row.get("call_id"))
        if rec is None:
            return None, "no_reply_record"
        if not rec.get(self.spec.get("ok_field", "backend_ok")):
            return None, "backend_not_ok"
        t = get(rec, self.spec.get("text_path", "reply.text"))
        if not isinstance(t, str) or not t.strip():
            return None, "reply_text_missing"
        return t, None

    def raw_entries(self, key, raw_list, raw_id):
        """{entry id: entry} the model wrote, over the declared chain (replace, then update)."""
        out = {}
        for step in self.spec.get("chain") or [{"suffix": "", "mode": "replace"}]:
            k = key + step.get("suffix", "")
            if step.get("suffix") and k not in self.rows:
                continue
            t, _why = self.text(k)
            v = loose_json(t)
            got = {e[raw_id]: e for e in (v or {}).get(raw_list) or [] if isinstance(e, dict)
                   and isinstance(e.get(raw_id), str)} if isinstance((v or {}).get(raw_list), list) else {}
            if step.get("mode", "replace") == "replace":
                out = got
            else:
                out.update(got)
        return out

    def retries_without_record(self, key):
        n = 0
        for step in self.spec.get("chain") or []:
            k = key + step.get("suffix", "")
            if step.get("suffix") and k in self.rows and self.text(k)[1] is not None:
                n += 1
        return n


# ---------------------------------------------------------------------------- the checks

def check_log(arm, a, expected, records, absent, calls, red, out):
    """LOG: one raw record per expected item, required fields, linked call records, restorable drops."""
    exp = set(expected) - absent
    have = set(records)
    missing = sorted(exp - have)
    dup = sum(1 for i in exp if len(records.get(i, [])) > 1)
    outside = len(have - set(expected))
    gaps = Counter()
    for i in sorted(exp & have):
        rec = records[i][0]
        for f in a.get("required") or []:
            if get(rec, f) is MISSING:
                gaps[f] += 1
    call_gaps, restore = Counter(), Counter()
    if calls is not None:
        for i in sorted(exp & have):
            key = calls.key(i, records[i][0])
            if key is None:
                call_gaps["no_call_key"] += 1
                continue
            _t, why = calls.text(key)
            if why:
                call_gaps[why] += 1
            n = calls.retries_without_record(key)
            if n:
                call_gaps["retry_record_missing"] += n
            for rs in a.get("restore") or []:
                restore.update(restorable(rs, records[i][0], calls, key))
    out.update(expected=len(exp), declared_absent=len(absent & set(expected)), records=len(exp & have),
               missing=len(missing), duplicate=dup, outside_set=outside, required_field_gaps=dict(sorted(gaps.items())),
               call_record_gaps=dict(sorted(call_gaps.items())), restore_gaps=dict(sorted(restore.items())))
    if missing:
        red.append("LOG %s: %d of %d items have no raw record" % (arm, len(missing), len(exp)))
    if dup:
        red.append("LOG %s: %d items have more than one record" % (arm, dup))
    if outside:
        red.append("LOG %s: %d records name an item outside the expected set" % (arm, outside))
    for f, n in sorted(gaps.items()):
        red.append("LOG %s: required field %s absent in %d records" % (arm, f, n))
    for why, n in sorted(call_gaps.items()):
        red.append("LOG %s: %d answers without their per-call reply record (%s)" % (arm, n, why))
    for why, n in sorted(restore.items()):
        red.append("LOG %s: %d dropped entries cannot be given back from the raw reply records (%s)" % (arm, n, why))


def restorable(rs, rec, calls, key):
    """Counts of the entries a check dropped (rs['list'] filtered by rs['where']) that the raw records do not hold."""
    c = Counter()
    present = get(rec, rs.get("skip_if_present_in", "")) if rs.get("skip_if_present_in") else {}
    present = present if isinstance(present, dict) else {}
    dropped = [e.get(rs["id_field"]) for e in (get(rec, rs["list"]) if isinstance(get(rec, rs["list"]), list) else [])
               if matches(e, rs.get("where"))]
    dropped = [d for d in dropped if isinstance(d, str) and d not in present]
    if not dropped:
        return c
    raw = calls.raw_entries(key, rs["raw_list"], rs["raw_id"])
    for d in dropped:
        if d not in raw:
            c[rs.get("name", "raw_entry_missing")] += 1
    return c


def check_text(arm, a, expected, records, absent, calls, kept_by_arm, enforce, red, amber, out):
    """TEXT (rule 29): the arm's full output kept per item."""
    t = a.get("text") or {"none": "no text source declared"}
    exp = sorted(set(expected) - absent)
    kept = set()
    if "none" in t:
        reason = t["none"]
    elif "field" in t:
        reason = None
        for i in exp:
            v = get((records.get(i) or [{}])[0], t["field"])
            if (isinstance(v, str) and v.strip()) or (isinstance(v, (dict, list)) and v):
                kept.add(i)
    elif "calls" in t:
        reason = None
        if calls is not None:
            for i in exp:
                rec = (records.get(i) or [None])[0]
                key = calls.key(i, rec) if rec is not None or calls.spec["key"].startswith("template:") else None
                if key and calls.text(key)[1] is None:
                    kept.add(i)
    elif "derived_from" in t:
        reason = None
        kept = set(exp)
        for other in t["derived_from"]:
            kept &= kept_by_arm.get(other, set())
    else:
        raise SpecFault("arm %s: text declares none of field, calls, derived_from, none" % arm)
    kept_by_arm[arm] = kept
    out["text_kept"] = "%d of %d" % (len(kept), len(exp))
    if len(kept) < len(exp):
        line = "TEXT %s: full text kept for %d of %d items%s" % (arm, len(kept), len(exp),
                                                                 " (%s)" % reason if reason else "")
        (red if enforce else amber).append(line + ("" if enforce else " [rule 29 reported, not yet enforced]"))


def check_measures(spec, arms, expected_by_arm, records_by_arm, absent_by_arm, inputs, red, out):
    """METRIC: every measure computable for every arm by the same rule."""
    all_arms = list(arms)
    for m in spec.get("measures") or []:
        name = m["name"]
        declared = all_arms if m.get("arms", "*") == "*" else list(m["arms"])
        if declared != all_arms and set(declared) != set(all_arms) and not m.get("arms_reason"):
            red.append("METRIC %s: declared for %d of %d arms with no reason (every arm by the same rule)"
                       % (name, len(declared), len(all_arms)))
        row = {}
        for need in m.get("needs_inputs") or []:
            if not [p for p in inputs.get(need) or [] if Path(p).exists()]:
                red.append("METRIC %s: no figure, its input %s is not supplied" % (name, need))
                row["input:" + need] = "missing"
        needs = m.get("needs") or {}
        for arm in declared:
            if arm not in arms:
                red.append("METRIC %s: names arm %s, which the spec does not declare" % (name, arm))
                continue
            if arm not in records_by_arm:
                row[arm] = "arm not supplied"
                continue
            paths = needs.get(arm, needs.get("*", []))
            exp = sorted(set(expected_by_arm[arm]) - absent_by_arm.get(arm, set()))
            ok = 0
            first_gap = Counter()
            for i in exp:
                rec = (records_by_arm[arm].get(i) or [None])[0]
                if rec is None:
                    first_gap["no record"] += 1
                    continue
                gone = [p for p in paths if get(rec, p) is MISSING]
                if gone:
                    first_gap[gone[0]] += 1
                else:
                    ok += 1
            row[arm] = "%d of %d" % (ok, len(exp))
            floor = m.get("min_items", 1)
            if ok < floor:
                cause = ", ".join("%s absent in %d" % kv for kv in sorted(first_gap.items())) or "no items"
                red.append("METRIC %s: no figure for arm %s (%d of %d items computable; %s)"
                           % (name, arm, ok, len(exp), cause))
        out[name] = row


def check_drops(arm, a, records, red, out):
    """TRACE: per-arm counts of items each check dropped or changed."""
    recs = [v[0] for v in records.values()]
    for d in a.get("drops") or []:
        kind, path, total, seen = d.get("kind"), d.get("path", ""), 0, 0
        parent = path.rsplit(".", 1)[0] if "." in path else ""
        for r in recs:
            src = get(r, parent) if parent else r
            if src is MISSING:
                continue
            seen += 1
            v = get(r, path)
            if kind == "sum":
                total += v if isinstance(v, (int, float)) and not isinstance(v, bool) else 0
            elif kind == "list_len":
                total += sum(1 for e in v if matches(e, d.get("where"))) if isinstance(v, list) else 0
            elif kind == "dict_len":
                total += len(v) if isinstance(v, dict) else 0
            elif kind == "rows_where":
                if "equals" in d:
                    total += v == d["equals"]
                elif "not_equals" in d:
                    total += v is not MISSING and v != d["not_equals"]
                elif d.get("not_type") == "object":
                    total += not isinstance(v, dict)
            else:
                raise SpecFault("arm %s: unknown drop kind %r" % (arm, kind))
        out[d["name"]] = total
        if recs and not seen:
            red.append("TRACE %s: counter %s cannot be traced (%s absent from every record)"
                       % (arm, d["name"], parent or path))


def check_report_counts(spec, inputs, red, out):
    """TRACE from a declared report file: every occurrence of a key path anywhere in it, summed."""
    for rc in spec.get("report_counts") or []:
        files = [Path(p) for p in inputs.get(rc["input"]) or []]
        label = "%s.%s" % (rc.get("arm", "all"), rc["name"])
        if not files or not all(f.is_file() for f in files):
            if rc.get("optional_reason") and not files:
                out[label] = "not supplied (%s)" % rc["optional_reason"]
                continue
            red.append("TRACE %s: report %s not supplied, counter %s cannot be traced" % (rc.get("arm", "all"),
                                                                                       rc["input"], rc["name"]))
            continue
        total, found = 0, 0
        for f in files:
            try:
                v = read_json(f)
            except (OSError, ValueError):
                red.append("TRACE: report %s unreadable" % rc["input"])
                continue
            for hit in find_all(v, rc["find"].split(".")):
                if isinstance(hit, (int, float)) and not isinstance(hit, bool):
                    total += hit
                    found += 1
        out[label] = total
        if not found:
            red.append("TRACE %s: counter %s absent from report %s" % (rc.get("arm", "all"), rc["name"], rc["input"]))


def find_all(value, steps):
    """Every value reached by the key steps starting at any depth."""
    hits = []
    if isinstance(value, dict):
        v = get(value, ".".join(steps))
        if v is not MISSING:
            hits.append(v)
        for sub in value.values():
            hits += find_all(sub, steps)
    elif isinstance(value, list):
        for sub in value:
            hits += find_all(sub, steps)
    return hits


# ---------------------------------------------------------------------------- the run

def check(spec, inputs, absent_files=None):
    """The completeness result (counts only) of one measurement's records under its spec."""
    if spec.get("schema") != SCHEMA:
        raise SpecFault("the spec is not a %s file" % SCHEMA)
    for k in ("name", "items", "arms"):
        if k not in spec:
            raise SpecFault("the spec has no %s" % k)
    enforce = spec.get("rule29", "enforce") == "enforce"
    expected_all = item_ids(spec["items"], inputs)
    red, amber, faults = [], [], Counter()
    result = {"schema": RESULT_SCHEMA, "spec": spec["name"], "items": len(expected_all), "arms": {}, "metric": {},
              "trace_reports": {}, "rule29": "enforced" if enforce else "reported"}
    absent = {}
    for arm, f in (absent_files or {}).items():
        if arm not in spec["arms"]:
            raise SpecFault("--absent names an arm the spec does not declare")
        ids = read_json(f)
        if not isinstance(ids, list):
            raise SpecFault("--absent file of %s is not a JSON list" % arm)
        absent[arm] = set(ids)
    expected_by, records_by, kept_by = {}, {}, {}
    for arm, a in spec["arms"].items():
        row = {}
        result["arms"][arm] = row
        if a.get("optional_reason") and not inputs.get(a["records"]["input"]):
            row["status"] = "not supplied (%s)" % a["optional_reason"]
            amber.append("ARM %s not supplied: %s" % (arm, a["optional_reason"]))
            continue
        expected = item_ids(a["items"], inputs) if a.get("items") else expected_all
        outside_set = len(set(expected) - set(expected_all))
        if outside_set:
            red.append("LOG %s: its own item source names %d items outside the measurement's set" % (arm, outside_set))
        ab = absent.get(arm, set())
        if ab - set(expected):
            red.append("LOG %s: the absent list names %d items outside its expected items" % (arm, len(ab - set(expected))))
        arm_faults = Counter()
        records = arm_records(arm, a["records"], inputs, arm_faults)
        calls = Calls(a["calls"], inputs, arm_faults) if a.get("calls") else None
        expected_by[arm], records_by[arm] = expected, records
        check_log(arm, a, expected, records, ab, calls, red, row)
        check_text(arm, a, expected, records, ab, calls, kept_by, enforce, red, amber, row)
        drops = {}
        check_drops(arm, a, records, red, drops)
        row["drops"] = drops
        row["read_faults"] = dict(sorted(arm_faults.items()))
        for why, n in sorted(arm_faults.items()):
            red.append("LOG %s: %d raw records or files could not be read (%s)" % (arm, n, why))
        faults.update(arm_faults)
    absent_by = {arm: absent.get(arm, set()) for arm in spec["arms"]}
    check_measures(spec, spec["arms"], expected_by, records_by, absent_by, inputs, red, result["metric"])
    check_report_counts(spec, inputs, red, result["trace_reports"])
    result["red_lines"], result["amber_lines"] = red, amber
    result["status"] = "complete" if not red else "incomplete"
    return result


def load_spec(path):
    try:
        return read_json(path)
    except (OSError, ValueError) as exc:
        raise SpecFault("the spec cannot be read: %s" % type(exc).__name__)


def require(spec_path, inputs, absent_files=None):
    """For a scoring runner: the result when complete; Incomplete (exit 3 for the runner) otherwise."""
    result = check(load_spec(spec_path), inputs, absent_files)
    if result["red_lines"]:
        raise Incomplete(result)
    return result


def summary(result):
    lines = ["score_completeness %s: items %d, rule 29 %s" % (result["spec"], result["items"], result["rule29"])]
    for arm, r in result["arms"].items():
        if "status" in r:
            lines.append("arm %s: %s" % (arm, r["status"]))
            continue
        lines.append("LOG %s: records %d of %d (declared absent %d, duplicate %d, outside %d); required gaps %s; call "
                     "record gaps %s; restore gaps %s; text kept %s; read faults %s"
                     % (arm, r["records"], r["expected"], r["declared_absent"], r["duplicate"], r["outside_set"],
                        json.dumps(r["required_field_gaps"]), json.dumps(r["call_record_gaps"]),
                        json.dumps(r["restore_gaps"]), r["text_kept"], json.dumps(r["read_faults"])))
        lines.append("TRACE %s: %s" % (arm, json.dumps(r["drops"], sort_keys=True)))
    for m, row in result["metric"].items():
        lines.append("METRIC %s: %s" % (m, json.dumps(row)))
    if result["trace_reports"]:
        lines.append("TRACE reports: %s" % json.dumps(result["trace_reports"], sort_keys=True))
    for line in result["amber_lines"]:
        lines.append("note: " + line)
    for line in result["red_lines"]:
        lines.append("RED: " + line)
    lines.append("%s: %d red lines" % (result["status"], len(result["red_lines"])))
    return lines


def parse_pairs(values, what):
    out = {}
    for v in values or []:
        if "=" not in v:
            raise SpecFault("%s %r is not NAME=PATH" % (what, v))
        k, p = v.split("=", 1)
        out.setdefault(k, []).append(p)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    ap.add_argument("--spec", required=True)
    ap.add_argument("--input", action="append", default=[], help="NAME=PATH, repeatable (several paths per name)")
    ap.add_argument("--absent", action="append", default=[], help="ARM=IDS.json, items declared never run for ARM")
    ap.add_argument("--out", default=None, help="write the counts-only result here (refused when it exists)")
    a = ap.parse_args(argv)
    try:
        inputs = parse_pairs(a.input, "--input")
        absent = {k: v[-1] for k, v in parse_pairs(a.absent, "--absent").items()}
        if a.out and Path(a.out).exists():
            raise SpecFault("the output exists already (nothing is overwritten)")
        result = check(load_spec(a.spec), inputs, absent)
    except SpecFault as exc:
        print("refused: %s" % exc)
        return EXIT_FAULT
    for line in summary(result):
        print(line)
    if a.out:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(json.dumps(result, indent=1, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    return EXIT_COMPLETE if result["status"] == "complete" else EXIT_INCOMPLETE


if __name__ == "__main__":
    sys.exit(main())
