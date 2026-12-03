# Pre-registration: generation through the Claude API on sampler v2 cards, v2dev_1, first step of 6 items (27 November 2026)

Status: FINAL (27 Nov 2026, 17:33 +03:00). Every condition below holds: wed/part4-redline merged after its rented check (3096925e, D-1033); the v2 small-call prompts with proofs; the Claude generator switched on that branch under its rented check; the bound commit and every hash filled (no TO_FILL); the runner reviewed in three rounds (D-1040 condition 1 met). Written before any reply of this generator on v2 cards exists. The paid call still waits for D-1040 condition 2 (a fresh provider reading of spend and limit, and whether the limit is a hard stop). Earlier status: DRAFT. It supersedes docs/loop/stages/GEN_API_PREREG_20261127.md (04:38, written for sampler v1 cards), which no launch may bind to. This file becomes FINAL only when all of the following hold:
- wed/part4-redline has been fixed after its two code reviews, has passed its rented check and is merged.
- The v2 small-call prompts (conditional_offer, earlier_text) exist and have proofs.
- The v2 generator settings are switched to the Claude generator on a branch that has passed its own limited rented check.
- The bound commit and the code and set hashes below are filled in.
- This file is committed.

The file is written before any reply of this generator on v2 cards exists. Nothing in it is changed after a reply exists. A later change is a new dated file.

Decision ids:
- D-1002 (the conditions)
- D-1007 (one OLMo smoke; a miss goes to the API)
- D-1009 (the smoke miss)
- D-1011 (the plan)
- D-1013 (the model split)
- D-1017 (fates were random on v1 cards)
- D-1018 (the fate-rule design)
- D-1019 (sampler v2 and its simulated ceilings)
- D-1020 (class F as built)
- D-1021 (these targets)
- D-1022 (the earlier-text choices; conditional labelling held)

