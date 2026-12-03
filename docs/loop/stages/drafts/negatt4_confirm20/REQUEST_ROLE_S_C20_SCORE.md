# REQUEST_ROLE_S_C20_SCORE (lead, 3 Dec 2026; attempt 4 confirmation on 20 items, automatic scores; pass line NEGATT4_CONFIRM20_PASS_LINE_20261203.md; D-1334, D-1335; TO_FILL_DECISION)

DRAFT, not placed. place_c20_score.py copies the C2 pass folders, the smoke gate and the two lead tools into
`_xfer\lead_to_S\gen\C20_SCORE`, fills every marked value, stamps written and answer_by from the clock and cuts this file at
its lead notes. Every path of every command is in double quotes.

written: 2026-12-03 00:00 +0300
answer_by: 2026-12-03 01:00 +0300

You are role S. Step C20_SCORE, unpaid: no API call, no key read by you, no model call, no network. Read ROLE_S.md
first and keep its rules. Do not open, print or copy any card, build, item, prompt, label, key, answer or reply text.
Your answers hold counts, figures, digests, paths and fixed names only.

How to run commands: one command per tool call, one at a time; never join commands with &&, ; or |; no cd; no variable
before a command; no shell wrapper; absolute paths in double quotes; git -C; every command run once, a non-zero exit
recorded with its last line and not retried. Every py command of steps 4, 5, 7, 8, 9, 11 and 12 runs in the foreground
as a single Bash call with timeout 2700000 ms (your start file sets BASH_MAX_TIMEOUT_MS=2700000), never in the
background. If a foreground call itself times out, STOP with "foreground call timed out" and the step, and go to step
15. Do not edit any tool, do not write a script of your own, and do not compute any figure yourself: every number in
your RESULT file is one a tool printed or wrote, copied as it is. Where a command says "the hash step N printed",
type that hash (lower case) in its place.

Label on every line of the RESULT file (pass line): "confirmation on 20 held validation items, after a development fix;
the fix was chosen on dev36, not on these items".

Fixed values:
- C2 commit TO_FILL_C2; the 20 items' digest TO_FILL_IDS_SHA256; scoring set
  `<USER_HOME>\local\shimmer-roles\S\negatt4_confirm\build20\sets\all20` (your C20_BUILD step);
- attempt 4 manifest `<USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3\MANIFEST.json`
  50204faf122bab40d4841421b924284dc02055eb6a954bd7a1fb95bf9efeaa48 (D-1278); attempt 4 smoke go
  b42aa0ea89419cec0dd86a739c745c80b97abba3a0eb64624dc5ca76652d1030; bar NEGATT4_BAR.json
  f8044f9d6c0d0c5e3932836f6d6b5b85c8e7ab7053a206317f0f428a6bb02f9a;
- the attempt 4 scorer, unchanged: nat4_rows.py 11a716b2210720d230110e2926b70d810908f6390196199c7756a7e6c66285f1, nat2_score.py
  7a72817d363c30433fe0af9062f4a9ff8ee120f5e3a8097585fe8f19726bd66d, nat4_budgeted_rows.py
  4b1e356c32eb68429e86c2a16e5bc0af6ea1a354429a15c953c5ee6129984c88, budgeted_score.py
  a668d50f0537263b7c2bba91022fea3425e92639e54b7da8a215ebeb2138fe34, in `_xfer\lead_to_S\gen\NAT4_SCORE_R3\tools`;
  your bound copy `S\trees\NEGATT4\wt` at 87541262;
- this step's delivery `_xfer\lead_to_S\gen\C20_SCORE`: c20_compose.py TO_FILL_COMPOSE_SHA256, c20_paired.py
  TO_FILL_PAIRED_SHA256, SMOKE_GATE.json TO_FILL_SMOKE_GATE_SHA256, COPY_MANIFEST.json TO_FILL_COPY_MANIFEST_SHA256
  (the C2 pass folders under runs\);
- the health count on the 20: v2val1_health.py dc5a632cbde36a4ccd8c13d952e00e3d8e2376949ca4c92fe4d4dfa630b958d6 and
  ndev22_health.py ed55052164635cec5258408bf901d2a7f446f3220d444affb1abba99c7fa7ee4 in `_xfer\lead_to_S\gen\V2VAL1_HEALTH`.

