# REQUEST_ROLE_S_NEGATT4_SCORE_R3B (lead, 3 Dec 2026; negotiation attempt 4 scoring, Part B rerun only; prereg docs/loop/stages/NEG_DEV_ATTEMPT4_PREREG.md FINAL 3694741e (D-1221); D-1274, D-1278)

R3b (lead helper, 2026-12-03 03:01 +0300): Part B R3 stopped at step 5 because nat4_rows.py score was run in the background and killed at the session's 10-minute background limit (no score file written; Result 02:59), so this Part B reruns once more on Part A R3's manifests (D-1278, kept and read at their R3 paths), writing only to new R3b folders and files, with every long step in the foreground; Part B R3's folders are never read, reused or deleted.

DRAFT, not placed. Made by make_r3b.py from the R3 draft (2a2b7d15) Part B: renames of every folder and file Part B writes, the stay-where-they-are sentence of step 13, and the foreground rule (how-to paragraph, steps 5 and 11).

## Lead notes (not part of the request)

- Place: `py -3.12 -X utf8 <scratchpad>\place_nat4_score_r3b.py --part B --manifest-sha256 50204faf122bab40d4841421b924284dc02055eb6a954bd7a1fb95bf9efeaa48 --smoke-manifest-sha256 3bd878b35ee940a74f0db7229c870a35fa43d5c233fcc643734fb2684320edca --decision D-1278` (dry run first), writes `lead_to_S\REQUEST_ROLE_S_NEGATT4_SCORE_B_R3B.md`.
- Start: `start_s_negatt4_score_b_r3b.cmd` from write_nat4_score_r3b_start.py (effort medium, BASH_MAX_TIMEOUT_MS 2700000), allow-listed, role_start_check PASS, started through role_starter.py.
- After: read S_NAT4_SCORE_R3B.json, NAT4_SCORE_R3B_DONE.json and RESULT_NEGATT4_SCORE_R3B.md in `S_to_lead\NEGATT4\SCORE_R3B` (figures and counts only), then steps 9 of the R3 draft's lead notes.

=== CUT: Part B starts here (written to lead_to_S\REQUEST_ROLE_S_NEGATT4_SCORE_B_R3B.md) ===

# REQUEST_ROLE_S_NEGATT4_SCORE_B_R3B (lead, 2 Dec 2026; negotiation attempt 4 scoring, prereg docs/loop/stages/NEG_DEV_ATTEMPT4_PREREG.md FINAL 3694741e (D-1221) B5, B7, B8; RULES_20261201.md rules 13, 19, 20, 21; fetch snapshot TO_FILL_SNAPSHOT_DECISION)

written: TO_FILL_WRITTEN
answer_by: TO_FILL_ANSWER_BY

You are role S. Step NEGATT4_SCORE_B_R3B, unpaid: no API call, no key read by you, no model call, no network. Read
ROLE_S.md first and keep its rules. Do not open, print or copy any card, build, item, prompt, label, key, answer or
reply text. Your answers hold counts, figures, digests, paths and fixed names only; item and row ids appear only in
PANEL_BATCH.jsonl (step 13), the blind escalation batch rule 21 sends to Seckin.

How to run commands: as in your NEGATT4_SCORE_A_R3 step (one command per tool call, no joining, no cd, no variable
prefix, no shell wrapper, absolute paths, git -C, run once, a non-zero exit recorded with its last line and not
retried). Every py command of steps 4, 5 and 7 to 11 runs in the foreground as a single Bash call with timeout
2700000 ms (your start file sets BASH_MAX_TIMEOUT_MS=2700000), never in the background: no run_in_background, no
trailing &. If the foreground call itself times out, STOP: record "foreground call timed out" with the step number,
run no further scoring step, and go to step 15 (hand back with result "stop"). Do not edit any tool, do not write a script of your own, and do not compute any figure yourself: every
number in your RESULT file is a number a tool printed or wrote, copied as it is.

Purpose: one number per arm (B1; Shimmer (quote-checked), QS; Shimmer (quote-checked) plus retrieval, QSR; cloud
reference) on the 40 v2val_1 items at full coverage, every unanswered row counted wrong (rule 20), each figure with
its gate lines beside it; rule 21's budgeted figures under the one shared "not sure" form; the capped blind escalation
batch; and the smoke's 4 items on their own line. nat4_rows.py runs the NEG-READING-A check first and stops (exit 5)
before any input is read if the known sample does not read right; the explicit check in step 4 runs it once more
before anything else.

