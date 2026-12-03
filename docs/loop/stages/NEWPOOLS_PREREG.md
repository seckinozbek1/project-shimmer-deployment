# NEWPOOLS pre-registration (written 2026-12-01; FINAL before any reply of these sets exists)

Form follows BETA_PREREG.md sections 10 to 13. Binding conditions: G-20261201-0905, -0907, -0915, -0920, -0955. Written before any reply of any set below exists. After 12:30 a change of set, measure or bar is a new dated section, never an edit.

## 1. Code and systems
- Code frozen at e9cccd28 (tag v1.0-beta-freeze-2). No code change. Bundle shimmer_beta_freeze2.bundle (f11cd25b).
- Two sealed answers per item from one bundle: Shimmer and B1 (the bare model, one pass, same bundle). No cloud arm. Graph relations mode off.
- Beta traces are used only to diagnose causes (G-20261201-0907); no beta score is recomputed; beta results stay unchanged and are reported beside these.

## 2. Sets (counts from role B NEWPOOLS_DRAW counts.json; ids and digests copied into section 9 at finalisation)
- SEM-TAB-FACTS manual train, two-class (entailed, refuted): big = 45 articles, 409 statements (260 entailed, 149 refuted). micro_1 = 26 statements (2 articles), micro_2 = 31 (2 articles): development only, never pooled with the big set. micro_3 and micro_4 exist but are not run.
- SciTab, two-class (supports, refutes): 12 unused papers, 118 claims (65 supports, 53 refutes). No micro set exists (all in big).
- ContraDoc fresh60: the 60 documents of the fresh 100 that the stopped TRIAL40 never drew or built (D-869), computed by role B. The draw left 0 ContraDoc after exclusion (all 891 sit in earlier lists).
- Note: the SEM-TAB part is fed to the frozen adapter as part "dev", two-class, because the config at e9cccd28 declares only dev and test. It is not comparable with beta semtab_b30 (three-class).
- If time forces a smaller big set (G-20261201-0955 item 4), the cut is written here before any reply (OPEN).

## 3. Measures
- Primary per arm, per set: full-coverage score. An abstention, an empty, refused or unreadable answer counts wrong. SEM-TAB and SciTab: two-class macro-F1. ContraDoc: binary accuracy per document. Coverage is reported beside every score; read errors counted beside; a partial run is scored n of N. The 5 percent coverage rule of D-871 is a note only; a figure is written for every arm in every case, in the same report form whatever the result.
- Arms scored: (a) Shimmer plain, (b) B1, (c) Shimmer with fallback (section 4).
- Also reported: the number of decisions where Shimmer differs from B1, and of those how many Shimmer got right and how many wrong.

## 4. Scoring rule under test: "Shimmer with fallback" (pre-registered)
```
for item in set:
    s = shimmer_answer(item); b = b1_answer(item)   # same bundle, same item
    if s is ABSTAIN or s is EMPTY or s is UNREADABLE or s not in label_set:
        final = b                    # B1 answer; if b is also unreadable, final = WRONG
    else:
        final = s
    correct = (final == gold)        # coverage = share of items with a readable final
differs = [i for i in set if readable(s_i) and readable(b_i) and s_i != b_i]
report len(differs), count(s_i == gold), count(s_i != gold) over differs
```
Three-class sets only (none today): "not enough info" maps to the neutral label; listed as an option for the micro choice below.
- Built: benchmark/baselines/fallback_read.py at commit 0326cd7f, SHA-256 21a7f2eee75b76a47ae59b1950ab5a15bcf58020facec9b5182288dc6d5d6ffa. Its fixture checks (benchmark/baselines/fallback_read_checks.py) run clean. It imports beta_read.py unchanged and refuses to run if beta_read.py's SHA-256 is not the cf07f9bd value. An answer outside the label set goes to the fallback; plain Shimmer keeps it as a miss, as beta_read does.