1. Check your two working copies. The first must print 87541262f11a53cb367f3015f8b208c9a64a3968, the third TO_FILL_C2;
the second and the fourth must print nothing. Otherwise STOP.

```
git -C "<USER_HOME>\local\shimmer-roles\S\trees\NEGATT4\wt" rev-parse HEAD
```

```
git -C "<USER_HOME>\local\shimmer-roles\S\trees\NEGATT4\wt" status --porcelain --untracked-files=no
```

```
git -C "<USER_HOME>\local\shimmer-roles\S\trees\C20\wt" rev-parse HEAD
```

```
git -C "<USER_HOME>\local\shimmer-roles\S\trees\C20\wt" status --porcelain --untracked-files=no
```

2. Check the inputs, one command each; each printed hash must equal the value after the arrow in the list below, in
order. Otherwise STOP.

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\C20_SCORE\c20_compose.py" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\C20_SCORE\c20_paired.py" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\C20_SCORE\SMOKE_GATE.json" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\C20_SCORE\COPY_MANIFEST.json" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\C20\C20_HANDBACK.json" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3\MANIFEST.json" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\NEGATT4\SMOKE_GO\smoke_go.json" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_SCORE_R3\tools\nat4_rows.py" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_SCORE_R3\tools\nat2_score.py" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_SCORE_R3\tools\nat4_budgeted_rows.py" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_SCORE_R3\tools\budgeted_score.py" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_SCORE_R3\tools\NEGATT4_BAR.json" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\V2VAL1_HEALTH\v2val1_health.py" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\V2VAL1_HEALTH\ndev22_health.py" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\S\negatt4_confirm\build20\CONFIRM20_KEPT.json" SHA256
```

Expected, in that order: TO_FILL_COMPOSE_SHA256; TO_FILL_PAIRED_SHA256; TO_FILL_SMOKE_GATE_SHA256;
TO_FILL_COPY_MANIFEST_SHA256; TO_FILL_HANDBACK_SHA256; 50204faf122bab40d4841421b924284dc02055eb6a954bd7a1fb95bf9efeaa48;
b42aa0ea89419cec0dd86a739c745c80b97abba3a0eb64624dc5ca76652d1030;
11a716b2210720d230110e2926b70d810908f6390196199c7756a7e6c66285f1;
7a72817d363c30433fe0af9062f4a9ff8ee120f5e3a8097585fe8f19726bd66d;
4b1e356c32eb68429e86c2a16e5bc0af6ea1a354429a15c953c5ee6129984c88;
a668d50f0537263b7c2bba91022fea3425e92639e54b7da8a215ebeb2138fe34;
f8044f9d6c0d0c5e3932836f6d6b5b85c8e7ab7053a206317f0f428a6bb02f9a;
dc5a632cbde36a4ccd8c13d952e00e3d8e2376949ca4c92fe4d4dfa630b958d6;
ed55052164635cec5258408bf901d2a7f446f3220d444affb1abba99c7fa7ee4; TO_FILL_KEPT_SHA256.

3. Make the folders (once each; if one exists, STOP):

```
py -3.12 -c "import os; os.makedirs(r'<USER_HOME>\local\shimmer-roles\S\negatt4_confirm\score20', exist_ok=False)"
```

```
py -3.12 -c "import os; os.makedirs(r'<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\C20_SCORE', exist_ok=False)"
```

4. The health count on the 20 (attempt 1's health script, unchanged, through the v2val_1 wrapper, as for the 40):
exit 0 or 1 both leave the health file (exit 1 says a cross-check against the 40's floors is false, which is expected
on 20 items; record its printed lines); exit 2: STOP.

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\V2VAL1_HEALTH\v2val1_health.py" --set-dir "<USER_HOME>\local\shimmer-roles\S\negatt4_confirm\score20\health_set" --builds "<USER_HOME>\local\shimmer-roles\S\GEN_API11_VAL_A1\work\sets\v2val_1" --builds "<USER_HOME>\local\shimmer-roles\S\GEN_API11_VAL_B1\work\sets\v2val_1" --builds "<USER_HOME>\local\shimmer-roles\S\GEN_API11_VAL_A2\work\sets\v2val_1" --builds "<USER_HOME>\local\shimmer-roles\S\GEN_API11_VAL_B2\work\sets\v2val_1" --builds "<USER_HOME>\local\shimmer-roles\S\GEN_API11_VAL_A3\work\sets\v2val_1" --builds "<USER_HOME>\local\shimmer-roles\S\GEN_API11_VAL_B3\work\sets\v2val_1" --kept-ids "<USER_HOME>\local\shimmer-roles\S\negatt4_confirm\build20\CONFIRM20_KEPT.json" --expect-kept 20 --expect-joined-sha256 TO_FILL_IDS_SHA256 --expect-sorted-sha256 TO_FILL_IDS_SHA256 --floors "<USER_HOME>\local\shimmer-roles\S\sealed_v2val_1\FLOORS_KEPT40.json" --expect-floors-sha256 36e0e1ffa0255190000f5b90c873f2e91894ffad5c1703ec7a7db59ebd2a12fb --dev-health "<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\NEGATT2\HEALTH_DEV36.json" --expect-dev-health-sha256 fbaf57fafce8afc013339ae704defa2a8c61039cf424d2efab40eb84ec655c83 --code "<USER_HOME>\local\shimmer-roles\S\trees\GEN_LABEL2_PILOT\wt" --pilot-builds "<USER_HOME>\local\shimmer-roles\S\GEN_API10_PILOT_STEP1\work\sets\v2pilot_1" --pilot-builds "<USER_HOME>\local\shimmer-roles\S\GEN_API10_PILOT_STEP2\work\sets\v2pilot_1" --pilot-builds "<USER_HOME>\local\shimmer-roles\S\GEN_API10_PILOT_STEP4\work\sets\v2pilot_1" --opus "<USER_HOME>\local\shimmer-roles\S\GEN_LABEL2_PILOT24_COMBINE\work\pilot24_round1_labels_opus.json" --haiku "<USER_HOME>\local\shimmer-roles\S\GEN_LABEL2_PILOT24_COMBINE\work\pilot24_round1_labels_haiku.json" --expect-opus-sha 6d25c4efa21b0c972b38b56afa9917b3dd7d752bb6734d87ab25d6b37dca35df --expect-haiku-sha dc8341ff0be7f237d2a8ee2155d562d3acd0cf5c8e14f20f4f06ae6055d3ec95 --conditional "<USER_HOME>\local\shimmer-roles\S\GEN_LABEL2_PILOT24_B1\work\final_labels.json" --conditional "<USER_HOME>\local\shimmer-roles\S\GEN_LABEL2_PILOT24_B2\work\final_labels.json" --conditional "<USER_HOME>\local\shimmer-roles\S\GEN_LABEL2_PILOT24_B3\work\final_labels.json" --conditional "<USER_HOME>\local\shimmer-roles\S\GEN_LABEL2_PILOT24_B4\work\final_labels.json" --rule-values "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\V2VAL1_HEALTH\RULE_VALUES_V2VAL1.json" --out "<USER_HOME>\local\shimmer-roles\S\negatt4_confirm\score20\HEALTH_C20.json"
```

