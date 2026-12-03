# REQUEST_ROLE_S_V2VAL1_RULE_CEILING_KEPT40 (lead, 2 Dec 2026; D-1155, D-1157, D-1158; NEG_SCALE_AND_BAR_DATED_20261129.md section 9 step 6 on the kept 40; V2VAL1 plan step 13 and item V6)

written: 2026-12-02 12:40 +0300
answer_by: 2026-12-02 13:40 +0300

You are role S. Step V2VAL1_RULE_CEILING_KEPT40, unpaid: no API call, no model, no network, no key read by you. Read ROLE_S.md first and keep its rules. Do not open, print or copy any card, key, brief, build, sheet, reply or KEPT_IDS file's content. The tool reads your KEPT_IDS files and your v2val_1 card folder itself and prints counts, positions, digests and figures only (no item id, card, fate or text). Your hand-back holds those printed lines, digests and fixed names only.

How to run commands: run each command exactly as written, one per tool call, one at a time. Never join commands with &&, ; or |, never use cd, never put a variable before a command, never wrap a command in cmd /c or another shell. Use git -C with the absolute path for git. Every path is absolute. Make a folder only with `py -3.12 -c "import os; os.makedirs(r'PATH', exist_ok=False)"`, never with cmd /c mkdir. Keep the double quotes around certutil paths (Git Bash drops the backslashes of an unquoted path). Every command is run once; a non-zero exit is recorded with its last line, not retried.

The development bar is committed (378383c8, D-1157), so v2val_1's floor and rule ceiling may now be computed and handed back (D-1108). Your start file sets SHIMMER_ROLE_S_ROOT to your role root, so the tool finds `S\work\keys\v2val_1` from the set name (D-716).

1. Check the clone. The first command must print exactly f16924b83744d853473b22c225593ab704f3d585 (the commit that generated v2val_1, as your PREREG_FETCH answers W0 to W3 recorded); the second must print nothing. Otherwise STOP.

```
git -C <USER_HOME>\local\shimmer-roles\S\trees\GEN_API4_PILOT\wt rev-parse HEAD
```

```
git -C <USER_HOME>\local\shimmer-roles\S\trees\GEN_API4_PILOT\wt status --porcelain --untracked-files=no
```

2. Check the two tool files. The printed hashes must equal, case ignored: rule_ceiling.py fbadfb8198b824aeadd5ebbe4af6023786c9188c4fd3d4c3bf0271cd34e7bbe1, fate_sim.py 5e3e62a242507f82ca6639c76864c42eac4ee827a67d58f9420b12321931e3e7. Otherwise STOP.

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NEG_RULE_CEILING_KEPT40\rule_ceiling.py" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NEG_RULE_CEILING_KEPT40\fate_sim.py" SHA256
```

3. Run the tool on the kept 40 (your six KEPT_IDS files, in step order; the tool refuses with exit 2 on any count, position or file mismatch). Run it once. A non-zero exit: record it and its last line and go to step 5.

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NEG_RULE_CEILING_KEPT40\rule_ceiling.py --root <USER_HOME>\local\shimmer-roles\S\trees\GEN_API4_PILOT\wt --set v2val_1 --kept-ids <USER_HOME>\local\shimmer-roles\S\sealed_v2val_1\KEPT_IDS_A1.json --kept-ids <USER_HOME>\local\shimmer-roles\S\sealed_v2val_1\KEPT_IDS_B1.json --kept-ids <USER_HOME>\local\shimmer-roles\S\sealed_v2val_1\KEPT_IDS_A2.json --kept-ids <USER_HOME>\local\shimmer-roles\S\sealed_v2val_1\KEPT_IDS_B2.json --kept-ids <USER_HOME>\local\shimmer-roles\S\sealed_v2val_1\KEPT_IDS_A3.json --kept-ids <USER_HOME>\local\shimmer-roles\S\sealed_v2val_1\KEPT_IDS_B3.json --expect-kept 40 --positions 1,2,3,4,5,6,7,8,9,11,12,13,16,17,18,19,23,24,25,26,28,29,30,32,33,34,35,36,37,40,42,45,46,50,54,55,61,63,70,71
```