## 5. Hypothesis and bar (G-20261201-0915)
- Primary: pooled paired difference (Shimmer with fallback minus B1) over the three sets, pooled over items with set-balanced reporting; non-inferiority margin 3 points. Stated in words as "not worse than B1 by more than 3 points" or "not shown", with the 95 percent interval beside.
- Secondary, per set: no set worse than 5 points.
- Intervals, as fallback_read.py computes them: 95 percent BCa paired bootstrap clustered by document (ContraDoc), table (SciTab), article (SEM-TAB), score_negotiation.bca with its seed 20261109. The pooled interval is resampled over all clusters of all sets. McNemar for ContraDoc. Plain Shimmer against B1 is reported with the same intervals, not as a bar.
- Results are never called passed, met or beaten; no word is stronger than the interval allows.

## 6. Micro sets (development only)
- micro_1 and micro_2 (SEM-TAB) may only choose between pre-listed scoring options: fallback on or off; for future three-class sets, "not enough info" mapped to neutral or not. No code, bar, set or margin can be chosen from them.
- The option is chosen only if both micro sets point the same direction (fallback arm minus B1, same sign); otherwise the default is fallback on as written in section 4. The choice is written here, dated, before any big-set reply is read. Micro results go to FOR_SECKIN as one line each (Shimmer, B1, difference, coverage, number of changes) and are labelled development data.

## 7. One look
One look per set, k = 1, logged before its score is read. The three sets run in parallel. Voids: a change after a reply exists; a second read of any set; any read of a closed set; a document, table or claim found read earlier by any system (dropped and counted).

## 8. Limits, said beside every figure
- Small sets: 118 SciTab claims in 12 papers, 60 ContraDoc documents; intervals are wide, and a non-inferiority statement may not be reachable.
- Phi-4 may have seen these public sets in training; this affects both arms.
- The SEM-TAB manual-train label quality may differ from its test split.
- The ContraDoc fresh60 are leftovers of a list made 19 November. Role B reports that all 60 were on the development side: 44 were in BDEV's staged development items, and 16 were moved to development by D-S63, which are also D-S100 leakage exclusions. They were never read by a system as far as the records show, but they are not hidden from the builder. The ContraDoc figure is therefore labelled a development-side reading, not a held-out one. Labels: 15 contradictory, 45 clean.
- SEM-TAB was fed to the frozen adapter as part "dev". It is two-class and not comparable with beta semtab_b30 (three-class).
- Beta results are unchanged and reported beside these.

## 9. Bound items
- Code e9cccd287d64a628b7b1bc546bc901fdcb00941c (tree cd09dac8, tag v1.0-beta-freeze-2), code bundle f11cd25b (2830769 bytes).
- Draw: draw_sets.py seed 20261201, role B NEWPOOLS_DRAW (exit 0). Set digests:
  - SEM-TAB and SciTab: counts.json items_sha256 and units_sha256;
  - ContraDoc fresh60: items and units aadbe7b3fd33974d47a4952d23e98bea949f246a0ea753c9a009a7204c4b13e4.
- Bundle groups (role B NEWPOOLS_BUNDLES): SEMTAB_MICRO, SEMTAB_BIG, ST_BIG, CD_FRESH60 (manifest 22ad1658).
- Scorer: fallback_read.py 21a7f2ee at 0326cd7f, over beta_read.py at cf07f9bd.

## Settled points (lead, 1 Dec, recorded in DECISIONS)
1. The pooled difference is item-weighted. The set-equal pooled figure is shown beside it as secondary.
2. "Differs" means any readable disagreement.
3. If the micro sets disagree, fallback stays on.

## 10. Addendum (2026-12-01 12:22 +0300, before any reply of these sets exists; Seckin 12:08, G-20261201-1208, D-1123)
- SEM-TAB-FACTS is dropped from this round: no SEM-TAB run is read or reported (the micro seal ran, no part ran).
- A cloud arm is added for ContraDoc fresh60 and SciTab 118: both groups (judge_direct, judge_reason), chosen as beta_read chooses, reported beside the other arms with its interval. It is descriptive, not a bar; the primary hypothesis (section 5, fallback minus B1, non-inferiority 3 points) is unchanged and now pools ContraDoc and SciTab only.
- D-950 check: every arm is reported in full coverage (empty or abstain counted wrong) with coverage beside it; plain Shimmer is reported beside Shimmer with fallback, so the empties-as-wrong figure is always printed.

