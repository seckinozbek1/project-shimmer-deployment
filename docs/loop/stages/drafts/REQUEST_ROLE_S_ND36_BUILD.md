# REQUEST_ROLE_S_ND36_BUILD (lead, 3 Dec 2026; dev36 re-run with the new Shimmer, ND36_RUN_SEQUENCE step 2; prereg docs/loop/stages/drafts/NEG_DEV36_NEWSHIMMER_PREREG_20261203.md sections 3 and 4; D-1249, D-1254, D-1255)

DRAFT, not placed. The place script place_nd36_build.py fills the bundle digest and size, stamps written and
answer_by from the clock, and cuts this file at its lead notes.

written: 2026-12-03 00:00 +0300
answer_by: 2026-12-03 01:00 +0300

You are role S. Step ND36_BUILD, unpaid: no API call, no key read by you, no model call, no network. Read ROLE_S.md
first and keep its rules. Do not open, print or copy any card, build, item, prompt, label, key or reply text. Your
answers hold counts, figures, digests, paths and fixed names only. No item id, prompt text or answer goes back.

How to run commands: run each command exactly as written, one per tool call, one at a time. Never join commands with
&&, ; or |, never use cd, never put a variable before a command, never wrap a command in cmd /c or another shell. Use
git -C with the absolute path for git. Every path is absolute. Keep the double quotes around certutil paths. Every
command is run once; a non-zero exit is recorded with its last line, not retried.

Purpose: build the dev36 re-run prompts (group system_advice, position checks on, chunks d01 to d09 and all) at the
TIP commit 814ce7f8dbe481c82f91e936f03611106054df30, from attempt 3's own built dev36 set folder.

The lead delivered in `<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\ND36_BUILD`: nd36_build.py and
nd36_build.bundle (the one ref refs/heads/att3-position-checks at the TIP, complete history, no prerequisite).

1. Check the delivered files, one command each; each printed hash must equal the value after the arrow (case
ignored). Otherwise STOP.

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\ND36_BUILD\nd36_build.py" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\ND36_BUILD\nd36_build.bundle" SHA256
```

Expected, in that order: 32c8f0c3a4dd62a8408db57d6a2781a2e71d35f82793b507a6dfd1346fccb7d3 (nd36_build.py);
TO_FILL_BUNDLE_SHA256 (nd36_build.bundle, TO_FILL_BUNDLE_BYTES bytes).

2. Verify the bundle and its head. Your labelling working copy is used only to reach a repository; it is not changed.
The first command must end with "is okay"; the second must print exactly one line,
`814ce7f8dbe481c82f91e936f03611106054df30 refs/heads/att3-position-checks`. Otherwise STOP.

```
git -C <USER_HOME>\local\shimmer-roles\S\trees\GEN_LABEL2_PILOT\wt bundle verify <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\ND36_BUILD\nd36_build.bundle
```

```
git -C <USER_HOME>\local\shimmer-roles\S\trees\GEN_LABEL2_PILOT\wt bundle list-heads <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\ND36_BUILD\nd36_build.bundle
```

3. Clone the bundle into a new, clean tree (once).

```
git -C <USER_HOME>\local\shimmer-roles\S\trees clone --config core.autocrlf=false --branch att3-position-checks <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\ND36_BUILD\nd36_build.bundle <USER_HOME>\local\shimmer-roles\S\trees\ND36\wt
```

4. Check the new tree: the first must print exactly 814ce7f8dbe481c82f91e936f03611106054df30, the second nothing at
all. Otherwise STOP.

```
git -C <USER_HOME>\local\shimmer-roles\S\trees\ND36\wt rev-parse HEAD
```

```
git -C <USER_HOME>\local\shimmer-roles\S\trees\ND36\wt status --porcelain --untracked-files=all
```

5. Build, from the delivered copy. The work folder (S\NEG_DEV36\work) and the output folder
(_xfer\S_to_lead\ND36) are the script's defaults. A non-zero exit: record it and its last line, do not run it again,
do not remove anything it made, go to step 6.

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\ND36_BUILD\nd36_build.py --code <USER_HOME>\local\shimmer-roles\S\trees\ND36\wt --expect-head 814ce7f8dbe481c82f91e936f03611106054df30 --dev36 <USER_HOME>\local\shimmer-roles\S\NEG_ATT3\build\sets\dev36 --expect-36-sha256 abd61cf10c0d3a9418222f1e584bdfcad06bccdbb8c1107474969320650c93ff --old-config-sha256 3a0bef3ba40263fd2480d4fc577816440ebd748b57379d57a889776562bf2eac
```

6. Check the new tree again: the two commands of step 4 (the same expected output).

7. Write `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\ND36\S_ND36_BUILD.json` with the Write tool (do not
overwrite; if step 5 never ran, the folder may not exist: then write
`<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\ND36_STOP\S_ND36_BUILD.json` instead): `result` ("done" or
"stop"), `stopped_at_step`, `digests_equal` (the two step 1 hashes in order, true or false each),
`bundle_verified`, `bundle_head_equals`, `tree_head_equals`, `tree_clean`, `build_exit_code`, `build_last_line` (the
script's last printed line: counts and digests only), `after_head_equals`, `after_clean`, and `outputs` (the file
names present in the ND36 folder). Nothing else: no card, item id, prompt, label, key or text.

STOP. Report only: result, the step you stopped at if any, and the build exit code.

## Notes for the lead

- Source folder: ND36_RUN_SEQUENCE step 2 names S\NEG_ATT3\work\sets\dev36, which does not exist (existence check,
  3 Dec). Attempt 3's built set is S\NEG_ATT3\build\sets\dev36 (exists; the folder attempt 4's build read as its
  smoke source with the same --expect-36-sha256). This request uses the build path; nd36_build.py's 36-id digest
  check (abd61cf1) refuses any other set. Confirm before placing.
- The bundle is complete (no prerequisite), so `git clone` works; verify runs with -C in the labelling copy only
  because `git bundle verify` needs a repository. Footprint on role S: a 70 MB pack (dry run 3 Dec) plus a 417 MiB checkout;
  place_nd36_build.py holds 0.8 GiB + the 10 GiB margin for both.
- The hand-back is ND36_HANDBACK.json and ND36_DONE.json (nd36_build.py) plus S_ND36_BUILD.json; the prompts files in
  S_to_lead\ND36 are read only by nd36_stage.py (step 3), never opened by the lead.
- Before starting: role_start_check on start_s_nd36_build.cmd (it matches every command above, git clone and
  bundle list-heads included, against role_settings_S.json).
