# REQUEST_ROLE_S_V2VAL1_FLOORS (lead, 2 Dec 2026; NEG_SCALE_AND_BAR_DATED_20261129.md sections 2.1 and 2.2, section 9 step 6: v2val_1's floors of M1, M5, M2 and RL on the 40 kept positions)

written: 2026-12-02 14:20 +0300
answer_by: 2026-12-02 15:20 +0300

You are role S. Step V2VAL1_FLOORS, unpaid: no API call, no model, no network, no key read by you. Read ROLE_S.md first and keep its rules. Do not open, print or copy any card, build, key, label, KEPT_IDS file or text. The tool reads your six KEPT_IDS files and the build folders of the six v2val_1 generation steps itself and prints counts and figures only, never an id.

How to run commands: run each command exactly as written, one per tool call, one at a time. Never join commands with &&, ; or |, never use cd, never put a variable before a command (no "VAR=x py"), never wrap a command in cmd /c or another shell, and do not append anything to a command. Every path is absolute and in double quotes, as written. Use git -C for git. Every command is run once; a non-zero exit is recorded with its last line, not retried.

The tool is the development floors' own computation: attempt 1's ndev22_health.py (ed550521, the script that wrote HEALTH_DEV36.json) `floor()`, unchanged, run on the 40 kept items' keys as score_neg_advisor.build_item makes them from their builds (the keys build_set would write). Your GEN_API4_PILOT clone at f16924b8 is used; its scoring code (score_neg_advisor.py, score_negotiation.py, neg_advisor.py) is byte-equal to 2a23674d, the tree of the development floors.

1. Check the clone. The first command must print exactly f16924b83744d853473b22c225593ab704f3d585; the second must print nothing. Otherwise STOP.

```
git -C "<USER_HOME>\local\shimmer-roles\S\trees\GEN_API4_PILOT\wt" rev-parse HEAD
```

```
git -C "<USER_HOME>\local\shimmer-roles\S\trees\GEN_API4_PILOT\wt" status --porcelain --untracked-files=no
```

2. Check the two tool files. The printed hashes must equal, case ignored: v2val1_floors.py 6f84ac61d44661bdd16ddeb363cdeadfe905551a81f72374a31f6cffd7385624, ndev22_health.py ed55052164635cec5258408bf901d2a7f446f3220d444affb1abba99c7fa7ee4. Otherwise STOP.

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\V2VAL1_FLOORS\v2val1_floors.py" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\V2VAL1_FLOORS\ndev22_health.py" SHA256
```

3. Run the tool once. It writes the floors file in your sealed folder and refuses (exit 2, nothing written) on any count, digest or build mismatch. A non-zero exit: record it and the last line and go to step 4.

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\V2VAL1_FLOORS\v2val1_floors.py" --code "<USER_HOME>\local\shimmer-roles\S\trees\GEN_API4_PILOT\wt" --builds "<USER_HOME>\local\shimmer-roles\S\GEN_API11_VAL_A1\work\sets\v2val_1" --builds "<USER_HOME>\local\shimmer-roles\S\GEN_API11_VAL_B1\work\sets\v2val_1" --builds "<USER_HOME>\local\shimmer-roles\S\GEN_API11_VAL_A2\work\sets\v2val_1" --builds "<USER_HOME>\local\shimmer-roles\S\GEN_API11_VAL_B2\work\sets\v2val_1" --builds "<USER_HOME>\local\shimmer-roles\S\GEN_API11_VAL_A3\work\sets\v2val_1" --builds "<USER_HOME>\local\shimmer-roles\S\GEN_API11_VAL_B3\work\sets\v2val_1" --kept-ids "<USER_HOME>\local\shimmer-roles\S\sealed_v2val_1\KEPT_IDS_A1.json" --kept-ids "<USER_HOME>\local\shimmer-roles\S\sealed_v2val_1\KEPT_IDS_B1.json" --kept-ids "<USER_HOME>\local\shimmer-roles\S\sealed_v2val_1\KEPT_IDS_A2.json" --kept-ids "<USER_HOME>\local\shimmer-roles\S\sealed_v2val_1\KEPT_IDS_B2.json" --kept-ids "<USER_HOME>\local\shimmer-roles\S\sealed_v2val_1\KEPT_IDS_A3.json" --kept-ids "<USER_HOME>\local\shimmer-roles\S\sealed_v2val_1\KEPT_IDS_B3.json" --expect-kept 40 --expect-joined-sha256 da40d1cf58ee9c3e10ba68db532a28637fd8642ac53b4c09a92bf563b56d7dcc --out "<USER_HOME>\local\shimmer-roles\S\sealed_v2val_1\FLOORS_KEPT40.json"
```

