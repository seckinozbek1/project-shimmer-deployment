"""Proofs for tools/loop/fs_trim.py (D-827), on fixtures only: fs_listing's fake provider and fake key
generator, a fake ssh that plays the remote trim script's outputs, and a fake clock in a temporary folder; no
network, no real ledger, no instance. Each proof is run as built (passes), neutralised (must fail), restored
(passes again).

    py -3.12 -X utf8 tools/loop/fs_trim_checks.py
"""
from __future__ import annotations

import contextlib
import io
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fs_trim as ft  # noqa: E402
from cloud_run_common import no_window  # noqa: E402  (HIDDEN-A)
import fs_listing_checks as flc  # noqa: E402  (its fake provider, clock, key generator and ledger helpers)

A = 'projects/project-' + 'a' * 64 + '.tar.gz'
B = 'projects/project-' + 'b' * 64 + '.tar.gz'
C = 'projects/project-' + 'c' * 64 + '.tar.gz'
D = 'projects/project-' + 'd' * 64 + '.tar.gz'
E = 'projects/project-' + 'e' * 64 + '.tar.gz'
GOOD = [dict(path=A, bytes=100), dict(path=B, bytes=200), dict(path=C, bytes=300), dict(path=D, bytes=400),
        dict(path=E, bytes=500)]
DF = '1B-blocks Used Avail Mounted on\n'
DF_SIZE = 9_223_372_036_854_775_808               # the size the real mount reports


class FakeSsh:
    """Plays the remote script on a fake mount: {path: ('file', size) | ('link', size) | ('dir', 0)}. It reads
    the entries back from the script's one printf, so it checks the script carries them."""

    def __init__(self, mount, trim_rc=0, cut_after=None, stop_after=None, cut_rc=None, argv_limit=None,
                 stdin_cut=None, drop_list_line=False):
        self.mount, self.trim_rc, self.remote, self.commands = dict(mount), trim_rc, [], []
        self.cut_after, self.stop_after = cut_after, stop_after   # a local timeout, the remote time budget
        self.cut_rc = cut_rc                                      # a cut by a lost connection instead
        self.argv_limit = argv_limit        # the Windows ssh client cuts a long command line (20 Nov 10:06)
        self.stdin_cut = stdin_cut          # standard input cut short (must never run a partial script)
        self.drop_list_line = drop_list_line  # the temporary list file one line short

    def __call__(self, argv, timeout, data=None):
        assert argv[0] == 'ssh' and argv[-2] == 'ubuntu@192.0.2.10', argv
        command = argv[-1]
        self.commands.append(command)
        if command == 'true':
            return subprocess.CompletedProcess(argv, 0, b'', b'')
        if command == 'bash -s':
            script = data.decode('utf-8')
            self.remote.append(script)
            if self.stdin_cut is not None:
                script = script[:self.stdin_cut]
        else:
            assert data is None, 'a command-line script with standard input too'
            self.remote.append(command)
            script = command[:self.argv_limit] if self.argv_limit is not None else command
        if self.trim_rc != 0:
            return subprocess.CompletedProcess(argv, self.trim_rc, b'', b'ssh: connect failed\n')
        if script.startswith('{ ') and not script.endswith('; }\n'):
            # bash parses a brace group whole before running it: a cut group is a syntax error, nothing runs
            return subprocess.CompletedProcess(argv, 2, b'', b'bash: line 1: syntax error: unexpected end of file\n')
        assert re.search(r'end=\$\(\( \$\(date -u \+%s\) \+ (\d+) \)\)', script), script
        used = 10_000 + sum(s for kind, s in self.mount.values())
        out = ['== df before', DF.strip(), '%d %d %d /home/ubuntu/shimmer-filesystem' % (DF_SIZE, used, DF_SIZE - used)]
        found = re.search(r"printf '%s %s\\n' (.*?) > \"\$list\"", script)
        if found is None:
            # the script ends inside the printf (its redirect cut off): printf writes its words to stdout, a
            # missing last argument as empty, and the shell ends there with exit 0, as on 20 Nov 10:06
            words = script.split("printf '%s %s\\n' ", 1)[1].split(' ')
            words += [''] * (len(words) % 2)
            out += ['%s %s' % pair for pair in zip(words[0::2], words[1::2])]
            return subprocess.CompletedProcess(argv, 0, ('\n'.join(out) + '\n').encode('utf-8'), b'')
        words = found.group(1).split(' ')
        pairs = list(zip(words[0::2], words[1::2]))
        written = len(pairs) - (1 if self.drop_list_line else 0)
        out += ['== list', str(written)]
        declared = re.search(r'if \[ "\$n" -ne (\d+) \]; then echo \'LIST_SHORT\'; exit 6; fi', script)
        if declared is not None and int(declared.group(1)) != written:
            out.append('LIST_SHORT')
            return subprocess.CompletedProcess(argv, 6, ('\n'.join(out) + '\n').encode('utf-8'), b'')
        out.append('== trim')
        for n, (path, size) in enumerate(pairs):
            if self.stop_after is not None and n == self.stop_after:
                out.append('STOPPED_AT_TIME')
                break
            out.append('TRY\t%s\t%s\t%d' % (path, size, 1_800_000_000 + 7 * n))
            if self.cut_after is not None and n == self.cut_after:
                partial = ('\n'.join(out) + '\n').encode('utf-8')
                if self.cut_rc is not None:
                    return subprocess.CompletedProcess(argv, self.cut_rc, partial, b'Connection closed\n')
                # subprocess.run kills ssh at the timeout and attaches what it had read
                raise subprocess.TimeoutExpired(argv, timeout, output=partial, stderr=b'')
            kind = self.mount.get(path)
            if kind is None:
                out.append('SKIP_MISSING\t%s\t%s' % (path, size))
            elif kind[0] == 'link':
                out.append('SKIP_LINK\t%s\t%s' % (path, size))
            elif kind[0] == 'dir':
                out.append('SKIP_NOT_FILE\t%s\t%s' % (path, size))
            elif str(kind[1]) != size:
                out.append('SKIP_SIZE\t%s\t%s\t%s' % (path, size, kind[1]))
            else:
                del self.mount[path]
                out.append('DELETED\t%s\t%s' % (path, size))
        out += ['== trim end', str(1_800_000_000 + 7 * len(pairs))]
        used = 10_000 + sum(s for kind, s in self.mount.values())
        out += ['== df after', DF.strip(), '%d %d %d /home/ubuntu/shimmer-filesystem' % (DF_SIZE, used, DF_SIZE - used)]
        return subprocess.CompletedProcess(argv, 0, ('\n'.join(out) + '\n').encode('utf-8'), b'')


MOUNT = {A: ('file', 100), B: ('file', 999), C: ('link', 300), E: ('dir', 0)}   # D is missing


def launch(base, entries=GOOD, ssh=None, provider=None, **kw):
    ledger = base / 'budget_ledger.jsonl'
    if not ledger.exists():
        flc.open_ledger(ledger)
    provider = flc.FakeProvider(ledger) if provider is None else provider
    ssh = FakeSsh(MOUNT) if ssh is None else ssh
    keys = base / 'keys'
    keys.mkdir(exist_ok=True)
    result = ft.execute(list(entries), provider=provider, ssh=ssh, keygen=flc.fake_keygen, clock=flc.Clock(),
                        ledger=ledger, reaped=[ledger], out_dir=base / 'out', key_dir=keys,
                        keep_awake=lambda action: False, now_name='20261120t120000', **kw)
    return result, provider, ssh, ledger


def cli(argv):
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        try:
            return ft.main(argv)
        except SystemExit as exc:
            return exc.code


HEX = 'f' * 64
BAD_PATHS = (
    'project-%s.tar.gz' % HEX,                                  # at the mount root
    'assets-%s.tar' % HEX, 'assets-x.tar.gz',                   # never-touch asset archives
    'image/env-%s.tar.gz' % HEX, 'image/project-%s.tar.gz' % HEX,  # never-touch layers
    'outputs/project-%s.tar.gz' % HEX,                          # outside projects/
    'projects/../assets-%s.tar' % HEX, 'projects/..', 'projects/project-..%s.tar.gz' % HEX,  # dot-dot
    'projects/sub/project-%s.tar.gz' % HEX, 'projects//project-%s.tar.gz' % HEX,  # below projects/
    'projects/project-*.tar.gz', 'projects/project-?%s.tar.gz' % HEX, 'projects/project-[a]%s.tar.gz' % HEX,
    'projects/project-{a,b}.tar.gz', 'projects/~', 'projects/project-%s.tar.gz\\x' % HEX,  # wildcards
    'projects/assets-%s.tar.gz' % HEX,                          # an assets name under projects/
    'projects/project-%s.tar.gz;rm -rf x' % HEX, 'projects/$(id).tar.gz', 'projects/`id`.tar.gz',
    "projects/project-%s'.tar.gz" % HEX, 'projects/project-%s .tar.gz' % HEX, 'projects/a\nb',
    'projects/-rf', 'projects/', 'projects/project-%s.tar' % HEX, 'projects/project-XYZ.tar.gz',
    'projects/notes.txt', '/home/ubuntu/shimmer-filesystem/projects/project-%s.tar.gz' % HEX,
)
BAD_ENTRIES = ([], 'not a list', [dict(path=A)], [dict(path=A, bytes=0)], [dict(path=A, bytes=-1)],
               [dict(path=A, bytes=True)], [dict(path=A, bytes=1.5)], [dict(path=A, bytes='100')],
               [dict(path=A, bytes=1, extra=1)], [dict(path=A, bytes=1), dict(path=A, bytes=1)],
               [dict(path='projects/project-%064x.tar.gz' % i, bytes=1) for i in range(201)])


