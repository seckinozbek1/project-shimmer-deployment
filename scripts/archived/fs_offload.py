"""G-20261209-1447 (offload plan docs/loop/private/supervisor_reads/OFFLOAD_PLAN_20261209.md, "Blockers" 2):
copy the persistent file system `shimmer-filesystem` DIRECTLY from a rented instance to the operator's
OneDrive (rclone remote `od`), one declared item per launch, verified by hash. Nothing passes through the
laptop and nothing on the file system is changed or deleted.

A sibling of tools/loop/fs_listing.py and built from its pieces, none of them changed: the guard's decision
under the ledger lock, the tool's own cap (at most the per-step pre-approval read at call time), the
launch_intent line with its deadline before the launch request, launch and termination lines, the cheapest
x86_64 single-GPU type with capacity in us-east-1, the file system attached, a temporary ssh key registered
and removed, termination confirmed in a finally block. The differences:
  * purpose `fs-offload`, deadline up to MAX_DEADLINE_MINUTES (the reaper enforces the ledger deadline);
  * the remote job (`JOB_TEMPLATE`, pinned with the item table by `TEMPLATES_SHA256`) runs detached
    (nohup setsid) and writes a status log that the laptop polls with short ssh calls;
  * the file system is only read: every write goes to the instance's own disk (/home/ubuntu/offload) or to
    /dev/shm; the job refuses to start if any write path lies under the mount;
  * the rclone credential: the laptop reads only the [od] section of its rclone.conf at the moment of use
    and sends it on ssh stdin (never an argument) to /dev/shm/rclone.conf, mode 600; it is shredded in the
    finally block before termination; every fetched byte is scanned by `credential_locations` and for the
    exact token values before anything is saved;
  * rclone on the instance is the official static build, its zip checked against the pinned SHA-256 from
    rclone's published SHA256SUMS; only `copy`/`copyto --immutable`, never `sync`, `move`, `delete` or
    `purge`; logs at INFO, never -vv, --dump or `config show`.
Per item: SHA-256 manifest of every file (per-member list, link list and kind counts for a packed folder),
QuickXorHash on both sides compared (no download), `rclone check --one-way` for folders, sizes on both
sides, and for the irreplaceable items a SHA-256 of the uploaded copy computed by downloading it
(`--download`). Manifests and logs come back to docs/loop/private/offload/<instance name>/ and are also
uploaded next to the data.

    py -3.12 -X utf8 tools/loop/fs_offload.py --item rehearsal                          # dry run: the job script
    py -3.12 -X utf8 tools/loop/fs_offload.py --item rehearsal --forecast-minutes 60 --deadline-minutes 120 --execute

Proofs: tools/loop/fs_offload_checks.py (fixtures, a fake provider and a fake ssh).
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import io
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import tarfile
import tempfile
import time

ROOT = Path(__file__).resolve().parents[2]
for _p in (str(ROOT / 'tools'), str(Path(__file__).resolve().parent)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import fs_listing as base  # noqa: E402  (the shared pieces; not changed)
from fs_listing import guard  # noqa: E402
from cloud_run_common import credential_locations  # noqa: E402

PURPOSE = 'fs-offload'
FILESYSTEM_NAME = base.FILESYSTEM_NAME
MOUNT = base.MOUNT
REGION = base.REGION
IMAGE_FAMILY = base.IMAGE_FAMILY
WORK = '/home/ubuntu/offload'
CONF_REMOTE = '/dev/shm/rclone.conf'
DEST = 'od:Shimmer-backup/lambda-shimmer-filesystem-20261209'
GDEST = 'od:Shimmer-backup/google-drive-20261209'   # G-20261209-1626: the operator's Google Drive (remote gd, read-only scope)
RCLONE_VERSION = 'v1.76.0'
RCLONE_ZIP_SHA256 = 'b00f00b3266c3764413afe599d3ec316f6f43b3e0ea8a0bc1d186d2133e46df7'   # SHA256SUMS of v1.76.0, linux-amd64
DEFAULT_CAP_USD = 20.0
DEFAULT_FORECAST_MINUTES = 60.0
DEFAULT_DEADLINE_MINUTES = 120.0
MAX_DEADLINE_MINUTES = 360.0          # plan: about 180 minutes or several runs; 360 leaves room for 77 GB at 10 MB/s (D-1386)
MAX_UNHELD_DEADLINE_MINUTES = 60.0     # a longer run needs the laptop's wake lock held
STOP_RESERVE_MINUTES = 30.0            # polling ends this long before the deadline, to fetch, shred and terminate
DEADMAN_MARGIN_SECONDS = 120           # the instance's own dead-man fires this long before the deadline
STATUS_EVERY_POLLS = 5                 # the provider's view of the instance is read every this many polls
POLL_SECONDS = 60
POLL_SSH_SECONDS = 40
FETCH_SECONDS = 600
MAX_FETCH_BYTES = 256 * 1024 * 1024
ACTIVATION_SECONDS = 600
SSH_ATTEMPTS = 30
REL = re.compile(r'[A-Za-z0-9_][A-Za-z0-9_.-]*(/[A-Za-z0-9_][A-Za-z0-9_.-]*)*')
KINDS = ('file', 'tree', 'subtrees', 'files_dir', 'gdrive')
NEEDS_GD = ('google_drive',)    # items whose job also needs the [gd] section of rclone.conf
POLL_COMMAND = ("tail -n 3 /home/ubuntu/offload/status.log 2>/dev/null; "
                "pgrep -f '[b]ash job.sh' >/dev/null || printf 'x\\tEXIT job_gone\\n'")
START_COMMAND = 'cd /home/ubuntu/offload || exit 1; nohup setsid bash job.sh > job.out 2>&1 < /dev/null & echo started'
# Counts, never values: how many times the instance's CURRENT token values (refreshed ones included) or a token
# field name appear in the files about to be fetched. Prints "<values known> <hits>".
TOKEN_SCAN_PY = r'''
import json, os, re
t = open("/dev/shm/rclone.conf").read()
v = [str(x) for m in re.findall(r"^token *= *(.*)$", t, re.M) for k, x in json.loads(m).items()
     if k.endswith("token") and x] + re.findall(r"^client_secret *= *(\S+)", t, re.M)
n = 0
walk = [(".", [], ["status.log", "job.out"])] + list(os.walk("manifests")) + list(os.walk("logs"))
for r, d, f in walk:
    for x in f:
        p = os.path.join(r, x)
        if os.path.isfile(p):
            b = open(p, "rb").read().decode("utf-8", "replace")
            n += sum(b.count(s) for s in v) + len(re.findall(r"(refresh|access)_token[\"']?\s*[:=]", b))
print(len(v), n)
'''
TOKEN_SCAN_COMMAND = 'cd /home/ubuntu/offload && python3 -'
STOP_JOB_COMMAND = 'pkill -f "[b]ash job.sh"; pkill -f "[r]clone --config"; sleep 2; true'
SHRED_COMMAND = ('pkill -f "[b]ash job.sh"; pkill -f "[r]clone --config"; sleep 2; shred -u /dev/shm/rclone.conf* 2>/dev/null; '
                 '! ls /dev/shm/rclone.conf* >/dev/null 2>&1')
FETCH_PREFIXES = ('status.log', 'job.out', 'manifests/', 'logs/')

# The declared items, in the plan's order. kind: file = one file copied as it is; tree = the folder packed
# into one tar on the instance disk; subtrees = one tar per direct child folder; files_dir = the folder's
# files copied as they are (no links or other kinds allowed). download = 1 adds the download SHA-256 check.
ITEMS = {
    'rehearsal': (('tree', 'gate_runs', 1), ('tree', 'causal_leakage', 1)),
    'work': (('tree', 'work', 1),),
    'assets_b9882e77': (('file', 'assets-b9882e779104663bddfedd00f11de753534b444543642845f43c11480cd560e2.tar', 1),),
    'image_env': (('subtrees', 'image/env', 0),),
    'projects': (('files_dir', 'projects', 0),),
    'duplicates': (('file', 'assets-750cf50d579b5d84b949012a13b253fa011e23a6323301c8d02bde21bfdce85c.tar', 0),
                   ('subtrees', 'image/model', 0), ('subtrees', 'image/wheels', 0), ('tree', 'light', 0)),
    # the operator's whole Google Drive (My Drive) copied as it is; Google documents exported; checked by download
    'google_drive': (('gdrive', 'gd', 1),),
}
ORDER = ('rehearsal', 'work', 'assets_b9882e77', 'google_drive', 'image_env', 'projects', 'duplicates')
# Top-level names the items cover, plus the empty image/docker; any other top-level name is reported unclaimed.
CLAIMED_TOP = ('gate_runs', 'causal_leakage', 'work', 'image', 'projects', 'light',
               'assets-b9882e779104663bddfedd00f11de753534b444543642845f43c11480cd560e2.tar',
               'assets-750cf50d579b5d84b949012a13b253fa011e23a6323301c8d02bde21bfdce85c.tar')

JOB_TEMPLATE = r'''#!/bin/bash
set -uo pipefail
umask 077
M=__MOUNT__
W=__WORK__
S="$W/stage"; G="$W/manifests"; L="$W/logs"; B="$W/bin"
C=__CONF__
DEST=__DEST__
GDEST=__GDEST__
RUN=__RUN__
mkdir -p "$S" "$G" "$L" "$B"
# dead-man: whatever the laptop does, at the deadline rclone is stopped and the credential shredded
# (its own process, so its command line never reads as "bash job.sh" to the poll or the shred)
setsid bash -c 'sleep __DEADMAN__; pkill -f "[r]clone --config"; sleep 2; shred -u /dev/shm/rclone.conf*' </dev/null >/dev/null 2>&1 &
st(){ printf '%s\t%s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$*" >> "$W/status.log"; }
die(){ st "FAILED $*"; exit 1; }
trap 'st "EXIT $?"' EXIT
case "$W:$S:$G:$L:$B:$C" in *shimmer-filesystem*) die guard_write_paths;; esac
test -d "$M" || die mount_absent
test -s "$C" || die conf_absent
st START
cd "$W" || die cd_work
curl -fsSL --retry 5 -o rclone.zip "https://downloads.rclone.org/__RV__/rclone-__RV__-linux-amd64.zip" || die rclone_fetch
echo "__RSHA__  rclone.zip" | sha256sum -c --status - || die rclone_hash
rm -rf "$W/rz"; python3 -m zipfile -e rclone.zip "$W/rz" || die rclone_unzip
install -m 755 "$W/rz/rclone-__RV__-linux-amd64/rclone" "$B/rclone" || die rclone_install
R(){ "$B/rclone" --config "$C" --log-level INFO --retries 10 --low-level-retries 20 --onedrive-chunk-size 160Mi "$@"; }
R version > "$L/rclone_version.txt" 2>&1 || die rclone_version
R about od: > "$L/about.txt" 2>&1 || die od_about
(cd "$M" && ls -1A) > "$G/toplevel.txt" || die toplevel
(cd "$M/image" && ls -1A) > "$G/image_children.txt" || die image_children
st READY
first(){ cut -d' ' -f1 "$1" | head -n 1; }
qxh_pair(){ # local path, remote path, name
  R hashsum quickxor -- "$1" > "$G/QXH_src_$3.txt" 2>>"$L/$3.log" || die "qxh_src $3"
  R hashsum quickxor -- "$2" > "$G/QXH_dst_$3.txt" 2>>"$L/$3.log" || die "qxh_dst $3"
  [ -n "$(first "$G/QXH_src_$3.txt")" ] && [ "$(first "$G/QXH_src_$3.txt")" = "$(first "$G/QXH_dst_$3.txt")" ] || die "qxh_mismatch $3"
}
size_pair(){ # local bytes, remote path, name
  R size --json -- "$2" > "$G/RSIZE_$3.json" 2>>"$L/$3.log" || die "rsize $3"
  grep -q "\"bytes\":$1[,}]" "$G/RSIZE_$3.json" || die "size_mismatch $3"
}
sha_dl(){ # remote path, expected sha256, name
  R hashsum sha256 --download -- "$1" > "$G/SHA_dst_$3.txt" 2>>"$L/$3.log" || die "sha_dl $3"
  [ "$(first "$G/SHA_dst_$3.txt")" = "$2" ] || die "sha_dl_mismatch $3"
}
one_file(){ # path relative to the mount, download flag
  local rel=$1 dl=$2 n; n=$(printf '%s' "$1" | tr '/' '_')
  st "BEGIN file $rel"
  test -f "$M/$rel" && ! test -L "$M/$rel" || die "not_regular $rel"
  (cd "$M" && sha256sum -- "$rel") > "$G/MANIFEST_$n.sha256" || die "sha $rel"
  local bytes; bytes=$(stat -c '%s' -- "$M/$rel"); echo "$bytes" > "$G/SIZE_$n.txt"
  R copyto --immutable --checksum --stats 60s --stats-one-line -- "$M/$rel" "$DEST/$rel" >>"$L/$n.log" 2>&1 || die "copy $rel"
  qxh_pair "$M/$rel" "$DEST/$rel" "$n"
  size_pair "$bytes" "$DEST/$rel" "$n"
  if [ "$dl" = 1 ]; then sha_dl "$DEST/$rel" "$(first "$G/MANIFEST_$n.sha256")" "$n"; fi
  st "OK file $rel $bytes"
}
one_tree(){ # folder relative to the mount, download flag
  local rel=$1 dl=$2 n t; n=$(printf '%s' "$1" | tr '/' '_'); t="$S/$n.tar"
  st "BEGIN tree $rel"
  test -d "$M/$rel" && ! test -L "$M/$rel" || die "not_dir $rel"
  local need free; need=$(du -sb -- "$M/$rel" | cut -f1); free=$(df -B1 --output=avail "$S" | tail -n 1 | tr -d ' ')
  [ "$free" -gt $((need + need / 10 + 1073741824)) ] || die "stage_space $rel"
  (cd "$M" && find "$rel" -type f -print0 | sort -z | xargs -0 -r sha256sum --) > "$G/MEMBERS_$n.sha256" || die "members $rel"
  (cd "$M" && find "$rel" -type l -printf '%p\t%l\n' | sort) > "$G/LINKS_$n.txt" || die "links $rel"
  (cd "$M" && find "$rel" -printf '%y\n' | sort | uniq -c) > "$G/KINDS_$n.txt" || die "kinds $rel"
  if [ ! -s "$t" ]; then
    tar --sort=name --format=gnu --numeric-owner -C "$M" -cf "$t.part" -- "$rel" 2>>"$L/$n.log" || die "tar $rel"
    mv -- "$t.part" "$t" || die "tar_mv $rel"
  fi
  tar --compare -C "$M" -f "$t" >"$L/$n.compare" 2>&1 || die "tar_compare $rel"
  (cd "$S" && sha256sum -- "$n.tar") > "$G/MANIFEST_$n.tar.sha256" || die "sha_tar $rel"
  local bytes; bytes=$(stat -c '%s' -- "$t"); echo "$bytes" > "$G/SIZE_$n.tar.txt"
  R copyto --immutable --checksum --stats 60s --stats-one-line -- "$t" "$DEST/$rel.tar" >>"$L/$n.log" 2>&1 || die "copy $rel"
  qxh_pair "$t" "$DEST/$rel.tar" "$n"
  size_pair "$bytes" "$DEST/$rel.tar" "$n"
  if [ "$dl" = 1 ]; then sha_dl "$DEST/$rel.tar" "$(first "$G/MANIFEST_$n.tar.sha256")" "$n"; fi
  st "OK tree $rel $bytes"
}
sub_trees(){ # folder whose direct child folders are packed one by one
  local rel=$1 dl=$2 c k=0
  test -d "$M/$rel" && ! test -L "$M/$rel" || die "not_dir $rel"
  (cd "$M/$rel" && find . -mindepth 1 -maxdepth 1 ! -type d -printf '%y\t%p\n') > "$G/NONDIR_$(printf '%s' "$rel" | tr '/' '_').txt"
  [ ! -s "$G/NONDIR_$(printf '%s' "$rel" | tr '/' '_').txt" ] || die "non_dir_child $rel"
  for c in $(cd "$M/$rel" && find . -mindepth 1 -maxdepth 1 -type d -printf '%f\n' | sort); do
    printf '%s' "$c" | grep -Eqx '[A-Za-z0-9_][A-Za-z0-9_.-]*' || die "child_name $rel"
    one_tree "$rel/$c" "$dl"; k=$((k + 1))
  done
  [ "$k" -gt 0 ] || die "no_children $rel"
  st "OK subtrees $rel $k"
}
files_dir(){ # folder of plain files copied as they are
  local rel=$1 dl=$2 n; n=$(printf '%s' "$1" | tr '/' '_')
  st "BEGIN files_dir $rel"
  test -d "$M/$rel" && ! test -L "$M/$rel" || die "not_dir $rel"
  (cd "$M" && find "$rel" -mindepth 1 ! -type f -printf '%y\t%p\n') > "$G/NONFILE_$n.txt"
  [ ! -s "$G/NONFILE_$n.txt" ] || die "non_file_member $rel"
  (cd "$M" && find "$rel" -type f -print0 | sort -z | xargs -0 -r sha256sum --) > "$G/MANIFEST_$n.sha256" || die "sha $rel"
  local bytes count; bytes=$(find "$M/$rel" -type f -printf '%s\n' | awk '{s+=$1} END {printf "%d", s}')
  count=$(find "$M/$rel" -type f | wc -l); printf '%s %s\n' "$count" "$bytes" > "$G/SIZE_$n.txt"
  R copy --immutable --checksum --transfers 4 --checkers 8 --stats 60s --stats-one-line -- "$M/$rel" "$DEST/$rel" >>"$L/$n.log" 2>&1 || die "copy $rel"
  R check --one-way -- "$M/$rel" "$DEST/$rel" >"$L/$n.check" 2>&1 || die "check $rel"
  ! grep -qi "could not be checked" "$L/$n.check" || die "check_no_hash $rel"
  R hashsum quickxor -- "$M/$rel" 2>>"$L/$n.log" | sort -k2 > "$G/QXH_src_$n.txt" || die "qxh_src $rel"
  R hashsum quickxor -- "$DEST/$rel" 2>>"$L/$n.log" | sort -k2 > "$G/QXH_dst_$n.txt" || die "qxh_dst $rel"
  [ "$(wc -l < "$G/QXH_src_$n.txt")" -eq "$count" ] || die "qxh_count $rel"
  ! grep -Evq '^[0-9a-f]{40}  ' "$G/QXH_dst_$n.txt" || die "qxh_empty $rel"
  cmp -s "$G/QXH_src_$n.txt" "$G/QXH_dst_$n.txt" || die "qxh_mismatch $rel"
  R size --json -- "$DEST/$rel" > "$G/RSIZE_$n.json" 2>>"$L/$n.log" || die "rsize $rel"
  grep -q "\"count\":$count,\"bytes\":$bytes[,}]" "$G/RSIZE_$n.json" || die "size_mismatch $rel"
  if [ "$dl" = 1 ]; then R check --one-way --download -- "$M/$rel" "$DEST/$rel" >"$L/$n.dlcheck" 2>&1 || die "dlcheck $rel"; fi
  st "OK files_dir $rel $count $bytes"
}
gdrive_copy(){ # the whole of remote gd (My Drive, read-only scope) copied to $GDEST. Lists carry path, size and
  # time only (no Drive ids). Every source path must be present on OneDrive; every non-document file is checked
  # by download; a duplicate name in the source fails the item after the copy (one of the two is not copied).
  # Shortcuts are skipped and "shared with me" is not part of My Drive.
  local dl=$2 n=google_drive
  local X="--drive-export-formats docx,xlsx,pptx,svg --drive-skip-shortcuts --drive-skip-dangling-shortcuts"
  st "BEGIN gdrive gd"
  R about gd: > "$L/gd_about.txt" 2>&1 || die gd_about
  R lsf -R --files-only --format pst --separator "|" $X -- gd: 2>>"$L/$n.log" | sort > "$G/GD_src_files.txt" || die gd_list
  R size --json --drive-skip-gdocs --drive-skip-shortcuts -- gd: > "$G/GD_src_size.json" 2>>"$L/$n.log" || die gd_size
  R copy --immutable --transfers 8 --checkers 16 $X --stats 60s --stats-one-line -- gd: "$GDEST" >>"$L/$n.log" 2>&1 || die "copy gd"
  R check --one-way --download --drive-skip-gdocs --drive-skip-shortcuts -- gd: "$GDEST" >"$L/$n.check" 2>&1 || die "check gd"
  R lsf -R --files-only --format pst --separator "|" -- "$GDEST" 2>>"$L/$n.log" | sort > "$G/GD_dst_files.txt" || die gd_dst_list
  R size --json -- "$GDEST" > "$G/GD_dst_size.json" 2>>"$L/$n.log" || die gd_dst_size
  cut -d'|' -f1 "$G/GD_src_files.txt" | sort > "$L/gd_src_paths.txt"
  cut -d'|' -f1 "$G/GD_dst_files.txt" | sort > "$L/gd_dst_paths.txt"
  comm -23 "$L/gd_src_paths.txt" "$L/gd_dst_paths.txt" > "$G/GD_missing_paths.txt"
  [ ! -s "$G/GD_missing_paths.txt" ] || die "missing_on_onedrive $(wc -l < "$G/GD_missing_paths.txt")"
  local dups; dups=$(grep -cE "Duplicate (object|directory) found" "$L/$n.log" || true)
  [ "$dups" = 0 ] || die "duplicates_in_source $dups"
  st "OK gdrive gd $(wc -l < "$L/gd_src_paths.txt")"
}
while IFS=$'\t' read -r -u 3 kind rel dl; do
  [ -n "$kind" ] || continue
  case "$kind" in
    file) one_file "$rel" "$dl";;
    tree) one_tree "$rel" "$dl";;
    subtrees) sub_trees "$rel" "$dl";;
    files_dir) files_dir "$rel" "$dl";;
    gdrive) gdrive_copy "$rel" "$dl";;
    *) die "kind $kind";;
  esac
done 3<<'ITEMS_END'
__ITEMS__
ITEMS_END
R copy --immutable -- "$G" "$DEST/_manifests/$RUN" >>"$L/manifests_upload.log" 2>&1 || die manifests_upload
st "DONE ok"
'''

TEMPLATES_SHA256 = '7f9eab81461303077acc30d64f2167af0c9a30405a27718f388d60969bb79711'


class OffloadRefusal(RuntimeError):
    """A one-line refusal before or around the launch."""


def refuse(condition, message):
    if not condition:
        raise OffloadRefusal(message)


utc = base.utc


def templates_digest(template=None, items=None):
    value = [JOB_TEMPLATE if template is None else template,
             {k: [list(x) for x in v] for k, v in (ITEMS if items is None else items).items()},
             [MOUNT, WORK, CONF_REMOTE, DEST, GDEST, RCLONE_VERSION, RCLONE_ZIP_SHA256, list(CLAIMED_TOP), POLL_COMMAND, START_COMMAND, TOKEN_SCAN_PY, TOKEN_SCAN_COMMAND, SHRED_COMMAND, STOP_JOB_COMMAND]]
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode('utf-8')).hexdigest()


def pinned():
    """The job and the item table are the ones reviewed: their digest equals the pin written in this file."""
    return templates_digest() == TEMPLATES_SHA256


def validate_item(name):
    refuse(name in ITEMS, 'Unknown item %r; declared: %s' % (name, ', '.join(ORDER)))
    rows = ITEMS[name]
    for kind, rel, dl in rows:
        refuse(kind in KINDS and dl in (0, 1), 'Invalid item row')
        refuse(isinstance(rel, str) and REL.fullmatch(rel) is not None and '..' not in rel.split('/')
               and len(rel) <= 200, 'Invalid item path %r' % rel)
    return rows


def validate_run(run):
    refuse(isinstance(run, str) and re.fullmatch(r'[a-z0-9-]{1,80}', run) is not None, 'Invalid run name')
    return run


def job_script(item, run, deadman):
    """The one remote job: the pinned template with the constants, the run name and the item rows."""
    refuse(pinned(), 'The offload job differs from its pinned digest; it is never run altered')
    rows = validate_item(item)
    run = validate_run(run)
    refuse(type(deadman) in (int, float) and 60 <= deadman <= MAX_DEADLINE_MINUTES * 60, 'Invalid dead-man seconds')
    lines = '\n'.join('%s\t%s\t%d' % row for row in rows)
    script = JOB_TEMPLATE
    for key, value in (('__MOUNT__', MOUNT), ('__WORK__', WORK), ('__CONF__', CONF_REMOTE), ('__DEST__', DEST), ('__GDEST__', GDEST),
                       ('__RUN__', run), ('__DEADMAN__', str(int(deadman))), ('__RV__', RCLONE_VERSION), ('__RSHA__', RCLONE_ZIP_SHA256),
                       ('__ITEMS__', lines)):
        script = script.replace(key, value)
    refuse(not re.search(r'__[A-Z]+__', script), 'A placeholder was left unfilled')
    return script


FORBIDDEN_RCLONE = re.compile(r'(\bR|rclone"?)\s+(sync|move|moveto|delete|deletefile|purge|rmdir|rmdirs|cleanup|dedupe|config)\b'
                              r'|-vv|--dump|config show')


def write_targets_outside_mount(script):
    """Every redirect, tar archive, install and mv target in the job is a $W/$S/$G/$L/$B path or /dev/null."""
    targets = re.findall(r'>>?\s*("[^"]*"|\S+)', script)
    targets += re.findall(r'-cf\s+("[^"]*"|\S+)', script)
    targets += re.findall(r'install -m 755 \S+ ("[^"]*"|\S+)', script)
    targets += re.findall(r'mv -- \S+ ("[^"]*"|\S+)', script)
    allowed = ('"$W/', '"$G/', '"$L/', '"$B/', '"$S/', '"$t', '/dev/null', '&1', 'rclone.zip')
    bad = [t for t in targets if not t.startswith(allowed)]
    return bad


def static_refusals(script):
    """Nothing in the job may delete or rewrite on the remote side or print credentials."""
    refuse(not FORBIDDEN_RCLONE.search(script), 'The job holds a forbidden rclone command or flag')
    refuse(not write_targets_outside_mount(script), 'The job writes outside its work paths')
    refuse(re.findall(r'\brm\b[^\n;]*', script) == ['rm -rf "$W/rz"'], 'The job holds an rm other than its own unzip folder')


def conf_path():
    """The laptop's rclone.conf: RCLONE_CONFIG, else %APPDATA%\\rclone\\rclone.conf."""
    named = os.environ.get('RCLONE_CONFIG')
    if named:
        return Path(named)
    return Path(os.environ.get('APPDATA', '')) / 'rclone' / 'rclone.conf'


