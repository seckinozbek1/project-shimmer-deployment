#!/usr/bin/env python3
"""The RunPod watchman: every five minutes, ends any pod of ours that should not be running.

    py -3.12 -X utf8 tools/runpod/rp_reaper.py             # what a pass would do (reads RunPod, ends nothing)
    py -3.12 -X utf8 tools/runpod/rp_reaper.py --execute   # the scheduled pass

Unlike the other tools' dry runs, this one contacts RunPod (reads only) whenever a key exists, even with
launches_enabled false.

A pod is OURS when its whole name has our form (shimmer-rp-<launch id>-d<deadline>) or the ledger holds its id. Ours is TERMINATED (never only
stopped: a stopped pod can go on billing for its disk) when: a stop is ordered (STOP_ALL file), the hard limit is
spent, the ledger has no entry for it, its launch is closed, it has exited or failed, its deadline or cost cap is
reached, or it is a second pod of one launch. Every such ending alerts, except a pod that ended by itself (gone, or
seen EXITED: terminateOnExit deletes a pod whose job exited): its launch's fetched result decides. Work done: one trace
word, no alert. Failed: an alert naming the failure. No result here yet: after GONE_GRACE_S (the door or a fetch may
still be collecting), an alert that the results were not collected and the work may be lost. Once said, a marker
(self_ended/LAUNCH_ID.json) keeps it from being said again, at any age. A pod in ERROR, or EXITED for a launch with no
volume and no door, alerts as an ending at once. Any OTHER pod is alerted and never touched:
the account belongs to the owner, a termination cannot be undone, and one alert line costs less than his work.
Network volumes not declared in the limits file, global volumes, queued pods, endpoints and clusters are alerted,
never deleted.

Ending never asks the limits file or its switch. When the pod list cannot be read, the pods the ledger names by id
that are overdue (or all of them, under a stop order) are ended blind, with an alert. When the ledger is missing, cut
or unreadable, only the deadlines in the pods' own names hold, with an alert. The pods are listed BEFORE the ledger
is read: an intent is written before its pod is made, so a pod started between the two readings is always found.

After the endings it starts the door again (rp_door.resume, detached, no window) of every open door launch whose
laptop-side door died, a laptop restart for one (D-1472); a dry pass only names them.

It also reads RunPod's books: each closed launch's bill two hours later, and the account's spend rate against what
our own pods explain. Every --execute pass leaves one trace line and the heartbeat the launch tool asks for; only
status "ok" counts there. tools/runpod/rp_watch.py, called from another task, notices a watchman that stopped.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rp_core as core  # noqa: E402
import rp_api as api  # noqa: E402
import rp_close as closer  # noqa: E402
import rp_door as door  # noqa: E402
import rp_work as work  # noqa: E402

GONE_AFTER_S = 600      # a recorded pod is not read as gone while it is younger than this
GONE_GRACE_S = 900      # a pod that ended by itself with no result here yet: the door or a fetch has this long
SELF_ENDS = ('pod_gone', 'exited')
BILLS_PER_PASS = 3


def is_ours(pod, known_ids):
    return core.name_parts(pod['name'])[0] is not None or pod['id'] in known_ids


def past_deadline(entry, now):
    return now >= core.effective_deadline(entry)


def no_entry(entry):
    return entry is None


def limit_spent(ctx, launches):
    """True when the hard limit is reached. An unreadable limits file never ends a run (deadlines still do)."""
    try:
        cfg = core.limits(ctx)
    except core.Refused:
        return False
    return core.spent_usd(ctx, cfg, launches) >= cfg['hard_limit_usd']


def is_duplicate(pod, entry, same_launch):
    """A second pod of one launch: not the recorded id or, with none recorded, not the oldest."""
    made = entry.get('created')
    keep = made['pod_id'] if made else min(same_launch, key=lambda p: (p['createdAt'], p['id']))['id']
    return pod['id'] != keep


def reason(pod, entry, same_launch, now, stop, spent):
    """Why a pod of ours is ended, or None."""
    if stop:
        return 'stop_ordered'
    if spent:
        return 'hard_limit_spent'
    if no_entry(entry):
        return 'no_ledger_entry'
    if entry and not core.is_open(entry):
        return 'closed_but_listed'
    if pod['status'] in ('EXITED', 'ERROR'):
        return 'exited'
    if entry and past_deadline(entry, now):
        return 'past_deadline'
    if entry and is_duplicate(pod, entry, same_launch):
        return 'duplicate'
    return None


def reason_by_name(pod, now, stop):
    """The unreadable-ledger rule: only a stop order or the deadline in the pod's own name ends it."""
    deadline = core.name_parts(pod['name'])[1]
    return 'stop_ordered' if stop else 'past_deadline_by_name' if deadline and now >= deadline else None