## 11. Addendum: quote gate (2026-12-01 13:49 +0300, before any reply of these sets exists; Seckin 13:46 and 13:48, G-20261201-1346, G-20261201-1348)
- A fourth arm is scored from the same recorded runs, with no change to the frozen system: (d) Shimmer with quote gate and fallback. Reported beside (a) plain Shimmer, (b) B1 and (c) Shimmer with fallback, each in full coverage with coverage beside it (D-950), each against B1 with the section 5 intervals.
- Rule, per item: s = Shimmer's label, b = B1's label (both as section 4 reads them).
  1. If s is ABSTAIN, empty, unreadable or outside the label set: final = b (section 4 unchanged).
  2. Else if b is readable and s != b: s is kept only if at least one Shimmer finding for that item's rule in the run carries a quote, and every quote field of that finding (quote, and quote_b where present) is found verbatim in the document text the run read, after Unicode NFC and whitespace collapse only (case kept). If no finding of that item carries such a quote (including a label reached with no finding), final = b.
  3. Else final = s.
- Also reported for (d): the number of items where rule 2 applied, how many kept Shimmer and how many took B1, and of each how many were right.
- If the recorded runs turn out to hold no readable quote fields for a set, (d) is not scored for that set and the report says so; (c) stands as the scored rule.
- The primary hypothesis (section 5) is unchanged: it stays on (c). Arm (d) is reported with its interval and is not a bar. Its scorer is written, fixture-tested and its SHA-256 recorded here as a dated line before any reply of these sets is read.
- Not in this round (v1.0 plan): code over tables, majority voting over several bare samples, mixing different models, Phi-4 skill training, layer removal, the quote gate as code inside the system.

## 12. Addendum: naming, quote definition, tests, reporting (2026-12-01 13:50 +0300, before any reply of these sets exists; independent review relayed as G-20261201-1400)
- Naming: arms (c) and (d) are a named second system, "post-beta additions, fixed before reading". The headline figure of every report is plain Shimmer (a) in full coverage against B1 (b). The section 5 non-inferiority figure on (c) is still computed and printed as written, under that name, never as the headline.
- The B1 answer used by (c) and (d) is the B1 arm's own recorded prediction for the same item, read as section 4 reads it.
- Quote definition for (d): only the finding fields quote and quote_b are read. A quote field counts only if, after Unicode NFC and whitespace collapse, it has at least 12 characters and at least 2 whitespace-separated words; shorter counts as no quote. Case is kept; no number-format normalisation. A finding with no counting quote field cannot keep Shimmer's label. With several findings for an item, Shimmer's label is kept if at least one finding passes fully.
- Item order: sorted by item id. A partial or early-stopped run is scored n of N: an item with no Shimmer label is ABSTAIN and takes B1's answer in (c) and (d), and counts wrong in (a).
- Tests beside the intervals: exact two-sided McNemar for (a), (c) and (d) each against B1; an exact two-sided sign test over the items where (d) replaced Shimmer's answer with B1's (win: B1 right and Shimmer wrong; loss: the reverse). SciTab intervals are clustered by paper (12 papers).
- Limits said beside the figures: with 60 and 118 items only paired differences of roughly 12 to 15 points are visible. Allowed: paired counts and intervals, "no detectable difference". Not allowed: "equivalent to B1", any per-layer claim, pooling with the beta, any general claim.
- Reporting: the beta figures as recorded (ContraDoc Shimmer 22 of 34, B1 27 of 34) with their D-950 second figures; SEM-TAB-FACTS dropped from this round, by decision; ContraDoc 60 is the remainder of an earlier list, not a random sample, with its class balance (15 contradictory, 45 clean) and the majority-class baseline (45 of 60); the cloud model's id and version as the provider reported it; no value-per-token claim, since no multi-sample bare baseline (majority voting) exists.
- Scoring is done by scripts only (fallback_read, quote_read), run by role B; the quote_read SHA-256 is added here as a dated line before any reply is read.

