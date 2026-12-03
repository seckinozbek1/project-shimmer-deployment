# Active-learning round 1: pre-registration (FINAL, 2 December 2026)

Status: FINAL (2 Dec 14:24, lead), revision 3 (blind review 1: 24 gaps, 6 blocking, all applied under the lead's decisions of 2 Dec;
blind review 2: 19 findings, all applied 2 Dec, rows script benchmark/baselines/al1_rows.py committed in 7812f06e).
Written 2026-12-02 by a lead helper under D-1161 from the plan docs/loop/stages/drafts/ACTIVE_LEARNING_ROUND1_PLAN_20261202.md
(commit 12563258), for G-20261202-1236 (Seckin 12:25, through the supervisor), rule 21 and its addendum (D-1149),
D-1150 and D-1152 (the quote-checked system is Shimmer), D-1164 (hard limit 750 USD, nothing heavy on the laptop).
No arm launched or read for this text: the set is drawn (section 3) and the smoke ran on one item outside it
(section 6); no test reply exists. It becomes FINAL when
every TO_FILL slot below is filled, the second blind review has been answered, the power of section 5 is recomputed
from the drawn counts, the smoke of section 6 has picked the form, and the file's SHA-256 and commit are written into
DECISIONS with the forecast line and the read time, before the first launch of the arms. Negotiation attempt 4 keeps
priority over this round for helpers, machines and money. Issue: #350
(https://github.com/seckinozbek1/project-shimmer-deployment/issues/350).

## 1. The question

Does quote-checked Shimmer, with the prompt form picked under section 6 (the 22 panel examples and three lesson lines,
full or compact), do better than quote-checked Shimmer without it, on table statements no arm has seen?

- Headline: D = BA(QS-after) minus BA(QS-before) at the 5 percent budget, paired on the same statements, with its
  interval. D and its interval are always computed and written. Any gate result (outcome word 1, a stopped run, a
  missed read time) is written beside D, never in place of it.
- Beside it: D at budgets 0 and 10 percent and in strict accuracy; B3-after minus B3-before (the pipeline part alone);
  and the no-harm differences QS-after minus B1 and QS-before minus B1 (G-20261202-1201: public benchmarks are a
  no-harm check; negotiation stays the main measure). The side measures (D at budgets 0 and 10 percent, D in strict
  accuracy, B3-after minus B3-before) are reported with their intervals and carry no outcome word; only D at the 5
  percent budget carries the outcome words of section 5, and only the two no-harm differences carry the no-harm words.
- The model-plus-panel figure of the 22 examples themselves (role B, REQ-BUDGETED-NP-PANEL) is escalation accounting
  only, labelled "model plus AI panel (not human, not the model's own score), post hoc". It is never a figure of this
  round.
- Selection line, on every QS figure: "the quote-checked system was selected on these test sets (D-1150); this round's
  items are new to it".

## 2. The change (one "after" change)

- Where: the JUDGE agent's `cell_claim` template, `config/cell_selection.json` `decision.template` (line 22 at
  e9cccd287d64a628b7b1bc546bc901fdcb00941c), the whole prompt of the table verdict in the pipeline part (B3) of the
  quote-checked system. Python fills it; nothing else is sent. The replay's claim form
  `benchmark/baselines/choice_judge_prompt.json` `choice.forms.claim.template` is set to the same text, as check 326
  requires (check 326 PASS run alone on the after commit).
- What: a fixed block placed before the unchanged task text:
  1. a two-line head saying worked examples follow and were answered by a review panel;
  2. 22 worked examples, each in the live form (CELLS, CLAIM) followed by "Answer: Yes", "Answer: No" or "Answer:
     Unclear" (panel supports, refutes, not sure: 5, 7 and 10). Cells per example come from the live selector
     `cell_selection.select` with no embedding model (21 by small_table or whole_table; q017 is refused by a tie and is
     shown as its whole caption and table text, recorded);
  3. three lesson lines under "Guidance drawn from the panel's notes", written from the notes of q005, q012, q015,
     q017 and q018 alone, before any test item was drawn, verbatim:
     - "If the claim uses a term, an abbreviation or a distinction that the cells do not show, answer Unclear."
     - "If the figures shown go against the claim, answer No, even when the table gives no scale or test."
     - "If a label appears in more than one row, judge the claim on the row its wording names most literally."
  4. the line "THE TASK", then the unchanged live template.
- Unchanged: the answer set (Yes, No, Unclear), the measured `cell_claim` threshold (measured without examples; its
  shift is reported through the Unclear share, not corrected), every other file, the pin and the install lock.
- Provenance: the example answers come from cloud models (2 Fable + 1 Opus, blind, majority, supervisor-checked);
  docs/loop/private/ESCALATION_ANSWERS.md SHA-256 8437704f906e8816d82e297d1d521616b57506c0e87367cc4a55d807927d2282,
  docs/loop/private/ESCALATION_QUEUE.md SHA-256 fd30283489cc736dfbeaf5571ec3100f4b4cf5439a41090a5ff0470c816be7d0.
  "After" is partly taught by a cloud panel; every figure says "examples labelled by an AI panel, not human". No gold
  label was read to build it. Panel cost: no rented machine and no metered API call (labelled in the supervisor chat).
- Built by `tools/al1_build_examples.py` on branch `al1/after` (worktree .claude/worktrees/al1-after):

