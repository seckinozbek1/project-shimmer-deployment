# Beta row 56: Drive backup write speed (28 November 2026)

Branch taken: 4 (the logs do not carry the phase times). Unpaid work; nothing applied, nothing uploaded, nothing deleted.

## Basis

- Read: tools/loop/drive_archive.py, docs/fix/OPEN_ITEMS.md item 188, docs/loop/private/backup_log.jsonl (428 drive_archive lines, 3.5 MB, newest 28 Nov 06:48).
- OPEN_ITEMS 188 (D-941): QUICK_READ_ALPHA, 711.8 MB, 5139 files, 4 min 49 s, about 2.5 MB/s. Causes listed, none measured: the key scan reads each small file in gather and again in the tar; the pause floor and its config are read per file; the write goes straight into the Drive app folder.

## What the log carries

Fields of a written line: part, source, file, bytes, sha256, md5, files, links_not_followed, manifest, manifest_local, manifest_sha256, verified, verified_how, links, left_out, time, tool. A paused line carries paused, disk, disk_free, floor, partial_left, time.

- `time` is `now`, taken once at the start of archive_part (before gather), and the archive file name carries the same stamp. No end time, no duration, no phase mark is written.
- A count of lines with any of elapsed, seconds, duration, gather_s, write_s, hash_s: 0 of 428.
- drive_paced_20261119b.log carries no MB/s or elapsed figures either (grep, 0 hits).

So gather, hash and write cannot be separated from the logs, and not even the total can be: the only later timestamp is the file modification time of the finished archive on Drive, which is not in the log and was not read here (no Drive call). Throughput per phase, median and range: not computable from existing records. Any figure from the 2.5 MB/s example is a single unsplit total.

Structure facts from the code that bound what a patch can measure:
- gather (scandir, link tests, exclusion rules, the key scan of files up to 5 MB) and the size sum run before the pause check; they are local disk only.
- SHA-256 and MD5 of the archive stream (HashWriter) and SHA-256 of each member (HashReader) run inline inside the tar write, so "hash" and "write" are interleaved in one pass; they can only be separated by summing the time spent in the update calls versus in the underlying `f.write`. Gzip (level 1) compression time sits in neither and falls out as the remainder.
- Manifest write, local manifest copy and the two os.stat verifications come after the archive.

## Proposed patch (shown, not applied; apply at the next freeze)

New log fields: `t_gather_s`, `t_write_total_s`, `t_hash_s` (sum of both hashers' update time), `t_io_s` (time inside the Drive file `write`), `t_compress_other_s` (total minus hash minus io, includes gzip and member reads), `t_finish_s` (manifests and verification), `mb_per_s_write` (bytes / t_write_total_s). Times from `time.perf_counter()`.

```diff
--- a/tools/loop/drive_archive.py
+++ b/tools/loop/drive_archive.py
@@
 import tarfile
+import time
 from pathlib import Path
@@
 class HashWriter:
     """A file object that hashes and counts every byte written through it."""
 
     def __init__(self, f):
         self.f, self.h, self.m, self.n = f, hashlib.sha256(), hashlib.md5(), 0
+        self.t_hash = self.t_io = 0.0
 
     def write(self, b):
+        t0 = time.perf_counter()
         self.h.update(b)
         self.m.update(b)
+        t1 = time.perf_counter()
         self.n += len(b)
-        return self.f.write(b)
+        r = self.f.write(b)
+        self.t_hash += t1 - t0
+        self.t_io += time.perf_counter() - t1
+        return r
@@
 class HashReader:
     def __init__(self, f):
-        self.f, self.h = f, hashlib.sha256()
+        self.f, self.h, self.t_hash = f, hashlib.sha256(), 0.0
 
     def read(self, n=-1):
         b = self.f.read(n)
+        t0 = time.perf_counter()
         self.h.update(b)
+        self.t_hash += time.perf_counter() - t0
         return b
@@
-def write_archive(target, files, guard=None):
+def write_archive(target, files, guard=None, timing=None):
     """... `timing`, when a dict, receives t_hash_s and t_io_s."""
     tmp = target.with_name(target.name + '.partial')
-    entries, by_arc = [], {}
+    entries, by_arc, t_member_hash = [], {}, 0.0
@@
                     with open(disk, 'rb') as f:
                         hr = HashReader(f)
                         tar.addfile(info, hr)
                         digest = hr.h.hexdigest()
+                        t_member_hash += hr.t_hash
                     by_arc[logical] = digest
@@
     os.replace(tmp, target)
+    if timing is not None:
+        timing.update(t_hash_s=round(hw.t_hash + t_member_hash, 3), t_io_s=round(hw.t_io, 3))
     return hw.n, hw.h.hexdigest(), entries, hw.m.hexdigest()
@@ def archive_part(...)
     now = now or dt.datetime.now().astimezone()
+    t_start = time.perf_counter()
@@
     files, links, left = gather(paths['main'], part, patterns, paths.get('extra'))
     size = sum(os.path.getsize(d) for _, d in files)
+    t_gather = time.perf_counter() - t_start
+    timing = {}
@@
-        written, digest, entries, md5 = write_archive(target, files, guard=guard)
+        t_w0 = time.perf_counter()
+        written, digest, entries, md5 = write_archive(target, files, guard=guard, timing=timing)
+        t_write = time.perf_counter() - t_w0
@@ else: (after md5 manifests and `ok = ...`)
+        t_finish = time.perf_counter() - t_w0 - t_write
         line.update(file=str(target), bytes=written, ...)
+        line.update(t_gather_s=round(t_gather, 3), t_write_total_s=round(t_write, 3),
+                    t_hash_s=timing['t_hash_s'], t_io_s=timing['t_io_s'],
+                    t_compress_other_s=round(max(t_write - timing['t_hash_s'] - timing['t_io_s'], 0.0), 3),
+                    t_finish_s=round(t_finish, 3),
+                    mb_per_s_write=round(written / 1e6 / t_write, 2) if t_write > 0 else None)
```

Notes: the key scan inside gather is counted in `t_gather_s` (it is the first read of small files); the second read happens in the tar and is in `t_compress_other_s`. A fixed-size local-folder run (no Drive) with `--drive` pointing at a local temp folder gives the same split without the virtual file system, so comparing `t_io_s` on Drive against local isolates the Drive app's share (the question item 188 asks). `perf_counter` per write call adds a small overhead (a few microseconds per 10 KB tar block); acceptable, but state it in the log field note.

## Check proof to add (next freeze, in the verify gate, executed on a fixture)

A fixture part of a few small files in a temp folder, archived with `--drive` set to another temp folder (no real Drive), through archive_part. Assert: the log line holds all seven fields; each is a non-negative number; `t_hash_s + t_io_s <= t_write_total_s + 0.05` (tolerance for rounding); `mb_per_s_write` equals bytes / 1e6 / t_write_total_s within 1 percent; a paused line (disk_free reader below the floor) carries none of the new fields and still exits as before; sha256, md5 and verified are unchanged against a run of the unpatched code on the same fixture (the patch must not change a byte of the archive). No real durable/, ontology/ or config/ written.

## Limits

- No measurement exists, so no median or range is given. After the patch, the first runs give the figures; compare at least 3 parts of different file counts (one with thousands of small files, one with a few large) because per-file overhead and stream speed separate only across such shapes.
- The patch touches tools/loop/drive_archive.py only; drive_paced.py (uncommitted change by Seckin) is not touched and not read for this. Whether drive_archive.py is a bound file is not checked here; if bound, applying it needs the re-seal rule.
