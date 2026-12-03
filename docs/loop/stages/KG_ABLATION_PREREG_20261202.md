# Knowledge graph on against off, ContraDoc np_cd fresh60: pre-registration (DRAFT, 2 December 2026)

Status: DRAFT, revised after blind review 1 (14 gaps, R1 to R14) and blind review 2 (13 gaps, 4 blocking, S1 to
S13), all applied with the lead's choices of 2 Dec 2026. Written 2026-12-02 by a lead helper under D-1162 (Seckin 12:26
through G-20261202-1238, recorded as the graph-on run word D-1096 reserved to him), from item C of
docs/loop/stages/drafts/CAUSAL_KG_STATUS_20261202.md (047996eb). Development material only, a seen-set ablation.
Nothing launched, spent or read for this text. It becomes FINAL when the TO_FILL slots (list at the end) are filled,
two blind Opus reviews are answered, and its SHA-256 and commit are written into DECISIONS together with the forecast
line and the read time, before the first launch.

## 1. The question

With everything else held at the frozen beta commit e9cccd28, does letting the run-scoped document graph propose up to
10 of the passage pair step's 40 places (INFRA-058 relations mode, measurement only) change the quote-checked system's
accuracy on the 60 ContraDoc fresh60 documents? Adoption of the graph is not decided here: INFRA-058 needs the
operator's separate word for that, whatever this reads.

This run measures the plain graph as shipped. It starts only after the free dry check
(docs/loop/stages/KG_DRY_CHECK_20261202.md, another helper) reads that the graph adds pairs on these documents.
Seckin's improvements (entity merging; ranking by attribute difference) are not in this run: they are queued as a
dated second arm with its own pre-registration after this reading.

Framing (G-20261202-1201): public benchmarks are a no-harm check; the main success measure is negotiation. This set
is exposed (NEWPOOLS read it on 2 Dec, figures known: plain Shimmer 0.7500, B1 0.7833, (d) 0.783), so every figure
here is labelled "seen set, ablation, not a held-out claim".

## 2. What changes between the arms

One file only. Branch kg/on, commit c9fec09981602a70f24f943ce17c82d96280c5b2 (tree b5d21809e704fa23462b42912533dd86ba297d8c),
parent e9cccd28 (tag v1.0-beta-freeze-2). `git diff --no-renames --name-only e9cccd28 c9fec099` is exactly
config/ontology_runtime.json, whose blob at c9fec099 has SHA-256
9f41adbca9ddf08e79e112e66f44874f2dba01a1a8f5e237aec8dbc0077ef615: mode relations, consumers [passage_pair_step],
delta_id INFRA-058 (ratified and appended 29 Nov), graph_pairs 10 (the shipped value, declared here before any
graph-on reply exists; no evidence under it yet, OPEN_ITEMS). The branch is never merged.

Boot on c9fec099: ontology_runtime.boot_refusal() returns None and load() gives mode relations. Checks 810 to 816
PASS singly in the kg/on worktree. Check 809 FAILS there by design: its first assertion is that the shipped file is
off (doc_graph_checks.test_809_off_is_byte_identical). On e9cccd28 it passed in the green freeze gate
ROUTE_GATE_G_e9cccd28. A full gate run on c9fec099 is not needed for a measurement branch; if a reviewer asks for one,
it goes off the laptop (GATE-ARM-A).

Scope: only rules declaring [compare: passages] go through the passage pair step (ContraDoc). B1 never touches the
graph: its replay prompts are fixed by the sealed set.

