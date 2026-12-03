# REQUEST_ROLE_S_V2VAL1_HEALTH (lead, 2 Dec 2026; NEG_SCALE_AND_BAR_DATED_20261129.md sections 2, 4 and 6, section 9 step 6: the health file of the 40 kept v2val_1 items, in HEALTH_DEV36.json's format; attempt 4 pre-registration B3 item 1 waits on its digest)

written: 2026-12-02 16:55 +0300
answer_by: 2026-12-02 17:55 +0300

You are role S. Step V2VAL1_HEALTH, unpaid: no API call, no model, no network, no key read by you. Read ROLE_S.md first and keep its rules. Do not open, print or copy any card, build, key, label, KEPT_IDS file or text. The tool reads them itself and prints counts, figures and digests only, never an id.

How to run commands: run each command exactly as written, one per tool call, one at a time. Never join commands with &&, ; or |, never use cd, never put a variable before a command (no "VAR=x py"), never wrap a command in cmd /c or another shell, and do not append anything to a command. Every path is absolute and in double quotes, as written. Use git -C for git. Every command is run once; a non-zero exit is recorded with its last line, not retried.

What runs: attempt 1's health script ndev22_health.py (ed550521, the one that wrote HEALTH_DEV36.json) itself, unchanged, through a thin wrapper v2val1_health.py. The wrapper checks your six KEPT_IDS files (count 40, joined digest da40d1cf, sorted digest 7a78c82d), copies the 40 kept build folders into a new set folder and writes their items and keys there (build_set, as nat2_build.py did for dev36), then runs ndev22_health.py with the same pilot inputs as your NEGATT2 health step (so the pilot label ceilings are carried unchanged), the new set folder as the dev set, and the lead's RULE_VALUES_V2VAL1.json (the M10 and M4 values of your RULE_CEILING_KEPT40_R2.json). Afterwards it checks that the M1, M5, M2 and RL floors equal your FLOORS_KEPT40.json and that the label ceilings equal HEALTH_DEV36.json. Your GEN_LABEL2_PILOT working copy (2a23674d, the tree of HEALTH_DEV36) is the code.

1. Check the working copy. The first command must print exactly 2a23674dce440d46070866756600db45915a0005; the second must print nothing. Otherwise STOP.

```
git -C "<USER_HOME>\local\shimmer-roles\S\trees\GEN_LABEL2_PILOT\wt" rev-parse HEAD
```

```
git -C "<USER_HOME>\local\shimmer-roles\S\trees\GEN_LABEL2_PILOT\wt" status --porcelain --untracked-files=no
```

2. Check the three lead files. The printed hashes must equal, case ignored: v2val1_health.py dc5a632cbde36a4ccd8c13d952e00e3d8e2376949ca4c92fe4d4dfa630b958d6, ndev22_health.py ed55052164635cec5258408bf901d2a7f446f3220d444affb1abba99c7fa7ee4, RULE_VALUES_V2VAL1.json c866ef72c0c3794b310addb5cf7901d60287e96a6773e81cf2a1c08b6b65d016. Otherwise STOP.

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\V2VAL1_HEALTH\v2val1_health.py" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\V2VAL1_HEALTH\ndev22_health.py" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\V2VAL1_HEALTH\RULE_VALUES_V2VAL1.json" SHA256
```

3. Run the wrapper once. It refuses with exit 2 (nothing written) on any digest, count or build mismatch, exits 1 when a cross-check is false (the health file stays), 0 when all hold. Record the exit code and every line it printed.

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\V2VAL1_HEALTH\v2val1_health.py" --set-dir "<USER_HOME>\local\shimmer-roles\S\sealed_v2val_1\health_set_val40" --builds "<USER_HOME>\local\shimmer-roles\S\GEN_API11_VAL_A1\work\sets\v2val_1" --builds "<USER_HOME>\local\shimmer-roles\S\GEN_API11_VAL_B1\work\sets\v2val_1" --builds "<USER_HOME>\local\shimmer-roles\S\GEN_API11_VAL_A2\work\sets\v2val_1" --builds "<USER_HOME>\local\shimmer-roles\S\GEN_API11_VAL_B2\work\sets\v2val_1" --builds "<USER_HOME>\local\shimmer-roles\S\GEN_API11_VAL_A3\work\sets\v2val_1" --builds "<USER_HOME>\local\shimmer-roles\S\GEN_API11_VAL_B3\work\sets\v2val_1" --kept-ids "<USER_HOME>\local\shimmer-roles\S\sealed_v2val_1\KEPT_IDS_A1.json" --kept-ids "<USER_HOME>\local\shimmer-roles\S\sealed_v2val_1\KEPT_IDS_B1.json" --kept-ids "<USER_HOME>\local\shimmer-roles\S\sealed_v2val_1\KEPT_IDS_A2.json" --kept-ids "<USER_HOME>\local\shimmer-roles\S\sealed_v2val_1\KEPT_IDS_B2.json" --kept-ids "<USER_HOME>\local\shimmer-roles\S\sealed_v2val_1\KEPT_IDS_A3.json" --kept-ids "<USER_HOME>\local\shimmer-roles\S\sealed_v2val_1\KEPT_IDS_B3.json" --expect-kept 40 --expect-joined-sha256 da40d1cf58ee9c3e10ba68db532a28637fd8642ac53b4c09a92bf563b56d7dcc --expect-sorted-sha256 7a78c82d6cf5d8100e6b4e65e584e27649f0f84bc79cb728884ef17f76eea75c --floors "<USER_HOME>\local\shimmer-roles\S\sealed_v2val_1\FLOORS_KEPT40.json" --expect-floors-sha256 36e0e1ffa0255190000f5b90c873f2e91894ffad5c1703ec7a7db59ebd2a12fb --dev-health "<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\NEGATT2\HEALTH_DEV36.json" --expect-dev-health-sha256 fbaf57fafce8afc013339ae704defa2a8c61039cf424d2efab40eb84ec655c83 --code "<USER_HOME>\local\shimmer-roles\S\trees\GEN_LABEL2_PILOT\wt" --pilot-builds "<USER_HOME>\local\shimmer-roles\S\GEN_API10_PILOT_STEP1\work\sets\v2pilot_1" --pilot-builds "<USER_HOME>\local\shimmer-roles\S\GEN_API10_PILOT_STEP2\work\sets\v2pilot_1" --pilot-builds "<USER_HOME>\local\shimmer-roles\S\GEN_API10_PILOT_STEP4\work\sets\v2pilot_1" --opus "<USER_HOME>\local\shimmer-roles\S\GEN_LABEL2_PILOT24_COMBINE\work\pilot24_round1_labels_opus.json" --haiku "<USER_HOME>\local\shimmer-roles\S\GEN_LABEL2_PILOT24_COMBINE\work\pilot24_round1_labels_haiku.json" --expect-opus-sha 6d25c4efa21b0c972b38b56afa9917b3dd7d752bb6734d87ab25d6b37dca35df --expect-haiku-sha dc8341ff0be7f237d2a8ee2155d562d3acd0cf5c8e14f20f4f06ae6055d3ec95 --conditional "<USER_HOME>\local\shimmer-roles\S\GEN_LABEL2_PILOT24_B1\work\final_labels.json" --conditional "<USER_HOME>\local\shimmer-roles\S\GEN_LABEL2_PILOT24_B2\work\final_labels.json" --conditional "<USER_HOME>\local\shimmer-roles\S\GEN_LABEL2_PILOT24_B3\work\final_labels.json" --conditional "<USER_HOME>\local\shimmer-roles\S\GEN_LABEL2_PILOT24_B4\work\final_labels.json" --rule-values "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\V2VAL1_HEALTH\RULE_VALUES_V2VAL1.json" --out "<USER_HOME>\local\shimmer-roles\S\sealed_v2val_1\HEALTH_VAL40.json"
```