def blind_due(launches, now, stop, spent):
    """The unreadable-list rule: {pod id: (launch, reason)} of the open launches whose pod the ledger names."""
    out = {}
    for lid, e in launches.items():
        if core.is_open(e) and 'created' in e:
            why = 'stop_ordered' if stop else 'hard_limit_spent' if spent else \
                'past_deadline' if past_deadline(e, now) else None
            if why:
                out[e['created']['pod_id']] = (lid, why)
    return out


def gone_usd(entry, now):
    """A pod found gone is counted to now: when it really went is not known until the bill is read."""
    return core.accrued(entry, now)


def closable(ctx, lid, entry, now, client):
    """(reason, usd) for an open launch with no pod listed, or None while that is not certain."""
    made = entry.get('created')
    if not made:
        return ('no_pod_by_deadline', max(entry['intent']['cost_cap_usd'], core.accrued(entry, now))) \
            if past_deadline(entry, now) else None
    if (now - core.parse(made['time_utc'])).total_seconds() < GONE_AFTER_S:
        return None
    try:
        gone = client.pod_is_gone(made['pod_id'])
    except Exception:  # noqa: BLE001 - not known to be gone
        gone = False
    if not gone:
        return None
    return 'pod_gone', gone_usd(entry, now)       # whether its work was done: self_ended, from its fetched result


def self_ended(ctx, lid, entry, now):
    """(word, alert text or None, settled) for a launch whose pod ended by itself (gone, or seen EXITED), else None.
    A pod with terminateOnExit deletes itself when its job exits, so a pod gone is the normal end: the launch's
    fetched result (rp_work.result_problem, which the door's fetch fills too) says how it went. With no result here
    yet, the door or a fetch may still be collecting: GONE_GRACE_S passes before the alert. Settled: said once and for
    all (a marker then keeps the launch from being looked at again)."""
    if entry.get('closed', {}).get('reason') not in SELF_ENDS or marker(ctx, lid).exists():
        return None
    if not keeps_results(entry):
        return 'ended by itself; this launch keeps no results', None, True
    problem = work.result_problem(ctx, lid, entry)
    if problem is None:
        return 'ended by itself, work done', None, True
    if problem != work.NOT_FETCHED:
        return 'ended by itself, work failed', 'the pod of launch %s ended by itself and its work failed: %s.' % (
            lid, problem), True
    if (now - core.parse(entry['closed']['time_utc'])).total_seconds() < GONE_GRACE_S:
        return 'ended by itself; waiting for its results to be collected', None, False
    return 'ended by itself; results not collected', (
        'the pod of launch %s ended by itself and its results were not collected; the work may be lost%s.' % (
            lid, ' unless rp_work.py fetch still finds them on the volume' if entry['intent'].get('volume_id') else '')), \
        True


def keeps_results(entry):
    return bool(entry['intent'].get('volume_id')) or entry['intent'].get('door') is True


def marker(ctx, lid):
    return ctx.dir / 'self_ended' / (lid + '.json')


