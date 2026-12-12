#!/usr/bin/env python3
"""The pod's side of the issue 309 pilot (rp_diff.py is the laptop's): pod_jury.py's run with one model, the JUDGE agent's
(diff_ask.judge_juror: its pinned files from config/tier0_jury.json, each held to its SHA-256), asked diff_check's questions.
pod_entry.py starts it in the unpacked package. Standard library only here.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import pod_tier0 as t0  # noqa: E402
from diff_ask import judge_juror  # noqa: E402


def view(pin):
    """The pin with the one model in place of its models: its packages, and that model's files."""
    members = {n: v for n, v in pin['assets']['members'].items() if n.startswith('wheels/')}
    m = judge_juror()
    base = 'hf_cache/hub/models--' + m['model_id'].replace('/', '--')
    members[base + '/refs/main'] = {'bytes': len(m['revision']), 'sha256': t0.lr.sha_bytes(m['revision'].encode('ascii'))}
    members.update({'%s/snapshots/%s/%s' % (base, m['revision'], n): v for n, v in m['files'].items()})
    return dict(pin, models=[m], assets=dict(pin['assets'], members=members))


if __name__ == '__main__':
    sys.exit(t0.main(script='diff_ask.py', view=view, adapters=False))