Fixed values (prereg B3, B6, B7, B8; DECISIONS D-1221, D-1226, D-1227):
- set S\NEG_ATT4\build\sets\val40, 40 items, id digest 7a78c82d6cf5d8100e6b4e65e584e27649f0f84bc79cb728884ef17f76eea75c;
- health HEALTH_VAL40.json a3d06032b06890ffb62b59c757a9f5db3d07bf55c11238f6d64e171a77836677;
- bar NEGATT4_BAR.json f8044f9d6c0d0c5e3932836f6d6b5b85c8e7ab7053a206317f0f428a6bb02f9a;
- smoke go smoke_go.json b42aa0ea89419cec0dd86a739c745c80b97abba3a0eb64624dc5ca76652d1030 (all four arms go);
- manifest (fetch snapshot) TO_FILL_MANIFEST_SHA256, smoke manifest TO_FILL_SMOKE_MANIFEST_SHA256 (DECISIONS
  TO_FILL_SNAPSHOT_DECISION);
- cloud cut: none (40 of 40, D-1227); seed 20261202; line: read-time.

1. Check your bound working copy: the two commands of your NEGATT4_SCORE_A_R3 step 1 (the same expected output).
Otherwise STOP.

2. Check the inputs, one command each; each printed hash must equal the value after the arrow (case ignored).
Otherwise STOP.

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3\MANIFEST.json" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3\SMOKE_MANIFEST.json" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\DEVBAR\HEALTH_VAL40.json" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\NEGATT2\HEALTH_DEV36.json" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\NEGATT4\SMOKE_GO\smoke_go.json" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_SCORE_R3\tools\NEGATT4_BAR.json" SHA256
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

Expected, in that order: MANIFEST.json -> TO_FILL_MANIFEST_SHA256; SMOKE_MANIFEST.json ->
TO_FILL_SMOKE_MANIFEST_SHA256; HEALTH_VAL40.json -> a3d06032b06890ffb62b59c757a9f5db3d07bf55c11238f6d64e171a77836677;
HEALTH_DEV36.json -> fbaf57fafce8afc013339ae704defa2a8c61039cf424d2efab40eb84ec655c83; smoke_go.json ->
b42aa0ea89419cec0dd86a739c745c80b97abba3a0eb64624dc5ca76652d1030; NEGATT4_BAR.json ->
f8044f9d6c0d0c5e3932836f6d6b5b85c8e7ab7053a206317f0f428a6bb02f9a; nat4_rows.py ->
11a716b2210720d230110e2926b70d810908f6390196199c7756a7e6c66285f1; nat2_score.py ->
7a72817d363c30433fe0af9062f4a9ff8ee120f5e3a8097585fe8f19726bd66d; nat4_budgeted_rows.py ->
4b1e356c32eb68429e86c2a16e5bc0af6ea1a354429a15c953c5ee6129984c88; budgeted_score.py ->
a668d50f0537263b7c2bba91022fea3425e92639e54b7da8a215ebeb2138fe34.

3. Make the folders (once each; if one exists, STOP):

```
py -3.12 -c "import os; os.makedirs(r'<USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3b\headline', exist_ok=False)"
```

```
py -3.12 -c "import os; os.makedirs(r'<USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3b\smoke', exist_ok=False)"
```

```
py -3.12 -c "import os; os.makedirs(r'<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\NEGATT4\SCORE_R3B', exist_ok=False)"
```