5. Compose the two manifests (the C2 answers read again at the C2 tree; the stored answers of the 20 from attempt 4's
manifest). Exit 0 written; 2 refused (one line; nothing written, STOP).

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\C20_SCORE\c20_compose.py" make --a4-code "<USER_HOME>\local\shimmer-roles\S\trees\NEGATT4\wt" --c2-code "<USER_HOME>\local\shimmer-roles\S\trees\C20\wt" --c2-commit TO_FILL_C2 --nat4-rows "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_SCORE_R3\tools\nat4_rows.py" --a4-manifest "<USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3\MANIFEST.json" --expect-a4-manifest-sha256 50204faf122bab40d4841421b924284dc02055eb6a954bd7a1fb95bf9efeaa48 --handback "<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\C20\C20_HANDBACK.json" --expect-handback-sha256 TO_FILL_HANDBACK_SHA256 --copy "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\C20_SCORE" --expect-copy-manifest-sha256 TO_FILL_COPY_MANIFEST_SHA256 --set "<USER_HOME>\local\shimmer-roles\S\negatt4_confirm\build20\sets\all20" --expect-ids-sha256 TO_FILL_IDS_SHA256 --smoke-go "<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\NEGATT4\SMOKE_GO\smoke_go.json" --expect-smoke-go-sha256 b42aa0ea89419cec0dd86a739c745c80b97abba3a0eb64624dc5ca76652d1030 --smoke-gate "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\C20_SCORE\SMOKE_GATE.json" --expect-smoke-gate-sha256 TO_FILL_SMOKE_GATE_SHA256 --work "<USER_HOME>\local\shimmer-roles\S\negatt4_confirm\score20\compose"
```

6. Hash the health file and the composed files, one command each:

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\S\negatt4_confirm\score20\HEALTH_C20.json" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\S\negatt4_confirm\score20\compose\MANIFEST_C2.json" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\S\negatt4_confirm\score20\compose\MANIFEST_STORED.json" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\S\negatt4_confirm\score20\compose\SMOKE_GO_C20.json" SHA256
```

