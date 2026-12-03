## 12. Bound items of the ContraDoc and SciTab readings (written 2026-11-30 07:05 +03:00, D-1116; sections 1 to 11 are not edited)

Written before any reply of the three readings exists. Completes section 10's "Bound items" line.

- **Correction of section 10 (D-1110, D-1111: the one system is the bare Phi-4 base in J1's config).** Section 10's "B1 (the bare model, one pass)" is read as one pass per comparator group:
  for the ContraDoc and SciTab readings both B1 and the cloud arm run the two groups judge_direct and judge_reason on the same B1
  prompts, and the better is taken, a tie to judge_reason, a group past D-241's abstain floor no comparator (D-554, D-556; the
  form the D-842 bar figures were made under, D-564: ContraDoc B1 52.5 and cloud 90.0 from judge_reason, SciTab B1 55.8 and cloud
  81.7 from judge_direct; GATE_SET.md section 8). The cloud arm runs through benchmark/baselines/cloud_reference.py (its groups),
  not cloud_reference_b1.py. If only one cloud group fits the operator's cap, judge_direct runs first and the reading says plainly
  that its cloud figure came from judge_direct alone (D-556). Section 10 itself is not edited.

- **Correction of section 10 (D-1115, D-395).** The "95 percent" interval of section 10 and of section 3 is read as the level of section 3's
  level rule: 1 - 0.05/2^k with k = 1, split over the two named claims of each reading (system against B1, system against the cloud), so
  0.9875 two-sided per claim. Section 10 itself is not edited.

- Bound commit: fc3ff657d1358aedbd8b1a913d330a47c0e439a8 (ROUTE_GATE_G_fc3ff657 ended green with its FREEZE_OK.json, 30 Nov 2026
  02:15 +03:00; counts in that file: 606 checks, 589 green, 6 skip, 11 known red (28, 31, 118, 121, 146, 193, 257, 325, 333, 338, 348),
  evidence SHA-256 108179294914036d006be2056a67f4e487455698fd202114aa59c345510b7fad). Tree: c6d1adc3b93d56ccacb7460022021e8b8753ab14
  (`git rev-parse fc3ff657^{tree}`, equal to the tree in FREEZE_OK.json). Frozen tag: v1.0-beta-freeze (annotated, tag object
  e2e1c579c340b6a0122ef9d73e0ae1c2b6af6b99, dereferences to fc3ff657d1358aedbd8b1a913d330a47c0e439a8; made by tools/loop/freeze_tag.py,
  tag_preexisting false). Freeze gate folder: external/s05/ROUTE_GATE_G_fc3ff657; its FREEZE_OK.json SHA-256
  652a12afcfb8e85d11bc5efc6933e511591bf0710db480c4084cf99e6442a7a2. Shimmer and B1 are sealed from this commit. The cloud arm's code
  and the scorer of record are one separate lead-branch commit, 70b357ce75cf109c194765bcb0087f5a126a9093 (bullets "Cloud code line" and
  "Scorer of record" below; D-1114, D-1115).
- Controller binding: each sealed bundle's execution_manifest.json and seal.json bind it to the controller source hashes at the
  bound commit (CONTROLLER-BINDING). The seal job's record of each reading (request.run of BETA_CD_VAL, BETA_ST_A and BETA_ST_B) exists
  only after its seal: its SHA-256 is written in a later dated section 13 of this file, after that reading's seal and before any reply
  of that reading. A reading does not start (no part launched, no reply read, no score) without its line in section 13.