4. Check the working copy again with the two commands of step 1.

5. Only if step 3 exited 0 or 1 (the health file exists): copy it unchanged to the hand-back folder (the copy refuses to overwrite), then hash both.

```
py -3.12 -c "import shutil,os; d=r'<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\DEVBAR\HEALTH_VAL40.json'; assert not os.path.exists(d); shutil.copyfile(r'<USER_HOME>\local\shimmer-roles\S\sealed_v2val_1\HEALTH_VAL40.json', d); print('copied')"
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\S\sealed_v2val_1\HEALTH_VAL40.json" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\DEVBAR\HEALTH_VAL40.json" SHA256
```

## Hand-back

6. Write `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\DEVBAR\S_V2VAL1_HEALTH.json` with the Write tool (do not overwrite an existing one): `result` ("done" or "stop"), `stopped_at_step`, `head_equals_bound`, `clone_clean`, `clone_clean_after`, `tool_hashes_equal`, `exit_code`, `lines` (every line step 3 printed, as printed), `sealed_sha256`, `copy_sha256`. No id, label, key or text.

7. Write `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\DEVBAR\S_V2VAL1_HEALTH.md` with the Write tool (do not overwrite): the same fields as a short list, nothing more.

STOP. Report only: result, the step you stopped at if any, and the exit codes.

## Notes for the lead

- Pilot inputs are exactly those of REQUEST_ROLE_S_NEGATT2_HEALTH_B.md (the step that wrote HEALTH_DEV36.json fbaf57fa): three pilot build folders, the pooled round-1 label files (opus 6d25c4ef, haiku dc8341ff) and the four conditional files, on the same working copy 2a23674d; the wrapper checks the recomputed label ceilings equal HEALTH_DEV36's.
- RULE_VALUES_V2VAL1.json c866ef72 is lead-written in RULE_VALUES_DEV36.json's form from the committed R2 values (companion record 69c203df): undecidable share 0.228; M10 floor 0.352, ceiling 0.663 [0.611, 0.722]; M4 floor 0.417, ceiling 0.667 [0.603, 0.731].
- The output keeps ndev22_health.py's field names (floor_dev22, range_dev22, narrow_dev22 and so on); on this file they are the kept 40's values. The format is unchanged on purpose.
- build_set's token-budget count is given a zero counter in the wrapper: a prompt-length guard that the health count does not need; the attempt 4 build counts its own prompts with the tokenizer.
- Pinned: external/s05/NEG_ATT4_LIGHT/rule_ceiling_kept40/health/ (wrapper, ndev22_health.py, RULE_VALUES_V2VAL1.json, proofs).