7. The reading check first (NEG-READING-A). Its last line must be PASS; otherwise record the lines and go to step 15.

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-roles\S\trees\NEGATT4\wt\tools\neg_reading_att4.py" check
```

8. Score Shimmer C2 (QS composed with the stored B1; QSR, B1 and cloud read from storage). Type the step 6 hashes of
MANIFEST_C2.json, HEALTH_C20.json and SMOKE_GO_C20.json where named. Exit 0 scored; 5 or 2: record and go to step 15.

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_SCORE_R3\tools\nat4_rows.py" score --code "<USER_HOME>\local\shimmer-roles\S\trees\NEGATT4\wt" --set "<USER_HOME>\local\shimmer-roles\S\negatt4_confirm\build20\sets\all20" --manifest "<USER_HOME>\local\shimmer-roles\S\negatt4_confirm\score20\compose\MANIFEST_C2.json" --expect-manifest-sha256 MANIFEST_C2_SHA --health "<USER_HOME>\local\shimmer-roles\S\negatt4_confirm\score20\HEALTH_C20.json" --expect-health-sha256 HEALTH_SHA --expect-ids-sha256 TO_FILL_IDS_SHA256 --items 20 --smoke-go "<USER_HOME>\local\shimmer-roles\S\negatt4_confirm\score20\compose\SMOKE_GO_C20.json" --expect-smoke-go-sha256 SMOKE_GO_SHA --bar "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_SCORE_R3\tools\NEGATT4_BAR.json" --expect-bar-sha256 f8044f9d6c0d0c5e3932836f6d6b5b85c8e7ab7053a206317f0f428a6bb02f9a --cloud-cut none --line read-time --work "<USER_HOME>\local\shimmer-roles\S\negatt4_confirm\score20\c2\work" --out "<USER_HOME>\local\shimmer-roles\S\negatt4_confirm\score20\c2\SCORE_C2.json" --rows-out "<USER_HOME>\local\shimmer-roles\S\negatt4_confirm\score20\c2\ROWS_C2.jsonl"
```

9. Score the stored attempt 4 QS on the same 20 (the same command with the stored manifest):

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_SCORE_R3\tools\nat4_rows.py" score --code "<USER_HOME>\local\shimmer-roles\S\trees\NEGATT4\wt" --set "<USER_HOME>\local\shimmer-roles\S\negatt4_confirm\build20\sets\all20" --manifest "<USER_HOME>\local\shimmer-roles\S\negatt4_confirm\score20\compose\MANIFEST_STORED.json" --expect-manifest-sha256 MANIFEST_STORED_SHA --health "<USER_HOME>\local\shimmer-roles\S\negatt4_confirm\score20\HEALTH_C20.json" --expect-health-sha256 HEALTH_SHA --expect-ids-sha256 TO_FILL_IDS_SHA256 --items 20 --smoke-go "<USER_HOME>\local\shimmer-roles\S\negatt4_confirm\score20\compose\SMOKE_GO_C20.json" --expect-smoke-go-sha256 SMOKE_GO_SHA --bar "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_SCORE_R3\tools\NEGATT4_BAR.json" --expect-bar-sha256 f8044f9d6c0d0c5e3932836f6d6b5b85c8e7ab7053a206317f0f428a6bb02f9a --cloud-cut none --line read-time --work "<USER_HOME>\local\shimmer-roles\S\negatt4_confirm\score20\stored\work" --out "<USER_HOME>\local\shimmer-roles\S\negatt4_confirm\score20\stored\SCORE_STORED.json" --rows-out "<USER_HOME>\local\shimmer-roles\S\negatt4_confirm\score20\stored\ROWS_STORED.jsonl"
```

10. Hash the score outputs and each run's QS answers, one command each:

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\S\negatt4_confirm\score20\c2\SCORE_C2.json" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\S\negatt4_confirm\score20\c2\ROWS_C2.jsonl" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\S\negatt4_confirm\score20\c2\work\QS\local_answers.json" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\S\negatt4_confirm\score20\stored\SCORE_STORED.json" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\S\negatt4_confirm\score20\stored\ROWS_STORED.jsonl" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\S\negatt4_confirm\score20\stored\work\QS\local_answers.json" SHA256
```

