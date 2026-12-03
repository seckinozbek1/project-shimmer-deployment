"""Write start_s_c20_build.cmd (CRLF, ASCII, exclusive create) into docs/loop/private/role_starts. Generalised from
write_nd36c2_build_start.py: the same env lines and flags (Sonnet, effort low, BASH_MAX_TIMEOUT_MS=2700000, offline
tokenizer reads, --add-dir for _xfer\\lead_to_S and _xfer\\S_to_lead). Guards: the request, c20_build.py and the
bundle present (placed by place_c20_build.py), the labelling copy, attempt 4's val40 set folder and role S's
CONFIRM20_IDS.txt present; the new tree S\\trees\\C20, the work folder S\\negatt4_confirm\\build20, the hand-back folder
S_to_lead\\C20 and S_to_lead\\C20_STOP absent. Not run by the writer.

    py -3.12 -X utf8 write_c20_build_start.py [--dry-run] [--out-dir DIR]
"""
import argparse
import os
import sys

D = r'<USER_HOME>\local\shimmer-deployment\docs\loop\private\role_starts'
NAME = 'start_s_c20_build.cmd'
TAG, LOW = 'S_C20_BUILD', 'c20_build'
REQ = 'REQUEST_ROLE_S_C20_BUILD.md'
B = '..\\_xfer\\lead_to_S\\C20_BUILD\\'
FLAGS = ('--restricted --tools "Read,Edit,Write,Bash" --allowedTools "Read,Edit,Write,Bash" --add-dir '
         '"<USER_HOME>\\local\\shimmer-roles\\_xfer\\lead_to_S" --add-dir "<USER_HOME>\\local\\shimmer-roles\\_xfer\\S_to_lead" '
         '--append-system-prompt-file ROLE_S.md --settings role_settings_S.json --permission-mode acceptEdits --model sonnet '
         '--effort low --output-format json')


def need(path, label=None):
    return 'if not exist %s (echo %s missing: stop & exit /b 2)' % (path, label or path)


def absent(path, label=None):
    return 'if exist %s (echo %s exists already: stop & exit /b 2)' % (path, label or path)


LINES = [
    '@echo off',
    'rem Role S session C20_BUILD (lead 3 Dec 2026, unpaid; negatt4_confirm20 LAUNCH_STEPS step 4; D-1334, D-1335): '
    'role S verifies the delivered bundle (the C2 ref), clones it into S\\trees\\C20\\wt, and runs the delivered '
    'c20_build.py on the 20 drawn items of attempt 4\'s val40 set, hand-back in _xfer\\S_to_lead\\C20 with counts and '
    'digests only. No API call, no key, no model (tokenizer only). Sonnet, effort low. Placed by place_c20_build.py.',
    'set CLAUDE_CODE_EFFORT_LEVEL=low', 'set CLAUDECODE=', 'set KMP_DUPLICATE_LIB_OK=TRUE', 'set PYTHONDONTWRITEBYTECODE=1',
    'set HF_HUB_OFFLINE=1', 'set TRANSFORMERS_OFFLINE=1', 'set BASH_MAX_TIMEOUT_MS=2700000',
    'cd /d <USER_HOME>\\local\\shimmer-roles\\S',
    need(B + REQ, REQ),
    'findstr /c:"TO_FILL" %s%s >nul && (echo the request still holds TO_FILL: stop & exit /b 2)' % (B, REQ),
    need(B + 'c20_build.bundle', 'C20_BUILD c20_build.bundle'),
    need(B + 'c20_build.py', 'C20_BUILD c20_build.py'),
    need('trees\\GEN_LABEL2_PILOT\\wt'),
    need('NEG_ATT4\\build\\sets\\val40', 'NEG_ATT4 val40 set'),
    need('negatt4_confirm\\CONFIRM20_IDS.txt', 'CONFIRM20_IDS.txt'),
    absent('trees\\C20', 'S\\trees\\C20'),
    absent('negatt4_confirm\\build20', 'S\\negatt4_confirm\\build20'),
    absent('..\\_xfer\\S_to_lead\\C20', 'S_to_lead\\C20'),
    absent('..\\_xfer\\S_to_lead\\C20_STOP', 'S_to_lead\\C20_STOP'),
    'echo start %%DATE%% %%TIME%% > "%%~dp0s_%s_exit.txt"' % LOW,
    'claude -p "Read ROLE_S.md in this folder and carry it out. Then carry out '
    '<USER_HOME>\\local\\shimmer-roles\\_xfer\\lead_to_S\\C20_BUILD\\%s completely, up to its STOP." %s > '
    '"%%~dp0session_result_%s.json" 2> "%%~dp0session_err_%s.txt"' % (REQ, FLAGS, TAG, TAG),
    'echo exit %%ERRORLEVEL%% %%DATE%% %%TIME%% >> "%%~dp0s_%s_exit.txt"' % LOW,
]


def data():
    raw = ('\r\n'.join(LINES) + '\r\n').encode('ascii')
    assert b'\r\n' in raw and b'\n' not in raw.replace(b'\r\n', b'')
    return raw


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--out-dir', default=D)
    a = ap.parse_args(argv)
    raw = data()
    path = os.path.join(a.out_dir, NAME)
    if a.dry_run:
        sys.stdout.write(raw.decode('ascii').replace('\r\n', '\n'))
        print('dry run: %d bytes, nothing written' % len(raw))
        return 0
    with open(path, 'xb') as f:
        f.write(raw)
    print('wrote %s (%d bytes, CRLF)' % (path, len(raw)))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
