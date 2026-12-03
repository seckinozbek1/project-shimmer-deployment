# REQUEST_ROLE_S_V2VAL1_RULE_CEILING_KEPT40_R2 (lead, 2 Dec 2026, round 2; D-1155, D-1157, D-1158; NEG_SCALE_AND_BAR_DATED_20261129.md section 9 step 6 on the kept 40)

written: 2026-12-02 12:55 +0300
answer_by: 2026-12-02 13:55 +0300

Round 2. Round 1 (12:43) stopped at step 3: "refused: a kept-ids file cannot be read (step, kept_ids)". The cause was the lead's tool, not your files: it accepted only the {"step", "kept_ids"} form, while some of your KEPT_IDS files are a bare list of ids (as the earlier finish steps wrote them) and may start with a byte-order mark. The tool now reads both forms the way batch_plan.py does. Keep every round 1 file as it is; this round writes new names (_R2) only.

You are role S. Step V2VAL1_RULE_CEILING_KEPT40_R2, unpaid: no API call, no model, no network, no key read by you. Read ROLE_S.md first and keep its rules. Do not open, print or copy any card, key, brief, build, sheet, reply or KEPT_IDS file's content. The tool reads your KEPT_IDS files and your v2val_1 card folder itself and prints counts, positions, digests and figures only (no item id, card, fate or text). Your hand-back holds those printed lines, digests and fixed names only.

How to run commands: run each command exactly as written, one per tool call, one at a time. Never join commands with &&, ; or |, never use cd, never put a variable before a command (no "VAR=x py"), never wrap a command in cmd /c or another shell, and do not append anything to a command (no echo of the exit code; your tool reports the exit code). Every path is absolute and in double quotes, as written: Git Bash drops the backslashes of an unquoted path. Use git -C for git. Every command is run once; a non-zero exit is recorded with its last line, not retried.

Your start file sets SHIMMER_ROLE_S_ROOT to your role root, so the tool finds your v2val_1 card folder from the set name (D-716).

1. Check the clone. The first command must print exactly f16924b83744d853473b22c225593ab704f3d585; the second must print nothing. Otherwise STOP.

```
git -C "<USER_HOME>\local\shimmer-roles\S\trees\GEN_API4_PILOT\wt" rev-parse HEAD
```

```
git -C "<USER_HOME>\local\shimmer-roles\S\trees\GEN_API4_PILOT\wt" status --porcelain --untracked-files=no
```

2. Check the two tool files of this round. The printed hashes must equal, case ignored: rule_ceiling.py 3fd82bac36c350a740973f9652034a1cf723e3f05fdf2fc4ece582f432de70ca, fate_sim.py 5e3e62a242507f82ca6639c76864c42eac4ee827a67d58f9420b12321931e3e7. Otherwise STOP.

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NEG_RULE_CEILING_KEPT40_R2\rule_ceiling.py" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NEG_RULE_CEILING_KEPT40_R2\fate_sim.py" SHA256
```

3. Run the tool on the kept 40 (your six KEPT_IDS files, in step order). Run it once. A non-zero exit: record it and the last line and go to step 5. A refusal now names the file and the reason (cannot be opened, not JSON, shape), never an id; copy it exactly.

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NEG_RULE_CEILING_KEPT40_R2\rule_ceiling.py" --root "<USER_HOME>\local\shimmer-roles\S\trees\GEN_API4_PILOT\wt" --set v2val_1 --kept-ids "<USER_HOME>\local\shimmer-roles\S\sealed_v2val_1\KEPT_IDS_A1.json" --kept-ids "<USER_HOME>\local\shimmer-roles\S\sealed_v2val_1\KEPT_IDS_B1.json" --kept-ids "<USER_HOME>\local\shimmer-roles\S\sealed_v2val_1\KEPT_IDS_A2.json" --kept-ids "<USER_HOME>\local\shimmer-roles\S\sealed_v2val_1\KEPT_IDS_B2.json" --kept-ids "<USER_HOME>\local\shimmer-roles\S\sealed_v2val_1\KEPT_IDS_A3.json" --kept-ids "<USER_HOME>\local\shimmer-roles\S\sealed_v2val_1\KEPT_IDS_B3.json" --expect-kept 40 --positions 1,2,3,4,5,6,7,8,9,11,12,13,16,17,18,19,23,24,25,26,28,29,30,32,33,34,35,36,37,40,42,45,46,50,54,55,61,63,70,71
```