## 13. Addendum: claim records and document text for (d) (2026-12-01 14:03 +0300, before any reply of these sets exists)
- For a finding of relation claim_not_met, quote_b holds the claim itself (the rule's own text, by design: scripts/finding_record.py at e9cccd28, the field note for [compare: cells]); it is not document text and is not read. Only that finding's quote (the cells Python selected) is checked, under the section 12 definition. All other relations: quote and quote_b, as section 12 says.
- Document text for the quote check: the bundle's own context file for each document (the text the run read), passed to the scorer as its document-text folder; never the answer key and never reviewed_document.md (which carries the findings' own quotes). Only if that file is missing, the exact text sent to the model in the run's recorded requests.
- Limit said beside (d): the cells in a claim_not_met quote are selected by Python, so the check on them tests rendering more than the model; the report gives (d)'s rule-2 counts by relation.

## 14. Scorer line (2026-12-01 14:06 +0300, before any reply of these sets exists)
- Arm (d) scorer: benchmark/baselines/quote_read.py at commit 864a63ed, SHA-256 41942bfffe71903cc16b3ffb26e72b926360e81f2ff2c85fcb56512a2094b127; its fixture checks (quote_read_checks.py, SHA-256 081a275bd2bad0fd19eff61a3b994536f0919ddf397fd2fa65e33f7a0bc3074c) run 63 checks clean. It imports fallback_read.py (21a7f2ee) unchanged and refuses a changed one.
- Correction (2026-12-01 14:07 +0300, still before any reply): the SHA-256 above was of a CRLF working copy; the committed file (LF, commit 864a63ed) is SHA-256 dab9b6f4b97de84682fb8a3130b2a64ae891dd6df3a160e874d9a97e4d34d9bc, and that is the pinned value. Its checks rerun on the LF copy: 63 clean.

## 15. Reading wrapper (2026-12-01 15:38 +0300, before any reply of these sets is read; Seckin 15:28, G-20261201-1528)
- The pinned scorers know only the beta readings. benchmark/baselines/newpools_read.py (commit b2d0fed8, SHA-256 d813de301f37d1e58409fd91080124578fed64212c66c8b0cc8ea51f4f7e41e4; checks newpools_read_checks.py 05a4bf46a7fea16a2cc6891c8d8f77fe3724289b8def43b502b32f9d2cd3930c, 64 clean) registers two readings at runtime only, np_cd (set newpools_cd_fresh60, as the beta cd reading) and np_st (set newpools_st_big, as the beta st_a reading, two-class macro-F1), and calls fallback_read and quote_read unchanged, both sets in one call (pooled figures as section 5). The cloud arm is read from its one run folder holding both groups, descriptive. It refuses unless beta_read.py, fallback_read.py and quote_read.py have their pinned SHA-256.
- SciTab clusters: no table-to-paper map exists; unless role B supplies one ({table id: paper id}, 12 papers) before the read, SciTab intervals are clustered by table (32), and the report says so. This replaces the paper clustering of section 12 only if no map is given.

## 16. Reading time fixed (2026-12-01 15:42 +0300, before any reply of these sets is read; Seckin 15:40, G-20261201-1540)
- The one read of each set (section 7) takes place at 17:10 +0300 on 1 Dec 2026, with the items whose arms have finished by then. Every arm is scored n of N in full coverage (section 3): an item with no Shimmer or B1 answer at 17:10 counts wrong for that arm, and (c) and (d) fall back as section 4 says. Items not finished by 17:10 are never read later in these sets. This fixes the time of the one read; it changes no set, measure, bar or margin.

## 17. Named third system "mixture" (2026-12-01 15:51 +0300, before any reply of these sets is read; Seckin 15:50, G-20261201-1552)
- Per item, three votes: ruled Shimmer (arm (d) where it is scored for the set, else arm (c)), B1 (b), and the cloud arm (the group beta_read chooses). An unreadable or missing answer gives no vote. Final = the label with at least two votes; if no label has two votes (all differ, or fewer than two votes agree), final = ruled Shimmer's answer (which itself falls back as section 4 says). Full coverage, n of N, same intervals and McNemar against B1 as section 12.
- It contains the cloud model, so it is never presented as Shimmer's own result; it is reported on its own line, named "mixture (ruled Shimmer, B1, cloud)". Report lines: plain Shimmer (headline), ruled Shimmer (c) and (d), mixture, B1, cloud.
- It is computed from the stored predictions of the 17:10 read by a script whose SHA-256 is written here before 17:10; if no script is pinned by then, the mixture is not reported for these sets.
- Not today (new run or freeze needed): the table code tool and majority voting over several samples of one model; after 2 Dec 11:00.