def _section(text, name):
    section, inside = [], False
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith('[') and stripped.endswith(']'):
            inside = stripped == '[%s]' % name
            continue
        if inside and stripped:
            section.append(stripped)
    fields = dict(l.split('=', 1) for l in section if '=' in l)
    return section, {k.strip(): v.strip() for k, v in fields.items()}


def _token_values(fields, name):
    refuse(fields.get('token'), 'The rclone remote %s has no token: run rclone config for it' % name)
    try:
        token = json.loads(fields['token'])
        values = [str(token[k]) for k in ('access_token', 'refresh_token') if token.get(k)]
    except (ValueError, TypeError, AttributeError):
        refuse(False, 'The %s token is not readable JSON' % name)
    refuse(values, 'The %s token holds no access or refresh token' % name)
    if fields.get('client_secret'):
        values.append(fields['client_secret'])
    return values


def conf_sections(text, names=('od',)):
    """Only the named sections, checked: [od] type onedrive, OneDrive Personal; [gd] type drive with the
    read-only scope (so the job cannot change the operator's Google Drive); each with a token; an encrypted
    file refused. Returns (sections bytes, the token values to scan fetched output for)."""
    refuse('RCLONE_ENCRYPT' not in text, 'The rclone config is encrypted; the job cannot read it')
    body, secrets = '', []
    for name in names:
        refuse(name in ('od', 'gd'), 'Unknown remote %s' % name)
        section, fields = _section(text, name)
        if name == 'od':
            refuse(fields.get('type') == 'onedrive', 'The rclone remote od is absent or not of type onedrive')
            refuse(fields.get('drive_type', 'personal') == 'personal', 'The rclone remote od is not OneDrive Personal')
        else:
            refuse(fields.get('type') == 'drive', 'The rclone remote gd is absent or not of type drive')
            refuse(fields.get('scope') == 'drive.readonly', 'The rclone remote gd is not read-only (scope drive.readonly)')
        secrets += _token_values(fields, name)
        body += '[%s]\n' % name + '\n'.join(section) + '\n'
    return body.encode('utf-8'), secrets