4. Check the clone again with the two commands of step 1.

5. Only if step 3 exited 0: copy the floors file unchanged to the hand-back folder (the copy refuses to overwrite), then hash both.

```
py -3.12 -c "import shutil,os; d=r'<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\DEVBAR\FLOORS_KEPT40.json'; assert not os.path.exists(d); shutil.copyfile(r'<USER_HOME>\local\shimmer-roles\S\sealed_v2val_1\FLOORS_KEPT40.json', d); print('copied')"
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\S\sealed_v2val_1\FLOORS_KEPT40.json" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\DEVBAR\FLOORS_KEPT40.json" SHA256
```

## Hand-back

6. Write `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\DEVBAR\S_V2VAL1_FLOORS.json` with the Write tool (do not overwrite an existing one): `result` ("done" or "stop"), `stopped_at_step`, `head_equals_bound`, `clone_clean`, `clone_clean_after`, `tool_hashes_equal`, `exit_code`, `lines` (every line step 3 printed, as printed), `sealed_sha256`, `copy_sha256`. No id, label, key or text.

7. Write `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\DEVBAR\S_V2VAL1_FLOORS.md` with the Write tool (do not overwrite): the same fields as a short list, nothing more.

STOP. Report only: result, the step you stopped at if any, and the exit codes.

## Notes for the lead

- Tool: v2val1_floors.py 6f84ac61 imports ndev22_health.py ed550521 (attempt 1's health script, the one beside nat2_health.py that wrote HEALTH_DEV36.json, external/s05/NEG_ATT2_LIGHT) by file, checked by its SHA-256, and calls its floor() unchanged. Pinned with its proofs in external/s05/NEG_ATT4_LIGHT/rule_ceiling_kept40/floors/: 10 of 10 PASS on invented builds with the bound f16924b8 code (the floors equal floor() on a build_set-written set of the same builds; refusals for a wrong joined digest, a wrong count, a kept id with no build, an id kept twice, an existing output, a changed ndev22_health.py; no id printed; one item dropped neutralised fails, restored passes).
- Same base as the development floors: the assembled keys as they are, no conditional row removed (HEALTH_DEV36's floor_dev22 was computed on the dev set's keys that way). If the operator wants the D-1091 headline base (conditional rows out) for the validation floors, that is a separate dated decision and a second count; it is not done here.
- Code: score_neg_advisor.py, score_negotiation.py and neg_advisor.py are byte-equal between 2a23674d and f16924b8 (git diff: only config/neg_synth_v2.json changed, the v2val_1 strata).
- Build folders: S\GEN_API11_VAL_<step>\work\sets\v2val_1 (the path REQUEST_ROLE_S_NEGATT4_BUILD.md uses); overflow builds there are ignored, only the 40 kept ids are read.
- After the hand-back: sealed_sha256 equal to copy_sha256 before reading FLOORS_KEPT40.json; then the lead's helper writes M1, M5, M2 and RL floors (estimate, BCa interval, constant) into NEG_SCALE_AND_BAR_VALUES_20261129.md beside the carried label ceilings, with the narrow test (label ceiling minus floor against 2 x the ceiling's half-width).