## 18. Withdrawal of section 17 (2026-12-01 15:54 +0300, before any reply of these sets is read; Seckin 15:52 and 15:53, G-20261201-1554)
- Section 17 ("mixture") is withdrawn and is not computed or reported. Shimmer runs on the open model only; the cloud arm is a comparison reference only and is part of no Shimmer system. The 17:10 read reports: plain Shimmer (headline), ruled Shimmer (c) and (d) (both open model only), B1, and the cloud reference.

## 19. Items unfinished at 17:10, and hardware (2026-12-01 16:27 +0300, before any reply of these sets is read; Seckin 16:05 and 16:26, G-20261201-1607 and -1627)
- This replaces the last sentence of section 16 ("Items not finished by 17:10 are never read later in these sets"). At 17:10 every arm is read on the items finished by then, n of N. Items not finished by 17:10 are not dropped: their runs continue, and when they finish they are read under the same rules, scorers and pins, once, and reported on a separate line marked "after 17:10" beside the 17:10 line. No item is read twice; no set, measure, bar, margin or scorer changes. The 17:10 target stays.
- Hardware: the same sealed package (code, weights, engine, decoding settings, prompts) may run on other machine types; only the hardware changes, and each report names the machine type of every arm. All arms of one item are read from runs of the same package. If an arm of an item exists from two machine types, the run that finished first in full is read; the other is never read.

## 20. SEM-TAB-FACTS back in (2026-12-01 17:25 +0300, before any reply of a SEM-TAB set exists; Seckin 17:24, G-20261201-1725)
- Section 10 dropped SEM-TAB-FACTS; this section takes the big set back in: 409 statements in 45 articles, two-class, fed as part "dev" (section 2). The micro sets stay development only and are not run now.
- Arms and rules as for the other sets: plain Shimmer (headline), ruled Shimmer (c) and (d), B1, cloud reference (descriptive); full coverage, n of N, D-950 figure, section 12 intervals with clusters by article, section 19 for items unfinished at a read time. Its read takes place when its arms finish, under the pinned scorers; a SEM-TAB reading entry is added to newpools_read before any SEM-TAB reply is read, and its SHA-256 is written here first.
- Not pooled into the section 5 primary figure (it stays ContraDoc and SciTab); SEM-TAB is reported on its own line.

## 21. Run path for the Shimmer and B1 arms (written 2026-12-01 17:49 +0300, before any Shimmer or B1 reply of these sets exists; Seckin 17:48, G-20261201-1750)
- The Shimmer and B1 arms of ContraDoc 60, SciTab 118 and SEM-TAB 409 run through the rented light path (tools/loop/light_run.py) instead of the laptop admit: the same code commit as the sealed bundles (e9cccd28, tag v1.0-beta-freeze-2), the same weights checked by SHA-256, the same engine and decoding settings, the same prompts and item lists (checked against the bundle manifests); every run writes a provenance file and the runner refuses any stage whose hash differs. Only the run mechanism and hardware change (rule 9); each report names them. Its SHA-256 is written here before the first run on these sets.
- Run path pinned (2026-12-01 18:29 +0300, before any run on these sets): tools/loop/light_run.py SHA-256 8e47665ca64f23f2abf96d29e56f4a5da69993a40fc9be739d77d9e7d27ffbaf, tools/loop/light_remote.py 749f25de6d833681ffe5bbee12826e725076ca6399643ed1207bfd184a3bda55, checks light_run_checks.py 778241ba (17 clean); pin external/s05/LIGHT_RUN/pin_bcv_e9cccd28.json 56eedc87 (asset archive 750cf50d, install lock, environment, argv and decoding digests of the admitted e9cccd28 pair). Smoke on 2 ContraDoc validation items (not a set of this pre-registration): 4 of 4 entries exit 0, execution integrity passed. Machines: A10, with A100 SXM4 as fallback; each item's B3 and B1 run on the same machine type, and the report names it.

