#!/usr/bin/env python3
"""End one launch: terminate its pod(s) and confirm by listing again. Idempotent. Without --execute it changes nothing.

    py -3.12 -X utf8 tools/runpod/rp_close.py LAUNCH_ID --execute
    py -3.12 -X utf8 tools/runpod/rp_close.py LAUNCH_ID --reconcile     # read RunPod's bill now (the watchman does too)

Only a launch in the ledger is closed. The closed line is written once, and only after the pod is absent from two
listings; otherwise the launch stays open, an alert is written and the exit is 3. Closing a closed launch looks
again and ends anything of it still listed.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rp_core as core  # noqa: E402
import rp_api as api  # noqa: E402

BILL_AFTER_S = 2 * 3600         # a bill read sooner may not hold the last hour yet
BILL_FINAL_S = 24 * 3600        # after this a low bill is believed, and read no more
BILL_SHARE = 0.9


def mine(entry, pod):
    return pod['name'] == entry['intent'].get('name') or pod['id'] == entry.get('created', {}).get('pod_id')


def confirm(ctx, client, ids):
    return core.terminate_and_confirm(ctx, client, ids) if ids else set()


def close(ctx, client, launch_id, reason='closed'):
    entry = core.view(ctx).get(launch_id)
    if entry is None:
        return core.REFUSED, 'refused: no such launch in the ledger'
    ids = {entry['created']['pod_id']} if 'created' in entry else set()
    try:
        ids |= {p['id'] for p in client.pods() if mine(entry, p) and p['status'] != 'TERMINATED'}
    except Exception:  # noqa: BLE001
        ctx.alert('close', 'a launch could not be closed: the pod list is unreadable.')
        return core.UNCONFIRMED, 'not confirmed: the pod list is unreadable'
    left = confirm(ctx, client, ids)
    if left:
        ctx.alert('close', 'a closing pod could not be confirmed ended; it may still bill.')
        return core.UNCONFIRMED, 'not confirmed: %d pod(s) may still be running' % len(left)
    if not same_account(client, entry):
        ctx.alert('account', 'the key now belongs to another RunPod account, or it could not be checked; a launch '
                             'stays open.')
        return core.UNCONFIRMED, 'not confirmed: this key may belong to another account'
    core.close_line(ctx, launch_id, reason, core.accrued(entry, ctx.now()))
    return core.OK, 'closed and confirmed'


def same_account(client, entry):
    """The key still reads the account the launch was made on (an empty list from another account proves nothing)."""
    try:
        return client.account_id() == entry['intent'].get('account_id')
    except Exception:  # noqa: BLE001
        return False


def bill_due(entry, now):
    """Two hours after the close; and once more a day after it, when the first reading came sooner. Never for a pod
    that was not identified: the account's other bills are the owner's."""
    if 'closed' not in entry or 'created' not in entry or entry.get('billed', {}).get('final'):
        return False
    wait = BILL_FINAL_S if 'billed' in entry else BILL_AFTER_S
    return (now - core.parse(entry['closed']['time_utc'])).total_seconds() >= wait


def too_low(usd, entry):
    """A bill under 90 percent of our own figure: not whole yet, on the first day."""
    return usd < BILL_SHARE * entry['closed']['usd']


def reconcile(ctx, client, launch_id):
    """Read the bill of a closed launch. It is recorded (and counted in place of the worst case) only when it can be
    complete: two hours after the close, and a day after when it is under 90 percent of our own figure. One recorded
    on the first day is read once more after it, and the larger of the two holds. A bill of 0 for a pod that ran is never believed. A bill over the cap alerts."""
    entry = core.view(ctx).get(launch_id)
    if entry is None or not bill_due(entry, ctx.now()):
        return core.REFUSED, 'refused: no bill to read (not closed for two hours, read already, or its pod was never identified)'
    final = (ctx.now() - core.parse(entry['closed']['time_utc'])).total_seconds() >= BILL_FINAL_S
    if not same_account(client, entry):
        ctx.alert('account', 'a bill could not be read: the key may belong to another RunPod account.')
        return core.UNCONFIRMED, 'not read: this key may belong to another account'
    usd = client.billed(entry['created']['pod_id'], entry['intent']['time_utc'])
    usd = max(usd, entry.get('billed', {}).get('usd', 0.0))
    if usd <= 0 or (too_low(usd, entry) and not final):
        if final:
            ctx.alert('bill:' + launch_id, 'launch %s has no bill a day after it closed; it stays counted at its '
                                           'worst case.' % launch_id)
        return core.UNCONFIRMED, 'the bill looks incomplete; the worst case stays counted'
    with core.ledger_lock(ctx):
        core.append(ctx, 'billed', launch_id, usd=usd, final=final)
    core.over_cap(ctx, launch_id, entry, usd)
    return core.OK, 'billed %.4f USD recorded (our clock: %.4f)' % (usd, entry['closed']['usd'])


def main(argv=None):
    ap = argparse.ArgumentParser(description='End one RunPod launch')
    ap.add_argument('launch_id')
    ap.add_argument('--execute', action='store_true')
    ap.add_argument('--reconcile', action='store_true')
    a = ap.parse_args(argv)
    ctx = core.Ctx()
    try:
        if a.reconcile:
            code, line = reconcile(ctx, api.real_client(ctx), a.launch_id)
        elif not a.execute:
            entry = core.view(ctx).get(a.launch_id)
            code, line = core.OK, 'dry run, RunPod not contacted: ' + (
                'no such launch' if entry is None else 'open' if core.is_open(entry) else 'closed already')
        else:
            code, line = close(ctx, api.real_client(ctx), a.launch_id)
    except (core.Refused, core.LedgerError, api.Unreadable) as exc:
        code, line = core.REFUSED, 'refused: %s' % exc
    print(line)
    return code


if __name__ == '__main__':
    sys.exit(main())
