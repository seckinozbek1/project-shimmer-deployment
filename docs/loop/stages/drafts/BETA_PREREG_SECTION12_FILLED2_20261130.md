# FILLED DRAFT of BETA_PREREG section 12 (not in BETA_PREREG.md; draft written 2026-11-30 by a lead helper, redone for D-1110 and D-1111; filled from the records the same day, nothing committed)

This is a filled draft for the lead. Placeholders still open are named TO_BE_FILLED_AFTER_ROLE_B (values that exist only after role B's answer), TO_BE_FILLED_AT_SEAL (values that exist only at or after the seal) or TO_BE_FILLED_LEAD (the lead's own act at commit, or an operator word). Every placeholder is listed in the notes block at the end of this file, with the mismatches between the draft's text and the records; the notes block is not part of section 12. It becomes section 12 of docs/loop/stages/BETA_PREREG.md only when every TO_BE_FILLED below is
filled from the records, before any request, seal or reply of the three readings (section 10, "Bound items"). The launch
folders' preflight looks for the heading `## 12.` in BETA_PREREG.md. Sections 1 to 11 are not edited.

## 12. Bound items of the ContraDoc and SciTab readings (written TO_BE_FILLED_LEAD +03:00 (Get-Date at the commit), D-TO_BE_FILLED_LEAD (the decision id the lead gives this section); sections 1 to 11 are not edited)

Written before any reply of the three readings exists. Completes section 10's "Bound items" line.

- **Correction of section 10 (D-1110, D-1111: the one system is the bare Phi-4 base in J1's config).** Section 10's "B1 (the bare model, one pass)" is read as one pass per comparator group:
  for the ContraDoc and SciTab readings both B1 and the cloud arm run the two groups judge_direct and judge_reason on the same B1
  prompts, and the better is taken, a tie to judge_reason, a group past D-241's abstain floor no comparator (D-554, D-556; the
  form the D-842 bar figures were made under, D-564: ContraDoc B1 52.5 and cloud 90.0 from judge_reason, SciTab B1 55.8 and cloud
  81.7 from judge_direct; GATE_SET.md section 8). The cloud arm runs through benchmark/baselines/cloud_reference.py (its groups),
  not cloud_reference_b1.py. If only one cloud group fits the operator's cap, judge_direct runs first and the reading says plainly
  that its cloud figure came from judge_direct alone (D-556). Section 10 itself is not edited.

- Bound commit: fc3ff657d1358aedbd8b1a913d330a47c0e439a8 (ROUTE_GATE_G_fc3ff657 ended green with its FREEZE_OK.json, 30 Nov 2026
  02:15 +03:00; counts in that file: 606 checks, 589 pass, 6 skip, 11 known red (28, 31, 118, 121, 146, 193, 257, 325, 333, 338, 348),
  evidence SHA-256 108179294914036d006be2056a67f4e487455698fd202114aa59c345510b7fad). Tree: c6d1adc3b93d56ccacb7460022021e8b8753ab14
  (`git rev-parse fc3ff657^{tree}`, equal to the tree in FREEZE_OK.json). Frozen tag: v1.0-beta-freeze (annotated, tag object
  e2e1c579c340b6a0122ef9d73e0ae1c2b6af6b99, dereferences to fc3ff657d1358aedbd8b1a913d330a47c0e439a8; made by tools/loop/freeze_tag.py,
  tag_preexisting false). Freeze gate folder: external/s05/ROUTE_GATE_G_fc3ff657; its FREEZE_OK.json SHA-256
  652a12afcfb8e85d11bc5efc6933e511591bf0710db480c4084cf99e6442a7a2. Shimmer and B1 are sealed from this commit. The cloud arm's own code
  is a separate line, bullet "Cloud code line" below (D-1114: one named lead-branch commit).
- Controller binding: each sealed bundle's execution_manifest.json and seal.json bind it to the controller source hashes at the
  bound commit (CONTROLLER-BINDING); the seal job's record of each reading (request.run) is named here with its SHA-256 after the
  seal: BETA_CD_VAL TO_BE_FILLED_AT_SEAL, BETA_ST_A TO_BE_FILLED_AT_SEAL, BETA_ST_B TO_BE_FILLED_AT_SEAL.
