#!/usr/bin/env python3
"""The pod's side of the reasons for the planted-fault training pairs (rp_reason.py is the laptop's).

pod_tier0.py's run with another model: the same machine checks and pinned packages; instead of the pin's models, the
reason model of config/output_quality_ogl.json, its files those config/tier0_jury.json pins, each held to its SHA-256.
No adapter of ours is needed or sent. Standard library only.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import pod_tier0 as t0  # noqa: E402


def reason_model():
    """{model_id, revision, files} of the declared reason model, its files from the pinned list it names."""
    r = t0.lr.read(HERE.parents[1] / 'config' / 'output_quality_ogl.json')['reason']
    held = t0.lr.read(HERE.parents[1] / r['files_from'])
    pinned = held['jurors'] + held.get('retired', [])
    m = next((j for j in pinned if j['model_id'] == r['model_id'] and j['revision'] == r['revision']), None)
    if m is None:
        raise SystemExit("the reason model's files are not pinned")
    return {'name': 'reason', 'model_id': m['model_id'], 'revision': m['revision'], 'files': m['files']}


def view(pin):
    """The pin with the reason model in place of its models: its packages, and that model's files."""
    members = {n: v for n, v in pin['assets']['members'].items() if n.startswith('wheels/')}
    m = reason_model()
    base = 'hf_cache/hub/models--' + m['model_id'].replace('/', '--')
    members[base + '/refs/main'] = {'bytes': len(m['revision']), 'sha256': t0.lr.sha_bytes(m['revision'].encode('ascii'))}
    members.update({'%s/snapshots/%s/%s' % (base, m['revision'], n): v for n, v in m['files'].items()})
    return dict(pin, models=[m], assets=dict(pin['assets'], members=members))


def main(argv=None, **more):
    """pod_tier0's run with this job's ask script and view; `--first N` (argv, default sys.argv[1:]) asks only the first N
    prompts, with pod_tier0's why on every failed end and its time floor."""
    return t0.main(script='reason_ask.py', view=view, adapters=False, argv=argv, **more)


if __name__ == '__main__':
    sys.exit(main())
