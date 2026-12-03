# DRAFT request to role B: keyless bundles for the beta's three validation readings, Shimmer, B1 and cloud (not sent)

Written 2026-11-30 by a lead helper; extended the same day for B1 and the cloud arm (D-1107), then for both comparator groups
(D-1110). Not placed, not started. Not to be sent before benchmark/baselines/cloud_reference.py admits the beta sets (a recorded
code change; BETA_CLOUD/README.txt) (the B1 checkpoint is decided: D-1111, bare Phi-4 base, J1's config unchanged).
Placing it under `_xfer\lead_to_B\beta_val\` with the verified git bundle of the bound commit, and starting the session
(tools/loop/role_starter.py, role_start_check PASS, at most two role sessions at once), are the lead's steps, after the
freeze gate is green and tagged and BETA_PREREG section 12 is written. Unpaid: no model call, no API call (token counts
below are local only), no rented machine.

Decisions: D-1096 (three systems, graph relations off), D-1097 (the three readings), D-1098 (34 ContraDoc documents,
the 6 hit documents never run), D-1107 (B1 and the cloud on benchmark/baselines/b1_prompt.json
and its parser unchanged; the answer forms per reading), D-1110 (both arms run judge_direct and judge_reason on the
same B1 prompts, the better taken; the cloud through cloud_reference.py), D-1111 (B1 is the bare Phi-4 base, unsloth/phi-4-bnb-4bit, checkpoint base, in benchmark/baselines/doc_judge_prompt_j1.json unchanged, SHA-256 5455a87be575178c40a77f7bd6b21afa1c23b25cba425d2ab44381f7330be99a, built by doc_judge.py build --b1; no tuned config; your b1/items.json and prompt digests are unaffected, the lead renders the replay prompts), BETA_PREREG.md sections 10 and 11 (sets, digests, voids).

Bound commit: fc3ff657 (full id fc3ff657d1358aedbd8b1a913d330a47c0e439a8; tree c6d1adc3b93d56ccacb7460022021e8b8753ab14; frozen tag
v1.0-beta-freeze, annotated, made on that commit by tools/loop/freeze_tag.py on 30 Nov 2026 02:15 +03:00; freeze gate
external/s05/ROUTE_GATE_G_fc3ff657, FREEZE_OK.json SHA-256 652a12afcfb8e85d11bc5efc6933e511591bf0710db480c4084cf99e6442a7a2).
Build everything, including `cloud_reference.py gate-prompts`, at this commit and no other (the lead's branch is ahead of it; gate-prompts
is byte-identical in both, build_gate_prompts is unchanged by the declared-sets merge).

0. Code store first (before step 1). Use your own code store, the one your QUICKSCORE3 session scored from at d12da1cd. The verified
   git bundle `shimmer_beta_freeze.bundle` (8,721,285 bytes, SHA-256 0682f2fa39e16a3c17e481d548748cbbc6c1962ee8712ce0413927773db26f42) sits beside this
   request in `_xfer\lead_to_B\beta_val\`; it holds ref `refs/heads/xfer/beta-freeze-fc3ff657` (fc3ff657d1358aedbd8b1a913d330a47c0e439a8) on prerequisite d12da1cd.
   In that store run, in order:
   - check the file's SHA-256 and size against the two values above; a mismatch is a STOP;
   - `git bundle verify <bundle>`; a non-zero exit (for example a missing prerequisite) is a STOP: report the exit code and do nothing else;
   - `git fetch <bundle> refs/heads/xfer/beta-freeze-fc3ff657:refs/remotes/lead/beta-freeze`;
   - `git rev-parse refs/remotes/lead/beta-freeze` must print fc3ff657d1358aedbd8b1a913d330a47c0e439a8, else STOP;
   - every build below reads its code from that commit: a detached worktree of it, or `git checkout --detach refs/remotes/lead/beta-freeze` only if the store is clean (else use a worktree).
   Change no other ref. Then go on with step 1.
1. Build at the bound commit, from the code store of step 0, one keyless bundle per scoring unit,
   in the sealer's layout (`workload/_review_targets.json` at the top, as BUNT):
   - `contradoc_val34`: the 34 documents of BETA_PREREG section 10 (ids SHA-256 bde0be2b..., sorted, LF, no trailing
     LF), one bundle a document, `benchmark/adapters/contradoc/adapter.py build --rule-declaration "compare: passages"`.
     Never build, stage or copy any of the 6 removed documents (ids 33464225...). If a chosen id is missing or any of
     the 6 is in the build, STOP.
   - `scitab_val2c`: the 23 tables of scitab_val2c (8 papers b5e327d1..., 95 claims b3f7ce7a...), one bundle a table,
     the SciTab adapter with `--rule-declaration "compare: cells"`, the two-class setting the reading declares.
   - `semtab_b30`: the 30 SEM-TAB-FACTS tables of BETA_PREREG section 11 (tables 32d3690e..., claims 3872b3d0...,
     338 claims), one bundle a table, `compare: cells`, three classes. If the SciTab adapter at the bound commit
     cannot build this source in the sealer's layout, STOP and report that only; do not change code.
1b. B1 items in every bundle (D-1107, D-1110; the lead renders each bundle's two-group B1 replay prompts from them with
   doc_judge.build --b1, so you build no B1 prompts file for the bundles): beside `workload/`, write
   `b1/items.json` in each bundle: the B1 items of that bundle's one document, in `benchmark/baselines/bare_model.py`'s
   items form (`load_items`: rows with `document_id`, `item_id`, `rule_id`, `benchmark`, and the item text fields the
   b1_prompt.json renderer reads). Keyless: no label, gold, answer, expected, truth, verdict or key field (the lead's
   build.py refuses a row with such a field name). `benchmark` is `contradoc` for contradoc_val34 (exactly one item a
   document) and `scitab` for both SciTab sets (scitab_val2c 95 items over its 23 bundles, semtab_b30 338 over its 30;
   the scitab entry asks three labels, scored two-class for scitab_val2c by D-1107 and D-380). The rows must be the
   items B1 would be asked on that bundle at the bound commit: render each one with `bare_model.render_system` and
   `render_user` on the bundle's own workload (no model loaded) and STOP if any row fails to render. List
   `b1/items.json` in the manifest like every other file of the bundle.
1c. Cloud builds, one a set, in the gate-held layout `benchmark/baselines/cloud_reference.py gate-prompts --held` reads (D-1110;
   as held_D-S100's quick builds are): `cloud/<set>/held/` holding one folder a document (the document's bundle, the layout
   doc_judge.build reads: `_review_targets.json`, `context/`, `conventions/`) and one shared `cloud/<set>/held/items.json` (every item
   of the set, the same rows as the 1b files together); `cloud/<set>/set_ids.json` in gate_score.set_items' shape (contradoc:
   `{"contradoc": [{"item_id", "document_id"}, ...]}`; scitab: `{"scitab": [{"document_id", "item_ids": [...]}, ...]}`), keyless;
   and `cloud/<set>/b1_prompts.json`, written by `py -3.12 -X utf8 benchmark/baselines/cloud_reference.py gate-prompts --held
   cloud/<set>/held --out cloud/<set>/b1_prompts.json` at the bound commit (no provider call; J1's config, both groups, form b1).
   STOP if it does not hold exactly one judge_direct and one judge_reason prompt an item, under the document set_ids.json lists.
   Keyless as above. The cloud run itself refuses a prompts file that is not that rebuild byte for byte.
2. Deliver keyless only to `_xfer\B_to_lead_dev\BETA_VAL\`:
   - `<set>/<neutral bundle name>/` for each of the three sets (names: letters, digits, `_` or `-`, at most 32;
     no document, table or claim id in a name; no answer_key, label, gold or key file anywhere), each holding
     `workload/` and `b1/items.json`;
   - `cloud/<set>/held/`, `cloud/<set>/set_ids.json` and `cloud/<set>/b1_prompts.json` for each of the three sets (1c);
   - `MANIFEST.json`: `{"commit": "<8 hex>", "sets": {"<set>": {"bundles": {name: {member path: SHA-256}}, ...}}, "cloud": {...}}`
     where each set entry also carries exactly these fields, which the lead's build.py holds to BETA_PREREG:
     - contradoc_val34: `ids_sha256` bde0be2b460d7a764383d010939c5fa55bdfca1c84510e4c6789da83cf689a05,
       `ids_sha256_lines` c40d9edf46ad83fb244ffb869bc49a1ca25a4f8aee2ab1f4f3fcd0dfe47bb21a,
       `removed_ids_sha256` 334642252f8d0b8b760cc1115eec5a4d02769dd74a94fbbaeff1fc4d293f8066,
       `source_units_sha256` 49e6bdf768d122d0c2c706875c660772b7660066fc9b77550247cf99e2132766,
       `source_items_sha256` 770df322e7a88065de1502640f2a4d366981b1e29063d9ea515bffb2ee94aae0;
     - scitab_val2c: `claims` 95, `papers` 8, `papers_sha256` b5e327d171a55131a6b67e3aedb4e62fcfa05340bbf0acb58d333d648b93ca51,
       `claims_sha256` b3f7ce7a248e188a30d426b40d4bae287bad89ca80388e091223cf4880e345c8, `class_setting` 2;
     - semtab_b30: `claims` 338, `articles` 25, `tables_sha256` 32d3690e3dda8588fa4a79533c6d80988a3b2c7f077786608f3dc273d3ca5958,
       `tables_sha256_lines` 5270abe74f9bc5dd89051289327b5f6d67efeb210c1f07541e0e96ec82615a3a,
       `claims_sha256` 3872b3d0b538ff467f487ff9d5723196957434482832c8ff2d1202520b668ca6,
       `claims_sha256_lines` 5ea036f378f63b23de73f0ea6eb6ed297ce2da2e1b46cbb2d355acc8a49328f9, `class_setting` 3.
     `cloud` is `{"<set>": {"set_ids_sha256": ..., "b1_prompts_sha256": ..., "prompt_count": N, "documents": N, "items": N,
     "files": {path: SHA-256}}}` (prompt_count is twice items: two groups).
   - `TOKEN_COUNTS.json` (counts and digests only; no text, no id), per set, over the cloud prompts of 1c
     (`cloud/<set>/b1_prompts.json`, system turn and user turn, both groups, b1_prompt.json at the bound commit):
     `prompts` (both groups), `prompts_per_group` (one an item), `documents`, `prompts_max_document`, `chars_total`, `chars_max_prompt`, `chars_max_document` (the largest sum over one document's
     prompts), the same three with the pinned local Qwen tokenizer offline (`qwen_tokens_total`, `qwen_tokens_max_prompt`,
     `qwen_tokens_max_document`), `b1_prompt_sha256` (LF SHA-256 of b1_prompt.json, expected
     25a7d40ef1f7e90a6491501bf146611ac808efd900016bcf5f0ea53d8c4f29dd), and the prompt digest (SHA-256 of the sorted
     per-prompt SHA-256 of system + LF + user, joined by LF) twice: `prompt_digest_bundles` from `doc_judge.build --b1` (J1's config unchanged, D-1111, form b1
     kept) over the 1b bundles' workloads and items, and `prompt_digest_cloud` from `cloud/<set>/b1_prompts.json`; the two must be
     equal (the system and user turns do not depend on the group's model). The keys of TOKEN_COUNTS.json are the set names. No Anthropic count_tokens call (that is a provider call); the lead converts characters to a cost bound.
   - Keep the bundle-to-id map and the answer keys in your sealed pool; you score the three readings afterwards, for all
     three arms (Shimmer B3 and B1 from the lead's after.cmd deliveries, B1 from each bundle's replay pass folder
     evidence/b1/groups, the cloud from its run folders), B1 and the cloud each by the comparator rule (judge_read.b1_rows,
     choice_read.choose_group: the better group, a tie to judge_reason, D-241's abstain floor), the other group beside it.
   - Last: `BETA_VAL_DONE.json` beside the folder: `{"status": "DONE", "manifest_sha256": "<SHA-256 of MANIFEST.json>",
     "token_counts_sha256": "<SHA-256 of TOKEN_COUNTS.json>"}`.
3. Looks: building is not a look; record the look counter of each set as 0 in your own records. Report counts and
   digests only (bundles, files, claims a set, the TOKEN_COUNTS figures), then STOP.
