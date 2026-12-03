# REQUEST_ROLE_S_C20_BUILD (lead, 3 Dec 2026; attempt 4 confirmation on 20 items, negatt4_confirm20/LAUNCH_STEPS.md step 4; D-1334, D-1335)

DRAFT, not placed. place_c20_build.py fills the commit, branch, config path and digests, the sizes, the smoke size,
the 20-id file's path and digest, the builder and bundle digests and the bundle size, stamps written and answer_by
from the clock, and cuts this file at its lead notes. Every path of every command is in double quotes.

written: 2026-12-03 00:00 +0300
answer_by: 2026-12-03 01:00 +0300

You are role S. Step C20_BUILD, unpaid: no API call, no key read by you, no model call, no network. Read ROLE_S.md
first and keep its rules. Do not open, print or copy any card, build, item, prompt, label, key or reply text. Your
answers hold counts, figures, digests, paths and fixed names only. No item id, prompt text or answer goes back.

How to run commands: run each command exactly as written, one per tool call, one at a time. Never join commands with
&&, ; or |, never use cd, never put a variable before a command, never wrap a command in cmd /c or another shell. Use
git -C with the absolute path for git. Every path is absolute and in double quotes. Every command is run once; a
non-zero exit is recorded with its last line, not retried.

Purpose: build Shimmer C2's prompts for the attempt 4 confirmation run (group system_advice, position checks on, method
TO_FILL_METHOD, strategy line on; the 20 items of your CONFIRM20_IDS.txt, copied from your attempt 4 val40 set folder,
in light items of the sizes TO_FILL_SIZES, the smoke light item s01 of TO_FILL_SMOKE_ITEMS prompt(s), and one all20
file) at the C2 commit TO_FILL_C2 with the config TO_FILL_VARIANT. The 20 copied item folders stay in your work folder
as the scoring set; nothing of them goes back except counts and digests.

The lead delivered in `<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\C20_BUILD`: c20_build.py and c20_build.bundle
(the one ref refs/heads/TO_FILL_BRANCH at C2, complete history, no prerequisite).

1. Check the delivered files, one command each; each printed hash must equal the value after the arrow (case
ignored). Otherwise STOP.

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\C20_BUILD\c20_build.py" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\C20_BUILD\c20_build.bundle" SHA256
```

```
certutil -hashfile "TO_FILL_IDS_PATH" SHA256
```

Expected, in that order: TO_FILL_BUILD_SHA256 (c20_build.py); TO_FILL_BUNDLE_SHA256 (c20_build.bundle,
TO_FILL_BUNDLE_BYTES bytes); TO_FILL_IDS_FILE_SHA256 (your CONFIRM20_IDS.txt, the draw record's digest).

2. Verify the bundle and its head. Your labelling working copy is used only to reach a repository; it is not changed.
The first command must end with "is okay"; the second must print exactly one line,
`TO_FILL_C2 refs/heads/TO_FILL_BRANCH`. Otherwise STOP.

```
git -C "<USER_HOME>\local\shimmer-roles\S\trees\GEN_LABEL2_PILOT\wt" bundle verify "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\C20_BUILD\c20_build.bundle"
```

```
git -C "<USER_HOME>\local\shimmer-roles\S\trees\GEN_LABEL2_PILOT\wt" bundle list-heads "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\C20_BUILD\c20_build.bundle"
```

3. Clone the bundle into a new, clean tree (once).

```
git -C "<USER_HOME>\local\shimmer-roles\S\trees" clone --config core.autocrlf=false --branch TO_FILL_BRANCH "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\C20_BUILD\c20_build.bundle" "<USER_HOME>\local\shimmer-roles\S\trees\C20\wt"
```

4. Check the new tree: the first must print exactly TO_FILL_C2, the second nothing at all. Otherwise STOP.

```
git -C "<USER_HOME>\local\shimmer-roles\S\trees\C20\wt" rev-parse HEAD
```

```
git -C "<USER_HOME>\local\shimmer-roles\S\trees\C20\wt" status --porcelain --untracked-files=all
```

5. Build, from the delivered copy. The work folder (S\negatt4_confirm\build20) and the output folder
(_xfer\S_to_lead\C20) are the script's defaults. A non-zero exit: record it and its last line, do not run it again, do
not remove anything it made, go to step 6.

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\C20_BUILD\c20_build.py" --code "<USER_HOME>\local\shimmer-roles\S\trees\C20\wt" --expect-head TO_FILL_C2 --val40 "<USER_HOME>\local\shimmer-roles\S\NEG_ATT4\build\sets\val40" --expect-val40-sha256 7a78c82d6cf5d8100e6b4e65e584e27649f0f84bc79cb728884ef17f76eea75c --ids "TO_FILL_IDS_PATH" --expect-ids-file-sha256 TO_FILL_IDS_FILE_SHA256 --config TO_FILL_VARIANT --expect-config-file-sha256 TO_FILL_CONFIG_FILE_SHA256 --expect-config-sha256 TO_FILL_CONFIG_SHA256 --sizes TO_FILL_SIZES --smoke-items TO_FILL_SMOKE_ITEMS --method TO_FILL_METHOD --new-tokens TO_FILL_NEW_TOKENS
```

6. Check the new tree again: the two commands of step 4 (the same expected output).

7. Write `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\C20\S_C20_BUILD.json` with the Write tool (do not
overwrite; if step 5 never ran, the folder may not exist: then write
`<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\C20_STOP\S_C20_BUILD.json` instead): `result` ("done" or "stop"),
`stopped_at_step`, `digests_equal` (the three step 1 hashes in order, true or false each), `bundle_verified`,
`bundle_head_equals`, `tree_head_equals`, `tree_clean`, `build_exit_code`, `build_last_line` (the script's last printed
line: counts and digests only), `after_head_equals`, `after_clean`, and `outputs` (the file names present in the C20
folder). Nothing else: no card, item id, prompt, label, key or text.

STOP. Report only: result, the step you stopped at if any, and the build exit code.

## Notes for the lead

- The 20-id file is role S's private copy written by the draw (negatt4_confirm/draw20.py d07fbf3b); the lead never
  opens it. Its SHA-256 e751d768... is the draw record's (docs/loop/stages/NEGATT4_CONFIRM20_DRAW_20261203.md); the
  builder holds the file to it before reading it and hands back the sorted-ids digest (`items_sha256`).
- The val40 folder is attempt 4's built set (NAT4 hand-back items digest 7a78c82d); the builder copies the 20 item
  folders byte for byte and never rebuilds an item.
- C2: ce57a0e1 on fix/nd36-coherent2, variant neg_advisor_prompt_att3base_coherent2.json, file 9802a7ef..., config
  digest 7aafa9e8...; the builder refuses the C1, attempt 3 and 814ce7f8 digests and an allowance other than 6,144.
- Prompt files go back to S_to_lead\C20 as the C2 build's did to S_to_lead\ND36C2; the lead reads only the hand-back
  and the files' digests (through c20_stage.py).
- Before starting: role_start_check on start_s_c20_build.cmd (the build command's path is new, so its allow rule in
  role_settings_S.json is checked anew).
