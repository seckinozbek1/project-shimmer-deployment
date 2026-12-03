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
  is a separate line, bullet "Cloud code line" below (TO_BE_FILLED_LEAD: the decision on which commit it runs from).
- Controller binding: each sealed bundle's execution_manifest.json and seal.json bind it to the controller source hashes at the
  bound commit (CONTROLLER-BINDING); the seal job's record of each reading (request.run) is named here with its SHA-256 after the
  seal: BETA_CD_VAL TO_BE_FILLED_AT_SEAL, BETA_ST_A TO_BE_FILLED_AT_SEAL, BETA_ST_B TO_BE_FILLED_AT_SEAL.
- Files read now, LF-normalised SHA-256 (CR removed), read with `git show <commit>:<path>` at fc3ff657 and at the lead branch HEAD
  ff2c5b76 on 30 Nov 2026: equal at both for every file below except the two named in "Cloud code line"; the values below are the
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
    commits 033c65dd and 81556372, merged as 1be43835 after a blind MERGE-OK review); the values at HEAD ff2c5b76 are in "Cloud code
    line". cloud_reference_b1.py and cloud_reference_builds.json are no longer used by these readings (D-1110).
  - Scorers: benchmark/adapters/contradoc/adapter.py f98697ce22df6ab690e43af09cc7a5918a46a4679118171581be30f4bf5a2161;
    benchmark/adapters/scitab/adapter.py 2e7212aad0fd4f2c6e139a6f06cb700a0f6119deaec70946217f35d0c927cbaa;
    benchmark/baselines/gate_score.py 7d325ee51dfde16d5ae689d5926ca179a301ee77e46c1edb3e28d777f0451abb;
    benchmark/baselines/either_test.py c313fb757230480b8e520b147bfaa0ad0ae751c946f3e09cbfd4383758fe613e;
    tools/chance_test.py ac360e3e983f0bf048d689166fd90cc0830b032906a8ab5fa273c49d45ea8061.
    gate_score.py at fc3ff657 reads a paid cloud run on the frozen claim set only (line 221); a declared-set read needs the lead-branch
    value in "Cloud code line". Which of these role B's scoring of the three readings calls, and its own scorer hashes:
    TO_BE_FILLED_AFTER_ROLE_B.
  - Graph off (D-1096): config/ontology_runtime.json 5e14c92a109bd4f0092057fac9b02c303c9dd6c45286428969e5530d22eaca37 (mode off).