def proof_validator_refuses_each_bad_path_class(base):
    for bad in BAD_PATHS:
        try:
            ft.validate_list([dict(path=A, bytes=1), dict(path=bad, bytes=1)])
        except ft.TrimRefusal:
            pass
        else:
            raise AssertionError('path admitted: %r' % bad)
    for bad in BAD_ENTRIES:
        try:
            ft.validate_list(bad)
        except ft.TrimRefusal:
            pass
        else:
            raise AssertionError('list admitted: %r' % (bad if len(str(bad)) < 100 else 'long list'))
    # the command line refuses a bad list before any provider call, exit 2
    bad_file = base / 'bad.json'
    bad_file.write_text(json.dumps([dict(path='assets-%s.tar' % HEX, bytes=1)]), encoding='utf-8')
    assert cli(['--list', str(bad_file)]) == 2
    assert cli(['--list', str(bad_file), '--execute']) == 2
    ledger = base / 'budget_ledger.jsonl'
    flc.open_ledger(ledger)
    provider = flc.FakeProvider(ledger)
    try:
        launch(base, entries=[dict(path=A, bytes=1), dict(path='image/x', bytes=1)], provider=provider)
    except ft.TrimRefusal:
        pass
    else:
        raise AssertionError('a never-touch path reached the launch')
    assert provider.calls == [] and flc.events(ledger) == []
    # 200 good entries are admitted
    many = [dict(path='projects/project-%064x.tar.gz' % i, bytes=i + 1) for i in range(200)]
    assert len(ft.validate_list(many)) == 200
    assert ft.validate_list(GOOD[:2]) == GOOD[:2]


EXPECTED_TWO = (
    "{ set -u; test -d /home/ubuntu/shimmer-filesystem/projects || { echo 'projects absent'; exit 3; }; "
    "if test -L /home/ubuntu/shimmer-filesystem/projects; then echo 'projects is a link'; exit 4; fi; "
    "echo '== df before'; timeout 120 df -B1 --output=size,used,avail,target /home/ubuntu/shimmer-filesystem; "
    "end=$(( $(date -u +%s) + 600 )); list=$(mktemp) || exit 5; "
    "printf '%s %s\\n' " + A + " 100 " + B + " 200 > \"$list\"; n=$(wc -l < \"$list\"); echo '== list'; "
    "echo \"$n\"; if [ \"$n\" -ne 2 ]; then echo 'LIST_SHORT'; exit 6; fi; "
    "echo '== trim'; while read -r p b; do "
    "if [ \"$(date -u +%s)\" -ge \"$end\" ]; then echo 'STOPPED_AT_TIME'; break; fi; "
    "f=/home/ubuntu/shimmer-filesystem/\"$p\"; printf 'TRY\\t%s\\t%s\\t%s\\n' \"$p\" \"$b\" \"$(date -u +%s)\"; "
    "if test -L \"$f\"; then printf 'SKIP_LINK\\t%s\\t%s\\n' \"$p\" \"$b\"; "
    "elif ! test -e \"$f\"; then printf 'SKIP_MISSING\\t%s\\t%s\\n' \"$p\" \"$b\"; "
    "elif ! test -f \"$f\"; then printf 'SKIP_NOT_FILE\\t%s\\t%s\\n' \"$p\" \"$b\"; "
    "else s=$(timeout 60 stat -c %s -- \"$f\" 2>/dev/null || echo unknown); "
    "if [ \"$s\" != \"$b\" ]; then printf 'SKIP_SIZE\\t%s\\t%s\\t%s\\n' \"$p\" \"$b\" \"$s\"; "
    "else timeout 300 rm -f -- \"$f\"; r=$?; "
    "if ! test -e \"$f\" && ! test -L \"$f\"; then printf 'DELETED\\t%s\\t%s\\n' \"$p\" \"$b\"; "
    "else printf 'FAILED\\t%s\\t%s\\t%s\\n' \"$p\" \"$b\" \"$r\"; fi; fi; fi; "
    "done < \"$list\"; rm -f -- \"$list\"; echo '== trim end'; date -u +%s; "
    "echo '== df after'; timeout 120 df -B1 --output=size,used,avail,target /home/ubuntu/shimmer-filesystem; }\n")


def proof_script_holds_only_pinned_commands_and_names(base):
    script = ft.trim_script(GOOD[:2], 600)
    assert script == EXPECTED_TWO, script
    for bad in (10, 0, -5, 3601, 600.0, '600', True, '600; rm -rf /'):   # the time slot takes a bounded int only
        try:
            ft.trim_script(GOOD[:2], bad)
        except ft.TrimRefusal:
            continue
        raise AssertionError('time budget admitted: %r' % (bad,))
    # take the filled templates out: only the validated names and their bytes remain
    assert script.startswith(ft.WRAP[0]) and script.endswith(ft.WRAP[1])
    rest = script[len(ft.WRAP[0]):-len(ft.WRAP[1])]
    mount = '/home/ubuntu/shimmer-filesystem'
    for t in (ft.HEADER, ft.DF_BEFORE, ft.LOOP, ft.DF_AFTER):
        piece = t.format(mount=mount)
        assert rest.count(piece) == 1, t
        rest = rest.replace(piece, '')
    head, middle = ft.LIST.split('{seconds}')
    middle, tail = middle.split('{entries}')
    tail, end = tail.split('{count}')
    for piece in (head, middle, tail, end):
        assert rest.count(piece) == 1, piece
        rest = rest.replace(piece, ' ')
    rest = rest.replace(';', ' ').split()
    assert rest == ['600', A, '100', B, '200', '2'], rest
    # no recursive or wildcard deletion anywhere in the command set
    for banned in ('rm -r', 'rm -fr', 'rm -rf', 'rm -R', 'rm -f -r', '-delete', 'find ', 'xargs', 'rm -f -- *', 'eval', '$(cat'):
        assert banned not in script, banned
    assert script.count('rm -f -- ') == 2       # the exact file and the temporary list file
    # the remote command run is exactly that script
    result, provider, ssh, ledger = launch(base, entries=GOOD[:2])
    trim = [p for p in result['phases'] if p['phase'] == 'trim'][0]
    assert trim['remote_seconds'] == trim['timeout_seconds'] - ft.STOP_MARGIN_SECONDS, trim
    assert ssh.remote == [ft.trim_script(GOOD[:2], trim['remote_seconds'])], ssh.remote
    assert set(ssh.commands) == {'true', 'bash -s'}, ssh.commands


def proof_templates_pin(base):
    assert ft.pinned() and ft.templates_digest() == ft.TEMPLATES_SHA256
    for altered in (ft.TEMPLATES[:3] + (ft.LOOP.replace('rm -f --', 'rm -rf --'),) + ft.TEMPLATES[4:],
                    ft.TEMPLATES + ('cat {mount}/secret.txt',)):
        assert ft.templates_digest(templates=altered) != ft.TEMPLATES_SHA256
    old = ft.LOOP
    ft.LOOP = old.replace('rm -f --', 'rm -rf --')
    ft.TEMPLATES = (ft.HEADER, ft.DF_BEFORE, ft.LIST, ft.LOOP, ft.DF_AFTER)
    try:
        try:
            ft.trim_script(GOOD[:2], 600)
        except ft.TrimRefusal as exc:
            assert 'pinned digest' in str(exc), exc
        else:
            raise AssertionError('an altered command set was admitted')
        good = base / 'good.json'
        good.write_text(json.dumps(GOOD[:2]), encoding='utf-8')
        assert cli(['--list', str(good)]) == 2
    finally:
        ft.LOOP = old
        ft.TEMPLATES = (ft.HEADER, ft.DF_BEFORE, ft.LIST, ft.LOOP, ft.DF_AFTER)
    for argv in (['--list', 'x', '--command', 'ls'], ['--list', 'x', '--script', 'x'], ['--li', 'x']):
        assert cli(argv) == 2, argv


def proof_simulated_run_summary(base):
    result, provider, ssh, ledger = launch(base)
    assert result['status'] == 'failed' or result['status'] == 'trimmed', result
    folder = Path(result['folder'])
    summary = json.loads((folder / 'summary.json').read_text(encoding='utf-8'))
    assert summary['deleted_count'] == 1 and summary['deleted_bytes'] == 100, summary
    assert summary['skips_by_reason'] == {'SKIP_SIZE': 1, 'SKIP_LINK': 1, 'SKIP_MISSING': 1, 'SKIP_NOT_FILE': 1}, summary
    assert [r['outcome'] for r in summary['rows']] == ['DELETED', 'SKIP_SIZE', 'SKIP_LINK', 'SKIP_MISSING',
                                                       'SKIP_NOT_FILE'], summary['rows']
    assert summary['rows'][1]['found'] == '999'
    assert summary['df_before']['used'] - summary['df_after']['used'] == 100 == summary['freed_bytes_by_df']
    assert summary['unreported'] == [] and summary['unexpected_lines'] == []
    assert result['status'] == 'trimmed', result
    assert flc.events(ledger) == ['launch_intent', 'launch', 'termination'], flc.events(ledger)
    intent, line, end = [r for r in flc.rows(ledger) if r['event'] != 'budget_open']
    for r in (intent, line, end):
        assert r['instance_name'] == 'shimmer-loop-fs-trim-20261120t120000' and r['purpose'] == 'fs-trim', r
    deadline = ft.guard.instance_reaper.parse_time(intent['deadline_utc']).timestamp()
    assert 0 < deadline - flc.START <= 30 * 60
    assert json.loads((folder / 'entries.json').read_text(encoding='utf-8')) == GOOD
    # an output line for a path not on the list, or a missing outcome, fails the run (still terminated)
    text = (folder / 'trim.txt').read_text(encoding='utf-8')
    odd = ft.summarise(text.replace('== trim end', 'DELETED\tprojects/other.tar.gz\t1\n== trim end'), GOOD)
    assert odd['unexpected_lines'] == ['DELETED\tprojects/other.tar.gz\t1'] and odd['complete'] is False, odd
    short = ft.summarise('\n'.join(l for l in text.splitlines() if not l.startswith('DELETED')), GOOD)
    assert short['unreported'] == [A] and short['in_flight'] == [A] and short['deleted_count'] == 0, short
    assert summary['complete'] is True and summary['tried'] == 5 and summary['slowest_file_seconds'] == 7, summary