| Item | Value |
|---|---|
| After commit (B3-after runs here) | 41792ec7bead77e006730a0bf7596cf5cbfb720c, parent e9cccd287d64a628b7b1bc546bc901fdcb00941c, tree 677d8ebeaa74943b93ad4431dfaddad56301211d |
| Diff e9cccd28..41792ec7 | 3 files: config/cell_selection.json, benchmark/baselines/choice_judge_prompt.json, tools/al1_build_examples.py |
| Full form template text SHA-256 (22 examples, 32,465 characters, about 8,100 tokens at 4 characters a token) | 98c75563772ec1fdbe1ddbe06080145659f82a7be26bd6a1da1981cfe28614e2 |
| config/cell_selection.json at 41792ec7 | de6e7cd07a81df425241ef31de7fd6b95ef4f0bb131847d889f2fb91faab9940 |
| benchmark/baselines/choice_judge_prompt.json at 41792ec7 | b5fed0f768755c670eb7a6c4f8f285aea2b8d2b542ae6fc8a5c4cdb535a33f11 |
| tools/al1_build_examples.py | 8b04f778369b535b0a2db52c05301cc6013d5860a4db409d08f8e300992c7fc0 |
| Compact form template text SHA-256 (`--max-example-chars 1500`: 16 examples, 6 No, 6 Unclear, 4 Yes; 14,011 characters) | c7b82aabda94e18fff761aa11027745d3b3b3867dbdb277d5897b6c9be823f9c; full form kept; compact form not committed (the smoke of section 6 kept the full form) |

