"""Proofs for tools/loop/fs_offload.py (G-20261209-1447), on fixtures only: a fake provider, a fake ssh, a fake key
generator, a fake clock and a fixture rclone config in a temporary folder; no network, no real ledger, no
instance, no real credential. Each proof is run as built (passes), neutralised (must fail), restored (passes).

    py -3.12 -X utf8 tools/loop/fs_offload_checks.py
"""
from __future__ import annotations

import io
import json
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fs_offload as fo  # noqa: E402
import fs_listing_checks as lc  # noqa: E402  (the fake provider, clock and key generator of the listing proofs)

IID = lc.IID
START = lc.START
ACCESS = 'EwFixtureAccessValue' + 'x' * 40
REFRESH = 'M.FixtureRefreshValue' + 'y' * 40
CONF = ('[other]\ntype = local\n\n[od]\ntype = onedrive\ntoken = %s\ndrive_id = 0123456789abcdef\n'
        'drive_type = personal\n' % json.dumps(dict(access_token=ACCESS, token_type='Bearer', refresh_token=REFRESH,
                                                   expiry='2026-12-09T16:00:00Z')))


def tar_bytes(files):
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode='w') as archive:
        for name, data in files.items():
            info = tarfile.TarInfo(name)
            info.size = len(data)
            archive.addfile(info, io.BytesIO(data))
    return buf.getvalue()


GOOD_STATUS = (b'2026-12-09T12:00:00Z\tSTART\n2026-12-09T12:10:00Z\tOK tree gate_runs 3010560\n'
               b'2026-12-09T12:20:00Z\tOK tree causal_leakage 5007360\n2026-12-09T12:30:00Z\tDONE ok\n2026-12-09T12:30:00Z\tEXIT 0\n')
GOOD_FETCH = {'status.log': GOOD_STATUS, 'manifests/image_children.txt': b'env\nmodel\nwheels\ndocker\n',
              'job.out': b'', 'manifests/toplevel.txt': b'gate_runs\ncausal_leakage\nprojects\nstray_folder\n',
              'manifests/MEMBERS_gate_runs.sha256': b'%s  gate_runs/a.txt\n' % (b'0' * 64),
              'logs/gate_runs.log': b'INFO  : copied\n'}


class FakeSsh:
    """Records every remote command and its stdin; the job reports `final` after `polls_to_finish` polls."""

    def __init__(self, final='DONE ok', polls_to_finish=2, fetch=None, put_rc=0, scan=b'2 0\n'):
        self.calls, self.final, self.left, self.scan = [], final, polls_to_finish, scan
        self.fetch = tar_bytes(GOOD_FETCH if fetch is None else fetch)
        self.put_rc = put_rc

    def __call__(self, argv, timeout, input=None):
        assert argv[0] == 'ssh' and argv[-2] == 'ubuntu@192.0.2.10', argv
        command = argv[-1]
        self.calls.append((command, input))
        ok = lambda out=b'': subprocess.CompletedProcess(argv, 0, out, b'')
        if command in ('true', fo.SHRED_COMMAND, fo.STOP_JOB_COMMAND):
            return ok()
        if command == fo.TOKEN_SCAN_COMMAND:
            assert input == fo.TOKEN_SCAN_PY.encode('utf-8')
            return ok(self.scan)
        if command.startswith('mkdir -p') or command.startswith('umask 077'):
            return subprocess.CompletedProcess(argv, self.put_rc, b'', b'')
        if command == fo.START_COMMAND:
            return ok(b'started\n')
        if command == fo.POLL_COMMAND:
            self.left -= 1
            line = self.final if self.left <= 0 else 'BEGIN tree gate_runs'
            tail = '2026-12-09T12:00:00Z\t%s\n' % line
            if self.left <= 0 and line == 'DONE ok':
                tail += '2026-12-09T12:00:01Z\tEXIT 0\n'
            return ok(tail.encode())
        if command.startswith('cd /home/ubuntu/offload && tar -cf -'):
            return ok(self.fetch)
        raise AssertionError('unexpected remote command ' + command)


