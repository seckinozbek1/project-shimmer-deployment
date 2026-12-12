#!/usr/bin/env python3
"""The pod's side of the meaning check (rp_meaning.py is the laptop's): the checker of config/tier0_meaning.json, every prompt once.

pod_tier0.py's run with the checker (D-1497's role: Phi-3.5-mini of config/final_models.json, bare, no jury seat) in place of the pin's models, each file held to its SHA-256; `--first N` asks only the
first N prompts (the smoke form: exactly `python3 -u tools/runpod_jobs/pod_meaning.py --first N`). No adapter of ours is needed or
sent. Standard library only.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import pod_tier0 as t0  # noqa: E402
from meaning_ask import checker_model  # noqa: E402


def view(pin):
    """The pin with the checker in place of its models: its packages, and the checker's own files out of the pin (each with the
    bytes and SHA-256 the pin holds). Refused when the pin does not hold the checker at its revision, or a file's SHA-256 is not
    the one config/final_models.json pins."""
    c = checker_model()
    m = next((x for x in pin['models'] if x['model_id'] == c['model_id'] and x['revision'] == c['revision']), None)
    if m is None:
        raise SystemExit('the pin does not hold the checker %s at its pinned revision' % c['model_id'])
    wrong = [n for n, h in c['base_hashes'].items() if m['files'].get(n, {}).get('sha256') != h]
    if wrong:
        raise SystemExit('the pin\'s files of the checker are not the pinned ones: %s' % ', '.join(sorted(wrong)))
    base = 'hf_cache/hub/models--' + m['model_id'].replace('/', '--')
    members = {n: v for n, v in pin['assets']['members'].items() if n.startswith('wheels/') or n.startswith(base + '/')}
    return dict(pin, models=[m], assets=dict(pin['assets'], members=members))


def main(argv=None, **more):
    """pod_tier0's run with this job's ask script and view; `--first N` (argv, default sys.argv[1:]) asks only the first N."""
    return t0.main(script='meaning_ask.py', view=view, adapters=False, argv=argv, **more)


if __name__ == '__main__':
    sys.exit(main())