Decoding (R2). Both commits carry the same config/decoding_policy.json (c9fec099 changes no other file): every local
generate site decodes under the frozen evaluation protocols read at call time (DECODING-A), greedy, do_sample false,
num_beams 1, use_cache true, eos and pad from the protocol (local_producer protocol 51da77c9, local_auditor protocol
49199195), with the PREFILL-E settings (sdpa, one-shot prefill, memory-efficient kernel pinned). Determinism
evidence: under greedy decoding a re-ask with the same input repeats byte for byte (D-061; DECISIONS "Deterministic
retry"); sdpa one shot against one-shot eager 12 of 12 byte-identical and the chunked path against its own repeat
12 of 12 on one A10 (the PREFILL evidence line of DECISIONS). It is evidence on the same GPU type only, so both arms
run on gpu_1x_a10 alone (section 6), and FACTORS-A's refusal of cross-machine-type comparisons applies. Its limit on
this pipeline is measured, not assumed: see the noise-floor gate line (section 4, S11).

## 3. Arms and composition (D-1150, quote-checked system)

| Arm | What | Source |
|---|---|---|
| (d)-off | quote-checked system, graph off | new (R2): B3 at e9cccd28 on the 60 documents, the sealed set at its planned commit (no variant), composed with the stored B1 by quote_read.build_quote_arm (dab9b6f4) through fallback_read_v2 (195b5ceb), the reader of record (system_read.py composes by the same rule, D-1156) |
| (d)-on | quote-checked system, graph on | new: B3 at c9fec099 on the same 60 documents, in the same session window, composed with the same stored B1 by the same rule |
| B1 | bare model | stored, e9cccd28, unchanged (one run serves both; it never touches the graph) |
| pipeline alone, off and on | B3 without composition | shown beside, never the headline |
| frozen plain baseline (R10, rule 11) | plain Shimmer at e9cccd28 | recorded only, NEWPOOLS np_cd 0.7500 on these 60 documents (post hoc for this reading); no new run |

Rule 22 (S8): the off-arm B3 run at e9cccd28 is the pipeline part of the quote-checked system, not a plain Shimmer
arm; it is run as a `--component` of the system whose other part (B1) is recorded, and it is never reported as plain
Shimmer. Both new runs are one arm each, named `--component` (light_run refuses a one-arm run without it, D-1156).

Pairing (R8, S3, S13): the rows' `item_id` exactly as rows_capture.py (54b7d954) writes it, the set's document id
through role B's own bundle-to-id map; one item per document on np_cd. On and off are matched by exact string
equality of item_id within an arm. The arm keys are rows_capture's own strings: `d_quote_fallback` (the primary),
`a_shimmer` (pipeline alone), `b_b1`, `c_fallback`; the reason `correct` is the only one counted right (checked
against rows_capture.py 54b7d954 lines 57 to 75; the lead holds no role B rows file, so role B runs the same strings
on its stored np_cd rows in its step 2, counts only, before any new figure).

Every table (R10, R11, rules 11, 19 and 22) shows "Shimmer (quote-checked)" as the headline with the pipeline alone and
the bare model beside it, the frozen plain baseline where recorded, and the alpha line: ContraDoc 0.875, 7 of 8 items
(alpha records), Wilson 95 percent interval [0.529, 0.978] (S9). Fixed sentence beside every use of the quote-checked
system: "Selected on these test sets, after their results were seen; it is at the bare model's level, not shown above
it, and part of its answers are the bare model's." Beside each (d) figure: the kept and taken counts (labels kept from
the pipeline, labels taken from B1), as quote_read prints them for the arm (rule 22). The quote-checked system is
compared with the alpha line under its own name, never as "beta Shimmer equals alpha's arm".

## 4. The bar and the outcome words, written before any number

Primary: paired difference (d)-on minus (d)-off, binary accuracy per document, cluster = document, arm key
`d_quote_fallback`.
- Interval: paired percentile bootstrap over the 60 documents, 2000 draws, seed 20261202, 95 percent; exact McNemar on
  the discordant documents beside it. Both by the pinned script benchmark/baselines/kg_paired.py (S1, S3: commit
  4e444905, blob SHA-256 cafd29d3d66e01ebe0c6576d21676672ed6792972208a9d94671d36353e5e1f8; fixture checks
  kg_paired_checks.py 873ab7ce79c9b18af97b0b3a24ea8b01133d4eebab69ac6ec60404ac9cfb4aea, 17 known answers and
  refusals: missing documents set F, duplicate id, mixed reading, a row without reason, N not 60, ids not the set,
  no primary arm; neutralised McNemar failed, restored passed). It is called with `--expect-n 60`, `--set-ids` the
  np_cd set file, and `--off-missing` and `--on-missing` the documents role B lists with no run in that arm. Seed
  fixed at 20261202 for every resampling and the rule 21 draw (R12).
- One look (R3, S5): the outcome word is fixed once, at T0 plus 110 minutes, on all 60 documents. T0 is the first
  launch's timestamp, the "m1 launched" line of output/light_runs/KG_ON_logs/started.txt. At T0 plus 110 the lead
  copies the two session folders as they stand and writes the copy time into the manifest; role B counts only those
  entries. A document with no entry in that copy, or cut by a cap kill, counts F in that arm (`--off-missing`,
  `--on-missing`) with a gate line naming the count. Entries finishing later are read on a separate line labelled
  "after the read time, not part of the outcome" (rule 13) and never change the word.
