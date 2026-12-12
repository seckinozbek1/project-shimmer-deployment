"""The one guarded deletion of the provider filesystem shimmer-filesystem (D-1394, G-20261209-2106).

Seckin's word "Sil tabii ki." (9 Dec 2026 21:06) allows the deletion once every offload item is on
OneDrive and checked, and the last machine attached to the filesystem (the google_drive copy) has
finished, been checked and been terminated. The provider adapter (lambda_experiment_provider.allowed)
never deletes a filesystem; this tool is the single narrow exception and sends exactly one DELETE.

Without --execute it only reads (instances, filesystems, ssh keys) and prints the plan. With
--execute it refuses unless all of these hold, read again right before the call:
  * the provider lists no instance at all (nothing attached, nothing running);
  * the reaper ledgers show no launch without its termination (guard.ledger_state), read under the
    lead's reaper ledger lock, held until the end so no lead launch can start meanwhile (role R
    never launches beside the lead, by procedure; the instance re-read covers the rest);
  * exactly one filesystem named shimmer-filesystem in us-east-1, its id equal to --id, not in use;
  * DELETE_APPROVALS.txt in the main checkout's private records holds a line
    "lambda:file-systems/<id> | Seckin yes ...".
It then sends one DELETE for that id, reads the filesystems again until the id is gone (or the wait
ends); an intent record is on disk before the DELETE and the result record is written whatever
happens after it (after an exit 4 run a dry run at once: the record then cannot say whether the
filesystem is gone). --delete-ssh-keys afterwards removes every listed ssh key one by one through the
adapter's own allowed DELETE, recorded per key, only with no instance, the filesystem gone and a
"lambda:ssh-keys/all | Seckin yes <date time>" line (G-20261209-1926: no key left). Output is ids, names, counts
and status codes only; the credential travels on curl's stdin and the response body is never printed.
"""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
for _p in (str(ROOT / 'tools'), str(Path(__file__).resolve().parent)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import loop_budget_guard as guard  # noqa: E402
import fs_listing  # noqa: E402
from cloud_run_common import no_window  # noqa: E402

FILESYSTEM_NAME = fs_listing.FILESYSTEM_NAME
REGION = fs_listing.REGION
ID = re.compile(r'[a-f0-9]{32}|[a-f0-9-]{36}')
API = 'https://cloud.lambda.ai/api/v1/'
# The provider documents the delete as /filesystems/{id}; the list is /file-systems. A 404 on the
# first spelling tries the second; any other status stops.
DELETE_PATHS = ('filesystems/', 'file-systems/')
GONE_WAIT_SECONDS = 300


class Refused(Exception):
    pass


def refuse(ok, message):
    if not ok:
        raise Refused(message)


def private_root():
    return Path(guard.instance_reaper.main_private())


STAMP = re.compile(r'\d{4}-\d{2}-\d{2}[ t]\d{2}:\d{2}')   # command_guard.STAMP


def approved(target, approvals=None):
    """A DELETE_APPROVALS line '<target> | Seckin yes <date time> ...'. The lead writes it only after
    every offload item's independent check passed (D-1394), quoting the operator's dated word."""
    path = Path(approvals) if approvals else private_root() / 'DELETE_APPROVALS.txt'
    if not path.is_file():
        return False
    want = '%s | Seckin yes' % target
    return any(line.strip().startswith(want) and STAMP.search(line[len(want):])
               for line in path.read_text(encoding='utf-8').splitlines())


def state(provider, keys=True):
    """Instance count, filesystems matching the name and region, and (unless keys=False) ssh keys."""
    instances = provider.request('instances')['data']
    refuse(isinstance(instances, list), 'invalid instance list')
    systems = provider.request('file-systems')['data']
    matches = [f for f in systems if f.get('name') == FILESYSTEM_NAME and f.get('region') == REGION]
    found = [dict(id=k['id'], name=k['name']) for k in provider.request('ssh-keys')['data']] if keys else None
    return dict(instances=len(instances), filesystems=len(systems), matches=matches, ssh_keys=found)


def send_delete(credential_file, fs_id, run=subprocess.run):
    """One DELETE for this id; returns the status codes seen. Body discarded, never printed."""
    refuse(ID.fullmatch(fs_id) is not None, 'invalid filesystem id')
    from cloud_run_watchdog import load_credential
    executable = shutil.which('curl.exe') or shutil.which('curl')
    refuse(executable is not None, 'curl unavailable')
    value = load_credential(credential_file)
    refuse(value and not any(c in value for c in '\r\n\0'), 'invalid provider credential')
    config = 'header = "Authorization: Bearer ' + value.replace('\\', '\\\\').replace('"', '\\"') + '"\n'
    del value
    seen = []
    for prefix in DELETE_PATHS:
        args = [executable, '--disable', '--silent', '--proto', '=https', '--connect-timeout', '10',
                '--max-time', '60', '--config', '-', '--output', 'NUL' if sys.platform == 'win32' else '/dev/null',
                '--write-out', '%{http_code}', '--request', 'DELETE', API + prefix + fs_id]
        done = run(args, input=config, capture_output=True, text=True, timeout=75, creationflags=no_window())
        status = done.stdout.strip()[-3:] if done.returncode == 0 else 'transport'
        seen.append(dict(path=prefix + '<id>', status=status))
        if status != '404':
            break
    return seen


def main(argv=None, provider=None, sender=None, clock=time, approvals=None, ledger=None, out_dir=None, ledgers=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--id', help='the filesystem id the deletion must match')
    ap.add_argument('--execute', action='store_true')
    ap.add_argument('--delete-ssh-keys', action='store_true')
    a = ap.parse_args(argv)
    provider = fs_listing.real_provider() if provider is None else provider
    before = state(provider)
    print('instances %d, filesystems %d, %s matches %d, ssh keys %d' % (
        before['instances'], before['filesystems'], FILESYSTEM_NAME, len(before['matches']), len(before['ssh_keys'])))
    for f in before['matches']:
        print('  %s id %s in_use %s bytes_used %s' % (FILESYSTEM_NAME, f['id'], f.get('is_in_use'), f.get('bytes_used')))
    for k in before['ssh_keys']:
        print('  ssh key %s %s' % (k['id'], k['name']))
    record = dict(time=datetime.now(timezone.utc).isoformat(timespec='seconds'), before=before)
    if not (a.execute or a.delete_ssh_keys):
        print('dry run: nothing sent')
        return 0
    refuse(not (a.execute and a.delete_ssh_keys), '--delete-ssh-keys is its own step')
    ledger = Path(guard.reaper_ledgers()[0] if ledger is None else ledger)
    lock = guard.acquire_lock(ledger)   # no loop launch can pass the guard while this is held
    try:
        _, running, _, _ = guard.ledger_state(guard.reaper_ledgers() if ledgers is None else ledgers, clock.time())
        refuse(not running, 'The ledger shows %d launch(es) without termination' % len(running))
        now = state(provider)               # read again under the lock, right before any DELETE
        refuse(now['instances'] == 0, 'An instance is listed; nothing is deleted')
        if a.delete_ssh_keys:
            refuse(not now['matches'], 'The filesystem is still listed; keys go after it')
            refuse(approved('lambda:ssh-keys/all', approvals), 'No DELETE_APPROVALS line for lambda:ssh-keys/all')
            record.update(step='ssh-keys', results=[])
            try:
                for k in now['ssh_keys']:
                    try:
                        provider.request('ssh-keys/' + k['id'], method='DELETE')
                        record['results'].append(dict(id=k['id'], sent=True))
                    except Exception as e:
                        record['results'].append(dict(id=k['id'], sent=False, error=type(e).__name__))
                after = state(provider)
                record['after'] = after
                print('ssh keys after: %d' % len(after['ssh_keys']))
                return 0 if not after['ssh_keys'] else 2
            finally:
                write(record, out_dir)
        refuse(a.id and ID.fullmatch(a.id), '--id is required with --execute')
        refuse(len(now['matches']) == 1, 'Not exactly one %s in %s' % (FILESYSTEM_NAME, REGION))
        target = now['matches'][0]
        refuse(target['id'] == a.id, 'The listed id differs from --id')
        refuse(target.get('is_in_use') is False, 'The filesystem is in use or its state is unknown')
        refuse(approved('lambda:file-systems/' + a.id, approvals),
               'No DELETE_APPROVALS line for lambda:file-systems/%s' % a.id)
        sender = (lambda i: send_delete(fs_listing.credential_path(), i)) if sender is None else sender
        record.update(step='filesystem', id=a.id, sending=True, gone=None)
        write(record, out_dir, 'intent')     # on disk before the DELETE leaves
        try:
            record['delete'] = sender(a.id)
            print('delete status: %s' % ', '.join('%s %s' % (s['path'], s['status']) for s in record['delete']))
            end = clock.time() + GONE_WAIT_SECONDS
            while True:
                after = state(provider, keys=False)
                record['after'] = after
                record['gone'] = not any(f['id'] == a.id for f in after['matches'])
                if record['gone'] or clock.time() >= end:
                    break
                clock.sleep(15)
            print('after: instances %d, filesystems %d, %s present %s' % (
                after['instances'], after['filesystems'], FILESYSTEM_NAME, not record['gone']))
            return 0 if record['gone'] else 2
        except Exception as e:
            record['error'] = type(e).__name__
            raise
        finally:
            write(record, out_dir)
    finally:
        guard.release_lock(lock)


def write(record, out_dir=None, tag='result'):
    folder = Path(out_dir) if out_dir else private_root() / 'offload'
    folder.mkdir(parents=True, exist_ok=True)
    name = 'fs_delete_%s_%s_%s.json' % (record.get('step', 'dry'), tag, datetime.now(timezone.utc).strftime('%Y%m%dt%H%M%S'))
    (folder / name).write_text(json.dumps(record, indent=1, sort_keys=True) + '\n', encoding='utf-8')
    print('record: %s' % name)


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (Refused, guard.GuardRefusal) as e:
        print('REFUSED: %s' % e)
        sys.exit(3)
    except Exception as e:  # the message is never printed: it could quote a provider reply
        print('FAILED: %s' % type(e).__name__)
        sys.exit(4)