4. The reading check first (NEG-READING-A; prereg B7 item 1 (1)): the shipped neg_reading_check cases plus the
attempt 4 "not sure" and quote-gate rows on the pinned known sample. Its last line must be PASS. Any other result:
record the printed lines, write no figure, and go to step 15 (no scoring runs after a failed reading check).

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\S\trees\NEGATT4\wt\tools\neg_reading_att4.py check
```

5. Score the headline (read-time line). Exit 0 scored; 5 the reading check refused; 2 an input refused (nothing
written). Record the exit code and every printed line exactly as printed (counts and figures only). On exit 5 or 2 go
to step 15. This is the long step: run it in the foreground as a single Bash call with timeout 2700000 ms, never in
the background; if the foreground call itself times out, STOP with that reason (go to step 15).

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_SCORE_R3\tools\nat4_rows.py score --code <USER_HOME>\local\shimmer-roles\S\trees\NEGATT4\wt --set <USER_HOME>\local\shimmer-roles\S\NEG_ATT4\build\sets\val40 --manifest <USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3\MANIFEST.json --expect-manifest-sha256 TO_FILL_MANIFEST_SHA256 --health <USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\DEVBAR\HEALTH_VAL40.json --expect-health-sha256 a3d06032b06890ffb62b59c757a9f5db3d07bf55c11238f6d64e171a77836677 --expect-ids-sha256 7a78c82d6cf5d8100e6b4e65e584e27649f0f84bc79cb728884ef17f76eea75c --items 40 --smoke-go <USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\NEGATT4\SMOKE_GO\smoke_go.json --expect-smoke-go-sha256 b42aa0ea89419cec0dd86a739c745c80b97abba3a0eb64624dc5ca76652d1030 --bar <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_SCORE_R3\tools\NEGATT4_BAR.json --expect-bar-sha256 f8044f9d6c0d0c5e3932836f6d6b5b85c8e7ab7053a206317f0f428a6bb02f9a --cloud-cut none --line read-time --work <USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3b\headline\work --out <USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3b\headline\SCORE_HEADLINE.json --rows-out <USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3b\headline\ROWS_HEADLINE.jsonl
```

6. Hash the two outputs:

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3b\headline\SCORE_HEADLINE.json" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3b\headline\ROWS_HEADLINE.jsonl" SHA256
```

7. Rows for rule 21. In the command, replace ROWS_SHA with the ROWS_HEADLINE.jsonl hash step 6 printed (lower case).
It must exit 0; else record and go to step 11.

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_SCORE_R3\tools\nat4_budgeted_rows.py rows --rows <USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3b\headline\ROWS_HEADLINE.jsonl --expect-rows-sha256 ROWS_SHA --out <USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3b\headline\HEADLINE.jsonl --out-all <USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3b\headline\ALL_INFO.jsonl
```

8. Budgeted scores, headline groups (negatt4-M1, negatt4-M4, negatt4-M10, each per arm), with the seeded escalation
draw. Record the exit code and every printed line.

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_SCORE_R3\tools\budgeted_score.py score --rows <USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3b\headline\HEADLINE.jsonl --seed 20261202 --batch-out <USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3b\headline\BATCH.jsonl --key-out <USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3b\headline\KEY.private.json --out <USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3b\headline\BUDGETED_HEADLINE.json
```

9. Budgeted scores, the pooled group negatt4-all, information only (no batch, no key; never sent to anyone):

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_SCORE_R3\tools\budgeted_score.py score --rows <USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3b\headline\ALL_INFO.jsonl --seed 20261202 --out <USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3b\headline\BUDGETED_ALL_INFO.json
```

10. Cap the escalation batch at 30 rows per arm in total over the three groups (B7 item 5), into the hand-back
folder. It must exit 0; record its printed counts.

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_SCORE_R3\tools\nat4_budgeted_rows.py cap-batch --batch <USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3b\headline\BATCH.jsonl --key <USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3b\headline\KEY.private.json --seed 20261202 --max-per-arm 30 --out <USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\NEGATT4\SCORE_R3B\PANEL_BATCH.jsonl
```

11. Score the smoke line: the smoke's 4 v2dev_1 items on their own line, never in the headline (prereg B3 item 2, B6
items 2 and 3, rule 20). The tool labels it "the read-time line"; in your RESULT file it is headed "Smoke line (4
v2dev_1 items, mechanical rehearsal, not the headline, no verdict)". Record the exit code and every printed line.
Run it in the foreground as a single Bash call with timeout 2700000 ms, never in the background; if the foreground
call itself times out, STOP with that reason (go to step 15).

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_SCORE_R3\tools\nat4_rows.py score --code <USER_HOME>\local\shimmer-roles\S\trees\NEGATT4\wt --set <USER_HOME>\local\shimmer-roles\S\NEG_ATT4\build\sets\smoke --manifest <USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3\SMOKE_MANIFEST.json --expect-manifest-sha256 TO_FILL_SMOKE_MANIFEST_SHA256 --health <USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\NEGATT2\HEALTH_DEV36.json --expect-health-sha256 fbaf57fafce8afc013339ae704defa2a8c61039cf424d2efab40eb84ec655c83 --expect-ids-sha256 7a3a20caafa4f521d1977380378ca8704ef2d489596f7ef3a2823670d66beede --items 4 --smoke-go <USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\NEGATT4\SMOKE_GO\smoke_go.json --expect-smoke-go-sha256 b42aa0ea89419cec0dd86a739c745c80b97abba3a0eb64624dc5ca76652d1030 --bar <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_SCORE_R3\tools\NEGATT4_BAR.json --expect-bar-sha256 f8044f9d6c0d0c5e3932836f6d6b5b85c8e7ab7053a206317f0f428a6bb02f9a --cloud-cut none --line read-time --work <USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3b\smoke\work --out <USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3b\smoke\SCORE_SMOKE.json --rows-out <USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3b\smoke\ROWS_SMOKE.jsonl
```