- Outcome words (exactly one applies, checked in this order):
  1. "not a test of the graph" (R1, R3, R14, S2, S6, S12). The first line of the report is the number of documents
     with at least one judged graph-only pair: a document counts when, in its run's audit/ontology_runtime.json rows,
     the sum of `judged_by_proposer["graph"]` is at least 1 (pairs proposed by the graph alone, from
     `ontology.graph_places`; `both` is never counted). Outcome 1 applies when any of these holds:
     - that number is below 10 (minimum declared now);
     - any on-arm document that ran fails the run checks: its audit/ontology_runtime.json missing, or mode not
       `relations`, delta_id not INFRA-058, consumers not exactly [passage_pair_step], graph_pairs not 10;
     - any on-arm run's plan.json commit is not c9fec09981602a70f24f943ce17c82d96280c5b2, or its
       `items.source.commit_variant` is missing or does not read: sealed_set NEW_CD_FRESH60, planned_commit
       e9cccd287d64a628b7b1bc546bc901fdcb00941c, run_commit c9fec099..., changed_files exactly
       [config/ontology_runtime.json], changed_blob_sha256 of that file
       9f41adbca9ddf08e79e112e66f44874f2dba01a1a8f5e237aec8dbc0077ef615, variants_sha256
       5722fc32075871c58989ed1bc04e4f907c2270641b14d87293bbf763661b7438;
     - any off-arm document that ran has an audit/ontology_runtime.json, or its run's plan.json commit is not
       e9cccd28..., or its `commit_variant` is not null;
     - any chunk of either arm ran on an instance type other than gpu_1x_a10 (light_run_summary.json
       `machine.instance_type`, provenance.json);
     - role B's read STOPs at any step (the word is outcome 1 with that step named). At most one re-placement is
       allowed, for a mechanical fault (a path, a refused command, a copy error), and only before any figure is
       printed; a second STOP, or a STOP after a figure, stands as outcome 1.
     A non-zero `remote_exit` of a run is a gate line only; its missing documents count F as above.
  2. "graph helps on this set": interval lower bound above 0 and McNemar p below 0.05.
  3. "graph harms on this set": interval upper bound below 0 and McNemar p below 0.05 (R6: mirrored).
  4. "no difference shown": otherwise. This is the expected reading at this size (section 5).
- Beside the primary: the pipeline-alone difference (on minus off, same script), the (c) difference, the graph's
  share of judged pairs (graph-only and both shown apart, counts from the audit rows only), the per-document coverage,
  and per chunk the machine type of each arm (R7). The "judged pair set changed" figure is dropped (S10). No reply
  text is opened for any of these.
- Noise floor, a gate line (S11): the new off arm against the stored graph-off B3 of NEWPOOLS
  (output/light_runs/NEW_CD_FRESH60_session, manifest external/s05/KG_ABLATION_20261202/GRAPH_OFF_SESSION_MANIFEST.json
  SHA-256 c89608205c1145c70558f36197cb73694d408d6ead6361aca8eef201f4923773), through the same script on the same
  reader: the discordant document counts for `d_quote_fallback` and `a_shimmer` between two graph-off runs of the
  same commit. It is shown beside the primary as the run-to-run floor and changes no outcome word.

Rule 20: every arm gets a number; an unanswered document counts wrong; a gate line (coverage, refusals, late items,
cap kills, non-zero remote exits, noise floor) stands beside the figure, never in its place.
Rule 21: budgeted accuracy BA = C/(N - min(A, 0.05N)) per arm through budgeted_score.py (a668d50f), seed 20261202, with
coverage, selective accuracy, escalation rate, strict accuracy, effective reliability and F rate beside it; F never
uses the budget. Excess abstentions go into a blind batch for the AI panel (rule 21 addendum, D-1149). Both new arms'
BA is a first score under rule 21 (R12: the rule was in force before these runs), not post hoc; the old NEWPOOLS
graph-off figures stay labelled post hoc and are shown only as history.

## 5. Power, said in advance

60 paired documents. The graph can change at most 10 of 40 judged places per document, so most documents should
give the same answer in both arms. A two-sided exact McNemar reaches p below 0.05 only at 6 discordant documents
against 0 (or 8 against 1): a difference of about 10 points. The earlier "+5 points" condition is dropped (R6): with
p below 0.05 required, no difference under about 10 points can pass, so it added nothing, and the help and harm words
now mirror each other. Smaller real effects will read "no difference shown". That is a limit of the set, not evidence
of no effect.

