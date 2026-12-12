#!/usr/bin/env python3
"""The pod's side of the jury (rp_jury.py is the laptop's): every juror of config/tier0_jury.json, every prompt once.

pod_tier0.py's run with other models: the same machine checks and pinned packages; instead of the pin's models, the
jurors' files, each held to its own SHA-256. No adapter of ours is needed or sent. Standard library only.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import pod_tier0 as t0  # noqa: E402
from jury_ask import jurors  # noqa: E402


def view(pin):
    """The pin with the jurors in place of its models: its packages, and the jurors' files."""
    members = {n: v for n, v in pin['assets']['members'].items() if n.startswith('wheels/')}
    for m in jurors():
        base = 'hf_cache/hub/models--' + m['model_id'].replace('/', '--')
        members[base + '/refs/main'] = {'bytes': len(m['revision']), 'sha256': t0.lr.sha_bytes(m['revision'].encode('ascii'))}
        members.update({'%s/snapshots/%s/%s' % (base, m['revision'], n): v for n, v in m['files'].items()})
    return dict(pin, models=jurors(), assets=dict(pin['assets'], members=members))


if __name__ == '__main__':
    sys.exit(t0.main(script='jury_ask.py', view=view, adapters=False))