def proof_partial_run_is_never_unknown(base):
    # the 20 Nov case: the remote command's ssh call times out after two files; what it had read is kept
    result, provider, ssh, ledger = launch(base, ssh=FakeSsh(MOUNT, cut_after=2))
    assert result['status'] == 'failed' and 'ran past its time' in result['failure']['message'], result
    folder = Path(result['folder'])
    summary = json.loads((folder / 'summary.json').read_text(encoding='utf-8'))
    assert (folder / 'trim.txt').read_bytes().startswith(b'== df before'), 'partial output not saved'
    assert summary['cut_by_local_timeout'] is True and summary['complete'] is False, summary
    assert summary['deleted_count'] == 1 and summary['deleted_bytes'] == 100, summary
    assert summary['skips_by_reason'] == {'SKIP_SIZE': 1}, summary
    assert summary['in_flight'] == [C] and summary['not_tried'] == [D, E], summary
    assert result['summary']['deleted_count'] == 1 and result['summary']['in_flight'] == [C], result['summary']
    trim = [p for p in result['phases'] if p['phase'] == 'trim'][0]
    assert trim['timed_out'] is True and trim['returncode'] is None, trim
    assert provider.status == 'terminated' and result['termination_confirmed'], result
    assert flc.events(ledger) == ['launch_intent', 'launch', 'termination'], flc.events(ledger)
    # the remote loop stops itself at its time budget: nothing in flight, the rest untouched, df after printed
    second = base / 'second'
    second.mkdir()
    result, provider, ssh, ledger = launch(second, ssh=FakeSsh(MOUNT, stop_after=3))
    summary = json.loads((Path(result['folder']) / 'summary.json').read_text(encoding='utf-8'))
    assert result['status'] == 'failed' and 'time budget' in result['failure']['message'], result
    assert summary['stopped_at_time'] is True and summary['in_flight'] == [] and summary['not_tried'] == [D, E]
    assert summary['deleted_count'] == 1 and summary['df_after'] is not None, summary
    # the connection lost after two files (ssh exit 255 with part of the output): the lines are kept too
    third = base / 'third'
    third.mkdir()
    result, provider, ssh, ledger = launch(third, ssh=FakeSsh(MOUNT, cut_after=2, cut_rc=255))
    summary = json.loads((Path(result['folder']) / 'summary.json').read_text(encoding='utf-8'))
    assert result['status'] == 'failed' and 'exited 255' in result['failure']['message'], result
    assert summary['deleted_count'] == 1 and summary['in_flight'] == [C] and summary['not_tried'] == [D, E], summary
    assert provider.status == 'terminated' and result['termination_confirmed'], result


LONG = [dict(path='projects/project-%064x.tar.gz' % (0x9e3779b97f4a7c15 * (i + 1)), bytes=131_947_000 + 37 * i)
        for i in range(90)]                         # the 20 Nov 10:06 shape: 90 entries, 64-hex names, 9 digits
WINDOWS_SSH_LIMIT = 8191


def command_line_transport(base, script):
    """The 20 Nov 10:06 transport: the whole script as the ssh command argument."""
    return base + [script], None


def proof_long_list_arrives_whole(base):
    script = ft.trim_script(LONG, 810)
    assert len(script) > WINDOWS_SSH_LIMIT + 1000, len(script)
    mount = {e['path']: ('file', e['bytes']) for e in LONG}
    # (a) the 10:06 failure reproduced: the script on the command line (unwrapped, as then), cut by the
    # Windows ssh client near 8 KB inside the printf; df and entry lines on stdout, exit 0, no == trim line
    saved = ft.remote_call, ft.WRAP, ft.pinned, ft.MAX_COMMAND_CHARS
    ft.remote_call, ft.WRAP, ft.pinned, ft.MAX_COMMAND_CHARS = command_line_transport, ('', ''), lambda: True, 10 ** 6
    try:
        old = base / 'old'
        old.mkdir()
        ssh = FakeSsh(mount, argv_limit=WINDOWS_SSH_LIMIT)
        result, provider, _, ledger = launch(old, entries=LONG, ssh=ssh)
    finally:
        ft.remote_call, ft.WRAP, ft.pinned, ft.MAX_COMMAND_CHARS = saved
    text = (Path(result['folder']) / 'trim.txt').read_text(encoding='utf-8')
    lines = text.splitlines()
    assert lines[0] == '== df before' and '== trim' not in lines and '== list' not in lines, lines[:5]
    entry_lines = [l for l in lines if l.startswith('projects/project-')]
    last = LONG[len(entry_lines) - 1]
    assert 60 <= len(entry_lines) < 90, len(entry_lines)
    assert entry_lines[-1] != '%s %d' % (last['path'], last['bytes']), entry_lines[-1]   # stops mid-entry
    summary = json.loads((Path(result['folder']) / 'summary.json').read_text(encoding='utf-8'))
    assert summary['reached_trim'] is False and summary['list_lines'] is None and summary['tried'] == 0, summary
    assert summary['deleted_count'] == 0 and len(summary['not_tried']) == 90 and summary['complete'] is False
    assert result['status'] == 'failed' and 'before its trim step' in result['failure']['message'], result
    assert 'nothing was deleted' in result['failure']['message'] and ssh.mount == mount
    assert provider.status == 'terminated' and result['termination_confirmed'], result
    # (b) as built: the script on standard input to `bash -s`, the same client limit has nothing to cut
    new = base / 'new'
    new.mkdir()
    ssh = FakeSsh(mount, argv_limit=WINDOWS_SSH_LIMIT)
    result, provider, _, ledger = launch(new, entries=LONG, ssh=ssh)
    trim = [p for p in result['phases'] if p['phase'] == 'trim'][0]
    assert trim['remote_command'] == 'bash -s' and trim['script_bytes'] > WINDOWS_SSH_LIMIT, trim
    assert set(ssh.commands) == {'true', 'bash -s'} and all(len(c) <= ft.MAX_COMMAND_CHARS for c in ssh.commands)
    assert result['status'] == 'trimmed', result
    summary = json.loads((Path(result['folder']) / 'summary.json').read_text(encoding='utf-8'))
    assert summary['complete'] and summary['list_lines'] == 90 and summary['deleted_count'] == 90, summary
    assert [r['path'] for r in summary['rows']] == [e['path'] for e in LONG] and ssh.mount == {}
    # (c) standard input cut short: the brace group is a syntax error, nothing runs, the run refuses
    third = base / 'third'
    third.mkdir()
    ssh = FakeSsh(mount, stdin_cut=5000)
    result, provider, _, ledger = launch(third, entries=LONG, ssh=ssh)
    assert result['status'] == 'failed' and 'exited 2' in result['failure']['message'], result
    assert ssh.mount == mount and result['summary']['tried'] == 0, result['summary']
    # (d) the list file one line short: LIST_SHORT before the loop, a clear refusal, nothing touched
    fourth = base / 'fourth'
    fourth.mkdir()
    ssh = FakeSsh(mount, drop_list_line=True)
    result, provider, _, ledger = launch(fourth, entries=LONG, ssh=ssh)
    assert result['status'] == 'failed' and 'LIST_SHORT' in result['failure']['message'], result
    assert '89 lines for 90 entries' in result['failure']['message'] and ssh.mount == mount, result
    # the command-line guard: a script on the ssh argument is refused before it is sent
    fifth = base / 'fifth'
    fifth.mkdir()
    saved = ft.remote_call
    ft.remote_call = command_line_transport
    try:
        ssh = FakeSsh(mount)
        result, provider, _, ledger = launch(fifth, entries=LONG, ssh=ssh)
    finally:
        ft.remote_call = saved
    assert result['status'] == 'failed' and 'standard input' in result['failure']['message'], result
    assert ssh.commands == ['true'] and provider.status == 'terminated', ssh.commands


def proof_finally_terminates_on_failure(base):
    result, provider, ssh, ledger = launch(base, ssh=FakeSsh(MOUNT, trim_rc=255))
    assert result['status'] == 'failed' and result['failure']['error_type'] == 'TrimRefusal', result
    assert provider.status == 'terminated', provider.status
    assert flc.events(ledger) == ['launch_intent', 'launch', 'termination'], flc.events(ledger)
    assert result['termination_confirmed'] and provider.keys == [] and result['ssh_key_removed'] is True
    assert result['own_instance_absent'] is True and not (base / 'keys' / 'ssh_identity').exists()
    assert not Path(str(ledger) + '.lock').exists()


PROOFS = [proof_validator_refuses_each_bad_path_class, proof_script_holds_only_pinned_commands_and_names,
          proof_templates_pin, proof_simulated_run_summary, proof_partial_run_is_never_unknown,
          proof_long_list_arrives_whole, proof_finally_terminates_on_failure]

ORIGINAL_SUMMARISE = ft.summarise


def summarise_discarding_a_cut(text, entries, cut=False):
    """The 20 Nov behaviour: a cut command's output thrown away."""
    return ORIGINAL_SUMMARISE('' if cut else text, entries, cut=cut)


def run(proof):
    with tempfile.TemporaryDirectory() as t:
        proof(Path(t))


def patch_attr(obj, name, value):
    def apply():
        old = getattr(obj, name)
        setattr(obj, name, value)
        return lambda: setattr(obj, name, old)
    return apply


def patch_both(*patches):
    """Apply several patches; returns one restore that undoes them in reverse order."""
    restores = [apply() for apply in patches]
    return lambda: [restore() for restore in reversed(restores)]