def od_section(text):
    """The [od] section alone (conf_sections with od only)."""
    return conf_sections(text, ('od',))


def read_conf(path=None, names=('od',)):
    path = conf_path() if path is None else Path(path)
    refuse(path.is_file(), 'No rclone config at the expected place; the operator creates the od remote first')
    return conf_sections(path.read_text(encoding='utf-8', errors='strict'), names)

TOKEN_FIELD = re.compile(rb'(refresh|access)_token["\']?\s*[:=]')   # a field with a value, not a file name


def output_clean(data, secrets, label):
    """No credential pattern and no exact token value in fetched bytes; bytes that are not UTF-8 cannot be
    scanned by the pattern scan, so they are refused."""
    try:
        data.decode('utf-8')
    except UnicodeDecodeError:
        return False
    if credential_locations(data, label):
        return False
    if TOKEN_FIELD.search(data):
        return False
    return not any(s and s.encode('utf-8') in data for s in secrets)


def safe_extract(data, folder):
    """Extract only regular files and folders under the declared prefixes; anything else refuses."""
    names = []
    with tarfile.open(fileobj=io.BytesIO(data), mode='r:') as archive:
        members = archive.getmembers()
        for m in members:
            name = m.name
            refuse(not name.startswith('/') and '..' not in name.split('/') and '\\' not in name,
                   'Unsafe name in the fetched archive')
            refuse(name.startswith(FETCH_PREFIXES) or name in ('manifests', 'logs'),
                   'Unexpected name in the fetched archive')
            refuse(m.isfile() or m.isdir(), 'A link or device in the fetched archive')
        for m in members:
            target = Path(folder, m.name)
            if m.isdir():
                target.mkdir(parents=True, exist_ok=True)
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(archive.extractfile(m).read())
            names.append(m.name)
    return names


