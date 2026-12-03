# REQUEST_ROLE_S_ND36C3R_BUILD (lead, 3 Dec 2026; dev36 rerun C2 on P26, nd36_c3/LAUNCH_STEPS.md step 5; D-1326)

DRAFT, not placed (C2 successor of the C1 request after its R2 fix: every path of every command is in double quotes). The place script place_nd36c3_build.py fills the commit, branch, config and block paths, the P26
digest, the builder and bundle digests and the bundle size, stamps written and answer_by from the clock, and cuts
this file at its lead notes.

written: 2026-12-03 00:00 +0300
answer_by: 2026-12-03 01:00 +0300

You are role S. Step ND36C3R_BUILD, unpaid: no API call, no key read by you, no model call, no network. Read ROLE_S.md
first and keep its rules. Do not open, print or copy any card, build, item, prompt, label, key or reply text. Your
answers hold counts, figures, digests, paths and fixed names only. No item id, prompt text or answer goes back.

How to run commands: run each command exactly as written, one per tool call, one at a time. Never join commands with
&&, ; or |, never use cd, never put a variable before a command, never wrap a command in cmd /c or another shell. Use
git -C with the absolute path for git. Every path is absolute. Keep the double quotes around certutil paths. Every
command is run once; a non-zero exit is recorded with its last line, not retried.

Purpose: build the coherent rerun prompts (group system_advice, position checks on, method TO_FILL_METHOD, strategy
line TO_FILL_STRATEGY; the 26 items of P26 in light items of the sizes TO_FILL_SIZES, one p26 file, and the smoke light item s01 of TO_FILL_SMOKE_ITEMS prompts when that is not 0) at the C2 commit TO_FILL_C1, from
attempt 3's own built dev36 set folder and the item ids of attempt 3's NAT3 prompts files.

The lead delivered in `<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\ND36C3R_BUILD`: nd36c3_build.py and
nd36c3_build.bundle (the one ref refs/heads/TO_FILL_BRANCH at C2, complete history, no prerequisite).

1. Check the delivered files, one command each; each printed hash must equal the value after the arrow (case
ignored). Otherwise STOP.

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\ND36C3R_BUILD\nd36c3_build.py" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\ND36C3R_BUILD\nd36c3_build.bundle" SHA256
```

Expected, in that order: TO_FILL_BUILD_SHA256 (nd36c3_build.py); TO_FILL_BUNDLE_SHA256 (nd36c3_build.bundle,
TO_FILL_BUNDLE_BYTES bytes).

2. Verify the bundle and its head. Your labelling working copy is used only to reach a repository; it is not changed.
The first command must end with "is okay"; the second must print exactly one line,
`TO_FILL_C1 refs/heads/TO_FILL_BRANCH`. Otherwise STOP.

```
git -C "<USER_HOME>\local\shimmer-roles\S\trees\GEN_LABEL2_PILOT\wt" bundle verify "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\ND36C3R_BUILD\nd36c3_build.bundle"
```

```
git -C "<USER_HOME>\local\shimmer-roles\S\trees\GEN_LABEL2_PILOT\wt" bundle list-heads "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\ND36C3R_BUILD\nd36c3_build.bundle"
```

3. Clone the bundle into a new, clean tree (once).

```
git -C "<USER_HOME>\local\shimmer-roles\S\trees" clone --config core.autocrlf=false --branch TO_FILL_BRANCH "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\ND36C3R_BUILD\nd36c3_build.bundle" "<USER_HOME>\local\shimmer-roles\S\trees\ND36C3\wt"
```

4. Check the new tree: the first must print exactly TO_FILL_C1, the second nothing at all. Otherwise STOP.

```
git -C "<USER_HOME>\local\shimmer-roles\S\trees\ND36C3\wt" rev-parse HEAD
```

```
git -C "<USER_HOME>\local\shimmer-roles\S\trees\ND36C3\wt" status --porcelain --untracked-files=all
```

5. Build, from the delivered copy. The NAT3 folder (_xfer\S_to_lead\NEGATT3), the work folder (S\NEG_DEV36C3\work)
and the output folder (_xfer\S_to_lead\ND36C3) are the script's defaults. A non-zero exit: record it and its last
line, do not run it again, do not remove anything it made, go to step 6.

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\ND36C3R_BUILD\nd36c3_build.py" --code "<USER_HOME>\local\shimmer-roles\S\trees\ND36C3\wt" --expect-head TO_FILL_C1 --dev36 "<USER_HOME>\local\shimmer-roles\S\NEG_ATT3\build\sets\dev36" --expect-36-sha256 abd61cf10c0d3a9418222f1e584bdfcad06bccdbb8c1107474969320650c93ff --expect-p26-sha256 TO_FILL_P26_SHA256 --config TO_FILL_VARIANT --block-file TO_FILL_BLOCK --expect-config-file-sha256 TO_FILL_CONFIG_FILE_SHA256 --expect-config-sha256 TO_FILL_CONFIG_SHA256 --sizes TO_FILL_SIZES --smoke-items TO_FILL_SMOKE_ITEMS --new-tokens TO_FILL_NEW_TOKENS --method TO_FILL_METHOD --strategy-line TO_FILL_STRATEGY --old-config-sha256 TO_FILL_OLD_CONFIG
```

6. Check the new tree again: the two commands of step 4 (the same expected output).

7. Write `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\ND36C3\S_ND36C3R_BUILD.json` with the Write tool (do not
overwrite; if step 5 never ran, the folder may not exist: then write
`<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\ND36C3_STOP\S_ND36C3R_BUILD.json` instead): `result` ("done" or
"stop"), `stopped_at_step`, `digests_equal` (the two step 1 hashes in order, true or false each),
`bundle_verified`, `bundle_head_equals`, `tree_head_equals`, `tree_clean`, `build_exit_code`, `build_last_line` (the
script's last printed line: counts and digests only), `after_head_equals`, `after_clean`, and `outputs` (the file
names present in the ND36C3 folder). Nothing else: no card, item id, prompt, label, key or text.

STOP. Report only: result, the step you stopped at if any, and the build exit code.

## Notes for the lead

- P26 digest: the 26-id digest the v2 scorer printed as `p26_sha256` in SCORE.json (a998775c, D-1298/D-1305) or the
  addendum's figure; nd36c3_build.py refuses any other set. The five NAT3 files are held to the digests the
  ND36_SCORE request named (af5fccc4, aec6082e, 58e122e6, 6fc2c098, fcc26302), constants in the builder.
- --config and --block-file are paths inside the C2 tree (relative to it); the builder refuses a path outside it,
  both earlier config digests (3a0bef3b, 2d6762e4), a variant whose file SHA-256 or config digest is not the recorded
  one (C2 8b0e1adb: file 58dab6bd..., config digest 4cea2c30...) and an allowance other than 6,144.
- The bundle is complete (no prerequisite). Footprint on role S: about a 70 MB pack plus a 0.41 GiB checkout;
  place_nd36c3_build.py holds 0.8 GiB + the margin for the placement.
- Before starting: role_start_check on start_s_nd36c3r_build.cmd (it matches every command above against
  role_settings_S.json; the build command's path differs from the ND36 one, so its allow rule is checked anew).