## 22. SEM-TAB scorer pin and launch waves (written 2026-12-01 18:56 +0300, before any SEM-TAB reply exists)
- The SEM-TAB reading np_sem is read by benchmark/baselines/newpools_read.py SHA-256 b99a3b9e5f9ae3217acc36c02193d8f9d91bf6386e33db1fdcca944fc97ea9dc (checks newpools_read_checks.py 19d024b3e165e852472741a47886e3624f8d47c0f1f9a57d31b2f2e2aafa5166, 95 clean). np_sem is two-class, scored as st_a, set name newpools_semtab_big, clusters by article through --article-map (45 articles); without the map it is refused for clusters and reported by table, named as such.
- The ContraDoc and SciTab readings (np_cd, np_st) keep the section 15 pin d813de30 for every read of these sets, so the scorer does not change between the 17:10 read and the later lines.
- Launch: the 18:40 start of 15 machines at once was refused by the provider (HTTP 429); every machine was stopped and verified, no item ran. The same commands and chunks start again in waves of at most 3 machines; the runner and its pins are unchanged.

## 23. The 21:30 choice of the improved Shimmer, and the ContraDoc ruled arms (written 2026-12-01 21:28 +0300, before any Shimmer or B1 reply of these sets is read; Seckin G-1726, G-1727, rule 19)
- Candidates scored on development data by 21:30: ratchet round 1 (commit 8e6615880a89467bb7ff20f0d0780e94a91ab604, config choice_decision.passage_pair 0.5) tied with e9cccd28 on 4 ContraDoc development documents and stays below the alpha line (rule 19: not enough); the SFT adapter (issue 347) was scored only by its own development harness, and its loader (commit d4e030a0, off by default) has not yet run on a machine, so it cannot be read in Shimmer tonight; rounds 2 to 4 and the RL checkpoint were not scored by 21:30.
- Choice: no candidate is at or above the alpha line on any measure, and none is better than e9cccd28 on development data. The improved Shimmer for these sets is therefore e9cccd28 itself, the same as plain Shimmer (arm (a)); no separate improved arm is run or read on these sets. Reported as "no improvement found by 21:30; not enough against the alpha line". Ratchet rounds and the adapter continue on development data only; nothing they find is read on these test sets.
- ContraDoc ruled arms: the pinned fallback_read.py (21a7f2ee) reads the ContraDoc label set as {FLAG, CLEAR}, while the ContraDoc rows carry "contradictory" and "not contradictory", so every ContraDoc row counts as outside the label set. Arms (c) and (d) and the readable-coverage line are therefore not reported for ContraDoc (np_cd), with this reason beside the table; plain Shimmer (a) and B1 (b) accuracy are unaffected and are read as pinned. SciTab and SEM-TAB are not affected. The scorer is not changed before the read.

## 24. Restart addendum (2026-12-01 23:16 +0300, before any Shimmer or B1 reply of the three sets is read)

- The lead session stalled at 22:08 and was restarted at 22:59 (G-20261201-2301). Nothing of the three sets' Shimmer or B1 arms had been read.
- ContraDoc 60 and SciTab 32 tables ran complete (120 and 64 entries). SEM-TAB chunk 2 (items newpools_semtab_big_15 to 21) failed on its machine (backend_failure on the first item, the rest exit 1 within seconds): a machine fault, not an answer. Those 7 items are rerun at the same commit e9cccd28, pin and settings into output/light_runs/NEW_SEMTAB_BIG_session_rerun, and read later on their own line (rule 13). The first read takes the other 74 SEM-TAB items; the 7 count as not answered there under section 3's full-coverage rule.
- The rerun was started with tools/loop/light_run.py at SHA-256 77fe80085533d30c093cc29c5168e8ad1169c4adc9aeebaf15c38ee5ba6031a1 (commit 82664d91), not the pinned 8e47665c (now committed byte for byte as c7fbae1d). The only change: a start call whose ssh channel passes 60 s is checked on the machine before it counts as a stop, and a fetch command. tools/loop/light_remote.py (what runs on the machine) is the pinned 749f25de, unchanged. Every rerun report names this.
- ContraDoc arms (c) and (d) stay unreported (section 23).
