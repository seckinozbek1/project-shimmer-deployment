#!/usr/bin/env python3
"""The stop order on RunPod (RULES rule 24): end every pod of ours now, and say how many are left.

    py -3.12 -X utf8 tools/runpod/rp_stop.py             # what it would do, RunPod not contacted
    py -3.12 -X utf8 tools/runpod/rp_stop.py --execute

With no ledger, mark, heartbeat or key at all it answers "never opened, nothing to stop" and changes nothing.
Writes STOP_ALL (it refuses every launch until someone takes it away by hand), runs watchman passes at once, and
lists again. Exit 0 only with the line "confirmed at zero": the pass was ok, no launch is open, and two listings
agree that no pod of ours is left. Needs the key; asks neither the limits file nor the switch.
The order stands even when the file cannot be written.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rp_core as core  # noqa: E402
import rp_api as api  # noqa: E402
import rp_reaper as reaper  # noqa: E402


def count_left(ctx, client):
    """Our pods still listed, or None when that cannot be read."""
    try:
        try:
            launches = core.view(ctx)
        except core.LedgerError:
            launches = {}
        ids = {e['created']['pod_id'] for e in launches.values() if 'created' in e}
        return sum(reaper.is_ours(p, ids) and p['status'] != 'TERMINATED' for p in client.pods())
    except Exception:  # noqa: BLE001
        return None


def never_opened(ctx):
    """RunPod was never used from here: no ledger, mark or heartbeat, and no key. A key file that cannot be read, or
    records that could not be found, is not "never"."""
    if ctx.fallback or any(p.exists() for p in (ctx.ledger, ctx.mark, ctx.heartbeat)):
        return False
    try:
        core.load_key()
    except core.NoKey:
        return True
    except core.Refused:
        pass
    return False


def zero_problem(ctx, client, status):
    """Why "zero" may not be said after a pass, or None."""
    if status != 'ok':
        return 'the pass was not ok (%s)' % status
    try:
        launches, here = core.view(ctx), client.account_id()
    except Exception:  # noqa: BLE001
        return 'the ledger or the account could not be read'
    if any(core.is_open(e) for e in launches.values()):
        return 'a launch is still open'
    if any(e['intent'].get('account_id') != here for e in launches.values()):
        return 'the key belongs to another account'
    for _ in range(2):
        left = count_left(ctx, client)
        if left is None:
            return 'the pods could not be listed'
        if left:
            return '%d pod(s) still listed' % left
        ctx.sleep(2)
    return None


def stop(ctx, make_client, tries=3):
    if never_opened(ctx):
        return core.OK, 'stop: RunPod was never opened, nothing to stop'
    ctx.force_stop = True
    try:
        ctx.dir.mkdir(parents=True, exist_ok=True)
        ctx.stop_file.write_text('stop ordered %s\n' % core.stamp(ctx.now()), encoding='utf-8')
    except OSError:
        ctx.alert('stop_file', 'the stop order could not be written to disk; launches are not refused by it.')
    problem = None
    for _ in range(tries):
        out = reaper.one_pass(ctx, make_client)
        try:
            problem = zero_problem(ctx, make_client(ctx), out['status'])
        except Exception:  # noqa: BLE001 - no key, no client
            problem = 'the pods could not be listed'
        if problem is None:
            queued = out['leftovers'].get('queued pod', 0)
            return core.OK, 'stop: confirmed at zero, no pod of ours is listed' + (
                '; %d queued on the account, not known to the ledger' % queued if queued else '')
    ctx.alert('stop', 'STOP ORDER NOT CONFIRMED: %s.' % problem)
    return core.UNCONFIRMED, 'stop: NOT confirmed, %s' % problem


def main(argv=None):
    ap = argparse.ArgumentParser(description='The stop order on RunPod')
    ap.add_argument('--execute', action='store_true')
    if not ap.parse_args(argv).execute:
        print('dry run, RunPod not contacted: would order a stop and end every pod of ours')
        return core.OK
    code, line = stop(reaper.make_ctx(), api.real_client)
    print(line)
    return code


if __name__ == '__main__':
    sys.exit(main())
