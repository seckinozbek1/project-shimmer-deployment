"""The Claude API spend warning (D-S121), written once per crossing at the top of FOR_SECKIN.

Moved out of tools/loop/instance_reaper.py (retired-mechanisms cut plan, stage 0.4): the reaper wrote it only after
a successful Lambda listing, so with Lambda retired the warning would stop with the reaper. It is now written by
tools/loop/resource_reading.py (task ShimmerResourceReading, every 30 minutes), which calls no provider. The
reaper keeps only the Lambda warning, and takes its heading form, its once-per-crossing reading and its FOR_SECKIN
writer from here, so both warnings keep one form and one lock.

What is unchanged: the figures are the spend store's (its latest `ceiling` line's warning_usd and ceiling_usd;
closed spend plus running caps, tools/loop/cloud_reference_spend), never a code figure; the entry is the form
order 3 reads (standing_orders_check.check_budget, warning_entries and `announced`); FOR_SECKIN is written under
its lock (`FOR_SECKIN.md.lock`) by append and move (D-467 item 3); one entry per crossing (audit G-20261202-1320
item 4d). The store and FOR_SECKIN are the main checkout's (cloud_reference_spend.store_path, through shared_paths;
FOR_SECKIN beside the store).

    py -3.12 -X utf8 tools/loop/api_spend_warning.py     # one pass, prints what it wrote

No network call and no key: it reads two local files and writes one.
"""
from __future__ import annotations

import json
import os
import re
import sys
import time
from datetime import timedelta, timezone, datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

TURKEY = timezone(timedelta(hours=3))
FOR_SECKIN_NAME = 'FOR_SECKIN.md'
FOR_SECKIN_LOCK_STALE_SECONDS = 120   # a writer holds it for one read and one move


def figure(value):
    """A dollar figure as a heading writes it: 270 for 270.0, 50.5 for 50.5."""
    return '%g' % float(value)


def warning_marker(kind, warning):
    """The part of a warning heading that names it once (D-464 item 4): its kind and its figure."""
    return 'UYARI: %s harcaması %s USD uyarı eşiğinde' % (kind, figure(warning))


def warning_entry(kind, warning, spent, stop, now):
    """One FOR_SECKIN warning entry in the form order 3 reads (D-S103 item 2, D-S121): a heading
    naming the warning figure, an entry stating the spend in USD and the stop."""
    return ('## %s %s (D-S121)\n\n%s harcaması %.2f USD; uyarı %s USD, durma %s USD.\n'
            % (now.astimezone(TURKEY).strftime('%Y-%m-%d %H:%M +0300'), warning_marker(kind, warning), kind,
               spent, figure(warning), figure(stop)))


_ANNOUNCED = re.compile(r'(Lambda|API) harcaması ([0-9]+(?:\.[0-9]+)?) USD; uyarı')


def announced(text, kind, warning):
    """True when FOR_SECKIN already holds a warning entry of this kind whose stated spend is at or past `warning`:
    this crossing was said once, so a raised limit (a new warning figure the spend already passed) writes no second
    entry (audit G-20261202-1320 item 4d: one warning per crossing, not one per limit change)."""
    for match in _ANNOUNCED.finditer(text or ''):
        if match.group(1) == kind and float(match.group(2)) >= float(warning):
            return True
    return False


def written_kinds(entries):
    """The kinds named by the warning entries written."""
    return [e.split(' UYARI: ', 1)[1].split(' harcaması', 1)[0] for e in entries]


class ForSeckinLocked(Exception):
    """FOR_SECKIN's lock is held by another writer; this pass writes nothing and the next retries."""


def put_on_top(entries_for, target, stale_seconds=None):
    """Write FOR_SECKIN (`target`) under its lock (`FOR_SECKIN.md.lock`, created exclusively; one older than
    `stale_seconds`, default FOR_SECKIN_LOCK_STALE_SECONDS, is replaced) by append-and-move: the file is read,
    the entries `entries_for(old)` returns are put under its title, the result written beside it and moved over
    it in one step, so no reader sees half a file (D-467 item 3). Returns the entries written."""
    stale = FOR_SECKIN_LOCK_STALE_SECONDS if stale_seconds is None else stale_seconds
    target = Path(target)
    lock = target.with_name(target.name + '.lock')
    moving = target.with_name('%s.%d.tmp' % (target.name, os.getpid()))
    for _ in range(2):
        try:
            fd = os.open(str(lock), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            break
        except FileExistsError:
            try:
                age = time.time() - lock.stat().st_mtime
            except FileNotFoundError:
                continue
            if age < stale:
                raise ForSeckinLocked(lock.name)
            try:
                lock.unlink()
            except FileNotFoundError:
                pass
    else:
        raise ForSeckinLocked(lock.name)
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as handle:
            handle.write(json.dumps({'pid': os.getpid(), 'epoch': time.time()}))
        try:
            old = target.read_text(encoding='utf-8')
        except FileNotFoundError:
            old = ''
        entries = entries_for(old)
        if entries:
            head, _, rest = old.partition('\n')
            block = '\n'.join(entries)
            body = (head + '\n\n' + block + '\n' + rest.lstrip('\n')) if head.startswith('# ') else (block + '\n' + old)
            moving.write_text(body, encoding='utf-8')
            os.replace(moving, target)
        return entries
    finally:
        for left in (moving, lock):   # a failed move leaves no tmp file behind (D-469)
            try:
                left.unlink()
            except FileNotFoundError:
                pass


def api_due(store):
    """[('API', warning, spent, ceiling)] when closed spend plus running caps reach the warning of the store's
    latest ceiling line; [] below it or with no ceiling line. A store that cannot be read raises SpendStoreError."""
    import cloud_reference_spend
    limits = cloud_reference_spend.ceiling(store)
    if limits is None:
        return []
    figures = cloud_reference_spend.state(store)
    spent = figures['spent_usd'] + figures['running_caps_usd']
    if spent >= limits['warning_usd']:
        return [('API', limits['warning_usd'], spent, limits['ceiling_usd'])]
    return []


def note_api_warning(store, for_seckin, now):
    """Put the API warning at the top of FOR_SECKIN once per crossing; returns the kinds written (['API'] or [])."""
    due = api_due(store)
    if not due:
        return []
    entries = put_on_top(lambda old: [warning_entry(kind, warning, spent, stop, now)
                                      for kind, warning, spent, stop in due
                                      if warning_marker(kind, warning) not in old and not announced(old, kind, warning)],
                         for_seckin)
    return written_kinds(entries)


def default_paths():
    """(store, FOR_SECKIN) of the main checkout: the store by cloud_reference_spend.store_path, FOR_SECKIN beside it."""
    import cloud_reference_spend
    store = cloud_reference_spend.store_path(HERE)
    return store, store.parent / FOR_SECKIN_NAME


def run(store=None, for_seckin=None, now=None):
    """One pass for a scheduled caller: {'written': [...]} or {'error': class name}; never raises, never prints a
    figure it did not write."""
    try:
        if store is None or for_seckin is None:
            found_store, found_for_seckin = default_paths()
            store = found_store if store is None else store
            for_seckin = found_for_seckin if for_seckin is None else for_seckin
        return {'written': note_api_warning(Path(store), Path(for_seckin), now or datetime.now(timezone.utc))}
    except Exception as exc:  # noqa: BLE001 - a warning note never stops the caller's own reading
        return {'error': type(exc).__name__}


if __name__ == '__main__':
    print(json.dumps(run(), sort_keys=True))
