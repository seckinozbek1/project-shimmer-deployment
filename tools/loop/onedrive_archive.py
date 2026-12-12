"""G-20261209-1447 item 6: the OneDrive form of tools/loop/drive_archive.py. Each backup_coverage part becomes one
tar.gz streamed straight to the operator's OneDrive through `rclone rcat` (remote `od`), with no copy of the
archive on laptop disk.

    py -3.12 -X utf8 tools/loop/onedrive_archive.py --dry-run external/s05/GATE   # files, bytes, left out; no read
    py -3.12 -X utf8 tools/loop/onedrive_archive.py external/s05/GATE             # archive the named parts
    py -3.12 -X utf8 tools/loop/onedrive_archive.py --all                         # every part, unchanged ones skipped
    py -3.12 -X utf8 tools/loop/onedrive_archive.py --keep-report --keep 3        # older versions (report only)
    py -3.12 -X utf8 tools/loop/onedrive_archive.py --list-remote                 # one read-only listing of DEST

Rules:
- The parts are backup_coverage's, found by its stat-only walk (cov.walk): no git snapshot, no blob hashing, no
  Drive folder is touched. The walk of a part and its name and size rules are archive_parts' own (`gather`:
  symbolic links and directory junctions never followed, never entered, listed as links; credential names;
  declared regenerable files, including large files with more than one hard link; drive-only roots by count
  only), with OneDrive additions: more credential names and folders (EXTRA_CRED_*), and this tool's own
  key-body scan in place of gather's (which read only files up to 5 MB, as UTF-8, and no archive member).
- The key-body scan (scan_file) reads EVERY remaining file whatever its size, as a stream in 1 MiB windows
  that each repeat the last 64 KiB of the one before (bounded memory; a match up to 64 KiB long across a window
  edge is found). The patterns (default_patterns) are the five vendor key forms held in this file
  (VENDOR_PATTERNS, the same as backup_records.STRICT, so a failed import of backup_records cannot empty the
  scan), STRICT itself when it imports, EXTRA_PATTERNS (OAuth refresh and access tokens as rclone stores them,
  private key blocks, a few vendor key forms) and FORM_PATTERNS (an api_key, secret, token, password, passwd or
  credential name followed by : or = and a value of 16 or more key characters, quoted or not, as in JSON, YAML,
  NAME_API_KEY=v; Authorization: Bearer v) and LAMBDA_PATTERNS (secret_<name>_<hex>). A real run also reads,
  at its start, the real key values (string values of 12 or more characters assigned to credential-named
  variables in the key files scripts/agent_wrapper finds: $SHIMMER_CONFIG_PATH, ../api_keys/config.py, the
  .env_path pointer, read with ast, never imported; and the token, secret, key and pass fields of the rclone
  config `rclone config file` names, parsed locally), holds them in memory only and searches every window for
  each in raw, UTF-16 LE and BE and base64 (three offsets) form: a match leaves the file out as 'known key
  value'. Only counts are traced (values loaded, loaded true or false per source file name). Each window is searched as UTF-8, as UTF-16 LE and BE at both
  byte alignments when it holds 8 printable ASCII characters in a row in UTF-16 form, and every run of 24 or
  more base64 characters in it is decoded (at each of its four group starts) and searched too. Archives found
  by their magic bytes (zip, so also docx, xlsx, whl, npz; tar; gzip, bz2 and xz, so also tar.gz), and a zip
  found by its end of central directory record after other bytes (a .pyz, a self-extracting .exe), are opened
  and every member scanned the same way, nested archives too, up to 4 levels, 64 GiB read from inside
  archives and 1,000,000 members per file (a zip inside another archive is copied to a temporary file of at
  most 1 GiB to be opened). A file is left out, counted by reason in the part's `key_scan` (and listed by
  path, except in a drive-only part) and never uploaded unscanned, when: a pattern matches ('key pattern'); it
  cannot be read ('unreadable'); it is a 7z, rar or zstd archive ('archive format not inspectable'); a zip
  member is encrypted ('encrypted archive'); an archive cannot be opened or read to its end ('archive
  unreadable'); archives nest deeper ('nested archives too deep'); a bound is passed ('archive over the scan
  bound'); in a drive-only part, a member's path holds a declared name or role folder ('declared name inside
  archive', the same rule as for names on disk). Any of these but the last writes one ALERT.md line for the
  part, with counts by reason.
- Identical content is scanned once per run: a verdict is kept in memory only, for this process, under the content's
  SHA-256, its depth inside archives and, for member names, the drive-only declaration, and only a CLEAN one (or, for a file
  left out after 8 MiB or more of scanning, its reason); the
  store is emptied when the patterns or the loaded key values change. The rules on a file's own name run on every
  file before its scan. Content is always hashed again before a verdict is reused. A window that holds none of
  the plain words every pattern match needs (ScanPlan) is passed without being decoded. Small files are read ahead
  by 4 threads (opening a file waits on the system). The unchanged test comes before the scan when the part's
  newest verified archive was scanned under the same scan id (patterns, this code, declaration, the key sources'
  state; onedrive_archive_scans.json beside the log): then only files not equal to the manifest are scanned.
- OneDrive cannot take an upload of unknown size: `rcat` without `--size` spools the whole stream to a local
  temporary file first. So each archive is built twice from the same tar headers: a size pass (read, hash,
  gzip, count, nothing written anywhere) and the upload pass (`rcat --size N`). The gzip header carries no
  time, so the two passes give the same bytes while the files do not change. Every member's SHA-256 in the size
  pass must equal the one its key scan computed, and in the upload pass the size pass's, and after each read
  its size and modification time must still be the size pass's: otherwise the part fails ('a file changed
  ...'), the rcat is killed before its stream ends (OneDrive finishes no upload session, so no file), no
  manifest is written and the line is logged with verified false. So the bytes uploaded are the bytes scanned.
- While the upload pass is written its SHA-256, MD5 and QuickXorHash (tools/loop/quickxor.py) are computed.
  After the upload one read-only listing (`rclone lsjson --hash`) of the day's folder gives OneDrive's stored
  size and QuickXorHash of the archive and of its manifest; both must equal the local ones. No byte is read back.
- The manifest (path, size, mtime, SHA-256 of every member) is uploaded beside the archive the same way and kept
  as a local copy in the folder backup_coverage reads (cov.manifest_dir).
- Nothing on OneDrive is ever deleted, moved or overwritten. Every rclone call goes through rclone_cmd, which
  admits only `rcat` (write) and `lsjson`, `lsf`, `hashsum`, `size` (read), a fixed flag list, and one remote
  path under DEST. Each archive gets a new time-stamped name; a name already present refuses the part.
- Keep the last few versions: a REPORT only (--keep-report), as in drive_archive; pruning would need
  `rclone delete`, which this tool never runs. A part whose files all equal the manifest of the newest VERIFIED
  upload of that part (same path set, size and mtime; a newer unverified upload is ignored; the local manifest
  copy must match its logged SHA-256) is skipped as unchanged unless --force, so a daily --all adds only
  changed parts.
- --dry-run reads no file content and opens no file: per part, gather's walk and rules from directory listings
  (sizes and times as the listing gives them; a link count only for a file large enough for a size-and-links
  rule), file counts, bytes and left-out counts. --all names its parts from top-level listings only. The
  key-body scan (it reads every file) is not run, so the real run may leave out more files (scan_file's
  reasons above).
  No rclone call is made in a dry run; --list-remote is the only optional network read.
- Run guards, as tools/loop/drive_paced.py's (a real run only; --dry-run, --keep-report and --list-remote take
  none): (1) a run lock (docs/loop/private/onedrive_archive.lock, drive_paced's msvcrt or flock form, released by
  the system when the holder process ends; the holder's pid, process start and run start are written beside it
  in onedrive_archive.lock.json, and the lock is taken over only when that process is gone): a second run while
  one holds it prints that it did nothing, writes a 'skipped' trace line and exits 0, and writes an ALERT.md
  line when the lock is older than LOCK_ALERT_HOURS (26) or its holder is gone; (2) trace lines
  in mechanism_trace.jsonl through mechanism_common.trace, mechanism onedrive_archive ('plan', 'written',
  'skipped_unchanged', 'error', 'refused', 'waiting', 'held', 'paused', 'deferred_ram', 'done' or
  'done_with_errors'); (3) one ALERT.md line through mechanism_common.alert (its dated format, at most once an
  hour per key) on a failed or unverified part, a refused part (the remote folder cannot be read: no network,
  an expired token, any rclone failure; the run then stops and ends 'done_with_errors', never 'done'), an
  rclone that cannot be found, a disk hold, a pause or a RAM refusal. Every rclone call has a deadline: a
  listing LIST_TIMEOUT_S (300 s), an rcat RCAT_FLOOR_S (900 s) plus its bytes at RCAT_MIN_RATE (256 KiB/s); at
  the deadline rclone is killed, the part fails and is alerted; (4) mechanism_common.wait_for_ram before any work (2.1 GiB, ten minutes; else exit 3), and before
  each part drive_paced's disk wait: the upload pause floor of config/drive_no_download.json read at call time
  (archive_parts.pause_check; under it exit 6) and free C: at least archive_parts.DISK_FLOOR plus 1 GiB of scan
  room, polled every archive_parts.POLL_S up to --max-wait-min (default 240; else exit 4).
- One line per uploaded part goes to backup_log.jsonl with tool `onedrive_archive`, verified true only when the
  remote size and QuickXorHash of both files equal the local ones. backup_coverage does not yet count these
  lines (its DRIVE_TOOLS and archive_ok read a Drive folder path).
"""
from __future__ import annotations

import argparse
import base64
import binascii
import bz2
import collections
import concurrent.futures
import datetime as dt
import gzip
import hashlib
import io
import itertools
import json
import lzma
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import threading
import time
import zipfile
import zlib

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import archive_parts as ap  # noqa: E402
import backup_coverage as cov  # noqa: E402
import mechanism_common as mc  # noqa: E402
import quickxor  # noqa: E402

TOOL = 'onedrive_archive'
DEST = 'od:Shimmer-backup/laptop-parts'
LOCAL = Path(os.environ.get('LOCALAPPDATA', ''))
CHUNK = '10Mi'          # OneDrive upload chunk held in rclone's memory (a multiple of 320 KiB; rclone's default)
VERIFIED_HOW = ('SHA-256, MD5 and QuickXorHash hashed from the local stream while rclone rcat uploaded it with '
                'its exact size; OneDrive\'s stored size and QuickXorHash of the archive and its manifest, read '
                'by rclone lsjson, equal to them; no byte read back')

# rclone: the only verbs and flags this tool may run (never sync, move, delete, purge, copy over a name).
WRITE_VERBS = ('rcat',)
READ_VERBS = ('lsjson', 'lsf', 'hashsum', 'size')
VALUE_FLAGS = ('--size', '--retries', '--low-level-retries', '--onedrive-chunk-size', '--log-level',
               '--log-file', '--hash-type')
BARE_FLAGS = ('--files-only', '--hash', '--recursive')
LOG_LEVELS = ('INFO', 'NOTICE', 'ERROR')

# OneDrive additions to archive_parts' leave-out rules (names never opened into the archive).
EXTRA_CRED_NAMES = ('rclone.conf', '.netrc', '_netrc', '.pypirc', '.npmrc', '.htpasswd', 'authorized_keys',
                    'known_hosts', 'id_rsa', 'id_dsa', 'id_ecdsa', 'id_ed25519')