4. Compare, from the lines step 3 printed (do not open the KEPT_IDS files): each `kept file STEP: SHA-256 ...` line's hash must equal your earlier answers' file digests: A1 5314eb0080cae792fe84f206dacc8a5031f0a0459ea7b780449c5cc439fe51ad, B1 780a5136169d1dad1e6c42c89ced8be6fa88fb28c59c01a501334384ea753aa9, A2 3d9744a141600c366e3aebb6fd11f352f06a83ece4b98b7faac8c820017b5fa1, B2 e7fbf04809aec8ef040708bf9ff6ab5aff0db1918f2ee20f534b808d218f46c0, A3 2258632b63c2b02c0ba530ce367c774274ff495712d4732144155ebd44ae1ce7, B3 1f9286966cbdac7e93c21026885bf8740dceb7a1026656bda81336e5d82c31ba; and the kept counts must be A1 16, B1 15, A2 3, B2 2, A3 2, B3 2. Record each as equal or not. Also record whether the `item ids: 40, sorted-list SHA-256` value equals da40d1cf58ee9c3e10ba68db532a28637fd8642ac53b4c09a92bf563b56d7dcc (the combined digest of the labelling count; if it differs, record it, it is not a STOP).

5. Check the clone again with the two commands of step 1.

6. Write every line step 3 printed, as printed, with its exit code, to `<USER_HOME>\local\shimmer-roles\S\sealed_v2val_1\RULE_CEILING_KEPT40.json` with the Write tool (fields `exit_code`, `lines`; do not overwrite an existing one).

7. The hand-back folder `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\DEVBAR` was made by your DEVBAR_VALUES step. Copy the sealed file there unchanged (the copy refuses to overwrite), then hash both:

```
py -3.12 -c "import shutil,os; d=r'<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\DEVBAR\RULE_CEILING_KEPT40.json'; assert not os.path.exists(d); shutil.copyfile(r'<USER_HOME>\local\shimmer-roles\S\sealed_v2val_1\RULE_CEILING_KEPT40.json', d); print('copied')"
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\S\sealed_v2val_1\RULE_CEILING_KEPT40.json" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\DEVBAR\RULE_CEILING_KEPT40.json" SHA256
```

## Hand-back

8. Write `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\DEVBAR\S_V2VAL1_RULE_CEILING_KEPT40.json` with the Write tool (do not overwrite): `result` ("done" or "stop"), `stopped_at_step`, `head_equals_bound`, `clone_clean`, `clone_clean_after`, `tool_hashes_equal`, `exit_code`, `kept_file_digests_equal` (per step, true or false), `kept_counts_equal` (per step), `ids_digest_equals_label_count`, `sealed_sha256`, `copy_sha256`. No item id, label, key or text.

9. Write `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\DEVBAR\S_V2VAL1_RULE_CEILING_KEPT40.md` with the Write tool (do not overwrite): the same fields as a short list, nothing more.

STOP. Report only: result, the step you stopped at if any, and the exit codes.

## Notes for the lead

- Tool rebuilt 2 Dec by a lead helper: rule_ceiling.py fbadfb81 is ac98178e (the 29 Nov DEV22 copy, recovered byte for byte from the earlier lead session's scratchpad, never from lead_to_S) plus a `--kept-ids FILE` / `--expect-kept N` path, 77 lines added, none changed. Without --kept-ids every printed line equals ac98178e's except the line naming the script's own SHA-256 (fixture proof P1). fate_sim.py 5e3e62a2 equals external/s05/NEG_PART4_S0/fate_sim.py.
- Pinned copy: external/s05/NEG_ATT4_LIGHT/rule_ceiling_kept40/ (rule_ceiling.py, fate_sim.py, the proof scripts and their outputs). The live copy goes to `_xfer\lead_to_S\gen\NEG_RULE_CEILING_KEPT40\` by a script that builds the path itself; nothing in lead_to_S is read.
- The 40 kept positions and the six file digests come from role S's own answers in _xfer\S_to_lead\GEN_API11_VAL_A and _B (set_rule of S_V2VAL1_KEPT_IDS_B3.json; FINISH_A1, FINISH_A2, FINISH_B2, KEPT_IDS_A3, KEPT_IDS_B1, KEPT_IDS_B3). Role S computes the positions from its KEPT_IDS files; `--positions` is only the cross-check.
- Order: start this after DEVBAR_VALUES has finished (it makes the DEVBAR folder with exist_ok=False; the start file refuses until that folder exists).
- After the hand-back: check sealed_sha256 equals copy_sha256 before reading RULE_CEILING_KEPT40.json; then write v2val_1's floor, rule ceiling, undecidable share and section 8 outcomes into NEG_SCALE_AND_BAR_VALUES_20261129.md.