## 6. Machines, chunks and time (light path, A10 only, 1.29 USD an hour)

Sealed set (S4): folder external/s05/NEW_CD_FRESH60, planned at e9cccd28 under tag v1.0-beta-freeze-2, pinned in full:
plan.json 95f6f1c02f8e235ff6083db1610d322710dbdfec7710b93a2d25ded916ab9bd5; staged_digests.json
efdda6a03efeb243ac87e32352ee04781a1970f54f19847dcdad5195eecbd31d; request/seal_request.json
872aa66cadf2ee98cdd9c3302eeaa07c86666966e5816fec686849534d2b3480; request/seal_workloads.tar
82c101ebf09db15f87c0b4487a025e3f13149dde3ec9440fc6c1cc7560257311; passes_b1.json
3ba37325b172943663657c41928d4a07be2e762f1a7be7d68e548658669f922f. Role B's side: the set file
cloud\newpools_cd_fresh60\set_ids.json 0660c3b7e2e1d2fefa1d194088ce0eece705995e7934958e8423d445eb520b35 (also the
declared set of config/cloud_reference_sets.json, D-1124) and PLAN_CD.json
5f8d29aaa5f94880287fef562ca578cfef8c1a611399096c6cd5a3b7b37578da. Chunk rule: light_run.split_ids on the sealed set's
own item order into 3 contiguous chunks, newpools_cd_fresh60_01 to _20, _21 to _40, _41 to _60, the same for both
arms; light_run.sealed_set_items checks every item against the seal request before anything is built.

Six light_run.py run launches through docs/loop/private/role_starts/start_kg_on.cmd, in waves 60 s apart (R2): on m1,
off o1, on m2, off o2, on m3, off o3. Every launch `--types gpu_1x_a10` alone (no A100 or other fallback), 20 documents
each, `--arms B3 --component`, `--hold-minutes 85 --run-minutes 75 --item-minutes 20`.
- On: `--commit c9fec099...`, out external/s05/KG_ABLATION_20261202/runs, `--session output/light_runs/KG_ON_session`.
- Off: `--commit e9cccd28...`, out external/s05/KG_ABLATION_20261202/runs_off, `--session output/light_runs/KG_OFF_session`.
- Logs output/light_runs/KG_ON_logs (one folder for both arms, m1 to m3 and o1 to o3).
- Per chunk the machine type of each arm is recorded from that run's light_run_summary.json `machine.instance_type` and
  its results provenance.json (R7).

Read time: T0 plus 110 minutes (T0 as in section 4), written in DECISIONS before the first launch and never moved.

Rule 15, a dated exception (S7, 2 Dec 2026): rule 15 asks for scoring by script as each item finishes into one
accumulating file. Here the runs are rented and role B reads once, so nothing is scored as items finish. The
accumulating record is the two session folders output/light_runs/KG_ON_session and KG_OFF_session, one entry per
finished document. At the read time the lead copies them, with each run's plan.json and light_run_summary.json, to
role B, and the table comes from one role B session, docs/loop/private/role_starts/start_b_kg_ablation.cmd (request
REQUEST_ROLE_B_KG_ABLATION), whose one paired command is `kg_paired.py --reading np_cd --off ROWS_KG_OFF.jsonl --on
ROWS_KG_ON.jsonl --expect-n 60 --set-ids <set file> --off-missing ... --on-missing ... --out KG_PAIRED.json`; the
result file is _xfer\B_to_lead_dev\KG_ABLATION\KG_ABLATION_RESULT.md, within 2 minutes of compute once started.