def last_status(text):
    """The job's state from the tail of its status log: 'DONE ok' when that line is there (the EXIT trap
    line follows it), else the first FAILED line, else the last line."""
    states = [l.split('\t', 1)[-1].strip() for l in text.splitlines() if l.strip()]
    if 'DONE ok' in states:
        return 'DONE ok'
    failed = [s for s in states if s.startswith('FAILED')]
    if failed:
        return failed[0]
    return states[-1] if states else ''


def finished(state):
    return state == 'DONE ok' or state.startswith('FAILED') or state.startswith('EXIT')


def ssh_run(argv, timeout, input=None):
    return subprocess.run(argv, capture_output=True, timeout=timeout, input=input, creationflags=base.no_window())


def out_root():
    return Path(guard.instance_reaper.main_private()) / 'offload'


def unclaimed_top(folder):
    path = Path(folder, 'manifests', 'toplevel.txt')
    if not path.is_file():
        return None
    names = [l.strip() for l in path.read_text(encoding='utf-8', errors='replace').splitlines() if l.strip()]
    return [n for n in names if n not in CLAIMED_TOP]


CLAIMED_IMAGE = ('env', 'model', 'wheels', 'docker')


def unclaimed_image(folder):
    path = Path(folder, 'manifests', 'image_children.txt')
    if not path.is_file():
        return None
    names = [l.strip() for l in path.read_text(encoding='utf-8', errors='replace').splitlines() if l.strip()]
    return [n for n in names if n not in CLAIMED_IMAGE]