def launch(base, item='rehearsal', ssh=None, provider=None, conf=CONF, **kw):
    ledger = base / 'budget_ledger.jsonl'
    if not ledger.exists():
        lc.open_ledger(ledger)
    provider = lc.FakeProvider(ledger) if provider is None else provider
    ssh = FakeSsh() if ssh is None else ssh
    keys = base / 'keys'
    keys.mkdir(exist_ok=True)
    kw.setdefault('forecast_minutes', 60.0)
    kw.setdefault('deadline_minutes', 120.0)
    result = fo.execute(item, provider=provider, ssh=ssh, keygen=lc.fake_keygen, clock=lc.Clock(), ledger=ledger,
                        reaped=[ledger], out_dir=base / 'out', key_dir=keys, keep_awake=lambda action: True,
                        now_name='20261209t120000', conf=conf, **kw)
    return result, provider, ssh, ledger


def events(ledger):
    return [r['event'] for r in lc.rows(ledger) if r['event'] != 'budget_open']


def proof_ledger_and_lifecycle(base):
    """Intent with deadline before the launch; launch and termination with cost; the job placed, started,
    polled to DONE, fetched; the credential shredded before termination; key removed; files saved."""
    result, provider, ssh, ledger = launch(base)
    assert result['status'] == 'done', result
    assert events(ledger) == ['launch_intent', 'launch', 'termination'], events(ledger)
    assert [r['event'] for r in provider.ledger_at_launch if r['event'] != 'budget_open'] == ['launch_intent']
    intent = [r for r in lc.rows(ledger) if r['event'] == 'launch_intent'][0]
    assert intent['purpose'] == 'fs-offload' and intent['instance_name'] == 'shimmer-loop-fs-offload-20261209t120000'
    deadline = fo.guard.instance_reaper.parse_time(intent['deadline_utc']).timestamp()
    assert 0 < deadline - START <= 120 * 60, deadline - START
    commands = [c for c, _ in ssh.calls]
    shred = [i for i, c in enumerate(commands) if c == fo.SHRED_COMMAND]
    assert shred and shred[-1] == len(commands) - 1, commands     # the last remote command, before termination
    assert result['credential_shredded'] is True and provider.status == 'terminated' and provider.keys == []
    assert result['termination_confirmed'] and result['own_instance_absent'] is True
    folder = Path(result['folder'])
    assert (folder / 'manifests' / 'MEMBERS_gate_runs.sha256').is_file() and (folder / 'run.json').is_file()
    assert result['unclaimed_top'] == ['stray_folder'], result['unclaimed_top']
    assert not Path(str(ledger) + '.lock').exists()


def proof_credential_only_on_stdin(base):
    """The token reaches the instance only as stdin of the one placing command, only the [od] section; no
    command line, ledger line or saved file carries it."""
    result, provider, ssh, ledger = launch(base)
    placed = [(c, i) for c, i in ssh.calls if c.startswith('umask 077')]
    assert len(placed) == 1 and placed[0][1].startswith(b'[od]\n') and b'[other]' not in placed[0][1], placed
    assert REFRESH.encode() in placed[0][1]
    for command, stdin in ssh.calls:
        assert ACCESS not in command and REFRESH not in command, command
        if not command.startswith('umask 077'):
            assert stdin is None or (REFRESH.encode() not in stdin and ACCESS.encode() not in stdin), command
    text = Path(ledger).read_text(encoding='utf-8') + json.dumps(provider.launch_body)
    for path in Path(result['folder']).rglob('*'):
        if path.is_file():
            text += path.read_text(encoding='utf-8', errors='replace')
    assert ACCESS not in text and REFRESH not in text


def proof_leaked_token_withheld(base):
    """A fetched archive holding the refresh token is withheld (nothing extracted), the run fails, and the
    credential is still shredded and the instance terminated."""
    leaked = dict(GOOD_FETCH, **{'logs/gate_runs.log': ('refresh ' + REFRESH + '\n').encode()})
    result, provider, ssh, ledger = launch(base, ssh=FakeSsh(fetch=leaked))
    assert result['status'] == 'failed' and 'withheld' in result['failure']['message'], result
    assert not (Path(result['folder']) / 'logs').exists()
    assert result['credential_shredded'] is True and provider.status == 'terminated'
    assert events(ledger) == ['launch_intent', 'launch', 'termination']


