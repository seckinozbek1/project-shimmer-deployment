"""Who watches the watchman: called by the live task ShimmerMechanismWatchdog (every 15 minutes), never by rp_reaper.

check() reads local files only (no RunPod, no key). While a launch is open, a stop is ordered, or the ledger cannot
be read, a watchman heartbeat that is older than 15 minutes or not "ok" writes one ALERT.md line.
"""
from __future__ import annotations

import sys
from pathlib import Path

if str(Path(__file__).resolve().parent) not in sys.path:
    sys.path.append(str(Path(__file__).resolve().parent))
import rp_core as core  # noqa: E402
import rp_launch as launcher  # noqa: E402

LATE_S = 900


def check(ctx=None):
    ctx = ctx or core.Ctx()
    if not any(p.exists() for p in (ctx.ledger, ctx.mark, ctx.heartbeat, ctx.stop_file)):
        return {'result': 'idle'}               # nothing was ever opened here
    try:
        needed = core.stop_ordered(ctx) or any(core.is_open(e) for e in core.view(ctx).values())
    except core.LedgerError:
        needed = True
    problem = launcher.heartbeat_problem(ctx, LATE_S) if needed else None
    if problem:
        ctx.alert('watchman', 'the watchman (task %s) is not doing its work: %s. A pod may run unwatched; run '
                              'tools/runpod/rp_reaper.py --execute by hand.' % (core.TASK, problem))
    return {'result': 'alert' if problem else 'ok' if needed else 'idle'}
