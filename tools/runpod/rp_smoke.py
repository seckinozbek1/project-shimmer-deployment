#!/usr/bin/env python3
"""Record the smoke gate of one smoke launch (RULES rule 32), in the one place rp_launch.py reads.

    py -3.12 -X utf8 tools/runpod/rp_smoke.py LAUNCH_ID --replies FILE --require FIELD ... --spec SPEC.json
        --input NAME=PATH ...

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


def record(ctx, launch_id, replies, required, completeness):
    """completeness: a callable giving the number of red lines."""
    entry = core.view(ctx).get(launch_id)
    if entry is None or entry['intent'].get('kind') != 'smoke' or not launcher.ended_well(ctx, launch_id, entry):
        raise core.Refused('not a smoke launch that ended well')
    if not from_run(ctx, launch_id, Path(replies)):
        raise core.Refused('the replies file is not one this launch wrote')
    if not required:
        raise core.Refused('name the fields every reply must hold (--require)')
    out = ctx.dir / 'smoke' / (launch_id + '.json')
    if out.exists():
        raise core.Refused('this smoke launch has its record already')
    g, path = gate(), Path(replies).resolve()
    result = g.run_gate(g.load_replies(path), required, core.limits(ctx)['smoke_limits'], completeness)
    result.update(launch_id=launch_id, replies_file=str(path), required=sorted(required), completeness_run=True,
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
    a = ap.parse_args(argv)
    inputs = {}
    for v in a.input:
        name, _, path = v.partition('=')
        inputs.setdefault(name, []).append(path)
    g = gate()
    try:
        result = record(core.Ctx(), a.launch_id, a.replies, a.require, g.completeness_runner(a.spec, inputs))
    except (core.Refused, core.LedgerError, g.Fault, OSError) as exc:
        print('refused: %s' % exc)
        return core.REFUSED
    print('%s: replies %d, clean %d, counts %s' % (result['status'], result['replies'], result['clean'],
                                                   json.dumps(result['counts'], sort_keys=True)))
    return core.OK if result['status'] == 'PASS' else core.REFUSED


if __name__ == '__main__':
    sys.exit(main())