def missing_ok_rows(item, status_path):
    """Each declared row needs its own OK line in the fetched status log ("OK <kind> <rel> ..."); a subtrees row
    needs its closing "OK subtrees <rel> <k>" line (written only after every child folder's OK tree line)."""
    text = Path(status_path).read_text(encoding='utf-8', errors='replace') if Path(status_path).is_file() else ''
    states = [l.split('\t', 1)[-1].strip() for l in text.splitlines() if l.strip()]
    missing = []
    for kind, rel, _ in ITEMS[item]:
        if not any(s.split(' ')[:3] == ['OK', kind, rel] for s in states):
            missing.append('%s %s' % (kind, rel))
    return missing


def already_closed(ledger, iid):
    """Whether the ledger already holds a termination line for this instance (the reaper ended it)."""
    try:
        lines = Path(ledger).read_text(encoding='utf-8').splitlines()
    except OSError:
        return False
    for line in lines:
        try:
            row = json.loads(line)
        except ValueError:
            continue
        if row.get('event') == 'termination' and row.get('instance_id') == iid:
            return True
    return False


def unclean_members(data, secrets):
    """Names (never contents) of the fetched members that fail the credential scan."""
    names = []
    try:
        with tarfile.open(fileobj=io.BytesIO(data), mode='r:') as archive:
            for m in archive.getmembers():
                if m.isfile():
                    body = archive.extractfile(m).read()
                    if not output_clean(body, secrets, m.name):
                        names.append(m.name)
    except tarfile.TarError:
        names.append('<unreadable archive>')
    return names