def report_self_ended(ctx, now, out, execute=True):
    """One word per launch that ended by itself, in the trace; an ALERT only for a failure or results not collected.
    Once settled and said, a marker file (self_ended/LAUNCH_ID.json) holds it: no second alert, at any age."""
    try:
        launches = core.view(ctx)
    except core.LedgerError:
        return                          # alerted already by this pass
    for lid, entry in sorted(launches.items()):
        try:
            found = self_ended(ctx, lid, entry, now)
        except core.Refused as exc:     # the results folder cannot be found; said again next pass
            found = 'ended by itself; its result cannot be read', \
                'the pod of launch %s ended by itself; whether its work was done cannot be read (%s).' % (lid, exc), False
        if not found:
            continue
        word, text, settled = found
        out.setdefault('self_ended', {})[lid] = word
        failed = ctx.alert_failed
        if text:
            ctx.alert('self_ended:' + lid, text)
        if settled and execute and ctx.alert_failed == failed:
            safely(lambda: write_marker(ctx, lid, word, now))


def write_marker(ctx, lid, word, now):
    marker(ctx, lid).parent.mkdir(parents=True, exist_ok=True)
    core.replace_file(marker(ctx, lid), json.dumps(dict(launch_id=lid, word=word, time_utc=core.stamp(now))))