EXTRA_CRED_SUFFIXES = ('.p12', '.pfx', '.ppk', '.kdbx', '.jks', '.keystore', '.asc', '.gpg')
EXTRA_CRED_DIRS = ('.ssh', '.gnupg', '.aws', '.azure', '.kube', '.docker', 'api_keys', 'credentials', 'secrets')
# D-1509: a value that is a template placeholder (YOUR_..._HERE, PASTE_..._HERE: words and underscores only, ending
# in _HERE) is no key. An unquoted value that is a call, a lower-case identifier or a dotted name followed by
# "(...)" closed on the same line (token = secrets.token_urlsafe(32)), is code; a quoted value, or one with
# digits or capitals before the "(", is never skipped. The value may stand on the next line (JSON, YAML), after
# blank lines or a bare CR, and any whitespace may stand before the separator, as before the narrowing.
PLACEHOLDER_VALUE = r'(?!(?:your|paste|put|insert|replace|enter)[a-z_\-]*_here(?![A-Za-z0-9_\-./+]))'
CALL_VALUE = r'(?:(?-i:[a-z_]+)|[A-Za-z_]\w*(?:\.\w+)+)\([^)\r\n]*\)'
EXTRA_PATTERNS = [
    re.compile(r'"(?:refresh|access)_token"\s*:\s*"[^"]{20,}"'),
    re.compile(r'-----BEGIN [A-Z ]*PRIVATE KEY-----'),
    re.compile(r'ya29\.[A-Za-z0-9_-]{20,}'),
    # D-1509: a run of pure base64 letters right after a base64 character is base64 text; a run holding _ or -, or
    # one after any other character, still matches.
    re.compile(r'(?:(?<![A-Za-z0-9+/])1//[A-Za-z0-9_-]{30,}|1//(?=[A-Za-z0-9]*[_-])[A-Za-z0-9_-]{30,})'),
    re.compile(r'gh[pousr]_[A-Za-z0-9]{30,}'),
    re.compile(r'hf_[A-Za-z0-9]{30,}'),
    re.compile(r'(?:api_key|secret|token|password)\s*=\s*["\']' + PLACEHOLDER_VALUE + r'[A-Za-z0-9_-]{16,}',
               re.IGNORECASE),
]
# F1: the five vendor key forms of backup_records.STRICT, held here too, so a failed import of backup_records
# (archive_parts.strict_patterns returns [] then) can never empty the scan. Built from pieces so no key-shaped
# literal sits in this file.
VENDOR_PATTERNS = [
    re.compile('sk-' + 'ant-' + r'[A-Za-z0-9_-]{20,}'),
    re.compile('sk-' + 'proj-' + r'[A-Za-z0-9_-]{20,}'),
    re.compile('sk-' + r'[A-Za-z0-9]{32,}'),
    re.compile('AK' + 'IA' + r'[A-Z0-9]{16}'),
    re.compile('AI' + 'za' + r'[A-Za-z0-9_-]{35}'),
]
# F2: key values with no vendor prefix, in the forms they are written: JSON "api_key": "v", YAML api_key: v,
# shell NAME_API_KEY=v, NAME_TOKEN=v, NAME_SECRET=v (quoted or not), and an Authorization: Bearer v header. A
# value is 16 or more characters of [A-Za-z0-9_-./+]: "max_tokens": 4096, "pad_token": "<|endoftext|>",
# tokenizer: Qwen/..., token_count = 12 do not match (a digit run under 16, a value starting with <, a word
# that runs on past the name). No placeholder exemption.
FORM_PATTERNS = [
    re.compile(r'(?:api_key|api-key|apikey|secret|token|password|passwd|credential)["\']?\s*[:=]'
               r'[^\S\r\n]*(?:[\r\n][^\S\r\n]*)*(?:["\']|(?!' + CALL_VALUE + r'))'
               + PLACEHOLDER_VALUE + r'[A-Za-z0-9_\-./+]{16,}', re.IGNORECASE),
    re.compile(r'(?:bearer)\s+[A-Za-z0-9_\-.=+/]{16,}', re.IGNORECASE),
]
B64_RUN = re.compile(r'[A-Za-z0-9+/]{24,}={0,2}')     # base64 of 18 bytes or more (a key body is longer)
# Lambda Cloud API keys: secret_<name>_<hex>
LAMBDA_PATTERNS = [re.compile('secret' + r'_[A-Za-z0-9_-]{8,}_[0-9a-f]{16,}')]


# ------------------------------------------------------------------------------------ known key values
# The real key values themselves, read at run start from the files the project already keeps them in, held in
# memory only (never printed, logged, written or hashed into any record); a file holding one in any form is
# left out as 'known key value'.
KNOWN_MIN = 12
KNOWN_NEEDLES = []         # byte forms of the loaded values, set by load_known_values for this process only
def credential_named(name):
    """api_key, key, token, secret, password (any case), or any name containing KEY, TOKEN or SECRET."""
    return name.lower() in ('api_key', 'key', 'token', 'secret', 'password') or any(
        w in name.upper() for w in ('KEY', 'TOKEN', 'SECRET'))


def key_sources(main):
    """[(label, path)] of the key files, in scripts/agent_wrapper.candidate_config_paths' order (that module
    imports the whole pipeline, so its three rules are followed here, not imported): $SHIMMER_CONFIG_PATH (a
    config.py or a folder holding one), the sibling ../api_keys/config.py, the .env_path pointer."""
    def as_file(p):
        p = Path(p).expanduser()
        return p / 'config.py' if p.is_dir() else p
    root = Path(main)
    out = []
    env = os.environ.get('SHIMMER_CONFIG_PATH')
    if env:
        out.append(('SHIMMER_CONFIG_PATH', as_file(env)))
    out.append(('sibling api_keys/config.py', root.parent / 'api_keys' / 'config.py'))
    pointer = root / '.env_path'
    try:
        rel = pointer.read_text(encoding='utf-8').strip() if pointer.is_file() else ''
    except OSError:
        rel = ''
    if rel:
        out.append(('.env_path pointer', (root / rel).resolve()))
    return out


def config_values(path):
    """String values of at least KNOWN_MIN characters assigned at module level to credential-named variables
    in a config.py, read with ast (the file is never imported or run)."""
    import ast
    tree = ast.parse(Path(path).read_text(encoding='utf-8'))
    out = []
    for node in tree.body:
        targets = node.targets if isinstance(node, ast.Assign) else [node.target] if isinstance(
            node, ast.AnnAssign) and node.value is not None else []
        value = getattr(node, 'value', None)
        if not (isinstance(value, ast.Constant) and isinstance(value.value, str)):
            continue
        for t in targets:
            if isinstance(t, ast.Name) and credential_named(t.id) and len(value.value) >= KNOWN_MIN:
                out.append(value.value)
    return out


def rclone_config_path(exe):
    """The rclone config file, from `rclone config file` (a fixed local call that only prints the path; no
    network). None when it cannot be told."""
    try:
        done = subprocess.run(list(exe) + ['config', 'file'], capture_output=True, stdin=subprocess.DEVNULL,
                              timeout=60, creationflags=cov.no_window())
    except (OSError, subprocess.TimeoutExpired):
        return None
    lines = [x.strip() for x in (done.stdout or b'').decode('utf-8', 'replace').splitlines() if x.strip()]
    if done.returncode != 0 or not lines:
        return None
    p = Path(lines[-1])
    return p if p.suffix == '.conf' else None


def rclone_values(path):
    """Secret strings of an rclone config, parsed locally: every field whose name holds token, secret, key or
    pass, and inside a token's JSON every string field whose name holds token or secret."""
    import configparser
    cp = configparser.ConfigParser(interpolation=None)
    cp.read_string(Path(path).read_text(encoding='utf-8'))
    out = []
    for section in cp.sections():
        for name, value in cp.items(section):
            if not re.search('token|secret|key|pass', name, re.IGNORECASE):
                continue
            try:
                inner = json.loads(value)
            except ValueError:
                inner = None
            if isinstance(inner, dict):
                out += [v for k, v in inner.items() if isinstance(v, str) and re.search('token|secret', k, re.I)
                        and len(v) >= KNOWN_MIN]
            elif len(value) >= KNOWN_MIN:
                out.append(value)
    return out