- Cloud code line (D-1110, D-1111, D-1112; TO_BE_FILLED_LEAD: the lead's decision on the commit the cloud run and the cloud read use, see the
  report's cloud-commit options). The declared-sets code is NOT in fc3ff657. It is in the lead branch from 1be43835:
  benchmark/baselines/cloud_reference.py 6ab17dd84df95f9ce6c9377542df62c7ad522b5aa91659023a6239b48def2371 (fc3ff657:
  35e9925d2ea302bef7d2488e69585a82e604c5ac32394195371fb172391df3f2), benchmark/baselines/gate_score.py
  74d6c3d0869d037b70d92fba5a22b5de6abed77a5ccd3ccc3689fdc0ad284957 (fc3ff657: 7d325ee51dfde16d5ae689d5926ca179a301ee77e46c1edb3e28d777f0451abb),
  config/cloud_reference_sets.json 0874390eaafef3879b8f94561c6fc29c8be70b39dd900d964cd76c812a795629 (absent at fc3ff657), at HEAD
  ff2c5b76 (the lead branch moves; the commit actually used is TO_BE_FILLED_LEAD and the three hashes are read again from it). Neither
  file is one of the controller's bound files (tools/prepare_ordinary_final_run.py CONTROL_FILES, lines 208 to 229), and no bound file
  differs between fc3ff657 and ff2c5b76 (checked by `git diff --stat` over the CONTROL_FILES, the runner, the B1 files and the scorers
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
    item for item), one run a group a reading, the registry seat model resolved live; prompt digests per reading TO_BE_FILLED_AFTER_ROLE_B (TOKEN_COUNTS.json prompt_digest_cloud and prompt_digest_bundles, which must be equal; the SHA-256 of each cloud/<set>/b1_prompts.json likewise).
    The comparator is the better cloud group by the same rule (gate_score.cloud_reference_arm's rule, choice_read.choose_group).
  - Answer forms (D-1107): ContraDoc as is, undecided, empty, refused or unparsed counted wrong; SciTab A on the same three-label prompt
    scored two-class, a not-enough-info answer a miss for its gold class (D-380); SciTab B three-class macro-F1.
  - Comparator rule (D-554, D-1110): per reading and arm, the higher measure of judge_direct and judge_reason in the reading's metric,
    a tie to judge_reason, a group past D-241's abstain floor no comparator; fixed here before any reply.
- Cloud cap (D-1112 item 2, Seckin 30 Nov 2026 01:51, G-20261130-0151; D-1113): 28 USD in all for the cloud arm of these three readings
  (supersedes D-1094's 5.00 for them), inside the 120 USD Claude API total of D-1112 item 1, spent only from the credit already on the
  provider account (D-1113), and each run checked before its start against the organisation monthly limit of 100 USD (reset 1 Dec 2026
  03:00 Istanbul; November use in the spend store 30.89 USD at D-1113): a run that could pass 100 before the reset waits for it. The
  per-run --cap-usd of each of the six runs: TO_BE_FILLED_LEAD (see the report: the six worst cases sum to 57.7 USD, above 28). Six runs, in the order cd, st_a, st_b judge_direct, then cd, st_a, st_b judge_reason,
  one at a time, each with its own FOR_SECKIN heading and evet line (D-1112 item 2; D-401 item 3a; the headings and times TO_BE_FILLED_LEAD, written only after his word). cloud_reference.py starts a group only when its
  whole worst case fits its cap; worst cases on assumed counts: cd 2.86, st_a 5.91, st_b 20.09 USD a group; expected 14.7 to 20.7
  USD for all six (BETA_CLOUD/forecast.py, assumed counts; role B's TOKEN_COUNTS.json replaces them: TO_BE_FILLED_AFTER_ROLE_B). A cap is never raised after a reply exists.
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
     on the claim set only (fc3ff657 gate_score.py line 221). Open: which commit the cloud run and the cloud read use (TO_BE_FILLED_LEAD).
  2. The cloud cap total is decided (28 USD, D-1112); the per-run caps and each evet line are open (TO_BE_FILLED_LEAD), because each run
     needs its whole worst case as room (about 58 USD in turn for all six, about 29 for the three direct runs) against 28 USD in all.
  3. The B1 minutes (5.0, 7.0 and 12.5 min an entry, two groups) are estimates from DECISIONS line 569 and the 13 Nov B1CO and B1SC
     costs (Phi-4 base; reasoning about 37 s a short prompt, D-277; the per-prompt rates 0.45 and 0.37 min are the measured B1CO and B1SC averages over both groups), not a measured paired run on these sets.
  4. The B1 checkpoint of both groups: DECIDED, D-1111. The bare Phi-4 base (unsloth/phi-4-bnb-4bit, checkpoint base) in J1's config unchanged
     (doc_judge_prompt_j1.json 5455a87b..., GATE_ATTEMPTS.md line 20), as the 13 Nov read behind the D-842 bars ran; D-1107's tuned checkpoint is
     superseded. Not open any more.

---
NOTES FOR THE LEAD (not part of section 12; delete before the text goes into BETA_PREREG.md)

Placeholders left, by kind:
- TO_BE_FILLED_LEAD: the section's time and decision id; the commit of the cloud code line and its three re-read hashes; the six per-run
  --cap-usd values; the six FOR_SECKIN headings and evet times.
- TO_BE_FILLED_AT_SEAL: the three request.run record SHA-256 values (BETA_CD_VAL, BETA_ST_A, BETA_ST_B).
- TO_BE_FILLED_AFTER_ROLE_B: the cloud prompt digests per reading (and each b1_prompts.json SHA-256); role B's token counts replacing the
  forecast assumption; role B's scorer hashes and which scorers it calls.

Mismatches between the draft's text and the records (rules not rewritten):
1. The draft names HEAD 2bc881b4 and 15e5afb6; the lead branch HEAD is now ff2c5b76. All listed hashes were re-read at fc3ff657 and at
   ff2c5b76 and are equal except cloud_reference.py and gate_score.py. The draft's cloud_reference.py hash is the fc3ff657 value.
2. Open item 1 (cloud_reference.py admits no beta set) is true at fc3ff657, false at the lead branch (1be43835); its line numbers 307 to
   309, 353, 1494 and 219 are fc3ff657 numbers (lead branch: gate_selection near 310 to 340, gate_score.cloud_arm line 334).
3. The draft's scorer list pins gate_score.py at 7d325ee5; a declared-set cloud read (gate_score.cloud_arm, cloud_reference_arm) exists
   only in the lead-branch file 74d6c3d0. Either role B reads the cloud with judge_read.b1_rows and choice_read.choose_group (unchanged,
   equal at both commits) or section 12 names the lead-branch gate_score.py as a scorer.
4. The cap: the draft's "TO_BE_FILLED (open item 2)" asks for 5.00 against D-1094; D-1112 item 2 gives 28 USD in all. The six worst cases
   (BETA_CLOUD/README.txt) sum to 57.7 USD, so 28 in all and "a group starts only when its whole worst case fits its cap" cannot both be
   read as a per-run cap each; see the report.
5. external/s05/BETA_CLOUD/README.txt step 3 and plan.json give a `run --gate-set ... --gate-held ...` command with no
   `--gate-set-name <name>`; at the lead branch the declared set needs `--gate-set-name` (CLOUD_REFERENCE_PLAN.md line 359), without it the
   frozen claim-set pin refuses the beta sets. BETA_CLOUD/README.txt still says BLOCKED. Not edited here.
6. D-1110 says B1 stays tuned; D-1111 supersedes it (bare Phi-4 base). The draft already follows D-1111; D-1107's tuned line is not used.
7. The draft's cloud order says "judge_direct first" per D-1110 and D-1112; both agree. No mismatch.
8. The draft's section 12 text says the launch folders' preflight looks for the heading `## 12.`; the draft's section header is
   "## 12." (kept).

