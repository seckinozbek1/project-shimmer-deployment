# REQUEST_ROLE_S_NEGATT4_BUILD (lead, 2 Dec 2026; negotiation attempt 4, prereg docs/loop/stages/NEG_DEV_ATTEMPT4_PREREG.md B3 items 1 to 6, B4, B9; D-1154, D-1155, D-1158)

DRAFT, not placed; every blank filled (2 Dec 17:25 +0300, D-1207, D-1210). Bound commit
87541262f11a53cb367f3015f8b208c9a64a3968 (prereg B12), bundle negatt4_build.bundle, the inputs at their prereg B12
pins; written and answer_by are stamped again from Get-Date at placing.

written: 2026-12-02 17:25 +0300
answer_by: 2026-12-02 18:25 +0300

You are role S. Step NEGATT4_BUILD, unpaid: no API call, no key read by you, no model call, no network. Read ROLE_S.md
first and keep its rules. Do not open, print or copy any card, build, sheet, label, key, item, prompt or reply text.
Your answers hold counts, figures, digests, paths and fixed names only.

How to run commands: run each command exactly as written, one per tool call, one at a time. Never join commands with
&&, ; or |, never use cd, never put a variable before a command (no `NAME=value py ...`), never wrap a command in
cmd /c or another shell. Use git -C with the absolute path for git. Every path is absolute. Make a folder only with
`py -3.12 -c "import os; os.makedirs(r'PATH', exist_ok=False)"`, never with cmd /c mkdir. Keep the double quotes
around certutil paths. Every command is run once; a non-zero exit is recorded with its last line, not retried.

Purpose: build the 40 kept v2val_1 items (the headline set, D-1155) and attempt 4's prompts at the bound commit, in
the light path's chunks by the prereg's fixed rule: the 40 ordered by the SHA-256 of the id, 4 a chunk (h01 to h10);
the smoke is the 4 v2dev_1 items at positions 9 to 12 of attempt 3's order, taken from your attempt 3 build folder.
Per chunk and for the smoke: a QS prompts file (groups b1 and system_advice, shipped config) and a QSR prompts file
(group system_advice, the QSR config, with the earlier wordings from neg_retrieval.py earlier); the cloud files (group
b1, the 40 and the smoke 4). The hand-back gives the build values the prereg's B3 item 5 and B4 record in DECISIONS.md at the hand-back: config
digests per arm, per-chunk item digests, token sum and maximum per arm, the retrieval record counts with the items
whose every proposal is empty, the panel-overlap count (expected 0) and the provenance strings.

The lead delivered in `<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NEGATT4_BUILD`: nat4_build.py,
panel_ids.txt (the 22 item ids of the AI panel batch, no label) and negatt4_build.bundle (the bound commit).

1. Check your labelling working copy (used only to reach your repository, not changed). The first must print exactly
`2a23674dce440d46070866756600db45915a0005`, the second nothing at all. Otherwise STOP.

```
git -C <USER_HOME>\local\shimmer-roles\S\trees\GEN_LABEL2_PILOT\wt rev-parse HEAD
```

```
git -C <USER_HOME>\local\shimmer-roles\S\trees\GEN_LABEL2_PILOT\wt status --porcelain --untracked-files=all
```

