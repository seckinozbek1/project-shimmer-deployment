# OneDrive archive, second independent review (10 December 2026)

Under review: the uncommitted changes to `tools/loop/onedrive_archive.py` and `tools/loop/onedrive_archive_checks.py`.
I read both files in full, plus what they use from `drive_archive.py`, `backup_coverage.py`, `mechanism_common.py`, `drive_paced.py`,
`quickxor.py` and `backup_records.STRICT`.

What I ran:
- The checks.
- Four throwaway probe scripts under `<USER_HOME>\AppData\Local\Temp\claude\s\625522313144\scratchpad\review_od\`
  (probe1 to probe4). They use fixture files and fake rclone scripts only.

What I did not do:
- Call real rclone or make any network call.
- Edit any file other than this report.

## Checks result

`py -3.12 -X utf8 tools/loop/onedrive_archive_checks.py`: **PASS, 17 proofs, exit 0, 2 min 02 s**. Each proof was run as built,
then neutralised, then restored. No link case was skipped: the symbolic links and the junction were all created on this machine.

## Status of the earlier NO-GO items

| Earlier item | Status now |
|---|---|
| (1) Key scan gaps: files over 5 MB, UTF-16, nested archives | Closed as stated. Streaming works whatever the file size, memory stays bounded, UTF-16 LE and BE are found at both alignments, and nested zip, tar, gz, bz2 and xz are opened. New gaps are listed below (F1 to F4). |
| (2) Links never followed | Closed for symbolic links to files and folders and for junctions inside a part. probe4 also shows that drive-only root listings match the walk. Residual race only (F15). |
| (3) Manifest verdict, and changes between passes | Closed. A short, tampered or hash-less listing is never verified. A file that changes after its scan or between the two passes fails the part, kills the rcat and writes no manifest. Residual: F14 and F16. |
| Guard: run lock | Present and proven across processes. However, a held lock is silent (F6). |
| Guard: trace lines | Present. However, `done` is written when every part was refused (F5). |
| Guard: ALERT.md line on failure | Present for errors and unverified parts. Missing for refusals, for a held lock and for files left out (F5, F6, F8). |
| Guard: RAM and disk wait | Present and proven. |

## Findings

**F1. A broken `backup_records` import silently drops the five vendor key patterns.** Severity: **blocks --all**.
- Evidence: `drive_archive.strict_patterns()` wraps `import backup_records` in `except Exception: return []`. `backup_records`
  in turn imports `backup_private` and `safe_delete` and compiles regexes from `.claude/loop_private_patterns.txt`, so a failure
  in any of those also empties the list.
- probe1 set `sys.modules['backup_records'] = None`. The result was "strict patterns = 0; sk-ant key file -> KEPT (would upload)".
  Nothing is printed, traced or alerted.
- Fix: in `gather_part`, fail closed. Refuse the run with an ALERT.md line when `strict_patterns()` returns fewer than the expected
  five. Better still, import `backup_records.STRICT` directly, with no catch.

**F2. Common credential forms are not matched.** Severity: **blocks --all**.
- Evidence: probe1, with a key value that has no vendor prefix (for example a GPTZero or Lambda key). Each of these was KEPT:
  - JSON `"api_key": "<value>"` (a colon, not `=`)
  - YAML `api_key: <value>`
  - an unquoted `LAMBDA_API_KEY=<value>`
  - `Authorization: Bearer <value>`
  - the base64 of an `sk-ant-` key
  - a UTF-32 file
- The unquoted form is caught only when the file name contains `.env`, `token`, `secret` and so on.
- `EXTRA_PATTERNS[-1]` copies `ASSIGN`, which requires `=` and a quote.
- Fix:
  - Widen the assignment pattern to `(api[_-]?key|secret|token|password|passwd|credential)["']?\s*[:=]\s*["']?[A-Za-z0-9_\-./+]{16,}`.
  - Add `Bearer\s+[A-Za-z0-9_\-.=]{16,}`.
  - Optionally add `secret_[A-Za-z0-9_]{8,}\.[A-Za-z0-9]{16,}` for Lambda keys.
  - Keep no placeholder exemption.

**F3. Compressed data the scanner does not recognise is uploaded unscanned.** Severity: **blocks --all** for (a); **fix before daily** for (b) and (c).
- Evidence (probe1): each of these, holding an `sk-ant-` key, was KEPT:
  - a zip with bytes in front of it (a zipapp `.pyz` with a shebang line; a self-extracting `.exe`)
  - a zlib stream (a git loose object)
  - a PDF FlateDecode stream
- Real data: `find` lists git bundles (zlib-compressed packfiles) in at least 20 `external/s05/*` parts, for example
  `GEN_API*_RENTED`, `NEG_ATT*`, `GATE_*`, `PARSER_AUDIT` and `R2_ROLE_STARTS`. I found no `.git` folder within depth 5, and one PDF
  in `external/semtab/raw`.
- Fix:
  - (a) Detect a zip by its end-of-central-directory record (`zipfile.is_zipfile`), not only by the magic bytes at offset 0.
  - (b) Treat `# v2 git bundle` and `PACK` files as containers: inflate each pack object with `zlib.decompressobj` and scan it.
    Delta objects need their insert data scanned too.
  - (c) Treat any stream that starts with a zlib header (`78 01/5e/9c/da`), and PDF streams, as inflatable.

**F4. An `answer_key` member inside an archive in a drive-only part is uploaded.** Severity: **blocks --all for roles/ parts**.
- Evidence: probe4 put `bundle.tar.gz`, holding `B/answer_key.json`, in `roles/_xfer/lead_to_B`. The part was verified, and
  `answer_key.json` sits inside the uploaded archive. The declaration in `config/backup_extra_roots.json` says "never opened,
  never archived".
- The name checks apply to file system names only. The scanner opens the member and reads it, and the archive goes up whole.
- I did not look at the real role folders: the command guard refused it, correctly.
- Fix: for a drive-only part, pass the spec into `scan_reader` and leave the file out ("declared name inside archive") when any
  member name matches `cov.excluded_name` at any depth, or matches a role folder.

**F5. OneDrive unreachable (an expired token, no network) gives no ALERT line and a `done` trace.** Severity: **blocks --all and daily**.
- Evidence: probe2 used a fake rclone whose `lsjson` exits 1. The result was exit 2, trace `['plan', 'refused', 'done']`,
  and 0 ALERT lines.
- `run_parts` catches `Refused` without calling `alert()` and does not add the part to `failed`. Every part of a daily run would be
  refused quietly.
- Fix: in `run_parts`, add `alert('refused', ...)` and count a refusal in `failed`, so the run ends `done_with_errors`. Also stop
  the run after the first "remote folder cannot be read".

**F6. A stalled rcat blocks the run forever, and the lock then silences every later run.** Severity: **blocks --all and daily**.
- Evidence:
  - probe2 used a fake rcat that never reads stdin. After 45 s, `archive_part` was still blocked in `Upload.write`. There is no
    write deadline; `finish(timeout=6 h)` starts only once stdin is closed.
  - A later run finds the lock held and gives exit 0, trace `['skipped']`, and 0 ALERT lines (probe2 `case_lock_silent`).
  - `tools/loop/mechanism_watchdog.py` watches `drive_paced` but not `onedrive_archive`.
- Fix:
  - Add a progress watchdog thread in `Upload`: kill rclone when no byte has moved for 15 minutes, which raises into the existing
    error path.
  - Write the holder's start time into the lock file. When a run finds the lock held for more than 26 hours, write an ALERT line.
  - Add an `onedrive_backup` freshness row to `mechanism_watchdog.py`: a `written` or `skipped_unchanged` trace within 26 hours.

**F7. The private records loose part will fail most daily runs.** Severity: **fix before daily**.
- Evidence: at the time of writing, 15 of the 474 loose files in `docs/loop/private` (78 MB) had changed in the last 30 minutes.
  `poll_heartbeat.json`, `reaper_status.json` and `continue_hook_state.json` change every minute or two, and
  `command_guard_log.jsonl`, `mechanism_trace.jsonl`, `ALERT.md` and `FOR_SECKIN.md` change several times an hour.
- probe2 `case_hot_file`: one append during the passes gives exit 1, "a file changed ...", and an ALERT line.
- So `private/(files)`, and any `external/s05` run being written, gives an error and an alert every day, and is never backed up.
- Fix: retry a failed part once at the end of the run. For parts under a size cap (for example 512 MiB), stage a scratch copy of
  the files in a temporary folder, then scan and archive from that copy. This is a source copy, not an archive copy. Alternatively,
  declare the per-minute state files as not_parts.

**F8. Files the scan leaves out give a verified part with no alert.** Severity: **fix before daily**.
- These are 7z and zstd files, files locked by another process, damaged archives, and archives nested too deep or past the bound.
- Evidence: probe2 `case_left_out_not_alerted`, with a `.zst` and a `.7z`, gave exit 0, verified true,
  `left_out {'archive format not inspectable': 2}`, and 0 ALERT lines.
- `backup_coverage` does not read `onedrive_archive` lines (the docstring says so), so nothing reports the loss.
- The fuzz in probe3 (1,500 damaged archives) showed that no exception escapes `scan_file`: all were "archive unreadable" or kept.
  That is good for robustness, but each one is a quiet loss.
- Fix:
  - Write one ALERT line per run listing left-out counts by reason, excluding "key pattern", "credential name" and "declared",
    when any are present.
  - Make `backup_coverage` count `onedrive_archive` lines (DRIVE_TOOLS and archive_ok), so a gap shows up as a gap.

**F9. An unchanged part is skipped only after every byte of it has been key-scanned.** Severity: **fix before daily** (speed).
- Evidence:
  - `archive_part` calls `gather_part(scan=True)` before `unchanged_since`. probe2: the unchanged part was skipped after 4 of 4
    files were scanned.
  - Measured on this laptop (probe3): the scan runs at 19 MiB/s on random binary, 43 MiB/s on text, and 10 MiB/s on binary that
    looks like UTF-16. The size pass runs at 20 MiB/s on data that does not compress.
  - So a daily run with nothing changed still reads about 219 GB, roughly 3 hours or more of one CPU core.
- Fix:
  - Compare stat facts first (`dry_count`'s walk plus the manifest), and scan only parts that changed.
  - Record the left-out paths with their size and mtime in the manifest, so the comparison includes them.

**F10. Expected duration of the first `--all`.** Severity: **minor** (planning).
- Each byte is read three times: scan, size pass, upload pass.
- For 219 GB of mostly binary data that is about 3 h of scan, plus 3 h of size pass, plus an upload pass of at least 3 h (more if
  the uplink is under 20 MiB/s). Plan for 10 to 15 hours or more, with the laptop awake.
- Parts are sorted with irreplaceable first, then by name, not smallest first as `drive_paced` does. One huge part early delays
  all the others.
- Fix: sort by size within each group. Optionally run the scan pass in a worker process to overlap with the upload.

**F11. Nothing limits growth on OneDrive.** Severity: **fix before daily**.
- Each changed part is uploaded again in full every day, and nothing deletes (only `--keep-report`). There is also no quota check.
- When OneDrive is full, every rcat fails. That is loud, but it repeats every day.
- Fix:
  - Add `about` to READ_VERBS and refuse the run (with an ALERT line) when free quota is under the planned bytes plus a margin.
  - Give the operator a pruning procedure, since this tool never deletes.

**F12. A late OneDrive hash makes the whole part upload again.** Severity: **fix before daily**.
- `remote_facts` tries 3 listings, 10 s apart. If the QuickXorHash is missing, the line is verified false, and the next run uploads
  the whole part again instead of re-checking the existing upload.
- Also, an rclone older than 1.62 reports no quickxor for OneDrive Personal, so every part would be unverified. The installed
  version was not checked, because no real rclone call is allowed here.
- Fix:
  - Add a confirm pass at the start of each run, as `drive_paced.confirm_pass` does: list the stored hashes of earlier unverified
    lines and add a `verified_later` line.
  - Check `rclone version` once at the start.

**F13. The manifest copy folder is not checked against the checkout.** Severity: **fix before daily**.
- `--manifests` (or the config's sibling name) can point inside the main checkout or the git backup repository, so the member names
  of a drive-only part could reach git.
- probe2 `case_manifest_inside_repo`: the copy was written inside the checkout.
- `drive_archive` has an equivalent refusal (`refuse_drive_inside_backup`, plus a check that the manifest copy is not inside Drive).
- Fix: refuse when `paths['manifests']` is inside `paths['main']` or `paths['repo']`.

**F14. The claim "killed before its end, so OneDrive keeps no file" has a narrow exception.** Severity: **minor**.
- If a changed member compresses longer, the stream can pass N bytes before `check_member` raises. rclone with `--size N` may then
  complete a session holding the first N bytes.
- The line is still logged verified false, and the name is never reused, so this never gives a false "verified". It can leave a
  corrupt orphan file.
- Fix: in `Upload.write`, stop and abort before writing any byte past `size`.

**F15. Residual link race.** Severity: **minor**.
- `da.gather` checks `is_link` and then later calls `os.scandir(d)`. A folder swapped for a junction in that window would be entered.
- Content found that way is still key-scanned, and a file swapped for a symbolic link fails the part through the SHA check.
- `da.gather` also passes over an unlistable folder (`except OSError: continue`) with no left-out entry.
- Fix: check `is_link(d)` again before each `scandir`, and record unlistable folders as left out ("folder unreadable").

**F16. A narrow gap in zip scanning at depth 0.** Severity: **minor**.
- At depth 0, zip members are scanned by reading the file a second time. The SHA covers the first read only.
- A same-size rewrite between the two reads that is then rewritten back with the old mtime (adversarial, not accidental) would let a
  member go unscanned.
- Fix: hash the member reads as well, and compare the second read's whole-file SHA. Or open the zip from a handle that was hashed.

**F17. The rclone command guard.** Severity: **minor**.
- Confirmed:
  - `check_args` admits only `rcat`, `lsjson`, `lsf`, `hashsum` and `size`, with a fixed flag list.
  - The log level is limited.
  - There must be exactly one positional argument, under `od:Shimmer-backup/laptop-parts`. A backslash, an empty part, `.` and
    `..` are refused.
  - `rcat` must name `parts_<8 digits>/<name>.tar.gz|.manifest.json` and carry `--size`.
  - The proof refuses 27 bad calls before any process starts.
- No delete, move, purge or overwrite path exists. Overwriting is prevented by the listing check, the per-second name and the run lock.
- Residual: rclone also reads `RCLONE_*` environment variables, which the guard does not control. None of them can change the verb.
- Fix: pass `env` to `Popen` and `run` with the `RCLONE_*` variables removed, except the config path.

**F18. Drive-only handling is honoured apart from F4.** Severity: **minor**.
- probe4: role folders `B` and `V` and `answer_key` files are never opened (the `open_for_scan` hook saw none of them). They are listed
  as excluded or "declared out of scope", log lines carry counts only, and the `--all` listing equals `backup_coverage`'s walk for
  `roles/` too.
- The existing proof `proof_part_listing_matches_coverage` uses `roots: []`, so it never proves this.
- Fix: add a drive-only root, with role folders and answer_key, to that proof.

## Verdict

**GO after fixes.** Before `--all`, fix:
- F1 (fail closed on missing patterns)
- F2 (colon, unquoted and Bearer key forms)
- F3a (zip found by its end record)
- F4 (answer_key members in drive-only parts), or run `--all` without `roles/` parts until it is fixed
- F5 (alert on refusals, no `done`)
- F6 (write deadline, lock age alert, watchdog row)

Before the daily schedule, also fix F3b and F3c, F7, F8, F9, F11, F12 and F13.

## Re-review (10 December 2026, later the same day)

Same rules as the first review: I only read and ran things, used no rclone and no network, and wrote only this section.

**What I ran.**
- `py -3.12 -X utf8 tools/loop/onedrive_archive_checks.py`: **PASS, 25 proofs, exit 0, 3 min 31 s**. The 8 new proofs are F1, F2, F3a, F4, F5, F6 (two proofs) and F8.
- My first-review probes, probe1 to probe4, against the current code.
- probe5, a new probe that tries to break each fix.
- probe6, a read-only scan of two real parts. It prints file names and reasons only.

Every probe is in `<USER_HOME>\AppData\Local\Temp\claude\s\625522313144\scratchpad\review_od\`.

### The fixes, tried again

**F1: closed.**
- With `backup_records` made impossible to import, `default_patterns()` still holds 14 patterns.
- An `sk-ant-` file and an `AKIA` file are both left out ("key pattern").

**F2: closed for the forms that were named; other forms are still missed.**
- Now caught: JSON with a colon, YAML, an unquoted shell assignment, `Bearer`, and a vendor key in base64 (also URL-safe base64).
- Still KEPT (probe5), each holding a key with no vendor prefix:
  - `{"key": "<v>"}`
  - `LAMBDA_KEY=secret_<name>_<hex>.<hex>`: the Lambda key form is not matched under a name that lacks api_key, token or secret
  - `--api-key <v>`: a command-line flag with a space before the value
  - `os.environ["API_KEY"] = "<v>"` and `cfg["token"] = "<v>"`: the `"]` between the name and `=` breaks the match
  - `Authorization: Basic <base64>`
  - UTF-32 text
- Two false positives also appeared:
  - `secret = external/s05/...` and `token: 1234567890123456` are now left out.
  - Since F8, each one raises an alert, so the cost is a missed file that the lead is told about, not a silent loss.
- probe6 on real data:
  - `docs/loop/private` loose files: 474 files, 1 left out (`LEAD.lock.before-restart-20261028`; I did not look at the match).
  - `external/s05/GEN_API9_RENTED`: 15 files, none left out.

**F3a: closed at the top level only.**
- `.pyz` with a shebang and a self-extracting `.exe` are left out.
- A prefixed zip inside a `.tar.gz` or inside a zip is KEPT. The builder lists this as open.
- A zip appended after gzip data is left out as "archive unreadable", with an alert.

**F4: closed for tar and zip members at any depth.**
- probe4 now uploads no `answer_key` member.
- probe5 checks a lower-case role folder, `ANSWER_KEY`, a zip inside a `.tar.gz`, and a prefixed zip: all are left out.
- Still KEPT:
  - `answer-key.json` with a hyphen. File names on disk have the same gap, because the declaration matches the literal word.
  - A `.gz` whose gzip header stores the name `answer_key.json`.
- Both are minor.

**F5: closed.**
- `lsjson` exit 1, and an `lsjson` that hangs (deadline cut to 5 s for the probe), each give:
  - exit 2
  - trace `plan, refused, stopped, done_with_errors`
  - one ALERT line
  - the run stopped after the first part

**F6, deadlines: closed.**
- An rcat that never reads was killed at its deadline. The floor was cut to 8 s for the probe, which gave a 40 s deadline with the size term. The run then gave exit 1, trace `error, done_with_errors`, one ALERT line, and a log line with verified false.
- An rcat that exits 7 gives the same outcome.
- probe2's stall case no longer blocks.
- Caveats:
  - The deadline is 900 s plus the bytes at 256 KiB/s. For a 20 GB part a stall can hold the run for about 21 h.
  - An uplink slower than about 2 Mbit/s fails every large part.

**F6, stale lock: closed, with two small gaps.**
- A live holder recorded 30 h ago gives exit 0 and one ALERT line ("lock held ..., running").
- A holder that is gone, with its record left behind, is taken over, and the part is verified.
- Gap 1: when the holder record is unreadable while a live process holds the OS lock, the run gives exit 0 with no ALERT line, now or later. The age reads as 0. A minor fix: treat an unreadable record as age unknown and alert after the second such skip.
- Gap 2: a hang that starts just after a daily run is reported only at the run after next, about 48 h later, because 24 h is under 26 h.
- The watchdog row is still open.

**F8: closed.**
- A `.zst` and a `.7z` give a verified part plus one ALERT line, with counts and no names.
- No exception escaped `scan_file` in a fresh fuzz run (300 damaged archives).

### New finding

**F19. The new patterns made the scan 2 to 4 times slower.** Severity: **minor for a watched run**. It belongs with F9 and F10.
- Measured on its own (probe3), the scan speeds before and after were:

  | Data | First review | Now |
  |---|---|---|
  | Random binary | 19 MiB/s | 10 MiB/s |
  | ASCII text | 43 MiB/s | 11 MiB/s |
  | Binary that looks like UTF-16 | 10 MiB/s | 3 MiB/s |
  | Real private records (probe6) | not measured | 4 MB/s |

- The likely causes:
  - FORM_PATTERNS contains `api-key`, which defeats the `literal_words` shortcut, so a full case-blind regex search runs on every window.
  - Every base64 run is decoded at four offsets.
- Plan the first `--all` at 15 to 25 hours: about 6 h or more of scan, 3 h of size pass, and an upload pass of at least 3 h. The laptop must stay awake.
- Because of F9, a daily run with nothing changed still pays the full scan.
- Fix:
  - Split the hyphen form into its own pattern, so the `literal_words` shortcut works again.
  - Run the base64 decoding only on runs that do not appear in plain text or hexadecimal digests.
  - Fix F9.

### Open items

The builder lists these as open: F3a for nested zips, F3b, F3c, F7, F9 to F18, and the watchdog row. Add to them the F2 forms above, the two F4 edge cases, the two lock gaps, and F19.

**Does any of them block a first manual `--all` that the lead watches?** I find no open item that has to be fixed before such a run, provided the lead accepts these points:
- Each open item fails loudly (F7, F14) or is a planning cost (F10, F19), except the key-form gaps.
- The key-form gaps are the remaining way a credential could leak:
  - Anthropic, OpenAI, AWS, Google, Hugging Face, GitHub and OAuth tokens are caught in any form.
  - GPTZero and Lambda values are caught only when written as a name followed by a value.
  - The checks I ran found none of the missed forms in real data. Those checks covered the private records and one RENTED part, not all 219 GB.
- A cheap step would close most of what is left, and I recommend it before the run (not blocking):
  - Add one pattern that matches only the exact key values held in the keys folder outside the repository (and their base64).
  - Load the values at run time and never print them.
  - Add the Lambda form `secret_[A-Za-z0-9]+_[0-9a-f]{16,}\.[0-9a-f]{16,}` as a vendor pattern.

**What the lead should watch during the run:**
- ALERT.md, for `left_out` lines and `lock_stuck`.
- The trace, for `refused` and `stopped`.
- An rcat deadline on a large part.
- The `private/(files)` failure the lead already expects.

Verdict: **GO for a first manual --all**. Before the daily schedule, the open items above still need fixing.