LAUNCH PATH (FILLED 2 Dec 2026, lead): L1 chosen and built (8ca8e6dc), scoped by blind review 2 (S12, 4e444905), gate
check 824. tools/loop/light_run.py `sealed_commit_variant` admits a sealed set planned at P at a run commit C only
through an entry of config/sealed_set_variants.json (file SHA-256
5722fc32075871c58989ed1bc04e4f907c2270641b14d87293bbf763661b7438) naming that sealed set, P and C, when P is an
ancestor of C and `git diff --no-renames --name-only P C` is a non-empty subset of the entry's `allowed_files`; the one
shipped entry is NEW_CD_FRESH60, e9cccd28 to c9fec099, config/ontology_runtime.json alone. Under a variant the frozen
tag, the seal request and staged_digests are checked against P, exactly as sealed; the variant record (sealed set,
planned and run commits, changed files, each changed file's blob SHA-256, allow-list file and SHA-256) goes into
plan.json (`items.source.commit_variant`) and light_run_summary.json (`commit_variant`). Proofs:
tools/loop/sealed_variant_checks.py on a throwaway repository (7 proofs: the planned commit, the declared allowed-only
descendant admitted with its blob hash, an undeclared run commit, another set name, another changed file, a
non-descendant and a missing allow-list refused; neutralised by an entry allowing the other file, failed, restored,
passed); light_run_checks.py 19 of 19. Shown on the real set without a launch, after the scoping: system_decision,
code_package, decoding_refusal and sealed_set_items pass on all 60 documents at c9fec099 (the variant record as in
outcome 1) and at e9cccd28 (no variant), both as one-arm components. No re-seal. Rejected options: L2 (re-seal at
c9fec099, about 0.6 USD) and L3 (contradoc_val34, the beta traces Seckin limited to diagnosis on 1 Dec,
G-20261201-0907).

## 7. Cost forecast and cap

| Step | What | Machines | Forecast USD | Guard forecast | Cap USD |
|---|---|---|---|---|---|
| 1 | B3 graph-on on the 60 fresh60 documents, c9fec099 | 3 A10 | 5.5 (3 x 85 billed minutes x 1.29 USD an hour) | 7.13 (x 1.3) | |
| 2 | B3 graph-off rerun on the same 60 documents, e9cccd28 (R2) | 3 A10 | 5.5 | 7.13 | |
| both | one cap for the two arms | 6 A10 | about 11 | 14.26 | 15.00 |

The forecast line in DECISIONS carries the SHA-256 of start_kg_on.cmd and start_b_kg_ablation.cmd as they are at
launch (S4).

Money (R9): hard limit 750 USD (D-1164). D-1162's order puts attempt 4 first; this run starts when it is ready, the
dry check reads that the graph adds pairs, and the reaper's ledger leaves its 15 USD cap plus the 10 USD reserve. If a
forecast would cross 750, the latest item is cut first. No API spend. Under D-1164 nothing heavy runs on the laptop:
the runs are rented, and role B's read is a small scoring step.

## 8. Who scores

Role B, once, at the read time (the lead opens no reply or interim score before it): rows_capture.py (54b7d954) with
fallback_read_v2 (195b5ceb) through newpools_read.py (b99a3b9e) quote read, once per arm, on role B's np_cd plan
(PLAN_CD.json 5f8d29aa) with only `b3_runs` changed to that arm's run map and the stored B1 passes unchanged; then
kg_paired.py on the two rows files and, for the noise floor, on the stored graph-off rows against the new off rows;
budgeted_score.py (a668d50f) per arm; the outcome 1 counts and run checks from audit/ontology_runtime.json, plan.json,
light_run_summary.json and provenance.json fields only. The lead takes figures only from role B's hand-back. Request:
docs/loop/stages/drafts/REQUEST_ROLE_B_KG_ABLATION.md.

## TO_FILL before FINAL

1. FILLED: launch path L1, 8ca8e6dc, scoped in 4e444905, check 824 (section 6).
2. FILLED: the stored graph-off session, used for the noise floor only (section 4), manifest c8960820; its B1 entries
   are the stored B1 of both arms, read through role B's PLAN_CD.json (5f8d29aa) b1_pass list, unchanged.
3. FILLED as a draft: request docs/loop/stages/drafts/REQUEST_ROLE_B_KG_ABLATION.md (no new bundle: role B's
   budgeted_np_score_wt at 6111bb50; kg_paired.py and its checks shipped as files equal to the committed blobs at
   4e444905); start file docs/loop/private/role_starts/start_b_kg_ablation.cmd, every request command ALLOWED by
   role_start_check (its two file guards wait for placing). Left for placing at T0 plus 110: the two sessions' entries,
   run metadata and MANIFEST.json with the copy time, and the request's TO_FILL lines (entry counts, run ids, MANIFEST
   hash and file count, answer_by).
4. The dry check's reading (KG_DRY_CHECK_20261202.md) that the graph adds pairs, recorded in DECISIONS.
5. T0 and the read time, in DECISIONS with the forecast line (cap 15 USD for both arms, the two start files' SHA-256).
6. The two blind Opus reviews and their answers (review 1: 14 gaps, R1 to R14; review 2: 13 gaps, S1 to S13; all
   applied).
7. This file's SHA-256 and commit, in DECISIONS.