## What is generated
- Generator: claude-sonnet-4-6 (registry tool_roles; bare alias). The live model id is read from the provider and recorded per call. A deprecated model stops the run.
- Cards: sampler v2 (config/neg_synth_v2.json at the bound commit, reached through the command's --config option). Each card records the v2 sampler digest, which covers neg_synth_v2.json.
- Mode: small calls. At the bound commit the v2 config's call_mode is small_calls and its api_generator block is active, the same as the v1 block after D-1013 (wed/part4-redline 3032b6ec). generator_family stays "olmo" for the default path, which still refuses a Claude generator. API mode exempts only the block's own family from families_never_generator. The step includes the conditional_offer and earlier_text calls, and the separate revision call with k = 4 + round(mid x (N - 4)).
- Set: v2dev_1, development only, the first 6 items in recorded order. These items are new and no model has seen them. The 24-item step is later, with its own go, and its floors are fixed without reading these 6.
- Runs on: the laptop, as a paid API step in the cloud-reference pattern. It starts only after the operator's own approval line under the FOR_SECKIN SORU heading of 27 Nov (the lead never writes that line). The key is loaded in-process and never printed, logged or recorded.

## Declared choices (D-1019, D-1020)
- Seven classes, with plain_opposition as the catch-all (top share 0.40, so cannot tell).
- A statement on a whole open article is split into one per wording.
- Class F counts equal plain supports and oppositions in any round. The design's "in round k" was dropped and accepted as built (D-1020). The simulated figures of D-1019 were measured with this rule.
- Earlier-round text, for this step only and not as the benchmark's design (D-1022):
  - one earlier version (round k-1), only for wordings of open articles already in previous_ids;
  - written under the revision's word band and share band, checked for share and form only;
  - stored on the build as earlier_wordings, which nothing reads yet;
  - produced in small-call mode only.
  These choices change what (a) counts, and they are fixed here.
- Sibling overlap of earlier texts is not checked in Python. The five-word copy count below also covers earlier texts against sibling wordings.
- No statement is labelled in this step. The labelling of conditional statements is held for the operator (D-1022, the D-748 stance).

## Targets (fixed now; reported beside each figure, never as passed or met)
Two blind Opus agents proposed these and agreed on (a) to (e). D-1021 records the union for (f).
- (a) Field first pass: at least 0.80. This is the old floor, unchanged. It is not comparable to the OLMo 0.8692: that figure is an upper bound, and the field count changes with earlier_text and conditional_offer.
- (b) Items assembled: at least 3 of 6, unchanged.
- (c) revision_share: at least 0.90 of the first revision calls inside the band 0.30 to 0.70, measured in Python. The band is unchanged.
- (d) conditional_offer: every slot the cards mark conditional ends with a form the validator accepts, after at most one retry. It is read as "accepted in the final reply, under the one retry per field the settings allow", because the call log does not name the slot of each call. Its first pass also counts toward (a). If the 6 cards hold no conditional slot, the result is "not assessable".
- (e) Cost: a cap of 2.00 USD, enforced in-process and inside the 5 USD per-step rule. It is priced again at live rates before FINAL, and may only be lowered. The provider organisation's monthly limit was 100 USD, with 9.60 spent and a reset on 1 Dec, as last read by the operator on 26 Nov 12:56. The money line at FINAL records that reading, or a newer one if the supervisor makes it.
- (f) Stop line:
  - A miss on (a) or (b) holds the Claude generator route. There is no second try and no further paid generation step. An unpaid counts-only diagnosis follows (as in D-1009), and the operator decides.
  - A miss on (c) or (d) is reported beside its target and holds the route for the operator.
  - A refusal, the cap, an unresolvable model id or a deprecated model stops the run. That is not a measurement: no figure is read from it, and one infrastructure retry is allowed under this file. The runner allows one run per launch folder, and the guard accepts each approval heading for one run only. A retry therefore needs a new launch folder and the operator's own approval line for that run. Until both exist, the route is held.

## Fixed now and never changed after the step
retries_per_field, the word bands, revision_share_band and its midpoint, the class shares and fate table, the batch minimum of 16, the open-stance setting, and the part 4 targets. The batch minimum of 16 is sized for 24 items and is not assessed on 6. No prompt or threshold is changed using these 6 replies.

## Recorded only (no target)
Retries by kind, tokens, five-word copies and the class mix of the 6 cards. No M10, M4, red-line or kappa figure is drawn from these 6 items.

## Bound files (hashes filled in at FINAL)
- Bound commit: ba91ceef4e2ab86a100c893148b6c9a4f07cc522 (wed/part4-redline after its rented check, merged into the lead as 3096925e, D-1033).
- File SHA-256 values at the bound commit, over LF bytes. The validator is tools/neg_synth.py validate(); the scorer is tools/score_neg_advisor.py.
  - config/neg_synth_v2.json: 206c974855e68869629216b1d5fe35bc0969c0c22261f6edcb2b8f04876ddb33
  - config/neg_synth_small_calls_v2.json: c179e4790e44a60f21626af0a8f18ba7ff88a3976658d84a3eb351d6a2301748
  - tools/neg_synth.py: aa24954868663f60ae0b0595989ee05e4a614f7a096ffbeef83dc6d6877ad59d
  - tools/neg_synth_small.py: 1096528fe68c2d7fd78e276d6a848b379708ff7a070126871f7d83e4cae847d6
  - tools/neg_synth_api.py: 3f7f4ddcf8510d6c0d9ae11454501012359cc2806efbd95f5315c0b289f6be68
  - tools/neg_synth_cue.py: e568fb0d76ede3be4f7dee94a2abb0b3d02ec132762c522ea156cdbe5ca468f6
  - tools/score_neg_advisor.py: b55e2cc79747f0d089702adabd2b421917aeb1fc93ce38a474c107314f8f1a92
- Run-day values sit in the run file external/s05/GEN_API1/run_values.json, never in the runner, so that no hash points at itself. It holds the bound commit, the commit holding this file, this file's SHA-256, the cards' SHA-256, the deprecation reading of the run day, the run date, the SHA-256 values of the approval excerpt, the money snapshot, the spend store copy and the intent binding, the approval heading, the intent's run id, and role S's folders (worktree, work, hand-back and launch). The lead opens the spend intent on the real store before the role starts and books its close afterwards (the full cap if no hand-back arrives).
- The v2dev_1 card file digests: the 6 cards of this step, SHA-256 63a4a7b4214157be190a300589fcde547372cfe6d2f018155601c80217c079ea; the set folder's 48 cards, SHA-256 3c78668d4e598c775a8c123f44fbcfae0d04c250c8d1f2103ebe429913e87351. They were drawn without cost by role S on 27 Nov 2026 at 15:34 (+03:00), at commit ba91ceef, with the v2 config LF SHA-256 206c974855e68869629216b1d5fe35bc0969c0c22261f6edcb2b8f04876ddb33. Counts only reached the lead: 4 conditional slots, 19 earlier-text slots, key_status 34 decidable and 8 cannot tell. No card text was read by the lead.
- The runner external/s05/GEN_API1/launch.py, which holds the arithmetic of (a) to (d) outside the bound commit: SHA-256 (LF) 7485c5a4bf3d5558f1fb1b0c1992a81ec5a60970854ae56fd768f06cd65e67bb. It had two rounds of two code reviews (Opus and Sonnet); every blocking finding was fixed, and a third narrow check followed; 170 tests pass on fakes.
- The lead-side steps external/s05/GEN_API1/lead_steps.py (excerpt, open, snapshot, close): SHA-256 (LF) 25bc0762f954039bbeeab949562cdfd94e6f05785a0d8a1d8f5ab9c6b3528ef0.

Amended 27 Nov 2026, 18:10 +03:00, before any reply exists: the two hashes above replaced after the lead-side steps stopped reading role S folders (they load the bound files from the main repository at the bound commit); 173 tests on fakes. Amended again 27 Nov 2026, 20:20 +03:00, before any reply: the lead-steps hash replaced after the temp-tree removal and wider access tests; 176 of 176 on fakes (the lead's own run, 19:34 to 20:17).

## Labelling of these items (a later step, D-1032)
No labelling happens in this step. When the generated items are labelled later:
- the rounds stay as planned: two blind rounds (Opus and Haiku), with open items settled by two blind Opus agents and metrics computed in code;
- then a fresh, read-only Fable agent reviews the finished labels as the last step. It sees the items, the final labels and the reasons, but not who gave them, and says per item acceptable or not, with a short reason;
- an item it does not accept goes back to a new blind round on that item only, then the Opus settlement, then Fable again, until Fable accepts. Accepted items stay closed;
- there is no round limit. An item that comes back three times gets one plain line to the operator, and the work goes on;
- each return is a paid step under the usual rules.

## Amendment (27 Nov 2026, 18:41 +03:00, before any reply exists; G-20261127-1855 item 3)
- Under the hand-off regime, wherever stop line (f) sends a miss to "the operator" (a miss on (a) or (b): "the operator decides"; a miss on (c) or (d): "holds the route for the operator"), the route holds, and the next step goes to Fable as a planning question, then to two blind Opus agents. The safe option wins if they differ. The operator gets one plain line in the morning summary.
- Unchanged: no second try and no further paid generation step after a miss on (a) or (b); an infrastructure retry still needs a new launch folder and its own approval line, which the guard accepts once per heading (the operator's line, never written by the lead).

## Threat model (D-1040)
- The runner and the lead's steps guard against accidents, stale copies and a role that follows its request. They do not guard against a role S that acts against its request. Such a role could spend beyond the 5 USD per-step rule, up to the provider limit.
- The backstop is outside role S: the provider organisation's monthly limit, and a provider usage reading after the run. That reading goes into the morning summary.
- Before the paid call, a fresh provider reading of spend and the monthly limit is taken, and it is confirmed whether that limit is a hard stop. If it is not a hard stop, the step holds for a key used only for this run, with its own hard limit.
- If the reading after the run shows more than one run's spend, every paid role step holds until the cause is recorded.

## Limits stated plainly
These are made-up items. The generator and the annotators are Claude-family models (D-1013), and a Claude model also sits in the system as the cloud reference.
