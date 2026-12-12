#!/usr/bin/env python3
"""Record the smoke gate of one smoke launch (RULES rule 32), in the one place rp_launch.py reads.

    py -3.12 -X utf8 tools/runpod/rp_smoke.py LAUNCH_ID --replies FILE --require FIELD ... --spec SPEC.json
        --input NAME=PATH ... [--reply-form tier0|reason|rules|meaning [--batch B.json]]

--reply-form tier0 (D-1530): the replies are Tier 0 CHANGE:/REASON:/ANSWER: lines, read by the project's own Tier 0
reader (smoke_gate.py); no --require is needed then. --reply-form reason (D-1533) reads the reason job's replies
with that job's own reader against the batch the prompts were made from (--batch). --reply-form rules (D-1533)
reads the guideline rule writer's replies with tools/tier0_guidelines.py's own reply reader; it needs no batch. --reply-form meaning (D-1537) reads the meaning check's verdict rows with tools/tier0_meaning.py's own reader; it needs no batch. The record names the form (reply_form). smoke_limits is not touched.
Per form (G-20261212-2033 item 3, D-1553): the limits file's smoke_limits_by_form may allow a reply form some unreadable
replies, floor(replies * n / 10) for unreadable_per_10; only the category unreadable may be named. The record shows the
limits used (limits_used), the form (limits_form) and the form's entry (limits_by_form); rp_launch re-derives the same.

Runs tools/loop/smoke_gate.py's own gate, at the limits file's smoke_limits, with the rule 28 completeness spec, and
writes docs/loop/private/runpod/smoke/LAUNCH_ID.json: the counts, the launch id and the SHA-256 of the replies file.
Written once, only for a smoke launch that ended well and a replies file it wrote (normally the fetched items.jsonl,
whose lines must then be in smoke_gate.py's reply form); nothing is overwritten.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rp_core as core  # noqa: E402
import rp_launch as launcher  # noqa: E402
import rp_work as work  # noqa: E402


def gate():
    if str(core.LOOP) not in sys.path:
        sys.path.append(str(core.LOOP))
    import smoke_gate
    return smoke_gate


def from_run(ctx, launch_id, replies):
    """The replies are one of the files the launch's RESULT.json names."""
    return hashlib.sha256(replies.read_bytes()).hexdigest() in work.result_hashes(ctx, launch_id)


def record(ctx, launch_id, replies, required, completeness, form='json', batch=None):
    """completeness: a callable giving the number of red lines."""
    entry = core.view(ctx).get(launch_id)
    if entry is None or entry['intent'].get('kind') != 'smoke' or not launcher.ended_well(ctx, launch_id, entry):
        raise core.Refused('not a smoke launch that ended well')
    if not from_run(ctx, launch_id, Path(replies)):
        raise core.Refused('the replies file is not one this launch wrote')
    if not required and form == 'json':
        raise core.Refused('name the fields every reply must hold (--require)')
    out = ctx.dir / 'smoke' / (launch_id + '.json')
    if out.exists():
        raise core.Refused('this smoke launch has its record already')
    g, path = gate(), Path(replies).resolve()
    rows = g.load_replies(path)
    cfg = core.limits(ctx)
    allowed = core.smoke_allowance(cfg, form, len(rows), entry['intent'].get('command_head'))
    result = g.run_gate(rows, required, allowed, completeness, form, batch)
    result.update(launch_id=launch_id, limits_used=dict(result['limits']), limits_form=form,
                  limits_by_form=(cfg.get('smoke_limits_by_form') or {}).get(form), replies_file=str(path), required=sorted(required), completeness_run=True,
                  replies_sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=1, sort_keys=True) + '\n', encoding='utf-8', newline='\n')
    return result


def main(argv=None):
    ap = argparse.ArgumentParser(description='Record the smoke gate of one smoke launch')
    ap.add_argument('launch_id')
    ap.add_argument('--replies', required=True)
    ap.add_argument('--require', action='append', default=[])
    ap.add_argument('--spec', required=True)
    ap.add_argument('--input', action='append', default=[])
    ap.add_argument('--reply-form', choices=('json', 'tier0', 'reason', 'rules', 'meaning'), default='json')
    ap.add_argument('--batch', default=None)
    a = ap.parse_args(argv)
    inputs = {}
    for v in a.input:
        name, _, path = v.partition('=')
        inputs.setdefault(name, []).append(path)
    g = gate()
    try:
        result = record(core.Ctx(), a.launch_id, a.replies, a.require, g.completeness_runner(a.spec, inputs), a.reply_form,
                        json.loads(Path(a.batch).read_text(encoding='utf-8')) if a.batch else None)
    except (core.Refused, core.LedgerError, g.Fault, OSError, ValueError) as exc:
        print('refused: %s' % exc)
        return core.REFUSED
    print('%s: replies %d, clean %d, counts %s' % (result['status'], result['replies'], result['clean'],
                                                   json.dumps(result['counts'], sort_keys=True)))
    return core.OK if result['status'] == 'PASS' else core.REFUSED


if __name__ == '__main__':
    sys.exit(main())
