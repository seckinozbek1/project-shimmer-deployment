# REQUEST_ROLE_S_DEVBAR_VALUES (lead, 2 Dec 2026; D-1155, D-1157, D-1158; fills the open slots of the development bar in docs/loop/stages/NEG_SCALE_AND_BAR_VALUES_20261129.md)

written: 2026-12-02 12:30 +0300
answer_by: 2026-12-02 13:30 +0300

You are role S. Step DEVBAR_VALUES, unpaid: no API call, no model, no network, no key read by you. Read ROLE_S.md first and keep its rules. Do not open, print or copy any card, key, prompt, reply, rows file or per-item text. Your hand-back holds figures, digests and fixed names only.

How to run commands: run each command exactly as written, one per tool call, one at a time. Never join commands with &&, ; or |, never use cd, never put a variable before a command, never wrap a command in cmd /c or another shell. Use git -C with the absolute path for git. Every path is absolute. Make a folder only with `py -3.12 -c "import os; os.makedirs(r'PATH', exist_ok=False)"`, never with cmd /c mkdir. Every command is run once; a non-zero exit is recorded with its last line, not retried.

Part A is development items only. Part B is about v2val_1 and prints no v2val_1 figure: the development bar is committed (378383c8, D-1157), so the sealed draw-time rule ceiling file may now be handed back unchanged, as the step 4 note of REQUEST_ROLE_S_V2VAL1_RULE_CEILING_KEPT40 planned.

## Part A: the scale behind the development bar (step NEGATT3_SCORE outputs)

1. Check the digest of your NEGATT3_SCORE output; the printed hash must equal 7b543a8777f8def3c08c903bafc68bd7bdd050d77187198f331fd79f320dbc61 (case ignored), else STOP.

```
certutil -hashfile <USER_HOME>/local/shimmer-roles/S/NEG_ATT3/work/score/SCORE.json SHA256
```

2. Check the digest of the health file passed as `--health` in step NEGATT3_SCORE. The printed hash must equal fbaf57fafce8afc013339ae704defa2a8c61039cf424d2efab40eb84ec655c83 (case ignored) and SCORE.json's `health_sha256` (step 3 prints it), else STOP.

```
certutil -hashfile <USER_HOME>/local/shimmer-roles/_xfer/S_to_lead/NEGATT2/HEALTH_DEV36.json SHA256
```

3. Print the scale values (figures only):

```
py -3.12 -X utf8 -c "import json,sys; s=json.load(open(sys.argv[1],encoding='utf-8')); h=json.load(open(sys.argv[2],encoding='utf-8')); print('health_sha256', s.get('health_sha256')); [print(m, 'S_B1', s['verdicts'].get(m,{}).get('S_B1'), 'S_cloud', s['verdicts'].get(m,{}).get('S_cloud'), 'bar_S', s['verdicts'].get(m,{}).get('bar_S'), 'floor_dev22', (h['measures'].get(m) or {}).get('floor_dev22'), 'ceiling', (h['measures'].get(m) or {}).get('ceiling'), 'healthy', (h['measures'].get(m) or {}).get('healthy')) for m in ('M1','M10','M4','M2','M5')]" <USER_HOME>/local/shimmer-roles/S/NEG_ATT3/work/score/SCORE.json <USER_HOME>/local/shimmer-roles/_xfer/S_to_lead/NEGATT2/HEALTH_DEV36.json
```

## Part B: v2val_1 draw-time rule ceiling, handed back unchanged (no model output, nothing printed)

4. Make the hand-back folder (STOP if it exists already):

```
py -3.12 -c "import os; os.makedirs(r'<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\DEVBAR', exist_ok=False)"
```

5. Say whether the sealed draw-time file exists. Print nothing from it.

```
py -3.12 -c "import os; p=r'<USER_HOME>\local\shimmer-roles\S\sealed_v2val_1\RULE_CEILING_DRAWN80.json'; print('exists', os.path.isfile(p), 'bytes', os.path.getsize(p) if os.path.isfile(p) else 0)"
```

6. Only if step 5 printed `exists True`: its digest, then copy it unchanged (the copy refuses to overwrite). Do not open, print or summarise its content.

```
certutil -hashfile <USER_HOME>/local/shimmer-roles/S/sealed_v2val_1/RULE_CEILING_DRAWN80.json SHA256
```

```
py -3.12 -c "import shutil,os; d=r'<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\DEVBAR\RULE_CEILING_DRAWN80.json'; assert not os.path.exists(d); shutil.copyfile(r'<USER_HOME>\local\shimmer-roles\S\sealed_v2val_1\RULE_CEILING_DRAWN80.json', d); print('copied')"
```

```
certutil -hashfile <USER_HOME>/local/shimmer-roles/_xfer/S_to_lead/DEVBAR/RULE_CEILING_DRAWN80.json SHA256
```

7. Say whether a kept-40 file exists (the KEPT40 step was never sent, so it is expected not to):

```
py -3.12 -c "import os; p=r'<USER_HOME>\local\shimmer-roles\S\sealed_v2val_1\RULE_CEILING_KEPT40.json'; print('exists', os.path.isfile(p))"
```

## Hand-back

8. Write `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\DEVBAR\S_DEVBAR_VALUES.json` with the Write tool (do not overwrite): `result` ("done" or "stop"), `stopped_at_step`, `digests_equal` (steps 1 and 2), `partA_lines` (every line step 3 printed, as printed), `health_sha256`, `drawn80_exists`, `drawn80_sha256_source`, `drawn80_sha256_copy`, `kept40_exists`. Figures and digests only, no item id, label, key or text.

9. Write `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\DEVBAR\S_DEVBAR_VALUES.md` with the Write tool (do not overwrite): the same fields as a short list, nothing more.

STOP. Report only: result, the step you stopped at if any, and the exit codes.

## Notes for the lead

- Filled 12:30 by a lead helper: the health path is NEGATT3_SCORE's `--health` argument (REQUEST_ROLE_S_NEGATT3_SCORE.md line 60), HEALTH_DEV36.json, SHA-256 fbaf57fa (read in _xfer\S_to_lead, keys measures.<M>.floor_dev22, ceiling, healthy present).
- Part B changed from the first draft: no v2val_1 rule ceiling script with a proven `--positions` mode exists that the lead can vouch for. V2VAL1_PLAN item V6 (the ac98178e copy accepting `--set v2val_1`, GEN_API11 sources and `--positions`, proved on a fixture) was never done; no source copy is in the repository or external/, and the 29 Nov scratchpad copy is gone. KEPT40 (plan step 13, section 9 step 6 on the kept 40) is therefore a lead build item before the attempt 4 reading: rebuild the positions mode, prove it on a fixture, send REQUEST_ROLE_S_V2VAL1_RULE_CEILING_KEPT40 with its slots filled (kept positions come from role S's KEPT_IDS files, so the request should let role S compute them, not the lead).
- Part A changes no bar value: bar_S is the scaled midpoint of the two raw figures already recorded.
- Check both DRAWN80 digests equal before reading the copied file; then write its values into the companion record.