- Files read now, LF-normalised SHA-256 (CR removed; every file below is stored with LF, so the stored bytes give the same value),
  read with `git show <commit>:<path>` on 30 Nov 2026 at fc3ff657 and at 70b357ce: equal at both for every file in this bullet
  (`git diff --stat fc3ff657 70b357ce` over them is empty); the two scorer files that differ are named in "Cloud code line":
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
    benchmark/baselines/replay_prompts.py a18b48ea9e392d2cff70c2a026661d4f95602aa0f672eeac224b4d51a593d91b (the B1 replay pass);
    benchmark/baselines/doc_judge_prompt_j1.json 5455a87be575178c40a77f7bd6b21afa1c23b25cba425d2ab44381f7330be99a (the config of both
    the cloud prompts (build_gate_prompts) and the B1 replay prompts (doc_judge.build --b1), D-1111, unchanged; the drafted tuned config
    is unused); benchmark/baselines/cloud_reference_prices.json d068009a44d410c17330af48527ef29d5e279d0f7a2d1dbc1bfc24beb8de1977;
    config/agent_registry.json 46c05a15fdd0bb28f1376c5f514679c31607acddb8b69c88209032085c9df4cf.
    cloud_reference_b1.py and cloud_reference_builds.json are not used by these readings (D-1110).
  - Graph off (D-1096): config/ontology_runtime.json 5e14c92a109bd4f0092057fac9b02c303c9dd6c45286428969e5530d22eaca37 (mode off).
- Cloud code line (D-1110, D-1111, D-1112, D-1114). The declared-sets code is NOT in fc3ff657. Under D-1114 the cloud runs from one named
  lead-branch commit holding 1be43835 and 81556372: that commit is 70b357ce75cf109c194765bcb0087f5a126a9093 (tree
  c64d47b06df3595487c30619e1c747e6c0e5be69), the same commit as the scorer of record; 1be43835, 81556372 and 033c65dd are ancestors of it
  (`git merge-base --is-ancestor`, checked 30 Nov 2026), and so is fc3ff657. The commit is fixed here and is not re-read from a moving HEAD.
  SHA-256 at 70b357ce (`git show 70b357ce:<path>`, LF bytes as stored): benchmark/baselines/cloud_reference.py
  6ab17dd84df95f9ce6c9377542df62c7ad522b5aa91659023a6239b48def2371 (fc3ff657: 35e9925d2ea302bef7d2488e69585a82e604c5ac32394195371fb172391df3f2),
  benchmark/baselines/gate_score.py 74d6c3d0869d037b70d92fba5a22b5de6abed77a5ccd3ccc3689fdc0ad284957 (fc3ff657:
  7d325ee51dfde16d5ae689d5926ca179a301ee77e46c1edb3e28d777f0451abb), config/cloud_reference_sets.json
  0874390eaafef3879b8f94561c6fc29c8be70b39dd900d964cd76c812a795629 (absent at fc3ff657). These differ from fc3ff657 by the recorded edit
  that admits the beta sets (commits 033c65dd and 81556372, merged as 1be43835 after a blind MERGE-OK review). The freeze gate never ran the
  declared-set code (check 339 in the lane and a blind MERGE-OK only); no new freeze gate is made (D-1114). Neither file is one of the
  controller's bound files (tools/prepare_ordinary_final_run.py CONTROL_FILES, lines 208 to 229 at 70b357ce: ordinary_final_watchdog,
  cloud_run_watchdog, cloud_run_common, ordinary_final_run, ordinary_final_cloud, ordinary_final_bound_cloud, lambda_experiment_provider,
  loop_budget_guard, loop/instance_reaper, loop/keep_awake, run_remote_experiment, loop/cloud_reference_spend, loop/shared_paths,
  loop/standing_orders_check, seal_route, asset_build). No bound file differs between fc3ff657 and 70b357ce: `git diff --stat fc3ff657 70b357ce --`
  over those sixteen files, tools/prepare_ordinary_final_run.py, tools/seal_route_driver.py, the B1 files above and config/ontology_runtime.json
  printed nothing (30 Nov 2026). So no seal made at fc3ff657 is affected. gate-prompts (build_gate_prompts) is unchanged between the two.
  Over benchmark/ and the scorer tools, the only files that differ between fc3ff657 and 70b357ce are beta_read.py and beta_read_checks.py
  (new), cloud_reference.py, gate_score.py, cloud_reference_checks.py and cloud_reference_steering_checks.py.