2. Check the delivered files, one command each; each printed hash must equal the value after the arrow (case
ignored). Otherwise STOP.

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NEGATT4_BUILD\nat4_build.py" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NEGATT4_BUILD\panel_ids.txt" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NEGATT4_BUILD\negatt4_build.bundle" SHA256
```

Expected, in that order: d23ae1ea5f54f6cefdd342efbb018da8ec2469d058a4289875e08676aca0460d (nat4_build.py, prereg B12
item 10); d2020545bee644462d2a08e1c02cbcb5f73e566a863eb070dcbc21d123f05876 (panel_ids.txt);
8d327f3915d574f9e9e06d9985d797bdb27d5a0a1a229ed8782d2c289cb392e4 (negatt4_build.bundle, 4,024,544 bytes).

3. Fetch the bound commit and make the working copy (verify, fetch, add; each once). The bundle holds the one ref
refs/heads/negatt4/form at 87541262f11a53cb367f3015f8b208c9a64a3968, with prerequisite
2a23674dce440d46070866756600db45915a0005 (your labelling working copy's HEAD, step 1), so the verify must end with
"is okay".

```
git -C <USER_HOME>\local\shimmer-roles\S\trees\GEN_LABEL2_PILOT\wt bundle verify <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NEGATT4_BUILD\negatt4_build.bundle
```

```
git -C <USER_HOME>\local\shimmer-roles\S\trees\GEN_LABEL2_PILOT\wt fetch <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NEGATT4_BUILD\negatt4_build.bundle refs/heads/negatt4/form:refs/remotes/lead/negatt4-form
```

```
git -C <USER_HOME>\local\shimmer-roles\S\trees\GEN_LABEL2_PILOT\wt -c core.autocrlf=false worktree add --detach <USER_HOME>\local\shimmer-roles\S\trees\NEGATT4\wt 87541262f11a53cb367f3015f8b208c9a64a3968
```

4. Check the new working copy: the first must print exactly 87541262f11a53cb367f3015f8b208c9a64a3968, the second
nothing; the third the QSR config hash 7a0fa11e40efdb5b7d1d36ad75e627d6a8534abc6a9a3ceeba97600ca22c6910 (prereg B12
item 4). Otherwise STOP.

```
git -C <USER_HOME>\local\shimmer-roles\S\trees\NEGATT4\wt rev-parse HEAD
```

```
git -C <USER_HOME>\local\shimmer-roles\S\trees\NEGATT4\wt status --porcelain --untracked-files=all
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\S\trees\NEGATT4\wt\benchmark\baselines\neg_advisor_prompt_qsr.json" SHA256
```

5. Build. The six sources are your GEN_API11 sessions in step order, each with its hand-back and its v2val_1 set folder;
the six KEPT_IDS files are those of your sealed v2val_1 record (the same files and order as the kept-40 rule-ceiling
request); the smoke comes from your attempt 3 build folder. A non-zero exit: record it and its last line, do not run
it again, do not remove anything it made, go to step 6.

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NEGATT4_BUILD\nat4_build.py --code <USER_HOME>\local\shimmer-roles\S\trees\NEGATT4\wt --expect-head 87541262f11a53cb367f3015f8b208c9a64a3968 --source GEN_API11_VAL_A1 <USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\GEN_API11_VAL_A\S_GEN_API11_VAL_A1_V2_HANDBACK.json <USER_HOME>\local\shimmer-roles\S\GEN_API11_VAL_A1\work\sets\v2val_1 --source GEN_API11_VAL_B1 <USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\GEN_API11_VAL_B\S_GEN_API11_VAL_B1_V2_HANDBACK.json <USER_HOME>\local\shimmer-roles\S\GEN_API11_VAL_B1\work\sets\v2val_1 --source GEN_API11_VAL_A2 <USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\GEN_API11_VAL_A\S_GEN_API11_VAL_A2_V2_HANDBACK.json <USER_HOME>\local\shimmer-roles\S\GEN_API11_VAL_A2\work\sets\v2val_1 --source GEN_API11_VAL_B2 <USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\GEN_API11_VAL_B\S_GEN_API11_VAL_B2_V2_HANDBACK.json <USER_HOME>\local\shimmer-roles\S\GEN_API11_VAL_B2\work\sets\v2val_1 --source GEN_API11_VAL_A3 <USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\GEN_API11_VAL_A\S_GEN_API11_VAL_A3_V2_HANDBACK.json <USER_HOME>\local\shimmer-roles\S\GEN_API11_VAL_A3\work\sets\v2val_1 --source GEN_API11_VAL_B3 <USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\GEN_API11_VAL_B\S_GEN_API11_VAL_B3_V2_HANDBACK.json <USER_HOME>\local\shimmer-roles\S\GEN_API11_VAL_B3\work\sets\v2val_1 --kept-ids <USER_HOME>\local\shimmer-roles\S\sealed_v2val_1\KEPT_IDS_A1.json --kept-ids <USER_HOME>\local\shimmer-roles\S\sealed_v2val_1\KEPT_IDS_B1.json --kept-ids <USER_HOME>\local\shimmer-roles\S\sealed_v2val_1\KEPT_IDS_A2.json --kept-ids <USER_HOME>\local\shimmer-roles\S\sealed_v2val_1\KEPT_IDS_B2.json --kept-ids <USER_HOME>\local\shimmer-roles\S\sealed_v2val_1\KEPT_IDS_A3.json --kept-ids <USER_HOME>\local\shimmer-roles\S\sealed_v2val_1\KEPT_IDS_B3.json --expect-kept 40 --smoke-dev36 <USER_HOME>\local\shimmer-roles\S\NEG_ATT3\build\sets\dev36 --expect-36-sha256 abd61cf10c0d3a9418222f1e584bdfcad06bccdbb8c1107474969320650c93ff --old-config-sha256 3a0bef3ba40263fd2480d4fc577816440ebd748b57379d57a889776562bf2eac --qsr-config <USER_HOME>\local\shimmer-roles\S\trees\NEGATT4\wt\benchmark\baselines\neg_advisor_prompt_qsr.json --panel-ids <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NEGATT4_BUILD\panel_ids.txt --work <USER_HOME>\local\shimmer-roles\S\NEG_ATT4\build
```