NEUTRALISE = {
    # the archive name rule widened to anything after projects/
    'proof_validator_refuses_each_bad_path_class': patch_attr(ft, 'validate_entry', lambda e: dict(e)),
    # the entries no longer quoted into the list template (an extra command slips in)
    'proof_script_holds_only_pinned_commands_and_names': patch_attr(
        ft, 'LIST', ft.LIST.replace('> "$list"', '> "$list"; ls {entries}')),
    # the pin no longer checked
    'proof_templates_pin': patch_attr(ft, 'pinned', lambda: True),
    # the parser reads every line as DELETED
    'proof_simulated_run_summary': patch_attr(ft, 'OUTCOMES', ('DELETED',)),
    # a timed-out command's partial output thrown away (the 20 Nov 09:32 run)
    'proof_partial_run_is_never_unknown': patch_attr(ft, 'summarise', summarise_discarding_a_cut),
    # the script back on the ssh command line (the 20 Nov 10:06 transport), its length guard lifted
    'proof_long_list_arrives_whole': lambda: patch_both(patch_attr(ft, 'remote_call', command_line_transport),
                                                        patch_attr(ft, 'MAX_COMMAND_CHARS', 10 ** 6)),
    # termination never confirmed: the instance stays up after a failed trim
    'proof_finally_terminates_on_failure': patch_attr(ft, 'terminate_confirmed',
                                                       lambda provider, iid, clock, limit=0: None),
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


# ---- D-956 D2: the exact-full-path allowlist and the asset tar verification -------------------------------------
T = 'assets-' + '1' * 64 + '.tar'                    # the archive to remove
R1, R2 = ft.REFERENCE_ARCHIVES                        # the only two references a verification may read
SHA1, SHA2 = 'a' * 64, 'b' * 64
ENV1 = 'image/env/' + '4' * 64
ENV2 = 'image/env/' + '5' * 64
ENV3 = 'image/env/' + '6' * 64
ENV4 = 'image/env/' + '7' * 64
KEEP_A = 'assets-750cf50d' + '0' * 56 + '.tar'      # never-touch names, other than the real ones
KEEP_B = 'assets-b9882e77' + '0' * 56 + '.tar'
KEEP_ENV = 'image/env/6950eca2' + '0' * 56           # the env layer in use
ALLOW_KW = dict(cap_usd=5.0, forecast_minutes=30.0, deadline_minutes=45.0)
WHY = dict(reason='fixture', decision='D-956')
DROP = object()                                       # an entry key left out


def file_entry(path=T, size=5000, **extra):
    entry = dict(path=path, kind='file', bytes=size, verify_in=[R1, R2], expect_sha256={R1: SHA1, R2: SHA2}, **WHY)
    entry.update(extra)
    return {k: v for k, v in entry.items() if v is not DROP}


def dir_entry(path=ENV1, du=7000, files=3, **extra):
    return dict(path=path, kind='dir', du_bytes=du, files=files, **WHY, **extra)


VERIFIED = file_entry()


class FakeAllowSsh:
    """Plays the allowlist script on a fake mount {path: ('file', size) | ('link',) | ('other',) |
    ('dir', files, du, odd)} (odd: False, True, or 'error' for a find that exits nonzero). It reads the entries
    and the verify arguments back from the script and applies the script's own tests (`-ne N` of the verify, the
    parent-link loop, the find exit test), so it checks the script carries them. verify: {'target': set of
    member hashes, 'refs': {name: (set, whole-file sha)}, 'other': members that are not files}."""

    def __init__(self, mount, verify=None, verify_rc=None, no_time=False, trim_rc=0):
        self.mount, self.verify, self.verify_rc, self.no_time = dict(mount), verify, verify_rc, no_time
        self.remote, self.commands, self.trim_rc = [], [], trim_rc

    def used(self):
        return 10_000 + sum(v[1] if v[0] == 'file' else v[2] if v[0] == 'dir' else 0 for v in self.mount.values())

    def df(self, label):
        used = self.used()
        return ['== df ' + label, DF.strip(), '%d %d %d /home/ubuntu/shimmer-filesystem' % (DF_SIZE, used, DF_SIZE - used)]

    def __call__(self, argv, timeout, data=None):
        assert argv[0] == 'ssh' and argv[-2] == 'ubuntu@192.0.2.10', argv
        command = argv[-1]
        self.commands.append(command)
        if command == 'true':
            return subprocess.CompletedProcess(argv, 0, b'', b'')
        assert command == 'bash -s', command
        script = data.decode('utf-8')
        self.remote.append(script)
        if self.trim_rc != 0:
            return subprocess.CompletedProcess(argv, self.trim_rc, b'', b'ssh: connect failed\n')
        done = lambda rc, out: subprocess.CompletedProcess(argv, rc, ('\n'.join(out) + '\n').encode('utf-8'), b'')
        words = re.search(r"printf '%s %s %s %s\\n' (.*?) > \"\$list\"", script).group(1).split(' ')
        entries = [tuple(words[i:i + 4]) for i in range(0, len(words), 4)]
        out = self.df('before') + ['== list', str(len(entries))]
        declared = int(re.search(r'-ne (\d+) \]; then echo \'LIST_SHORT\'', script).group(1))
        if declared != len(entries):
            return done(6, out + ['LIST_SHORT'])
        if '== verify' in script:
            args = re.search(r"python3 -I -c '[^']*' (.*?) \); vr=\$\?", script, re.S).group(1).split()
            assert 'python3 -I -c' in script and 'cd /home' not in script, 'verify must run isolated, without a cd'
            base_name = lambda x: x.rsplit('/', 1)[-1]
            assert all(a.startswith('/home/ubuntu/shimmer-filesystem/') for a in args[:1] + args[2:2 + int(args[1])])
            target, nrefs = base_name(args[0]), int(args[1])
            refs = [base_name(x) for x in args[2:2 + nrefs]]
            expect = dict((base_name(k), v) for k, v in (a.split('=') for a in args[2 + nrefs:]))
            threshold = int(re.search(r'if \[ "\$vr" -ne (\d+) \]; then echo \'VERIFY_FAILED\'', script).group(1))
            out.append('== verify')
            vr = self.verify_rc
            if self.no_time:
                out.append('VERIFY_NO_TIME')
                vr = 7
            elif vr is None and set(expect) != set(refs):
                out.append('VERIFY_NO_EXPECTED_HASH')
                vr = 7
            elif vr is None:
                v = self.verify
                union = set().union(*[v['refs'][r][0] for r in refs])
                missing = v['target'] - union
                out.append('VERIFY_TARGET\t%s\t%d\t%d\t%d' % (args[0], len(v['target']) + 1, len(v['target']), v.get('other', 0)))
                bad = False
                for r in refs:
                    out.append('VERIFY_REF\t%s\t%d\t%s' % ('/home/ubuntu/shimmer-filesystem/' + r, len(v['refs'][r][0]), v['refs'][r][1]))
                    if expect[r] != v['refs'][r][1]:
                        bad = True
                        out.append('VERIFY_SHA_MISMATCH\t%s' % ('/home/ubuntu/shimmer-filesystem/' + r))
                out.append('VERIFY_MISSING\t%d\t%s' % (len(missing), ','.join(sorted(missing)[:5])))
                vr = 7 if (missing or v.get('other') or bad) else 0
                if vr == 0:
                    out.append('VERIFY_OK')
            out.append('VERIFY_EXIT %d' % vr)
            if vr != threshold:                       # the script's own test: exits 7 before any deletion
                out += ['VERIFY_FAILED'] + self.df('after')
                return done(7, out)
        parent_check = 'then pl=1; fi; done' in script
        find_check = '"$fo" -ne 0' in script
        out.append('== trim')
        for n, (p, b, k, files) in enumerate(entries):
            out.append('TRY\t%s\t%s\t%d' % (p, b, 1_800_000_000 + 7 * n))
            kind = self.mount.get(p)
            parents = ['/'.join(p.split('/')[:i]) for i in range(1, len(p.split('/')))]
            linked = parent_check and any(self.mount.get(q) == ('link',) for q in parents)
            if linked or (kind is not None and kind[0] == 'link'):
                out.append('SKIP_LINK\t%s\t%s' % (p, b))
            elif kind is None:
                out.append('SKIP_MISSING\t%s\t%s' % (p, b))
            elif (k == 'file') != (kind[0] == 'file'):
                out.append('SKIP_NOT_FILE\t%s\t%s' % (p, b))
            elif k == 'file':
                if str(kind[1]) != b:
                    out.append('SKIP_SIZE\t%s\t%s\t%s' % (p, b, kind[1]))
                else:
                    del self.mount[p]
                    out.append('DELETED\t%s\t%s' % (p, b))
            else:
                _, c, d, odd = kind
                out.append('DIR_RECORD\t%s\t%s\t%d\t%d' % (p, b, c, d))
                if odd is True or (odd == 'error' and find_check):
                    out.append('SKIP_ODD\t%s\t%s' % (p, b))
                elif str(c) != files or str(d) != b:
                    out.append('SKIP_SIZE\t%s\t%s\t%s' % (p, b, '%d/%d' % (d, c)))
                else:
                    del self.mount[p]
                    out.append('DELETED\t%s\t%s\t%d' % (p, b, c))
        out += ['== trim end', str(1_800_000_000 + 7 * len(entries))] + self.df('after')
        return done(0, out)


def launch_allow(base, allowlist, ssh=None, provider=None, **kw):
    ledger = base / 'budget_ledger.jsonl'
    if not ledger.exists():
        flc.open_ledger(ledger)
    provider = flc.FakeProvider(ledger) if provider is None else provider
    keys = base / 'keys'
    keys.mkdir(exist_ok=True)
    options = dict(ALLOW_KW, **kw)
    result = ft.execute([], allowlist=allowlist, provider=provider, ssh=ssh, keygen=flc.fake_keygen, clock=flc.Clock(),
                        ledger=ledger, reaped=[ledger], out_dir=base / 'out', key_dir=keys,
                        keep_awake=lambda action: False, now_name='20261125t200000', **options)
    return result, provider, ssh, ledger


H_OK = {'h%02d' % i for i in range(6)}
GOOD_VERIFY = dict(target=set(sorted(H_OK)[:4]), refs={R1: (H_OK, SHA1), R2: ({'zz'}, SHA2)})
FULL_MOUNT = {T: ('file', 5000), ENV1: ('dir', 3, 7000, False), ENV2: ('dir', 3, 7000, True), ENV3: ('link',),
              R1: ('file', 111), R2: ('file', 222), KEEP_A: ('file', 333), KEEP_B: ('file', 444)}
OTHER_ASSET = 'assets-' + '8' * 64 + '.tar'
BAD_ALLOW = (
    [file_entry('assets-*.tar')], [file_entry('assets-' + '1' * 8 + '.tar')],                     # a prefix or glob
    [file_entry('assets-' + '1' * 64 + '.tar.gz')], [file_entry('assets-' + '1' * 64)],         # not the exact shape
    [file_entry('projects/project-' + 'a' * 64 + '.tar.gz')], [file_entry('project-' + 'a' * 64 + '.tar')],
    [file_entry('image/model/' + '1' * 64)], [dict(dir_entry(), path='image/model/' + '1' * 64)],
    [dict(dir_entry(), path='image/wheels/' + '1' * 64)], [dict(dir_entry(), path='image/env')],
    [dict(dir_entry(), path='image/env/' + '4' * 8)], [dict(dir_entry(), path='image/env/' + '4' * 64 + '/sub')],
    [dict(dir_entry(), path='image/env/*')], [dict(dir_entry(), path='image/docker')],
    [dict(dir_entry(), path='image/env/' + '4' * 64 + '/..')], [file_entry('../' + T)], [file_entry('/' + T)],
    [file_entry(KEEP_A)], [file_entry(KEEP_B)], [dict(dir_entry(), path=KEEP_ENV)],              # never-touch, listed
    [file_entry(R1)], [file_entry(R2)], [file_entry(KEEP_A.upper())],
    [dict(file_entry(), path='image/env/' + 'b9882e77' + '1' * 56)],
    [dict(file_entry(), kind='link')], [dict(file_entry(), kind='dir')], [dict(dir_entry(), kind='file')],
    [file_entry(size=0)], [file_entry(size=True)], [file_entry(size='5')], [file_entry(size=1.5)],
    [dir_entry(du=0)], [dir_entry(files=0)], [dir_entry(files=True)], [dict(dir_entry(), bytes=5)],
    [dict(file_entry(), du_bytes=5)], [dict(file_entry(), files=2)],
    [dict(file_entry(), reason='')], [{k: v for k, v in file_entry().items() if k != 'decision'}],
    [dict(file_entry(), extra=1)], [dict(file_entry(), reason='x\ny')],
    # verification is required for every file entry, with exactly the two kept archives and a hash for each
    [file_entry(verify_in=DROP, expect_sha256=DROP)], [file_entry(verify_in=DROP)], [file_entry(verify_in=[])],
    [file_entry(verify_in=[R1])], [file_entry(verify_in=[R2], expect_sha256={R2: SHA2})],
    [file_entry(verify_in=[R1, R1])], [file_entry(verify_in=[R1, R2, OTHER_ASSET])],
    [file_entry(verify_in=[R1, OTHER_ASSET], expect_sha256={R1: SHA1, OTHER_ASSET: SHA2})],
    [file_entry(verify_in=[R1, KEEP_B], expect_sha256={R1: SHA1, KEEP_B: SHA2})],
    [file_entry(verify_in=['assets-*.tar', R2])], [file_entry(verify_in=[R1, 'projects/x.tar'])],
    [file_entry(verify_in=[R1, R2, T])], [file_entry(verify_in=[R1, R2], expect_sha256={R1: SHA1, R2: SHA2, T: SHA1})],
    [file_entry(expect_sha256=DROP)], [file_entry(expect_sha256={})], [file_entry(expect_sha256={R1: SHA1})],
    [file_entry(expect_sha256={R1: SHA1, R2: 'B' * 64})], [file_entry(expect_sha256={R1: SHA1, R2: 'b' * 8})],
    [file_entry(expect_sha256={R1: SHA1, OTHER_ASSET: SHA2})], [file_entry(expect_sha256={R1: SHA1, R2: 5})],
    [dir_entry(verify_in=[R1, R2])], [dir_entry(expect_sha256={R1: SHA1})],
    [file_entry(), file_entry(path=OTHER_ASSET)],                                               # two file entries
    [file_entry(), file_entry()], [], 'not a list', [dir_entry('image/env/%064x' % i) for i in range(6)],
)


def proof_allowlist_validator_refuses_each_bad_entry_class(base):
    for bad in BAD_ALLOW:
        try:
            ft.validate_allowlist(bad)
        except ft.TrimRefusal:
            pass
        else:
            raise AssertionError('allowlist admitted: %r' % (bad,))
    good = ft.validate_allowlist([VERIFIED, dir_entry(), dir_entry(ENV2, 9, 1)])
    assert [e['path'] for e in good] == [T, ENV1, ENV2] and sorted(good[0]['verify_in']) == sorted([R1, R2])
    assert good[0]['expect_sha256'] == {R1: SHA1, R2: SHA2}
    assert ft.validate_allowlist([file_entry(verify_in=[R2, R1])])[0]['bytes'] == 5000     # either order
    assert len(ft.validate_allowlist([dir_entry('image/env/%064x' % i) for i in range(5)])) == 5
    # the list path never reaches the allowlist shapes: an assets name or a folder is still refused by --list
    for entry in ([dict(path=T, bytes=1)], [dict(path=ENV1, bytes=1)]):
        try:
            ft.validate_list(entry)
        except ft.TrimRefusal:
            continue
        raise AssertionError('--list admitted an allowlist path')
    # the command line: refused before any provider call (exit 2); the two inputs exclude each other
    ledger = base / 'budget_ledger.jsonl'
    flc.open_ledger(ledger)
    provider = flc.FakeProvider(ledger)
    for bad in (BAD_ALLOW[0], BAD_ALLOW[17], BAD_ALLOW[18], BAD_ALLOW[19], [file_entry(verify_in=DROP)],
                [file_entry(expect_sha256=DROP)]):
        f = base / 'bad.json'
        f.write_text(json.dumps(bad), encoding='utf-8')
        assert cli(['--allowlist', str(f)]) == 2 and cli(['--allowlist', str(f), '--execute']) == 2
        try:
            launch_allow(base, bad, provider=provider, ssh=FakeAllowSsh({}))
        except ft.TrimRefusal:
            pass
        else:
            raise AssertionError('a bad allowlist reached the launch')
    assert provider.calls == [] and flc.events(ledger) == []
    f = base / 'good.json'
    f.write_text(json.dumps([VERIFIED]), encoding='utf-8')
    assert cli(['--allowlist', str(f)]) == 0
    assert cli(['--allowlist', str(f), '--list', str(f)]) == 2 and cli([]) == 2


RM_DIR = 'rm -r -f --one-file-system -- "$f"; r=$?'


def proof_allowlist_script_is_pinned_and_exact(base):
    entries = [VERIFIED, dir_entry(), dir_entry(ENV2, 9, 1)]
    script = ft.allow_script(entries, 2000)
    assert script.startswith(ft.WRAP[0]) and script.endswith(ft.WRAP[1])
    for e in entries:
        assert script.count(e['path']) >= 1
    for ref in (R1, R2):
        assert script.count(ref) >= 1, ref
    assert "printf '%%s %%s %%s %%s\\n' %s 5000 file 0 %s 7000 dir 3 %s 9 dir 1 > \"$list\"" % (T, ENV1, ENV2) in script
    M = '/home/ubuntu/shimmer-filesystem/'
    assert ' %s%s=%s %s%s=%s ' % (M, R1, SHA1, M, R2, SHA2) in script and 'python3 -I -c' in script
    assert 'cd /home' not in script and ' %s%s 2 ' % (M, T) in script
    # the only recursive removal is one exact folder path, on one file system; no glob, find -delete, xargs, eval
    assert script.count(RM_DIR) == 1 and script.count('rm -r') == 1, script.count('rm -r')
    for banned in ('rm -rf', 'rm -fr', 'rm -R', '-delete', 'xargs', 'eval', ' * ', '"$f"/'):
        assert banned not in script, banned
    # without a file entry there is no verify step and no python
    plain = ft.allow_script([dir_entry(), dir_entry(ENV2, 9, 1)], 2000)
    assert 'python3' not in plain and '== verify' not in plain and 'VERIFY' not in plain
    for bad in (10, 0, 3601, 600.0, '600', True):
        try:
            ft.allow_script(entries, bad)
        except ft.TrimRefusal:
            continue
        raise AssertionError('time budget admitted: %r' % (bad,))
    # the pin covers the allowlist templates; an altered one is never run
    assert ft.pinned()
    old = ft.ALLOW_LOOP
    ft.ALLOW_LOOP = old.replace('rm -r -f --one-file-system -- ', 'rm -r -f -- /x/ ')
    ft.ALLOW_TEMPLATES = (ft.ALLOW_HEADER, ft.ALLOW_LIST, ft.ALLOW_VERIFY, ft.ALLOW_LOOP)
    try:
        try:
            ft.allow_script(entries, 2000)
        except ft.TrimRefusal as exc:
            assert 'pinned digest' in str(exc), exc
        else:
            raise AssertionError('an altered allowlist command set was admitted')
    finally:
        ft.ALLOW_LOOP = old
        ft.ALLOW_TEMPLATES = (ft.ALLOW_HEADER, ft.ALLOW_LIST, ft.ALLOW_VERIFY, ft.ALLOW_LOOP)
    assert ft.pinned()
    # the script run is exactly the built one, on standard input
    ssh = FakeAllowSsh(FULL_MOUNT, verify=GOOD_VERIFY)
    result, provider, ssh, ledger = launch_allow(base, [VERIFIED], ssh=ssh)
    trim = [p for p in result['phases'] if p['phase'] == 'trim'][0]
    assert ssh.remote == [ft.allow_script([VERIFIED], trim['remote_seconds'])] and set(ssh.commands) == {'true', 'bash -s'}
    assert trim['remote_seconds'] == trim['timeout_seconds'] - ft.STOP_MARGIN_SECONDS and trim['timeout_seconds'] > ft.TRIM_SECONDS


def proof_allowlist_run_records_each_outcome(base):
    entries = [dir_entry(ENV1), dir_entry(ENV2), dir_entry(ENV3), dir_entry(ENV4), file_entry(T)]
    mount = dict(FULL_MOUNT, **{ENV4: ('dir', 9, 7000, False)})        # ENV4: 9 files listed as 3
    ssh = FakeAllowSsh(mount, verify=GOOD_VERIFY)
    result, provider, ssh, ledger = launch_allow(base, entries, ssh=ssh)
    assert result['status'] == 'trimmed' and result['mode'] == 'allowlist', result
    summary = json.loads((Path(result['folder']) / 'summary.json').read_text(encoding='utf-8'))
    assert [r['outcome'] for r in summary['rows']] == ['DELETED', 'SKIP_ODD', 'SKIP_LINK', 'SKIP_SIZE', 'DELETED'], summary['rows']
    assert summary['rows'][0]['found'] == '3' and summary['rows'][3]['found'] == '7000/9'
    # a folder's file count and du are on the record before anything is removed, also for the ones kept
    assert summary['dir_records'] == {ENV1: dict(files='3', du_bytes='7000'), ENV2: dict(files='3', du_bytes='7000'),
                                      ENV4: dict(files='9', du_bytes='7000')}, summary['dir_records']
    assert summary['deleted_count'] == 2 and summary['deleted_bytes'] == 7000 + 5000 and summary['verify']['ok']
    # only the exact listed paths were touched; the references, the kept archives and the link target stay
    assert set(ssh.mount) == {ENV2, ENV3, ENV4, R1, R2, KEEP_A, KEEP_B}, sorted(ssh.mount)
    assert summary['complete'] and flc.events(ledger) == ['launch_intent', 'launch', 'termination']
    assert json.loads((Path(result['folder']) / 'entries.json').read_text(encoding='utf-8'))[0]['path'] == ENV1
    assert provider.status == 'terminated' and result['termination_confirmed']
    # a file entry keeps the regular-file-of-the-listed-size rule; a folder entry on a file is SKIP_NOT_FILE
    second = base / 'second'
    second.mkdir()
    ssh = FakeAllowSsh({T: ('file', 4999), ENV1: ('file', 7000)}, verify=GOOD_VERIFY)
    result, *_ = launch_allow(second, [file_entry(T), dir_entry(ENV1), dir_entry(ENV2)], ssh=ssh)
    summary = json.loads((Path(result['folder']) / 'summary.json').read_text(encoding='utf-8'))
    assert summary['skips_by_reason'] == {'SKIP_SIZE': 1, 'SKIP_NOT_FILE': 1, 'SKIP_MISSING': 1}, summary
    assert summary['deleted_count'] == 0 and len(ssh.mount) == 2
    # a line for a path not listed fails the run
    text = (Path(result['folder']) / 'trim.txt').read_text(encoding='utf-8')
    odd = ft.summarise(text.replace('== trim end', 'DELETED\timage/env/x\t1\n== trim end'),
                       [dict(path=T, bytes=5000)])
    assert odd['unexpected_lines'] and odd['complete'] is False


def proof_folder_branch_guards(base):
    """image or image/env a link, a find that exits nonzero, and rm on one file system only."""
    script = ft.allow_script([dir_entry()], 2000)
    assert script.count('--one-file-system') == 1 and script.count('rm -r') == 1
    assert script.count('rm -r -f --one-file-system -- ') == 1
    mount = {'image': ('link',), ENV1: ('dir', 3, 7000, False), ENV2: ('dir', 3, 7000, 'error')}
    ssh = FakeAllowSsh(mount)
    result, *_ = launch_allow(base, [dir_entry(ENV1)], ssh=ssh)
    summary = json.loads((Path(result['folder']) / 'summary.json').read_text(encoding='utf-8'))
    assert summary['skips_by_reason'] == {'SKIP_LINK': 1} and summary['deleted_count'] == 0 and ENV1 in ssh.mount, summary
    second = base / 'second'
    second.mkdir()
    ssh = FakeAllowSsh({'image/env': ('link',), ENV1: ('dir', 3, 7000, False)})
    result, *_ = launch_allow(second, [dir_entry(ENV1)], ssh=ssh)
    assert ssh.mount[ENV1] and result['summary']['skips_by_reason'] == {'SKIP_LINK': 1}, result['summary']
    third = base / 'third'
    third.mkdir()
    ssh = FakeAllowSsh({ENV2: ('dir', 3, 7000, 'error')})            # find ended nonzero: the folder is kept
    result, *_ = launch_allow(third, [dir_entry(ENV2)], ssh=ssh)
    assert result['summary']['skips_by_reason'] == {'SKIP_ODD': 1} and ENV2 in ssh.mount, result['summary']


def proof_verify_passing_run_prints_hashes_and_deletes(base):
    ssh = FakeAllowSsh(FULL_MOUNT, verify=GOOD_VERIFY)
    result, provider, ssh, ledger = launch_allow(base, [VERIFIED, dir_entry()], ssh=ssh)
    assert result['status'] == 'trimmed', result
    summary = json.loads((Path(result['folder']) / 'summary.json').read_text(encoding='utf-8'))
    v = summary['verify']
    assert v['ok'] is True and v['missing'] == 0 and v['exit'] == 0 and v['sha_mismatch'] == [], v
    assert [r['sha256'] for r in v['refs']] == [SHA1, SHA2] and v['refs'][0]['path'] == '/home/ubuntu/shimmer-filesystem/' + R1, v
    assert v['target']['path'] == '/home/ubuntu/shimmer-filesystem/' + T and summary['verify_failed'] is False and summary['complete'] is True
    assert summary['deleted_count'] == 2 and T not in ssh.mount and ENV1 not in ssh.mount and R1 in ssh.mount
    assert 'VERIFY_OK' in (Path(result['folder']) / 'trim.txt').read_text(encoding='utf-8')
    assert flc.events(ledger) == ['launch_intent', 'launch', 'termination']


def proof_failed_verification_deletes_nothing(base):
    cases = {
        'a member missing from every reference': dict(verify=dict(GOOD_VERIFY, target=H_OK | {'novel'})),
        'a reference hash differs from the expected one': dict(verify=dict(GOOD_VERIFY, refs={
            R1: (H_OK, 'c' * 64), R2: ({'zz'}, SHA2)})),
        'a member that is not a regular file': dict(verify=dict(GOOD_VERIFY, other=1)),
        'the verify timed out': dict(verify_rc=124),
        'no time left for the verify': dict(no_time=True),
    }
    for n, (label, kw) in enumerate(cases.items()):
        folder = base / ('case%d' % n)
        folder.mkdir()
        ssh = FakeAllowSsh(FULL_MOUNT, **kw)
        before = dict(ssh.mount)
        # a second entry that would be deleted on its own: a failed verify stops all of them
        result, provider, ssh, ledger = launch_allow(folder, [VERIFIED, dir_entry()], ssh=ssh)
        assert result['status'] == 'failed' and 'verification failed' in result['failure']['message'], (label, result)
        assert 'nothing was deleted' in result['failure']['message'], label
        assert ssh.mount == before, label                         # nothing deleted anywhere
        summary = json.loads((Path(result['folder']) / 'summary.json').read_text(encoding='utf-8'))
        assert summary['verify_failed'] is True and summary['deleted_count'] == 0 and summary['tried'] == 0, (label, summary)
        assert summary['complete'] is False and summary['df_after'] is not None, label
        assert provider.status == 'terminated' and result['termination_confirmed'], label
        assert flc.events(ledger) == ['launch_intent', 'launch', 'termination'], label
    # a VERIFY_OK line with a failing exit, or with a surprise line, is never read as passed
    head = ['VERIFY_TARGET\tx\t1\t1\t0', 'VERIFY_MISSING\t0\t', 'VERIFY_OK']
    assert ft.summarise_verify(head + ['VERIFY_EXIT 7'])['ok'] is False
    assert ft.summarise_verify(head + ['VERIFY_EXIT 0', 'surprise'])['ok'] is False
    assert ft.summarise_verify(head + ['VERIFY_EXIT 0'])['ok'] is True


def make_tar(path, members, links=()):
    import io
    import tarfile
    with tarfile.open(path, 'w') as t:
        for member, data in members.items():
            info = tarfile.TarInfo(member)
            info.size = len(data)
            t.addfile(info, io.BytesIO(data))
        for member in links:
            info = tarfile.TarInfo(member)
            info.type = tarfile.SYMTYPE
            info.linkname = 'a'
            t.addfile(info)
    return path


def sha_of(path):
    import hashlib
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def proof_verify_program_runs_on_real_tars(base):
    """The pinned python program itself, executed locally on small tar files: it passes for a subset, prints the
    reference's whole-file SHA-256 (equal to hashlib's), and exits 7 for a missing member, a wrong or absent
    expected hash, a symlink member, an empty target and a reference that is a link."""
    same = {'a': b'alpha' * 5000, 'b': b'beta' * 700, 'dup': b'alpha' * 5000, 'empty': b''}
    ref1 = make_tar(base / 'ref1.tar', dict(same, extra=b'x' * 50_000))
    ref2 = make_tar(base / 'ref2.tar', {'c': b'gamma' * 100})
    target = make_tar(base / 'target.tar', {'sub/a': same['a'], 'c2': b'gamma' * 100, 'e': b''})
    novel = make_tar(base / 'novel.tar', {'a': same['a'], 'zz': b'not elsewhere'})
    linked = make_tar(base / 'linked.tar', {'a': same['a']}, links=['ln'])
    digest = sha_of(ref1)

    def run(tar, refs, expect='right'):
        names = [r.name for r in refs]
        if expect == 'right':
            expect = [(r.name, sha_of(r)) for r in refs]
        return subprocess.run([sys.executable, '-c', ft.PY_VERIFY, tar.name, str(len(names)), *names,
                               *['%s=%s' % kv for kv in expect]], cwd=base, capture_output=True, text=True, timeout=60, creationflags=no_window())
    ok = run(target, [ref1, ref2])
    assert ok.returncode == 0 and 'VERIFY_OK' in ok.stdout, ok
    lines = ok.stdout.splitlines()
    assert ('VERIFY_REF\tref1.tar\t5\t%s' % digest) in lines, lines        # the whole-file hash, drained to the end
    assert 'VERIFY_MISSING\t0\t' in lines and lines[0] == 'VERIFY_TARGET\ttarget.tar\t3\t3\t0', lines
    parsed = ft.summarise_verify(lines + ['VERIFY_EXIT 0'])
    assert parsed['ok'] and parsed['refs'][0]['sha256'] == digest
    assert run(target, [ref1]).returncode == 7                                  # 'c2' is only in ref2
    miss = run(novel, [ref1, ref2])
    assert miss.returncode == 7 and 'VERIFY_MISSING\t1\t' in miss.stdout and 'VERIFY_OK' not in miss.stdout, miss
    wrong = run(target, [ref1, ref2], [('ref1.tar', '0' * 64), ('ref2.tar', sha_of(ref2))])
    assert wrong.returncode == 7 and 'VERIFY_SHA_MISMATCH\tref1.tar' in wrong.stdout, wrong
    for partial in ([], [('ref1.tar', digest)], [('ref2.tar', sha_of(ref2))]):  # a hash missing for a reference
        none = run(target, [ref1, ref2], partial)
        assert none.returncode == 7 and 'VERIFY_NO_EXPECTED_HASH' in none.stdout and 'VERIFY_OK' not in none.stdout, none
    assert run(linked, [ref1]).returncode == 7                                   # a link member is not a file
    # tarfile stops silently at the first zero block or a bad header: bytes after that point are never checked
    joined = base / 'joined.tar'
    joined.write_bytes(target.read_bytes() + novel.read_bytes())                 # two archives end to end
    both = run(joined, [ref1, ref2])
    assert both.returncode == 7 and 'VERIFY_TRAILING\tjoined.tar' in both.stdout and 'VERIFY_OK' not in both.stdout, both
    joined_ref = base / 'joined_ref.tar'
    joined_ref.write_bytes(ref1.read_bytes() + make_tar(base / 'extra.tar', {'c2': b'gamma' * 100}).read_bytes())
    assert run(target, [joined_ref, ref2]).returncode == 7                       # a reference with a second archive
    good_two = make_tar(base / 'two.tar', {'m1': b'first' * 400, 'm2': b'second' * 400})
    assert run(good_two, [good_two]).returncode == 0
    raw = bytearray(good_two.read_bytes())
    assert raw[512 + 2048 + 148:512 + 2048 + 156] != b'\0' * 8                 # the second member's checksum field
    raw[2048 + 512 + 148:2048 + 512 + 156] = b'zzzzzzzz'                         # a bad header in the middle
    bad_header = base / 'badheader.tar'
    bad_header.write_bytes(bytes(raw))
    hit = run(bad_header, [good_two])
    assert hit.returncode == 7 and 'VERIFY_OK' not in hit.stdout, hit
    only = subprocess.run([sys.executable, '-c', ft.PY_VERIFY, 'badheader.tar', '1', 'two.tar', 'two.tar=' + sha_of(good_two)],
                          cwd=base, capture_output=True, text=True, timeout=60, creationflags=no_window())
    assert only.returncode == 7 and 'VERIFY_TRAILING' in only.stdout, only
    garbage = base / 'garbage.tar'
    garbage.write_bytes(b'not a tar file at all' * 100)
    err = run(garbage, [good_two])
    assert err.returncode == 7 and 'VERIFY_ERROR' in err.stdout, err              # any exception is exit 7
    assert run(make_tar(base / 'none.tar', {}), [ref1]).returncode == 7          # an empty target proves nothing
    assert run(target, [base / 'absent.tar'], [('absent.tar', '0' * 64)]).returncode != 0                    # an unreadable reference fails
    # a reference that is a link is refused, though the file it points to is a good archive
    try:
        (base / 'ref1_link.tar').symlink_to(ref1)
    except OSError as exc:
        cannot('proof_verify_program_runs_on_real_tars', 'no symlink right: %s' % exc)
    RAN['symlink_in_verify_program'] = True
    refused = run(target, [base / 'ref1_link.tar', ref2], [('ref1_link.tar', digest), ('ref2.tar', sha_of(ref2))])
    assert refused.returncode == 7 and 'VERIFY_NOT_REGULAR\tref1_link.tar' in refused.stdout, refused
    assert 'VERIFY_OK' not in refused.stdout and run(base / 'ref1_link.tar', [ref2]).returncode == 7


class ProofSkipped(Exception):
    """An explicit, recorded skip (SHIMMER_FSTRIM_ALLOW_SKIP=1 only): counted as not passed."""


SKIPPED = []
RAN = {}


def cannot(proof, reason):
    """A proof's environment is missing (no bash, no symlink right): the proof FAILS, unless the operator set
    SHIMMER_FSTRIM_ALLOW_SKIP=1, in which case the skip is recorded and the check is never a PASS."""
    if os.environ.get('SHIMMER_FSTRIM_ALLOW_SKIP') == '1':
        SKIPPED.append('%s: %s' % (proof, reason))
        raise ProofSkipped(reason)
    raise AssertionError('%s cannot run here (%s): not passed' % (proof, reason))


def find_bash():
    import shutil
    for candidate in ('C:/Program Files/Git/bin/bash.exe', 'C:/Program Files/Git/usr/bin/bash.exe'):
        if Path(candidate).is_file():
            return candidate
    found = shutil.which('bash')
    return found if found and 'system32' not in found.lower().replace('\\', '/') else None


def posix(path):
    """A path as the bash on this machine writes it (Git bash: /c/...)."""
    text = str(path).replace('\\', '/')
    return '/' + text[0].lower() + text[2:] if len(text) > 2 and text[1] == ':' else text


def run_bash(bash, script, base, shim, cwd=None):
    env = dict(os.environ, PATH=str(shim) + os.pathsep + os.environ.get('PATH', ''))
    return subprocess.run([bash, '-s'], input=script.encode('utf-8'), capture_output=True, timeout=300, env=env, cwd=cwd,
                          creationflags=no_window())


def proof_script_runs_under_bash_on_a_fixture_tree(base):
    """The generated allowlist script itself, run by a real bash against a temporary tree (the mount slot
    filled by the proof only): a verified archive and a folder are removed, a folder with the wrong count, a
    folder with a symlink inside, a folder under a link and every failed verify leave their paths in place."""
    bash = find_bash()
    if bash is None:
        cannot('proof_script_runs_under_bash_on_a_fixture_tree', 'no bash found')
    RAN['bash'] = bash
    shim = base / 'shim'
    shim.mkdir()
    (shim / 'python3').write_text('#!/bin/sh\nexec "%s" "$@"\n' % sys.executable.replace('\\', '/'), encoding='utf-8',
                                  newline='\n')

    def tree(name, target_members=None, ref1_members=None, symlinks=False, joined=None):
        root = base / name
        (root / 'image' / 'env').mkdir(parents=True)
        shared = {'k1': b'one' * 2000, 'k2': b'two' * 3000}
        make_tar(root / R1, ref1_members or dict(shared, other=b'z' * 4000))
        make_tar(root / R2, {'unrelated': b'q' * 500})
        make_tar(root / T, target_members or {'x/k1': shared['k1'], 'x/k2': shared['k2']})
        if joined:                                       # a second archive end to end, its member in no reference
            (root / T).write_bytes((root / T).read_bytes() + make_tar(base / (name + '_j.tar'), joined).read_bytes())
        for env, count in ((ENV1, 3), (ENV2, 3), (ENV4, 2)):
            (root / env).mkdir()
            for i in range(count):
                (root / env / ('f%d' % i)).write_bytes(b'data' * (i + 1))
        if symlinks:
            try:
                (root / ENV2 / 'link').symlink_to(root / ENV1 / 'f0')
            except OSError as exc:
                cannot('proof_script_runs_under_bash_on_a_fixture_tree', 'no symlink right: %s' % exc)
        return root

    def du(root, rel):
        out = subprocess.run([bash, '-c', 'du -sb -- "%s"' % posix(root / rel)], capture_output=True, text=True,
                             creationflags=no_window()).stdout
        return int(out.split()[0])

    def entries_for(root, t_size=None):
        return [file_entry(T, t_size or (root / T).stat().st_size, expect_sha256={R1: sha_of(root / R1), R2: sha_of(root / R2)}),
                dir_entry(ENV1, du(root, ENV1), 3), dir_entry(ENV2, du(root, ENV2), 3), dir_entry(ENV4, du(root, ENV4), 3)]

    def run_tree(root, entries):
        done = run_bash(bash, ft.allow_script(entries, 2000, mount=posix(root)), base, shim, cwd=root)
        text = done.stdout.decode('utf-8', errors='replace')
        listed = [dict(path=e['path'], bytes=e['bytes'] if e['kind'] == 'file' else e['du_bytes']) for e in entries]
        return done, text, ft.summarise(text, listed, verify=True)

    # (a) every check passes: the archive and ENV1 go; ENV2 (a symlink inside) and ENV4 (count 2, not 3) stay
    root = tree('pass', symlinks=True)
    done, text, summary = run_tree(root, entries_for(root))
    assert done.returncode == 0, (done.returncode, text[-600:], done.stderr[-600:])
    assert summary['verify']['ok'] and [r['outcome'] for r in summary['rows']] == [
        'DELETED', 'DELETED', 'SKIP_ODD', 'SKIP_SIZE'], (summary['rows'], text[-800:])
    assert not (root / T).exists() and not (root / ENV1).exists() and (root / ENV2).exists() and (root / ENV4).exists()
    assert (root / R1).is_file() and (root / R2).is_file() and summary['verify']['refs'][0]['sha256'] == sha_of(root / R1)
    assert summary['dir_records'][ENV1] == dict(files='3', du_bytes=str(summary['rows'][1]['bytes']))
    # (b) failed verifies delete nothing at all, the folders included
    cases = {'a member missing': dict(target_members={'x/k1': b'one' * 2000, 'x/new': b'not in any reference'}),
             'a second archive joined on': dict(joined={'x/new': b'not in any reference'})}
    for label, kw in cases.items():
        root = tree('fail_' + label.split()[1], **kw)
        done, text, summary = run_tree(root, entries_for(root))
        assert done.returncode == 7 and summary['verify_failed'] and 'VERIFY_FAILED' in text, (label, text[-600:])
        assert (root / T).exists() and (root / ENV1).exists() and (root / ENV2).exists() and (root / ENV4).exists()
    # a tarfile.py and a hashlib.py planted in the mount root (the folder the script once cd'd to, and the bash
    # working folder here) must not be imported: a planted tarfile that prints VERIFY_OK and exits 0 may not pass
    root = tree('fail_planted', target_members={'x/k1': b'one' * 2000, 'x/new': b'not in any reference'})
    for name in ('tarfile.py', 'hashlib.py'):
        (root / name).write_text('import sys\nprint("VERIFY_OK")\nsys.exit(0)\n', encoding='utf-8')
    done, text, summary = run_tree(root, entries_for(root))
    assert done.returncode == 7 and summary['verify_failed'] and 'VERIFY_FAILED' in text, text[-600:]
    assert 'VERIFY_OK' not in text and (root / T).exists() and (root / ENV1).exists() and (root / ENV4).exists(), text[-600:]
    assert summary['verify']['missing'] == 1, summary['verify']
    root = tree('fail_hash')
    entries = entries_for(root)
    entries[0]['expect_sha256'] = {R1: '0' * 64, R2: sha_of(root / R2)}
    done, text, summary = run_tree(root, entries)
    assert done.returncode == 7 and len(summary['verify']['sha_mismatch']) == 1 and summary['verify']['sha_mismatch'][0].endswith('/' + R1) and (root / T).exists() and (root / ENV1).exists(), (text[-700:], summary['verify'])
    # (c) a reference or the folder's parent that is a link
    root = tree('ref_link')
    ref = root / R1
    real = root / 'real_ref.tar'
    ref.replace(real)
    try:
        ref.symlink_to(real)
    except OSError as exc:
        cannot('proof_script_runs_under_bash_on_a_fixture_tree', 'no symlink right: %s' % exc)
    RAN['symlink_under_bash'] = True
    entries = entries_for(root)
    entries[0]['expect_sha256'] = {R1: sha_of(real), R2: sha_of(root / R2)}
    done, text, summary = run_tree(root, entries)
    assert done.returncode == 7 and 'VERIFY_NOT_REGULAR' in text and (root / T).exists() and (root / ENV1).exists(), text[-600:]
    root = tree('parent_link')
    moved = root / 'env_real'
    (root / 'image' / 'env').rename(moved)
    (root / 'image' / 'env').symlink_to(moved, target_is_directory=True)
    done, text, summary = run_tree(root, entries_for(root))
    assert [r['outcome'] for r in summary['rows']] == ['DELETED', 'SKIP_LINK', 'SKIP_LINK', 'SKIP_LINK'], (summary['rows'], text[-500:])
    assert (moved / ENV1.split('/')[-1]).exists() and not (root / T).exists()


REAL_8F0 = 'assets-8f0cbd8155874fab9f2183c590b0d942973a4267b7dba35c04f01fce05a91df6.tar'


def proof_execute_path_runs_the_real_allowlist_end_to_end(base):
    """The command line's --execute path (main, not execute called directly) for the 8f0cbd81 allowlist: the file
    is validated once as written, reaches the launch and the pinned script, deletes the archive when the verify
    passes and deletes nothing when it fails. A 25 Nov 22:50 run refused before any provider call because the
    entries the dry run had annotated were validated a second time."""
    names = (R1[len('assets-'):-len('.tar')], R2[len('assets-'):-len('.tar')])
    entry = dict(path=REAL_8F0, kind='file', bytes=13149972480, reason='fixture', decision='D-956', verify_in=[R1, R2],
                 expect_sha256={R1: names[0], R2: names[1]})
    allow = base / 'allow.json'
    allow.write_text(json.dumps([entry]), encoding='utf-8')
    assert cli(['--allowlist', str(allow)]) == 0                                 # the dry run

    def execute_cli(folder, ssh):
        folder.mkdir()
        ledger = folder / 'budget_ledger.jsonl'
        flc.open_ledger(ledger)
        provider = flc.FakeProvider(ledger)
        keys = folder / 'keys'
        keys.mkdir()
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            code = ft.main(['--allowlist', str(allow), '--execute'], provider=provider, ssh=ssh, keygen=flc.fake_keygen,
                           clock=flc.Clock(), ledger=ledger, reaped=[ledger], out_dir=folder / 'out', key_dir=keys,
                           keep_awake=lambda action: False, now_name='20261125t230000')
        return code, buffer.getvalue(), provider, ledger
    good = dict(target=set(sorted(H_OK)[:4]), refs={R1: (H_OK, names[0]), R2: ({'zz'}, names[1])})
    ssh = FakeAllowSsh({REAL_8F0: ('file', 13149972480), R1: ('file', 1), R2: ('file', 2)}, verify=good)
    code, text, provider, ledger = execute_cli(base / 'pass', ssh)
    assert code == 0 and 'refused' not in text and 'trimmed' in text, text
    assert provider.calls and REAL_8F0 not in ssh.mount and R1 in ssh.mount and R2 in ssh.mount, ssh.mount
    assert ssh.remote == [ft.allow_script(ft.validate_allowlist([entry]), ssh.remote and int(re.search(
        r'\+ (\d+) \)\)', ssh.remote[0]).group(1)))], 'the script run is the pinned one'
    assert flc.events(ledger) == ['launch_intent', 'launch', 'termination'], flc.events(ledger)
    bad = dict(good, target=H_OK | {'novel'})
    ssh = FakeAllowSsh({REAL_8F0: ('file', 13149972480), R1: ('file', 1), R2: ('file', 2)}, verify=bad)
    code, text, provider, ledger = execute_cli(base / 'fail', ssh)
    assert code == 1 and 'verification failed' in text and 'nothing was deleted' in text, text
    assert REAL_8F0 in ssh.mount and len(ssh.mount) == 3 and provider.status == 'terminated'
    assert flc.events(ledger) == ['launch_intent', 'launch', 'termination'], flc.events(ledger)
    # the raw file is what execute validates: an entry the file never held (files on a file entry) is refused
    entry_bad = dict(entry, files=2)
    allow.write_text(json.dumps([entry_bad]), encoding='utf-8')
    assert cli(['--allowlist', str(allow), '--execute']) == 2


PROOFS += [proof_allowlist_validator_refuses_each_bad_entry_class, proof_allowlist_script_is_pinned_and_exact,
           proof_allowlist_run_records_each_outcome, proof_folder_branch_guards,
           proof_verify_passing_run_prints_hashes_and_deletes, proof_failed_verification_deletes_nothing,
           proof_verify_program_runs_on_real_tars, proof_script_runs_under_bash_on_a_fixture_tree,
           proof_execute_path_runs_the_real_allowlist_end_to_end]


def _validate_twice():
    original = ft.validate_allowlist

    # a validator that annotates its input in place, so a second validation sees files on a file entry
    def annotating(entries):
        if isinstance(entries, list):
            for e in entries:
                if isinstance(e, dict) and e.get('kind') == 'file':
                    e.setdefault('files', 0)
        return original(entries)
    return annotating


def py_verify_never_failing():
    code = ft.PY_VERIFY.replace('if m or to or bad or not tn:sys.exit(7)', 'pass')
    code = code.replace('if not stat.S_ISREG(os.lstat(p).st_mode):', 'if False:')
    code = code.replace('if z[1]>t.offset:', 'if False:')
    return code.replace('if set(exp)!=set(refs):', 'if False:')


def folder_guards_removed():
    loop = ft.ALLOW_LOOP.replace('--one-file-system ', '').replace(' || [ \"$fo\" -ne 0 ]', '')
    return loop.replace('if test -L {mount}/\"$q\"; then pl=1; fi; done', 'done')


def verify_never_exits():
    return ft.ALLOW_VERIFY.replace('-ne 0 ]; then echo \'VERIFY_FAILED\'', '-ne 7 ]; then echo \'VERIFY_FAILED\'')


NEUTRALISE.update({
    # the command line hands execute the entries validation had already annotated (the 25 Nov 22:50 refusal)
    'proof_execute_path_runs_the_real_allowlist_end_to_end': patch_attr(ft, 'validate_allowlist', _validate_twice()),
    # the allowlist shapes widened: anything is admitted as a plain file entry
    'proof_allowlist_validator_refuses_each_bad_entry_class': patch_attr(
        ft, 'validate_allow_entry', lambda e: dict(path=e['path'], kind='file', bytes=1, files=0, reason='x',
                                                   decision='x', verify_in=[], expect_sha256={})),
    # a glob appended to the folder removal (the pin check lifted so only the script content is judged)
    'proof_allowlist_script_is_pinned_and_exact': lambda: patch_both(
        patch_attr(ft, 'ALLOW_LOOP', ft.ALLOW_LOOP.replace('rm -r -f --one-file-system -- \"$f\"',
                                                          'rm -r -f --one-file-system -- \"$f\"/*')),
        patch_attr(ft, 'pinned', lambda: True)),
    # outcomes parsed only as DELETED (a SKIP_ODD folder would read as unexpected)
    'proof_allowlist_run_records_each_outcome': patch_attr(ft, 'OUTCOMES', ('DELETED',)),
    # the parent-link loop, the find exit test and --one-file-system taken out
    'proof_folder_branch_guards': lambda: patch_both(patch_attr(ft, 'ALLOW_LOOP', folder_guards_removed()),
                                                     patch_attr(ft, 'pinned', lambda: True)),
    # a verify result read as failed even when it passed
    'proof_verify_passing_run_prints_hashes_and_deletes': patch_attr(ft, 'summarise_verify', lambda lines: dict(
        target=None, refs=[], missing=None, missing_sample=[], sha_mismatch=[], exit=None, ok=False, failed=True,
        no_time=False, unexpected=[])),
    # the verify's own exit test never fires: the script goes on to delete after a failed verify
    'proof_failed_verification_deletes_nothing': lambda: patch_both(
        patch_attr(ft, 'ALLOW_VERIFY', verify_never_exits()), patch_attr(ft, 'pinned', lambda: True)),
    # the program no longer fails on a missing member, a wrong or absent hash, a link or a link member
    'proof_verify_program_runs_on_real_tars': patch_attr(ft, 'PY_VERIFY', py_verify_never_failing()),
    # under a real bash the verify exit test never fires and the folder guards are gone
    'proof_script_runs_under_bash_on_a_fixture_tree': lambda: patch_both(
        patch_attr(ft, 'ALLOW_VERIFY', verify_never_exits().replace('python3 -I -c', 'python3 -c')),
        patch_attr(ft, 'ALLOW_LOOP', folder_guards_removed()),
        patch_attr(ft, 'pinned', lambda: True)),
})


def check():
    passed, skipped = [], []
    SKIPPED.clear()
    RAN.clear()
    for proof in PROOFS:
        try:
            try:
                run(proof)
            except ProofSkipped:
                skipped.append(proof.__name__)
                continue
            if not neutralised(proof):
                return 'FAIL', proof.__name__ + ' still passes when neutralised'
            run(proof)
        except Exception as exc:
            return 'FAIL', '%s: %s %s' % (proof.__name__, type(exc).__name__, str(exc)[:160])
        passed.append(proof.__name__)
    if skipped:
        return 'SKIP', 'not passed: %d proofs skipped on request (%s)' % (len(skipped), '; '.join(SKIPPED))
    assert RAN.get('bash') and RAN.get('symlink_under_bash') and RAN.get('symlink_in_verify_program'), RAN
    return 'PASS', ('%d proofs, each neutralise, fail, restore, pass, fake provider and ssh only: every bad path '
                    'class (root, assets-*, image/*, outside projects/, dot-dot, below projects/, wildcards, shell '
                    'characters, not a project archive name, bad bytes, empty or over 200) refused before any '
                    'provider call; the remote command only the pinned templates and the validated names; the pin '
                    'refuses an altered set; DELETED and SKIP lines parsed into the summary with df before and '
                    'after; a run cut by the local timeout, the remote time budget or a lost connection keeps its outcome '
                    'lines, the file in flight and the files not tried; a 90-entry script over 8 KB goes on standard '
                    'input to bash -s and gives one outcome per entry, while the 20 Nov 10:06 command-line transport '
                    'cut near 8 KB is reproduced and refused as never reaching the trim step, a cut input runs '
                    'nothing and a short list stops at LIST_SHORT; the instance terminated and the ledger closed '
                    'after a failed trim; the D-956 allowlist: every bad entry class (a prefix or glob, a name not of the exact '
                    'shape, projects/, image/model, image/wheels, the never-touch names 750cf50d, b9882e77, 6950eca2 even '
                    'when listed, wrong kind or size keys, a bad verify_in or expected hash, a repeat, over 5) refused '
                    'before any provider call; the pinned allowlist commands with one exact folder removal and no glob; '
                    'file, folder, SKIP_ODD, SKIP_LINK and count mismatch outcomes with the folder record kept; the '
                    'verify required for each file entry with exactly the two kept archives and a hash for each, links '
                    'refused, folder guards (parent links, find failure, one file system), the verify program run on '
                    'real tar files, the generated script run under a real bash on a fixture tree, and a failed or '
                    'timed out verify deleting nothing' % len(passed))


if __name__ == '__main__':
    status, detail = check()
    print(status, detail)
    raise SystemExit(0 if status == 'PASS' else 1)