4. Compare, from the lines step 3 printed (do not open the KEPT_IDS files): each `kept file STEP: SHA-256 ...` line's hash must equal your earlier answers' file digests: A1 5314eb0080cae792fe84f206dacc8a5031f0a0459ea7b780449c5cc439fe51ad, B1 780a5136169d1dad1e6c42c89ced8be6fa88fb28c59c01a501334384ea753aa9, A2 3d9744a141600c366e3aebb6fd11f352f06a83ece4b98b7faac8c820017b5fa1, B2 e7fbf04809aec8ef040708bf9ff6ab5aff0db1918f2ee20f534b808d218f46c0, A3 2258632b63c2b02c0ba530ce367c774274ff495712d4732144155ebd44ae1ce7, B3 1f9286966cbdac7e93c21026885bf8740dceb7a1026656bda81336e5d82c31ba; and the kept counts must be A1 16, B1 15, A2 3, B2 2, A3 2, B3 2. Record each as equal or not. Also record whether the `item ids: 40, sorted-list SHA-256` value equals da40d1cf58ee9c3e10ba68db532a28637fd8642ac53b4c09a92bf563b56d7dcc (the combined digest of the labelling count; if it differs, record it, it is not a STOP).

5. Check the clone again with the two commands of step 1.

6. Write every line step 3 printed, as printed, with its exit code, to `<USER_HOME>\local\shimmer-roles\S\sealed_v2val_1\RULE_CEILING_KEPT40_R2.json` with the Write tool (fields `exit_code`, `lines`; do not overwrite an existing one).

7. Copy the sealed file unchanged to the existing hand-back folder (the copy refuses to overwrite), then hash both:

```
py -3.12 -c "import shutil,os; d=r'<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\DEVBAR\RULE_CEILING_KEPT40_R2.json'; assert not os.path.exists(d); shutil.copyfile(r'<USER_HOME>\local\shimmer-roles\S\sealed_v2val_1\RULE_CEILING_KEPT40_R2.json', d); print('copied')"
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\S\sealed_v2val_1\RULE_CEILING_KEPT40_R2.json" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\DEVBAR\RULE_CEILING_KEPT40_R2.json" SHA256
```

## Hand-back

8. Write `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\DEVBAR\S_V2VAL1_RULE_CEILING_KEPT40_R2.json` with the Write tool (do not overwrite): `result` ("done" or "stop"), `stopped_at_step`, `head_equals_bound`, `clone_clean`, `clone_clean_after`, `tool_hashes_equal`, `exit_code`, `last_line` (step 3's last printed line), `kept_file_digests_equal` (per step, true or false), `kept_counts_equal` (per step), `ids_digest_equals_label_count`, `sealed_sha256`, `copy_sha256`. No item id, label, key or text.

9. Write `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\DEVBAR\S_V2VAL1_RULE_CEILING_KEPT40_R2.md` with the Write tool (do not overwrite): the same fields as a short list, nothing more.

STOP. Report only: result, the step you stopped at if any, and the exit codes.

## Notes for the lead

- Round 1 cause (12:43, sealed 65e13802): the tool's reader (fbadfb81) took only {"step", "kept_ids"} and decoded without a byte-order mark; role S's KEPT_IDS files are mixed: the finish steps wrote a bare list (REQUEST_ROLE_S_GENLABEL2_V2VAL1_COUNT_R3.md, 30 Nov: "KEPT_IDS_A1.json is a bare list"), kept_ids.py c3f4a0ce writes the dict, and batch_plan.py b2f1e398 load_ids reads with utf-8-sig for a BOM. Paths and quoting were not the cause: --root and the card folder were found (files, fate_sim, script and "set v2val_1: 80 cards" lines printed); the same one refusal message covered open, decode and shape failures, so round 2 also splits it.
- Round 2 tool 3fd82bac = fbadfb81 with only kept_sources' reader changed (patch2.py): utf-8-sig, a bare list taken as the step named by the file, and per-file reasons. The file SHA-256 stays the raw bytes' digest, so the six recorded file digests still bind.
- Pinned: external/s05/NEG_ATT4_LIGHT/rule_ceiling_kept40/r2/ with its proofs. Live copies: `_xfer\lead_to_S\gen\NEG_RULE_CEILING_KEPT40_R2\` and the request as REQUEST_ROLE_S_V2VAL1_RULE_CEILING_KEPT40_R2.md (round 1's folder and request stay).
- After the hand-back: sealed_sha256 equal to copy_sha256 before reading RULE_CEILING_KEPT40_R2.json; then write v2val_1's floor, rule ceiling, undecidable share and section 8 outcomes into NEG_SCALE_AND_BAR_VALUES_20261129.md.
