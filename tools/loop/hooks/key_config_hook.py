#!/usr/bin/env python3
"""PreToolUse hook: no Write, Edit or shell command may target the key config file (G-20261212-1709).

Claude Code runs this before Write, Edit, MultiEdit, NotebookEdit, Read, Bash and PowerShell calls (wiring: the settings
snippet in the task reply; settings files are not edited by this commit). It reads the hook JSON on stdin and prints a
PreToolUse "deny" decision when the call reaches the key config file:

  file tools   file_path (or notebook_path) resolves to a key file, or has a path part named api_keys
  shell tools  the command names the api_keys folder, the name SHIMMER_CONFIG_PATH, or the full path of a key file
               (any shell command naming it is refused, a read too, because a read prints values)

The key files are those the tools find: the file $SHIMMER_CONFIG_PATH names, the sibling ../api_keys/config.py of this
tree and of the main checkout, the file .env_path points to (key_names_guard.candidates). Only names of rules are logged
(docs/loop/private/key_config_hook_log.jsonl: time, tool, rule), never the command text, the path or a value. An error in
the hook itself lets the call through (a bug never stalls the loop); a matched rule always denies.
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import key_names_guard as kg  # noqa: E402
import mechanism_common as mc  # noqa: E402

FILE_TOOLS = ('Write', 'Edit', 'MultiEdit', 'NotebookEdit', 'Read')
SHELL_TOOLS = ('Bash', 'PowerShell')
LOG = mc.PRIVATE / 'key_config_hook_log.jsonl'
SEGMENT = re.compile(r'(?:^|[\\/\'"\s=;(])api_keys(?:$|[\\/\'"\s;)])', re.I)


def norm(text):
    return str(text).replace('\\', '/').lower()


def key_paths(files=None):
    return [norm(p) for p in (files if files is not None else [p for _l, p in kg.candidates()])]


def resolves_to_key(path, files=None):
    raw = str(path)
    try:
        resolved = norm(Path(os.path.expandvars(raw)).expanduser().resolve())
    except (OSError, ValueError):
        resolved = norm(raw)
    for form in (norm(raw), resolved):
        if 'api_keys' in form.split('/') or form in key_paths(files):
            return True
    return False


def decide(payload, files=None):
    """The rule name that refuses this call, or None."""
    tool = payload.get('tool_name') or ''
    args = payload.get('tool_input') or {}
    if tool in FILE_TOOLS:
        target = args.get('file_path') or args.get('notebook_path') or ''
        return 'key_file_target' if target and resolves_to_key(target, files) else None
    if tool in SHELL_TOOLS:
        cmd = str(args.get('command') or '')
        low = norm(cmd)
        if 'shimmer_config_path' in low or SEGMENT.search(cmd) or any(p in low for p in key_paths(files)):
            return 'key_file_in_command'
    return None


def log(tool, rule):
    try:
        LOG.parent.mkdir(parents=True, exist_ok=True)
        with open(LOG, 'a', encoding='utf-8', newline='\n') as f:
            f.write(json.dumps({'time': mc.iso(), 'tool': tool, 'rule': rule}) + '\n')
    except OSError:
        pass


def main(stdin=None, stdout=None, files=None):
    stdin = stdin or sys.stdin
    stdout = stdout or sys.stdout
    try:
        raw = stdin.buffer.read().decode('utf-8-sig', 'replace') if hasattr(stdin, 'buffer') else stdin.read()
        payload = json.loads(raw or '{}')
        rule = decide(payload, files)
    except Exception:  # noqa: BLE001 - the hook's own bug lets the call through
        return 0
    if rule is None:
        return 0
    log(payload.get('tool_name'), rule)
    stdout.write(json.dumps({'hookSpecificOutput': {
        'hookEventName': 'PreToolUse', 'permissionDecision': 'deny',
        'permissionDecisionReason': 'Refused (%s): the key config file is never written, edited, read or named by a tool '
                                    'call. Its names are watched by tools/loop/key_names_guard.py; ask the operator.' % rule}}) + '\n')
    stdout.flush()
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
