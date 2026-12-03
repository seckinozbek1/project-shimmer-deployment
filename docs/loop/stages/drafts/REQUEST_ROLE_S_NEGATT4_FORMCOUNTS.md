# REQUEST_ROLE_S_NEGATT4_FORMCOUNTS (lead, 2 Dec 2026; negotiation attempt 4, plan docs/loop/stages/drafts/NEG_ATTEMPT4_PLAN_20261202.md section 1 and step 2, D-1147; attempt 3 chunk replies readable under rule 20, D-1143)

written: 2026-12-02 11:55 +0300
answer_by: 2026-12-02 12:40 +0300

You are role S. Step NEGATT4_FORMCOUNTS, unpaid: no API call, no key read, no model call, no network. Read ROLE_S.md first and keep its rules. Run each command exactly as written, one at a time (no cd, no variable prefix, no date command, no pipe, no command shell wrapper such as cmd /c). Every command is run once. Do not open, print or copy any card, build, key, prompt, reply, answer or per-item text. Your hand-back holds counts, shares, digests and fixed names only: no item id.

Purpose: before attempt 4 changes anything, find from counts only why the bare model (B1) leaves proposal ids out of its advice replies (no_piece). `<USER_HOME>/local/shimmer-roles/_xfer/lead_to_S/gen/NEGATT4/nat4_formcounts.py` reads answers files that tools/reread_replies.py advisor wrote (every field read by tools/answer_form.py) against the prompts file of the same items, and counts per part and group: (a) replies, ids asked, entries read; (b) replies missing at least one id and the items holding them; (c) missing ids at the end of the proposal order against inside it, and the first missing position by quarter; (d) drops by field and reason and the several-objects note; (e) for local passes, replies at and near the allowance and the largest token count (nat3_step0.py beside it, unchanged, its `allowance` function, with the producer's tokenizer from the local cache). It prints one reading per group by rule (C1 omission, C2 or C3 proposals drops, C4 several objects, C5 at allowance). Counts only; it writes one JSON.

Evidence used, and where it is:
- Attempt 1 (22 items, B1 and cloud): already yours: `S/NEG_DEV22/work/score/b1_answers.json` and `cloud_answers.json`; prompts `_xfer/lead_to_S/ndev22_ev/dev22_b1/NR_dev22_b1_prompts.json` (B1) and `_xfer/S_to_lead/GEN_API7_PILOT/NEG_DEV22/prompts_cloud.json` (cloud); B1 pass `_xfer/lead_to_S/ndev22_ev/dev22_b1/pass`.
- Attempt 2 (smoke only, 4 items, B1 and Shimmer; its chunks and cloud never ran): already yours: `S/NEG_ATT2/work/smoke_cov/smoke_answers.json`; prompts `_xfer/S_to_lead/NEGATT2/NAT2_smoke_prompts.json`; pass `_xfer/lead_to_S/negatt2_ev/smoke/pass`.
- Attempt 3 smoke (4 items): already yours: `S/NEG_ATT3/work/smoke_cov_r2/smoke_answers.json`; prompts `_xfer/S_to_lead/NEGATT3/NAT3_smoke_prompts.json`; pass `_xfer/lead_to_S/negatt3_ev/smoke/pass`.
- Attempt 3 chunks c3 to c6 (26 items): pass folders handed over by the lead in `_xfer/lead_to_S/negatt3_ev/<c3|c4|c5|c6>/pass`; read again in step 4 below (c1 and c2 have no replies). Rule 20 (D-1143) overrules attempt 3's A4 (iv), so these replies may be read.
- Attempt 3 cloud (smoke 4, chunks 32): your own texts `S/NEG_ATT3/cloud/smoke/run_20261202_111308/texts.json` and `S/NEG_ATT3/cloud/chunks/run_20261202_111635/texts.json`; read again in step 5.

1. Check the working copy. The first must print exactly `2a23674dce440d46070866756600db45915a0005`; the second nothing at all. Any other result: STOP.

```
git -C <USER_HOME>/local/shimmer-roles/S/trees/GEN_LABEL2_PILOT/wt rev-parse HEAD
git -C <USER_HOME>/local/shimmer-roles/S/trees/GEN_LABEL2_PILOT/wt status --porcelain --untracked-files=all
```

2. Check the digests, one command each; each printed hash must equal the value given after the block, in order (case ignored). Any difference or a missing file: STOP.

```
certutil -hashfile <USER_HOME>/local/shimmer-roles/_xfer/lead_to_S/gen/NEGATT4/nat4_formcounts.py SHA256
certutil -hashfile <USER_HOME>/local/shimmer-roles/_xfer/lead_to_S/gen/NEGATT4/nat3_step0.py SHA256
certutil -hashfile <USER_HOME>/local/shimmer-roles/_xfer/lead_to_S/ndev22_ev/dev22_b1/NR_dev22_b1_prompts.json SHA256
certutil -hashfile <USER_HOME>/local/shimmer-roles/_xfer/S_to_lead/GEN_API7_PILOT/NEG_DEV22/prompts_cloud.json SHA256
certutil -hashfile <USER_HOME>/local/shimmer-roles/_xfer/S_to_lead/NEGATT2/NAT2_smoke_prompts.json SHA256
certutil -hashfile <USER_HOME>/local/shimmer-roles/_xfer/S_to_lead/NEGATT3/NAT3_smoke_prompts.json SHA256
certutil -hashfile <USER_HOME>/local/shimmer-roles/_xfer/S_to_lead/NEGATT3/NAT3_c3_prompts.json SHA256
certutil -hashfile <USER_HOME>/local/shimmer-roles/_xfer/S_to_lead/NEGATT3/NAT3_c4_prompts.json SHA256
certutil -hashfile <USER_HOME>/local/shimmer-roles/_xfer/S_to_lead/NEGATT3/NAT3_c5_prompts.json SHA256
certutil -hashfile <USER_HOME>/local/shimmer-roles/_xfer/S_to_lead/NEGATT3/NAT3_c6_prompts.json SHA256
certutil -hashfile <USER_HOME>/local/shimmer-roles/_xfer/S_to_lead/NEGATT3/NAT3_cloud_smoke_prompts.json SHA256
certutil -hashfile <USER_HOME>/local/shimmer-roles/_xfer/S_to_lead/NEGATT3/NAT3_cloud_chunks_prompts.json SHA256
certutil -hashfile <USER_HOME>/local/shimmer-roles/S/NEG_ATT3/cloud/smoke/run_20261202_111308/texts.json SHA256
certutil -hashfile <USER_HOME>/local/shimmer-roles/S/NEG_ATT3/cloud/chunks/run_20261202_111635/texts.json SHA256
```

Expected, in that order: nat4_formcounts.py abd921aa1ed8be9902009955e703de3534b954fef40b94aec42f981460d4da91; nat3_step0.py d32d71927c9e2ed05c6222de6a2ebbd6722ebc6c39f9e1113b81cb9f7d073d3c; attempt 1 B1 prompts dcc30edbd95e34d992a848181629b94ba6832c026849f0f561ef4f663fdb4eb1; attempt 1 cloud prompts dcc30edbd95e34d992a848181629b94ba6832c026849f0f561ef4f663fdb4eb1; attempt 2 smoke prompts efb4d07d97113d2df28d8b18be6d7781dc14a46211c14e7353c51b4228117037; attempt 3 smoke prompts af5fccc45eb514d96c8b35dd37244bdecbd6540124775b5e24ed857ab4bf7c4a; c3 aec6082e8f0c1ef1df2943675989584480cf838682161171d027efbdca99292a; c4 58e122e611ae0cc877b81b5c84c51fcac205b0d121f6afe636d73dfd96054d99; c5 6fc2c09844865c7d00ee8ebb2320cf11a94016b6c3075207e6fec839369bd88b; c6 fcc26302c6ade1125f7ff55d541105f23e92393fbfff64236adce7b8e724f6e0; cloud smoke prompts 8b6823d55474c1d4079759dbbca06841a4f4ae76d6da4e03c5f3ea47a601baed; cloud chunks prompts b604cdc5c95d0fcb1acfdda015ce9f0b7eee0f0fbc4aff150a92af1189ca93d4; cloud smoke texts a3d89d87d400b651f9fb976ff3f0baf6f9a72c844e48081cb65f24791a11164a; cloud chunks texts 6bd31b64cfa999a4917ae6a186e80fe9b3bd42f583f5a4b3f11e8e4622614fcb.

3. Make the output folders (the first must not exist yet; if it exists, STOP):

```
py -3.12 -c "import os; os.makedirs(r'<USER_HOME>/local/shimmer-roles/S/NEG_ATT4/work/formcounts', exist_ok=False)"
py -3.12 -c "import os; os.makedirs(r'<USER_HOME>/local/shimmer-roles/_xfer/S_to_lead/NEGATT4', exist_ok=True)"
```

4. Read the attempt 3 chunk passes again (unpaid; each prints counts only). A non-zero exit or a line starting `reread stopped:` or `refused:`: record it with its command, do not run it again, and leave that part's `--part`, `--prompts` and `--pass` out of step 6 (say so in step 8).

```
py -3.12 -X utf8 <USER_HOME>/local/shimmer-roles/S/trees/GEN_LABEL2_PILOT/wt/tools/reread_replies.py advisor --prompts <USER_HOME>/local/shimmer-roles/_xfer/S_to_lead/NEGATT3/NAT3_c3_prompts.json --run <USER_HOME>/local/shimmer-roles/_xfer/lead_to_S/negatt3_ev/c3/pass --out <USER_HOME>/local/shimmer-roles/S/NEG_ATT4/work/formcounts/a3_c3.json
py -3.12 -X utf8 <USER_HOME>/local/shimmer-roles/S/trees/GEN_LABEL2_PILOT/wt/tools/reread_replies.py advisor --prompts <USER_HOME>/local/shimmer-roles/_xfer/S_to_lead/NEGATT3/NAT3_c4_prompts.json --run <USER_HOME>/local/shimmer-roles/_xfer/lead_to_S/negatt3_ev/c4/pass --out <USER_HOME>/local/shimmer-roles/S/NEG_ATT4/work/formcounts/a3_c4.json
py -3.12 -X utf8 <USER_HOME>/local/shimmer-roles/S/trees/GEN_LABEL2_PILOT/wt/tools/reread_replies.py advisor --prompts <USER_HOME>/local/shimmer-roles/_xfer/S_to_lead/NEGATT3/NAT3_c5_prompts.json --run <USER_HOME>/local/shimmer-roles/_xfer/lead_to_S/negatt3_ev/c5/pass --out <USER_HOME>/local/shimmer-roles/S/NEG_ATT4/work/formcounts/a3_c5.json
py -3.12 -X utf8 <USER_HOME>/local/shimmer-roles/S/trees/GEN_LABEL2_PILOT/wt/tools/reread_replies.py advisor --prompts <USER_HOME>/local/shimmer-roles/_xfer/S_to_lead/NEGATT3/NAT3_c6_prompts.json --run <USER_HOME>/local/shimmer-roles/_xfer/lead_to_S/negatt3_ev/c6/pass --out <USER_HOME>/local/shimmer-roles/S/NEG_ATT4/work/formcounts/a3_c6.json
```

5. Read the attempt 3 cloud answers again from your own texts (same rules as step 4):

```
py -3.12 -X utf8 <USER_HOME>/local/shimmer-roles/S/trees/GEN_LABEL2_PILOT/wt/tools/reread_replies.py advisor --prompts <USER_HOME>/local/shimmer-roles/_xfer/S_to_lead/NEGATT3/NAT3_cloud_smoke_prompts.json --texts <USER_HOME>/local/shimmer-roles/S/NEG_ATT3/cloud/smoke/run_20261202_111308/texts.json --out <USER_HOME>/local/shimmer-roles/S/NEG_ATT4/work/formcounts/a3_cloud_smoke.json
py -3.12 -X utf8 <USER_HOME>/local/shimmer-roles/S/trees/GEN_LABEL2_PILOT/wt/tools/reread_replies.py advisor --prompts <USER_HOME>/local/shimmer-roles/_xfer/S_to_lead/NEGATT3/NAT3_cloud_chunks_prompts.json --texts <USER_HOME>/local/shimmer-roles/S/NEG_ATT3/cloud/chunks/run_20261202_111635/texts.json --out <USER_HOME>/local/shimmer-roles/S/NEG_ATT4/work/formcounts/a3_cloud_chunks.json
```

6. The form counts (unpaid; it writes FORMCOUNTS.json and prints counts only). Do not edit nat4_formcounts.py, nat3_step0.py or any tool, and do not write a script of your own. A non-zero exit or a line starting `refused:`: record the full printed text and this command, do not run it again, and go on to step 7.

```
py -3.12 -X utf8 <USER_HOME>/local/shimmer-roles/_xfer/lead_to_S/gen/NEGATT4/nat4_formcounts.py --code <USER_HOME>/local/shimmer-roles/S/trees/GEN_LABEL2_PILOT/wt --out <USER_HOME>/local/shimmer-roles/S/NEG_ATT4/work/formcounts/FORMCOUNTS.json --part a1_b1=<USER_HOME>/local/shimmer-roles/S/NEG_DEV22/work/score/b1_answers.json --prompts a1_b1=<USER_HOME>/local/shimmer-roles/_xfer/lead_to_S/ndev22_ev/dev22_b1/NR_dev22_b1_prompts.json --pass a1_b1=<USER_HOME>/local/shimmer-roles/_xfer/lead_to_S/ndev22_ev/dev22_b1/pass --part a1_cloud=<USER_HOME>/local/shimmer-roles/S/NEG_DEV22/work/score/cloud_answers.json --prompts a1_cloud=<USER_HOME>/local/shimmer-roles/_xfer/S_to_lead/GEN_API7_PILOT/NEG_DEV22/prompts_cloud.json --part a2_smoke=<USER_HOME>/local/shimmer-roles/S/NEG_ATT2/work/smoke_cov/smoke_answers.json --prompts a2_smoke=<USER_HOME>/local/shimmer-roles/_xfer/S_to_lead/NEGATT2/NAT2_smoke_prompts.json --pass a2_smoke=<USER_HOME>/local/shimmer-roles/_xfer/lead_to_S/negatt2_ev/smoke/pass --part a3_smoke=<USER_HOME>/local/shimmer-roles/S/NEG_ATT3/work/smoke_cov_r2/smoke_answers.json --prompts a3_smoke=<USER_HOME>/local/shimmer-roles/_xfer/S_to_lead/NEGATT3/NAT3_smoke_prompts.json --pass a3_smoke=<USER_HOME>/local/shimmer-roles/_xfer/lead_to_S/negatt3_ev/smoke/pass --part a3_c3=<USER_HOME>/local/shimmer-roles/S/NEG_ATT4/work/formcounts/a3_c3.json --prompts a3_c3=<USER_HOME>/local/shimmer-roles/_xfer/S_to_lead/NEGATT3/NAT3_c3_prompts.json --pass a3_c3=<USER_HOME>/local/shimmer-roles/_xfer/lead_to_S/negatt3_ev/c3/pass --part a3_c4=<USER_HOME>/local/shimmer-roles/S/NEG_ATT4/work/formcounts/a3_c4.json --prompts a3_c4=<USER_HOME>/local/shimmer-roles/_xfer/S_to_lead/NEGATT3/NAT3_c4_prompts.json --pass a3_c4=<USER_HOME>/local/shimmer-roles/_xfer/lead_to_S/negatt3_ev/c4/pass --part a3_c5=<USER_HOME>/local/shimmer-roles/S/NEG_ATT4/work/formcounts/a3_c5.json --prompts a3_c5=<USER_HOME>/local/shimmer-roles/_xfer/S_to_lead/NEGATT3/NAT3_c5_prompts.json --pass a3_c5=<USER_HOME>/local/shimmer-roles/_xfer/lead_to_S/negatt3_ev/c5/pass --part a3_c6=<USER_HOME>/local/shimmer-roles/S/NEG_ATT4/work/formcounts/a3_c6.json --prompts a3_c6=<USER_HOME>/local/shimmer-roles/_xfer/S_to_lead/NEGATT3/NAT3_c6_prompts.json --pass a3_c6=<USER_HOME>/local/shimmer-roles/_xfer/lead_to_S/negatt3_ev/c6/pass --part a3_cloud_smoke=<USER_HOME>/local/shimmer-roles/S/NEG_ATT4/work/formcounts/a3_cloud_smoke.json --prompts a3_cloud_smoke=<USER_HOME>/local/shimmer-roles/_xfer/S_to_lead/NEGATT3/NAT3_cloud_smoke_prompts.json --part a3_cloud_chunks=<USER_HOME>/local/shimmer-roles/S/NEG_ATT4/work/formcounts/a3_cloud_chunks.json --prompts a3_cloud_chunks=<USER_HOME>/local/shimmer-roles/_xfer/S_to_lead/NEGATT3/NAT3_cloud_chunks_prompts.json
```

In the printed lines a part named `a1_cloud`, `a3_cloud_smoke` or `a3_cloud_chunks` is the cloud arm (its rows carry group b1 because the cloud answers B1's prompts); every other part's `b1` is B1 and `system_advice` is Shimmer.

7. Check the working copy again with the two commands of step 1 (the same expected output).

8. If FORMCOUNTS.json exists, copy it byte for byte (counts, digests and fixed names only: no item id, label, key or text) to `<USER_HOME>/local/shimmer-roles/_xfer/S_to_lead/NEGATT4/FORMCOUNTS.json` (do not overwrite an existing file). Then write `<USER_HOME>/local/shimmer-roles/_xfer/S_to_lead/NEGATT4/S_NEGATT4_FORMCOUNTS.json` with the Write tool (do not overwrite an existing one): `result` ("done" or "stop"), `stopped_at_step`, `head_equals_bound`, `clone_clean`, `clone_clean_after`, `digests_equal` (true or false for each step 2 hash, in order), `reread` (per file a3_c3 to a3_c6, a3_cloud_smoke, a3_cloud_chunks: exit code and the one line printed, as printed), `parts_left_out` (labels left out of step 6 and why, or an empty list), `formcounts_exit_code`, `formcounts_lines` (every line nat4_formcounts.py printed, as printed), `formcounts_sha256` (from its last line) and `formcounts_copied` (true or false). Nothing else.

STOP. Report in your answer only: result, the step you stopped at if any, the form count exit code, and its `reading:` part for each B1 and cloud line. Do not run the scorer, any build, launch, label or API step, do not edit any tool, and do not open any reply, prompt, key or answers file.
