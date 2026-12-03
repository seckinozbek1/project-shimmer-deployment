#!/usr/bin/env python3
"""Unpaid replay of the position checks (D-1245, 'new Shimmer'; benchmark/baselines/neg_position_checks.py fixes 2 to
5) over saved advice replies: no model, no score, no answer key. Each retry the runner would ask (D-1249) is counted as "would retry" and
nothing comes back, so the entry is then dropped as a run whose retry failed would drop it. Reads a light run's staged prompts files
(<root>/staged/<chunk>/b1/replay_prompts.json, the items as the arms were shown them) and the handed-over pass folders
(<root>/ev/<chunk>/pass: replay_measurement.json and audit/model_replies), takes each advice reply of the named group
as the pass recorded it and, for the system advice, the internal check's answer per proposal (each audit prompt
rendered again from the reply and held to the SHA-256 the pass recorded), runs neg_position_checks.apply and writes
counts only: per rule the answers changed, and the claims dropped, quotes refilled, bases set to inferred, JSON
repaired and the rest. Never a reply text, a label, an item id or a figure against a key.

    py -3.12 -X utf8 tools/neg_position_replay.py --root <NEG_ATT3_LIGHT> --chunks smoke,c3,c4,c5,c6 --out <counts.json>
Exit 0 written, 2 refused (a pass not of its prompts file, an audit prompt not the rendering of its reply, an output
inside the repository).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for _p in (str(ROOT / "scripts"), str(ROOT / "benchmark" / "baselines")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import neg_advisor as na  # noqa: E402
import neg_position_checks as npc  # noqa: E402
import reply_records  # noqa: E402

SCHEMA = "neg-position-replay-v1"


def _sha_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def chunk_rows(root, chunk, group):
    """[(text, item, audit)] of one chunk's prompts of `group`, read from the pass as it recorded them."""
    prompts_path = Path(root) / "staged" / chunk / "b1" / "replay_prompts.json"
    pass_dir = Path(root) / "ev" / chunk / "pass"
    value = json.loads(prompts_path.read_text(encoding="utf-8"))
    measurement = json.loads((pass_dir / na.MEASUREMENT_FILE).read_text(encoding="utf-8"))
    if measurement.get("schema") != na.MEASUREMENT_SCHEMA or measurement.get("prompts_sha256") != _sha_file(prompts_path):
        raise ValueError("refused: the pass of %s is not a pass of its prompts file" % chunk)
    config = value["config"]
    records = {r.get("call_id"): r for r in reply_records.records(pass_dir / "audit" / "model_replies")}
    by_id = {row["prompt_id"]: row for row in measurement.get("rows") or []}
    out = []
    for p in value["prompts"]:
        if p["group"] != group or p["form"] != "advice":
            continue
        row = by_id.get(p["prompt_id"]) or {}
        text = na.recorded_text(records.get(row.get("call_id")) or {}, config, "advice")
        audit = None
        if group == "system_advice":
            audit = {}
            for d in na.audit_prompts(config, p, text):
                ran = by_id.get(d["prompt_id"])
                if ran is None:
                    audit[d["proposal_id"]] = None
                    continue
                if ran.get("user_sha256") != d["user_sha256"]:
                    raise ValueError("refused: an audit prompt of %s is not the rendering of its reply" % chunk)
                said = na.recorded_text(records.get(ran.get("call_id")) or {}, config, "audit")
                audit[d["proposal_id"]] = na.parse_audit(said, config)
        out.append((text, p["item"], audit))
    return out


def replay(root, chunks, group):
    counts, changed, flags = Counter(), Counter(), Counter()
    totals = Counter()
    for chunk in chunks:
        for text, item, audit in chunk_rows(root, chunk, group):
            totals["answers"] += 1
            totals["proposals_in_items"] += len(npc.proposals_of(item))
            if text is None:
                totals["no_reply"] += 1
            before = na.parse_advice(text, item)
            if before is None:
                totals["not_parsed_before"] += 1
            else:
                totals["entries_before"] += len(before["proposals"])
            if audit:
                totals["audited_entries"] += len(audit)
                totals["audit_unsupported"] += sum(1 for v in audit.values() if v == "unsupported")
            asked = []

            def would_retry(kind, detail, asked=asked):
                # D-1249: the runner's retry, counted as "would retry"; no model call, so nothing comes back
                asked.append(kind)
                return None
            reply, report = npc.apply(text, item, audit=audit, ask_again=would_retry)
            totals["would_retry_json_answers"] += int("json" in asked)
            totals["would_retry_unsupported_answers"] += int("unsupported" in asked)
            totals["would_retry_unsupported_entries"] += asked.count("unsupported")
            # Review B fix 3: the calls beyond the one advice call: each retry, and one re-audit per retried entry
            # (a JSON retry's re-audits depend on the reply it would write, so only the retry itself is counted here)
            totals["would_extra_calls"] += int("json" in asked) + int("unsupported" in asked) + asked.count("unsupported")
            if reply is not None:
                totals["entries_after"] += len(reply["proposals"])
            counts.update({k: v for k, v in report["counts"].items() if v})
            if report.get("changed"):
                totals["answers_changed"] += 1
            for rule, hit in npc.rules_changed(report["counts"]).items():
                changed[rule] += int(hit)
            flags.update(f["rule"] for f in report["flags"])
    return {"schema": SCHEMA, "group": group, "chunks": list(chunks), "totals": dict(sorted(totals.items())),
            "answers_changed_by_rule": {r: changed[r] for r in npc.RULES},
            "counts": {k: counts[k] for k in npc.COUNTS}, "flags_by_rule": dict(sorted(flags.items())),
            "reads": "counts only: no reply text, label, item id or score; no key read; no model, no retry"}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], allow_abbrev=False)
    ap.add_argument("--root", required=True, type=Path)
    ap.add_argument("--chunks", required=True)
    ap.add_argument("--group", default="system_advice", choices=("system_advice", "b1"))
    ap.add_argument("--out", required=True, type=Path)
    a = ap.parse_args(argv)
    try:
        out = na.outside_repository(a.out)
        result = replay(a.root, [c for c in a.chunks.split(",") if c], a.group)
    except ValueError as exc:
        print(str(exc))
        return 2
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=1, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: result[k] for k in ("totals", "answers_changed_by_rule", "counts", "flags_by_rule")}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