11. Budgeted rows and scores (rule 21, information beside the paired BA), both runs; no escalation batch. Type the
step 10 rows hashes where named.

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_SCORE_R3\tools\nat4_budgeted_rows.py" rows --rows "<USER_HOME>\local\shimmer-roles\S\negatt4_confirm\score20\c2\ROWS_C2.jsonl" --expect-rows-sha256 ROWS_C2_SHA --out "<USER_HOME>\local\shimmer-roles\S\negatt4_confirm\score20\c2\HEADLINE.jsonl" --out-all "<USER_HOME>\local\shimmer-roles\S\negatt4_confirm\score20\c2\ALL_INFO.jsonl"
```

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_SCORE_R3\tools\budgeted_score.py" score --rows "<USER_HOME>\local\shimmer-roles\S\negatt4_confirm\score20\c2\HEADLINE.jsonl" --seed 20261202 --out "<USER_HOME>\local\shimmer-roles\S\negatt4_confirm\score20\c2\BUDGETED_C2.json"
```

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_SCORE_R3\tools\nat4_budgeted_rows.py" rows --rows "<USER_HOME>\local\shimmer-roles\S\negatt4_confirm\score20\stored\ROWS_STORED.jsonl" --expect-rows-sha256 ROWS_STORED_SHA --out "<USER_HOME>\local\shimmer-roles\S\negatt4_confirm\score20\stored\HEADLINE.jsonl" --out-all "<USER_HOME>\local\shimmer-roles\S\negatt4_confirm\score20\stored\ALL_INFO.jsonl"
```

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_SCORE_R3\tools\budgeted_score.py" score --rows "<USER_HOME>\local\shimmer-roles\S\negatt4_confirm\score20\stored\HEADLINE.jsonl" --seed 20261202 --out "<USER_HOME>\local\shimmer-roles\S\negatt4_confirm\score20\stored\BUDGETED_STORED.json"
```