def proof_failure_and_timeout_still_terminate(base):
    """A FAILED job state and a job never finishing by the stop time both end the run as failed, with the
    credential shredded and the instance terminated; polling stops before the deadline's reserve."""
    result, provider, ssh, ledger = launch(base, ssh=FakeSsh(final='FAILED copy gate_runs'))
    assert result['status'] == 'failed' and 'FAILED copy gate_runs' in result['failure']['message'], result
    assert provider.status == 'terminated' and result['credential_shredded'] is True
    other = base / 'second'
    other.mkdir()
    slow = FakeSsh(polls_to_finish=10 ** 6)
    result, provider, ssh, ledger = launch(other, ssh=slow)
    assert result['status'] == 'failed' and 'had not finished' in result['failure']['message'], result
    polled = [p for p in result['phases'] if p['phase'] == 'polled'][0]
    assert polled['polls'] <= (120 - fo.STOP_RESERVE_MINUTES) * 60 / fo.POLL_SECONDS, polled
    assert provider.status == 'terminated' and result['credential_shredded'] is True
    assert events(ledger) == ['launch_intent', 'launch', 'termination']


def proof_job_cannot_change(base):
    """The job and item table are pinned: an altered template or item table is refused before any provider
    call; the job never deletes or rewrites remotely and writes only to its work paths."""
    script = fo.job_script('rehearsal', 'fs-offload-x', 3600)
    fo.static_refusals(script)
    import os
    import shutil
    bash = shutil.which('bash')
    if bash and 'system32' in bash.lower():      # the WSL launcher would start a distribution; use Git's bash
        git_bash = Path(os.environ.get('ProgramFiles', r'C:\Program Files'), 'Git', 'bin', 'bash.exe')
        bash = str(git_bash) if git_bash.is_file() else None
    if bash:          # every item's job parses as bash (a missing newline once fused a function and the loop)
        for item in fo.ORDER:
            done = subprocess.run([bash, '-n'], input=fo.job_script(item, 'fs-offload-x', 3600).encode('utf-8'),
                                  capture_output=True, creationflags=fo.base.no_window())
            assert done.returncode == 0, (item, done.stderr[:200])
    assert 'tree\tgate_runs\t1\ntree\tcausal_leakage\t1\n' in script
    assert fo.RCLONE_ZIP_SHA256 in script and 'shimmer-filesystem' in script
    for bad in ('R sync "$M" "$DEST"', 'R delete "$DEST"', 'R purge "$DEST"', 'R move a b', 'R config show',
                'R copy -vv a b', 'rm -rf "$M"', 'echo x > "$M/x"', 'tar -cf "$M/x.tar" a'):
        try:
            fo.static_refusals(script + bad + '\n')
        except fo.OffloadRefusal:
            continue
        raise AssertionError('admitted: ' + bad)
    old = fo.JOB_TEMPLATE
    fo.JOB_TEMPLATE = old.replace('copyto --immutable', 'copyto')
    try:
        try:
            fo.job_script('rehearsal', 'fs-offload-x', 3600)
        except fo.OffloadRefusal as exc:
            assert 'pinned digest' in str(exc), exc
        else:
            raise AssertionError('an altered job was admitted')
        ledger = base / 'budget_ledger.jsonl'
        lc.open_ledger(ledger)
        provider = lc.FakeProvider(ledger)
        try:
            launch(base, provider=provider)
        except fo.OffloadRefusal:
            pass
        else:
            raise AssertionError('an altered job launched')
        assert provider.calls == [] and events(ledger) == []
    finally:
        fo.JOB_TEMPLATE = old
    old_items = fo.ITEMS
    fo.ITEMS = dict(old_items, rehearsal=(('tree', 'gate_runs/../..', 1),))
    try:
        try:
            fo.job_script('rehearsal', 'fs-offload-x', 3600)
        except fo.OffloadRefusal:
            pass
        else:
            raise AssertionError('an altered item table was admitted')
    finally:
        fo.ITEMS = old_items