def check_plan(cap_usd, forecast_minutes, deadline_minutes, storage_forecast_usd):
    top = base.max_cap_usd()
    refuse(type(cap_usd) in (int, float) and math.isfinite(cap_usd) and 0 < cap_usd <= top + guard.LIMIT_TOLERANCE_USD,
           'The cap is above 0 and at most %.2f dollars (the per-step pre-approval)' % top)
    refuse(type(forecast_minutes) in (int, float) and math.isfinite(forecast_minutes) and 0 < forecast_minutes,
           'Forecast minutes must be positive')
    refuse(type(deadline_minutes) in (int, float) and forecast_minutes + STOP_RESERVE_MINUTES <= deadline_minutes
           <= MAX_DEADLINE_MINUTES, 'The deadline covers the forecast and the stop reserve and is at most %.0f minutes'
           % MAX_DEADLINE_MINUTES)
    refuse(type(storage_forecast_usd) in (int, float) and storage_forecast_usd >= 0, 'Invalid storage forecast')


def execute(item, *, cap_usd=DEFAULT_CAP_USD, forecast_minutes=DEFAULT_FORECAST_MINUTES,
            deadline_minutes=DEFAULT_DEADLINE_MINUTES, storage_forecast_usd=0.0, provider=None, ssh=None,
            keygen=None, clock=time, ledger=None, reaped=None, spend_store=None, out_dir=None, key_dir=None,
            keep_awake=base.awake, now_name=None, conf=None):
    """One offload launch for one declared item. Returns the run record. Refusals before the intent line raise;
    after it every failure is recorded and the credential shredded, the instance terminated, the ledger closed."""
    check_plan(cap_usd, forecast_minutes, deadline_minutes, storage_forecast_usd)
    validate_item(item)
    names = ('od', 'gd') if item in NEEDS_GD else ('od',)
    conf_bytes, secrets = read_conf(names=names) if conf is None else conf_sections(conf, names)
    name = guard.instance_name('fs-offload-' + (now_name or datetime.now(timezone.utc).strftime('%Y%m%dt%H%M%S')))
    run_name = name.replace('shimmer-loop-', '')
    static_refusals(job_script(item, run_name, deadline_minutes * 60 - DEADMAN_MARGIN_SECONDS))
    ledger = Path(guard.reaper_ledgers()[0] if ledger is None else ledger)
    guard.require_reaped(ledger, reaped)
    provider = base.real_provider() if provider is None else provider
    ssh = ssh_run if ssh is None else ssh
    keygen = base.generate_key if keygen is None else keygen
    guard.refuse_foreign_inventory(provider.request('instances')['data'])
    kind, rate = base.cheapest_type(provider.request('instance-types')['data'])
    forecast = guard.forecast_usd(forecast_minutes, rate)
    refuse(forecast <= cap_usd, 'Forecast %.2f dollars is over the offload cap %.2f dollars' % (forecast, cap_usd))
    filesystems = [f for f in provider.request('file-systems')['data']
                   if f.get('name') == FILESYSTEM_NAME and f.get('region') == REGION]
    refuse(len(filesystems) == 1, 'The provider does not list %s in %s' % (FILESYSTEM_NAME, REGION))
    images = [i for i in provider.request('images')['data']
              if i.get('region') == REGION and i.get('family') == IMAGE_FAMILY and i.get('architecture') == 'x86_64']
    refuse(images, 'No %s image in %s' % (IMAGE_FAMILY, REGION))
    image = sorted(images, key=lambda i: str(i.get('version')))[-1]
    folder = Path(out_root() if out_dir is None else out_dir) / name
    keys = Path(tempfile.mkdtemp(prefix='fs-offload-') if key_dir is None else key_dir)
    identity = keys / 'ssh_identity'
    refuse(not identity.exists() and not Path(str(identity) + '.pub').exists(), 'Temporary key path occupied')
    run = dict(instance_name=name, purpose=PURPOSE, item=item, rows=[list(r) for r in ITEMS[item]], type=kind,
               region=REGION, price_usd_per_hour=rate, forecast_usd=round(forecast, 4), offload_cap_usd=cap_usd,
               dest=DEST, phases=[])
    lock = guard.acquire_lock(ledger)
    registration = iid = None
    intent = launch_line = held = conf_sent = False
    start = deadline = None
    try:
        inventory = provider.request('instances')['data']
        decision = guard.check(ledgers=[ledger], forecast_minutes=forecast_minutes, hourly_rate=rate,
                               storage_forecast_usd=storage_forecast_usd, now_epoch=clock.time(),
                               reserve_minutes=STOP_RESERVE_MINUTES, provider_names=guard.loop_inventory(inventory),
                               instance_type=kind, reaped=reaped, spend_store=spend_store)
        cap = min(cap_usd, decision['cap_usd'])
        refuse(forecast <= cap, 'Forecast %.2f dollars is over the cap %.2f dollars' % (forecast, cap))
        run.update(cap_usd=round(cap, 4), budget=decision)
        folder.mkdir(parents=True, exist_ok=False)
        public = keygen(identity, name)
        registration = provider.request('ssh-keys', dict(name=name, public_key=public))['data'][0]
        start = clock.time()
        deadline = start + min(deadline_minutes * 60, cap / rate * 3600)
        refuse(deadline - start >= (forecast_minutes + STOP_RESERVE_MINUTES) * 60,
               'The cap shortens the deadline below the forecast and the stop reserve')
        run.update(effective_deadline_minutes=round((deadline - start) / 60, 1),
                   stop_polling_utc=utc(deadline - STOP_RESERVE_MINUTES * 60))
        common = dict(instance_name=name, type=kind, region=REGION, price_usd_per_hour=rate, purpose=PURPOSE,
                      forecast_usd=round(forecast, 4), cap_usd=round(cap, 4))
        base.record(ledger, 'launch_intent', time_utc=utc(start), launch_requested_utc=utc(start),
                    deadline_utc=utc(deadline), **common)
        intent = True
    finally:
        guard.release_lock(lock)
        if not intent and registration is not None:
            try:
                provider.request('ssh-keys/' + registration['id'], method='DELETE')
            except Exception:
                pass
            registration = None
    status = 'failed'
    base_cmd = None
    try:
        held = bool(keep_awake('hold'))
        refuse(held or deadline - start <= MAX_UNHELD_DEADLINE_MINUTES * 60,
               'The laptop wake lock is not held; a run over %.0f minutes is refused' % MAX_UNHELD_DEADLINE_MINUTES)
        launched = provider.request('instance-operations/launch', dict(
            region_name=REGION, instance_type_name=kind, ssh_key_names=[registration['name']], quantity=1,
            name=name, image={'id': image['id']}, file_system_names=[FILESYSTEM_NAME]))['data']
        iid = launched['instance_ids'][0]
        base.record(ledger, 'launch', time_utc=utc(clock.time()), launch_requested_utc=utc(start), instance_id=iid,
                    deadline_utc=utc(deadline), **common)
        launch_line = True
        while True:
            state = provider.instance(iid)
            if state.get('status') == 'active' and state.get('public_ip'):
                break
            refuse(clock.time() - start < ACTIVATION_SECONDS, 'Activation timeout')
            clock.sleep(5)
        refuse(float(state.get('hourly_rate', rate)) == rate, 'The activated price differs from the selected price')
        options = ['-i', str(identity), '-o', 'IdentitiesOnly=yes', '-o', 'BatchMode=yes',
                   '-o', 'StrictHostKeyChecking=accept-new', '-o', 'UserKnownHostsFile=' + str(keys / 'known_hosts'),
                   '-o', 'ConnectTimeout=10', '-o', 'ServerAliveInterval=15', '-o', 'ServerAliveCountMax=4']
        base_cmd = ['ssh', *options, 'ubuntu@' + state['public_ip']]
        for attempt in range(SSH_ATTEMPTS):
            try:
                ready = ssh(base_cmd + ['true'], 20).returncode == 0
            except subprocess.TimeoutExpired:
                ready = False
            run['phases'].append(dict(phase='ssh_ready', attempt=attempt, ready=ready))
            if ready:
                break
            clock.sleep(5)
        else:
            refuse(False, 'ssh not ready')
        script = job_script(item, run_name, max(60, int(deadline - clock.time() - DEADMAN_MARGIN_SECONDS)))
        static_refusals(script)
        run['job_sha256'] = hashlib.sha256(script.encode('utf-8')).hexdigest()
        put = ssh(base_cmd + ['mkdir -p %s && cat > %s/job.sh' % (WORK, WORK)], 60, input=script.encode('utf-8'))
        refuse(put.returncode == 0, 'The job script could not be placed')
        conf_sent = True       # from here the finally block shreds it, whether or not the write completed
        put = ssh(base_cmd + ['umask 077 && cat > %s && chmod 600 %s' % (CONF_REMOTE, CONF_REMOTE)], 60, input=conf_bytes)
        refuse(put.returncode == 0, 'The credential could not be placed')
        began = clock.time()
        try:
            started = ssh(base_cmd + [START_COMMAND], 60)
        except subprocess.TimeoutExpired:
            refuse(False, 'The start command did not return (the job may be running; it is stopped by the shred)')
        refuse(started.returncode == 0 and b'started' in (started.stdout or b''), 'The job did not start')
        run['phases'].append(dict(phase='job_started', at=utc(began)))
        state_line, misses, polls = '', 0, 0
        stop_at = deadline - STOP_RESERVE_MINUTES * 60
        while clock.time() < stop_at:
            clock.sleep(POLL_SECONDS)
            polls += 1
            if polls % STATUS_EVERY_POLLS == 0:
                try:
                    gone = provider.instance(iid).get('status') in ('terminated', 'terminating')
                except Exception:
                    gone = False
                if gone:
                    run['phases'].append(dict(phase='ended_outside', polls=polls))
                    refuse(False, 'The instance was ended outside the tool (reaper or salvage)')
            try:
                done = ssh(base_cmd + [POLL_COMMAND], POLL_SSH_SECONDS)
                text = (done.stdout or b'').decode('utf-8', 'replace') if done.returncode == 0 else ''
                misses = 0 if done.returncode == 0 else misses + 1
            except subprocess.TimeoutExpired:
                text, misses = '', misses + 1
            if text:
                state_line = last_status(text)
            if finished(state_line):
                break
        run['phases'].append(dict(phase='polled', polls=polls, last_state=state_line, ssh_misses_at_end=misses,
                                  seconds=round(clock.time() - began, 1)))
        # fetched whether or not the job finished, so a failure or a timeout still brings its logs back
        scan = ssh(base_cmd + [TOKEN_SCAN_COMMAND], 120, input=TOKEN_SCAN_PY.encode('utf-8'))
        counts = (scan.stdout or b'').decode('ascii', 'replace').split()
        run['phases'].append(dict(phase='token_scan', returncode=scan.returncode, counts=counts))
        refuse(scan.returncode == 0 and len(counts) == 2 and counts[0] != '0' and counts[1] == '0',
               'The instance-side token scan did not pass; output withheld')
        if not finished(state_line):     # stop the job first, so its logs are not appended to while read
            try:
                ssh(base_cmd + [STOP_JOB_COMMAND], 60)
            except subprocess.TimeoutExpired:
                pass
        try:
            fetched = ssh(base_cmd + ['cd %s && tar -cf - status.log job.out manifests logs' % WORK], FETCH_SECONDS)
        except subprocess.TimeoutExpired:
            refuse(False, 'The fetch ran past its time')
        data = fetched.stdout or b''
        run['phases'].append(dict(phase='fetch', returncode=fetched.returncode, bytes=len(data)))
        refuse(fetched.returncode == 0 and 0 < len(data) <= MAX_FETCH_BYTES, 'The fetch failed or was too large')
        if not output_clean(data, secrets, 'offload'):
            run['withheld_members'] = unclean_members(data, secrets)
            refuse(False, 'Possible credential in the fetched output; output withheld')
        run['saved'] = safe_extract(data, folder)
        run['unclaimed_top'] = unclaimed_top(folder)
        run['unclaimed_image'] = unclaimed_image(folder)
        refuse(finished(state_line), 'The job had not finished by the stop time; last state: %s' % (state_line or 'none'))
        refuse(state_line == 'DONE ok', 'The job ended: %s' % state_line)
        missing = missing_ok_rows(item, Path(folder, 'status.log'))
        run['missing_ok_rows'] = missing
        refuse(not missing, 'DONE ok without an OK line for: %s' % ', '.join(missing))
        status = 'done'
    except Exception as exc:
        run['failure'] = dict(error_type=type(exc).__name__,
                              message=str(exc) if isinstance(exc, (OffloadRefusal, guard.GuardRefusal)) else 'see phases')
    finally:
        if conf_sent and base_cmd is not None:
            try:
                shred = ssh(base_cmd + [SHRED_COMMAND], 60)
                run['credential_shredded'] = shred.returncode == 0
            except Exception as exc:
                run['credential_shredded'] = False
                run['shred_failure'] = type(exc).__name__
        recovered = True
        if iid is None:
            try:
                matches = [x for x in provider.request('instances')['data'] if x.get('name') == name]
                refuse(len(matches) <= 1, 'Ambiguous launch recovery')
                if matches:
                    iid = matches[0]['instance_id']
            except Exception as exc:
                recovered = False
                run['recovery_failure'] = type(exc).__name__
        end = base.terminate_confirmed(provider, iid, clock) if iid else clock.time()
        run['termination_confirmed'] = end is not None
        if recovered and end is not None:
            try:
                if iid and not launch_line:
                    base.record(ledger, 'launch', time_utc=utc(end), launch_requested_utc=utc(start), instance_id=iid,
                                deadline_utc=utc(deadline), **common)
                minutes = max(0, math.ceil((end - start) / 60)) if iid else 0
                closing = guard.acquire_lock(ledger)          # the check and the write under one ledger lock
                try:
                    if iid and already_closed(ledger, iid):
                        run['ledger_closed_elsewhere'] = True     # the reaper wrote this instance's termination
                        raise StopIteration
                    base.record(ledger, 'termination', time_utc=utc(end), launch_requested_utc=utc(start),
                                instance_id=iid, actual_minutes=minutes, actual_cost=round(rate * minutes / 60, 4),
                                **common)
                finally:
                    guard.release_lock(closing)
                run.update(actual_minutes=minutes, actual_cost=round(rate * minutes / 60, 4))
            except StopIteration:
                pass
            except Exception as exc:
                run['ledger_close_failure'] = type(exc).__name__
        if held:
            keep_awake('release')
        try:
            provider.request('ssh-keys/' + registration['id'], method='DELETE')
            run['ssh_key_removed'] = all(k.get('id') != registration['id'] for k in provider.request('ssh-keys')['data'])
        except Exception as exc:
            run['ssh_key_removed'] = False
            run['ssh_key_failure'] = type(exc).__name__
        for path in (identity, Path(str(identity) + '.pub'), keys / 'known_hosts'):
            Path(path).unlink(missing_ok=True)
        try:
            left = [x for x in provider.request('instances')['data']
                    if (iid and x.get('instance_id') == iid) or x.get('name') == name]
            run['own_instance_absent'] = not [x for x in left if x.get('status') != 'terminated']
        except Exception as exc:
            run['own_instance_absent'] = None
            run['inventory_failure'] = type(exc).__name__
        run.update(status=status, instance_id=iid, requested_utc=utc(start), deadline_utc=utc(deadline))
        base.save(folder, 'run.json', run)
    return dict(run, folder=str(folder))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n')[0], allow_abbrev=False)
    parser.add_argument('--item', required=True, choices=ORDER)
    parser.add_argument('--cap-usd', type=float, default=DEFAULT_CAP_USD)
    parser.add_argument('--forecast-minutes', type=float, default=DEFAULT_FORECAST_MINUTES)
    parser.add_argument('--deadline-minutes', type=float, default=DEFAULT_DEADLINE_MINUTES)
    parser.add_argument('--storage-forecast-usd', type=float, default=0.0)
    parser.add_argument('--execute', action='store_true', help='launch; without it only the job script is printed')
    args = parser.parse_args(argv)
    try:
        check_plan(args.cap_usd, args.forecast_minutes, args.deadline_minutes, args.storage_forecast_usd)
        script = job_script(args.item, 'fs-offload-dry-run', args.deadline_minutes * 60 - DEADMAN_MARGIN_SECONDS)
        static_refusals(script)
        if not args.execute:
            print('dry run, no provider call, no credential read; the job script would be:')
            print(script)
            return 0
        result = execute(args.item, cap_usd=args.cap_usd, forecast_minutes=args.forecast_minutes,
                         deadline_minutes=args.deadline_minutes, storage_forecast_usd=args.storage_forecast_usd)
    except (OffloadRefusal, guard.GuardRefusal, base.ListingRefusal) as exc:
        print('refused: ' + str(exc))
        return 2
    print('%s item %s on %s at %.2f USD/h: %s; credential shredded: %s; termination confirmed: %s; billed %s min, '
          '%s USD; folder %s' % (result['instance_name'], result['item'], result['type'], result['price_usd_per_hour'],
                                 result['status'], result.get('credential_shredded'), result['termination_confirmed'],
                                 result.get('actual_minutes'), result.get('actual_cost'), result['folder']))
    if result.get('failure'):
        print('failure: %s %s' % (result['failure']['error_type'], result['failure']['message']))
    print('effective deadline %s min, polling stopped by %s' % (result.get('effective_deadline_minutes'),
                                                            result.get('stop_polling_utc')))
    unclaimed = (result.get('unclaimed_top') or []) + ['image/' + n for n in (result.get('unclaimed_image') or [])]
    if unclaimed:
        print('UNCLAIMED names on the file system (no item covers them): %s' % ', '.join(unclaimed))
    if not result['termination_confirmed']:
        print('TERMINATION NOT CONFIRMED: the ledger stays open and the reaper ends the instance at its deadline')
        return 2
    if result['status'] == 'done' and unclaimed:
        return 3
    return 0 if result['status'] == 'done' else 1


if __name__ == '__main__':
    raise SystemExit(main())