- Files read now, LF-normalised SHA-256 (CR removed), read with `git show <commit>:<path>` at fc3ff657 and at the lead branch HEAD
  6cdc9d7204bbae1d666837cdc54bc870a2d46be7 on 30 Nov 2026 (re-read at the commit moment): equal at both for every file below except the two named in "Cloud code line"; the values below are the
  fc3ff657 values:
  - Runner and controller: tools/ordinary_final_run.py 9c54aac466062351dc9ac6e67e30c844ac36c3caf9ad15d620eac24b5066fd28;
    tools/ordinary_final_cloud.py 43180956a21b0887a3cca554f9fa9911eb32fcf15d6f7779f59d74eb50158a9f;
    tools/ordinary_final_bound_cloud.py 6129ade4c27672a39c9a31781c067809cc7f29224b3bb6b2ceff47d7a9855268;
    tools/prepare_ordinary_final_run.py 07779bd44383ca9003c38a66492fdcb807f874a25d7286b962a9583341f73c4c;
    tools/seal_route.py 9a8e54f2a3878ca2cf8dfecf78e5e02185afe76317ac79f724bf88511a5a23a7;
    tools/seal_route_driver.py 4fd0c3eb5994ac8228329cc2560c0931b48c20652a767f83b576b0b5b46c9b85.
  - B1 and the cloud arm: benchmark/baselines/bare_model.py 98bf35e64e22c32f20fe47ccfb2c62e4186f11fd6af50efd68a82ba0687ed0ee;
    benchmark/baselines/b1_prompt.json 25a7d40ef1f7e90a6491501bf146611ac808efd900016bcf5f0ea53d8c4f29dd (the prompt digest D-1107
    pins); benchmark/adapters/common/prompt.py (the renderer) 9aa152f2f22f2321b0b57c646c26ac24c6935b6671bcccf335c27e519a28549b;
    benchmark/baselines/python_only.py daf53924fd706f3ea7a0136b906395001163c5787d94e1f039d01ab926d3fa06;
    benchmark/baselines/doc_judge.py b116882d3daedd5010e7e7e275c6066f3c40faee1e59d0533ce08a05a5b79e66 (form b1, comparator_system);
    benchmark/baselines/replay_prompts.py a18b48ea9e392d2cff70c2a026661d4f95602aa0f672eeac224b4d51a593d91b (the B1 replay pass);
    benchmark/baselines/doc_judge_prompt_j1.json 5455a87be575178c40a77f7bd6b21afa1c23b25cba425d2ab44381f7330be99a (the cloud prompts'
    config of both the cloud prompts (build_gate_prompts) and the B1 replay prompts (doc_judge.build --b1), D-1111, unchanged; the drafted tuned config is unused); benchmark/baselines/judge_read.py a1bd53e9758413e42aba5914f8c7ac065140c15e1ba575279822c198bceb9038
    and benchmark/baselines/choice_read.py 442f5e578f0c4e4040239bef40105e7bbc48110c11659dd954b2e2bfde1eaf58 (b1_rows, choose_group);
    (these six now also read at fc3ff657: equal);
    benchmark/baselines/cloud_reference.py 35e9925d2ea302bef7d2488e69585a82e604c5ac32394195371fb172391df3f2;
    benchmark/baselines/cloud_reference_prices.json d068009a44d410c17330af48527ef29d5e279d0f7a2d1dbc1bfc24beb8de1977;
    config/agent_registry.json 46c05a15fdd0bb28f1376c5f514679c31607acddb8b69c88209032085c9df4cf.
    cloud_reference.py and gate_score.py differ between fc3ff657 and the lead branch (the recorded edit that admits the beta sets,
    commits 033c65dd and 81556372, merged as 1be43835 after a blind MERGE-OK review); the values at HEAD 6cdc9d72 are in "Cloud code
    line". cloud_reference_b1.py and cloud_reference_builds.json are no longer used by these readings (D-1110).
  - Scorers: benchmark/adapters/contradoc/adapter.py f98697ce22df6ab690e43af09cc7a5918a46a4679118171581be30f4bf5a2161;
    benchmark/adapters/scitab/adapter.py 2e7212aad0fd4f2c6e139a6f06cb700a0f6119deaec70946217f35d0c927cbaa;
    benchmark/baselines/gate_score.py 7d325ee51dfde16d5ae689d5926ca179a301ee77e46c1edb3e28d777f0451abb;
    benchmark/baselines/either_test.py c313fb757230480b8e520b147bfaa0ad0ae751c946f3e09cbfd4383758fe613e;
    tools/chance_test.py ac360e3e983f0bf048d689166fd90cc0830b032906a8ab5fa273c49d45ea8061.
    gate_score.py at fc3ff657 reads a paid cloud run on the frozen claim set only (line 221); a declared-set read needs the lead-branch
    value in "Cloud code line". Which of these role B's scoring of the three readings calls, and its own scorer hashes:
    TO_BE_FILLED_AFTER_ROLE_B (role B's MANIFEST.json and TOKEN_COUNTS.json carry no scorer hash; left open, to be asked of role B when it scores).
  - Graph off (D-1096): config/ontology_runtime.json 5e14c92a109bd4f0092057fac9b02c303c9dd6c45286428969e5530d22eaca37 (mode off).
- Cloud code line (D-1110, D-1111, D-1112, D-1114). The declared-sets code is NOT in fc3ff657. Under D-1114 the cloud runs from one named
  lead-branch commit holding 1be43835 and 81556372 (both ancestors of it): lead branch lead/night-20261119 at HEAD
  6cdc9d7204bbae1d666837cdc54bc870a2d46be7 as read on 30 Nov 2026 (the lead branch moves: this id must be re-read with `git rev-parse HEAD` at the
  commit moment and the three hashes below read again from it before any reply). SHA-256 at that commit (`git show <commit>:<path>`, LF bytes as stored):
  benchmark/baselines/cloud_reference.py 6ab17dd84df95f9ce6c9377542df62c7ad522b5aa91659023a6239b48def2371 (fc3ff657:
  35e9925d2ea302bef7d2488e69585a82e604c5ac32394195371fb172391df3f2), benchmark/baselines/gate_score.py
  74d6c3d0869d037b70d92fba5a22b5de6abed77a5ccd3ccc3689fdc0ad284957 (fc3ff657: 7d325ee51dfde16d5ae689d5926ca179a301ee77e46c1edb3e28d777f0451abb),
  config/cloud_reference_sets.json 0874390eaafef3879b8f94561c6fc29c8be70b39dd900d964cd76c812a795629 (absent at fc3ff657).
  Scorer of record (D-1114): gate_score.cloud_arm at that commit. Its row reading is judge_read.b1_rows and choice_read.choose_group, unchanged
  since fc3ff657 (`git diff fc3ff657 HEAD` over benchmark/baselines/judge_read.py and benchmark/baselines/choice_read.py is empty, checked 30 Nov 2026);
  cloud_arm adds the declared-set re-check. The freeze gate never ran the declared-set code (check 339 in the lane and a blind MERGE-OK only); no new freeze
  gate is made (D-1114). Neither
  file is one of the controller's bound files (tools/prepare_ordinary_final_run.py CONTROL_FILES, lines 208 to 229), and no bound file
  differs between fc3ff657 and 6cdc9d72 (checked by `git diff --stat` over the CONTROL_FILES, the runner, the B1 files and the scorers
  listed above: no difference), so no seal made at fc3ff657 is affected. gate-prompts (build_gate_prompts) is unchanged between the two.
- Systems and arms (D-1096, D-1107, D-1111):
  - Shimmer: exposed B3 bundles of the shipped topology at the bound commit (ContraDoc compare: passages; SciTab compare: cells).
  - B1 (D-1110, D-1107): the B1 bundles' one replay pass `[{"name": "groups", "replay": true, "args": ["--paths", "sdpa"]}]`
    (passes_b1.json; D-061 item 4, exposed B1 bundles only) over each bundle's b1/replay_prompts.json: B1's own two turns
    (b1_prompt.json, common/prompt.py) in both groups, form b1, rendered by doc_judge.build --b1 under the config named above; both
    groups on the bare Phi-4 base, unsloth/phi-4-bnb-4bit, checkpoint base (D-1111, as the 13 Nov read ran; the tuned checkpoint of D-1107 is not used and no tuned pass runs). Prompts: ContraDoc 34 items x 2 groups = 68; SciTab A 95 claims x 2 = 190; SciTab B 338 x 2 = 676. sdpa and
    one-shot prefill (PREFILL-E, D-063). Each item's B3 and B1 bundles are sealed in one request a reading and run as `paired`
    batch entries, B3 then B1 (ordinary_final_cloud.batch_schedule). The B1 figure is the comparator's group, read by role B through
    judge_read.b1_rows and choice_read.choose_group; the other group is reported beside it.
  - Cloud (D-1110): benchmark/baselines/cloud_reference.py run, the same two groups on the same turns (gate-prompts on role B's
    held B1-layout build, J1's config; checked 30 Nov: the B1 replay prompts and the cloud prompts carry the same system and user turns
    item for item), one run a group a reading, the registry seat model resolved live; prompt digests per reading, from role B's TOKEN_COUNTS.json (SHA-256 203e58bc4e92a3136071fe89e6f4b04f2edc9878b3306f1b1e19bedbfb2ab9d1; MANIFEST.json SHA-256 2c6bb4fb0b779321f75d9cc9a26cfde8d7fdbc9363ff2d688b51b47edf14ba09, commit fc3ff657), prompt_digest_cloud equal to prompt_digest_bundles in each:
    contradoc_val34 25e2982c2474234bba55eed0bdd1fe2aa4ab3cb6db3c7f39c4ac1d9e7d682ccb (b1_prompts.json SHA-256 5a28553a2cfeb80dc31116ae0ebb4d266f8b34a9a3a3403a650ef8286efa1448; 68 prompts, 34 documents; set_ids.json 27ddebf2d5473af5d48319a94a13ea0279f038586c46f602f142a55251865a05);
    scitab_val2c 8e5cb682d01e2b5f8e4d80c9beeb9760af7d2cce719c22910f3ddab671169d73 (a0d71d8c9c1a41b4067a1e88a42e2ff6a46abc36e8b6264e65f210676a3e6c87; 190 prompts, 23 documents; set_ids d6599eba3fb8803df5778e7fc448e375019b0b8cb6b881af17b8ede814da9c61);
    semtab_b30 45915499aa8d250350358a7f3cfed37d735fb7f38eee9556f03faea1426b25ac (8d0805e91eb587d40eff9d54262334e05106c7b9b06b1a9608b2fbe08a67ff79; 676 prompts, 30 documents; set_ids 6e9c780b9b2a8b4befc8e5504165c8a8d3184f413a7c88a37236efdf8c6bd550).
    Role B's token counts (counts only): characters over both groups 407,250 / 726,693 / 2,907,068; largest prompt 10,778 / 5,821 / 7,280 characters; largest document 21,391 / 126,247 / 172,740 characters (2 / 22 / 28 prompts); local Qwen tokens total 94,480 / 241,590 / 906,426, largest prompt 2,699 / 2,314 / 2,048, largest document 5,364 / 50,448 / 48,646; b1_prompt_sha256 25a7d40e... in all three, equal to the pin.
    The comparator is the better cloud group by the same rule (gate_score.cloud_reference_arm's rule, choice_read.choose_group).
  - Answer forms (D-1107): ContraDoc as is, undecided, empty, refused or unparsed counted wrong; SciTab A on the same three-label prompt
    scored two-class, a not-enough-info answer a miss for its gold class (D-380); SciTab B three-class macro-F1.
  - Comparator rule (D-554, D-1110): per reading and arm, the higher measure of judge_direct and judge_reason in the reading's metric,
    a tie to judge_reason, a group past D-241's abstain floor no comparator; fixed here before any reply.
- Cloud cap (D-1112 item 2, Seckin 30 Nov 2026 01:51, G-20261130-0151; D-1113): 28 USD in all for the cloud arm of these three readings
  (supersedes D-1094's 5.00 for them), inside the 120 USD Claude API total of D-1112 item 1, spent only from the credit already on the
  provider account (D-1113), and each run checked before its start against the organisation monthly limit of 100 USD (reset 1 Dec 2026
  03:00 Istanbul; November use in the spend store 30.89 USD at D-1113): a run that could pass 100 before the reset waits for it. The
  per-run --cap-usd of each of the six runs equals that run's own worst case recomputed from role B's TOKEN_COUNTS.json (D-1114 item 2), at the
  registry seat model's recorded prices (benchmark/baselines/cloud_reference_prices.json, claude-opus-4-8: 5.00 USD input and 25.00 USD output a million tokens),
  by BETA_CLOUD/forecast.py's formula: input tokens = chars_total / 3 (a cost bound; chars_total spans both groups, so it is about twice one group's input),
  input cost = input tokens x COUNT_MARGIN 1.10 x 5.00e-6, output cost = prompts_per_group x 2048 (PRODUCTION_MAX_TOKENS) x 25.00e-6. The worst case is the same for judge_direct
  and judge_reason of one reading:
  - cd (contradoc_val34): 407,250 / 3 = 135,750 tokens; 135,750 x 1.10 x 5.00e-6 = 0.7466; 34 x 2048 x 25.00e-6 = 1.7408; worst 2.4874, cap 2.49 USD.
  - st_a (scitab_val2c): 726,693 / 3 = 242,231 tokens; 242,231 x 1.10 x 5.00e-6 = 1.3323; 95 x 2048 x 25.00e-6 = 4.8640; worst 6.1963, cap 6.20 USD.
  - st_b (semtab_b30): 2,907,068 / 3 = 969,023 tokens; 969,023 x 1.10 x 5.00e-6 = 5.3296; 338 x 2048 x 25.00e-6 = 17.3056; worst 22.6352, cap 22.64 USD.
  (Rounded up to the cent. With one group's input taken as half of chars_total the worst cases would be 2.11, 5.53 and 19.97 USD; the larger figures are the caps, so
  cloud_reference.py's group_fits check, which holds a run's whole worst case, is not the limit that stops a run.)
  Running rule (D-1114 item 2, recorded by the lead before each start, since the code checks only the 120 USD ceiling): a run starts only if the closed actual spend of the
  earlier beta cloud runs plus its own cap is at or under 28 USD. Order: judge_direct on cd, st_a, st_b, then judge_reason on cd, st_a, st_b; a run that no longer fits is not
  started, never squeezed or raised, and its reading says its cloud figure comes from judge_direct alone. Room needed before each start (28 minus the cap): cd 25.51, st_a 21.80, st_b 5.36 USD of closed
  actual spend at most (the same numbers for the judge_reason runs). The six caps sum to 62.66 USD, so all six cannot be certain to start; st_b needs the closed cd and st_a direct runs together at 5.36 USD or less,
  and a judge_reason run starts only if the closed total of all runs before it allows it (st_b judge_reason needs the closed total of the five earlier runs at 5.36 USD or less, which st_b judge_direct's
  own actual spend makes unlikely; it is not started if it does not fit). Start: after 1 Dec 2026 03:00 Istanbul (the organisation limit reset, D-1113), each run also checked against the December figure.
  Six runs, one at a time, each with its own FOR_SECKIN heading and evet line (D-1112 item 2; D-401 item 3a; D-1114 item 3; the headings and times TO_BE_FILLED_LEAD, written only after his word).
  Role B's token counts replace the earlier assumed counts (cd 2.86, st_a 5.91, st_b 20.09 USD a group on assumed counts). A cap is never raised after a reply exists.
- Rented forecast (tools/loop/step_cost.py, A10 1.29 USD an hour, x1.3, asset copy MATCH; each step under 5 USD with and without the
  asset copy, D-708; two B1 groups on Phi-4 base, D-1110, D-1111): BETA_CD_VAL seal 0.95 and five parts (7, 7, 7, 7, 6 documents) 3.16 x 4 and 2.77, total
  16.35 USD; BETA_ST_A seal 0.84 and three parts (8, 8, 7 tables) 2.94, 2.94, 2.63, total 9.34; BETA_ST_B seal 0.87 and eight parts
  (4, 4, 4, 4, 4, 4, 3, 3 tables) 2.71 x 6 and 2.15 x 2, total 21.44. All three 47.13 USD (one B1 pass was 37.98). Estimates; make_plan.py
  reprices after staging; actuals replace them in the score reports.
- Order: (1) the freeze gate green and tagged, this section committed and backed up; (2) the role B request (Shimmer workloads with their
  B1 items, the cloud builds, token counts); (3) build.py and make_plan.py in the three folders, forecast.py, the cloud_reference.py change (open item 1);
  (4) the three seal requests and seals, one after another on a quiet ledger (launch chain), then each reading's parts side by side;
  the six cloud runs one at a time on the laptop, judge_direct first, beside the rented parts, each after its evet line; (5) role B scores each reading once
  (k = 1, logged before the score is read), all three arms on the same items, coverage first (D-871).
- Open items before this section is final:
  1. The code that admits the beta sets exists on the lead branch only (the "Cloud code line"); at fc3ff657, gate_selection refuses any
     set file but gate_score.CLAIM_SET_SHA256 (fc3ff657 cloud_reference.py lines 307 to 309) and gate_score.cloud_arm reads a paid run
     on the claim set only (fc3ff657 gate_score.py line 221). Decided (D-1114): one named lead-branch commit, see "Cloud code line"; its id is re-read at the commit moment.
  2. The cloud cap total is decided (28 USD, D-1112); the per-run caps are set (2.49, 6.20, 22.64 USD, see "Cloud cap"); each evet line is open (TO_BE_FILLED_LEAD). The six caps sum to 62.66 USD against 28 in all, so the running rule decides which runs start.
  3. The B1 minutes (5.0, 7.0 and 12.5 min an entry, two groups) are estimates from DECISIONS line 569 and the 13 Nov B1CO and B1SC
     costs (Phi-4 base; reasoning about 37 s a short prompt, D-277; the per-prompt rates 0.45 and 0.37 min are the measured B1CO and B1SC averages over both groups), not a measured paired run on these sets.
  4. The B1 checkpoint of both groups: DECIDED, D-1111. The bare Phi-4 base (unsloth/phi-4-bnb-4bit, checkpoint base) in J1's config unchanged
     (doc_judge_prompt_j1.json 5455a87b..., GATE_ATTEMPTS.md line 20), as the 13 Nov read behind the D-842 bars ran; D-1107's tuned checkpoint is
     superseded. Not open any more.

---
NOTES FOR THE LEAD (not part of section 12; delete before the text goes into BETA_PREREG.md)

Placeholders left, by kind:
- TO_BE_FILLED_LEAD: the section's time line and decision id line (heading); the six FOR_SECKIN headings and evet times; the lead branch HEAD id of the
  Cloud code line must be re-read with `git rev-parse HEAD` at the commit moment (6cdc9d72 is the 30 Nov reading) and its three hashes read again.
- TO_BE_FILLED_AT_SEAL: the three request.run record SHA-256 values (BETA_CD_VAL, BETA_ST_A, BETA_ST_B).
- TO_BE_FILLED_AFTER_ROLE_B: only role B's own scorer hashes and which scorers it calls (its MANIFEST.json and TOKEN_COUNTS.json carry none). The prompt digests,
  b1_prompts.json hashes and token counts are filled from them (verified 30 Nov: both files' SHA-256 equal BETA_VAL_DONE.json; commit fc3ff657; every pinned set field equal to the request;
  prompt_count twice items; 618 listed files exist with the stated SHA-256).

Values corrected in this text (stale labels): HEAD ff2c5b76 is now 6cdc9d72 (three places).

Needs a file change elsewhere (not made here; the files are outside this draft):
A. external/s05/BETA_CLOUD/README.txt: the "BLOCKED" paragraph (lines 5 to 18) is out of date (1be43835 admits the beta sets); step 3's `run --gate-set <set_ids.json> --gate-held <held> --prompts <b1_prompts.json> --group <g>`
   (line 65) and the `plan` command (line 63) need `--gate-set-name <name>` added (name per set from config/cloud_reference_sets.json, one of contradoc_val34, scitab_val2c, semtab_b30; confirm the key names in that file), as CLOUD_REFERENCE_PLAN.md line 359 states.
B. external/s05/BETA_CLOUD/plan.json: the three "gate_set" values (lines 10, 34, 58) read TO_BE_FILLED; set them to the BETA_VAL/cloud/<set>/set_ids.json paths and add a "gate_set_name" field per row for the flag; "cap_total_usd" (line 78) is 5.0 (D-1094) and
   should read 28.0 (D-1112); per-run "cap_usd" fields, if present, 2.49, 6.20, 22.64 (direct and reason alike); "tool" (line 79) gains `--gate-set-name`.
C. external/s05/BETA_CLOUD/forecast.py: chars_total spans both groups but is used as one group's input (overstates input about 2x; a safe bound, so it is the cap basis here); change only if the lead wants group-exact caps.

Mismatch notes from the first fill that stay true: gate_score.py at fc3ff657 (7d325ee5) reads a paid run on the frozen claim set only; the declared-set cloud read is in the lead-branch file 74d6c3d0 (now the scorer of record by D-1114).
D-1110 says B1 stays tuned; D-1111 supersedes it (bare Phi-4 base); the text follows D-1111.