def proof_conf_rules(base):
    """Only a readable [od] OneDrive Personal section with a token is sent; others are refused before any
    provider call; an unknown item is refused."""
    body, secrets = fo.od_section(CONF)
    assert body.startswith(b'[od]\n') and REFRESH in secrets and ACCESS in secrets
    for bad in (CONF.replace('[od]', '[odx]'), CONF.replace('type = onedrive', 'type = drive'),
                CONF.replace('drive_type = personal', 'drive_type = business'),
                '[od]\ntype = onedrive\n', '# RCLONE_ENCRYPT_V0:\nabc\n',
                CONF.replace(json.dumps(dict(access_token=ACCESS, token_type='Bearer', refresh_token=REFRESH,
                                             expiry='2026-12-09T16:00:00Z')), 'not json')):
        ledger = base / ('l%d.jsonl' % len(bad))
        lc.open_ledger(ledger)
        provider = lc.FakeProvider(ledger)
        try:
            launch(base, conf=bad, provider=provider)
        except fo.OffloadRefusal:
            pass
        else:
            raise AssertionError('conf admitted: ' + bad[:40])
        assert provider.calls == []
    gd = ('[gd]\ntype = drive\nscope = drive.readonly\ntoken = %s\n' % json.dumps(dict(access_token='ya29.' + 'g' * 40,
                                                                                      refresh_token='1//' + 'h' * 40)))
    body, secrets = fo.conf_sections(CONF + gd, ('od', 'gd'))
    assert body.count(b'[od]') == 1 and body.count(b'[gd]') == 1 and b'[other]' not in body and len(secrets) == 4
    for bad in (gd.replace('scope = drive.readonly', 'scope = drive'), gd.replace('type = drive', 'type = onedrive'), ''):
        try:
            fo.conf_sections(CONF + bad, ('od', 'gd'))
        except fo.OffloadRefusal:
            continue
        raise AssertionError('gd section admitted: ' + bad[:40])
    try:
        fo.validate_item('everything')
    except fo.OffloadRefusal:
        pass
    else:
        raise AssertionError('unknown item admitted')


def proof_safe_extract(base):
    """The fetched archive is extracted only for regular files under the declared names."""
    for name in ('../x', '/etc/x', 'other/x', 'logs/../../x'):
        try:
            fo.safe_extract(tar_bytes({name: b'x'}), base)
        except fo.OffloadRefusal:
            continue
        raise AssertionError('extracted ' + name)
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode='w') as archive:
        link = tarfile.TarInfo('logs/link')
        link.type, link.linkname = tarfile.SYMTYPE, '/etc/passwd'
        archive.addfile(link)
    try:
        fo.safe_extract(buf.getvalue(), base)
    except fo.OffloadRefusal:
        pass
    else:
        raise AssertionError('a link was extracted')
    assert fo.safe_extract(tar_bytes({'logs/a.log': b'ok'}), base) == ['logs/a.log']


def proof_done_needs_every_row_and_a_clean_instance_scan(base):
    """DONE ok without an OK line for every declared row fails; an instance-side token scan with a hit (a
    refreshed token the laptop never saw) withholds the output; both still shred and terminate. The start
    command backgrounds only the job, never a list holding the ssh output open."""
    short = dict(GOOD_FETCH, **{'status.log': GOOD_STATUS.replace(b'OK tree causal_leakage', b'BEGIN tree causal_leakage')})
    result, provider, ssh, ledger = launch(base, ssh=FakeSsh(fetch=short))
    assert result['status'] == 'failed' and result['missing_ok_rows'] == ['tree causal_leakage'], result
    assert provider.status == 'terminated' and result['credential_shredded'] is True
    other = base / 'scan'
    other.mkdir()
    result, provider, ssh, ledger = launch(other, ssh=FakeSsh(scan=b'2 1\n'))
    assert result['status'] == 'failed' and 'token scan' in result['failure']['message'], result
    assert not [c for c, _ in ssh.calls if c.startswith('cd /home/ubuntu/offload && tar -cf -')], 'fetched after a hit'
    assert provider.status == 'terminated' and result['credential_shredded'] is True
    start = fo.START_COMMAND
    assert start.startswith('cd /home/ubuntu/offload || exit 1; nohup setsid bash job.sh > job.out 2>&1 < /dev/null &')
    assert '&&' not in start, start