- Scorer of record (D-1115; supersedes the "gate_score.cloud_arm" wording of D-1114 item 1, which beta_read composes):
  benchmark/baselines/beta_read.py at commit 70b357ce75cf109c194765bcb0087f5a126a9093 (tree c64d47b06df3595487c30619e1c747e6c0e5be69,
  gate check 817) is the one scorer of record for all three arms (Shimmer, B1, cloud) of the three readings. SHA-256 at 70b357ce
  (`git show 70b357ce:<path> | sha256sum`, LF bytes as stored, no CR in any of them):
  - benchmark/baselines/beta_read.py eed0f5d1d15c826aeddcaecdb2c8aa6219e48afe43e7eef9dbc510a87fe40c67;
    benchmark/baselines/beta_read_checks.py b88648c4729dd03f2af4f1d3a5ef853d4fdcdc43ce8413194412231616ac3ae1.
  - Modules beta_read imports from the repository (at module level: chance_test, gate_score, score_negotiation, common.metrics; inside its
    functions: doc_judge, miss_diagnosis, judge_read, choice_read, pair_judge, reply_records) and the ones they call on its path:
    benchmark/baselines/gate_score.py 74d6c3d0869d037b70d92fba5a22b5de6abed77a5ccd3ccc3689fdc0ad284957;
    benchmark/baselines/cloud_reference.py 6ab17dd84df95f9ce6c9377542df62c7ad522b5aa91659023a6239b48def2371;
    config/cloud_reference_sets.json 0874390eaafef3879b8f94561c6fc29c8be70b39dd900d964cd76c812a795629;
    benchmark/baselines/judge_read.py a1bd53e9758413e42aba5914f8c7ac065140c15e1ba575279822c198bceb9038;
    benchmark/baselines/choice_read.py 442f5e578f0c4e4040239bef40105e7bbc48110c11659dd954b2e2bfde1eaf58;
    benchmark/baselines/system_test.py 9d9f63ac5083caef24b1492d90323b1771c43416efc0ef27c6f34d0d5c3d7153 (gate_score.system_arm's rows);
    tools/miss_diagnosis.py 505d9d724a6ac48987f96154f659cb381f14eee54928ca2043458083cf3448b8;
    benchmark/baselines/pair_judge.py 4748cc4f26f279dfe7afac071fe1517d2a7e9f46cf77d2cd616d95770f19d766;
    benchmark/baselines/doc_judge.py b116882d3daedd5010e7e7e275c6066f3c40faee1e59d0533ce08a05a5b79e66;
    tools/score_negotiation.py 53125b389ae8129c02adb5ccd850fe0f6c6419e6626590d84c942e6d1a18cc22 (bca, _pair_bca; RESAMPLES 10000, SEED 20261109);
    tools/chance_test.py ac360e3e983f0bf048d689166fd90cc0830b032906a8ab5fa273c49d45ea8061 (permutation_p, paired_p; SHUFFLES 10000, SEED 20261121);
    benchmark/adapters/contradoc/adapter.py f98697ce22df6ab690e43af09cc7a5918a46a4679118171581be30f4bf5a2161;
    benchmark/adapters/scitab/adapter.py 2e7212aad0fd4f2c6e139a6f06cb700a0f6119deaec70946217f35d0c927cbaa;
    benchmark/adapters/common/metrics.py c5c17d9bbb9641942cf4350b07b514bb9b0d63d8215ec9e2bc886db74a33bd38;
    scripts/reply_records.py 7815a79ade54c8296bc2cdbd905dd8230a5e841c023226884955010f8de4fab5;
    tools/score_corpus.py ab4806c8ebff245d5e60d15dddd55181b69af04eebffdc1ae5b726d9dfe17bcb (the one gold reader, through the adapters);
    benchmark/baselines/claim_guard.py 989bcfef8cb2a111399f9672d4a78127ed3b8e038e508a7bc419e4b394b36dc6 (imported by gate_score.cloud_arm);
    tools/loop/shared_paths.py 7f25cfadc54053b28ec16b098f3172b10bda4502549a5e3dea9bc9dc3053270c (imported by gate_score). Every other module
    these import in turn is held by the commit and tree ids above. benchmark/baselines/either_test.py (fc3ff657 value
    c313fb757230480b8e520b147bfaa0ad0ae751c946f3e09cbfd4383758fe613e) is not on beta_read's path.
  - Form (beta_read.py's argparse), one call a reading:
    `py -3.12 -X utf8 benchmark/baselines/beta_read.py read --reading cd|st_a|st_b --set-file SET_IDS --keys KEY [KEY ...]
    (--b3-session SESSION [--b3-session SESSION ...] | --b3-runs RUNS.json) --b1-pass PROMPTS RUN [--b1-pass PROMPTS RUN ...]
    --cloud-prompts B1_PROMPTS [--cloud-direct RUN] [--cloud-reason RUN] --k 1 --out REPORT.json [--log LOG]`.
    Exactly one of --b3-session and --b3-runs (else exit 2); --k must be 1 (else refused); a cloud run needs --cloud-prompts; the report
    file is written once (refused if it exists); any refusal exits 4 with ids replaced by <id>; the printed lines carry counts and figures only.
  - Delivery: role B receives commit 70b357ce as a verified git bundle (the commit id and tree id above checked on its side) and scores the
    three readings with that commit only, no other scorer and no local edit. Before each score beta_read writes, and prints, one line
    "<time> beta_read k=1 reading=<r> set=<name> set_sha256=<sha> logged before any score" to <REPORT>.k1.log (or --log), before any arm is
    read. Its report records the SHA-256 of beta_read.py, gate_score.py, score_negotiation.py and chance_test.py as read from disk; those must
    equal the values above (they do on an LF checkout; a CRLF checkout would show other values and is not the scored code).
  - Each arm's chain, as coded at 70b357ce:
    - Shimmer: the B3 batch entries of the sealed batch sessions (--b3-session: per entry miss_diagnosis._entry_identity, paired B1 entries
      left to B1, any other entry refused, two B3 entries for one document refused, miss_diagnosis.resolve_run to the run folder; an entry
      with no run counted as entries_without_run) or an explicit {document id: run folder} map (--b3-runs); then gate_score.system_arm
      (system_test.system_rows, each benchmark's declared scoring mode, D-476); every set item without a label is given a row through the
      scorer (judge_read.label_rows) as ABSTAIN, never system_test.every_item's CLEAR, and counted missing.
    - B1: for each --b1-pass, pair_judge.finished_pass(prompts, run) and judge_read.b1_rows; rows of another benchmark or group refused; per
      group (judge_direct, judge_reason) the rows over all bundles, an item answered twice refused, an item outside the set refused, absent
      items added as missing, labelled through judge_read.label_rows; gold rows as gate_score.cloud_arm makes them; each group measured by
      gate_score.measure; the group chosen by choice_read.choose_group (D-554); no comparator group gives B1 no figure.
    - Cloud: per group given, gate_score.cloud_arm(benchmark, prompts, run, keys, set file, group, steering=False) on that group's own run
      folder, with each unanswered item's reason read by doc_judge.read_file, the run's measurement file and reply_records through
      judge_read.b1_rows; both groups run: choice_read.choose_group; one group run: that group if within D-241's abstain floor
      (doc_judge.BAR_MAX_B1_ABSTAIN), recorded "only <group> was run: the cloud figure comes from <group> alone (D-556)"; a group not run
      is recorded "not run", never read as all-abstain; no group run gives the cloud arm no figure.
- Sets and settings, pinned (D-1115 item 4; gate_score.declared_set checks each against config/cloud_reference_sets.json before any score):
  cd: contradoc_val34, setting None (binary accuracy, ABSTAIN wrong), cluster = document; st_a: scitab_val2c, 2-class macro-F1, a
  not-enough-info answer a miss for its gold class (D-380), cluster = table; st_b: semtab_b30, 3-class macro-F1, cluster = table. Set files
  as in "Systems and arms" (set_ids.json SHA-256 values). Gold is read only through the adapters (tools/score_corpus.py and the two adapters
  above), the keys handed in as paths; no arm and no person reads a key.
- Named claims and level (D-395, section 3, D-1115 item 4): two named claims per reading, "system against B1" and "system against the
  cloud"; k = 1, so the reading's level is 1 - 0.05/2^1 = 0.975, split over the two claims: each claim's interval two-sided at 0.9875.
- Interval of record (D-1115 item 1): BCa paired cluster bootstrap (tools/score_negotiation.bca for each arm, _pair_bca for each claim),
  one part a cluster holding its (label, gold) counts, 10,000 resamples, seed 20261109, at 0.9875 two-sided (bca is called with that seed;
  _pair_bca takes no seed argument, and its 20261109 comes from score_negotiation.resamples_of's default, SEED). gate_score.compute's
  percentile interval (and its bar_a) is written beside it as information only, and only when both Shimmer and B1 have a figure.
- Chance tests (D-872, D-1115 item 2), cluster level, 10,000 shuffles, seed 20261121, beside every figure: ContraDoc through
  tools/chance_test.permutation_p (label shuffle over the documents) and paired_p (paired sign flip per document, two-sided) as they are;
  ContraDoc holds one item a cluster, so these respect the cluster and are the form of section 3's shuffle within each cluster. SciTab A and
  B: a label shuffle within each table, and a two-sided paired sign flip of whole tables against B1 and against the cloud. The chance p values
  are information only: no threshold is set on them and no claim turns on them.
- Bars (section 10, D-842; D-1115 item 3): each claim's point difference stated in words, "at least 10 points above B1" or "not at least 10
  points above B1", "at most 10 points below the cloud" or "not at most 10 points below the cloud"; compute's bar_a (lower end above 0)
  beside as information. Indicator only on these beta validation sets (section 4); only the closed final sets could carry the bars. Every
  report states the small sample beside the figure: 34 documents in 34 groups; 95 claims in 23 tables; 338 claims in 30 tables.
- Coverage first (D-871, D-1107): ABSTAIN, empty, refused, unparsed or missing each counts as not answered; an item missing in one arm is
  not answered in that arm. Over 5 percent of a set not answered gives that arm no figure on that reading, its count only. Below that, every
  item not answered is scored wrong (ABSTAIN) in the figure, the interval, the chance tests and compute alike; the answered-only figure is
  written beside it, named as such. Empty answers (section 6): per arm the count by reason, the ids in the report's listing, and the line
  "N of M empty (x percent)". SciTab B: a class below 5 gold rows gives its count only, no per-class F1.
- Systems and arms (D-1096, D-1107, D-1111):
  - Shimmer: exposed B3 bundles of the shipped topology at the bound commit (ContraDoc compare: passages; SciTab compare: cells).
  - B1 (D-1110, D-1107): the B1 bundles' one replay pass `[{"name": "groups", "replay": true, "args": ["--paths", "sdpa"]}]`
    (passes_b1.json; D-061 item 4, exposed B1 bundles only) over each bundle's b1/replay_prompts.json: B1's own two turns
    (b1_prompt.json, common/prompt.py) in both groups, form b1, rendered by doc_judge.build --b1 under the config named above; both
    groups on the bare Phi-4 base, unsloth/phi-4-bnb-4bit, checkpoint base (D-1111, as the 13 Nov read ran; the tuned checkpoint of D-1107
    is not used and no tuned pass runs). Prompts: ContraDoc 34 items x 2 groups = 68; SciTab A 95 claims x 2 = 190; SciTab B 338 x 2 = 676.
    sdpa and one-shot prefill (PREFILL-E, D-063). Each item's B3 and B1 bundles are sealed in one request a reading and run as `paired`
    batch entries, B3 then B1 (ordinary_final_cloud.batch_schedule). The B1 figure is the comparator's group as beta_read chooses it; the
    other group is reported beside it.
  - Cloud (D-1110): benchmark/baselines/cloud_reference.py at 70b357ce run, the same two groups on the same turns (gate-prompts on role B's
    held B1-layout build, J1's config; checked 30 Nov: the B1 replay prompts and the cloud prompts carry the same system and user turns
    item for item), one run a group a reading, the registry seat model resolved live; prompt digests per reading, from role B's
    TOKEN_COUNTS.json (SHA-256 203e58bc4e92a3136071fe89e6f4b04f2edc9878b3306f1b1e19bedbfb2ab9d1; MANIFEST.json SHA-256
    2c6bb4fb0b779321f75d9cc9a26cfde8d7fdbc9363ff2d688b51b47edf14ba09, commit fc3ff657), prompt_digest_cloud equal to prompt_digest_bundles in each:
    contradoc_val34 25e2982c2474234bba55eed0bdd1fe2aa4ab3cb6db3c7f39c4ac1d9e7d682ccb (b1_prompts.json SHA-256 5a28553a2cfeb80dc31116ae0ebb4d266f8b34a9a3a3403a650ef8286efa1448; 68 prompts, 34 documents; set_ids.json 27ddebf2d5473af5d48319a94a13ea0279f038586c46f602f142a55251865a05);
    scitab_val2c 8e5cb682d01e2b5f8e4d80c9beeb9760af7d2cce719c22910f3ddab671169d73 (a0d71d8c9c1a41b4067a1e88a42e2ff6a46abc36e8b6264e65f210676a3e6c87; 190 prompts, 23 documents; set_ids d6599eba3fb8803df5778e7fc448e375019b0b8cb6b881af17b8ede814da9c61);
    semtab_b30 45915499aa8d250350358a7f3cfed37d735fb7f38eee9556f03faea1426b25ac (8d0805e91eb587d40eff9d54262334e05106c7b9b06b1a9608b2fbe08a67ff79; 676 prompts, 30 documents; set_ids 6e9c780b9b2a8b4befc8e5504165c8a8d3184f413a7c88a37236efdf8c6bd550).
    Role B's token counts (counts only): characters over both groups 407,250 / 726,693 / 2,907,068; largest prompt 10,778 / 5,821 / 7,280 characters; largest document 21,391 / 126,247 / 172,740 characters (2 / 22 / 28 prompts); local Qwen tokens total 94,480 / 241,590 / 906,426, largest prompt 2,699 / 2,314 / 2,048, largest document 5,364 / 50,448 / 48,646; b1_prompt_sha256 25a7d40e... in all three, equal to the pin.
    The comparator is the better cloud group by the same rule (choice_read.choose_group), or the one group run, as "Scorer of record" says.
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
  (Caps are rounded up to the cent; they use the larger worst cases above rather than the 2.11, 5.53 and 19.97 USD that half of chars_total would give, so cloud_reference.py's group_fits check, which holds a run's whole worst case, never stops a run before its cap does.)
  Running rule (D-1114 item 2, recorded by the lead before each start, since the code checks only the 120 USD ceiling): a run starts only if the closed actual spend of the
  earlier beta cloud runs plus its own cap is at or under 28 USD. Order: judge_direct on cd, st_a, st_b, then judge_reason on cd, st_a, st_b; a run that no longer fits is not
  started, never squeezed or raised, and its reading says its cloud figure comes from judge_direct alone. Room needed before each start (28 minus the cap): cd 25.51, st_a 21.80, st_b 5.36 USD of closed
  actual spend at most (the same numbers for the judge_reason runs). The six caps sum to 62.66 USD, so all six cannot be certain to start; st_b needs the closed cd and st_a direct runs together at 5.36 USD or less,
  and a judge_reason run starts only if the closed total of all runs before it allows it (st_b judge_reason needs the closed total of the five earlier runs at 5.36 USD or less, which st_b judge_direct's
  own actual spend makes unlikely; it is not started if it does not fit). Start: after 1 Dec 2026 03:00 Istanbul (the organisation limit reset, D-1113), each run also checked against the December figure.
  Six runs, one at a time (D-1112 item 2; D-401 item 3a; D-1114 item 3): each cloud run starts only under its own FOR_SECKIN heading with the operator's evet line, and that heading and line are recorded in a dated section 13 line before that run starts.
  Role B's token counts replace the earlier assumed counts (cd 2.86, st_a 5.91, st_b 20.09 USD a group on assumed counts). A cap is never raised after a reply exists.
- Rented forecast (tools/loop/step_cost.py, A10 1.29 USD an hour, x1.3, asset copy MATCH; each step under 5 USD with and without the
  asset copy, D-708; two B1 groups on Phi-4 base, D-1110, D-1111): BETA_CD_VAL seal 0.95 and five parts (7, 7, 7, 7, 6 documents) 3.16 x 4 and 2.77, total
  16.35 USD; BETA_ST_A seal 0.84 and three parts (8, 8, 7 tables) 2.94, 2.94, 2.63, total 9.34; BETA_ST_B seal 0.87 and eight parts
  (4, 4, 4, 4, 4, 4, 3, 3 tables) 2.71 x 6 and 2.15 x 2, total 21.44. All three 47.13 USD (one B1 pass was 37.98). Estimates; make_plan.py
  reprices after staging; actuals replace them in the score reports. The B1 minutes behind these figures (5.0, 7.0 and 12.5 min an entry,
  two groups) are estimates from DECISIONS line 569 and the 13 Nov B1CO and B1SC costs (Phi-4 base; reasoning about 37 s a short prompt,
  D-277; the per-prompt rates 0.45 and 0.37 min are the measured B1CO and B1SC averages over both groups), not a measured paired run on
  these sets.
- Order: (1) the freeze gate green and tagged, this section committed and backed up; (2) the role B request (Shimmer workloads with their
  B1 items, the cloud builds, token counts), and commit 70b357ce sent to role B as a verified git bundle; (3) build.py and make_plan.py in
  the three folders, forecast.py; (4) the three seal requests and seals, one after another on a quiet ledger (launch chain); after each seal,
  section 13's line for that reading (its request.run SHA-256), then that reading's parts side by side; the six cloud runs one at a time on
  the laptop from 70b357ce, judge_direct first, beside the rented parts, each after its evet line; (5) role B scores each reading once with
  beta_read.py at 70b357ce (k = 1, logged before the score is read), all three arms on the same items, coverage first (D-871).
- Decided items:
  1. Cloud code line: decided (D-1114); the commit is 70b357ce, named above with its three hashes.
  2. Scorer per arm: decided (D-1115); beta_read.py at 70b357ce for all three arms, named above with its module hashes.
  3. Cloud cap: the total is decided (28 USD, D-1112) and the per-run caps are set (2.49, 6.20, 22.64 USD). The six caps sum to 62.66 USD
     against 28 in all, so the running rule decides which runs start; each run's evet line is recorded in section 13 before it starts.
  4. B3 loader: role B scores with --b3-session first. Only if beta_read refuses that form (miss_diagnosis._entry_identity finds an entry
     that is neither a B3 entry named <benchmark>_<document id> nor a paired B1 entry) does it score with --b3-runs, the {document id: run
     folder} map taken from the sealed batch entries. Both the refusal and the map's SHA-256 are recorded in that reading's section 13 line
     before its score is read. A refused --b3-session call writes no report and reads no score, so it is not a look, although its k = 1
     log line stays in the log beside the second one.
  5. The B1 checkpoint of both groups: decided (D-1111), the bare Phi-4 base (unsloth/phi-4-bnb-4bit, checkpoint base) in J1's config
     unchanged (doc_judge_prompt_j1.json 5455a87b..., GATE_ATTEMPTS.md line 20); D-1107's tuned checkpoint is superseded.