12. The paired differences (Shimmer C2 minus stored QS; paired BCa, 10,000 resamples, seed 20261203). The eight
digests after --expect are, in order: the six step 10 hashes, then
11a716b2210720d230110e2926b70d810908f6390196199c7756a7e6c66285f1 and
7a72817d363c30433fe0af9062f4a9ff8ee120f5e3a8097585fe8f19726bd66d. Exit 0 written; 2 refused (record and go to step 13).

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\C20_SCORE\c20_paired.py" --code "<USER_HOME>\local\shimmer-roles\S\trees\NEGATT4\wt" --nat4-rows "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_SCORE_R3\tools\nat4_rows.py" --set "<USER_HOME>\local\shimmer-roles\S\negatt4_confirm\build20\sets\all20" --expect-ids-sha256 TO_FILL_IDS_SHA256 --c2-work "<USER_HOME>\local\shimmer-roles\S\negatt4_confirm\score20\c2\work" --c2-score "<USER_HOME>\local\shimmer-roles\S\negatt4_confirm\score20\c2\SCORE_C2.json" --c2-rows "<USER_HOME>\local\shimmer-roles\S\negatt4_confirm\score20\c2\ROWS_C2.jsonl" --stored-work "<USER_HOME>\local\shimmer-roles\S\negatt4_confirm\score20\stored\work" --stored-score "<USER_HOME>\local\shimmer-roles\S\negatt4_confirm\score20\stored\SCORE_STORED.json" --stored-rows "<USER_HOME>\local\shimmer-roles\S\negatt4_confirm\score20\stored\ROWS_STORED.jsonl" --out "<USER_HOME>\local\shimmer-roles\S\negatt4_confirm\score20\PAIRED.json" --resamples 10000 --seed 20261203 --expect SCORE_C2_SHA ROWS_C2_SHA QS_C2_SHA SCORE_STORED_SHA ROWS_STORED_SHA QS_STORED_SHA 11a716b2210720d230110e2926b70d810908f6390196199c7756a7e6c66285f1 7a72817d363c30433fe0af9062f4a9ff8ee120f5e3a8097585fe8f19726bd66d
```

13. Copy byte for byte into `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\C20_SCORE\` (do not overwrite), each
only if it exists: SCORE_C2.json, SCORE_STORED.json, BUDGETED_C2.json, BUDGETED_STORED.json, PAIRED.json,
compose\COMPOSE.json and HEALTH_C20.json (counts and figures only, as their tools write them). One
`py -3.12 -c "import shutil; shutil.copyfile(r'SRC', r'DST')"` per file. Never copy a rows file, a manifest, an answers
file, a work folder or the scoring set. Hash each copy with certutil.

14. Write `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\C20_SCORE\RESULT_C20_SCORE.md` with the Write tool (do
not overwrite). Every number is copied from a printed line or from the copied files; no item id, label, key or text.
In this order, every line carrying the label above:
  a. The code gate line: "code gate on 87541262: failing set is the 11 recorded reds plus 292, 339, 395, 530 (gate
     failed)". The C2 tree's gate line: "C2 ce57a0e1: development step, check 847 PASS (D-1338)".
  b. The reading check: step 7's last line and the "reading check PASS (n cases)" line of steps 8 and 9.
  c. Step 8's printed lines (Shimmer C2), then step 9's (stored attempt 4 QS), each as printed, arm names: "B1 (bare
     model, stored)", "Shimmer C2" for QS in step 8 and "QS attempt 4 (stored)" for QS in step 9, "QSR attempt 4
     (stored, not run)", "cloud reference (stored)", and the pipeline-alone line with its printed label.
  d. Step 11's budgeted lines per run (BA, coverage, selective accuracy, escalation rate, strict accuracy, effective
     reliability, format failure rate), "BA never sets a verdict".
  e. Step 12's printed lines (the paired differences with their intervals), and "indicator only: n is 20, no
     significance claim".
  f. Integrity: PAIRED.json's c2_items_without_reply, and step 5's "missing" count.
  g. Health: step 4's exit code and printed lines.

15. Check the two working copies again (the commands of step 1, the same output).

16. Write `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\C20_SCORE\S_C20_SCORE.json` with the Write tool (do not
overwrite): `result` ("done" or "stop"), `stopped_at_step`, `copies_head_equal`, `copies_clean`, `digests_equal` (step
2, true or false each), the exit code and every printed line of steps 4, 5, 7, 8, 9, 11 and 12, the hashes of steps 6
and 10, and the after-check of step 15. Nothing else: no item id, label, key or text.

17. Last, write `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\C20_SCORE\C20_SCORE_DONE.json`: `status` "DONE" (or
"STOP" with the step) and `files`: each file in the C20_SCORE hand-back folder with the certutil SHA-256 you take of it
now, one certutil command each.

Never, in this step: call an API or a model; run any command twice or with other flags; drop, skip or leave unscored
any arm, item or row (rule 20: a missing or unreadable answer counts wrong); open or print a reply, prompt, key, label
or item text; overwrite any file; edit a tool or write a script.

STOP. Report only: result, the step you stopped at if any, and the exit codes of steps 4, 5, 8, 9 and 12.

## Notes for the lead

- Arm: QS (D-1150), system_advice with C2's config composed with attempt 4's stored B1 answers; QSR is not run (its
  stored attempt 4 answers fill the QSR slot as information, so nat4_rows runs on its usual four arms).
- The stand-in prompts route (c20_compose.py's docstring): the bound tree refuses a C2 prompts file, so each C2 reply is
  composed under attempt 4's own QS prompts file of the same item; the composer refuses unless the two items are the
  same JSON. This needs the lead's decision line before any C2 result is read (LAUNCH_STEPS step 11).
- The readers (rule 30, criteria a to e: two blind Opus, a third on disagreements, majority of three) are a separate
  step with C2's reader route, on Shimmer C2 and stored attempt 4 QS.