def alert_overrun(ctx, lid, entry, now):
    late = (now - core.effective_deadline(entry)).total_seconds()
    if late > core.OVERRUN_S:
        ctx.alert('overrun:' + lid, 'launch %s ran up to %d minutes past its deadline.' % (lid, late // 60))


def quiet_end(why, entry, status):
    """A pod seen EXITED (not ERROR) of a launch that keeps results ended by itself: that launch's result decides
    whether it alerts (self_ended). A launch with no volume and no door, or a pod in ERROR, alerts here at once."""
    return why == 'exited' and status == 'EXITED' and entry is not None and keeps_results(entry)


def alert_ended(ctx, launches, due, now, states=None):
    for pid, (lid, why) in sorted(due.items()):
        if not quiet_end(why, (launches or {}).get(lid), (states or {}).get(pid)):
            ctx.alert('ended:%s:%s' % (why, lid or pid), 'ended pod %s (launch %s), reason %s.' % (pid, lid, why))
        if launches and lid in launches:
            alert_overrun(ctx, lid, launches[lid], now)


def end_blind(ctx, client, launches, now, stop, spent, execute):
    """The pod list cannot be read: end what the ledger says is overdue, by id, and say it is not confirmed."""
    due = blind_due(launches or {}, now, stop, spent)
    if execute and due:
        for pid in sorted(due):
            try:
                client.terminate(pid)
            except Exception:  # noqa: BLE001 - alerted below all the same
                pass
        alert_ended(ctx, launches, due, now)
        ctx.alert('blind', 'ended %d pod(s) without being able to list them; NOT confirmed.' % len(due))
    return due


def unexplained(current, known):
    """The account spends more than our pods and declared volumes explain."""
    return current > known * 1.05 + 0.02


def read_books(ctx, client, launches, ours, execute, out):
    """The account's spend rate against what we know of, and the bills that are due."""
    cfg = core.limits(ctx)
    known = sum(v['size_gb'] * v['usd_per_gb_month'] / core.HOURS_PER_MONTH for v in cfg['declared_network_volumes'])
    for lid, p in ours:
        intent = launches.get(lid, {}).get('intent', {})
        known += (p['cost'] or intent.get('max_usd_per_hour', 0)) + intent.get('disk_usd_per_hour', 0)
    current = client.spend_rate()
    out['spend_rate'] = [round(current, 4), round(known, 4)]
    if unexplained(current, known):
        ctx.alert('spend_rate', 'the account spends %.2f USD an hour now, our own pods explain %.2f: something else '
                                'is billing.' % (current, known))
    due = [lid for lid, e in launches.items() if closer.bill_due(e, ctx.now())]
    for lid in due[:BILLS_PER_PASS] if execute else []:
        closer.reconcile(ctx, client, lid)


def account_problem(client, launches):
    """Whether the key reads another account than the open launches were made on; None when it is the same."""
    open_ = [e for e in launches.values() if core.is_open(e)]
    try:
        here = client.account_id()
    except api.Unreadable:
        return 'account_unreadable'
    return 'wrong_account' if any(e['intent'].get('account_id') != here for e in open_) else None


def worse(out, status):
    if out['status'] == 'ok':
        out['status'] = status


def reap(ctx, client, execute=True):
    now = ctx.now()
    out = dict(time_utc=core.stamp(now), execute=execute, status='ok', pods=0, ours=0, kept=0, ended=[],
               not_confirmed=[], other_pods=0, leftovers={}, closed=[])
    try:
        pods = [p for p in client.pods() if p['status'] != 'TERMINATED']
    except api.Unreadable as exc:
        pods = None
        worse(out, 'unreadable')
        ctx.alert('unreadable', 'the pod list could not be read (%s); pods may be running unwatched.' % exc)
    try:
        launches = core.view(ctx)
    except core.LedgerError as exc:
        launches = None
        worse(out, 'ledger_unreadable')
        ctx.alert('ledger', '%s; only the deadlines in pod names hold.' % exc)
    stop = core.stop_ordered(ctx)
    spent = launches is not None and limit_spent(ctx, launches)
    if pods is None:
        due = end_blind(ctx, client, launches, now, stop, spent, execute)
        out['ended'] = [dict(pod_id=i, launch_id=lid, reason=why) for i, (lid, why) in sorted(due.items())]
        out['not_confirmed'] = sorted(due)
        return out
    by_id = {e['created']['pod_id']: lid for lid, e in (launches or {}).items() if 'created' in e}
    groups = {}
    for p in pods:
        groups.setdefault(by_id.get(p['id']) or core.name_parts(p['name'])[0], []).append(p)
    ours = [(lid, p) for lid, group in groups.items() for p in group if is_ours(p, by_id)]
    out.update(pods=len(pods), ours=len(ours), other_pods=len(pods) - len(ours))
    if out['other_pods']:
        ctx.alert('other_pods', '%d running pod(s) not started by these tools; not touched.' % out['other_pods'])
    due = {}
    for lid, p in ours:
        why = reason_by_name(p, now, stop) if launches is None else \
            reason(p, launches.get(lid), groups[lid], now, stop, spent)
        if why:
            due[p['id']] = (lid, why)
    out['kept'] = len(ours) - len(due)
    out['states'] = {p['id']: p['status'] for _, p in ours}
    out['ended'] = [dict(pod_id=i, launch_id=lid, reason=why) for i, (lid, why) in sorted(due.items())]
    if execute and due:
        left = core.terminate_and_confirm(ctx, client, due)
        if left:
            out['not_confirmed'] = sorted(left)
            worse(out, 'unconfirmed')
            ctx.alert('unconfirmed', '%d pod(s) could not be confirmed ended; they may still bill.' % len(left))
        alert_ended(ctx, launches, due, now, out['states'])
    if launches is not None:
        wrong = account_problem(client, launches)
        if wrong:
            worse(out, wrong)
            ctx.alert('account', 'the RunPod account of this key is not the one the open launches were made on, or '
                                 'could not be read; nothing is marked closed.')
        elif execute:
            close_ended(ctx, client, launches, ours, due, now, out)
        report_self_ended(ctx, now, out, execute)
    look_around(ctx, client, launches, ours, execute, out)
    return out


def close_ended(ctx, client, launches, ours, due, now, out):
    running = {lid for lid, p in ours if p['id'] not in due or p['id'] in out['not_confirmed']}
    ended = {lid: why for lid, why in due.values()}
    for lid, entry in launches.items():
        if not core.is_open(entry) or lid in running:
            continue
        found = (ended[lid], core.accrued(entry, ctx.now())) if lid in ended else \
            closable(ctx, lid, entry, now, client)
        if found:
            core.close_line(ctx, lid, *found)
            out['closed'].append(lid)
            alert_overrun(ctx, lid, entry, now)


def look_around(ctx, client, launches, ours, execute, out):
    """What else may be billing, and the books. Comes after every ending; a failure here alerts and is not "ok"."""
    try:
        cfg = core.limits(ctx)
        left = dict(client.leftovers(),
                    **{'undeclared network volume': core.undeclared_volumes(cfg, client.network_volumes())})
        out['leftovers'] = {k: len(v) for k, v in left.items() if v}
        for kind, n in out['leftovers'].items():
            ctx.alert('leftover:' + kind, '%d %s(s) on the account that may bill; not touched.' % (n, kind))
    except (api.Unreadable, core.Refused) as exc:
        worse(out, 'leftovers_unreadable')
        ctx.alert('leftovers', 'leftover billable items could not be checked (%s).' % exc)
    if launches is not None:
        try:
            read_books(ctx, client, launches, ours, execute, out)
        except (api.Unreadable, core.Refused, core.LedgerError) as exc:
            worse(out, 'books_unreadable')
            ctx.alert('books', 'RunPod\'s books could not be read (%s).' % exc)


def one_pass(ctx, make_client, execute=True):
    """A pass that always leaves its trace and heartbeat, whatever went wrong. A dry pass writes nothing at all."""
    if not execute:
        ctx.alert = lambda key, text: None
    try:
        out = reap(ctx, make_client(ctx), execute)
    except core.Refused as exc:
        out = dict(time_utc=core.stamp(ctx.now()), execute=execute, status='refused', why=str(exc))
        ctx.alert('refused', 'the watchman could not run (%s).' % exc)
    except Exception as exc:  # noqa: BLE001 - a crash must not be silent
        out = dict(time_utc=core.stamp(ctx.now()), execute=execute, status='error', why=type(exc).__name__)
        ctx.alert('error', 'the watchman failed (%s); pods may be running unwatched.' % type(exc).__name__)
    resume_doors(ctx, out, execute)
    out['alert_failed'] = ctx.alert_failed
    out['finished_utc'] = core.stamp(ctx.now())
    if execute and not safely(lambda: leave_trace(ctx, out)):
        worse(out, 'trace_failed')
        ctx.alert('trace', 'the watchman could not write its trace or heartbeat.')
    return out


def resume_doors(ctx, out, execute):
    """D-1472: start the door again of every open door launch whose door is not running (rp_door.resume), so that a
    laptop restart does not lose a pod's results. Never ends or stops the pass; a door that cannot be started alerts."""
    try:
        started = door.resume(ctx, ctx.now(), execute)
    except core.LedgerError:
        return                          # alerted already by this pass
    except Exception as exc:  # noqa: BLE001 - the watchman's own work is done
        ctx.alert('doors', 'whether the doors of open launches run could not be checked (%s).' % type(exc).__name__)
        return
    if started:
        out['doors'] = started


def safely(fn):
    try:
        fn()
        return True
    except Exception:  # noqa: BLE001 - the caller alerts
        return False


def leave_trace(ctx, out):
    ctx.dir.mkdir(parents=True, exist_ok=True)
    with open(ctx.trace, 'a', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps(out, sort_keys=True) + '\n')
    core.replace_file(ctx.heartbeat, json.dumps(out, sort_keys=True))


def make_ctx():
    """The records folder by the shared rule; when that fails, this checkout's own, with an alert."""
    try:
        return core.Ctx()
    except Exception as exc:  # noqa: BLE001 - a watchman without its folder still watches
        ctx = core.Ctx(private=core.ROOT / 'docs' / 'loop' / 'private')
        ctx.fallback = True
        ctx.alert('records', 'the records folder could not be found (%s); using this checkout\'s.' % type(exc).__name__)
        return ctx


def main(argv=None):
    ap = argparse.ArgumentParser(description='RunPod watchman')
    ap.add_argument('--execute', action='store_true')
    execute = ap.parse_args(argv).execute
    out = one_pass(make_ctx() if execute else core.Ctx(), api.real_client, execute)
    if sys.stdout:
        print(json.dumps(out, sort_keys=True))
    return core.OK if out['status'] == 'ok' and not out['alert_failed'] else core.UNCONFIRMED


if __name__ == '__main__':
    sys.exit(main())