12. Hash the outputs that exist (one command each; record "absent" for a file that does not exist):

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3b\headline\HEADLINE.jsonl" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3b\headline\BUDGETED_HEADLINE.json" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3b\headline\BUDGETED_ALL_INFO.json" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3b\headline\BATCH.jsonl" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\NEGATT4\SCORE_R3B\PANEL_BATCH.jsonl" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3b\smoke\SCORE_SMOKE.json" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\S\NEG_ATT4\score_r3b\smoke\ROWS_SMOKE.jsonl" SHA256
```

13. Copy byte for byte into `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\NEGATT4\SCORE_R3B\` (do not overwrite),
each only if it exists: SCORE_HEADLINE.json, BUDGETED_HEADLINE.json, BUDGETED_ALL_INFO.json, SCORE_SMOKE.json (these
hold counts and figures only, as their tools write them). Use one `py -3.12 -c "import shutil; shutil.copyfile(r'SRC', r'DST')"`
per file. Never copy ROWS_HEADLINE.jsonl, ROWS_SMOKE.jsonl, HEADLINE.jsonl, ALL_INFO.jsonl, BATCH.jsonl,
KEY.private.json, the manifests, the answers files or any work folder: they stay where they are (S\NEG_ATT4\score_r3b,
and the manifests in S\NEG_ATT4\score_r3). PANEL_BATCH.jsonl is already in SCORE_R3B (step 10). Hash each copy with certutil; each must equal its step 6 or step 12 hash.

14. Write `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\NEGATT4\SCORE_R3B\RESULT_NEGATT4_SCORE_R3B.md` with the Write
tool (do not overwrite). Every number in it is copied from a printed line or from SCORE_HEADLINE.json,
BUDGETED_HEADLINE.json or SCORE_SMOKE.json; no item id, label, key or text. In this order:

  a. The heading, word for word (prereg B7 item 8): "Negotiation attempt 4, v2val_1 (40 items): the beta's final
     negotiation measurement (Seckin 12:17, G-20261202-1218; D-1155). Negotiation is the main measure; the public
     benchmarks are a no-harm check. Shimmer (quote-checked): selected on these test sets (D-1150)."
  b. The code gate line, word for word (prereg B12, D-1221): "code gate on 87541262: failing set is the 11 recorded
     reds plus 292, 339, 395, 530 (gate failed)". It stands beside every figure of this file.
  c. The reading check: step 4's last line and nat4_rows.py's "reading check PASS (n cases)" line.
  d. The headline figures (rule 20, full coverage, every unanswered row wrong): every line step 5 printed, as printed,
     in its order. Under each figure line, directly below it, copy the gate line of each arm named in that line (the
     `<arm> gate: ...` lines step 5 printed at its end) and the code gate line of b. Arm names in this file: "B1 (bare
     model)", "Shimmer (quote-checked)" for QS, "Shimmer (quote-checked) plus retrieval" for QSR (indicator only,
     second arm), "cloud reference" (descriptive only), and the pipeline-alone line with its printed label "not a
     Shimmer claim".
  e. Beside every QS and QSR figure: the took-B1 and agree lines step 5 printed, the line "selected on these test sets
     (D-1150)", and the alpha line (rule 19, D-891, seen items, strict; scorer figures, not BA): "alpha: M1 0.987
     [0.964, 0.998]; M4 0.429 [0.344, 0.533]; M10 0.473 [0.403, 0.561]; RL none. Below the alpha line is not enough.
     Comparisons with alpha are across sets." Beside every RL figure: "RL unhealthy on this set (HEALTH_VAL40)". Beside
     every scaled M1 figure: "M1 ceiling carried from the pilot (section 2.2)".
  f. The bar reading lines step 5 printed (QS the only claim verdict; QSR "indicator only, second arm"), each verdict
     word as printed, with " (gate failed)" where the tool printed it.
  g. Rule 21, per arm and group (negatt4-M1, negatt4-M4, negatt4-M10): BA, coverage, selective accuracy, escalation
     rate, strict accuracy, effective reliability, format failure rate with "at allowance" apart, and BA at budgets
     0, 5 and 10 percent, as step 8 printed them or BUDGETED_HEADLINE.json holds them. Under each arm's rows: its gate
     line and the code gate line. The line "One declared not-sure form for every arm (B7 item 10, D-1200): the same
     instruction sentence, the label value \"not sure\", read as A only through budgeted_score.NOT_SURE_FORMS." If any
     printed line says an arm could not take that form, write beside that arm's budgeted figures "arms not under
     equal conditions" and "not the main comparison". The line "BA never sets a verdict (B7 item 2)." The line "Team:
     not computed; it waits for Seckin's answers to the blind batch (rule 21, B7 item 5); never the model's own score."
     The pooled negatt4-all figures from step 9 under the heading "information only, not the headline".
  h. Empty answers (EMPTY-TAG-A, "boş"): per arm, the counts of each reason in the `rows` lines step 5 printed
     (correct, wrong, abstain, empty, refused, unparsed, missing, outside_label_set, at_allowance), the empty count
     written as "empty (boş) <n>", and refused (a piece the system withheld) on its own line apart from plain empty.
     The listing by item id is ROWS_HEADLINE.jsonl in your S\NEG_ATT4\score_r3b\headline folder (reason "empty"); write its
     path and SHA-256, never its ids. The next validation or pilot reads it again (`--recheck`).
  i. The escalation batch: the number of rows in PANEL_BATCH.jsonl per arm as step 10 printed, and its SHA-256.
  j. The late line: "not finished at this snapshot: <n>" from step 5's first line. If n is not 0, the line "those
     items are read later on their own line (rule 13)".
  k. The smoke line under the heading of step 11, every line step 11 printed, each with its gate lines and the code
     gate line as in d, and the line "smoke rows are not in any headline figure; the bar reading here is not a
     verdict".

15. Check the bound working copy again: the two commands of step 1 (the same expected output).

16. Write `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\NEGATT4\SCORE_R3B\S_NAT4_SCORE_R3B.json` with the Write tool (do
not overwrite): `result` ("done" or "stop"), `stopped_at_step`, `copy_head_equals`, `copy_clean`, `digests_equal`
(step 2, true or false each, in order), `reading_check_last_line`, and for steps 5, 7, 8, 9, 10 and 11 the exit code
and every printed line, the hashes of steps 6 and 12, `rows_listing_path` (ROWS_HEADLINE.jsonl's full path) and the
after-check of step 15. Nothing else: no item id, label, key or text.

17. Last, write `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\NEGATT4\SCORE_R3B\NAT4_SCORE_R3B_DONE.json`: `status`
"DONE" (or "STOP" with the step), and `files`: for each file in the SCORE folder (RESULT_NEGATT4_SCORE_R3B.md,
S_NAT4_SCORE_R3B.json, SCORE_HEADLINE.json, BUDGETED_HEADLINE.json, BUDGETED_ALL_INFO.json, PANEL_BATCH.jsonl,
SCORE_SMOKE.json) its name and the certutil SHA-256 you take of it now, one certutil command each.

Never, in this step: call an API or a model; run any command twice or with other flags; rescore with another
`--line`, `--cloud-cut`, seed or set; drop, skip or leave unscored any arm, item or row (rule 20: every arm gets a
number; a gate result stands beside a figure, never in its place); call a figure "not read", "no score" or "puansız";
label any escalation row yourself or ask a model to (no AI panel for attempt 4, B7 item 5); open or print a reply,
prompt, key, label or item text; copy a rows file, a key file, a manifest or an answers file to S_to_lead; overwrite
any file; edit a tool or write a script.

STOP. Report only: result, the step you stopped at if any, the exit codes of steps 4, 5, 8 and 11, and the
"not finished at this snapshot" count.