6. Check both working copies again: the two commands of step 1 and the first two of step 4 (the same expected output).

7. Write `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\NEGATT4\S_NEGATT4_BUILD.json` with the Write tool (do not
overwrite): `result` ("done" or "stop"), `stopped_at_step`, `label_copy_head_equals`, `label_copy_clean`,
`digests_equal` (the three step 2 hashes in order), `bundle_verified`, `new_copy_head_equals`, `new_copy_clean`,
`qsr_config_sha256_equal`, `build_exit_code`, `build_last_line` (the script's last printed line), the after-checks of
step 6, and `outputs` (the file names present in the NEGATT4 folder). Nothing else: no card, key, item id, label or text.

STOP. Report only: result, the step you stopped at if any, and the build exit code.

## Notes for the lead

- nat4_build.py (external/s05/NEG_ATT4_LIGHT, d23ae1ea, replacing dc0a228d) is nat3_build.py's successor. Its
  KEPT_IDS reader now matches the kept-40 rule-ceiling round 2 reader (rule_ceiling.py 3fd82bac kept_sources): a bare
  list or {step, kept_ids}, a BOM allowed (raw bytes decoded as utf-8-sig), every other form refused naming the file
  and the reason, never an id. Second fix: the built count of a GEN_API11 hand-back (schema gen-api1-v2-measure-v1)
  is the sum of measure.by_structure[*].assembled, not measure.items (cards run), as GEN_LABEL2 launch.py reads it
  (D-1118); dc0a228d would have stopped at the source check (A1: 18 cards, 16 built). Fixture proof
  test_nat4_build_kept.py (cb3f3d46): 9 reader cases and A1's real hand-back against 16 and 18 stub builds, two
  neutralisations caught, PASS. Still not run on role S's folders.
- The six set-folder paths are confirmed from records the lead may read: GEN_API11 launch.py:467 (SET_DIR = WORK /
  'sets' / SET), the run_values work_dir of each step (S\GEN_API11_VAL_<step>\work) and the six hand-backs in
  S_to_lead\GEN_API11_VAL_A and _B (set v2val_1, complete). Built counts: A1 16, B1 16, A2 5, B2 5, A3 5, B3 5. The
  KEPT_IDS paths are those of the kept-40 rule-ceiling request.
- The lead-side stager is written: external/s05/NEG_ATT4_LIGHT/nat4_stage.py (cbc0d2c9) stages <chunk>_qs (b1 and
  system_advice, items x 2 prompts) and <chunk>_qsr (system_advice, items x 1) for smoke and h01 to h10, 22 light-path
  items, each file held to the hand-back SHA-256 and to light_run.item_list's own replay declaration; the cloud files
  are not staged. Fixture proof test_nat4_stage.py (d4fd93a5): 6 cases, the nat3 count rule neutralised and caught,
  PASS.
- Placing: the live copy without this section, with nat4_build.py, panel_ids.txt (d2020545) and the bundle, into
  lead_to_S\gen\NEGATT4_BUILD by a script that builds the path itself (as place_devbar.py); start file
  docs/loop/private/role_starts/start_s_negatt4_build.cmd.
- Filled 2 Dec 17:25 +0300 (D-1207, D-1210; not placed, nothing started): the bundle is made and verified on the lead
  side, external/s05/NEG_ATT4_LIGHT/deliver/negatt4_build.bundle (`git bundle create` of refs/heads/negatt4/form at
  87541262 with prerequisite 2a23674d, the HEAD role S's step 1 checks; `git bundle verify` okay; 4,024,544 bytes,
  SHA-256 8d327f3915d574f9e9e06d9985d797bdb27d5a0a1a229ed8782d2c289cb392e4). The fetch now names the bundle's ref
  (refs/heads/negatt4/form:refs/remotes/lead/negatt4-form), not a raw commit id; the worktree is added at the full
  bound commit. nat4_build.py and panel_ids.txt equal their pins (d23ae1ea, d2020545) in external/s05/NEG_ATT4_LIGHT;
  the QSR config at 87541262 is 7a0fa11e. Before placing: run role_start_check on start_s_negatt4_build.cmd (the
  fetch line changed form) and stamp written and answer_by from Get-Date.
- Where it runs (P15, D-1210): in role S's laptop folders, as the start file has it. The build loads the B1 tokenizer
  alone (neg_advisor.token_counter, local cache, no model; HF_HUB_OFFLINE and TRANSFORMERS_OFFLINE are set in the start
  file), so no rented machine. A missing tokenizer stops it at the `tokenizer` step with NAT4_BLOCKED.json.