- Example identity, for the disjointness and content checks of section 3 (blind: no arm, gold or model answer):
  - 22 item ids: 8ecda826a484, 1617e656d1bd, 7b465087093f, ef1b23459337, 1525ea357d02, 955f7e9789b6, 26d357f02d44,
    5391809c0e18, a14df4c901a6, 85dc721d66f9, 9f9b842d4dcc, 0db380ef986f, 618c482872fb, 39e8983fe176, 20cdc8013fd5,
    643a7c5ba911, f23c9297cd12, 03412b78c746, 9ac2d9b3b67e, 220fb26e6e94, 36655058d982, eec1dc79cbf1 (np_sem 11,
    np_st 11); BATCH_NP.jsonl SHA-256 fa04184217fa2baf92960ad0e7f2cfb0d57ca67992700db1b22914390584d8ba.
  - 16 table files, folder digest (SHA-256 over "name TAB sha256 LF", sorted) 793bedda8f0edc60e03f651baf66f7b5931a7088075ce3fe3d59357f2a35063d.
  - Their SEM-TAB articles (filled 2 Dec from role B's AL1_DRAW round 2 hand-back, step 3; AL1_EXAMPLE_UNITS_R2.json
    SHA-256 f856ce0da06d8823ee5a84ee2faea562993754738239ca40476b5f97bb77706f, the `--example-units` file of the
    draw, confirmed by role B in that hand-back: DECISIONS Result of 2 Dec 13:20 +0300, "AL1_EXAMPLE_UNITS_R2
    f856ce0d"): 20550, 20551, 20582, 20600, 20713,
    20757, 20816, 20839, 20862, 20933 (10 articles); SciTab papers: 257ac8bf-91fb-4400-bd5a-b88442e5f57f,
    40492e01-0267-4ccb-8a18-4b2936e6bbb0, 8326a179-f543-4f97-8229-d2ed8172a663, 920eab6e-8e7f-4478-8747-4a518c04bec1,
    9fda9198-5e75-4f79-b42c-82b7dc3ee31f, d462f28f-7f86-4229-a2f3-71f92c29bc51 (6 papers). They come from np_sem and
    np_st, so they are already excluded through sets.json; the file is a second net.
- Re-seal: none on the light path. A dry light_run plan (tools/al1_dry_plan.py, SHA-256
  4c72361ab33e97b4b23f04a3d79a7374c2f0621ec55b73f30c1e9520673f1fc9) run on the laptop with no machine called
  light_run's own steps at 41792ec7: system_decision admitted `--component` (mode component, arms B3), the decoding
  policy matched the pin, item_list (the staged path; sealed_set_items not called) admitted a staged development item,
  and the code package carries config/cell_selection.json de6e7cd0. Code archive SHA-256
  8945ef37f380b7d55cd04d660a20d35e176185156aaf452b05cac0ed8b0d2755, 329 files. config/cell_selection.json is a
  declared factor (config/factor_record.json line 33), so every B3-after figure records the factor change. A sealed
  bundle from 41792ec7 would be new and sealed fresh; making "after" the product default needs Phase B (INFRA-059) and
  its re-seal. Neither is part of this round.

### Confounds, declared

1. Examples and lessons enter together; this round cannot say which moved a figure.
2. Length: the after prompt is about 8,100 tokens longer (about 3,500 in the compact form). Any effect of length
   itself (attention spread, truncation risk) is inside D.
3. Class mix: the examples are 5 Yes, 7 No, 10 Unclear; the test set is two-class (entailed, refuted). Teaching Unclear
   can raise abstention; the Unclear share and A are reported beside every figure.
4. Machines and mode: B3-before runs in mode `system` together with B1 on 4 machines; B3-after runs in mode
   `component` on 2 other machines. Same type (gpu_1x_a10), pin, install lock and decoding; machine ids (instance
   name, type, region) are recorded per run in the hand-back. A machine difference is inside D.
5. Unclear routes to B1: the after template teaches Unclear (10 of the 22 examples), and an Unclear B3 verdict is
   unreadable to the (d) rule, which then takes B1's label. So part of D may come from QS-after moving toward B1
   rather than from better B3 verdicts. The share of composed labels taken from B1 in each QS arm (section 5) is
   reported beside D so this part can be seen; it is not separated from D.

## 3. Items

The draw runs on role B's side by the committed script, run by its SHA-256:

| File | SHA-256 | Commit |
|---|---|---|
| tools/al1_draw.py | 8592500fd0e407ced359e4b23acb73a73f6728d38893106a09401085ac89f3d3 | 4de26f65b659d2689202878e2381c4f4749d28c7 |
| tools/al1_draw_checks.py | 57834229247247662080de97d9a68f21c1db66dc10a31b149499b258553c91a4 | same; 7 fixture checks PASS, each guard neutralised fails and restored passes |

Pinned inputs (role B confirms every digest before drawing; the script refuses, exit 2, on any difference). Lead-side
copies are named for reference; role B uses its own copies, which must carry the same digests:

| Input | Lead-side path | SHA-256 |
|---|---|---|
| NEWPOOLS sets.json (micro_3, micro_4, NEW_SEMTAB_BIG and every other NEWPOOLS set, article ids) | _xfer/B_to_lead_dev/NEWPOOLS_DRAW/sets.json | 41ecec177b93991ac8c697ca8fda6f3fd1321341f5c2d880b1696481eca3813d |
| SEM-TAB-FACTS manual-train XML pool (424 files, folder digest) | external/s05/NEWPOOLS_20261201/semtabfacts/extracted/v1.3.2/output | 329409974a7d5058280ac986b8b0a94a1ac9d81458c5ea4b11b78a876ac3bb08 |
| grpo.jsonl (the top-up pool) | external/s05/ADAPTER_LORA_20261201/data_v2/grpo.jsonl | 47a7c33c58b3f0f2176cee0caf849e035c0cd42bd0eec8fc6fa0989587626e9d |
| sft.jsonl | external/s05/ADAPTER_LORA_20261201/data_v2/sft.jsonl | c17480fcf13a60a9d1ff681b8a7592d263f18c17bb03f45e981df1e17b452d07 |
| eval.jsonl (adapter step 1 and its smoke) | external/s05/ADAPTER_LORA_20261201/data_v2/eval.jsonl | ad3113cbc144aaa92c6899fc94e701624ff137875fc0eede4667e2f92a96e68d |
| manifest.json | external/s05/ADAPTER_LORA_20261201/data_v2/manifest.json | 8016d708570b3f210776e2751ec4f5c43a20c12073c724536f8b1e5c9117f3eb |
| contamination.json | external/s05/ADAPTER_LORA_20261201/data_v2/contamination.json | eeb8737b7e7064e6421e2ad3f3717edd16f0fbd114809c498a4cc0d0a9bd0d76 |
| excluded_hashes.txt (the builder's normalised-text and statement hashes of every excluded set) | external/s05/ADAPTER_LORA_20261201/data_v2/excluded_hashes.txt | 06cb3e39715e3a180c38c65e214ccd533e7dd2c04233b9cc467819d66e06547b |
| np_sem set ids (NEW_SEMTAB_BIG) | _xfer/B_to_lead_dev/NEWPOOLS_SEMTAB_CLOUD/cloud/newpools_semtab_big/set_ids.json | 3406902a35be8f57e98972c0a3cbc6d003f1532c109d2223eed5e237248a1445 |
| np_st set ids | _xfer/B_to_lead_dev/NEWPOOLS_CLOUD/cloud/newpools_st_big/set_ids.json | 400b3d87049355ffef2ff229fea3a8830e803dc971405811e40d984b41f39281 |
| np_cd set ids | _xfer/B_to_lead_dev/NEWPOOLS_CLOUD/cloud/newpools_cd_fresh60/set_ids.json | 0660c3b7e2e1d2fefa1d194088ce0eece705995e7934958e8423d445eb520b35 |
| beta semtab_b30 (holds SEM-TAB 15 to 21) | _xfer/B_to_lead_dev/BETA_VAL/cloud/semtab_b30/set_ids.json | 6e9c780b9b2a8b4befc8e5504165c8a8d3184f413a7c88a37236efdf8c6bd550 |
| beta scitab_val2c | _xfer/B_to_lead_dev/BETA_VAL/cloud/scitab_val2c/set_ids.json | d6599eba3fb8803df5778e7fc448e375019b0b8cb6b881af17b8ede814da9c61 |
| beta contradoc_val34 | _xfer/B_to_lead_dev/BETA_VAL/cloud/contradoc_val34/set_ids.json | 27ddebf2d5473af5d48319a94a13ea0279f038586c46f602f142a55251865a05 |
| gate freeze claim set | external/s05/GATE/freeze/claim_set_ids.json | b0a942ad5dd3ba9a544beb4296056d030b73a8e8a18dd0e98e39ecee66d2357e |
| gate freeze quick set | external/s05/GATE/freeze/quick_set_ids.json | 0127b0809d762fcd4d33602e54cb4ef39a9e727442fcccbdf541104e3283a1f1 |
| adapter step 1 staged index | external/s05/ADAPTER_LORA_20261201/shimmer_staged_v2/index.json | f82a6ed64004fae00ccd0acdc14b4087a31f4eeb916202bb7789c205c90602c1 |
| the 22 examples | _xfer/B_to_lead_dev/ESCALATION/BATCH_NP.jsonl and tables/ | fa04184217fa2baf92960ad0e7f2cfb0d57ca67992700db1b22914390584d8ba; folder 793bedda8f0edc60e03f651baf66f7b5931a7088075ce3fe3d59357f2a35063d |

Every pin was checked on the lead side against these files on 2 Dec (check_pins: 19 of 19 equal).

How each excluded set is excluded:

- By SEM-TAB article id: every NEWPOOLS set in sets.json (any pool, any set), sft.jsonl, eval.jsonl (adapter step 1
  and its smoke), and the examples' articles.
- The sets that carry only hashed ids (np_sem, np_st, np_cd, the three beta sets, the freeze sets, the step 1 index):
  digests confirmed; their texts are covered by the content check through excluded_hashes.txt, which the adapter data
  builder (tools/adapter_lora/build_dev_data.py, f6fb92ede66cd86e0077e7a812b504a17faa7717f3b91ec84c07bc5c6e6b4f92) wrote
  from those same bundles and prompt texts. The beta SEM-TAB set and the frozen sets come from the SEM-TAB dev and
  test splits (NEWPOOLS_DRAW: 57 such article ids, 0 in the manual-train pool), so they cannot share an article with
  this round's pool.

The rule (tools/al1_draw.py; the order is part of the rule):

1. Start set: every item of micro_3 (2 articles, 29 statements) and micro_4 (4 articles, 25 statements) as listed in
   sets.json (ids "article:tK:statement"). A micro article found in sft.jsonl or eval.jsonl is dropped whole and
   recorded (lead decision 4). A micro article found in grpo.jsonl stays and is recorded. (By construction none
   should be found: the builder removed every NEWPOOLS article, micro_3 and micro_4 included, from its pool.)
2. Candidates: the SEM-TAB articles of grpo.jsonl minus every article of step 1's exclusion lists. A candidate's items
   are its XML statements whose builder item id (SHA-256 of "adapter-lora-20261201|article:tK:statement", first 12
   characters) is a grpo row, two classes only (entailed, refuted). This keeps the builder's own table and statement
   exclusions.
3. Order: candidates sorted by article id as text, then `random.Random(20261202).shuffle`. Walk the order. An
   article is added whole when the table count after adding it is at most 52 (the maximum), else it is skipped and
   recorded; the walk stops as soon as the table count is at least SIZE = 47 (option A, D-1164).
4. Disjointness, in the same script, before anything is written: grpo articles against every excluded article; every
   set article against sft, eval and the examples' articles; every set item's builder id against sft and eval rows;
   no item twice. Any overlap: exit 3, nothing written, STOP.
5. Content check (lead decision 3): the normalised text (lower case, whitespace collapsed; the builder's norm) of every
   set statement and of every set table (caption and table in the builder's rendering, and the table alone) against
   excluded_hashes.txt; every set statement against the 22 example statements; every set table's cell fingerprint
   (sorted normalised non-empty cell texts) against the 16 example tables. Any match: exit 3, nothing written, STOP.
6. Output AL1_SET.json: item, table and article ids with their source (micro_3, micro_4, grpo), the walk record, the
   input digests, the counts (tables, statements, articles, per source, per class totals). No statement text, no
   label.

- Caveat on every figure: "new to every arm in this round; the top-up is drawn from the adapter's training pool (grpo,
  the second adapter's pool) and can never count as unseen for a reading that includes that adapter". The candidate
  adapter's sft articles are untouched.
- No SciTab line: no SciTab paper outside the closed sets is left. The 11 SciTab examples stay in the template.
- Set (filled 2 Dec 13:16 from role B's AL1_DRAW round 2 hand-back, REQ-AL1-DRAW-20261202-R2, draw exit 0):
  AL1_SET_R2.json SHA-256 587f5ba4addd6c63a921df73326de289a98458791f67dc94c8eadfaccbc9b63b; 47 tables, 216 statements,
  23 articles; by class entailed 141, refuted 75; by source grpo 17 articles, 35 tables, 162 statements; micro_3 2
  articles, 5 tables, 29 statements; micro_4 4 articles, 7 tables, 25 statements. Walk: 17 grpo articles walked, 17
  taken; micro articles dropped for sft 0, for eval 0; micro articles in grpo 0. Content check: statements matched 0,
  tables matched 0. Input checks: 19 pinned files equal, xml pool folder digest 329409974a7d..., example tables
  793bedda...; al1_draw_checks 7 of 7 PASS. Staging at e9cccd28 with tools/stage_workload.py
  2140b843ef9528ca1456cfca5aaef01c56bd5be860788c1e7934bf5526bc789a: 47 bundles al1_001 to al1_047 in the order of the
  set's tables list, 235 files, 216 B1 rows, no answer_key.json, b1_prompt_sha256 ab607fd5 in every bundle; frozen
  file a59dc08b56f6a77fd1a43d11f116825ebc695327cef5a11ba9278c63c9d7687e; staged index and staged_digests.json SHA-256
  ead4362d3e259aaa850f5557b2fff342e06beb9df6db0c53f0a9d7f78a821a57. Maximum token-check length figure (table
  characters plus longest claim characters): 2,499. The staged folder reaches the lead unchanged through
  REQ-AL1-STAGED-20261202 (_xfer\B_to_lead_dev\AL1_STAGED\al1_staged_r2, digests checked on both sides).
  Note: 216 statements, not the plan's about 235; the forecast and power below use the drawn counts.
- The only draw: draw request round 1 (43c252e4) was held after blind review 1 and drew no set, so the round 2 set
  (AL1_SET_R2.json, above) is the only draw of this round.

## 4. Arms

All three arms are new runs on the drawn items.

| Arm | What | Code | light_run mode (since Phase A, 206c8891) |
|---|---|---|---|
| B1 | the bare model with the NEWPOOLS replay prompt | e9cccd287d64a628b7b1bc546bc901fdcb00941c | part of the system run |
| B3-before | the pipeline part, plain template | e9cccd28 | `system` (B3 and B1 on the same machines) |
| B3-after | the pipeline part, after template | 41792ec7bead77e006730a0bf7596cf5cbfb720c | `--component "B3-after of AL1; its B1 part is the QS-before B1 run"` |
| QS-before | B3-before composed with B1 by the (d) rule | Python, no run | |
| QS-after | B3-after composed with the same B1 run by the (d) rule | Python, no run | |

- Composition, one path: benchmark/baselines/system_read.py (942eb41cce25c5548e888e6c6a58e3fb0e417df564a87b0c3357a6566bf67cdd),
  the reader of record (section 8), which composes through scripts/shimmer_system.py
  (c236be413a4a6f8ca433fbd84455b6e88276a1dce7cc57c96bbb99604db31384) composing_rule, that is
  benchmark/baselines/quote_read.py build_quote_arm (dab9b6f4b97de84682fb8a3130b2a64ae891dd6df3a160e874d9a97e4d34d9bc)
  held to its declared bytes, no second copy, with fallback_read_v2.py
  (195b5ceb76b7fcc561c5a69c49601c2081f41772d8f943d0df56d5bf0bd89cea) and b1_floor_v2.py
  (f705d7af3acb18288bf25f21ba3531f1249a6ed928e1d4987227051a16b5d53d) installed. The five digests were checked with
  sha256sum on the lead branch at 7812f06e4f0eac62431182f7ae0928bed13f38f4, the reader commit of the scoring request.
  No other composition (no direct quote_read or rows_capture read) is used for QS.
- Same pin external/s05/LIGHT_RUN/pin_bcv_e9cccd28.json (56eedc874654d6bcc7f704a0c1de8b8bbeed45e2497efac52b2319df7b9fb8f3),
  install lock external/s05/LIGHT_RUN/install.lock (2e5853276563fd2501411daebfcee9d6465cb27e8e623b4235523941a0e71b38),
  B1 passes as NEW_SEMTAB_BIG's passes_b1.json (3ba37325b172943663657c41928d4a07be2e762f1a7be7d68e548658669f922f).
- The same not-sure option in every arm (lead decision 7). B1's NEWPOOLS replay prompt already declares and invites an
  undecided answer: its label list ends with "not enough info: the table and caption do not settle the claim.", the
  user text says "The undecided label is: not enough info", and its system text says "If the material does not let
  you decide, use the undecided label named below the list" (b1_prompt SHA-256
  ab607fd58393cd0e2a5f67968cd70d2568ba0de0f081b49af1c7500d5f40ccc2, invite_undecided true). B3 offers "Unclear". So
  no B1 prompt variant is made; the prompt is pinned by that hash. What was missing is the scoring, fixed by this
  dated line:
  - Rule 21 line for this round (2 Dec 2026, D-1161 and D-1169, written before any AL1 reply): an item whose read
    label is its arm's declared undecided answer counts A, not F: for B1 the label "not enough info" (the readers
    record it as outside_label_set on a two-class set), for B3 the verdict "cannot be settled" (Unclear), and for QS
    the composed label when the (d) rule leaves it undecided. Every other outside_label_set, empty, unparsed or
    missing item stays F. The count of items moved from F to A by this line is reported per arm. Earlier rounds are
    not rescored by it. The line adds this round's undecided forms on top of budgeted_score.py's NOT_SURE_FORMS
    (version 2026-12-02.1) without changing the scorer: the scorer file stays a668d50f, and the line is applied by
    benchmark/baselines/al1_rows.py when it writes the rows the scorer reads.
  - The exact F-to-A table (al1_rows.py, section 5). The base outcome of every row is
    budgeted_score.outcome_from_reason(reason) of the reader's own per-item reason (correct C, wrong W, abstain A;
    empty, refused, unparsed, missing, outside_label_set and any other reason F), never mapped by hand. Labels are
    compared after budgeted_score._norm (strip, casefold, trailing full stops removed). On top of it:

| Arm | Field read | F becomes A only when | Overrides |
|---|---|---|---|
| B1 | reason and the reader's label field (never the reply text) | reason is outside_label_set and the normalised label is "not enough info" (the pinned B1 prompt's undecided label, ab607fd5) | an item with no result at the read time: F |
| B3-before, B3-after | reason and the reader's label field | reason is outside_label_set and the normalised label is "not enough info" (the adapters' undecided label that a B3 "cannot be settled" (Unclear) verdict maps to on SEM-TAB), or the raw words "cannot be settled" or "unclear" | an item with no result at the read time: F |
| QS-before, QS-after | the composed label and the two parts' final outcomes | never by the label alone: a composed label ABSTAIN (the (d) rule left it undecided, both parts unreadable) is A only when both parts end A after the two rows above; it is F when either part ends F | the B3 part of the same side has no result at the read time: F, overriding the composition (B1's label is not taken for it); an item with no QS result: F |

