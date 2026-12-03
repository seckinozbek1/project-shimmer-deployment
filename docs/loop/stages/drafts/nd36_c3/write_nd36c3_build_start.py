"""Write start_s_nd36c3r_build.cmd (CRLF, ASCII, exclusive create) into docs/loop/private/role_starts. The successor of
the scratchpad write_nd36_build_start.py: the same env lines and flags (Sonnet, effort low), plus
BASH_MAX_TIMEOUT_MS=2700000 (R3b) and offline tokenizer reads, with --add-dir for _xfer\\lead_to_S and
_xfer\\S_to_lead. Guards: the request, nd36c3_build.py and the bundle present (placed by place_nd36c3_build.py), the
labelling copy, attempt 3's dev36 set and the five NAT3 prompts files present; the new tree S\\trees\\ND36C3, the work
folder S\\NEG_DEV36C3, the hand-back folder S_to_lead\\ND36C3 and S_to_lead\\ND36C3_STOP absent. Not run by the writer.

    py -3.12 -X utf8 write_nd36c3_build_start.py [--dry-run] [--out-dir DIR]
"""
import argparse
import os
import sys

D = r'<USER_HOME>\local\shimmer-deployment\docs\loop\private\role_starts'
NAME = 'start_s_nd36c3r_build.cmd'
TAG, LOW = 'S_ND36C3R_BUILD', 'nd36c3_build'
REQ = 'REQUEST_ROLE_S_ND36C3R_BUILD.md'
B = '..\\_xfer\\lead_to_S\\ND36C3R_BUILD\\'
NAT3 = ('NAT3_smoke_prompts.json', 'NAT3_c3_prompts.json', 'NAT3_c4_prompts.json', 'NAT3_c5_prompts.json',
        'NAT3_c6_prompts.json')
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
    'rem Role S session ND36C3R_BUILD (lead 3 Dec 2026, unpaid; LAUNCH_STEPS section 5 step 7; D-1306, D-1308, D-1309): '
    'role S verifies the delivered bundle (the C1 ref), clones it into S\\trees\\ND36C3\\wt, and runs the delivered '
    'nd36c3_build.py on attempt 3\'s dev36 set and the P26 ids of the NAT3 prompts files, hand-back in '
    '_xfer\\S_to_lead\\ND36C3 with counts and digests only. No API call, no key, no model (tokenizer only). Sonnet, '
    'effort low. Placed by place_nd36c3_build.py.',
    'set CLAUDE_CODE_EFFORT_LEVEL=low', 'set CLAUDECODE=', 'set KMP_DUPLICATE_LIB_OK=TRUE', 'set PYTHONDONTWRITEBYTECODE=1',
    'set HF_HUB_OFFLINE=1', 'set TRANSFORMERS_OFFLINE=1', 'set BASH_MAX_TIMEOUT_MS=2700000',
    'cd /d <USER_HOME>\\local\\shimmer-roles\\S',
    need(B + REQ, REQ),
    'findstr /c:"TO_FILL" %s%s >nul && (echo the request still holds TO_FILL: stop & exit /b 2)' % (B, REQ),
    need(B + 'nd36c3_build.bundle', 'ND36C3R_BUILD nd36c3_build.bundle'),
    need(B + 'nd36c3_build.py', 'ND36C3R_BUILD nd36c3_build.py'),
    need('trees\\GEN_LABEL2_PILOT\\wt'),
    need('NEG_ATT3\\build\\sets\\dev36'),
] + [need('..\\_xfer\\S_to_lead\\NEGATT3\\' + n, n) for n in NAT3] + [
    absent('trees\\ND36C3', 'S\\trees\\ND36C3'),
    absent('NEG_DEV36C3', 'S\\NEG_DEV36C3'),
    absent('..\\_xfer\\S_to_lead\\ND36C3', 'S_to_lead\\ND36C3'),
    absent('..\\_xfer\\S_to_lead\\ND36C3_STOP', 'S_to_lead\\ND36C3_STOP'),
    'echo start %%DATE%% %%TIME%% > "%%~dp0s_%s_exit.txt"' % LOW,
    'claude -p "Read ROLE_S.md in this folder and carry it out. Then carry out '
    '<USER_HOME>\\local\\shimmer-roles\\_xfer\\lead_to_S\\ND36C3R_BUILD\\%s completely, up to its STOP." %s > '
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