def known_needles(values):
    """The byte forms searched for each value: raw UTF-8, UTF-16 LE and BE, and its base64 at each of the three
    byte offsets it can start at inside a longer base64 stream (only the characters that depend on the value
    alone, so a match does not depend on its neighbours)."""
    out = []
    for v in values:
        raw = v.encode('utf-8')
        out += [raw, v.encode('utf-16-le'), v.encode('utf-16-be')]
        for k in range(3):
            enc = base64.b64encode(b'\0' * k + raw)
            first, last = -(-8 * k // 6), (8 * (k + len(raw))) // 6
            if last - first >= KNOWN_MIN:
                out.append(enc[first:last])
    return list(dict.fromkeys(out))


def key_source_state(main, conf):
    """The key sources' state for scan_id, with no value, no hash and no length of one: each config.py's place in
    the list, size and time; for the rclone config its section and field names, and its size and time too when a
    secret field other than `token` exists. (rclone rewrites the config at every token renewal, hourly: a token
    issued after a file was scanned cannot stand in that file while its size and time are unchanged.)"""
    import configparser
    out = []
    for label, path in key_sources(main):
        try:
            st = os.stat(path)
            out.append([label, st.st_size, st.st_mtime_ns])
        except OSError:
            out.append([label, None, None])
    try:
        st = os.stat(conf)
        cp = configparser.ConfigParser(interpolation=None)
        cp.read_string(Path(conf).read_text(encoding='utf-8'))
        fields = sorted([sec, name] for sec in cp.sections() for name in cp[sec])
        other = any(name != 'token' and re.search('token|secret|key|pass', name, re.IGNORECASE) for _, name in fields)
        out.append(['rclone.conf', fields] + ([st.st_size, st.st_mtime_ns] if other else []))
    except Exception:                      # noqa: BLE001 - none, or unreadable: never equal to a readable one
        out.append(['rclone.conf', None])
    return out


def load_known_values(main, exe):
    """Read the real key values (key_sources, then the rclone config) into KNOWN_NEEDLES, for this process.
    Returns counts only: {'values': n, 'sources': {file name: loaded True or False}}; a value never leaves
    this function except as the in-memory needles."""
    values, sources = [], {}
    conf = rclone_config_path(exe) if exe else None
    before = key_source_state(main, conf)      # read before and after: a source changed meanwhile never looks settled
    for label, path in key_sources(main):
        name = '%s (%s)' % (Path(path).name, label)
        try:
            got = config_values(path) if Path(path).is_file() else None
        except (OSError, SyntaxError, ValueError):
            got = None
        sources[name] = got is not None
        values += got or []
    try:
        got = rclone_values(conf) if conf is not None and conf.is_file() else None
    except (OSError, ValueError, Exception):          # noqa: BLE001 - an unreadable config is 'loaded false'
        got = None
    sources['rclone.conf'] = got is not None
    values += got or []
    values = list(dict.fromkeys(v for v in values if len(v) >= KNOWN_MIN))
    KNOWN_NEEDLES[:] = known_needles(values)
    KEY_SOURCE_STATE[:] = [before, key_source_state(main, conf), sources]      # which sources loaded: true or false
    return {'values': len(values), 'sources': sources}


def default_patterns():
    """The scan's patterns: the vendor forms held here, backup_records.STRICT when it imports (any it adds),
    EXTRA_PATTERNS and FORM_PATTERNS. Never fewer than the vendor forms (F1)."""
    out, seen = [], set()
    for rx in VENDOR_PATTERNS + ap.strict_patterns() + EXTRA_PATTERNS + FORM_PATTERNS + LAMBDA_PATTERNS:
        if (rx.pattern, rx.flags) not in seen:
            seen.add((rx.pattern, rx.flags))
            out.append(rx)
    return out


class Refused(Exception):
    pass


class Changed(Exception):
    """A member's bytes or size and time differ from its key scan or its size pass: the part is not uploaded."""


# ------------------------------------------------------------------------------------------- key-body scan
SCAN_CHUNK = 1 << 20            # bytes searched at once (plus the overlap kept from the window before)
SCAN_OVERLAP = 64 << 10         # a match up to this long is found across a chunk boundary
NEST_DEPTH = 4                  # archives opened inside one file: file(0) > member(1) > ... ; deeper is left out
NEST_BYTES = 64 << 30           # bytes read from inside archives per file (a zip bomb's bound)
NEST_MEMBERS = 1_000_000        # archive members per file
NEST_SPOOL = 1 << 30            # a zip inside another archive is copied to a temporary file up to this size
SPOOL_MEMORY = 32 << 20         # ... held in memory up to this size, on the temporary folder beyond
UNINSPECTABLE = ('7z', 'rar', 'zstd')
UNREADABLE_ARCHIVE = (tarfile.TarError, zipfile.BadZipFile, zipfile.LargeZipFile, EOFError, OSError, zlib.error,
                      lzma.LZMAError, NotImplementedError, RuntimeError, ValueError)


class ScanStop(Exception):
    """The scan of a file ends with this leave-out reason."""


def container_kind(head):
    """The archive form by magic bytes: zip (docx, xlsx, whl, npz, pt are zips), gzip, bz2, xz, tar; 7z, rar
    and zstd are archives this scan cannot open; '' for any other file."""
    if head[:4] in (b'PK\x03\x04', b'PK\x05\x06', b'PK\x07\x08'):
        return 'zip'
    if head[:2] == b'\x1f\x8b':
        return 'gzip'
    if re.match(rb'BZh[1-9](?:1AY&SY|\x17rE8P\x90)', head):
        return 'bz2'
    if head[:6] == b'\xfd7zXZ\x00':
        return 'xz'
    if head[:6] == b"7z\xbc\xaf'\x1c":
        return '7z'
    if head[:6] == b'Rar!\x1a\x07':
        return 'rar'
    if head[:4] == b'\x28\xb5\x2f\xfd':
        return 'zstd'
    if len(head) >= 512:
        if head[257:262] == b'ustar':
            return 'tar'
        try:
            tarfile.TarInfo.frombuf(head[:512], 'utf-8', 'surrogateescape')
            return 'tar'
        except (tarfile.TarError, ValueError):
            pass
    return ''


_FOLD = []


def fold_table():
    """(table, finder): every non-ASCII character that a case-blind pattern matches as an ASCII letter (found by
    asking the re module itself, once), mapped to that letter; `finder` finds any of them in a text."""
    if not _FOLD:
        rest = ''.join(map(chr, list(range(128, 0xD800)) + list(range(0xE000, 0x110000))))
        table = {}
        for ch in set(re.findall('[a-z]', rest, re.IGNORECASE)):
            table[ord(ch)] = next(c for c in 'abcdefghijklmnopqrstuvwxyz' if re.fullmatch(c, ch, re.IGNORECASE))
        _FOLD.append((table, re.compile('[%s]' % re.escape(''.join(map(chr, table)))) if table else None))
    return _FOLD[0]


def literal_words(rx):
    """The lower-case words of a case-blind pattern that opens with a group of plain words, e.g. (?:a|b)...;
    else None."""
    m = re.match(r'\(\?:([A-Za-z0-9_-]+(?:\|[A-Za-z0-9_-]+)*)\)', rx.pattern)
    return tuple(w.lower() for w in m.group(1).split('|')) if m and rx.flags & re.IGNORECASE else None


def literal_prefix(rx):
    """The plain characters a case-sensitive pattern starts with ('' when none or unknown): a text without them
    cannot match."""
    if rx.flags & re.IGNORECASE:
        return ''
    try:
        from re import _constants, _parser
        out = []
        for op, av in _parser.parse(rx.pattern, rx.flags):
            if op is not _constants.LITERAL:
                break
            out.append(chr(av))
        return ''.join(out)
    except Exception:
        return ''


def word_search(rx, words, text):
    """rx.search(text) for a case-blind pattern that must start with one of `words`: tried only where a word
    stands (case-blind, the re module's own non-ASCII letter matches folded first), with the full search kept
    when folding changes the text's length. The same answer as rx.search, far faster."""
    table, finder = fold_table()
    folded = text
    if finder is not None and finder.search(text):
        for code, letter in table.items():
            folded = folded.replace(chr(code), letter)
    low = folded.lower()
    if len(low) != len(text):
        return rx.search(text) is not None
    for w in words:
        i = low.find(w)
        while i != -1:
            if rx.match(text, i):
                return True
            i = low.find(w, i + 1)
    return False


def utf16_runs(window, run=8):
    """True when the window holds `run` characters in a row, each printable ASCII (tab to carriage return, space
    to tilde) or one of the re module's case-fold letters (fold_table), encoded as UTF-16 (LE or BE, either byte
    alignment). Every match of the key patterns holds at least 8 such characters in a row (the shortest literal
    or class run is 'password', then 16 class characters), so a window without such a run cannot match in any
    UTF-16 reading; numpy keeps this test fast on binary files."""
    import numpy as np
    if len(window) < 2 * run:
        return False
    if not _UNITS:
        table = np.zeros(1 << 16, dtype=bool)
        table[[9, 10, 11, 12, 13] + list(range(0x20, 0x7f)) + sorted(fold_table()[0])] = True
        _UNITS.append(table)
    table = _UNITS[0]
    # a quick test first: the high bytes of `run` units in a row stand two bytes apart, in either order
    high = np.zeros(256, dtype=bool)
    high[[0] + [c >> 8 for c in fold_table()[0]]] = True
    ok, width = high[np.frombuffer(window, dtype=np.uint8)], 1
    while width < run and ok.size:
        step = min(width, run - width)
        ok = ok[:-2 * step] & ok[2 * step:]
        width += step
    if not ok.any():
        return False
    for start in (0, 1):
        n = (len(window) - start) // 2
        for order in ('<u2', '>u2'):                                         # LE, BE
            ok = table[np.frombuffer(window, dtype=order, count=n, offset=start)]
            width = 1
            while width < run and ok.size:                                   # ok[i]: width units from i all ok
                step = min(width, run - width)
                ok = ok[:-step] & ok[step:]
                width += step
            if ok.any():
                return True
    return False


_UNITS = []


def required_words(rx):
    """Words one of which every match of a case-sensitive pattern must hold: its longest run of plain characters,
    a choice among up to 8 plain characters in it spelled out (gh[pousr]_ gives five words); [] when none or
    unknown."""
    if rx.flags & re.IGNORECASE:
        return []
    try:
        from re import _constants as c, _parser
        best = run = ['']
        for op, av in _parser.parse(rx.pattern, rx.flags):
            if op is c.LITERAL:
                run = [w + chr(av) for w in run]
            elif op is c.IN and len(run) * len(av) <= 8 and all(o is c.LITERAL for o, _ in av):
                run = [w + chr(x) for w in run for _, x in av]
            else:
                run = ['']
            best = max(best, run, key=lambda ws: len(ws[0]))
        return best if best[0] and all(w.isascii() for w in best) else []
    except Exception:
        return []


def squeeze(data):
    """The ASCII characters of the bytes' UTF-8 reading (undecodable bytes dropped, as the scan reads them), lower
    case, with the re module's non-ASCII case-fold letters (fold_table) written as their ASCII letter and every
    other non-ASCII character dropped. A plain ASCII word that stands in the text, in any case, stands in this
    form too, so a word absent here cannot be in the text: a prefilter that never misses."""
    if data.isascii():
        return data.lower()
    import numpy as np
    if not _FOLD_PAIRS:
        pairs = np.zeros(1 << 16, dtype=bool)
        seqs = [(chr(c).encode('utf-8'), x.encode()) for c, x in fold_table()[0].items()]
        pairs[[q[-2] | q[-1] << 8 for q, _ in seqs]] = True          # the last two bytes of each letter
        _FOLD_PAIRS.extend((pairs, seqs))
    pairs, seqs = _FOLD_PAIRS
    if any(pairs[np.frombuffer(data, '<u2', count=(len(data) - k) // 2, offset=k)].any() for k in (0, 1)):
        for seq, letter in seqs:
            data = data.replace(seq, letter)
    a = np.frombuffer(data, dtype=np.uint8)
    return a[a < 128].tobytes().lower()


_FOLD_PAIRS = []


class WordFinder:
    """Which of many lower-case ASCII words stand in a squeezed text. Long texts: every 4-byte group at an even
    offset is looked up (hashed) in a table of the words' groups (a word of 5 or more characters holds one at an
    even offset, whether it starts at an even or an odd one), then each candidate word is confirmed by a plain
    search; shorter words are always searched."""

    def __init__(self, words):
        import numpy as np
        self.words = list(dict.fromkeys(words))
        self.short = [w for w in self.words if len(w) < 5]
        self.by_gram = {}
        for w in self.words:
            if len(w) >= 5:
                for k in (0, 1):
                    self.by_gram.setdefault(int.from_bytes(w[k:k + 4], 'little'), []).append(w)
        self.mul, self.shift = np.uint32(0x9E3779B1), np.uint32(16)
        self.table = np.zeros(1 << 16, dtype=bool)
        if self.by_gram:
            self.table[(np.array(list(self.by_gram), dtype=np.uint32) * self.mul) >> self.shift] = True

    def present(self, text):
        if len(text) < 4096:
            return {w for w in self.words if w in text}
        import numpy as np
        found = {w for w in self.short if w in text}
        for off in (0, 2):
            x = np.frombuffer(text, '<u4', count=(len(text) - off) // 4, offset=off)
            got = x[self.table[(x * self.mul) >> self.shift]]
            for g in set(got.tolist()):
                found.update(w for w in self.by_gram.get(g, ()) if w not in found and w in text)
        return found


class ScanPlan:
    """The search prepared once for a list of patterns and the loaded key values: per pattern the words one of
    which every match holds, and per key value form its lower-case spelling, for WordFinder."""

    def __init__(self, patterns, needles):
        self.entries = []
        for rx in patterns:
            words = literal_words(rx)
            need = [w.lower().encode() for w in (words or required_words(rx))]
            self.entries.append((rx, words, literal_prefix(rx), need))
        plain = [n for n in needles if b'\x00' not in n]
        self.wide = [n for n in needles if b'\x00' in n]
        self.keyed = {}
        for n in plain:
            if n.isascii():
                self.keyed.setdefault(n.lower(), []).append(n)
        self.direct = [n for n in plain if not n.isascii()]
        words = [w for e in self.entries for w in e[3]]
        self.finder = WordFinder(words + list(self.keyed))
        self.pattern_finder = WordFinder(words)
        self.worded = all(e[3] for e in self.entries)        # every pattern has a word its matches must hold
        self.wordless = set()      # base64 runs whose decodings hold no such word (cleared past WORDLESS_MAX)

    def known(self, window, found):
        """A loaded key value stands in the window."""
        return any(n in window for n in self.direct) or any(
            n in window for w in found if w in self.keyed for n in self.keyed[w])

    def matches(self, raw, found):
        """A pattern matches the UTF-8 reading of the bytes (`found`: the words present in them)."""
        text = low = None
        for rx, words, prefix, need in self.entries:
            here = [w for w in need if w in found]
            if need and not here:
                continue
            if text is None:
                text = raw.decode('utf-8', 'ignore')
            if prefix and prefix not in text:
                continue
            if words:
                if low is None:                        # as word_search, once for all word patterns
                    low = text
                    for code, letter in () if text.isascii() else fold_table()[0].items():
                        low = low.replace(chr(code), letter)
                    low = low.lower()
                if len(low) != len(text):
                    if rx.search(text):
                        return True
                    continue
                for w in here:
                    w = w.decode()
                    i = low.find(w)
                    while i != -1:
                        if rx.match(text, i):
                            return True
                        i = low.find(w, i + 1)
            elif rx.search(text):
                return True
        return False

    def hit(self, raw):
        return self.matches(raw, self.pattern_finder.present(squeeze(raw)))

    def worded_runs(self, runs):
        """Some decoding of the base64 runs holds a word a match must hold."""
        return any(self.pattern_finder.present(squeeze(raw)) for raw in base64_bytes(runs))

    def base64_hit(self, runs):
        """A pattern matches a decoding of the runs. A word stands within one run (the runs are joined by NUL
        bytes), so runs whose decodings hold no word cannot match: each is decoded once (the same file hashes
        and paths stand in thousands of records), and only when some run holds a word are all decoded and
        searched."""
        if not self.worded:
            return self.hit(b'\n'.join(base64_bytes(runs)))
        new = set(runs) - self.wordless
        if not new:
            return False
        worded = self.worded_runs(new)
        if worded:
            new = {r for r in new if not self.worded_runs([r])}
        if len(self.wordless) > WORDLESS_MAX:
            self.wordless.clear()
        self.wordless.update(r for r in new if len(r) <= 200)
        # the four decodings are one text, as in base64_texts' reading: a match may cross from one into the next
        return worded and self.hit(b'\n'.join(base64_bytes(runs)))


# In-memory scan state of this process only, never written anywhere: the plan, and the verdict cache. CLEAN maps
# SHA-256 + where the content stood to the counts its clean scan added; BIG_SIZES holds the sizes of the clean
# contents of SCAN_CHUNK bytes or more (only a content of such a size is hashed before its scan). Both are emptied
# when the patterns or the loaded key values change (scan_plan) and at each run start (reset_scan_cache).
CLEAN = {}
CLEAN_MAX = 200_000             # entries kept (about 40 MB); the oldest goes first
BIG_SIZES = set()
DIRTY = {}                      # a file left out after DIRTY_MIN scanned bytes: its SHA-256 and place -> the reason
DIRTY_MIN = 8 << 20             # (an early hit costs less to find again than a whole hash)
WORDLESS_MAX = 150_000          # base64 runs remembered (each of at most 200 bytes; about 30 MB)
BUFFER_MAX = 40 << 20           # an archive member up to this size may be held in memory to be hashed first
LEAF, NO_COUNTS = b'leaf', (0, 0, 0)
_PLAN = []


def reset_scan_cache():
    CLEAN.clear()
    DIRTY.clear()
    BIG_SIZES.clear()
    _PLAN.clear()


def scan_plan(patterns):
    key = (tuple((rx.pattern, rx.flags) for rx in patterns), tuple(KNOWN_NEEDLES), NEST_DEPTH, NEST_BYTES,
           NEST_MEMBERS, NEST_SPOOL)
    if not _PLAN or _PLAN[0] != key:
        reset_scan_cache()
        _PLAN[:] = [key, ScanPlan(patterns, KNOWN_NEEDLES)]
    return _PLAN[1]


def cache_key(digest, where):
    """The key of a clean verdict: the content's SHA-256 and where it stood (cache_where, or LEAF)."""
    return digest + where


def cache_where(depth, state):
    """Where an archive (or any file at depth 0) stood: its depth, and the drive-only declaration its member names
    were checked against. No name enters: the rules on a file's own name run before the scan, on every file, and
    on a member's name in its archive, whose own content (the names included) is what is hashed."""
    if 'where' not in state:
        spec = state.get('spec')
        state['where'] = b'' if spec is None else hashlib.sha256(
            json.dumps(spec, sort_keys=True, default=sorted).encode('utf-8')).digest()[:8]
    return bytes([depth]) + state['where']


def cached_clean(digest, depth, state, seekable):
    """The stored counts when this very content was scanned clean in this run at the same place, else None. A
    plain content (no archive) scanned clean anywhere is clean at any depth; at depth 0 it must also not be
    followed by a zip (trailing_zip, asked again)."""
    got = CLEAN.get(cache_key(digest, cache_where(depth, state)))
    if got is None:
        got = CLEAN.get(cache_key(digest, LEAF))
        if got is not None and seekable is not None:
            at = seekable.tell()
            got = None if trailing_zip(seekable) else got
            seekable.seek(at)
    return got


def store_clean(digest, depth, state, leaf, counts, size):
    if len(CLEAN) >= CLEAN_MAX:
        del CLEAN[next(iter(CLEAN))]
    CLEAN[cache_key(digest, LEAF if leaf else cache_where(depth, state))] = NO_COUNTS if leaf else counts
    if size >= SCAN_CHUNK:
        BIG_SIZES.add(size)


def use_clean(state, depth, size, got):
    """Count a reused clean verdict exactly as its scan counted, with the same bounds."""
    inner, members, archives = got
    if depth == 0:
        state['bytes_scanned'] += size
    else:
        inner += size
    state['inner_bytes'] += inner
    state['members'] += members
    state['archives_opened'] += archives
    state['reused'] = state.get('reused', 0) + 1
    if state['inner_bytes'] > NEST_BYTES or state['members'] > NEST_MEMBERS:
        raise ScanStop('archive over the scan bound')


class Scanner:
    """Searches a byte stream for the key patterns in windows of SCAN_CHUNK bytes, each starting with the last
    SCAN_OVERLAP bytes of the one before, so memory stays bounded and a match across a boundary is found. Each
    window is read as UTF-8 and, when it holds 8 printable ASCII characters in a row in UTF-16 form (utf16_runs;
    every pattern match does), also as UTF-16 LE and BE at both byte alignments, so UTF-16 text is found with or
    without a byte order mark and at any offset. A hit raises ScanStop('key pattern'). A window (or a base64
    decoding of it) that holds none of the words every match needs (ScanPlan) is passed without decoding it."""

    def __init__(self, patterns):
        self.plan = scan_plan(patterns)
        self.buf, self.tail, self.first = bytearray(), b'', True

    def feed(self, b):
        self.buf += b
        if len(self.buf) >= SCAN_CHUNK:
            self._run()

    def done(self):
        if self.buf or self.first:
            self._run()

    @staticmethod
    def wide_texts(window):
        for codec in ('utf-16-le', 'utf-16-be'):
            for start in (0, 1):
                yield window[start:].decode(codec, 'ignore')

    def _run(self):
        plan = self.plan
        window = self.tail + bytes(self.buf)
        self.buf, self.first = bytearray(), False
        wide = b'\x00' in window and utf16_runs(window)
        found = plan.finder.present(squeeze(window))
        if plan.known(window, found) or (wide and any(n in window for n in plan.wide)):
            raise ScanStop('known key value')
        if plan.entries:
            if plan.matches(window, found):
                raise ScanStop('key pattern')
            # base64 in the UTF-8 reading lies in the raw runs of 24 or more base64 bytes (numpy finds them); the
            # UTF-16 readings are searched whole
            if plan.base64_hit([window[s:e] for s, e in class_runs(window, B64_CLASS, 24)]):
                raise ScanStop('key pattern')
            if wide:
                for text in self.wide_texts(window):
                    if plan.hit(text.encode('utf-8', 'ignore')) or plan.hit(
                            '\n'.join(base64_texts(text)).encode('utf-8', 'ignore')):
                        raise ScanStop('key pattern')
        self.tail = window[-SCAN_OVERLAP:]


def base64_bytes(runs):
    """base64_texts' decodings as bytes, for runs (bytes) already found: each run of base64 characters at each of
    its four group starts, all runs of one start joined by AAAA (three NUL bytes)."""
    for start in range(4):
        pieces = [p for p in (r[start:len(r) - (len(r) - start) % 4] for r in runs) if len(p) >= 24]
        if pieces:
            yield binascii.a2b_base64(b'AAAA'.join(pieces))


def byte_class(chars):
    """A 256-entry numpy table: True for each byte value in `chars`."""
    import numpy as np
    table = np.zeros(256, dtype=bool)
    table[list(set(chars))] = True
    return table


B64_CLASS = byte_class(b'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/')


def class_runs(window, table, run):
    """[(start, end)] of the runs of at least `run` bytes in the window whose values are all in `table`."""
    import numpy as np
    if run <= 0 or len(window) < run:
        return []
    m = table[np.frombuffer(window, dtype=np.uint8)]
    ok, width = m, 1
    while width < run and ok.size:              # ok[i]: `width` bytes from i all in the class (cheap, boolean)
        step = min(width, run - width)
        ok = ok[:-step] & ok[step:]
        width += step
    if not ok.any():
        return []
    d = np.diff(np.concatenate(([False], m, [False])).view(np.int8))
    starts, ends = np.flatnonzero(d == 1), np.flatnonzero(d == -1)
    keep = (ends - starts) >= run
    return list(zip(starts[keep].tolist(), ends[keep].tolist()))


def base64_texts(text):
    """F2: every run of 24 or more base64 characters in the text (bounded by the window it lies in), decoded at
    each of its four possible group starts, read as UTF-8; a key written in base64 is then searched as text."""
    runs = [m.group().rstrip('=') for m in B64_RUN.finditer(text)]
    for start in range(4):         # all runs at one group start decoded at once, joined by AAAA (three NUL bytes)
        pieces = [p[:len(p) - len(p) % 4] for p in (r[start:] for r in runs)]
        pieces = [p for p in pieces if len(p) >= 24]
        if pieces:
            try:
                yield base64.b64decode('AAAA'.join(pieces), validate=True).decode('utf-8', 'ignore')
            except ValueError:
                continue


class RawFile:
    """A file on disk read for the scan; a read error leaves the file out as unreadable."""

    def __init__(self, f):
        self.f = f

    def read(self, n=-1):
        try:
            return self.f.read(n)
        except OSError:
            raise ScanStop('unreadable')


def read_full(f, n):
    out = bytearray()
    while len(out) < n:
        b = f.read(n - len(out))
        if not b:
            break
        out += b
    return bytes(out)


class Tee:
    """Reads a stream (its first bytes already taken as `head`) for an archive reader while every byte also goes
    through the scanner, the file's SHA-256 (the file itself only), the byte bound (inside an archive) and a
    temporary copy (a zip inside an archive)."""

    def __init__(self, head, f, patterns, state, depth, spool=None, want_sha=False):
        self.head, self.f, self.scan, self.state, self.depth, self.spool = head, f, Scanner(patterns), state, depth, spool
        self.sha = hashlib.sha256() if depth == 0 or want_sha else None
        self.spooled, self.at, self.length = 0, 0, 0
        self._take(head)

    def _take(self, b):
        if not b:
            return
        self.length += len(b)
        self.scan.feed(b)
        if self.sha is not None:
            self.sha.update(b)
        if self.depth == 0:
            self.state['bytes_scanned'] += len(b)
        else:
            self.state['inner_bytes'] += len(b)
            if self.state['inner_bytes'] > NEST_BYTES:
                raise ScanStop('archive over the scan bound')
        if self.spool is not None:
            self.spooled += len(b)
            if self.spooled > NEST_SPOOL:
                raise ScanStop('archive over the scan bound')
            self.spool.write(b)

    def read(self, n=-1):
        if n is None or n < 0:
            parts = []
            while True:
                b = self.read(SCAN_CHUNK)
                if not b:
                    return b''.join(parts)
                parts.append(b)
        if self.at < len(self.head):
            b = self.head[self.at:self.at + n]
            self.at += len(b)
            return b
        b = self.f.read(n)
        self._take(b)
        return b

    def drain(self):
        while self.read(SCAN_CHUNK):
            pass
        self.scan.done()


class Replay:
    """Bytes already read from a stream, then the error that reading it further raised (if any), then `rest` (the
    stream itself, when it was not read to its end): scanned exactly as the stream itself would be."""

    def __init__(self, data, error=None, rest=None):
        self.f, self.error, self.rest = io.BytesIO(data), error, rest

    def read(self, n=-1):
        b = self.f.read(n)
        if b:
            return b
        if self.error is not None:
            raise self.error
        return self.rest.read(n) if self.rest is not None else b


def scan_member(f, patterns, depth, state, size):
    """One archive member. When a clean content of its size (1 MiB or more) is known, it is read into memory and
    hashed first, and its scan skipped when that very content was scanned clean."""
    if SCAN_CHUNK <= size <= BUFFER_MAX and size in BIG_SIZES:
        data, error = bytearray(), None
        try:
            while len(data) <= size:
                b = f.read(SCAN_CHUNK)
                if not b:
                    break
                data += b
        except UNREADABLE_ARCHIVE + (ScanStop,) as exc:
            error = exc
        data = bytes(data)
        if error is None and len(data) == size:
            got = cached_clean(hashlib.sha256(data).digest(), depth, state, None)
            if got is not None:
                return use_clean(state, depth, size, got)
        f = Replay(data, error, f)
    scan_reader(f, patterns, depth, state, size=size)


def scan_reader(f, patterns, depth, state, seekable=None, size=None):
    """Scan one stream to its end; when it is an archive, scan every member the same way, to NEST_DEPTH.
    `seekable` is the file itself at depth 0 (a zip is opened from it after the raw scan). `size` is a member's
    declared size. Returns the SHA-256 of the stream at depth 0. Raises ScanStop with the leave-out reason. A
    content under SCAN_CHUNK is hashed as it is read and its scan skipped when that very content was scanned clean
    in this run (cached_clean); a clean scan to the end is stored."""
    head = read_full(f, SCAN_CHUNK)
    digest = hashlib.sha256(head).digest() if len(head) < SCAN_CHUNK else None
    if digest is not None:
        got = cached_clean(digest, depth, state, seekable)
        if got is not None:
            use_clean(state, depth, len(head), got)
            return digest.hex() if depth == 0 else None
    before = (state['inner_bytes'], state['members'], state['archives_opened'])
    kind = container_kind(head)
    leaf = not kind
    if kind in UNINSPECTABLE:
        raise ScanStop('archive format not inspectable')
    if kind and depth + 1 >= NEST_DEPTH:
        raise ScanStop('nested archives too deep')
    spool = tempfile.SpooledTemporaryFile(max_size=SPOOL_MEMORY) if kind == 'zip' and seekable is None else None
    try:
        src = Tee(head, f, patterns, state, depth, spool, want_sha=size is not None and digest is None)
        if kind:
            state['archives_opened'] += 1
        if kind == 'tar':
            with tarfile.open(fileobj=src, mode='r|') as tar:
                for m in tar:
                    state['members'] += 1
                    if state['members'] > NEST_MEMBERS:
                        raise ScanStop('archive over the scan bound')
                    member_declared(m.name, state.get('spec'))
                    if m.isreg():
                        scan_member(tar.extractfile(m), patterns, depth + 1, state, m.size)
        elif kind in ('gzip', 'bz2', 'xz'):
            opener = {'gzip': lambda s: gzip.GzipFile(fileobj=s, mode='rb'), 'bz2': bz2.BZ2File,
                      'xz': lzma.LZMAFile}[kind]
            with opener(src) as dec:
                scan_reader(dec, patterns, depth + 1, state)
        src.drain()
        if not kind and seekable is not None and trailing_zip(seekable):
            kind, leaf = 'zip', False      # F3a: a zip after other bytes (.pyz, a self-extracting .exe)
            state['archives_opened'] += 1
        if kind == 'zip':
            z = spool if spool is not None else seekable
            z.seek(0)
            with zipfile.ZipFile(z) as zf:
                for info in zf.infolist():
                    state['members'] += 1
                    if state['members'] > NEST_MEMBERS:
                        raise ScanStop('archive over the scan bound')
                    member_declared(info.filename, state.get('spec'))
                    if info.flag_bits & 0x1:
                        raise ScanStop('encrypted archive')
                    if info.is_dir():
                        continue
                    with zf.open(info) as m:
                        scan_member(m, patterns, depth + 1, state, info.file_size)
        done = src.sha.digest() if src.sha is not None else digest
        # an archive member of 1 MiB or more is not stored: while it streams, the counts also grow by the archive
        # around it, so its own could not be told apart (a plain one adds none)
        if done is not None and (done == digest if digest is not None else leaf or depth == 0):
            store_clean(done, depth, state, leaf,
                        (state['inner_bytes'] - before[0] - (src.length if depth else 0),
                         state['members'] - before[1], state['archives_opened'] - before[2]), src.length)
        return done.hex() if depth == 0 else None
    finally:
        if spool is not None:
            spool.close()


def trailing_zip(f):
    """F3a: True when a file not starting with a zip header still holds a zip found by its end of central
    directory record (zipfile's own test), as a zipapp with a shebang line or a self-extracting program does."""
    try:
        f.seek(0)
        return zipfile.is_zipfile(f)
    except OSError:
        return False


def member_declared(name, spec):
    """F4: in a drive-only part, an archive member whose path holds a name the declaration leaves out (a
    declared word such as answer_key, or a role folder, at any depth) leaves the whole containing file out."""
    if spec and any(cov.excluded_name(form, 1, spec) for bit in re.split(r'[\\/]+', str(name)) if bit
                    for form in declared_spellings(bit)):
        raise ScanStop('declared name inside archive')


def declared_spellings(bit):
    """A member name as written and with hyphens and spaces read as underscores (answer-key, answer key)."""
    return dict.fromkeys((bit, re.sub(r'[- ]', '_', bit)))


def open_for_scan(disk):
    return open(disk, 'rb')


def hash_stream(f):
    """(SHA-256 object, bytes) of a stream read to its end."""
    h, n = hashlib.sha256(), 0
    while b := f.read(SCAN_CHUNK):
        h.update(b)
        n += len(b)
    return h, n


def scan_file(disk, patterns, spec=None, data=None):
    """(reason, sha256, counts) for one file: reason '' and the SHA-256 of the bytes scanned when it may be
    archived, else the leave-out reason ('key pattern', 'unreadable', 'archive format not inspectable',
    'encrypted archive', 'archive unreadable', 'nested archives too deep', 'archive over the scan bound',
    'declared name inside archive'). `spec` is a drive-only part's declaration (F4). `data`: the file's bytes when
    read already (read_ahead). A file of 1 MiB or more is hashed before its scan only when a clean content of
    its size is known, and its scan skipped when that very content was scanned clean in this run."""
    state = {'bytes_scanned': 0, 'inner_bytes': 0, 'archives_opened': 0, 'members': 0, 'spec': spec, 'reused': 0}
    scan_plan(patterns)               # empties the verdict cache when the patterns or the key values changed
    try:
        f = open_for_scan(disk) if data is None else io.BytesIO(data)
    except OSError:
        return 'unreadable', None, state
    try:
        with f:
            size = len(data) if data is not None else os.fstat(f.fileno()).st_size
            if size >= SCAN_CHUNK and size in BIG_SIZES:
                h, n = hash_stream(RawFile(f))
                why = DIRTY.get(cache_key(h.digest(), cache_where(0, state)))
                if why:
                    state['reused'] += 1
                    return why, None, state
                got = cached_clean(h.digest(), 0, state, f)
                if got is not None:
                    use_clean(state, 0, n, got)
                    return '', h.hexdigest(), state
                f.seek(0)
            try:
                return '', scan_reader(RawFile(f), patterns, 0, state, seekable=f), state
            except ScanStop as stop:
                if str(stop) in ('key pattern', 'known key value') and state['bytes_scanned'] >= DIRTY_MIN:
                    f.seek(0)
                    h, n = hash_stream(RawFile(f))
                    DIRTY[cache_key(h.digest(), cache_where(0, state))] = str(stop)
                    BIG_SIZES.add(n)
                raise
    except ScanStop as stop:
        return str(stop), None, state
    except UNREADABLE_ARCHIVE:
        return 'archive unreadable', None, state


READ_AHEAD = 24                 # small files read ahead of the scan (each under SCAN_CHUNK: at most 24 MiB)
READ_THREADS = 4                # ... by this many threads: opening a file waits on the system (about 5 ms each)


def small_bytes(disk):
    """The bytes of a file under SCAN_CHUNK, or None (a larger file, or one that cannot be read: the scan opens
    it itself and gives the reason)."""
    try:
        with open_for_scan(disk) as f:
            if os.fstat(f.fileno()).st_size >= SCAN_CHUNK:
                return None
            data = f.read(SCAN_CHUNK)
        return data if len(data) < SCAN_CHUNK else None
    except OSError:
        return None


def read_ahead(files):
    """(logical, disk, bytes or None) for each file in order, small ones read ahead by READ_THREADS threads."""
    waiting, todo = collections.deque(), iter(files)
    with concurrent.futures.ThreadPoolExecutor(READ_THREADS) as pool:
        while True:
            for logical, disk in itertools.islice(todo, READ_AHEAD - len(waiting)):
                waiting.append((logical, disk, pool.submit(small_bytes, disk)))
            if not waiting:
                return
            logical, disk, got = waiting.popleft()
            data = got.result()
            del got                  # only this file's bytes are still held once the caller is done with them
            yield logical, disk, data


def rclone_exe():
    """[rclone path]: on PATH, else the unpacked copy under LOCALAPPDATA/rclone-bin."""
    found = shutil.which('rclone')
    if found:
        return [found]
    for path in sorted((LOCAL / 'rclone-bin').glob('**/rclone.exe')):
        return [str(path)]
    raise Refused('rclone is not installed')


# ---------------------------------------------------------------------------------------------- rclone guard
def remote_ok(remote):
    if remote != DEST and not remote.startswith(DEST + '/'):
        return False
    rest = remote[len(DEST):].lstrip('/')
    return '\\' not in remote and all(bit not in ('', '.', '..') for bit in rest.split('/')) if rest else True


def check_args(args):
    """Refuse any rclone call but the allowed verbs, flags and one remote path under DEST."""
    args = [str(a) for a in args]
    if not args or args[0] not in WRITE_VERBS + READ_VERBS:
        raise Refused('rclone verb %r is not allowed (only %s)' % (args[0] if args else '',
                                                                 ', '.join(WRITE_VERBS + READ_VERBS)))
    positional, i = [], 1
    while i < len(args):
        a = args[i]
        if a.startswith('-'):
            name = a.split('=', 1)[0]
            if name in BARE_FLAGS and '=' not in a:
                i += 1
                continue
            if name not in VALUE_FLAGS:
                raise Refused('rclone flag %r is not allowed' % name)
            value = a.split('=', 1)[1] if '=' in a else (args[i + 1] if i + 1 < len(args) else None)
            if value is None:
                raise Refused('rclone flag %s needs a value' % name)
            if name == '--log-level' and value not in LOG_LEVELS:
                raise Refused('rclone log level %r is not allowed' % value)
            if name == '--size' and not value.isdigit():
                raise Refused('rclone --size must be a byte count')
            i += 1 if '=' in a else 2
            continue
        positional.append(a)
        i += 1
    if len(positional) != 1 or not remote_ok(positional[0]):
        raise Refused('an rclone call names exactly one remote path under %s' % DEST)
    if args[0] == 'rcat':
        if not re.fullmatch(re.escape(DEST) + r'/parts_\d{8}/[^/]+\.(?:tar\.gz|manifest\.json)', positional[0]):
            raise Refused('rcat writes only a new archive or manifest under %s/parts_<date>/' % DEST)
        if not any(a == '--size' or a.startswith('--size=') for a in args):
            raise Refused('rcat needs --size (OneDrive would spool the stream to local disk)')
    return args


def rclone_cmd(exe, args):
    return list(exe) + check_args(args)


def rclone_run(exe, args, timeout=None):
    """One read-only rclone call with a deadline (LIST_TIMEOUT_S, read at call time): at the deadline rclone is
    killed (subprocess.run) and Deadline is raised."""
    timeout = LIST_TIMEOUT_S if timeout is None else timeout
    try:
        return subprocess.run(rclone_cmd(exe, args), capture_output=True, stdin=subprocess.DEVNULL, timeout=timeout,
                              creationflags=cov.no_window())
    except subprocess.TimeoutExpired:
        raise Deadline('rclone %s passed its deadline of %d s' % (args[0], timeout))


# ---------------------------------------------------------------------------------------------------- parts
def part_rows(paths, within=None):
    """{part: {'excluded', 'irreplaceable'}} from backup_coverage's stat-only walk (no content read, no git, no
    Drive). With `within`, only the folders that part can hold are entered."""
    extra = paths.get('extra') or {}
    own = {p['part']: p['irreplaceable'] for p in extra.get('parts') or ()}
    cov.DECLARED_PARTS = tuple(own)
    declared = {}
    files, links, skipped = cov.walk(paths['main'], within=within, extra=extra, declared=declared)
    by_part = {}
    for logical in files:
        by_part.setdefault(cov.part_of(logical), []).append(logical)
    for logical in links:
        by_part.setdefault(cov.link_part(logical), [])
    for part in skipped:
        by_part.setdefault(part, [])
    own_declared = {lg: why for lg, (why, is_dir) in declared.items() if is_dir and lg.count('/') == 2}
    for logical in own_declared:
        by_part.setdefault(logical, [])
    roots = {r['logical']: r['irreplaceable'] for r in extra.get('roots', ())}
    rows = {}
    for part, members in by_part.items():
        if within is not None and part != within:
            continue
        reason = own.get(part) or cov.irreplaceable(part, members)
        if not reason and cov.drive_only(part) and part not in own_declared:
            reason = roots.get('/'.join(part.split('/')[:2]), 'drive-only root')
        rows[part] = {'excluded': bool((skipped.get(part) or own_declared.get(part)) and not members),
                      'irreplaceable': reason}
    return rows


def list_parts(paths):
    """{part: {'excluded', 'irreplaceable'}} for --all from folder listings of the top levels only (each root,
    external/s05, the declared drive-only roots), in backup_coverage's part naming; no file is stat'ed or read.
    The files of each part are walked later, one part at a time. A part with no file is skipped then."""
    extra = paths.get('extra') or {}
    own = {p['part']: p['irreplaceable'] for p in extra.get('parts') or ()}
    cov.DECLARED_PARTS = tuple(own)
    rows = {}

    def add(part, excluded=False, reason=None):
        if reason is None:
            reason = cov.irreplaceable(part, ())
        rows[part] = {'excluded': excluded, 'irreplaceable': reason}

    def entries(folder):
        try:
            return list(os.scandir(folder))
        except OSError:
            return []

    for name, rel in cov.ROOTS:
        root = Path(paths['main']).joinpath(*rel)
        if cov.is_link(root) or not root.is_dir():
            continue
        for e in entries(root):
            logical = name + '/' + e.name
            if cov.is_link(e.path) or not e.is_dir(follow_symlinks=False):
                add(name + '/' + cov.LOOSE)
            elif logical in cov.SPLIT:
                for s in entries(e.path):
                    if s.is_dir(follow_symlinks=False) and not cov.is_link(s.path):
                        add(logical + '/' + s.name, excluded=s.name in cov.SKIP_DIRS)
                    else:
                        add(logical + '/' + cov.LOOSE)
            elif logical in cov.REGENERABLE:
                add(logical, excluded=True)
                for part in own:
                    if part.rsplit('/', 1)[0] == logical and Path(e.path, part.rsplit('/', 1)[1]).is_dir():
                        add(part, reason=own[part] or cov.irreplaceable(part, ()))
            else:
                add(logical, excluded=e.name in cov.SKIP_DIRS)
    for r in extra.get('roots', ()):
        disk, spec = Path(r['disk']), extra.get('spec') or {}
        if cov.is_link(disk) or not disk.is_dir():
            continue
        for e in entries(disk):
            if cov.excluded_name(e.name, 1, spec):
                if e.is_dir(follow_symlinks=False):
                    add(r['logical'] + '/' + e.name, excluded=True, reason='')
                continue
            folder = e.is_dir(follow_symlinks=False) and not cov.is_link(e.path)
            add(r['logical'] + '/' + (e.name if folder else cov.LOOSE), reason=r['irreplaceable'])
    return rows


def extra_cred(logical):
    """Why a member is a credential by the OneDrive additions (a name, a suffix, a folder on its path), or ''."""
    bits = logical.split('/')
    name = bits[-1].lower()
    if name in EXTRA_CRED_NAMES or name.endswith(EXTRA_CRED_SUFFIXES):
        return 'credential name'
    if any(b.lower() in EXTRA_CRED_DIRS for b in bits[:-1]):
        return 'credential folder'
    return ''


def gather_part(paths, part, scan=True, patterns=None, stats=None, held=None):
    """archive_parts.gather's walk and leave-out rules (its own key scan, which reads files up to 5 MB, is not
    used), the OneDrive name additions, then this tool's key scan of every remaining file whatever its size
    (scan_file). scan=False never reads a file's content (dry run). `stats`, when given, gets the scan counts
    and, under 'sha256', the SHA-256 of every kept file's scanned bytes (the passes must see the same bytes).
    `held` {logical: (size, mtime)}, when given, keeps a file equal to its entry without a scan (its earlier scan
    stands, scan_held): for the unchanged test only, never for an upload."""
    if scan:
        patterns = default_patterns() if patterns is None else patterns
    spec = part_spec(paths, part)
    files, links, left = ap.gather(paths['main'], part, [], paths.get('extra'))
    stats = {} if stats is None else stats
    stats.update(files_scanned=0, bytes_scanned=0, inner_bytes_scanned=0, archives_opened=0, members_scanned=0,
                 verdicts_reused=0, left_out={}, sha256={})
    kept, to_scan = [], []
    for logical, disk in files:
        why = extra_cred(logical)
        if why:
            left.append((logical, why))
        elif not scan or (held and logical in held and same_facts(disk, held[logical])):
            kept.append((logical, disk))
        else:
            to_scan.append((logical, disk))
    for logical, disk, data in read_ahead(to_scan):
        why, digest, counts = scan_file(disk, patterns, spec=spec, data=data)
        stats['files_scanned'] += 1
        stats['bytes_scanned'] += counts['bytes_scanned']
        stats['inner_bytes_scanned'] += counts['inner_bytes']
        stats['archives_opened'] += counts['archives_opened']
        stats['members_scanned'] += counts['members']
        stats['verdicts_reused'] += counts.get('reused', 0)
        if why:
            stats['left_out'][why] = stats['left_out'].get(why, 0) + 1
            left.append((logical, why))
        else:
            stats['sha256'][logical] = digest
            kept.append((logical, disk))
    return kept, links, left


def part_spec(paths, part):
    return ((paths.get('extra') or {}).get('spec') or {}) if cov.drive_only(part) else None


def same_facts(disk, fact):
    try:
        st = os.stat(disk, follow_symlinks=False)
    except OSError:
        return False
    return (st.st_size, float(st.st_mtime)) == (fact[0], float(fact[1]))


# ------------------------------------------------------------------------ the unchanged test before a scan
# The code the verdicts stand on, as loaded: this tool, the shared walk and key patterns (archive_parts) and the
# declared names inside archives (backup_coverage.excluded_name; review 3, F5).
SOURCES = (__file__, ap.__file__, cov.__file__)
SOURCE_SHA = hashlib.sha256(b''.join(hashlib.sha256(Path(p).read_bytes()).digest() for p in SOURCES)).hexdigest()
KEY_SOURCE_STATE = ['not loaded']      # set by load_known_values: no value, no hash or length of one


def scan_id(patterns, spec):
    """What an earlier scan's verdicts stand on: the patterns, the code (SOURCES), a drive-only part's declaration and
    the state of the key sources. Under a different id the earlier scan counts for nothing."""
    body = json.dumps([[(rx.pattern, rx.flags) for rx in patterns], SOURCE_SHA, sys.version, KEY_SOURCE_STATE,
                       spec], sort_keys=True, default=sorted)
    return hashlib.sha256(body.encode('utf-8')).hexdigest()


def scans_file(paths):
    return Path(paths['log']).parent / 'onedrive_archive_scans.json'


def read_scans(paths):
    try:
        got = json.loads(scans_file(paths).read_text(encoding='utf-8'))
        return got if isinstance(got, dict) else {}
    except (OSError, ValueError):
        return {}


def note_scan(paths, part, file, sid):
    """Record that the files of this part's verified archive were all scanned clean under scan id `sid`."""
    got = read_scans(paths)
    got[part] = {'file': file, 'scan_id': sid}
    p = scans_file(paths)
    tmp = p.with_name(p.name + '.tmp')
    tmp.write_text(json.dumps(got, indent=0, sort_keys=True), encoding='utf-8')
    try:
        os.replace(tmp, p)
    except OSError:          # held open: the next run scans the part again; this upload stays verified
        pass


def scan_held(paths, part, sid):
    """The newest verified manifest's {path: (size, mtime)} when its archive's files were scanned clean under this
    very scan id, else None."""
    line, rec = newest_upload(paths, part), read_scans(paths).get(part)
    if not isinstance(rec, dict):
        rec = {}
    if line is None or rec.get('file') != line['file'] or rec.get('scan_id') != sid:
        return None
    return held_entries(line)


def held_entries(line, check_sha=True):
    """{path: (size, mtime)} of an upload line's local manifest copy (proved by its logged SHA-256), or None."""
    try:
        body = Path(line['manifest_local']).read_bytes()
        if check_sha and hashlib.sha256(body).hexdigest() != line.get('manifest_sha256'):
            return None
        return {e['path']: (e['size'], float(e['mtime'])) for e in json.loads(body.decode('utf-8'))['entries']}
    except (OSError, ValueError, KeyError, TypeError):
        return None


def newest_upload(paths, part):
    lines = [ln for ln in cov.read_log(paths['log']) if ln.get('tool') == TOOL and ln.get('verified') is True
             and ln.get('part') == part and ln.get('manifest_local') and ln.get('file')]
    return max(lines, key=lambda ln: cov.parse_time(ln.get('time')) or 0) if lines else None


def file_facts(files):
    """{logical: (size, mtime)} by os.stat (the real run)."""
    out = {}
    for logical, disk in files:
        st = os.stat(disk, follow_symlinks=False)
        out[logical] = (st.st_size, st.st_mtime)
    return out


def unchanged_since(paths, part, facts, check_sha=True):
    """The remote archive of the newest verified upload of this part when every file equals its manifest entry
    (same path set, size and mtime; `facts` {logical: (size, mtime)}), else None. The manifest is read from its
    local copy; check_sha also proves that copy by the logged SHA-256 (the dry run computes no hash)."""
    line = newest_upload(paths, part)
    if line is None:
        return None
    held = held_entries(line, check_sha)
    return line['file'] if held is not None and held == {k: (v[0], float(v[1])) for k, v in facts.items()} else None


def dry_count(paths, part):
    """archive_parts.gather's walk and leave-out rules without its key scan, from directory listings alone:
    sizes and times from the listing (no per-file open on Windows), a file's link count read only when its
    size could meet a size-and-links rule. Returns (facts {logical: (size, mtime)}, links, left [(logical, why)])."""
    extra = paths.get('extra')
    root, loose = ap.part_root(paths['main'], part, extra)
    prefix = part.rsplit('/', 1)[0] if loose else part
    rules = cov.archive_exclusions()
    floor = min((int(r['min_bytes']) for r in rules if r.get('min_bytes') is not None), default=None)
    spec = (extra or {}).get('spec') or {} if cov.drive_only(part) else None
    facts, links, left = {}, [], []
    if spec is not None and not loose and cov.excluded_name(root.name, 1, spec):
        return facts, links, [(prefix, 'declared out of scope')]
    if cov.is_link(root):
        return facts, [prefix], left
    stack = [(root, prefix)]
    while stack:
        d, logical_dir = stack.pop()
        try:
            entries = sorted(os.scandir(d), key=lambda e: e.name)
        except OSError:
            continue
        for e in entries:
            logical = logical_dir + '/' + e.name
            if spec is not None and cov.excluded_name(e.name, logical.count('/') - 1, spec):
                left.append((logical, 'declared out of scope'))
                continue
            if e.is_symlink() or e.is_junction():
                links.append(logical)
                continue
            if e.is_dir(follow_symlinks=False):
                if not loose and e.name not in cov.SKIP_DIRS and logical not in cov.REGENERABLE:
                    stack.append((Path(e.path), logical))
                continue
            if cov.credential_name(e.name):
                left.append((logical, 'credential name'))
                continue
            st = e.stat(follow_symlinks=False)
            if rules:
                n = os.stat(e.path, follow_symlinks=False).st_nlink if floor is not None and st.st_size >= floor else 1
                why = cov.archive_excluded(logical, st.st_size, n, rules)
                if why:
                    left.append((logical, why))
                    continue
            why = extra_cred(logical)
            if why:
                left.append((logical, why))
                continue
            facts[logical] = (st.st_size, st.st_mtime)
    return facts, links, left


# -------------------------------------------------------------------------------------------- archive build
class Counter:
    """The size pass's sink: counts bytes, keeps none."""

    def __init__(self):
        self.n = 0

    def write(self, b):
        self.n += len(b)
        return len(b)

    def flush(self):
        pass


def check_member(logical, disk, digest, expect, size=None, mtime_ns=None):
    """Raise Changed when a member's SHA-256 is not the expected one (its key scan's, or its size pass's), or,
    for a file read from disk, its size or modification time is no longer the one the size pass recorded."""
    if expect is not None and (digest is None or expect.get(logical) != digest):
        raise Changed(logical)
    if size is not None:
        st = os.stat(disk, follow_symlinks=False)
        if st.st_size != size or st.st_mtime_ns != mtime_ns:
            raise Changed(logical)


def tar_gz(sink, files=None, members=None, hash_members=False, expect=None):
    """Write the deterministic tar.gz into `sink` (gzip header time 0). The size pass gives `files` and gets
    the members (tar headers taken once, so the upload pass writes the same headers); the upload pass gives
    `members` back. With `expect` {logical: SHA-256} every member's bytes as written must hash to it and its
    size and time must still be the size pass's, else Changed. Returns (members, manifest entries)."""
    gz = gzip.GzipFile(filename='', mode='wb', fileobj=sink, compresslevel=1, mtime=0)
    entries, by_arc, built = [], {}, []
    with tarfile.open(fileobj=gz, mode='w|') as tar:
        source = members if members is not None else files
        for item in source:
            if members is None:
                logical, disk = item
                st = os.stat(disk, follow_symlinks=False)
                info = tar.gettarinfo(disk, arcname=logical)
                size, mtime_ns = st.st_size, st.st_mtime_ns
                if info.isreg() and info.size != size:
                    raise Changed(logical)
                built.append((logical, disk, info, size, mtime_ns))
            else:
                logical, disk, info, size, mtime_ns = item
            if info.islnk():
                tar.addfile(info)
                digest = by_arc.get(info.linkname)
                check_member(logical, disk, digest, expect)
            else:
                with open(disk, 'rb') as f:
                    reader = ap.HashReader(f) if hash_members else f
                    tar.addfile(info, reader)
                digest = reader.h.hexdigest() if hash_members else None
                check_member(logical, disk, digest, expect, size, mtime_ns)
                by_arc[logical] = digest
            entries.append({'path': logical, 'size': size, 'mtime': info.mtime, 'sha256': digest})
    gz.close()
    return (built if members is None else members), entries


def measure(files, expect=None):
    """The size pass: (bytes, members, manifest entries). Reads, hashes and compresses every member; writes
    nothing anywhere. With `expect` (the key scan's SHA-256 per file) a member whose bytes differ is Changed."""
    sink = Counter()
    members, entries = tar_gz(sink, files=files, hash_members=True, expect=expect)
    return sink.n, members, entries


class Upload:
    """A write-only file object: every byte is hashed (SHA-256, MD5, QuickXorHash), counted and sent to rcat."""

    def __init__(self, cmd, size=0):
        self.proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL,
                                     stderr=subprocess.DEVNULL, creationflags=cov.no_window())
        self.sha, self.md5, self.qx, self.n = hashlib.sha256(), hashlib.md5(), quickxor.QuickXor(), 0
        # F6: the whole rcat (writing and finishing) has a deadline scaled to its bytes, with a floor; at the
        # deadline a timer kills rclone, so a stalled write fails instead of blocking the run
        self.deadline_s = rcat_deadline(size)
        self.expired = False
        self.timer = threading.Timer(self.deadline_s, self._expire)
        self.timer.daemon = True
        self.timer.start()

    def _expire(self):
        self.expired = True
        try:
            self.proc.kill()
        except OSError:
            pass

    def _check(self):
        if self.expired:
            raise Deadline('rclone rcat passed its deadline of %d s' % self.deadline_s)

    def write(self, b):
        self._check()
        b = bytes(b)
        self.sha.update(b)
        self.md5.update(b)
        self.qx.update(b)
        self.n += len(b)
        try:
            self.proc.stdin.write(b)
        except OSError:
            self._check()
            raise
        return len(b)

    def flush(self):
        self._check()
        try:
            self.proc.stdin.flush()
        except OSError:
            self._check()
            raise

    def finish(self):
        try:
            self.proc.stdin.close()
        except OSError:
            self._check()
            raise
        rc = self.proc.wait()          # the timer bounds this wait too
        self.timer.cancel()
        self._check()
        return rc

    def abort(self):
        """Kill rclone before the stream is complete: the upload session is never finished, so no file."""
        self.timer.cancel()
        try:
            self.proc.kill()
        except OSError:
            pass
        finally:
            self.proc.wait()


class Deadline(Exception):
    """An rclone call passed its deadline and was killed."""


RCAT_FLOOR_S = 900               # F6: every rcat gets at least this long
RCAT_MIN_RATE = 256 * 1024       # ... plus its bytes at this slow uplink rate (bytes a second)
LIST_TIMEOUT_S = 300             # every listing call


def rcat_deadline(size):
    return int(RCAT_FLOOR_S + max(0, int(size)) / RCAT_MIN_RATE)


def rcat_args(remote, size, log):
    return ['rcat', '--size', str(size), '--retries', '1', '--onedrive-chunk-size', CHUNK, '--log-level', 'INFO',
            '--log-file', str(log), remote]


def upload_bytes(exe, remote, body, log):
    up = Upload(rclone_cmd(exe, rcat_args(remote, len(body), log)), size=len(body))
    try:
        up.write(body)
    except BaseException:
        up.abort()
        raise
    return up.finish(), up.qx.hex()


def norm_qx(value):
    """A QuickXorHash as 40 lower-case hex digits, from rclone's hex or OneDrive's base64 form; '' otherwise."""
    v = str(value or '').strip()
    if re.fullmatch(r'[0-9a-fA-F]{40}', v):
        return v.lower()
    try:
        raw = base64.b64decode(v, validate=True)
    except ValueError:
        return ''
    return raw.hex() if len(raw) == 20 else ''


def remote_names(exe, folder):
    """The file names in the day's folder (read-only); an absent folder is empty. Unreadable (any rclone
    failure: no network, an expired token) or no answer by the deadline refuses."""
    try:
        done = rclone_run(exe, ['lsjson', '--files-only', folder])
    except Deadline as exc:
        raise Refused('the remote folder cannot be read (%s); nothing is uploaded' % exc)
    if done.returncode == 3:
        return set()
    if done.returncode != 0:
        raise Refused('the remote folder cannot be read (rclone exit %d); nothing is uploaded' % done.returncode)
    try:
        return {e.get('Name') for e in json.loads((done.stdout or b'[]').decode('utf-8', 'replace') or '[]')}
    except (ValueError, AttributeError):
        raise Refused('the remote folder listing is not readable; nothing is uploaded')


def remote_facts(exe, folder, names, tries=3, sleep=time.sleep):
    """{name: {'size', 'quickxor'}} for `names`, read by one listing of the folder with OneDrive's stored hashes.
    A missing hash (OneDrive may add it a little later) is read again, up to `tries` listings."""
    facts = {}
    for attempt in range(tries):
        done = rclone_run(exe, ['lsjson', '--files-only', '--hash', '--hash-type', 'quickxor', folder])
        if done.returncode == 0:
            listing = json.loads((done.stdout or b'[]').decode('utf-8', 'replace') or '[]')
            facts = {e.get('Name'): {'size': e.get('Size'),
                                     'quickxor': norm_qx((e.get('Hashes') or {}).get('quickxor'))}
                     for e in listing if e.get('Name') in names}
            if all(facts.get(n, {}).get('quickxor') for n in names):
                return facts
        if attempt + 1 < tries:
            sleep(10)
    return facts


def verdict(facts, name, written, qx, mname, mlen, mqx):
    """Verified: OneDrive holds both files with the size and QuickXorHash of the local streams."""
    a, m = facts.get(name) or {}, facts.get(mname) or {}
    return bool(qx and mqx and a.get('size') == written and a.get('quickxor') == qx
                and m.get('size') == mlen and m.get('quickxor') == mqx)


def describe(exc, only):
    """An error for the log line; a drive-only part's carries no path (an OSError message names its file)."""
    if only:
        return type(exc).__name__
    return ('%s: %s' % (type(exc).__name__, exc))[:300]


def archive_part(paths, part, exe, now=None, patterns=None, force=False, sleep=time.sleep):
    """Archive one part to OneDrive; returns its line (appended to the log when an upload was tried)."""
    now = now or dt.datetime.now().astimezone()
    only = ap.never_in_git(part)
    copies = Path(paths.get('manifests') or cov.manifest_dir(paths['main']))
    if only:            # its manifest names its files: never where git would carry it
        ap.refuse_inside_git_backup(paths, copies)
    stats = {}
    patterns = default_patterns() if patterns is None else patterns
    sid = scan_id(patterns, part_spec(paths, part))
    held = None if force else scan_held(paths, part, sid)
    if held:        # files equal to the verified manifest, scanned clean under this very id, are not read again;
        try:        # any other file is scanned (one left out before is left out again): the same answer as below
            files, _, _ = gather_part(paths, part, scan=True, patterns=patterns, stats=stats, held=held)
            since = unchanged_since(paths, part, file_facts(files))
        except OSError:
            since = None
        stats.pop('sha256', None)
        if since:
            return {'part': part, 'skipped': 'unchanged since %s' % since, 'key_scan': stats}
    files, links, left = gather_part(paths, part, scan=True, patterns=patterns, stats=stats)
    scanned = stats.pop('sha256')
    if not files:
        return {'part': part, 'skipped': 'no file to archive', 'key_scan': stats}
    try:
        facts = file_facts(files)
    except OSError:            # a file gone since the walk: treated as changed
        facts = {}
    since = None if force else unchanged_since(paths, part, facts)
    if since:
        note_scan(paths, part, since, sid)
        return {'part': part, 'skipped': 'unchanged since %s' % since, 'key_scan': stats}
    line = {'part': part, 'source': part.rsplit('/', 1)[0] if part.endswith('/' + cov.LOOSE) else part,
            'target': 'onedrive'}
    if only:
        line['drive_only'] = True
    stem = part.replace('/', '__').replace('(', '').replace(')', '') + '__' + now.strftime('%Y%m%d-%H%M%S')
    folder = '%s/parts_%s' % (DEST, now.strftime('%Y%m%d'))
    name, mname = stem + '.tar.gz', stem + '.manifest.json'
    remote, mremote = folder + '/' + name, folder + '/' + mname
    if {name, mname} & remote_names(exe, folder):
        raise Refused('the remote name exists; nothing is overwritten')
    logs = Path(paths['log']).parent / 'onedrive_archive_logs'
    logs.mkdir(parents=True, exist_ok=True)
    line.update(file=remote, manifest=mremote, files=len(files), links_not_followed=len(links), verified=False,
                key_scan=stats)
    try:
        size, members, first = measure(files, expect=scanned)
        up = Upload(rclone_cmd(exe, rcat_args(remote, size, logs / (stem + '.log'))), size=size)
        try:
            _, entries = tar_gz(up, members=members, hash_members=True,
                                expect={e['path']: e['sha256'] for e in first})
        except BaseException:
            up.abort()
            raise
        rc = up.finish()
        line.update(bytes=up.n, size_pass_bytes=size, sha256=up.sha.hexdigest(), md5=up.md5.hexdigest(),
                    quickxor=up.qx.hex(), rclone_exit=rc)
        if up.n != size:
            line['error'] = 'the part changed between the size pass and the upload'
        elif rc != 0:
            line['error'] = 'rclone rcat exit %d' % rc
        else:
            body = json.dumps({'part': part, 'archive': name, 'entries': entries}, indent=0).encode('utf-8')
            copies.mkdir(parents=True, exist_ok=True)
            local = copies / mname
            local.write_bytes(body)
            mrc, mqx = upload_bytes(exe, mremote, body, logs / (stem + '.manifest.log'))
            if mrc != 0:
                line['error'] = 'rclone rcat exit %d (manifest)' % mrc
            facts = remote_facts(exe, folder, (name, mname), sleep=sleep) if mrc == 0 else {}
            line.update(manifest_local=str(local), manifest_sha256=hashlib.sha256(body).hexdigest(),
                        manifest_quickxor=mqx, manifest_rclone_exit=mrc,
                        remote_bytes=(facts.get(name) or {}).get('size'),
                        remote_quickxor=(facts.get(name) or {}).get('quickxor'),
                        verified=(verdict(facts, name, up.n, up.qx.hex(), mname, len(body), mqx)
                                  and local.stat().st_size == len(body)),
                        verified_how=VERIFIED_HOW)
    except Changed as exc:      # the upload, if started, was killed before its end: OneDrive keeps no file
        line['error'] = 'a file changed after its key scan or between the size pass and the upload' + (
            '' if only else ': %s' % exc)
    except Deadline as exc:     # rclone was killed at its deadline (F6)
        line['error'] = str(exc)
    except (OSError, tarfile.TarError, subprocess.TimeoutExpired, ValueError) as exc:
        line['error'] = describe(exc, only)
    line.update(ap.left_counts(left) if only else {'links': links, 'left_out': [p for p, _ in left]})
    line.update(time=now.isoformat(timespec='seconds'), tool=TOOL)
    Path(paths['log']).parent.mkdir(parents=True, exist_ok=True)
    with open(paths['log'], 'a', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps(line) + '\n')
    if line['verified'] is True:
        note_scan(paths, part, remote, sid)
    return line


def dry_run_part(paths, part):
    """Counts from directory listings: no file content read, no hash, no rclone call."""
    facts, links, left = dry_count(paths, part)
    out = {'part': part, 'files': len(facts), 'bytes': sum(s for s, _ in facts.values()),
           'links_not_followed': len(links)}
    out.update(ap.left_counts(left) if cov.drive_only(part) else {'left_out': len(left)})
    out['unchanged_since'] = unchanged_since(paths, part, facts, check_sha=False)
    out['key_scan'] = 'not run in a dry run'      # the real run may leave out more (scan_file's reasons)
    return out


def keep_report(paths, keep):
    """[(source, [remote archives beyond the newest `keep`])] from the log: a report; nothing is deleted."""
    groups = {}
    for ln in cov.read_log(paths['log']):
        if ln.get('tool') == TOOL and ln.get('verified') is True and ln.get('file'):
            groups.setdefault(ln.get('source') or ln.get('part'), []).append(ln)
    out = []
    for key, items in sorted(groups.items()):
        items.sort(key=lambda ln: cov.parse_time(ln.get('time')) or 0, reverse=True)
        if len(items) > keep:
            out.append((key, [ln['file'] for ln in items[keep:]]))
    return out


# ------------------------------------------------------------------------- run guards (as drive_paced's)
def lock_file():
    return mc.PRIVATE / 'onedrive_archive.lock'


LOCK_ALERT_HOURS = 26      # F6: a lock held longer than this is a stuck run: the run that finds it writes ALERT.md


def holder_file():
    p = lock_file()
    return p.with_name(p.name + '.json')


def holder_info():
    try:
        return json.loads(holder_file().read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return {}


def process_start(pid):
    """The creation time of a running process (an opaque integer), or None when no such process runs. Windows:
    OpenProcess, GetExitCodeProcess (still active), GetProcessTimes; never a signal (os.kill on Windows would
    end the process)."""
    try:
        pid = int(pid)
    except (TypeError, ValueError):
        return None
    if os.name != 'nt':
        try:
            os.kill(pid, 0)
        except OSError:
            return None
        return -1
    import ctypes
    from ctypes import wintypes
    k = ctypes.windll.kernel32
    h = k.OpenProcess(0x1000, False, pid)          # PROCESS_QUERY_LIMITED_INFORMATION
    if not h:
        return None
    try:
        code = wintypes.DWORD()
        if not k.GetExitCodeProcess(h, ctypes.byref(code)) or code.value != 259:      # STILL_ACTIVE
            return None
        times = [wintypes.FILETIME() for _ in range(4)]
        if not k.GetProcessTimes(h, *[ctypes.byref(t) for t in times]):
            return -1
        return (times[0].dwHighDateTime << 32) | times[0].dwLowDateTime
    finally:
        k.CloseHandle(h)


def holder_alive(info):
    """True while the process the holder record names still runs (same pid and the same start time)."""
    start = process_start(info.get('pid'))
    return start is not None and (info.get('proc_start') in (None, -1) or start == info.get('proc_start'))


def lock():
    """The open lock file when this run holds the onedrive_archive lock, None when another run does (drive_paced's
    lock, its own file): Windows an msvcrt byte-range lock, POSIX flock; the system releases it when the holder
    process ends, however it ends. F6: the holder's pid, its process start time and the run's start time are
    written beside it (onedrive_archive.lock.json); the lock is taken over only when that process is gone (a
    recorded holder that still runs keeps it even when the lock file itself was replaced)."""
    path = lock_file()
    path.parent.mkdir(parents=True, exist_ok=True)
    f = open(path, 'a+')
    try:
        if os.name == 'nt':
            import msvcrt
            msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(f.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        f.close()
        return None
    info = holder_info()
    if info.get('pid') not in (None, os.getpid()) and holder_alive(info):
        f.close()
        return None
    holder_file().write_text(json.dumps({'pid': os.getpid(), 'proc_start': process_start(os.getpid()),
                                         'started': mc.iso(), 'started_epoch': time.time()}), encoding='utf-8')
    return f


def lock_held_report():
    """The trace line (and, past LOCK_ALERT_HOURS or for a holder that is gone, the ALERT.md line) of a run that
    found the lock held. Returns the details."""
    info = holder_info()
    age_h = round((time.time() - float(info.get('started_epoch') or time.time())) / 3600, 1)
    alive = holder_alive(info) if info else None
    det = {'holder_pid': info.get('pid'), 'holder_started': info.get('started'), 'held_hours': age_h,
           'holder_running': alive}
    trace('skipped', reason='another onedrive_archive run holds the lock', **det)
    if age_h >= LOCK_ALERT_HOURS or alive is False:
        alert('lock_stuck', 'OneDrive backup did not run: its lock is held by pid %s since %s (%.1f h; that process '
              'is %s). A stuck run? Look at it before the next daily run.'
              % (info.get('pid'), info.get('started'), age_h, 'running' if alive else 'gone or unknown'))
    return det


def on_refused(part, exc, failed):
    """F5: a refused part (the remote folder unreadable: no network, an expired token, any rclone failure; an
    existing name; not a part) is traced, alerted and counted as failed, so the run never ends 'done'. True when
    the run must stop (the remote folder cannot be read: every later part would be refused the same way)."""
    failed.append(part)
    trace('refused', part=part, reason=str(exc)[:200])
    alert('refused', 'OneDrive backup refused part %s: %s.' % (part, str(exc)[:200]))
    return 'remote folder cannot be read' in str(exc)


SCAN_DECLARED = ('declared name inside archive',)     # left out by a drive-only declaration, not by the scan


def alert_left_out(part, key_scan):
    """F8: one ALERT.md line per part (at most once an hour) when the key scan left files out for any reason but
    a declaration (credential names, drive-only and regenerable rules leave files out before the scan and are
    not counted here): counts by reason, never a name."""
    counts = {r: n for r, n in ((key_scan or {}).get('left_out') or {}).items() if r not in SCAN_DECLARED and n}
    if counts:
        alert('left_out:' + part, 'OneDrive backup left %d file(s) of part %s out of its archive after the key '
              'scan: %s. They are not backed up by this tool.' % (
                  sum(counts.values()), part, ', '.join('%s %d' % kv for kv in sorted(counts.items()))))
    return counts


def trace(result, **details):
    """One line in mechanism_trace.jsonl (mechanism_common.trace), mechanism onedrive_archive."""
    return mc.trace(TOOL, result, **details)


def alert(key, text, every=mc.ALERT_EVERY_S):
    """One dated line at the top of ALERT.md (mechanism_common.alert), at most once an hour per key."""
    return mc.alert('onedrive_archive:' + key, text, every=every)


def paused_now(part):
    """True when this run must start nothing more: free disk on the disk config/drive_no_download.json
    upload_pause declares is under its floor_gib (read now, archive_parts.pause_check), or no floor is
    declared. One 'paused' trace line and one ALERT.md line; the next scheduled run resumes."""
    try:
        ap.pause_check()
    except ap.Paused as exc:
        trace('paused', part=part, disk=str(exc.disk), free_gib=round(exc.free / mc.GIB, 2),
              floor_gib=round(exc.floor / mc.GIB, 2), note='the next scheduled run resumes above the floor')
        alert('paused', 'OneDrive backup paused (onedrive_archive, before part %s): %s free %.1f GiB under floor '
              '%.1f GiB; nothing more is started; the next scheduled run resumes when free disk is above the floor.'
              % (part, str(exc.disk).rstrip('/\\'), exc.free / mc.GIB, exc.floor / mc.GIB))
        return True
    except ap.Refused as exc:
        trace('paused', part=part, reason=str(exc)[:200])
        alert('paused', 'OneDrive backup paused (onedrive_archive): %s' % str(exc)[:200])
        return True
    return False


def wait_for_room(part, max_wait_s, sleep=time.sleep):
    """drive_paced's disk wait: True when free disk on C: is at least its floor (archive_parts.DISK_FLOOR) plus
    this tool's largest temporary need (NEST_SPOOL, a nested zip copied aside for the scan; the archive itself is
    never written to disk); polled every archive_parts.POLL_S with a 'waiting' trace line every WAIT_TRACE_S;
    False when the wait ran out ('held' trace and ALERT.md lines); None when the upload pause floor holds."""
    start, last_trace = time.time(), 0.0
    need = ap.DISK_FLOOR + NEST_SPOOL
    while True:
        if paused_now(part):
            return None
        free, t = ap.free_disk(), time.time()
        if free >= need:
            return True
        state = {'part': part, 'free_gib': round(free / mc.GIB, 2), 'need_gib': round(need / mc.GIB, 2)}
        if t - start >= max_wait_s:
            trace('held', waited_min=round((t - start) / 60, 1), **state)
            alert('held', 'OneDrive backup held (onedrive_archive): part %s needs %.1f GiB free on C:; free %.1f '
                  'GiB. Nothing was uploaded; the next daily run tries again.'
                  % (part, state['need_gib'], state['free_gib']))
            return False
        if t - last_trace >= ap.WAIT_TRACE_S:
            trace('waiting', **state)
            last_trace = t
        sleep(ap.POLL_S)


def ram_ok():
    """mechanism_common.wait_for_ram (2.1 GiB, ten minutes); on a refusal a 'deferred_ram' trace line and an
    ALERT.md line, as drive_paced."""
    if mc.wait_for_ram(TOOL):
        return True
    trace('deferred_ram', ram_free_gib=mc.free_ram_gib())
    alert('ram', 'OneDrive backup did not start: free RAM stayed under %.1f GiB for 10 minutes.' % mc.RAM_START_GIB)
    return False


def main(argv=None, sleep=time.sleep):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0], allow_abbrev=False)
    ap.add_argument('parts', nargs='*')
    ap.add_argument('--all', action='store_true', help='every part backup_coverage lists (not excluded)')
    ap.add_argument('--dry-run', action='store_true', help='counts from a stat-only walk; no read, no rclone')
    ap.add_argument('--force', action='store_true', help='upload a part even when unchanged since its last upload')
    ap.add_argument('--keep-report', action='store_true')
    ap.add_argument('--keep', type=int, default=3)
    ap.add_argument('--list-remote', action='store_true', help='one read-only listing of the OneDrive folder')
    ap.add_argument('--max-wait-min', type=float, default=240, help='longest wait for free disk before a part')
    ap.add_argument('--main')
    ap.add_argument('--log')
    ap.add_argument('--manifests')
    args = ap.parse_args(argv)
    paths = cov.default_paths(args.main)
    for key in ('log', 'manifests'):
        if getattr(args, key):
            paths[key] = Path(getattr(args, key))
    if args.keep_report:
        report = keep_report(paths, args.keep)
        for key, older in report:
            print('%s: %d archives beyond the newest %d (report only, nothing deleted)' % (key, len(older), args.keep))
            for p in older:
                print('    ' + p)
        if not report:
            print('no part has more than %d verified archives' % args.keep)
        return 0
    if args.list_remote:
        try:
            done = rclone_run(rclone_exe(), ['lsjson', '--files-only', '--recursive', DEST])
        except Deadline as exc:
            print(json.dumps({'list_remote': str(exc)}))
            return 1
        if done.returncode not in (0, 3):
            print(json.dumps({'list_remote': 'rclone exit %d' % done.returncode}))
            return 1
        listing = json.loads((done.stdout or b'[]').decode('utf-8', 'replace') or '[]') if done.returncode == 0 else []
        print(json.dumps({'list_remote': DEST, 'files': len(listing), 'bytes': sum(e.get('Size') or 0 for e in listing)}))
        return 0
    started = time.monotonic()
    rows = {}
    if args.all:
        rows = list_parts(paths)
        wanted = [p for p, r in rows.items() if not r['excluded']]
    else:
        wanted = list(dict.fromkeys(args.parts))
        for part in wanted:
            rows.update(part_rows(paths, within=part))
    if not wanted:
        print('name parts or pass --all')
        return 2
    wanted.sort(key=lambda p: (not rows.get(p, {}).get('irreplaceable'), 'vllm_test' in p, p))
    if args.dry_run:
        return run_parts(args, paths, rows, wanted, None, started, sleep)
    held = lock()
    if held is None:
        det = lock_held_report()
        print(json.dumps({'refused': 'another onedrive_archive run holds the lock (%s); this run did nothing'
                          % lock_file().name, **det}))
        return 0
    try:
        if not ram_ok():
            print(json.dumps({'refused': 'free RAM stayed under the floor; nothing was started'}))
            return 3
        try:
            exe = rclone_exe()
        except Refused as exc:
            trace('error', reason=str(exc)[:200])
            alert('error', 'OneDrive backup failed: %s.' % exc)
            print(json.dumps({'refused': str(exc)}))
            return 2
        reset_scan_cache()
        known = load_known_values(paths['main'], exe)
        trace('known_values', values=known['values'], sources=known['sources'],
              note='counts only' if any(known['sources'].values()) else
              'no key source could be read; the scan goes on with its patterns only')
        trace('plan', parts=len(wanted), all=args.all, force=args.force)
        return run_parts(args, paths, rows, wanted, exe, started, sleep)
    finally:
        held.close()


def run_parts(args, paths, rows, wanted, exe, started, sleep):
    """The loop over parts: a dry run counts; a real run waits for disk room before each part, archives it,
    and traces (and on failure alerts) each result."""
    status, totals, failed = 0, {'parts': 0, 'files': 0, 'bytes': 0}, []
    for part in wanted:
        row = rows.get(part)
        if row is None or row['excluded']:
            print(json.dumps({'part': part, 'refused': 'not a part, or excluded as regenerable'}))
            if exe is not None:
                on_refused(part, Refused('not a part, or excluded as regenerable'), failed)
            status = 2
            continue
        try:
            if args.dry_run:
                out = dry_run_part(paths, part)
                totals['parts'] += 1
                totals['files'] += out['files']
                totals['bytes'] += out['bytes']
                print(json.dumps(out), flush=True)
                continue
            room = wait_for_room(part, args.max_wait_min * 60, sleep=sleep)
            if room is None:
                print(json.dumps({'part': part, 'refused': 'paused: free disk under the upload pause floor'}))
                return ap.PAUSED_EXIT
            if not room:
                print(json.dumps({'part': part, 'refused': 'held: not enough free disk; nothing more started'}))
                return 4
            line = archive_part(paths, part, exe, force=args.force, sleep=sleep)
        except (Refused, ap.Refused) as exc:
            print(json.dumps({'part': part, 'refused': str(exc)}))
            status = 2
            if exe is not None and on_refused(part, exc, failed):
                rest = wanted[wanted.index(part) + 1:]
                trace('stopped', reason='the remote folder cannot be read; the other parts were not tried',
                      not_tried=len(rest))
                break
            continue
        except Exception as exc:  # noqa: BLE001 - one part's failure is written down; the next part goes on
            if exe is None:
                raise
            trace('error', part=part, reason=describe(exc, cov.drive_only(part)))
            alert('error', 'OneDrive backup error on part %s: %s.' % (part, type(exc).__name__))
            print(json.dumps({'part': part, 'error': type(exc).__name__}))
            failed.append(part)
            status = 1
            continue
        alert_left_out(part, line.get('key_scan'))
        if line.get('skipped'):
            trace('skipped_unchanged' if line['skipped'].startswith('unchanged') else 'skipped_empty', part=part,
                  reason=line['skipped'], key_scan=line.get('key_scan'))
            print(json.dumps(line), flush=True)
            continue
        print(json.dumps({k: line.get(k) for k in ('part', 'file', 'bytes', 'files', 'verified', 'error', 'key_scan')}),
              flush=True)
        if line.get('verified'):
            trace('written', part=part, file=line['file'], bytes=line.get('bytes'), sha256=line.get('sha256'),
                  quickxor=line.get('quickxor'), verified=True, archive_time=line.get('time'),
                  key_scan=line.get('key_scan'), how=VERIFIED_HOW)
        else:
            status = 1
            failed.append(part)
            trace('error', part=part, file=line.get('file'), verified=False, reason=line.get('error') or
                  'OneDrive size or QuickXorHash not equal to the local stream', key_scan=line.get('key_scan'))
            alert('error', 'OneDrive backup error on part %s: %s; logged verified false, the next run tries again.'
                  % (part, (line.get('error') or 'not verified').split(':')[0]))
    if args.dry_run:
        print(json.dumps({'dry_run_total': dict(totals, seconds=round(time.monotonic() - started, 2))}))
    elif failed:
        trace('done_with_errors', failed=failed)
    else:
        trace('done')
    return status


if __name__ == '__main__':
    raise SystemExit(main())