- The reader reason "abstain" (a reader's ABSTAIN label with no failure reason) is A by the adapter in every arm, as
  rule 21 defines it; its count is reported per arm beside the F-to-A count.
- Lead decision on run-failure abstentions (2 Dec, after blind review 2): on SEM-TAB a B3 run failure reaches the
  readers as the ABSTAIN label with the reason "abstain", which the pinned scorer counts A, not F. The scorer stays
  unchanged (a668d50f; rule 21 forbids mapping a reason by hand). Instead, beside every figure of every arm, the
  count of rows the adapter gave A for the reason "abstain" is reported, labelled "A from the reader reason abstain
  (a run failure on SEM-TAB counts A under the pinned scorer)". A QS item whose B3 part has no result at the read
  time is still F through al1_rows.py (section 5), whatever that count.

## 5. Scoring, the outcome words and the power, fixed now

Scorers, pinned:

| File | SHA-256 | Commit |
|---|---|---|
| benchmark/baselines/budgeted_score.py (rule 21 per-arm figures) | a668d50f0537263b7c2bba91022fea3425e92639e54b7da8a215ebeb2138fe34 | on the lead branch since the rule 21 commit |
| benchmark/baselines/budgeted_score_checks.py | e3b53c31cadc88914ecf551ec910b6bf0b759ec4ca847e5046aca3ffe6bcf0b6 | same |
| benchmark/baselines/al1_paired.py (paired differences, the words) | d951d475e30f8c5c70518be8560bca40a41fcae2accd73c0fbb48b909d172e77 | 4de26f65b659d2689202878e2381c4f4749d28c7 |
| benchmark/baselines/al1_paired_checks.py | f32db02da30fed336b46bcfcce073266a2d9a6ae4cf6b8ed16e955b6b9f8556d | same; 6 fixture checks PASS (known answers, refusal of unequal item sets, scorer pin, seed determinism, article clustering, no-harm word), each neutralised fails and restored passes |
| benchmark/baselines/al1_rows.py (the rows file ROWS_AL1.jsonl: capture through system_read.py, the section 4 F-to-A table, unfinished items F) | b94e0a8e89de0787316e2a81c8294e0af3a97d2c2d369c9dd5cebce868a505d8 | 7812f06e4f0eac62431182f7ae0928bed13f38f4 |
| benchmark/baselines/al1_rows_checks.py | 20739a36758ebd20bf21f3849e39938b8966a5dd9830dfdcca3bd60a777696c4 | same; 8 fixture checks PASS (F to A for B1 and for B3, the QS ABSTAIN rule, an unfinished B3 part gives QS F, fewer than 216 items refused, a refused read and unequal B1 rows, the capture's reasons, both scorers read the file), 5 guards each neutralised fail and restored pass; run with `py -3.12 -X utf8`, last line "all checks ran clean" |

- Per arm (B1, B3-before, B3-after, QS-before, QS-after), rules 20 and 21: N, C, W, A, F, BA at 5 percent, BA at 0 and
  10 percent, coverage, selective accuracy, escalation rate, strict accuracy, effective reliability, F rate.
- Beside every figure of QS and B3: the share of B3 verdicts that are Unclear or unsettled; beside every QS figure the
  share of composed labels taken from B1 (D-1158 form) and the F-to-A count of section 4.
- Lines beside the table: SEM-TAB-FACTS alpha line: none exists (role B, REQ-ADAPTER-LINES-20261202: the alpha records
  hold ContraDoc and SciTab only). For context only, not comparable (other items): plain Shimmer on adapter step 1's
  218 statements, accuracy 0.7936 [0.7385, 0.845] (table clusters, 2000 draws, seed 20261109); the NEWPOOLS SEM-TAB big
  budgeted figures of (d) and B1, 0.863 and 0.807 (post hoc).
- Differences (al1_paired.py): QS-after minus QS-before (headline), QS-after minus B1 and QS-before minus B1 (no-harm),
  B3-after minus B3-before (beside), each in BA at 0, 5 and 10 percent and in strict accuracy, with 95 percent
  percentile intervals from a paired cluster bootstrap over SEM-TAB articles (the part of the item id before the
  first ":"), 10000 draws, seed 20261202, the same resampled articles for both arms in every draw. Each pair's
  random.Random is seeded with the exact string al1_paired.py builds ("%s|%s|%s" % (seed, first, second)):
  "20261202|QS_after|QS_before", "20261202|QS_after|B1", "20261202|QS_before|B1" and "20261202|B3_after|B3_before".
  al1_paired.py refuses a pair whose arms do not hold the same item ids (exit 2); al1_rows.py writes every one of the
  216 items in every arm, so no item set is unequal.
- Unfinished items (lead decision 13): an item with no result in an arm at the read time counts F in that arm, in
  every arm where it has not finished, and stays in every pair. A QS item whose B3 part (B3-before for QS-before,
  B3-after for QS-after) has no result at the read time is F in that QS arm, overriding the composition (the (d) rule
  would otherwise take B1's label for it). A later result is read on its own separate line (rule 13) and never
  replaces the read-time figure. al1_rows.py applies both lines (checks 4 and 6 of al1_rows_checks.py).
- Escalation (rule 21 addendum, extended to this round by D-1161 under G-20261202-1236): excess abstentions of every
  arm beyond the 5 percent budget are drawn with seed 20261202, at most 30 per arm (HUMAN_SAMPLE_MAX), into one blind
  batch for the AI panel; the panel figure is reported beside, never in place, under the name "AI panel, not human".

Outcome words (D is read once, at the read time):

1. "Run not valid", written beside D, never in place of it. The gate applies to the three run arms B1, B3-before and
   B3-after (QS-before and QS-after are composed, not run). It is written when any of these holds: fewer than 45 of
   the 47 tables of a run arm end exit 0 with integrity passed (95 percent of 47 is 44.65, so 45); or a before run's
   code package shows a config/cell_selection.json other than
   51d3dc5bc21c1504faef973386274c5b99492489b49c773cbcf17c9bb32d70ba (the file at e9cccd28); or an after run's code
   package shows one other than de6e7cd07a81df425241ef31de7fd6b95ef4f0bb131847d889f2fb91faab9940 (the full form at
   41792ec7, kept by section 6); or the draw's disjointness or content check did not pass. Read per run by the
   scoring request (its step 2a): exit and machine from light_run_summary.json (remote_exit, machine), per-table
   exit_code and integrity_passed from results/run_results.json, the code package digest from plan.json
   code.files["config/cell_selection.json"].
2. "Better": lo above 0 (BA at 5 percent).
3. "Worse": hi below 0.
4. "No clear change": the interval holds 0 and lies within minus 0.03 to plus 0.03, ends included (lo at least minus
   0.03 and hi at most plus 0.03, as al1_paired.py tests it).
5. "Inconclusive": the interval holds 0 and reaches beyond minus 0.03 or plus 0.03.
- Words 2 to 5 belong to D at the 5 percent budget only. The side measures (D at budgets 0 and 10 percent, D in
  strict accuracy, B3-after minus B3-before) carry no outcome word.
- No-harm words (each of QS-after minus B1 and QS-before minus B1, BA at 5 percent): "no harm shown" when lo is above
  minus 0.03; "harm not ruled out" otherwise.

Power, said plainly: at about 235 statements in 47 tables the interval on D is about plus or minus 4 to 5 points after
article clustering. A real gain needs to be about 7 points to show with 80 percent power; a gain under about 7 points
will most likely read "Inconclusive". Outcome 4 needs the whole interval inside plus or minus 3 points, a width of at
most 6 points; with an expected width of 8 to 10 points, outcome 4 is practically unreachable in this round, and a
small or zero change will read "Inconclusive".

Power recomputed on the drawn counts (2 Dec, before FINAL): 216 statements in 23 article clusters (47 tables, 9.4
statements an article on average), same assumptions (8 percent of statements change between QS-before and QS-after,
design effect 1.3). Standard error of D = sqrt(0.08 / 216) x sqrt(1.3) = 0.0219. With only 23 clusters the t quantile
on 22 degrees of freedom (2.074) is used instead of 1.96: 95 percent half-width about 0.045 (plus or minus 4.5 points),
expected interval width about 9 points. Smallest gain shown with 80 percent power: (2.074 + 0.858) x 0.0219 = 0.064,
about 6.5 points. A gain under about 6.5 points will most likely read "Inconclusive". Outcome 4 ("No clear change")
needs a width of at most 6 points against an expected 9: it stays practically unreachable. The percentile cluster
bootstrap over 23 articles may run slightly narrow; this is said beside the headline figure.

No result is called passed or met. "After" becomes Shimmer's default only by a new decision line after "Better",
with "no harm shown" against B1 and outcome 1 not written, a re-seal, and a held-out reading under its own
pre-registration.

## 6. Smoke (a separate launch before FINAL)

- Item: adev_002, one table of adapter step 1's smoke (external/s05/ADAPTER_LORA_20261201/shimmer_staged_v2, index
  f82a6ed6...), fixed now, outside the test set, already run and read. B3-after only, at 41792ec7, mode
  `--component`. No verdict and no label of it is recorded or read; only exit, integrity, per-call prompt tokens and
  the B3-after time for the table.
- Token-length check before the smoke, laptop, no model: for every drawn test table, template characters plus the whole
  table's rendered characters plus the longest claim's characters, divided by 3 (a conservative 3 characters a
  token), must be at most 16,384 minus the JUDGE's max_new_tokens; role B reports the maximum (request step 5). Over
  the bound for the full form: the compact form is used without a smoke of the full form.
- Rule: if any smoke call is refused for length, or the prompt tokens recorded are above 90 percent of the context, or
  the table's B3-after time is above 255 s (1.5 times the 170 s per table taken for B3), the compact form (c7b82aab) is
  committed on al1/after, its digests written into section 2 and outcome word 1, and the smoke is launched once more on
  the same table. If the compact form also fails the rule: STOP, no arm runs, and the round goes back to the lead. The
  choice is written into DECISIONS before FINAL.
- Forecast and cap, per smoke launch: one A10, hold 30 minutes; expected (490 + 500 + 255) s / 3600 x 1.29 = about
  0.45 USD; guard 30 / 60 x 1.29 x 1.3 = 0.84 USD; cap 1.00 USD. At most two smoke launches (2.00 USD).
- Result (filled 2 Dec; DECISIONS Result of 13:48 +0300): run light-20261202T132434-41792ec7 (one launch of the two
  allowed; machine shimmer-loop-light-1202-132457, gpu_1x_a10, us-east-1), B3-after on adev_002 ended exit 0 with
  integrity passed, B3-after time 196.4 s for the table (under the 255 s line), 0 length refusals in
  exec.stderr.log. Token check: (32,465 template characters + 2,499, the largest drawn table-plus-claim figure) / 3
  = 34,964 / 3 = 11,655 tokens, against 16,384 minus max_new_tokens. The JUDGE's cell_claim decision is one forward
  pass over next-token probabilities (config/agent_contracts.json JUDGE at 41792ec7) and generates no text; the only
  max_new_tokens in the JUDGE's pinned config is config/cell_selection.json request.max_new_tokens = 96 (git show
  41792ec7:config/cell_selection.json, line 18; the table tool request, read only when request_tools are declared),
  taken as the reserve: bound 16,384 - 96 = 16,288; 11,655 is under it. Prompt tokens recorded by the run (counts
  only, logs/model_telemetry.jsonl and logs/cost_tracker.jsonl of the smoke's B3 run, no reply text opened): 14
  JUDGE calls, largest input 11,028 tokens, 67.3 percent of 16,384, under the 90 percent line (14,745.6); largest
  output 2 tokens. Under the section 6 rule the full form is kept; the compact form is not committed. Full form
  kept; compact form not committed.

## 7. Machines, time, read time, cost

Formula (reproducible): expected USD = sum over machines of (990 + tables on the machine x seconds a table) / 3600 x
1.29; guard USD = sum over machines of hold minutes / 60 x 1.29 x 1.3. Inputs: B1 about 220 s a SEM-TAB table (88 runs
at e9cccd28); B3 plain about 167 s a table; B3-after 170 s plus the smoke's measured extra; 990 s overhead billed a
machine (setup 490, launch and termination about 500); A10 1.29 USD an hour; hold = the machine's expected minutes
rounded up to the next 5, plus 10.

Layout: 6 machines. 4 run the system (B3 and B1, about 387 s a table) at e9cccd28, tables dealt in turn in id order;
2 run B3-after at 41792ec7.

| Tables T (option A, SIZE 47; planned before the draw and the smoke, B3-after at 170 s; the filled forecast below replaces it) | Expected USD | Guard USD | Cap USD | Wall |
|---|---|---|---|---|
| 47: system 12, 12, 12, 11; after 24, 23 | about 11.5 | about 17.1 (holds 4 x 105, 2 x 95) | 18.0 | about 1 h 45 min |
| 52: system 13 each; after 26 each | about 12.5 | about 18.7 (holds 4 x 115, 2 x 105) | 19.0 | about 1 h 50 min |

- Forecast (filled 2 Dec, the formula above on the drawn T 47 and the smoke's measured B3-after time, 196.4 s a
  table in place of 170): system machines (387 s a table) with 12, 12, 12 and 11 tables: (990 + 12 x 387) = 5,634 s
  three times and (990 + 11 x 387) = 5,247 s; after machines (196.4 s a table) with 24 and 23 tables:
  (990 + 24 x 196.4) = 5,703.6 s and (990 + 23 x 196.4) = 5,507.2 s. Sum 33,359.8 s / 3600 x 1.29 = about 11.95 USD
  expected. Holds (expected minutes rounded up to the next 5, plus 10): 93.9 min to 105, 105, 105; 87.5 min to 100;
  95.1 min to 110; 91.8 min to 105; 630 minutes in all. Guard 630 / 60 x 1.29 x 1.3 = about 17.61 USD; cap 18 USD
  (the guard rounded up to the next whole dollar). Longest machine about 95 minutes of expected work.
- Money (D-1164, hard limit 750 USD): the guard's reading at 14:21:26 (its own functions on the real ledgers): spent 668.49, running caps 9.43 (causal leakage, gate e9cccd28), overrun reserve 0.45, committed 678.37, room 71.63 under 750; after the six AL1 machine caps (26.41) and attempt 4's reserved 24.8, 20.42 left. The D-1180 condition holds (18 + 2.00 + 24.8 = 44.8 under 71.63). Deviation, declared before launch: light_run has no round cap, so each machine carries the guard's own cap (at most 1.5 times its forecast, 26.41 in all); the round's money bound is light_run's run deadline (no new table after it, at most 35 minutes more, then the machine is ended), worst case about 17.8 USD with the laptop up. Deviation 2: the component reason is passed in its no-space form B3-after-of-AL1-its-B1-part-is-the-QS-before-B1-run (cmd quoting), the same meaning as section 4. Launch file docs/loop/private/role_starts/start_al1_launch.cmd (392cfdfa), deal script tools/al1_launch_plan.py (196eebc3), six dry plans PASS 2 Dec; this round needs its cap
  plus 2.00 USD of smoke under 750 with attempt 4's cap reserved.
- Waves (rule 27, at most 3 machines at once from one provider, 60 s apart): wave 1 at T0, system machines 1 to 3;
  wave 2 at T0 + 60 s, system machine 4 and the 2 after machines. Read time T0 + 120 minutes, T0 the first launch's
  time, written into DECISIONS before the launch and never moved.
- No retry of any table, item or machine in any arm before the read time; a failed machine is not relaunched in this
  round; its tables count F; any later run is a separate line (rule 13). Model-call retries inside a run are the
  pinned code's own, unchanged in every arm.
- Rule 14: the arms' step takes about 95 to 105 minutes against its 20 minute target, over twice the target; it goes
  to the status table with its cause (money: more machines repeat the 16 minute fixed cost of each machine).
- Launch (D-1180, 2 Dec 13:48, superseding D-1161's "after attempt 4"): AL1 launches as soon as this
  pre-registration is FINAL, without waiting for attempt 4's launch. D-1161's order was a money guard; it is kept as a
  condition: this round's cap (18 USD) plus the 2.00 USD of smoke plus attempt 4's reserved cap must stay under 750
  USD at the launch reading, else no launch. Nothing heavy runs on the laptop (D-1164): the draw and the scoring are
  small script runs on role B's side; every model call is on rented machines.

## 8. Who scores

- Role B, by script, in one request placed at the read time (REQ-AL1-SCORE-20261202): B3 and B1 rows and the
  composition through system_read.py (the one composition path, section 4), captured and turned into budgeted rows
  with the section 4 rule 21 line by al1_rows.py (b94e0a8e, 7812f06e), per-arm figures through budgeted_score.py,
  the differences and words through al1_paired.py, outcome word 1 from each run's records. Counts, figures, digests
  and machine ids only.
- Deviation from rules 14 and 15, declared now: rule 15 asks for scoring by script as each item finishes into one
  accumulating file, and rule 14 for a 5 minute scoring step. This round scores once, at the read time, in one role B
  request (one look, k = 1). Cause: role B can only read run folders the lead copies to it, the runs end together
  within about 95 minutes, and an accumulating interim score of a held-out set must stay closed until the read time
  anyway (rule 15); one look also keeps the readers' k = 1 log honest. The scoring step's own time is reported and,
  if over 10 minutes (twice rule 14's 5), goes to the status table with this cause.
- The lead opens no reply or interim score before the read time and takes figures only from role B's hand-back.
  Result and lesson go to the issue opened at FINAL and one Bilgi line.

## TO_FILL slots left

1. (filled 2 Dec) the example articles and papers (section 2).
2. (filled) the draw script and paired scorer commit, 4de26f65b659d2689202878e2381c4f4749d28c7.
3. (filled 2 Dec) the set and staged digests (section 3); the hand-over REQ-AL1-STAGED-20261202 confirms the staged
   copy on the lead side.
4. (filled 2 Dec) the power on the drawn counts (section 5).
5. (filled 2 Dec) the smoke outcome and the picked form (section 6): run light-20261202T132434-41792ec7, 196.4 s,
   0 length refusals, full form kept; compact form not committed.
6. (filled 2 Dec) the forecast (section 7) and the guard reading at 14:21 (section 7).
7. (filled 2 Dec) the issue, #350 (header).
8. (answered 2 Dec, revision 3) the second blind review; then FINAL, its SHA-256 and commit into DECISIONS with the
   forecast line and the read time.