def proof_ended_outside_stops_and_closes_once(base):
    """An instance the reaper ended (its termination line already in the ledger) is noticed while polling: the
    run stops early, fails, and writes no second termination line."""
    ledger = base / 'budget_ledger.jsonl'
    lc.open_ledger(ledger)
    provider = lc.FakeProvider(ledger)

    class Reaped(FakeSsh):
        def __call__(self, argv, timeout, input=None):
            if argv[-1] == fo.POLL_COMMAND and self.left == 10 ** 6 - 3:
                provider.status = 'terminated'
                fo.base.record(ledger, 'termination', time_utc=fo.utc(START + 600), launch_requested_utc=fo.utc(START),
                               instance_id=IID, instance_name='shimmer-loop-fs-offload-20261209t120000',
                               type='gpu_1x_a10', region='us-east-1', price_usd_per_hour=0.75, purpose='fs-offload',
                               forecast_usd=1.0, cap_usd=2.0, actual_minutes=10, actual_cost=0.125)
            return FakeSsh.__call__(self, argv, timeout, input)

    result, provider, ssh, ledger = launch(base, provider=provider, ssh=Reaped(polls_to_finish=10 ** 6))
    assert result['status'] == 'failed' and 'outside the tool' in result['failure']['message'], result
    assert events(ledger) == ['launch_intent', 'launch', 'termination'], events(ledger)
    assert result.get('ledger_closed_elsewhere') is True


PROOFS = [proof_ledger_and_lifecycle, proof_done_needs_every_row_and_a_clean_instance_scan,
          proof_ended_outside_stops_and_closes_once, proof_credential_only_on_stdin, proof_leaked_token_withheld,
          proof_failure_and_timeout_still_terminate, proof_job_cannot_change, proof_conf_rules, proof_safe_extract]


def run(proof):
    with tempfile.TemporaryDirectory() as t:
        proof(Path(t))


patch_attr = lc.patch_attr
ORIGINAL_RECORD = fo.base.record


def record_without_intent(ledger, event, **fields):
    if event != 'launch_intent':
        ORIGINAL_RECORD(ledger, event, **fields)


def sections_whole_file(text, names=('od',)):
    body, secrets = ORIGINAL_SECTIONS(text, names)
    return text.encode('utf-8'), secrets


ORIGINAL_SECTIONS = fo.conf_sections

NEUTRALISE = {
    'proof_ledger_and_lifecycle': patch_attr(fo.base, 'record', record_without_intent),
    'proof_done_needs_every_row_and_a_clean_instance_scan': patch_attr(fo, 'missing_ok_rows', lambda item, path: []),
    'proof_ended_outside_stops_and_closes_once': patch_attr(fo, 'already_closed', lambda ledger, iid: False),
    'proof_credential_only_on_stdin': patch_attr(fo, 'conf_sections', sections_whole_file),
    'proof_leaked_token_withheld': patch_attr(fo, 'output_clean', lambda data, secrets, label: True),
    'proof_failure_and_timeout_still_terminate': patch_attr(fo.base, 'terminate_confirmed',
                                                            lambda provider, iid, clock, limit=0: None),
    'proof_job_cannot_change': patch_attr(fo, 'pinned', lambda: True),
    'proof_conf_rules': patch_attr(fo, 'refuse', lambda condition, message: None),
    'proof_safe_extract': patch_attr(fo, 'FETCH_PREFIXES', ('',)),
}


def neutralised(proof):
    restore = NEUTRALISE[proof.__name__]()
    try:
        run(proof)
    except Exception:
        return True
    finally:
        restore()
    return False


def check():
    passed = []
    for proof in PROOFS:
        try:
            run(proof)
            if not neutralised(proof):
                return 'FAIL', proof.__name__ + ' still passes when neutralised'
            run(proof)
        except Exception as exc:
            return 'FAIL', '%s: %s %s' % (proof.__name__, type(exc).__name__, str(exc)[:200])
        passed.append(proof.__name__)
    return 'PASS', ('%d proofs, each neutralise, fail, restore, pass, fake provider and ssh only: ledger lines in '
                    'order and the full lifecycle with the credential shredded last before termination; the token '
                    'only on one stdin, [od] only; a fetched token withheld; a failed and an unfinished job still '
                    'shred and terminate; the pinned job and items, no remote delete, writes only to work paths; '
                    'conf rules; safe extraction; DONE needs every row and a clean instance-side token scan, and the start '
                    'command backgrounds only the job; an instance ended outside is noticed and closed once' % len(passed))


if __name__ == '__main__':
    status, detail = check()
    print(status, detail)
    raise SystemExit(0 if status == 'PASS' else 1)
