# Open items

Everything found and consciously NOT fixed, with the evidence that found it, the reason it
was left, and what would settle it. Nothing here is authorized, started, or scheduled. An
entry is a record, not a plan.

This file is WRITTEN AT THE END OF EVERY PASS and READ AND REPORTED AT THE START OF EVERY
PASS, before any work is proposed. An item leaves this file when it is fixed, when the
evidence that put it here is shown to be wrong, or when the operator closes it.

What does NOT belong here: work the operator deliberately deferred (that is the roadmap, and
the tuning backlog is in `docs/fix/TUNING_BACKLOG.md`), and anything that is merely undone
rather than found. A thing earns a place here by having been SEEN and PASSED OVER.

---

## 1. The preamble unit adds two fields read from prose that no rule names (issue #1)

**What it is.** `pairing_map.split_units` makes a preamble unit of the text above a
document's first body heading. On the clinical sheet that unit carries the fields `http` and
`two offer`, read out of ordinary prose by the structural label reader. No rule names either
label, so neither reaches a finding, but they sit in the pairing map as if they were declared
fields of the document.

**Evidence.** Run v12's `audit/pairing_map.json`, unit
`u00-returned-result-sheet-batch-review`. The same two labels appear in the v9 fixture
measurements taken when the preamble unit was built.

**Why it was left.** They are inert: no rule pairs on them, so they cannot mint a finding or
an amendment, and the preamble is excluded from `unmatched_findings` so they cannot become a
missing-field report either. Tightening the label reader to reject them is a change to a
reader that every corpus depends on, and the same tightening is entangled with item 6.

**What would settle it.** A measurement across all twelve corpus documents of what the label
reader admits from preamble prose, showing whether a stricter rule (a label must be followed
by a value on the same line, say) loses any real field on any document. That is a
fixture-only measurement; it needs no run.

---

## 2. Every run makes one uncomputable PRACTICE_AUDITOR call on the sheet header (issue #2)

**What it is.** The sheet header pairs with CONV-L03, whose `absence_path` is `judged`, so
every run spends exactly one model call asking a narrow question about a unit where Python
cannot compute an answer. The call returns something, the something is never promotable to an
amendment, and the next run makes the same call again.

**Evidence.** Run v12 `logs/call_evidence.jsonl`, call
`3fcb7361afdb4e1d947e9ac57af23724`, carrying rule CONV-003 (the registry id for CONV-L03) and
the preamble unit. The scorer's false-negative evidence class for the missed fifth entry is
`EVIDENCE_PRESENT_IN_MODEL_PAYLOAD`, which is this call.

**Why it was left.** It is one call, it is honest (the rule genuinely applies to that unit),
and suppressing it would mean suppressing the only path by which that rule could ever be
answered. The waste is real but small, and the alternative is a special case.

**What would settle it.** Either the comma decision in item 6 (which would make the figure
computable and the call unnecessary), or a measurement of how often a judged absence-path call
on a preamble unit produces anything usable across corpora. Neither is started.

---

## 3. Check 256 failed once and has never reproduced (issue #3)

**What it is.** Gate check 256 failed in one session and passed on every run before and since.
The cause was never found. Nothing watches for its return: if it fails again in six months, it
will look like a new failure rather than the second instance of a known one.

**Evidence.** Both logs are kept: the failing run and the immediately following passing run on
an unchanged tree. A probe written to reproduce it (`probe_256.py`, scratchpad) did not.

**Why it was left.** A fault that will not reproduce cannot be fixed, and a guess at the cause
would be a change with no evidence behind it. Recording it was judged better than either
ignoring it or fixing something at random.

**What would settle it.** A second occurrence with its log, which would give two data points
and probably the shared condition. Failing that, an instrumented version of the check that
records its inputs on every run, so the next failure arrives with its own evidence.

**Second occurrence (loop S5, 2026-10-28).** The full gate at `loop/s05` `1c4daac` (worktree) failed check 256 with the same message; the check alone on the same tree passed. Reading the check (`scripts/startup_readiness_checks.py`, lines 85 to 157): `forbidden` grows whenever any thread calls `socket.create_connection` or `subprocess.Popen` inside the window, and the message names a model probe whatever the operation was. So the likely shared condition is a thread left running by an earlier check. The instrumented version (operation, thread and caller recorded) is the S6 sweep's.

---

## 4. The filesystem must be deleted by hand, and the procedure is recorded but untested (issue #4)

**What it is.** `shimmer-filesystem` bills $4.00 a month for as long as it exists. The
provider adapter admits no filesystem endpoint, so nothing in this repository can delete it,
read its size, or confirm it still exists. The deletion obligation and the pre-deletion check
are written down in `docs/DEPLOYMENT_RESOURCES.md`. The console procedure itself is not, and
has never been performed.

**Evidence.** The adapter's allowlist, executed and refused during the v12 pass. Run v12's
`operator_post_cleanup_confirmation.json` records the filesystem as expected-to-persist and
its state as unreadable from this machine.

**Why it was left.** Widening the adapter to a delete endpoint is a larger change than the one
attach field the operator authorized, and a delete endpoint is the most dangerous thing that
allowlist could carry. A by-hand deletion with a written check was judged safer than an
automated one.

**What would settle it.** Either performing the deletion once and recording what the console
actually asks for, or an operator decision that the adapter should carry a delete endpoint
with its own confirmation. Neither is proposed here.

---

- **Closed (2026-10-30, D-S13 item 1, D-109).** The operator decided the filesystem stays as the warm start for later runs; it is never deleted, it is kept current with the latest asset archive (D-S4), and the final report states its monthly storage cost.

## 5. Rehearsal per-polarity directories survive between runs and read as complete (issue #5)

**What it is.** `tools/ordinary_final_rehearsal.py` writes each polarity into its own
directory under `.tmp/rehearsal`. Those directories are not cleared at the start of a run, so
between the moment a rehearsal begins and the moment a given polarity restarts, that
polarity's directory holds the PREVIOUS run's finished artifacts and reads as complete.
Anything inspecting mid-rehearsal can see a stale pass as a current one.

**Evidence.** Observed during the v12 rehearsal: the polarity directories carried v11 contents
until each polarity reached its own restart.

**Why it was left.** The rehearsal's own receipt (`rehearsal.json`) is written at the end and
is not affected, so no reported result was ever wrong. The fault is in what an observer sees
while the rehearsal is running, which mattered once, to me, mid-pass.

**What would settle it.** Clearing each polarity's directory at its start, or stamping each
with the run it belongs to so a stale one is recognisable. Either is small; neither was done,
because the change touches the rehearsal while the rehearsal was the thing being trusted.

---

## 6. The label reader and the comma: measured, refused, and contained (issue #6)

**What it is.** The clinical sheet's per-laboratory result counts are written with a comma
inside the label. The structural label reader does not admit a comma there, so the labels do
not parse, the sum has no addends, and CONV-L03 cannot be computed. This is why the fifth
planted entry is still missed after the preamble unit made the header reachable.

**Evidence.** Measured directly (`measure_comma.py`, scratchpad) and recorded in the UNITS-A
bullet in CLAUDE.md. Run v12's score: recall 4 of 5, the fifth entry's false-negative evidence
class `EVIDENCE_PRESENT_IN_MODEL_PAYLOAD`, so the evidence reaches the model and the failure is
the reader, not reachability.

**Why it was left.** Widening the reader to admit a comma inside a label is a decision that
applies to EVERY corpus, not just this one, and it would be taken here to reach one known
catch on one known document. That is the shape of mistake the domain-vocabulary rule and the
CLASSIFIER-B deletion both exist to prevent. The refusal is deliberate and is recorded in
CLAUDE.md so a later session does not "fix" it as an oversight.

**What would settle it.** A measurement across `benchmark/corpora/` of what a comma-admitting
label reader would gain and lose on documents that were never written with this catch in mind.
If it loses nothing on unseen corpora, the widening becomes an ordinary change rather than a
targeted one.

**Included here deliberately.** This is the one item that is also recorded in CLAUDE.md. It is
repeated because a future session looking for "what did we decide not to do" will look in this
file, and a rule-shaped bullet in an operating contract does not read as an open question.

---

## 7. Gate check 252 fails on the Dockerfile's own text (found at loop S0, 2026-10-27) (issue #7)

**What it is.** Check 252 requires the exact Dockerfile line `RUN python scripts/ship_gate.py`.
`Dockerfile:153` reads `RUN /opt/shimmer-runtime/bin/python scripts/ship_gate.py`, so the check
fails on the host whatever the interpreter. Inside the image there is no Dockerfile, so the check
passes there.

**Evidence.** The loop's S0 baseline (`docs/loop/GATE_BASELINE.md`), and the check's source
(`scripts/verify_session1.py`, `check_252_document_dates_have_an_executed_shipping_ruling`). The
earlier comparison record put this red down to the missing `fastapi`; it is not.

**Why it was left.** S0 changes no product file. The Dockerfile is changed in S10 or S11.

**What would settle it.** In the stage that changes the Dockerfile, either restore the exact line
(if the image's `python` resolves to the runtime environment) or correct the check under the
loop's evidence rule for gate checks, with its own neutralise, fail, restore, pass proof.

**Closed at loop S10 (2026-11-01, commit `49194bc`, lane s10-image, D-165).** The Dockerfile line is restored to exactly `RUN python scripts/ship_gate.py`; the image's `python` is the runtime environment's (`ENV PATH=/opt/shimmer-runtime/bin:$PATH`). Check 252 alone: FAIL before, PASS after; the check was not changed.

---

## 8. (Closed 2026-10-27, loop S1 commit C3.) Gate check 112 and a log-event name

The event in `scripts/agent_wrapper.py` that check 112 refused (its name contained the word
`prompt`) is now `call_structure_write_error`; no reader used the old name. Kept here only so
item numbers do not shift.

---

## 9. The final-integration side gate rewrites a tracked file (found at loop S0) (issue #8)

**What it is.** `scripts/final_integration_no_generation_gate.py:32` writes
`docs/fix/final_model_integration/no_generation_tests.log`, which is tracked. Running the side
gate changes the working tree (one line differed at S0, a timing figure). Gates are meant to be
non-mutating.

**Evidence.** `git status` after the S0 side-gate run; restored with `git checkout`.

**Why it was left.** It changes no product behaviour, and the loop restores the file after every
side-gate run. Changing the gate's output location is a test-infrastructure change.

**What would settle it.** The gate writing its log to a temporary or ignored folder, with the
tracked log kept as the historical record it is.

---

## 10. A docstring cites the wrong gate check for LAW-III (found at loop S1) (issue #9)

**What it is.** The docstring of `_withheld_audit_agents` in `scripts/pipeline.py` (around line
1440 at the loop's start) says LAW-III enforcement is held by check 148. Check 148 is "tolerant
recovery prefers a populated envelope"; the LAW-III checks are 87 and 127.

**Evidence.** `scripts/verify_session1.py` CHECKS list (entries 87, 127 and 148).

**Why it was left.** Changing a docstring changes the function's pinned code hash, so it goes
through the pinned-baseline path; the loop's S1 stage was told not to change it.

**What would settle it.** The corrected docstring with a pinned-baseline amendment, in the loop's
open-item sweep (S6).

---

## 11. Exit 9 (an unratified INST_FINDER switch) shows as "failed" in the server (found at loop S1) (issue #10)

**What it is.** The pipeline refuses a run with `SHIMMER_INST_FINDER=off` and no ratified
amendment with exit code 9. The server's exit-status map in `scripts/server.py` has no entry for
9 (nor for 8), so the console shows such a refusal as a plain failure.

**Evidence.** The Part 7 lane's trace of `scripts/server.py` (`_EXIT_STATUS_MAP`).

**Why it was left.** `scripts/server.py` was outside the S1 lane's files; the console and its
status labels are loop stage S7's work.

**What would settle it.** A governance status for exit 9 (and a label for 8) in the server and
the console, with its gate check, in S7.

- **Closed at loop S7 (2026-11-01, lane `s07-exitcodes`).** `scripts/server.py` maps exit 8 to `refused_multi_round` and exit 9 to `refused_inst_finder_unratified`, both in `GOVERNANCE_STATUSES`, so both reach the `governance_stop` outcome. The console carries a developer and a plain sentence for each, with a Turkish row in `scripts/ui/localization_catalog.js`; `scripts/ui/localization_checks.js` now renders every governance code and requires both rows. Gate check 108 proves the two mappings, reads by AST that `pipeline.py` `main()` returns 9 on the `_inst_finder_startup_guard` refusal and 8 on its two multi-round refusals (and `multi_round_phase.execute` 8 on its own), requires an entry for every constant exit code those return, and removes exit 9's entry and 8's governance membership to show it fails before restoring. The entry above is kept as written.

---

## 12. The execution seal does not check the INST_FINDER ratification, and FINAL_STATUS does not state the setting (found at loop S1)

**What it is.** `tools/prepare_ordinary_final_run.py` writes `SHIMMER_INST_FINDER` into the
manifest's environment but does not check, at seal time, that an `off` value is ratified; such a
bundle would refuse only on the rented instance. `tools/analyze_ordinary_final_run.py`, which
writes `FINAL_STATUS.json`, does not yet read `audit/agent_switches.json`.

**Evidence.** The Part 7 lane's report.

**Why it was left.** Both are run-controller and run-report work, which is loop stage S2c (items
3 and 4: the report template and the manifest parameters).

**What would settle it.** A seal-time refusal for an unratified `off`, and the setting in the
report template, both in S2c.

---

## 13. Two narrow gaps in the staged-archive guard (found at loop S1) (issue #11)

**What it is.** `scripts/guard_secrets.py --staged` reads staged tar and zip archives and refuses
one with a seal manifest or saved model reply inside. Two cases are not covered: bytes after a
valid bz2 or xz stream are skipped by Python's decompressors, so the tar check never sees them;
and a compression format outside the guard's list (`.lz`, `.lzma`, `.Z`) is neither read nor
refused.

**Evidence.** The S1 round-3 fix lane's report (commit `3b864f0`); `docs/THREAT_MODEL.md` names
the second gap.

**Why it was left.** The realistic case, the controller's `.tar.gz` evidence archive, is fully
covered, and S1 had used its three checker rounds (D-016).

**What would settle it.** Refusing any archive with trailing data after its last compressed
stream, and refusing unrecognised compressed suffixes, each with a gate-check case, in the S6
open-item sweep.

**Closed (2026-11-02, loop S11, D-183).** The bz2 and xz tars are decompressed by the guard's
own forward reader: what follows a stream must be another whole stream of the same format, or
the archive is refused as unreadable (gzip already refused non-zero trailing bytes). The
unreadable suffixes now include `.lz`, `.tlz`, `.lzma`, `.Z`, `.taz` and the other common
formats the guard has no reader for. Check 275 has a case for each, each with a neutralisation
(Python's own BZ2File and LZMAFile put back; the suffix list as it was) that passes the archive
unseen, then fails restored. A suffix in no list is still not recognised as an archive.

## 15. Converted SummEdits data is tracked in the repository (found at loop S4)

- **What it is.** `tuning/auditor_external_relation_v1/` tracks files built from the SummEdits and SummExecEdit releases (for example `examples.jsonl`, `document_registry.jsonl`), from a task before the loop. The loop's rule for third-party data (S4b) says never commit third-party data, raw or converted.
- **Evidence.** `git ls-files tuning/auditor_external_relation_v1`; `docs/fix/AUDITOR_EXTERNAL_RELATION_DATA_V1.md`; `docs/fix/AUDITOR_EXTERNAL_DATA_ATTRIBUTION.md` (CC BY 4.0 attribution).
- **Why it was left.** The files predate the rule, carry their attribution and licence, and are a frozen record of a quarantined experiment (TCR-010). Removing them from the tree does not remove them from history, and deleting a frozen record is not the loop's call (H12). SummEdits is rejected for sealed use instead (D-019).
- **What would settle it.** The operator's decision: keep as an attributed record, or remove from the tree and include the paths in the S13 history-rewrite rules.

## 15 (closed at loop S4, 2026-10-27 12:18 +0300). Converted third-party data tracked in the repository

- **Closed by the operator's decision D-S7 (Annex D of the loop specification).** The SummEdits-derived files under `tuning/auditor_external_relation_v1/` stay as an attributed record; `PROVENANCE.md` in that folder names the source, the licence (CC BY 4.0, research purposes only) and that the files predate the loop; S13 does not remove them. SummEdits stays rejected as a benchmark (D-019).
- **Correction.** The entry above cites TCR-010 for "quarantined"; TCR-010 says the folder is superseded by v2. The quarantine is stated in `docs/fix/AUDITOR_EXTERNAL_RELATION_DATA_V1.md`.
- **Also covered (S4 checker H18).** `tuning/auditor_external_relation_v2/` likewise tracks converted third-party data (PAWS, WikiAtomicEdits, PEER) from before the loop, with its own licence record. Decided by the profile, by analogy with D-S7 (P13): it stays as an attributed record and is not removed by S13; no benchmark uses it.
## 14. No per-test settings are read from a test bundle (found at loop S3) (issue #27)

- **What it is.** The test-preparation plan lists per-test settings among a bundle's parts, and `docs/INPUT_FORMAT.md` section 8 says none is read: the date cutoff, the withheld audit agents, the 2% rename tolerance and the review mode are repository-wide.
- **Evidence.** `scripts/role_resolution.py` reads the manifest and `config/review_scope.json`; no bundle-level settings file is opened by the pipeline or by `tools/score_corpus.py`.
- **Why it was left.** A new reader is a product change outside S3; the manifest already removes the one per-test dependency (the date cutoff) when it names every file. Decision D-018.
- **What would settle it.** A test that genuinely needs a different value for one of these settings; then a reader, a gate check and a format version bump.

## 16. Ten parser and scorer defects found while settling the input format (found at loop S3) (issue #28)

- **Progress (D-215, D-220, D-224, D-229).** Defect 1 (a date label's word order, read from its own line) and defect 3 (a UTF-8 byte-order mark, in text and JSON conventions files and at intake; a UTF-16 file and a doubled mark are not covered, and `external_rules.py` refuses one loudly) are fixed and held by check 323. Defect 2 was fixed and reverted before merging: it dropped the second bound of every hyphen range (`135-145`, so bands and their findings vanished), made false `missing_field` findings on date and identifier columns and lost real negatives such as `EUR-40`. Its next attempt must keep ranges, count a date or identifier cell as filled, and be measured by a replay of the D-196 material first. The other seven stay open.
- **What it is.** Settling the code-blind checker's guesses against the code (S3a item 4) found ten behaviours that are wrong, not merely undocumented. `docs/INPUT_FORMAT.md` tells preparers how to avoid each one; none is fixed.
  1. A `date_window` finding's field label joins a Python `set`, so its word order changes between processes (`scripts/paired_review.py`, `date_pair_for_rule`); the scorer compares labels as exact text.
  2. Dates and identifiers with digits are read as figures with no measure (`2026-03-01` gives 2026, `SR-101` gives -101) and then enter products and ratios (`_QUANTITY`, `compute_checks`, `_band_comparisons`); probes produced a false `below_band` and a false `product_mismatch` on correct units. This matters for the S4 adapters: filings and contracts are full of dates.
  3. A UTF-8 byte-order mark drops content: files are decoded as `utf-8`, not `utf-8-sig` (`scripts/text_extract.py`, `scripts/convention_parser.py`); a conventions file starting with one yields zero rules, silently.
  4. A table header measure with a currency symbol or a non-ASCII letter passes `paired_review._header_unit` and fails `reference_tables.resolve_unit`, so that table's bands are ignored.
  5. The negotiation scorer turns a missing field label into the word `none`, so every ratio band breach is a false positive no key can list (`tools/score_corpus.py`, `score_rounds`).
  6. A label repeated in one unit is read two ways: scope pins take the first value, figures the last.
  7. Rules dropped as shorter than 16 characters still consume registry ids.
  8. `pipeline._reattribute_computed_plan` splits rule text raw instead of using `pairing_map._norm_label` (a second tokeniser, against the one-tokeniser rule).
  9. `paired_review.prior_index` attributes a paragraph repeated under two headings to the first.
  10. `[note:]` and `[2026: x]` are absorbed as subject tags instead of refused.
- **Evidence.** Probes on invented strings, to be recorded with file and function in the S3 closure table (`docs/loop/stages/S03_REPORT.md`, when written). Where each sits, at `loop/s03` commit `0b25902`: 1, `scripts/paired_review.py` `date_pair_for_rule` (line 336); 2, the same file's `_QUANTITY` (line 93), `_band_comparisons` (line 600) and `compute_checks` (line 649); 3, `scripts/text_extract.py` lines 105 and 126 and `scripts/convention_parser.py` line 340 (`encoding="utf-8"`, not `utf-8-sig`); 4, `paired_review._header_unit` (line 496) against `scripts/reference_tables.py` `resolve_unit` (line 162); 5, `tools/score_corpus.py` `score_rounds`; 6, `scripts/pairing_map.py` (scope pins) against `paired_review.extract_fields` (figures); 7, `scripts/convention_parser.py` `_parse_text_lines` (line 344); 8, `scripts/pipeline.py` `_reattribute_computed_plan`; 9, `paired_review.prior_index` (line 1716, the first unit whose text holds the paragraph); 10, `convention_parser._heading_bracket_tags`.
- **Why it was left.** S3 changed three of these files for one purpose only: commit `1b7cc06` (D-042 decision 10) added a typed `reason_kind` to every refusal of a change record in `scripts/paired_review.py`, `scripts/reference_tables.py` and `scripts/pipeline.py`, and touched none of the ten behaviours. Fixing any of them changes product behaviour that needs its own proof and gate check, outside S3's scope (P16); the S6 open-item sweep owns them. Items 1, 2 and 3 can make a correct detection fail or a correct unit flag, so they lead that sweep, and item 2 is weighed by the S4 adapters (units built so no date shares a unit with a compared figure where avoidable) and by S5.
- **What would settle it.** A fix with a gate check per item, and a new input-format draft where a workaround becomes unnecessary.

## 17. The scorer reads keys only from benchmark/corpora/ (found at loop S3) (issue #29)

- **What it is.** `tools/score_corpus.py` hardcodes `benchmark/corpora/<bundle>/answer_key.json` and finds twins there. The development suite (S3c) lives in `benchmark/dev_suite/generated/` and sealed tests live in role folders, so neither can be scored with it as it stands. It also reads none of the key parts D-042 added to `docs/INPUT_FORMAT.md` section 9: `expected_refusals` (it counts a matched rename's record as a false positive and cannot tell a refusal kind), the multi-round key (entries scoped by round and document), and the four relations Python never writes (`unit_mismatch`, `rate_mismatch`, `copy_mismatch`, `carry_mismatch`), which it can only ever count as missed.
- **Evidence.** `tools/score_corpus.py` line 75 (`CORPORA = ROOT / "benchmark" / "corpora"`); `--corpus` takes a name, not a path.
- **Why it was left.** S3 does not score; the first scoring of generated bundles is S5, and the sealed scorer is role C's own. Recorded in `docs/INPUT_FORMAT.md` section 1.
- **What would settle it.** A `--corpora-root` option (with a gate check) before S5 scores the development suite, and readers for the section 9 parts above (role C's scorer, or the repository's) before S5 measures the rename probes.

- **Closed at loop S5 (2026-10-30, D-098).** Both halves landed: `--key`, `--twin-key` and `--twin-run` (R21, check 285), and the three section 9 key parts (`c48d977`, `ca1a253`, check 293). Keys without those parts score byte for byte as before (62 of 116 saved pairs identical; the rest differ only by added lines on keys that carry a part). Limitation: the `expected_refusals` reader is proven on check 293's fixtures only; no saved run carried prior records it could read. The entry above is kept as written.

## 22 (closed, D-224 and D-229). The pairing map reports a firm low side as conditional (found at loop S3) (issue #30)

- **Closed.** `reference_tables.band_conditions_for_unit` now writes one record per comparison, through the finding path's own two readers (`_compared_labels`: `paired_review._band_comparisons` and, for a figure in another measure, `relation_checks.band_unit_checks`), on the document's own `known_units` as the finding path has them (both callers: `_paired_convention_review` and `benchmark/baselines/python_only.py`), each naming its `compared_fields`. The two sides agree below the band; `low_side_verdict` says nothing about a comparison above or inside it. Neither caller's passing of `known_units` has a proof of its own: one is held by a pin, the other by reading. A column figure is open item 88. Check 323. The entry below is kept as written.

- **Number.** Recorded as item 20 in D-025 on `loop/s03`; renumbered 22 when the S2 merge brought another item 20 (D-041).

- **What it is.** `reference_tables.band_conditions_for_unit` leaves the compared field out of the fields it treats as used, so a unit's `band_conditions` record in `audit/pairing_map.json` says the low side goes to the model (conditional) for a comparison the finding itself treats as firm. Findings, amendments and scores are unaffected; only the audit record misreports.
- **Evidence.** `scripts/reference_tables.py`, `band_conditions_for_unit` (lines 835 to 862 at `loop/s03` commit `0b25902`), passes only the band's `key_labels` as used to `low_side_condition` (lines 849 and 850; the test itself is lines 675 to 701), while the finding path, `scripts/paired_review.py` `compute_checks`, passes the key labels and the compared field (line 854: `used = set(band.get("key_labels") or ()) | set(labels)`). Reproducible with the committed probe `py -3.12 scripts/generator_checks.py --probe-open-item-22` (`generator_checks.probe_open_item_22`), on the shape of the input format's own unit-price example in neutral words (a gauge rate of 5 `zed/box` against the band 8 to 15 for its part group): it prints `([('model', ['gauge rate'])], [None])`, the map's record conditional on `gauge rate` and the finding with no `conditional_on`.
- **Why it was left.** S3 changed `scripts/reference_tables.py` only to type the refusals of `prior_values_for_scalars` with a `reason_kind` (commit `1b7cc06`, D-042 decision 10), not `band_conditions_for_unit`; correcting the record changes what `audit/pairing_map.json` says on every run with a reference band and needs its own gate check, outside S3's scope (P16). The misreport affects an audit record, not a result.
- **What would settle it.** Count the compared field as used, with a gate check on the format's example; S6 sweep.

## 12 (closed at loop S2). The execution seal and FINAL_STATUS now handle the INST_FINDER setting

- **Closed.** Both halves landed in S2c (plan revision R11): `tools/prepare_ordinary_final_run.py` refuses to seal an unratified `SHIMMER_INST_FINDER=off`, using the pipeline's own ratification test, and the run report written by `tools/analyze_ordinary_final_run.py` states the setting. Proofs in `tools/ordinary_final_controller_checks.py` (`test_unratified_inst_finder_off_refuses_to_seal`, `test_report_states_every_11_12_field`). The entry above is kept as written.

## 18. Em and en dashes remain in 32 files under scripts/, tools/ and config/ (found at loop S2) (issue #12)

- **What it is.** The repository's hard rule is no em dashes anywhere. S2 removed them from every file it changed that reaches a reader (`amendment_render.py`, `summary_generators.py`, `audit_synthesizer.py`, two catalog keys). 32 files under `scripts/`, `tools/` and `config/` still hold em or en dashes (for example `scripts/preflight.py`, `scripts/snapshot_manager.py`, `scripts/agent_wrapper.py`, `scripts/sensitivity_layer/rules.py`), and `config/constitution.json` holds 16.
- **Evidence.** `git grep -c` for U+2014 and U+2013 over `scripts tools config` at `loop/s02`.
- **Why it was left.** None of these files is changed by S2 (P16). `config/constitution.json` is append-only and its existing entries are never edited (H9), so its dashes stay. One catalog key in `scripts/ui/localization_catalog.js` keeps a dash because it must match an agent description in `config/agent_registry.json` word for word.
- **What would settle it.** An S6 sweep over the other files (each reader-facing string checked against its catalog row), and a registry edit with its catalog key together.

## 19. Three reader-check items left after S2's last round (found at loop S2) (issue #13)

- **What it is.** (1) The run summary's absence-quote prediction section is developer telemetry in reader-facing text ("**PASS**", "the forecast of fourteen claims", untranslated in Turkish runs). (2) The deliverable `reviewed_document.md` is a per-agent technical record, not the reviewed document; only its heading was retitled. (3) The document summary prints Python's stored figures ("61.0") rather than the figures as the source writes them.
- **Evidence.** `docs/loop/private` reader checks rounds 1 and 2 (RC17, RD10, RD18); `scripts/absence_prediction.py`; check 253 asserts "**PASS**" and "14 judged and 7 computed"; `run_context.DELIVERABLE_FILENAMES`.
- **Why it was left.** Three reader-check rounds are the limit (IV.4); (1) needs check 253 changed with its owner file; (2) changes a deliverable name used by routes, docs and readers; (3) the summary writer has no unit text at hand.
- **What would settle it.** (1) rewording with check 253 updated in the same commit; (2) a rename with the route table, docs and console updated (S7 console work is the natural place); (3) passing the unit text to the summary writer.

## Corrections to items 12, 18 and 19 (loop S2 checker round 1)

- **Item 12 (closed).** "Both halves landed" overstates the report half: the run report states the setting sealed in the manifest (`tools/analyze_ordinary_final_run.py`), not the setting the run observed in `audit/agent_switches.json`. The seal refuses an unratified `off`, so the sealed value is the run's value; reading the run's own record as a cross-check is left for S6.
- **Item 12, the report half (closed 2026-11-02, loop S11, D-184; issue #133).** The analyser now reads every `audit/agent_switches.json` in the collected evidence and states it beside the sealed setting; a recorded setting that differs from the seal, or a record that cannot be read, is named `DIFFERS FROM THE SEAL` in the report and kept in `FINAL_STATUS.json` under `inst_finder`. A B1 entry, which runs no pipeline, says so. Proof: `test_the_report_states_the_runs_own_inst_finder_setting_and_any_difference` in `tools/ordinary_final_controller_checks.py`, neutralised by reporting the sealed value as the run's.
- **Item 18.** "None of these files is changed by S2" is wrong for one file: `scripts/ui/localization_catalog.js` was changed by S2 and still holds the one dash whose key must match the agent registry word for word (stated in the same item).
- **Item 19 (1).** The absence-prediction section is translated in Turkish runs (`scripts/absence_prediction.py` localizes each sentence); only the raw status token is untranslated.

## Corrections after S2 checker round 2 (2026-10-27)

- **Item 18.** `scripts/docx_builder.py` was changed in S2 too; its two em dashes (a docstring and a comment) were removed in S2 checker round 2, so it no longer holds one.
- **Item 19 (1) and (3) closed.** The absence-quote section of the run summary now reads as plain sentences in both languages, with check 253's two phrases kept; the document summary prints figures as the unit writes them, through the one formatter `finding_record.figure_text`. Part (2), renaming `reviewed_document.md`, stays open for S7.
- **2026-11-01, sweep 3 over S7 (D-158).** Part (2) will be settled by the parallel track's PATCH_2 (lane/readable: `reviewed_document.md` becomes the document itself, the per-agent record moves to `agent_record.md`) when it merges as a lane after v1 (D-137); it is not merged yet, so part (2) stays open; issue #13 moved to S6.

## Item 19 (2) closed (2026-11-04, the parallel track's PATCH_2 v2 with its privacy side rebuilt, D-214, applied under D-S26 item 3)

- **What changed.** `reviewed_document.md` is now the document under review for a person to read: the document's own text, whole and in order, with each amendment, each of Python's other findings, each model finding (marked on the line that states it), each answer Python refused and each rule left unchecked quoted under the unit it concerns, after a header with what was asked, the counts of each kind and what was not checked (`scripts/reviewed_document.py`, READABLE-A). It decides nothing: findings, amendments, counts and marks are unchanged. The per-agent record moved to `agent_record.md` (`run_context.DELIVERABLE_FILENAMES["per_agent_deliverable"]`), where the editorial board's observations are appended; when the sensitivity layer is active, which it is not as shipped, the reviewed document is rendered again from scrubbed inputs and the redaction scrubs both files on disk (`sensitivity_layer.scrub.TEXT_ARTIFACT_KEYS`).
- **Evidence.** Gate check 320 (`scripts/reviewed_document_checks.py`, neutralise, fail, restore, pass proofs on the mocked runs of check 278 and on fixtures of its own); check 278 reads the per-agent items from `agent_record.md`; checks 46 and 47 cover the new key.
- **Left.** Runs written before this commit have the per-agent record under the old name and no agent record; nothing renames them.

## 20. Frozen tuning launchers do not pass the loop budget guard (found at loop S2) (issue #25)

- **What it is.** Sixteen frozen tuning and evaluation launchers in `tools/` (`auditor_blocker_closure_cloud`, `auditor_canonical_cloud`, the three `auditor_classifier_lora*_cloud`, `auditor_feature_cloud`, `auditor_final_cloud`, `auditor_final_retry_cloud`, `auditor_linear_cloud`, `auditor_optuna_hpo_cloud`, `auditor_v2_cloud`, `checkpoint120_cloud`, `checkpoint120_v21_cloud`, `producer_v3_cloud`, `run_first_real_tuning`, `second_tuning_pilot`) can send a launch request through the provider adapter without the loop budget guard or the general path's refusals, and their instance names do not start with `shimmer-loop-`, so the reaper would not end one.
- **Evidence.** S2 checker round 2 (adversarial item 15) and the controller fix lane's read-only inventory: every launch request goes through `LambdaExperiment.request` (`tools/lambda_experiment_provider.py`); the only common barrier is each launcher's refusal when its `docs/fix/<run>/LAUNCH_INTENT.json` exists (all exist and are tracked); most also require HEAD to equal an old commit (for example `tools/auditor_final_cloud.py` around lines 40 to 42); `auditor_blocker_closure_cloud`, `auditor_final_retry_cloud` and `run_first_real_tuning` have no HEAD check (the last checks only its marker and two hashes; its frozen source commit is only written into its manifest).
- **Why it was left.** They are frozen tools, bound to past runs; S2c item 16 keeps frozen tools as they are, and changing what a frozen record would do is not the loop's to decide (P9 reason a: needs an operator decision). The loop never runs them.
- **What would settle it.** An operator decision either to retire them (an archive folder outside `tools/`, keeping the records), or to route every remaining launcher through the loop guard.
- **Closed (loop S6, 2026-10-31, D-S13 item 2).** Retired, none routed: a read-only trace found nothing live that calls any of the sixteen (no gate check, no `scripts/` module, no loop tool, the container or a document outside the run records). Commit b61e9bd moves them with `git mv`, bytes unchanged, to `archive/frozen_launchers/` with the nineteen frozen companions that import a launcher or read its source, so nothing left in the tree points at a moved file; the folder's `README.md` says what they are and why they were retired, its `.gitattributes` keeps their attributes, and every record under `docs/fix/` is unchanged. From there a launcher cannot import the provider adapter. Frozen post-run checks that re-hash a moved file at its old `tools/` path (for example `tuning/second_tuning_eval_runtime_v2_1/legacy_checks.py` test_01, which reads `tools/checkpoint120_cloud.py`) would now not find it; nothing live runs them, and the recorded hash still holds at the new path.

## 21. An in-range value under a range the rule states costs a model call (found at loop S2) (issue #26)

- **What it is.** For a range stated in the rule itself, a value inside the range yields no agreeing check (`scripts/paired_review.py`, around lines 791 to 792, `continue`), so the planner marks the pair uncomputable and spends a judging call on a value Python already found in range. A range read from a reference table does give an agreeing check (the comment around lines 620 to 627 covers only that case).
- **Evidence.** S2 reader tie-break on the mocked run from `45aaaea`: a unit reading 12 units under a rule stating 10 to 60 units was sent to the model, and the deliverables said Python could compute nothing (that sentence was reworded in S2, D-037). Check 278's proofs expect two judging calls on the clean mocked sheet, where every value is in range.
- **Why it was left.** Fixing it changes what a review does (fewer model calls, a new agreeing check) and the proofs built around it; it does not make any output dishonest after the rewording. P16 sends such defects to the S6 sweep.
- **What would settle it.** An in-range value under a rule-stated range gives an agreeing check, so the pair counts as settled and costs no call; a check that fails when a pair whose figure was read is reported as uncomputable; the proofs updated; measured on a development run in S6 (cost per verified finding).

## 23. Nothing hands a sealed run's folder to the scorer (found at loop S3, OUTPUT_FORMAT section 13 point 1) (issue #31)

- **What it is.** A sealed cloud run keeps its session folder outside the repository and prints counts only; nothing in the code delivers `downloaded/evidence/run/` to a scorer, and the repository's own scorer looks for a twin's run only under `output/runs/`, where no cloud run folder lands. So a sealed test can be run but not scored without a hand step nobody has written down.
- **Evidence.** `tools/ordinary_final_bound_cloud.py`, `run_folder` (line 69) and `refuse_sealed_bundle_in_repository` (line 61); `tools/ordinary_final_cloud.py`, `execute`; `tools/score_corpus.py`, `twin_findings` (line 230, `glob` over `ROOT / "output" / "runs"`). Stated as open point 1 in `docs/OUTPUT_FORMAT.md` section 13.
- **Why it was left.** How a sealed result reaches role C's scorer is a role-separation decision (who may see the run folder, where it is copied, when), not a format question; S3 writes the formats and changes no controller or scorer (P16).
- **What would settle it.** A decision on the hand-over (who copies what, to where), then a scorer option that reads a run folder by path, with a gate check that scores a fixture run folder outside `output/runs/`; before the first sealed run is scored (S5).

- **Re-dated (2026-10-30, D-092 item 28).** Its settle-by ("before the first sealed run is scored (S5)") passed with no sealed run; it is settled in S6a, before S8b.

## 24. A judged absence can be counted twice, and a refused answer can locate a flaw (found at loop S3, OUTPUT_FORMAT section 13 point 2) (issue #32)

- **What it is.** For a judged absence the model's raw reply stays on the bus beside Python's stamped copy, including answers Python refused. The repository's scorer counts every bus finding, so one absence counts in both copies, and a refused answer can locate a planted flaw.
- **Evidence.** `scripts/pipeline.py`, `_paired_convention_review` (line 2702, `advisory = plan.get("kind") != "absence_judged"`); `tools/score_corpus.py`, `_load_bus_findings` (line 97). `docs/OUTPUT_FORMAT.md` sections 5.5 and 13 point 2; `docs/INPUT_FORMAT.md` section 9 ("Which findings count") tells a scorer that must not be moved by model text to read only the stamped copy.
- **Why it was left.** Which copy a scorer reads is a scoring decision for role C's scorer and the S5 measurement, not something the format can settle; changing the repository's scorer is outside S3 (P16).
- **What would settle it.** A decision that a scorer reads only Python's stamped copy (and counts refused answers apart), then the repository's scorer changed to match, with a gate check on a fixture bus holding both copies and a refused answer.

- **Split at loop S5 (2026-10-30, D-092).** The adapters' half is settled: one record reader for every benchmark adapter (R22) reads Python's stamped copy and counts refused answers apart. The repository scorer's half stays open as written above.
- **Closed (2026-11-02, loop S11, D-184).** The repository scorer's half: `tools/score_corpus.py` reads a judged absence from Python's stamped copy only, by the adapters' rule (a post without `stamped_by` whose `call_id` a judging-call record names with plan kind `absence_judged`, from `audit/pairing_map.json` or a bus line's `judging_calls`), in `_load_bus_findings` and in the reader for the relations Python never writes; the raw replies' records and the refused answers are printed apart on a `judged absences` line. Check 293 runs a fixture bus holding both copies and a refused answer, neutralised by reading the raw reply and by dropping the line. `docs/OUTPUT_FORMAT.md` section 13 point 2 still describes the point as open; that file is held for the format's next version.

## 25 (closed, D-215). An amendment's severity is always "required" (found at loop S3, OUTPUT_FORMAT section 13 point 3) (issue #33)

- **Closed.** The field means the rule's severity, since a reader sees it in the findings file, the docx and the server, and "required" on a `[recommended]` rule is false. `amendment_from_finding` takes it from the rule; a rule that declares none keeps `required`. No scorer reads it. Check 323. The entry below is kept as written.

- **What it is.** The amendment built from a finding carries the fixed string `required` in `severity`, even under a `[recommended]` rule; the rule's own severity is read only to decide whether an amendment is made at all.
- **Evidence.** `scripts/paired_review.py`, `amendment_from_finding` (line 2205; the literal `"severity": "required"` at line 2397), against `ensure_amendments_for_findings`, which reads `severity_of_rule` and `_severity_makes_amendment` (lines 2878 to 2896) and records the rule's severity only on a refusal. `docs/OUTPUT_FORMAT.md` section 13 point 3.
- **Why it was left.** Whether the field should carry the rule's severity, or is meant as "this amendment is required to resolve the finding", is not decided anywhere; no scorer reads it today. Changing it changes every amendment record and is outside S3 (P16).
- **What would settle it.** A decision on the field's meaning; if it is the rule's severity, `amendment_from_finding` takes it from the rule, with a gate check on a `[recommended]` rule, in the S6 sweep.

## 26. Family 4's twin is not a multi-round twin (found at loop S3 checker round 2) (issue #34)

- **What it is.** Each family 4 test now carries its multi-round key (`multi_round`, entries scoped by `round_id` and `document_id`, `docs/INPUT_FORMAT.md` section 9), earlier rounds included. Its twin repairs only the last round: its earlier versions are the test's, so the ordinary two-version twin's change records line up. The earlier rounds' breaches therefore stay in the twin, its own `multi_round` key lists them, and neither key names a multi-round `twin_of`.
- **Evidence.** `benchmark/generators/bundle.py`, `multi_round_key` and `_check_multi_round_key`; `benchmark/generators/family_terms.py`, `build` (the twin's values, the prior shared). The gate check `scripts/generator_checks.py` (`test_multi_round_keys_in_the_round_form`).
- **Why it was left.** A twin clean in every round needs earlier versions of its own, which changes the ordinary twin's prior and its change records; no scorer reads a multi-round key yet (item 17), so nothing measures the difference today.
- **What would settle it.** A family 4 multi-round twin with its own repaired earlier versions (a seventh bundle, or the twin's prior repaired with its plan recomputed), named in `multi_round.twin_of`, before any multi-round case is scored.

- **Update (2026-10-30, D-098).** The repository scorer now reads a multi-round key (check 293), but it runs no twin check on a multi-round run and reads no `twin_of` inside `multi_round`, so this item still decides whether a family 4 twin's multi-round result can be read as a clean twin's. L7 runs the family 4 tests and twins multi-round (D-097); their twins are reported as this item says, not as clean twins.

## 27. The general cloud path's score command cannot find its key (found at loop S5) (issue #35)

- **What it is.** `tools/prepare_cloud_run.py` (around line 437) writes `score.sh` with a relative `--corpus project/benchmark/corpora/clinical_reference`; `tools/score_corpus.py` joins that under its own corpora folder, so the command looks for `.../corpora/project/benchmark/corpora/...` and finds no key.
- **Evidence.** The S5 cases lane (lane/s05-cases) found it while keeping `--corpus` unchanged; the join is `CORPORA / corpus` in `tools/score_corpus.py`.
- **Why it was left.** It predates the loop, sits on the general cloud path the loop does not use for its runs, and `--corpus` was to stay unchanged (R21). P9 reason (c): outside S5's items.
- **What would settle it.** Write `--key` (R21) into `score.sh` with the bundle's own key path, with a check that the generated command scores a fixture; S6 sweep.

## 28. B2 does not run the comparison with an earlier version (found at loop S5) (issue #36)

- **What it is.** `benchmark/baselines/python_only.py` reads a manifest's `prior` but does not run the earlier-version comparison, so B2 cannot measure the rename probes or any change record (S5 plan R4, R11).
- **Evidence.** `python_only.py` docstring (around line 28) and its status record `not_reproduced.prior_comparison: true`.
- **Why it was left.** The comparison is the pipeline's, not a baseline arm's; adding it to B2 is outside S5's items (P16, P9 reason c).
- **What would settle it.** A decision that B2 must cover change records; then B2 calls the pipeline's own prior-comparison functions with a check.

## 29. Five gaps left by D-068 (found at loop S5) (issue #37)

- **What it is.** (1) `paired_review.judging_call_counts` still counts uncomputable calls among calls that could carry a note on a Python finding; they cannot. (2) The judged-absence stamping keeps a rule id the model wrote, while the D-068 path replaces it with the plan's. (3) D-068 keeps only items with the Finding record's shape; an item carrying only an UNCERTAIN marker or no declared relation is dropped and counted (`not_finding_shaped`). (4) A D-068 call's reply-record outcome stays `advisory_not_record` and `mark_not_promoted` does not mark it. (5) The reading that `item_calls_failed` (D-066) replaces only silence is for the final preregistration checker to attack; item 12.11 decides whether it is applied.
- **Evidence.** lane/s05-defect report (commits d18cf93, 0e77433, 7e9f16f); `scripts/paired_review.py`; `benchmark/adapters/common/mapping.py`.
- **Why it was left.** Each is outside D-068's declared scope or needs the verification run's counts first (P16, P9 reason e until measured).
- **What would settle it.** (1) count them apart in the summaries and the tr catalog, with check 278 updated; (2) apply the plan's rule to judged absences, with a pinned amendment; (3) the verification run's `not_finding_shaped` count, then a decision; (4) carry the call id on the stamped result; (5) the final preregistration attack.
- **Parts 1, 2 and 4 closed (2026-11-06, D-268).** Uncomputable calls are counted apart, a judged absence carries the plan's rule (`paired_review.plan_rule`), and a kept D-068 answer's call ends as `not_promoted`, in both languages where it is stated. Parts 3 and 5 stay as the plan places them. Check 290.

## 30. The reading agent's claim slot needs claim ids that real documents never carry (found at loop S5, item 7 diagnostics) (issue #38)

- **What it is.** The compact extraction contract accepts a claim only by an id written in the span text (`scripts/compact_contracts.py` around line 64). No development document under review carries such ids, so every PROCESSOR reply that writes a claim is refused as "Ungrounded claim id" and the accepted extractions are empty spans. Downstream, the classifier pairs an empty extraction with its source, so the clinical sheet's pairs are all labelled OMISSION.
- **Evidence.** Saved replies of L1, L4a and L5v (development, exposed): refusals for an ungrounded claim id in 5 calls on the device log, 3 on its clean twin, 2 and 1 on two L4a documents; not one source span carries a claim id; classifier labels OMISSION on every pair whose extraction was empty. Recorded in the S5 report, item 7.
- **Why it was left.** Placing claim ids in spans by Python (as EXTRACTION-B does for reference ids) changes the input the frozen Producer checkpoint was evaluated on; it needs its own evidence run and is a product change for S6a, not a dry-run fix (P16, P11).
- **What would settle it.** A general rule for where claim ids come from (placed by Python, or not required), measured on development tests that are not benchmarks before any benchmark use.

## 31. An amendment with no reference id raises validator errors, and amendments carry no agent (found at loop S5, item 7 diagnostics) (issue #39)

- **What it is.** Amendments built from computed findings in L1 and L5v carry an empty `ref_ids` list in some cases, which leaves `_validator_errors` on them (the comment then lacks a CONV and REF id), and every amendment's `agent` field is null.
- **Evidence.** L5v device log 4 validator errors, L5v clinical sheet 2, L1 2 (saved `review_data.json`).
- **Why it was left.** Found by a read-only diagnostic during S5's cloud runs; the fix belongs to the amendment path (S6a), after the dry runs (P16).
- **What would settle it.** Trace why a computed finding reaches amendments with no REF id (the unit's passage placement, `paired_review.unit_passage_refs`), fix generally, and hold it with a check.
- **Closed (2026-11-06, D-265).** A document under review is indexed twice, as `context` and as `operational`, under one document id, so its heading opened two passages and `unit_passage_refs` read that as ambiguous. 193 of 279 amendments in L5v, L7, L8, L12 and L12b had no REF id, each this case with exactly one operational passage. Only the copy under review counts now (`paired_review.review_copy`); a passage two units claim places neither (`one_claim`). Left, and stated: a unit past the passage cap or under a repeated heading stays unplaced, with its validator errors; L1 was not read. `agent` stays empty on purpose: only computed findings become amendments, and Python wrote those. Check 278.

## 32. The scorer's twin comparison cannot read a Python-only run (found at loop S5) (issue #40)

- **What it is.** `tools/score_corpus.py --twin-run` reads the twin run's bus (`logs/agent_bus.jsonl`). B2 (`benchmark/baselines/python_only.py`) writes no bus, so a B2 twin cannot be passed; S5 scored each B2 twin as its own run (false positives counted) instead.
- **Evidence.** S5 B2 runs on the development suite (`external/s05/B2_suite/`, ignored): "no bus at ...".
- **Why it was left.** A scorer change is attacked by a checker before use (III.2); the workaround gives the same false-positive count (P16).
- **What would settle it.** Read the twin's findings from `review_data.json` when the run has no bus, with a check.

## 33. Gate check 256 fails now and then inside a long gate run (found at loop S5, INC-021) (issue #3)

- **What it is.** Check 256 ("startup readiness is explicit and non-mutating") patches `socket.create_connection` and `subprocess.Popen` for the whole process and counts any call during its window as forbidden. In two of five chunked runs on 29 October it failed with "sensitive health imported a model probe while inactive"; alone, and in the shorter range 200 to 256, it passed every time.
- **Evidence.** Gate logs of `8c2392d` and `ee2f1ed` (private); INC-021.
- **Why it was left.** A test-infrastructure flake, not product behaviour; finding the thread needs an instrumented gate run, which belongs to the S6a sweep (P16).
- **What would settle it.** Record the calling thread and stack in `refuse()` on a failing run, then either stop that thread at its own check's end or scope the check to its own calls; neutralise, fail, restore, pass.

## 34. A model's figure relation is kept on a unit with no figures (found at loop S5, L6 model-text review) (issue #41)

- **Attempt reverted (D-220).** R1 refuses an answer with no figures, but not one that invents them. A refusal by whether the unit writes the number was built and reverted before merging: it refused right answers (`-12`, `1 254 000 zed`, `1.234,56 EUR`, `12%`, `1.5 million`, a computed limit, a `date_window`) and passed invented figures written as strings. The next attempt needs the readers' own number forms and an exemption for computed relations.

- **What it is.** Under D-068 the shared refusals screen absence claims (a quote must be in the unit) but not figure relations: a model answer with relation `sum_mismatch` on a unit that states no figures is kept as a model-written record.
- **Evidence.** L6 model-text review (development, exposed): 3 of 3 kept records sampled were such answers on ContractNLI units, all wrong.
- **Why it was left.** A screen change after development outputs are seen; sensitivity S-8 (DEV-012) reports B3 without model-written records instead (D-080; P16).
- **What would settle it.** Refuse a model's figure relation when the unit carries no figure the relation names (`paired_review.model_item_notes` already notes "figures not in its unit"), measured on tests that are not benchmarks, with a check.

## 35. The multi-round phase's reading-agent call runs to its output cap (found at loop S5, INC-023)

- **What it is.** In final mode the multi-round phase sends PROCESSOR a long free-form prompt; the reply runs to the 4,096-token cap and the phase refuses the case (`agent_output_unavailable`), so no multi-round case has been reviewed on real execution.
- **Evidence.** L6m (development, exposed): the synthetic family 4 case, prompt 15,795 tokens, cap hit after 944 seconds, exit 8; round reuse worked (round 2 reused 8 of 11 units).
- **Why it was left.** A design change (which agent or which prompt shape the phase uses, within what the frozen checkpoint was evaluated on) plus a measured run; beyond S5's money (P9 b).
- **What would settle it.** A general rule for the phase's call shape, built in S6a, measured on the synthetic and the negotiation cases, outcome `reviewed`.
- **Added 2026-10-29 (S5 checker round 3, D-088).** One more thing to read before the fix is called done: in L6m's synthetic case, round 3 recomputed all 11 units (`audit/round_reuse.json`), although round 2 reused 8 of 11; why every unit counted as changed in round 3 is not yet known, and S6a reads it from the saved round signatures (`SIGNATURE_INPUTS`) before the re-run.

- **Settled in code (2026-10-30, D-092, lane s05-mr `d2bb6f3`, merged `8110336`).** The multi-round phase's position and movement records are computed in Python from the operator's declared sources; no model is asked (the checkpoint was evaluated on no narrower shape in this phase); every refusal before the records is kept. Round 3's full recompute was a defect: the round signature's vocabulary input covered the whole document's labels; it now covers the labels each paired rule names (reuse 0/11, 8/11, 3/11 on the saved L6m case, findings equal to a fresh computation). Replayed locally on the saved L6m inputs, both cases reach `reviewed` and `activated` with no model call. The item closes when L7 (both cases on real execution) reads `reviewed`.

- **Closed at loop S5 (2026-10-30, D-100, D-103).** On real execution (L7) all nine multi-round entries reached `reviewed` and `activated`. The runner's model-call requirement failed them, fixed in D-101; their re-run is in L9a.

- **Correction (2026-10-30, D-121).** The re-run of the nine multi-round entries moved from L9a to L12 (D-112).

## 36. The S8 report must carry D-069's blind acceptance test, the clean twin's model records, and S-8 as the control (found at loop S5, checker rounds 1 and 2) (issue #42)

- **What it is.** D-069's acceptance test for D-068 asked whether a D-068 record on the clean twin was scored as a false positive, but `tools/score_corpus.py` counts false positives over amendments only and a D-068 record is never an amendment, so the test could not fail on what it was meant to catch. D-070's "verified" means only that clinical recall did not fall and that no amendment changed. The frozen preregistration does not say this, and the benchmark reader lets a model-written record decide an item, so B3 can carry model-driven false flags.
- **Evidence.** L5v (development, exposed): the clean twin carried 8 kept model-written records and 20 model-only relations (missing_field 11, sum_mismatch 9), each a false alarm on a document with no planted flaw; the L6 model-text review found 3 of 3 sampled kept answers wrong (open item 34). D-086, D-087; the S5 report, below item 8; the dated note after DEV-020 in `docs/benchmarks/DEVIATIONS.md`.
- **Why it was left.** The preregistration is frozen (D-085), and a limitation is not a rule change; changing how D-068 records are screened is open item 34's work (P16).
- **What would settle it.** The S8 report states, beside the primary B3 result: (1) D-069's acceptance test was blind to D-068 records; (2) the clean twin's model-written records and model-only relations in L5v, with their counts; (3) sensitivity S-8 (B3 and B4 as if every model-written record were absent, DEV-012, DEV-015) as the control, reported beside the primary. The item leaves this file when the S8 report carries all three.
- **Added 2026-10-29 (S5 checker round 3, D-088).** The units in the evidence above, stated exactly: in L5v the clean twin carried 10 model-written records, 8 of them answers kept under D-068 (of 32 judging calls), and 20 model-only relations; "8 kept model-written records" above means those 8 kept answers.

## 37. The peak disk in use on the instance is not recorded (found at loop S5, item 9; S5 checker round 3)

- **What it is.** S5 item 9 asks for disk among the measurements kept for S6, S8 and S9. The records hold the sealed asset archive's size, the instance's free disk at hardware admission and each run folder's size, but not the peak disk in use on the instance during a run (environment, wheels, model cache and run folder together).
- **Evidence.** `assets_transfer_archive.json` and `hardware_admission.json` of every S5 launch; S5's records hold no disk reading after admission. The S5 report, item 9, "Disk"; D-086 (which named P9 reason e), corrected in D-088.
- **Why it was left.** P9 reason (b): the reading needs a launch, and S5's allocation is closed (D-083); the instances of S5 are gone. Reason (e) was wrong, because the reading can be obtained in this loop.
- **What would settle it.** In S6, before S8a's seal: the controller records a disk reading (`df` of the run root) before the workload and after evidence packing as a phase receipt, proven locally with neutralise, fail, restore, pass; the figure is read at the first launch after it (S6, from S5's unused allocation, or the first S8 run).

- **Settled in code (2026-10-30, D-092, lane s05-meas `1ca2f7c`, merged `2e97296`).** The runner records disk in use before the workload, a 15-second sampled peak during it, and after it (`evidence/disk_usage.json`); the evidence packer records it after packing (`disk_after_evidence.json`); the analyser reports a "Disk on the instance" row. The peak is sampled, not continuous. The item closes when L7's report row is read (D-S12 overruled the deferral to S6).

- **Closed at loop S5 (2026-10-30, D-100).** L7 read 45.24 GB in use before the first workload on a 1,455 GB filesystem, about 0.28 GB more per entry, 48.33 GB after the twelfth.

## 38. The time in the pipeline's phases before phase 3 is not recorded (found at loop S5, item 9; S5 checker round 3)

- **What it is.** The telemetry records phase latencies only from phase 3 on, so the time in start, ingestion and roles (phases 0 to 2) is not in any S5 record; item 9's per-phase time is incomplete for them.
- **Evidence.** `phase_latencies` in each B3 entry's telemetry summary of every S5 launch; the S5 report, item 9, "Pipeline phases in B3"; D-086 (P9 e), corrected in D-088.
- **Why it was left.** P9 reason (c): it needs a telemetry change in a pipeline file S5 did not otherwise change; under P16 that is S6's work. Reason (e) was wrong, because the figure can be obtained in this loop.
- **What would settle it.** In S6: phase latencies for phases 0 to 2 written to the telemetry summary, held by a gate check run on a fixture; the figures are then read from the next run that carries them (S6 or S8). Until then, workload minutes less the recorded phases bound them from above (model load included).

- **Settled in code (2026-10-30, D-092, lane s05-meas `6a232e3`, check 294).** Four contiguous spans before phase 3 in `main` (start; ingestion and roles; boot and index; phase 1) are in `phase_latencies`; genesis phase 2 has no code boundary and is reported absent, not zero; the time before `main` (process start, imports) is still outside. `main`'s reference pin was amended in both pinned baselines with `tools/loop/amend_pinned_baselines.py`. The item closes when L7's telemetry is read.

- **Closed at loop S5 (2026-10-30, D-100).** L7's catalogue run: start 0.28 s, ingestion and roles 0.06 s, boot and index 21.75 s, phase 1 0.003 s.

## 39. The phase latencies of the two L6m multi-round cases are not recorded (found at loop S5, item 9; S5 checker round 3) (issue #43)

- **What it is.** Both L6m cases were refused at the multi-round phase before any phase latency was written, so item 9 has no per-phase time for a multi-round run.
- **Evidence.** L6m (development, exposed): `analysis/model_telemetry_summary.json` of both entries; the S5 report, item 9 ("none recorded"); INC-023; D-086 (P9 e), corrected in D-088.
- **Why it was left.** P9 reason (b): the latencies need a re-run of the two cases after open item 35's fix, and S5's allocation is closed (D-083). Reason (e) was wrong, because the re-run is planned in this loop.
- **What would settle it.** The re-run of the synthetic and the negotiation multi-round cases in S6a after open item 35 is fixed, with their phase latencies recorded beside S5's item 9 tables.

- **Brought back (2026-10-30, D-S12, D-097).** Open item 35's fix is merged; both cases are re-run in L7. The item closes when L7's phase latencies are read.

- **Update (2026-10-30, D-101).** A multi-round run has no topology runtime, so its own step times are recorded in `audit/multi_round.json` (`timings`); the re-run of the nine multi-round entries moved from L7 to L9a. The item closes when L9a's timings are read.

- **Update (2026-10-30, D-121).** The re-run moved to L12 (D-112); the item closes when L12's timings are read. Issue #43 stays open until then.

- **Closed at loop S5 (2026-10-31, D-128).** L12 re-ran both multi-round cases and the seven family 4 bundles after D-101: all reviewed, and each records its own step times (`timings` in `audit/multi_round.json`: each round reviewed in a few milliseconds, for example 0.011, 0.004 and 0.006 seconds for the three rounds of the synthetic family 4 case).

## 40. The cost per verified finding on the benchmarks is not recorded (found at loop S5, item 9; S5 checker round 3)

- **What it is.** Item 9 asks for the cost per verified finding. S5 has it for the exposed tests (L1 and L5v) but not for the benchmarks (cost per correct FLAG item).
- **Evidence.** The S5 report, item 9, "Exposed tests"; D-086 (P9 e), corrected in D-088.
- **Why it was left.** P9 reason (c): the figure needs scored results, which belong to S8; computing one now would read development scores only for a cost figure (P11). Reason (e) was wrong, because S8 obtains it.
- **What would settle it.** In S8d: C's scored results (correct FLAG items per benchmark) divided into the S8 ledger cost per benchmark, reported in the S8 report beside cost per document and per decision.

- **Closed at loop S5 (2026-10-30, D-096).** Settled on development items only, after preregistration version 2's freeze: ContractNLI B3 2.86 USD per correct FLAG (1 of 3), B1 tuned 0.27 (1 of 4); SciTab B3 0.08 (2 of 4), B1 tuned 0.13 (1 of 4); ContraDoc no correct FLAG in either arm. Development, a handful of documents, no inference. The S8 report gives the sealed figures beside them.

- **Note (2026-10-31, S5 close).** D-104 pooled D-096's sets with L11 and L10; the S5 report uses D-104's figures: ContractNLI B3 2.57 USD per correct FLAG (2 correct), B1 tuned 0.51 (1); SciTab B3 0.061 (7), B1 tuned 0.061 (4); ContraDoc B3 none, B1 tuned 0.09 (1); CUAD B3 none, B1 tuned 0.0087 (24). Development only.

## 41. Preregistration section 13: duties for the S8 report (found at loop S5, after checker round 3) (issue #44)

- **What it is.** A fresh attack on section 13 found that B1 and B3 locate planted flaws by different tests (B3 by any rule and relation; B1 through the planted rule's item and its quoted sentences, capped when one rule has several flaws), that the unit text for synthetic documents is not defined in the text, and six minor gaps (private s5_sec13_attack.md).
- **Evidence.** D-088; C0 run 3 agreed with the adapter on all 176 synthetic score blocks.
- **Why it was left.** The preregistration is frozen and C0's three runs are used (S5 item 10); a change would be a new version and a new scorer (P18).
- **What would settle it.** The S8 report prints both location readings with the difference stated, location recall on rules with one planted flaw, and the unit-text reading C used; a later preregistration version fixes the text before any later sealed run.

- **Dated addition (2026-10-29 23:39 +0300, D-089).** Tie-break: S3 and S4 confirmed. C0 never tested C's reading of the synthetic unit text (no synthetic B1 output existed), so D-088's "matches in practice" is withdrawn. The S8 report must also give: the count of B1 synthetic location disagreements between C and the adapter and the reading reported; the count of B1 FLAG items whose quotes locate no unit beside the quotes matching several units; an exploratory B1 location under section 3.2's two-way containment, labelled not preregistered; location recall on rules with exactly one planted flaw for every arm; B3's attributed count beside B1's located count.

## 42. A batch launched with `--output-dir` is always refused (found at loop S5, INC-014) (issue #45)

- **What it is.** `tools/ordinary_final_cloud.py` refuses `--output-dir` for every batch launch, so a batch's run folders always sit inside the session bundle.
- **Evidence.** `tools/ordinary_final_cloud.py` around line 160; INC-014 (L2's first attempt, refused before any provider call); the first sweep (D-092 item 17).
- **Why it was left.** No S5 launch needed an output folder outside the bundle: the bundles live under the ignored `external/`. Whether a sealed S8 batch needs one (SEALED-RUN-A puts sealed output outside the repository, which a bundle under the test archive already is) is not shown.
- **What would settle it.** In S6a, before S8a: either allow `--output-dir` for a batch (each entry's run folder under it), with a controller check, or record that S8's sealed batches need none.

## 43. The multi-round strategic layer still sends the whole case in one unbounded call (found at loop S5, lane s05-mr) (issue #46)

- **What it is.** After open item 35's fix, the multi-round phase asks no model, but an explicit `strategic_options` or recommendation request still sends PROCESSOR the whole case in one call with no bound, as the phase did before; on the L6m case that call ran to its cap after about 15 minutes. A failure is recorded as `recommendation_unavailable` and cannot take the case down. The pipeline's confirmation prompt ("Proceed with multi-round model calls (unmeasured)?") and the console hint now describe only that layer.
- **Evidence.** `scripts/multi_round_phase.py` (the strategic layer); the lane report (private, D-092); INC-023.
- **Why it was left.** No development case asks for it; bounding it is a design change of its own (which question, in which shape the checkpoint was evaluated on), outside open item 35's fix (P16).
- **What would settle it.** In S6a: a bounded strategic question, or the layer refused in final mode, with a check; the prompt and hint texts brought in line (check 279 pins the prompt's statement).

## 44. The multi-round scorer does not check the operator's rule id (found at loop S5, lane s05-scorer) (issue #47)

- **What it is.** Round findings carry registry ids only, so `tools/score_corpus.py` prints "attribution: not checked" for a multi-round run; `docs/INPUT_FORMAT.md` section 9 says a scorer needs the case's conventions numbered as section 3 does to check the operator's id.
- **Evidence.** `tools/score_corpus.py` (`score_multi_round`); check 293; D-098.
- **Why it was left.** Renumbering would reimplement the convention parser's numbering (dropped short rules included), outside the lane (P16).
- **What would settle it.** A `--conventions` option that numbers the rules with the pipeline's own parser, with a gate check, in S6a.

## 45 (closed, D-218). The multi-round records are posted with payload agent PROCESSOR (found at loop S5, D-S12 checker) (issue #48)

- **Closed.** The payload now names Python (`multi_round_phase.WRITTEN_BY`), the writer the envelope's backend and model already stated. No reader keys on the old name: the scorer reads the channel, and `finding_record.written_by` the backend and model. The bus message's `sender` stays PROCESSOR, the wrapper that posts it. Check 261's real run asserts it. The entry below is kept as written.

- **What it is.** Since open item 35's fix the multi-round phase computes its records in Python, but posts them with payload `"agent": "PROCESSOR"`; only the envelope's `backend` and `model` (and `written_by: python` on each record) say Python wrote them (P5, who wrote what).
- **Evidence.** `scripts/multi_round_phase.py` (the bus post of the computed records); D-103.
- **Why it was left.** Bus readers key agents by name; changing the payload agent touches every reader of the multi-round channel and the scorer's round reader (P16), and `written_by` already says Python.
- **What would settle it.** In S6a: a payload agent naming Python (or the phase), with every reader and the scorer's round reader brought along, held by a check.

## 46. A rule that names a document label pairs only with units carrying that label (found at loop S5, lane s05-cuadclaim) (issue #49)

- **What it is.** The pairing map pairs a rule with a unit only when the unit carries every document label the rule's text names. A CUAD claim whose wording names a label such as "Source", "Name" or "Date" pairs only with units holding that label line, so a clause elsewhere in the contract is never asked about and reads as absent.
- **Evidence.** On the CUAD development side, 109 of 3,936 (contract, claim) pairs name a label beyond the passage; one claim alone matches the `Source:` lines of 42 contracts; about 5 percent of unit-rule pairs are lost (457,769 of 482,119). The lane's measurement, gold-free, from Shimmer's own pairing map (D-113).
- **Why it was left.** A property of the input format and the pairing map, for every corpus, not of one adapter (P16).
- **What would settle it.** In S6a: a decision whether a label word inside a rule's prose is a pairing declaration (today it is read as one), with a gate check, measured on the corpora before and after.


## 47. The envelope constraint can force a PRACTICE_AUDITOR explanation that never ends within 768 tokens (found at loop S5, L12b and R2a) (issue #102)

- **What it is.** When PRACTICE_AUDITOR on the local auditor would close an item without its required `explanation`, the envelope constraint (DECODING-B, check 297) keeps the item open; in three replies the explanation it then writes runs to the 768-token allowance (`PAIRED_JUDGING_MAX_TOKENS`), so the envelope never closes and the call is a contract violation.
- **Evidence.** L12b entry `f1_s1101_cvjx` (two calls, first intervention at steps 168 and 169, 16 and 14 interventions, both to 768); R2a prompt `p0030` (15 interventions, to 768). D-132, D-138.
- **Why it was left.** A fix (a larger PRACTICE_AUDITOR allowance, or a bound on the forced explanation) changes what every review asks of that agent and must be measured on development runs; D-S18 item 2a records it and lets v1 go on.
- **What would settle it.** A replay of these prompts with a larger allowance or a bounded explanation, under a rule written before the measurement, then a decision with its D-number.

## 48. VERIFIER's one-item-per-reference list can run past 4,096 tokens (found at loop S5, R2c and L12b) (issue #103)

- **What it is.** VERIFIER sometimes writes one item for each reference in the draft and does not stop; at 4,096 new tokens (D-134) most replies now end, but some still reach the allowance and the envelope never closes.
- **Evidence.** R2c: 4 of 8 capped prompts still at 4,096. L12b: `cuad_527255a5c970` (one intervention) and `f3_s3102_vwmj` (none) at 4,096; three other entries expected to stay capped ended on their own. L12c: `f1_s1102_mstx` at 4,096 (no intervention). D-134, D-138, D-146.
- **Why it was left.** A larger allowance is unmeasured and the lists look unbounded; a structural bound (no more items than distinct references) needs a decision measured on development runs (P16).
- **What would settle it.** A bound on VERIFIER's item count tied to its input (or a measured larger allowance), proven by a replay of these prompts, then a decision.
- **Seen again (2026-11-08, D-332, read development evidence).** The worked case's host-agreement review (CASES batch entry `01_host_agreement_three_rounds_review_B3`, task-000015): a 20,276-token prompt, a reply of 13,263 bytes that reached the 4,096-token allowance with one envelope intervention (at step 1,672), 34 items for 34 distinct refs, none repeated, so the same one-item-per-reference shape. 32 of the 34 items write `finding` EXTRACTED, a value the contract does not declare. What bears on it on lane/auditor: VERIFIER's pair question (`config/auditor_questions.json` `pair_fidelity`) would bound the items to the pairs Python builds, but it stays off and untrained (D-313: VERIFIER's shipped call is unchanged until a measurement and a recorded decision); the envelope grammar can now enumerate `finding` (DECODING-B enumerations), which would remove EXTRACTED but not shorten the list, and no agent declares it yet.

## 49. A false Python missing_field amendment on a summary table read from its header only (found at loop S5, L7, D-106) (issue #104)

- **What it is.** In the negotiation r2 to r3 comparison, Python posted a `missing_field` amendment for CONV-N01 on the u06 summary table: the table's fields are read only from its header row (term, figure), and the comment says the field is absent from the unit's text although the table's first row states the figure.
- **Evidence.** L7 entry 03 (`external/s05/L7`), the L7 analysis (private `analysis/an_l7_report.md`), D-106. The round scorer does not count it, so no score shows it.
- **Why it was left.** A change to how a table's fields are read touches every corpus's pairing (P16); found in S5 analysis, after the S5 code was settled.
- **What would settle it.** A rule that a table unit's fields include its row labels, or that an absence on a table unit is checked against its cells, with a gate check, measured on the corpora before and after.
- **Narrowed, still open (2026-11-06, D-266).** The finding stays, because three attempts to drop it each let a real absence go silent (a blank, a note, `3 TBD`): whether a cell states a field is what its words mean. Its sentence now says the field was not read and its table has a row with that label (`paired_review.TABLE_ROW_NOT_READ`). The false alarm remains until a row's value is read, which is P2 (b). Check 278.

## 50. The multi-round strategic VERIFIER call is decoded under an envelope grammar no measurement covered (found at loop S5 close, lane s05-c279) (issue #105)

- **What it is.** Since the envelope constraint (D-129), every VERIFIER call on the local auditor is decoded under a grammar built from the contract its wrapper carries. The multi-round strategic layer replaces the wrapper's contract (`multi_round_phase._call`), so its VERIFIER call is constrained by the strategic contract's own keys, a shape the R2 measurements never saw.
- **Evidence.** Lane s05-c279's report: check 279's stand-in tokenizer could not build the token table, which is how the path was found; on the fixture the call now records `decoding_constraint` with 0 interventions.
- **Why it was left.** The grammar follows the same contract the validator checks, so it admits only replies that contract accepts; whether the decision-support call should be constrained is a scope decision without a measurement (P9 reason b).
- **What would settle it.** A replay of saved strategic VERIFIER prompts on sdpa and sdpa_constrained under a rule written before the measurement, or a decision to exempt that call, with a gate check.

## 51. Under the envelope constraint PRACTICE_AUDITOR's forced explanation is mostly wrong (found at loop S5 close, the seeded review of intervened replies) (issue #106)

- **What it is.** When PRACTICE_AUDITOR would close an item without its required `explanation`, the envelope constraint (D-129) keeps it open and the model writes one; the reply then passes its validator. Read against the unit, those forced explanations are mostly wrong.
- **Evidence.** The S5 close review of intervened replies (L12b, seed recorded before reading): of 8 accepted PRACTICE_AUDITOR replies with interventions, 1 correct, 3 partly correct, 4 wrong; all 3 on uncomputable plans were wrong and kept as model-written records under D-068. The S5 report, "Intervened replies".
- **Why it was left.** Whether to keep PRACTICE_AUDITOR under the constraint (more complete runs, more wrong advice) or take it out (contract failures return) is a product decision that needs a measurement on development runs (P9 reason b); v1 reports it as it is.
- **What would settle it.** A development measurement of benchmark-mode precision with and without PRACTICE_AUDITOR's envelope constraint, under a rule written before it, then a decision with its D-number.

## 52. Arm L counts only the Python children that report themselves (found at loop S7 close, adversarial checker) (issue #108)

- **What it is.** Arm L's network accounting (`launcher_network`) counts processes from the logs its sitecustomize writes. A Python child that never loads it (`-I`, `-S`, `-E`, a dropped PYTHONPATH) leaves no log and is not counted; native code and non-Python children pass the Python-level denial unblocked and unrecorded. ARM-L-A and check 311 now say exactly that.
- **Evidence.** `tools/ordinary_final_run.py` (the launcher network reading and the pass rule), `tools/cloud_run_observer.py`; D-148; lane s07-fix2's report.
- **Why it was left.** The fix changes `tools/ordinary_final_run.py`, a bound controller file, while L14 is being re-sealed (P9 reason b); it is taken up in S6, after L14b (sweep 3, D-158).
- **What would settle it.** The sitecustomize logs every interpreter start; the runner counts child processes independently (sampling its session's process group); the pass rule requires the two counts of Python children to match and records non-Python children by name; a neutralisation hides one child from the sitecustomize; check 311.
- **Companion work landed (2026-11-02, loop S11, D-184; issue #135).** D-159's sealer guard: `tools/prepare_ordinary_final_run.py` (`launcher_material_error`) refuses an arm L workload holding any file that is not, byte for byte as staged, a file tracked at the bound commit, naming it, before any launcher field is built. Public material outside the repository is refused until it is committed. The sealer is not a controller-bound file, so no sealed bundle is affected. Check 311 (`test_arm_l_is_sealed_only_from_material_already_in_the_repository`), neutralised by admitting any material. This item itself (the child count) stays open.

## 53. The replies view does not show decoding-constraint intervention counts (found at loop S7 close, lane s07-fix2) (issue #109)

- **What it is.** Every constrained call records `decoding_constraint` (steps, interventions, dead end) on its reply record and in its usage; the console's replies view shows the reply metadata only, so where the constraint changed a token is not visible there.
- **Evidence.** Lane s07-fix2's per-feature review of S5's later additions (private `analysis/lane_s07_fix2_report.md`); `scripts/console_views.py` (`REPLY_FIELDS`).
- **Why it was left.** Developer detail per call, not needed for v1 (D-S18 item 3; P9 reason b).
- **What would settle it.** The intervention count per call in the replies view, with a check, in S6.

## 54. `shimmer.sh` fails at `dirname` when started from a non-login Git Bash with no `/usr/bin` on PATH (found at loop S7 final pass, lane s07-final) (issue #110)

- **What it is.** A person starting Git Bash gets a login shell with `/usr/bin` on PATH; a scripted caller without it stops at `dirname` before the menu. The gate's launcher checks were fixed by putting the bash folder on PATH; the launcher itself was not.
- **Evidence.** Lane s07-final's report (private `analysis/lane_s07_final_report.md`); lane s07-fix2 (checks 307 and 308).
- **Why it was left.** It affects scripted callers only, not a person (P9 reason b).
- **What would settle it.** `shimmer.sh` finding its own folder without external tools (or adding Git's `usr/bin` itself), with a check that starts it with that PATH, in S6.

- **Closed at loop S7 round 3 (2026-11-01, commit `b2b2fb1`, lane s07-r3fix).** The "P9 reason b" above was wrong: the fix costs no money. `shimmer.sh` reads its own folder by parameter expansion on `$0` (no `dirname`), and appends `/usr/bin` to PATH only where the directory exists and PATH does not name it, for the tools reached after that (the venv's activate calls `cygpath` on Git Bash; the menu calls `cat` and `rm`); a PATH that names it is left as it is. Check 308 (`scripts/launcher_checks.py`) starts the launcher from another folder with PATH holding only the python stand-in's folder and requires its menu; neutralised by putting the `dirname` line back (stops at `dirname`, exit 1, no menu) and by dropping the append (the activate stand-in's tool is not found): FAIL; restored: PASS. The entry above is kept as written.
- **Since lane s07-r4fix (2026-11-01, D-160).** The append adds no empty entry (an empty or colon-ended PATH gained one, which bash reads as the repository root after the cd); check 308 starts it with PATH empty and a `python3` planted in its folder, neutralised by the former line (the planted `python3` runs): FAIL; restored: PASS.

## 55. Wording and fixture defects on the console's sealed pages (found at loop S7 close, sweep 3 and the screenshot checker) (issue #113)

- **What it is.** `scripts/ui/console.html` renders the count before a fixed plural sentence, so a count of 1 reads "1 model-written findings were kept, none promoted and none checked by Python." (and its Turkish row the same way). The screenshot checker found four more, none a leak: the sealed note says the Annex B.4 reasons "are shown" in sections that do not show them; on the multi-round page the note comes after "No valid recorded case output." instead of under the heading; the note's "Withheld:" list omits document, file and target names, which the page withholds; and the replies page's counts come from the reply records written at render time and disagree with the committed fixture's `agent_activation.json` and `cost_tracker.jsonl`.
- **Evidence.** Private `analysis/s7_shots_checker.md`; `docs/loop/ui/run_detail_sealed_model-findings_1280.png` and `_390.png`; `scripts/ui/console.html` (the sentence) and `scripts/ui/localization_catalog.js`.
- **Why it was left.** Cosmetic; the fix needs a singular sentence and its Turkish row, and a re-render of the screenshots (P9 reason b, inside v1's date).
- **What would settle it.** A singular form chosen by count, the sealed note naming where the B.4 reasons are shown and listing names among the withheld items, the note directly under each heading, the fixture's activation and cost records made to agree with its reply records, their catalog rows and localization checks, and the sealed screenshots re-rendered, in S6.

- **Closed at loop S7 round 3 (2026-11-01, commit `b2b2fb1`, lane s07-r3fix).** The "P9 reason b" above was wrong: the fix costs no money. All five: (a) a count of 1 reads "1 model-written finding was kept, not promoted and not checked by Python." with its own Turkish row; (b, d) the sealed note (`run_report_text.SEALED_NOTE`, the console's fallback and its Turkish row) lists document, file and target names among the withheld items and says the B.4 reasons are shown under Agent switches, the one section that lists them; (c) on the multi-round section the note sits directly under the heading, once; (e) the committed fixture's `call-0003` is a failed call in `audit/agent_activation.json` (state `execution_failure`, outcome `backend_failure`, PRACTICE_AUDITOR's aggregate state with it) and in `logs/cost_tracker.jsonl` (`ok` false), agreeing with its reply records; fixture files only, no key. Checks 298 and 306 (`scripts/console_view_checks.py`) and the localization side gate (`scripts/ui/localization_checks.js`, 17 checks) hold each with neutralise, fail, restore, pass; since lane s07-r4fix, (b, d) has a neutralisation of its own (the former note as `SEALED_NOTE`, as the console's fallback and with its former Turkish row) whose FAIL is asserted to be the twelve (b, d) messages alone, the scan that keeps the B.4 reasons out of every other sealed section covers the Turkish views with each reason's Turkish row, and (e) also requires the three records to name the same calls (neutralised by one more cost line, and by one more activation row, for a call with no reply record). The ten sealed screenshots in `docs/loop/ui/` were re-rendered (two renders byte-identical); the exposed, Turkish and test-change-request shots did not change. The entry above is kept as written.

## 56. A gate leaves an empty `durable/` tree behind, so check 01's result depends on whether a gate ran in that tree before (found at loop S7 close, the tip gate) (issue #114)

- **What it is.** After a full gate in a tree with no `durable/`, the tree holds `durable/cache`, `durable/global`, `durable/learnings` and `durable/reference` (empty, no `governance`). The next gate's check 01 (Directory structure) then reports FAIL ("missing required dirs: ['durable/governance']") where a tree with no `durable/` reports SKIP. Gate checks must not mutate the tree (CLAUDE.md, The verify gate). Check 32 did the same with `input/`; lane s07-r4fix fixed that one (D-160).
- **Evidence.** The s07-lead worktree: `durable/` created at 04:20 +0300 on 1 November during the gate at `02fae41`, its four subfolders touched again at 15:45 during the gate at `07e84e8`, no file in any of them; check 01 SKIP at `02fae41`, FAIL at `07e84e8` (private `gate_logs/s07_07e84e8/main_gate.log`). The writer is not yet found: `durable_paths.ensure_dirs` creates all five subfolders, including `governance`, so another path creates four and leaves them.
- **Why it was left.** The defect sits in gate checks or modules S7 did not touch, it changes no product output and no check other than 01, and the folders it leaves are empty (P16: recorded for S6).
- **What would settle it.** The check or module that creates the four folders found (a gate run with a watcher on `durable/`), made to remove what it created as check 32 now does, with a neutralise, fail, restore, pass proof, in S6.

## 57. The chat window loads the local model on the first request with no memory guard (found at loop S7 close and S10, lanes) (issue #115)

- **What it is.** The chat window loads the local model on the first request with no memory guard.
- **Evidence.** `scripts/chat.py:553` (`_qwen_parse`) loads the model at the first plain-language request; the window has no memory limit of its own. On the laptop the 7B model loads from full-size weights and took free memory from 4.84 to 0.98 GB on its first file (private `analysis/s7_6e_plain_language.md`, D-162).
- **Why it was left.** It does not change what a review finds or reports; v1 comes first (P16: recorded for S6).
- **What would settle it.** A check of free memory against the model's measured need before the first load, with a plain message when it is not enough, and a gate case.

## 58. The chat window sends the model raw text, not the instruct model's chat template (found at loop S7 close and S10, lanes) (issue #116)

- **What it is.** The chat window sends the model raw text, not the instruct model's chat template.
- **Evidence.** `scripts/chat.py:558` passes the request as plain text to an instruction-tuned model (lane s10-fix1's report).
- **Why it was left.** It does not change what a review finds or reports; v1 comes first (P16: recorded for S6).
- **What would settle it.** The prompt built through the tokenizer's own chat template, with a check on the built input.

## 59. The chat window offers the model no `qa` action (found at loop S7 close and S10, lanes) (issue #117)

- **What it is.** The chat window offers the model no `qa` action.
- **Evidence.** `scripts/chat.py:57-63`: the action list given to the model has no `qa`, so a question such as why something was flagged reaches the run search only through the keyword fallback.
- **Why it was left.** It does not change what a review finds or reports; v1 comes first (P16: recorded for S6).
- **What would settle it.** `qa` added to the model's action list, with a check case.

## 60. A review mode the model proposes replaces the mode the person set (found at loop S7 close and S10, lanes) (issue #118)

- **What it is.** A review mode the model proposes replaces the mode the person set.
- **Evidence.** `scripts/chat.py:583`: `cmd.setdefault("mode", self.pending_mode)` keeps a model-supplied mode over the person's earlier choice.
- **Why it was left.** It does not change what a review finds or reports; v1 comes first (P16: recorded for S6).
- **What would settle it.** The person's mode wins, or the window asks; a check case.
- **Closed (2026-11-02, loop S11, D-183).** Once the person sets a mode, a review request keeps it whatever mode the request was read as (proposed by the model, or defaulted to normal by the keyword parser), and the window says so before asking to proceed. Check 310 drives both cases and neutralises the test.

## 61. The chat window's set cutoff writes a tracked config file (found at loop S7 close and S10, lanes) (issue #119)

- **What it is.** The chat window's set cutoff writes a tracked config file.
- **Evidence.** `scripts/chat.py:282` onward (`write_cutoff`) writes `config/review_scope.json`, a tracked file.
- **Why it was left.** It does not change what a review finds or reports; v1 comes first (P16: recorded for S6).
- **What would settle it.** The cutoff written where operator settings for a run belong, or the tracked file's role stated in the docs; a check case.

## 62. `shimmer.sh` hands `/tmp` paths to Python, which a Windows Python cannot open when Git Bash's path conversion is off (found at loop S7 close and S10, lanes) (issue #120)

- **What it is.** `shimmer.sh` hands `/tmp` paths to Python, which a Windows Python cannot open when Git Bash's path conversion is off.
- **Evidence.** `shimmer.sh` lines 234, 258 and 310 (at `7021a4a`) pass `${TMPDIR:-/tmp}/...` paths (the draft and review flags, the token-hash file). Read from the code by lane s10-fix1, not run. INC-030's failure needed path conversion off, which the loop's own hidden start had set (`MSYS_NO_PATHCONV=1`).
- **Why it was left.** It does not change what a review finds or reports; v1 comes first (P16: recorded for S6).
- **What would settle it.** A launcher case under conversion off that answers 1 and D, and paths a Windows Python can open.

## 63. A comment in `pipeline.main` calls the draft model the strong Claude model (found at loop S7 close and S10, lanes) (issue #121)

- **What it is.** A comment in `pipeline.main` calls the draft model the strong Claude model.
- **Evidence.** `scripts/pipeline.py` about line 4873: wrong under the local profile since INC-031's fix (D-165). `main` is pinned (IV.7), so the comment waits for the next change that needs an amendment of `main`.
- **Why it was left.** It does not change what a review finds or reports; v1 comes first (P16: recorded for S6).
- **What would settle it.** The comment corrected together with the next amendment of `main`.

## 64. The loop's pinned-baseline helper writes a fixed date (found at loop S7 close and S10, lanes) (issue #122)

- **What it is.** The loop's pinned-baseline helper writes a fixed date.
- **Evidence.** `tools/loop/amend_pinned_baselines.py` writes `"date": "2026-10-27"` for every amendment (lane s10-fix1's report); the S10 amendment was written by hand with its real date (D-165).
- **Why it was left.** It does not change what a review finds or reports; v1 comes first (P16: recorded for S6).
- **What would settle it.** The date taken from the clock or an argument, with a fixture check.
- **Partly settled (2026-11-02, loop D-198).** The helper takes `--date YYYY-MM-DD` and refuses to run without it; the two D-197 entries carry 2026-11-02. The fixture check is still missing, so the item stays open.

## 65. `shimmer.sh`: a child process can consume piped input meant for the backend question (found at loop S10, D-S13 item 6b) (issue #123)

- **What it is.** With its answers piped in, a child that `shimmer.sh` starts during the install (pip or Python) reads the buffered input, so the backend question finds end of input and takes the Cloud default.
- **Evidence.** The 6b re-run on a fresh clone of loop/s10 at `74408d3` under Git Bash with input `L`: install finished (723 s, the CUDA torch build), menu reached, but the log says "Backend profile: cloud"; `shimmer.bat` with the same input chose Local (D-160, D-167).
- **Why it was left.** It affects scripted callers only, not a person at a terminal; v1 comes first (P16: recorded for S6).
- **What would settle it.** The install's children started with standard input closed, and a launcher check that pipes `L` through a full install path.

## 66. A local draft under the final profile is written by the tuned extraction adapter (found at loop S10 close, adversarial checker) (issue #124)

- **What it is.** After INC-031's fix the draft memo goes through the drafter's backend; for `local_producer` in final mode that is `call_local`, which loads `final_models.resident('producer')`, the Producer adapter trained for compact extraction (`scripts/agent_wrapper.py:1101-1104`, `scripts/pipeline.py:779-785`). L14c ran the launcher with base models (`SHIMMER_MODEL_MODE=base`), so its memo came from the base model (`unsloth/Qwen2.5-7B-Instruct-bnb-4bit`); a final-mode draft would use the adapter. The README and the console say only "a local model".
- **Evidence.** The S10 adversarial checker (private `analysis/s10close-round1.md`); L14c's reply record (model id, base mode).
- **Why it was left.** Which weights write a memo is a model choice (P12: changing the default models is the operator's); Local Draft is already marked not yet proven.
- **What would settle it.** The operator's choice of the draft's local weights in final mode, then a check that asserts the identity and the README naming it.

## 67. A draft memo cut at its output cap goes to review with nothing saying so (found at loop S10 close, adversarial checker) (issue #125)

- **What it is.** `scripts/pipeline.py` about 788 to 790 marks the memo `free_text` even when the call's usage says it was truncated; L14c's memo reached the 4,096-token cap.
- **Evidence.** L14c (D-167): 4,096 output tokens; the S10 adversarial checker.
- **Why it was left.** The function is pinned; a change needs an amendment and a run to see whether the memo is in fact cut (L14d, after v1).
- **What would settle it.** A truncated memo marked in its outcome and the run summary, with a check, at L14d.
- **Interim mark in (2026-11-06, D-267).** The outcome row carries `truncated`; when it is true, `_run_summary.md` and the shipped `memo.md` say so. Stays open until L14d shows whether a memo is in fact cut. Both marks are written at the run's end, so a run stopped before it, as L14c was, keeps only the outcome row.

## 68. Under the local profile a web-enabled agent can still reach the web (found at loop S10 close, lane s10-fix2) (issue #126)

- **What it is.** Under the local profile a web-enabled agent can still reach the web.
- **Evidence.** `scripts/search_router.py:201-274` opens web URLs with `urllib.request` for agents whose registry flag allows the web (`may_use_web`). It is not a provider client, so the S10 provider sweep (check 313) leaves it; under the local profile a review with a web-enabled agent would still reach the network (lane s10-fix2's report).
- **Why it was left.** An operator choice (P12); recorded for S6 (P16).
- **What would settle it.** The operator's choice: whether the local profile refuses the web, then a check either way.
- **Closed (2026-11-02, D-180).** The operator chose that the local profile refuses the web (D-S23 item 1). Commit 0e2b387 (lane s11-noweb): `SearchRouter.search` refuses every caller, roster agents and system callers alike, under any profile but cloud, before the query masker and every engine; the refusal is logged, and the run summary and the console state the profile and whether web access was open; gate check 316 (`scripts/web_access_checks.py`). Left out: `scripts/corpus_validator.py`'s corpus download (`_attempt_download`, urlopen) is an operator corpus tool that no agent and no run calls, so it is outside the profile rule.

## 69. Check 313 copies the local remap of `pipeline.main` instead of calling it (found at loop S10 close, lane s10-fix2) (issue #127)

- **What it is.** Check 313 copies the local remap of `pipeline.main` instead of calling it.
- **Evidence.** Check 313 reproduces `main`'s inline local remap (the same table and overwrite) because `main` is pinned; if that remap changes, 313 still checks the table, not the new code (lane s10-fix2's report).
- **Why it was left.** `main` is pinned (IV.7), so the change needs an amendment of `main`; recorded for S6 (P16). The S10 round 2 adversarial checker adds: 313 builds the drafter with `pipeline._build_wrapper`, while `main` builds AMENDMENT_DRAFTER's wrapper directly from its own registry choice (`scripts/pipeline.py` about 4886 to 4901), so a change there would not reach 313 either.
- **What would settle it.** The remap and the drafter's construction factored into functions when a change to `main` needs an amendment anyway, and 313 calling them.

## 70. Gate check 256 fails now and then inside the full gate and passes alone (found at loop S11 close) (issue #128)

- **What it is.** Gate check 256 fails now and then inside the full gate and passes alone.
- **Evidence.** Check 256 (startup readiness is explicit and non-mutating) failed with "sensitive health imported a model probe while inactive" in the full gate at `f1e7e2f` (S7) and at `dca0f4a` (S11), passed alone each time and in every other full gate; nothing it covers changed in S7 or S11. Most likely a thread left by an earlier check makes a socket or process call inside 256's patched window (the same kind of leftover as INC-029's Tk abort).
- **Why it was left.** It changes no product output and has not been reproduced alone (P16: recorded for S6).
- **What would settle it.** The leftover thread found (a run with each check's thread list recorded before and after), the earlier check made to stop its threads, and 256 passing in five full gates in a row.

## 71. Corrections to the format drafts held for the next preregistration version (found at loop S11 close) (issue #129)

- **What it is.** Corrections to the format drafts held for the next preregistration version.
- **Evidence.** Lane s11-readme's third pass verified 16 corrections to `docs/INPUT_FORMAT.md` (5) and `docs/OUTPUT_FORMAT.md` (11) against the code (private `analysis/lane_s11_readme_report.md`, "Format corrections held for the next version"): among them exit code 4's unreachable-Qwen cause, every exit 2 shown as `snapshot_conflict`, the full B1 and arm L reason lists, and that only `strategic_options` and `recommendation` call a model. S3a item 5 allows only additions the scorer does not read after C0's last run, so they were put back (D-172).
- **Why it was left.** P9 reason d: until C0 run 5 the output format may change only by additions the scorer does not read (S3a item 5).
- **Added at D-229, from the honesty lane.** `docs/INPUT_FORMAT.md`: the encoding line's warning about a byte-order mark, the date window's note that a label of two or more words comes out in an unpredictable order, and the note that a mark counts as a character in `char_start` and `char_end` are out of date (open item 16). That makes twenty corrections, not sixteen. `docs/OUTPUT_FORMAT.md`: `severity` still sits in the list of points the code does not decide (open item 25).
- **What would settle it.** Applied in the format drafts together with preregistration version 3 and C0 run 5, if a new version is still allowed (D-S13 item 10, D-S18 item 5), before the formats freeze. If no new version is allowed, the formats freeze as they are and each correction is a post-freeze defect reported beside the S8 results (P9 reason d).

## 72. Two figures on the results page differ from the S5 report (found at loop S11 close) (issue #130)

- **What it is.** Two figures on the results page differ from the S5 report.
- **Evidence.** `docs/RESULTS.md` gives the L11 ContractNLI first run as 8 of 34 where `docs/loop/stages/S05_REPORT.md` (about line 198) says 9 of 34, and CUAD B1 as "answered 40" where the S5 report says 41 of 41 parsed. Settling them needs the run's label files, which are not committed (lane s11-readme's third pass).
- **Why it was left.** It changes no product behaviour (P16: recorded for S6).
- **What would settle it.** Both figures re-derived from the runs' label files and the page or the report corrected.
- **Closed (2026-11-02 01:40 +0300, D-177).** Both are consistent once each figure's reading is named: the L11 ContractNLI first run is 8 of 34 in benchmark mode and 9 of 34 under the earlier as-shipped reading (private `analysis/an_l11_report.md`, the table at about line 132); CUAD's B1 parsed all 41 replies with 1 undecided, so 40 answered (private `analysis/an_l10_report.md`, about line 266). The results page now names both readings.

## 73. The README names the synthetic adapter's command differently from the code (found at loop S11 close) (issue #131)

- **What it is.** The README names the synthetic adapter's command differently from the code.
- **Evidence.** The README's adapter command list says `build` where `benchmark/adapters/synthetic/adapter.py` (about lines 555 to 568) takes `items` (lane s11-readme's report).
- **Why it was left.** It changes no product behaviour (P16: recorded for S6).
- **What would settle it.** The README naming the command the adapter takes.
- **Closed (2026-11-02 01:40 +0300, D-177).** The external adapters do take `build`; only the synthetic suite's adapter takes `items`. The README now says so.

## 74. `scripts/claim_classifier.py` builds an OpenAI client that check 313 does not cover (found at the S10 outside audit) (issue #132)

- **What it is.** `ClaimExtractor._gpt_extract` (about line 118) builds an OpenAI client when given a key. Only gate check 16 imports the module, so no run path reaches it; if a run path ever used it, check 313 would not see it unless that path were among its cases.
- **Evidence.** The S10 outside audit, finding 2; the S10 provider sweep (D-169).
- **Why it was left.** Unconsumed today, so no output changes (P16: recorded for S6).
- **What would settle it.** A check 313 case for it, or the module kept out of every run path by a check.
- **Closed (2026-11-02, loop S11, D-183).** `ClaimExtractor.extract` builds no OpenAI client under the local backend profile, key or not; it reads with its regex patterns only. Check 313 has a `claim extractor` case (a placeholder key, a raising client) and a neutralisation that removes the guard and fails with an OpenAI client built.

## 75. `scripts/model_registry.py` builds provider clients directly, outside the path check 313 covers (found at the deferral sweep of 2 November 2026, sweep row B-36) (issue #136)

- **What it is.** `model_registry.list_available_models` builds an Anthropic or OpenAI client itself, not through the agent wrapper, to list a provider's models for the start-of-run model gate.
- **Evidence.** D-169 and D-170 (the provider sweep); `CHANGELOG.md` dev7.
- **Why it was left.** The sweep found no local-profile path that reaches it, so no output changes (Annex D D-S23 item 7 (c)).
- **What would settle it.** A check 313 case that fails if a local-profile path builds a cloud client through it.
- **Closed (2026-11-02, loop S11, D-183).** The model gate is the one run path that reaches the module, and check 313's `model gate` case runs `enforce_current_models` over the local-profile registry with raising clients. A new neutralisation gives the gate the registry as shipped (the profile applied after the gate instead of before) and the case fails with both clients built.
## 76. A unit mismatch is attributed to the sum or band rule, not to the rule about measures (found at RELATIONS-A, lane relations) (issue #180)

- **What it is.** Python writes a `unit_mismatch` for a stated total under the rule its sum is attributed to (`paired_review._rule_for_check`), and for a figure against a band under the rule carrying the band. A rule written to require the measure itself (the f1 generator's CONV-SE) takes neither, so the scorer locates and confirms the flaw but its `attributed` count stays no.
- **Evidence.** The replays of RELATIONS-A (scratch, not committed): every f1 `unit_mismatch` located and reason-confirmed, none attributed to CONV-SE; check 319's fixture attributes Sample Ash to CONV-007 (the sum rule) and Probe One to CONV-008 (the band rule).
- **Why it was left.** Which rule is "about measures" is a question of what words mean (WORDS-A); no structural reading of the rule decides it, and attribution does not change location or reason.
- **What would settle it.** An ensemble decision of the rule a measure belongs to, measured on the corpora, or an operator declaration in the rule's brackets.
- **Closed (2026-11-02, loop D-198).** By the operator's declaration, never by the rule's words: a `unit_mismatch` is attributed to the one paired rule whose `[scope: ...]` or `[requires: ...]` declaration names the figure's label or its measure (`relation_checks.measure_rule`), and is refused on the record (`unit_rule_undeclared`, `unit_rule_ambiguous` in `relation_refusals`) when none or more than one does; the sum or band record keeps its own rule. Check 319 has the case (Sample Ash and Probe One attributed to their declaring rules, Sample Elm refused) and fails when the old first-rule attribution is put back. The f1 generator's CONV-SE carries no declaration, so on f1 Python now writes no `unit_mismatch` until the rule declares one (a key-side change, not made here). **Done (2026-11-06, D-270):** f1's measure rule is two declared rules, CONV-SE and CONV-SF.

## 77. A carry check also fires on a unit whose opening row was mis-carried and that does not add up (found at RELATIONS-A, lane relations) (issue #181)

- **What it is.** The f6 generator keys a mis-carried opening row that also breaks its own sum (`carry_in`) as a `sum_mismatch` on that unit. Python now writes that `sum_mismatch` and also a `carry_mismatch` on the same unit (its first row is not the column sum of the count before, which adds up). Both are true of the unit; the key names only one.
- **Evidence.** The replays of RELATIONS-A: f6 tests carry 16 irregular records for 13 expected entries, the 3 extra on the 3 `carry_in` units; none on an unkeyed unit.
- **Why it was left.** The record is right; changing it to fit the key would be fitting the code to the suite (D-042).
- **What would settle it.** A key revision that lists both relations for such a unit, or a scorer note.

## 78. The new relations still get a judging call under semantic waves (found at RELATIONS-A, lane relations) (issue #182)

- **What it is.** `semantic_waves.exact_comparison_plan` lets only `sum_mismatch`, `product_mismatch`, `above_band` and `below_band` plans skip the materiality call. A rate, copy, carry or unit plan still makes one judging call, whose note may be attached; Python's figures are kept either way.
- **Evidence.** `scripts/semantic_waves.py` (`exact_comparison_plan`); check 319 stubs the call.
- **Why it was left.** Changing which plans make a call changes the call plan of every run under D-076, a decision of its own.
- **What would settle it.** A decision to add the four relations to that set, measured on a cloud run's call count.
- **Changed, the count still to read (2026-11-08, lane/auditor, D-S57 item 1, the lead's go of 14:05).** `semantic_waves.EXACT_RELATIONS` now holds the four relations beside the old four, under the same typed proof (disagreeing, unconditional, a basis, a citation, finite figures on both sides), so a rate, copy, carry or unit plan that carries a citation makes no judging call and its finding has no model note; one with no citation still asks. Proof `test_exact_comparison_admits_the_four_relations` (report_recommendations side gate), neutralised by restoring the old set. The calls saved are not counted: the first cloud run's `pairing_map.json` `calls_made` beside the plan counts settles it.

## 79. The scorer's section for relations Python never writes has no relation left to report (found at RELATIONS-A, lane relations) (issue #183)

- **What it is.** Since INFRA-045 the Finding record declares all four of `score_corpus.NEVER_WRITTEN_RELATIONS`, so the section prints only under a record without them; check 293 proves it under the record as it was before INFRA-045. `tools/miss_diagnosis.py` reads a run with no `relation_refusals` in its pairing map as made before INFRA-045, so old evidence keeps its sub-cause `relation_python_never_writes`.
- **Evidence.** `tools/score_corpus.py` (`unwritten_relations`); `tools/miss_diagnosis.py` (`written_after_run`); checks 293 and 318.
- **Why it was left.** The scorer is shared with older checkouts and old evidence; removing the section is a scorer decision of its own.
- **What would settle it.** A decision to keep or retire the section once no key in use is scored with an older checkout.

## 80 (closed, D-228 to D-230). The document summary counts model findings from two agents, the master from five (found at the v1 parallel track, lane readable) (issue #189)

- **Closed.** `phase_6_synthesis` adds the model findings of VERIFIER, FACT_CHECKER and LEGAL_ANALYST (`SUMMARY_ONLY_FINDING_AGENTS`) to what `document_summary.md` lists and what both summaries count, and a model's untyped item, which only `reviewed_document.md` counts (`untyped_items`), is left out of both, so they match the master. A document whose only item is untyped therefore reads as having no findings in the summaries; accepted, D-230. A declared field of the wrong shape (every rule id alias, unit ids, `verdict`, `recommendation`, `source_url` and others, `ref_ids`, `source_refs`) is removed by the decoder and the judged path and named in `unreadable_fields`, and an `item_id` becomes a string so supersession still joins (`finding_record.with_readable_ids`, D-233, D-234), since such a value would stop the run; the saved reply stays whole. Only the shapes check 323 lists are proven. Those findings do not enter the topics. The summary's sentence now says the findings come from the review and that each cites the IDs it carries, in both languages; the older catalog rows stay for saved runs. Check 323, with VERIFIER, FACT_CHECKER and LEGAL_ANALYST through the real phase 6. The entry below is kept as written.

- **What it is.** `document_summary.md` and `grounding_summary.md` count and list the model findings of PRACTICE_AUDITOR and STYLE_GUARDIAN only (`phase_6_synthesis`, the `findings` list), while `review_data.json` `model_findings_not_promoted`, `review_findings.md` and `reviewed_document.md` carry the model findings of all five finding agents (VERIFIER, FACT_CHECKER and LEGAL_ANALYST too). A run where one of those three writes a typed finding shows a smaller model count in the summaries than in the master.
- **Evidence.** `scripts/pipeline.py`, `_process_doc`: `model_findings` reads every agent in `upstream_findings`; `findings` reads `pa_findings` and `sg_findings` only, and `render_operative_summary` and `findings_provenance` count from it. No saved run was checked for a case.
- **Why it was left.** It changes two summaries' counts and the producer sentence check 278 pins (P16); the lane left the summaries' counts alone.
- **What would settle it.** The summaries counting the model findings from the master's list, with check 278's producer and count proofs moved to the new figure, or a recorded decision that the summaries cover the convention review only, said in their own words.
## 81. G1's quote rule checks that a quote occurs, not that it bears on the outcome (found at the v1 parallel track, lane g1-doclevel) (issue #184)

- **What it is.** `doc_judge.screen` keeps a holds or not met whose quote occurs in the document's own content after whitespace normalisation, outside the prompt's marker lines, at whole word bounds (D-243). Any sentence of that content passes, related or not. For a rule that asks for something to be present (CUAD's categories), a not met cannot quote what is missing, so its quote can only show what the document says instead.
- **Evidence.** `benchmark/baselines/doc_judge.py` (`screen`); `benchmark/baselines/doc_judge_prompt.json` (`quote_rule`); check 321.
- **Why it was left.** The operator approved G1 with exactly this rule (a required verbatim quote, checked in Python). Whether a quote bears on its answer is a question of what words mean, which WORDS-A gives to the ensemble, not to a keyword test.
- **What would settle it.** G1's measured results: if kept claims are often wrong while quoting real text, a relevance check (for example the quote lying in the passage the gold names, read only by the scorer) is a decision of its own. D-241 made that check a condition of G1's bar on ContraDoc; SciTab has no evidence units, so it stays open there. Measured before any result (D-244): on 18 of ContraDoc's 30 gold flags the evidence units are every unit of the document, so there any 3-word quote meets the condition, and it tests relevance on 12 items at most. G1's result (D-248): kept quotes often do not bear on the answer, and the rule removed more right answers than wrong on three rows of four; it stays open.

## 82. A G1 pass records the model it loaded but does not check it against the recorded versions (found at the v1 parallel track, lane g1-doclevel) (issue #185)

- **What it is.** `doc_judge.run` writes each group's loaded model id and digest into `replay_measurement.json`, as the E replay pass does, but takes no `--expect-model-id` or `--expect-digest`, so a different checkpoint would not stop the pass the way it stops a B1 pass. G1 labels also carry no located units (`cited_unit_ids`).
- **Evidence.** `benchmark/baselines/doc_judge.py` (`run`, `score`); `tools/ordinary_final_run.py` (`REPLAY_SEALED_ARGS` admits no identity option).
- **Why it was left.** Adding an identity option to the replay pass changes `REPLAY_SEALED_ARGS` in a bound controller file, which would force every bundle to be sealed again; the sealed model cache already pins the weights the instance can load.
- **What would settle it.** Reading the recorded digests after the run against `docs/loop/VERSIONS.md` (done for G1, D-248: Qwen's equal it; Phi has no row there and equals its pinned revision in `docs/fix/AUDITOR_CANONICAL_TUNING_RESULTS.md`); a later controller change that lets a replay pass state its expected identities.

## 83. The adapters' keys cannot tell a part kept only to mid-text from evidence that matched no part (found at PATCH_3's review, D-209) (issue #186)

- **What it is.** `benchmark/adapters/common/bundle.py` writes `evidence_beyond_cut` true both when a marked part was kept only up to mid-text by `cut.cut_parts` and when another marked text matched no part, and writes no parts record into the key or the run. `tools/miss_diagnosis.py` therefore reports such an item UNKNOWN (`evidence_cut_undecided`), never absent from the corpus and never as a model miss. On a benchmark whose items never mark a location (CUAD, SciTab) a cut is not seen at all.
- **Evidence.** `bundle.py` (`_evidence_units`, the `evidence_beyond_cut` line); `cut.py` (`cut_parts`, `whole_parts_kept`); `tools/miss_diagnosis.py` (`cut_item_loss`, `cut_document`); check 318.
- **Why it was left.** Two new per-item key fields change the input format draft and every prepared bundle; P9 reason c (outside this step).
- **What would settle it.** The version 3 adapters writing, per item, whether a marked part was kept only partly and whether a marked text matched no part, and the cut record per document, with check 318 cases for each.

## 84 (closed, D-239). G1's quote rule accepts a one-character quote and the document's own section markers (found at PATCH_4's review, D-211) (issue #187)

- **Closed.** `doc_judge.quote_is_content`, decided before any G1 result: a quote is read against the document with its heading and label lines out; one not found there, with no letter or digit, or cut from inside a word or a number is refused as `quote_not_content` (tightened in D-242 and D-243; a word cut at its own hyphen, apostrophe or underscore still passes). A whole table cell passes however short, so every kept claim on a scored item is listed beside the verdict. Check 321, with a SciTab table in its fixture. The entry below is kept as written.

- **What it is.** `doc_judge.screen` keeps an answer whose quote is any non-empty substring of the whitespace-normalised document, so a single character or a marker the template says is not content ("Passage: part", a part id) passes. Open item 81 covers relevance, not this.
- **Evidence.** `benchmark/baselines/doc_judge.py` (`screen`, about lines 466-476).
- **Why it was left.** The operator approved G1 with exactly this rule; changing it before G1 runs changes the experiment. P9 reason c.
- **What would settle it.** A minimum quote length and the markers excluded, decided before any G1 result is read, or G1's results read with the quotes listed.

## 85. Check 321's trace of who opens an answer key watches only open and read_text (found at PATCH_4's review, D-211) (issue #188)

- **What it is.** `scripts/doc_judge_checks.py` proves that only the scorer opens a key by tracing `builtins.open` and `Path.read_text`; a read through `Path.read_bytes` or `io.open` would not be seen.
- **Evidence.** `scripts/doc_judge_checks.py` (about lines 330-346).
- **Why it was left.** No code reads a key that way today; widening the trace is a check change of its own. P9 reason c.
- **What would settle it.** The trace also wraps `Path.read_bytes`, `io.open` and `os.open`, with a neutralised case.

## 86. Conditions on activating the sensitivity layer: what the redaction does not do (found at the PATCH_2 rebuild and its review, D-214, D-217) (issue #190)

- **What it is.** Under an active layer the redaction finds a span by pattern, and two rounds of review showed the patterns have no end. None of this is reachable by a shipped run: the layer ships off. It is a list of conditions on the DELTA that would switch the layer on, not a statement that the layer is safe. Known limits, as examples and not a full list:
  - **Forms not read.** HTML entities; digits in another script; a colon, semicolon, bracket or digit between a span's words; words beyond the 24-character gap; forms on the span's own side (`J.R. Smith` against `J. R. Smith`, `Al-Mansour` against `AlMansour`, a curly apostrophe); an English article or Latin accents (`MÃ¼ller` for `Muller`).
  - **Figures.** A number in a record is not scrubbed. What a renderer writes from it with its unit BLOCKS in a file rendered from the master, and in a file scrubbed on disk is scrubbed; written without its unit it is not read; and `review_data.json` and `agent_record.md` keep the number in its own JSON field beside its unit, where no form matches, and a scrubbed total can be worked out from addends left beside it. Span forms not read: a number with a sign or unit attached (`$1,250,000`, `1,250,000USD`), grouped by dots or spaces, or with decimals against a whole form.
  - **Over-scrubbing.** No word boundary and no minimum span length: `Ali` hits `Quality`, a span can swallow a paragraph break, and a span inside the placeholder corrupts it. A span can also rewrite a template's own words in a file scrubbed on disk.
  - **Coverage.** What a model would have marked in a held document is unknown; a document holding the same text can still report APPLIED or NONE, with `spans_unknown_from` beside it. Passages in a grounding summary get deterministic detection only, no redactor. `_run_summary.md` is neither scrubbed nor grepped. `_redact_obj` skips tuples and dict keys. When a scrub changes how many units a document has, all its findings are shown after the document, under a heading that says the document has no such part.
  - **Fragments in a model's text (D-264).** A model chooses where its sentence or quote starts and ends, so `explanation`, `quote` and `quote_b` can hold part of an approved span (`Bravo on 3 May` beside the span `Alpha Bravo`). No span form and no survivor grep sees a fragment, and `document_summary` and `agent_record.md` are written before the scrub and only have whole spans replaced, so the run reports APPLIED with the fragment in place. `finding_record.reader_line` prints a contradiction's quotes. A first fix, replacing a quote that shares a word with a span, was reverted: it blanked quotes over `of`, missed `YILMAZ` against `YÄ±lmaz`, a decomposed letter and a mid-word cut, and made a document with no span report APPLIED.
  - **Accepted.** The tolerant form gives up a match where a token repeats inside a gap of its own (34 of 40,000 fuzz texts, all contrived).
- **Evidence.** The two adversarial reviews of D-214 and D-217, each reproduced on the code.
- **Why it was left.** P9 reason c. Each form is cheap alone, the set has no end, and D-212 showed where adding forms leads: this lane's own second round found holes its first round's fixes had made. Nothing shipped reaches it. The layer needs its own DELTA to activate (`LAYER_ACTIVE`).
- **What would settle it.** One design, made with that DELTA: matching on a normalised view with an offset map, numbers compared with their units, a word boundary and a minimum span length, and redaction of passages and the run summary, with a gate check per limit above.

## 87. A finding on a unit that ends inside a code block is shown after the next placed unit's text (found at the PATCH_2 rebuild, round 3, D-217) (issue #191)

- **What it is.** When a line inside a code fence looks like a heading, the unit before it ends inside the fence. Its findings wait until a unit ends outside code, so they stand under the next unit's text, followed there by that unit's own block, and a blank line is added inside the fence where the units meet.
- **Evidence.** `scripts/reviewed_document.py`, the waiting list in `render`; the review of D-217.
- **Why it was left.** It is rare and states nothing false: the finding names its unit on its own line. Flushing at the fence's end needs the fragments split there. P9 reason c.
- **What would settle it.** `pairing_map.split_units` not taking a line inside a code fence for a heading, measured on the corpora, since unit ids would move.

## 88. A column figure below a band is conditional on its own column (found at the honesty lane's review, D-229) (issue #192)

- **What it is.** `paired_review.compute_checks` passes a comparison's labels to `reference_tables.low_side_condition`, and a column figure's label carries a row suffix (`gauge rate row1`) while the rule names the column (`gauge rate`). So the figure counts as a field beyond the comparison: its `below_band` finding carries `conditional_on` naming its own column, and no amendment is built. The same figure on a scalar line is firm and gets one. It is item 22's defect, surviving for columns in both the record and the finding, which is why they agree.
- **Evidence.** Measured by the adversarial checker: band 8 to 15, Gauge rate as a column holding 5 and 10: `conditional_on ['gauge rate']`, 0 amendments; as a scalar: no condition, 1 amendment. The finding stays on the bus.
- **Why it was left.** P9 reason c: the fix changes which findings become amendments on every table corpus, so it needs a measurement on the corpora first, as D-220 taught; the lane changes records and counts, not what fires.
- **What would settle it.** Count `label[:-1]` as used, with a column fixture in check 323 and a before-and-after count on the corpora.

## 89. Check 256 fails only after earlier checks in its gate chunk (found at C's first gate, D-286)

- **What it is.** On `bf254092` check 256 (startup readiness, "sensitive health imported a model probe while inactive") failed inside its 30-check chunk and passed alone; on `0f1fc420` it passed in the chunk. Some earlier check leaves state (a patched module or `sys.modules` entry) that the readiness fixture reads.
- **Evidence.** `docs/loop/private/gate_logs/lane_bf254092/progress.txt` DONE 256 FAIL; the same check alone PASS; `lane_0f1fc420` DONE 256 PASS.
- **Why it was left.** Not reproduced on the second gate; finding the leaking check needs bisection over the chunk, hours of gate time, for a check that is not on C's path.
- **What would settle it.** Running checks 240 to 256 in one process in gate order, then halving, until the earlier check is found, and that check restoring what it patches.

## 90. A CLEAR document can hold an unreadable pair (found at round 3 of the decision path, D-286)

- **What it is.** `choice_read.read_document` reads CLEAR when at least 95 percent of a document's pairs are readable, as C_BAR says; if the one tied or failed pair is the contradicting one, the document still reads CLEAR.
- **Evidence.** The round 3 report, item 15; `benchmark/baselines/choice_read.py` `read_document`.
- **Why it was left.** C_BAR's rule was written before any number and is kept; the count of such documents (`clear_with_an_unreadable_pair`) is reported beside every verdict instead.
- **What would settle it.** That count on half A; a rule change, if any, as a new decision before half B.

## 91. C's speed and the analyser's label for a choice pass are assumed (found at C's seal, D-286)

- **What it is.** Seconds per prompt of the choice pass on the A10 are assumed (0.3 to 0.45 s, a fit from J1 extrapolated below J1's shortest prompt, plus the float32 head and a per-prompt rewrite of the measurement file that grows to about 3 MB). `tools/analyze_ordinary_final_run.py` labels the pass as G1 document-level judging.
- **Evidence.** `choice-build`'s answer of 7 November; the sealed forecast in BUDGET.md.
- **Why it was left.** Only the run can measure the first; the second is cosmetic.
- **What would settle it.** C base's measured seconds per prompt, read from its evidence; one label line in the analyser.

## 92. The trained judge's data was not checked for overlap with the benchmarks' test splits (D-S42 T, D-286)

- **What it is.** The training mixes are public training splits of related tasks; overlap with ContraDoc's or SciTab's documents is not checked, by rule (no test material is opened). VitaminC is drawn from Wikipedia, as ContraDoc partly is.
- **Evidence.** `docs/loop/stages/TRAIN_JUDGE_DATA.md`.
- **Why it was left.** Checking needs the test material, which the loop never opens.
- **What would settle it.** An overlap count by the operator's role B, or a statement of it in every result that names the trained judge (which C_BAR requires).

## 93. A case's positions in words after a figure are refused, not read (D-317)

- **What it is.** The position comparison (`scripts/position_gaps.py`) refuses a figure followed by words before the next punctuation (`words_after_measure`), because nothing structural tells a unit word ("monthly") from prose ("is the norm") and WORDS-A forbids deciding it in code. On the worked case it refuses five of sixteen pairs (entry period r1-r2, termination notice both pairs, annual contribution both pairs).
- **Evidence.** `lane/cases-1`, the worked-case proof in check 337 (11 of 16, the five named); `movement-check`'s round 2 attacks (the same money per month and per year read as one measure without the rule).
- **Why it was left.** Keeping the five rows reopens two confident wrong records; a refusal misleads no reader.
- **What would settle it.** A unit declared per issue by the operator in the case manifest, read as declared syntax (a schema change the sealed admit check reads), or a measured ensemble decision under WORDS-A.

## 94. The copy probe's fixed 300 s deadline (issue #203)

- **What.** `tools/ordinary_final_cloud.py:797` gives the asset copy probe, which hashes the 22.25 GB copy on the instance, a fixed 300 s phase deadline. Earlier probes measured 3.1 to 4.1 minutes; on 9 November it ran past 5 and the launch stopped (D-356).
- **Evidence.** `external/s05/T2E/T2E_TRAIN_E/controller_failure.json` ("Phase deadline exceeded: asset_copy_probe"), and its `asset_copy_receipt.json` with no state.
- **Why left.** A bound file, changed only with a reseal of every bundle, and the upload path works alone.
- **What would settle it.** A deadline from the measured hashing rate of the copy's size, with a proof; or the cause of the slow read traced on the filesystem.

## 95. The fixed 10,800 s scp limit when uploads share the link (issue #204)

- **What.** `tools/ordinary_final_cloud.py:809` uploads the asset archive in one scp with a fixed 10,800 s timeout. Three uploads at once ran at about 2 MB/s each, and one passed the limit with no training done (D-354).
- **Evidence.** `external/s05/T2E/T2E_TRAIN_D/assets_transfer_timing.json` (10,800.7 s, timeout true), and the PROGRESS-A readings in D-354.
- **Why left.** A bound file. Staggering launches or declaring the copy avoids it (LESSONS L-8).
- **What would settle it.** A limit from the measured rate and size, or the guard refusing a launch while another loop launch is uploading.

## 96. The judge's calibration rows held the order controls, so no pair was readable (issue #207, D-373)

- **What.** The calibration of judge 2e built its rows with `fresh_test.choice_rows`, which keeps the order-control rows; `choice_read.pair_flags` reads a pair only from exactly two calls, so no pair was readable and "no threshold qualifies" followed (D-371). The failure was the code's, not the judge's (D-373, corrected D-382).
- **Evidence.** D-373's correction to D-371 and L-11; `judge_calibration.py` building with `fresh_test.choice_rows`; `choice_read.pair_flags` requiring two calls.
- **Why left.** D-371's ruling stands: the T=1 values are not a calibration and cell_claim was never calibrated, so attempt 2f writes a new calibration procedure before it runs, tested on the D-S92 gate set.
- **What would settle it.** A proof that the calibration rows equal `choice_read.load`'s for the same prompts file (the check that would have caught it), with a neutralised form, and 2f's calibration run on those rows.

## 97. The controller does not guarantee a failure record at every batch entry's root (from lane/cases-3, D-456)

- **What.** The negotiation scorer (`tools/score_negotiation.py`) tells an infrastructure failure from a missing answer by four files at an entry's root: `FINAL_STATUS.json` (the analyser's), and `controller_failure.json`, `launch_recovery_failure.json` and `collection_failure.json` (the controller's). The controller writes `controller_failure.json` only when `execute()` raises, `launch_recovery_failure.json` only when the inventory read fails during recovery, and `collection_failure.json` only when the session's own collection raises, and all three in the SESSION folder, never in a batch entry's folder. A batch entry lost before its own collection (`collection_integrity.json` absent) has none of them, and `FINAL_STATUS.json` exists only where the analyser ran. So the scorer refuses such an entry ("no FINAL_STATUS.json") rather than scoring it, and that calls for opening 2.
- **Evidence.** `tools/ordinary_final_cloud.py`: the `save(...)` calls of those three files write `BASE`; `run_entry` writes `workload_return.json` and the collection files into the entry folder only on success. `tools/analyze_ordinary_final_run.py` `analyze_batch` reads only folders holding `collection_integrity.json`.
- **Why left.** A bound file, under the single re-seal of lane/tiers; the scorer refusing (not guessing) is the safe side meanwhile, and the cases plan states it as a limit (its section 7).
- **What would settle it.** The controller writing, for every batch entry it reached, an `entry_outcome.json` at the entry's root (completed, workload failed, lost before collection, never started) before the session's own collection, with a proof that each kind of loss leaves one; and the scorer reading it.

## 98. Nothing checks that the M2 test launch passed before `--image-layers` is sealed (lane/image checker, item 4)

- **What.** IMAGE-A says no launch uses the image before the M2 test launch passes (D-S109 item 4), but the sealer takes `--image-layers` (`tools/prepare_ordinary_final_run.py:962`) with no check of an M2 record, and the rule for when the image becomes the default is not written.
- **Evidence.** The sealer's `image_layer_fields` call (`:987`) depends only on the flags; no file records an M2 outcome.
- **Why left.** M2 has not run, so there is no record to read; the rule is held by the loop's procedure, not code.
- **What would settle it.** An M2 receipt the sealer reads (refusing `--image-layers` without a passing one, a proof with a neutralised form), and a written decision on the default.

## 99. The env layer is only partly checked again after it is bound (lane/image checker, item 6)

- **What.** The env layer is hashed file by file by `image_check` (or `image_recheck`), then bound; between that check and the workload nothing hashes it again, while the runner hashes the models again as always. A change on the mount in that window is not seen for the env.
- **Evidence.** `tools/ordinary_final_cloud.py`: after `image_bind`, `dependency_closure` (`pip check`) is the only step that reads the env, and it checks metadata, not bytes.
- **Why left.** The bind is read-only from the instance, so only another writer of the shared filesystem could change it; a second full hash costs another read of about 5.7 GB.
- **What would settle it.** A measured cost of hashing the bound env once more on the instance, and either that pass or a written acceptance of the window.

## 100. A MISMATCH layer raises no suspect flag or alarm in `image_receipt.json` (lane/image checker, item 7)

- **What.** A layer read MISMATCH is left for the operator and never replaced, but `image_receipt.json` carries only the state; there is no `suspect` field as `asset_copy_receipt.json` has, and nothing reaches FOR_SECKIN or the analyser.
- **Evidence.** `tools/ordinary_final_cloud.py`: `copy_receipt.update(state=...,suspect=copy_state=='MISMATCH')` for the copy; no counterpart in the image receipt.
- **Why left.** A bound file; the run itself is safe (the layer is not used), so the gap is in notice, not in the result.
- **What would settle it.** A `suspect` list in the image receipt and an analyser row naming each MISMATCH layer, with a proof.

## 101. `image_layer_plan.RECORD` resolves to the current checkout, not the main checkout's private folder (lane/image checker, item 8)

- **What.** `tools/image_layer_plan.py:21` sets `RECORD = ROOT / 'docs/loop/private/image_layers.jsonl'`, so a plan or record call from a lane worktree reads and writes that worktree's private folder, not the main checkout's (D-412 item 2's rule for shared records).
- **Evidence.** The constant, used as the default of `plan`, `record_run` and both `--record` flags (`:43`, `:61`, `:98`, `:101`).
- **Why left.** Not a one-line change: the default is bound at import into four places, and `instance_reaper.main_private` calls git, so it must be resolved lazily (a `None` default resolved at call time), with a proof from a worktree.
- **What would settle it.** `record=None` resolved by `instance_reaper.main_private() / 'image_layers.jsonl'` at call time, and a check run from a second worktree that lands in the main checkout's folder.

## 102. The image's storage cost and start-time saving are not yet in evidence (lane/image checker, item 9)

- **What.** What the layers cost on `shimmer-filesystem` per month and how many minutes they save at launch are claimed from the M1 rates, not measured on a launch that used them.
- **Evidence.** `image_measure.json` holds read rates only; no launch has bound the layers.
- **Why left.** It belongs to the page lane, which reports cost and timing.
- **What would settle it.** The page lane's rows from M2: layer bytes on the filesystem against its billed size, and `image_check` plus `image_bind` minutes against the asset path's.

## 103. Two rules have one-way proofs only (lane/image checker, item 10)

- **What.** That an UNSEALED env layer is never bound, and that a build is refused for lack of room, are each proven by one test with no neutralised form in `IMAGE_NEUTRALIZATIONS`.
- **Evidence.** `test_image_missing_layers_take_the_asset_path_then_build_and_check_again` asserts `env == 'local'` for an UNSEALED env; `test_image_no_room_on_the_filesystem_refuses_the_build_never_the_run` asserts no build; neither has a mutant.
- **Why left.** Out of the fixes this pass was given; both behaviours hold today.
- **What would settle it.** A mutant binding an UNSEALED env (`bind_targets` admitting it) and one ignoring `room['enough']`, each failing its test, added to `IMAGE_NEUTRALIZATIONS`.

## 104. Console-script shebangs in the env layer name its build path (lane/image checker, item 11)

- **What.** The env is built at `<mount>/image/env/.build-<key>` and renamed; pip writes that path into every console script's shebang (and `pyvenv.cfg` records the build command), and the layer is then bound at `<run root>/venv`, where the shebangs point at a directory that no longer exists.
- **Evidence.** `tools/image_layers.py` `build_env` and `env_commands`; the controller calls only `venv/bin/python -m ...`, so no shipped step runs a console script, but anything that does (`venv/bin/pip`, a tool's entry point) fails with no interpreter.
- **Why left.** No step of the run starts a console script today, and rewriting shebangs changes the env's bytes, so its sealed record.
- **What would settle it.** A measured list of the console scripts any run step starts (none known), and either a rule that only `python -m` is used, held by a check, or a build at a path equal to the bind target.

## 105. Two real-shell launcher tests fail in the controller gate on this laptop (lane/image, 11 November 2026)

- **What.** The controller gate at 1c76f8e0 ran 183 tests with 2 failures, both in `tools/ordinary_final_launcher_checks.py`, which drive the real `shimmer.sh`. (1) `test_the_real_menu_starts_from_the_project_archive_the_sealer_builds`: the menu exits 1 before its first prompt with "Python required >=3.12,<3.13; no compatible executable", having looked only at `.venv/Scripts/python.exe` in the sealed project. (2) `test_the_real_menu_runs_a_review_then_a_draft_from_the_map`: it failed in the full run with `launcher_network_denial_incomplete`.
- **Evidence.** The receipt `controller_validation.json` and `controller_tests.log` of that run (main checkout's `.venv`, Python 3.12.9, detached). Test 1 also fails on a clean worktree at 748a87d9, under the same `.venv` and earlier under Anaconda's 3.12, so it is independent of the image change. Its effect proof fails for the same reason. Test 2 passes when run alone, both at 1c76f8e0 and at 748a87d9.
- **Why left.** Neither failure touches the image layers. The cause of 1 is how the launcher finds its Python on Windows, and the cause of 2 is not yet known; both are outside this lane's task.
- **What would settle it.** (1) A trace of `shimmer.sh`'s Python discovery against `tools/runtime_contract.py` on Windows, fixed or declared Linux-only with a recorded skip on Windows, and the test passing on a clean checkout. (2) Several full gate runs with memory and the launcher's `evidence/launcher/network/` logs kept, to show which Python child left no denial record; a fix only once the cause is read.

## 106. The general cloud path's sealer refuses requirements.txt since transformers is pinned 4.51.3 (lane/gate-pins, 12 November 2026)

- **What.** `tools/prepare_cloud_run.py` `prepare`, step `dependency_pins_match_completed_baseline` (lines 417 to 424), requires every `requirements.txt` pin in `tools/cloud_run/runtime.lock` and that lock to equal `output/a100_smoke_20260914/collected/runtime_frozen.txt`. Both say transformers 4.52.3. lane/gate-pins moved `requirements.txt` to 4.51.3 (what the laptop, the ordinary final runtime lock `docs/fix/ordinary_final_cloud_run/runtime.candidate.lock` and `config/final_models.json` carry), so that step now refuses with "runtime pins differ from source requirements".
- **Evidence.** No gate check names `prepare_cloud_run` or `cloud_run_checks` (`scripts/verify_session1.py`), and loop launches seal through `tools/prepare_ordinary_final_run.py`, which imports only `git`, `make_source`, `pins`, `validate_wheels` and `gate_check_file` from it. The one caller on real files is `tools/cloud_run_checks.py` `mocked_prepare` (not a gate check). Run at 4de956ec and at the loop tip a9f4aaff in worktrees (CUDA_VISIBLE_DEVICES=-1): the same 93 tests and the same two red (`test_full_bundle_reproducible_and_readiness_last`, `test_preparation_refuses_existing_evidence`, red since S5, docs/loop/DECISIONS.md line 758). In a worktree the step already refused before (FileNotFoundError: `output/` is untracked); it now refuses on the pin. The general path also refuses every launch while a loop ledger is open.
- **Why left.** Moving `tools/cloud_run/runtime.lock` to 4.51.3 would break its own second requirement (the completed A100 baseline records 4.52.3) and needs a wheelhouse for that lock; the path is unused during the loop.
- **What would settle it.** A decision to retire the general path's sealer, or to point its requirement step at the lock it really installs and re-baseline it with its wheels, held by `cloud_run_checks` on the main checkout.

## 107. A refused last-span re-ask of a split two-span request has no second retry (lane/retry-span-fix, 15 November 2026)

- **What.** `scripts/semantic_waves.py` `retry_plan`: a refused or truncated two-span request is split into one call per span (`split_to_single_spans`). When the split's last one-span call is refused in its turn, nothing asks it again with the span before it: `changed_input_retry` makes one changed-input retry per failed partition, by design, so that span stays unextracted and the document semantically incomplete.
- **Evidence.** The 15 November quick read's records (D-634): one two-span request (spans 3 and 4 of a document's 4) hit the output cap, was split by `split_to_single_spans`, and the split's last-span call (span 4) was refused, not truncated; no further retry exists for it. Beside it, the 5 ContraDoc `with_previous_span` re-asks that failed on the narrowed decoding ownership (fixed on lane/retry-span-fix, `post_only_kept`).
- **Why left.** One retry per partition is the declared rule (D-061, D-577: a second same-path retry could loop and each re-ask is a paid call); the lead's brief named it as a note, not a fix.
- **What would settle it.** A count over the next quick read's records of split calls whose own last span was refused, and a decision whether a split's refused last span may take the `with_previous_span` re-ask once more (still at most two spans per request).

## 108. The checker's item 8 on the seal request route (the guard-equality proof) is not built (lane/route-s-instance-assets, 16 November 2026)

- **What.** The checker's findings on 5e9791a2 (D-667) asked, as item 8, for a proof of the guard equality on the seal request route; the lead marked it as not this lane's, to be added only if cheap.
- **Evidence.** Items 1 to 7, 9 to 13 and 15 are fixed on lane/route-s-instance-assets with executed proofs and neutralisations (`tools/seal_route_checks.py`, `tools/ordinary_final_record_checks.py`); item 14 (the missing decision entries) comes with the merge.
- **Why left.** It was not cheap inside the window before the D-678 route gate launch, and the must-fix items came first.
- **What would settle it.** The proof the checker described, executed on fixtures with a neutralisation that breaks it, added to `tools/seal_route_checks.py`.

## 109. The route gate's reds 174 and 340 are fixed but not yet proven on a gate part (lane/route-merge-1116, 16 November 2026)

- What. The route gate (D-678) at d57b6227 passed b1 (known reds only) and failed b2 on two new reds, both from the branch. 174: four prose lines of the vLLM lane (scripts/vllm_route.py, scripts/vllm_server_checks.py, from be9cfd30) used the declared stem `penalt*` as an English word. 340: `ordinary_final_live.bound_controller_files()` still split the sealer's source on the old inline control list, which 6d4af314 replaced by `CONTROL_FILES`, so its proof raised IndexError.
- Evidence. b2's evidence/gate/summary.json, results.jsonl and verify.log (route gate run folder, 13:14); the fixes in ebca99b3 (the prose names `repetition_penalty`; the reader takes the `CONTROL_FILES` tuple), the 340 test passing locally on the fix.
- Why left. A gate run needs a new request and seal job on the fix commit; the operator deferred it to after the loop restart.
- What would settle it. A gate part on ebca99b3 (or later) with `--gate-checks 174,340`, both PASS, through a new seal request (about 0.9 USD).

## 110. The seal request route starts work before refusing a ledger the reaper does not read (lane/route-merge-1116, 16 November 2026)

- What. The route gate's first seal launch (11:18) refused before renting, at 0 USD, "The launch ledger is not one the reaper reads": the worktree had no docs/loop/private junction (L-18's third item). The refusal came from the guard, after the wrapper had begun.
- Evidence. The launcher's 11:18 refusal; the junction made at 11:29, after which the guard passed.
- Why left. Not needed for that gate once the junction was made.
- What would settle it. `seal_route_driver.py request` and the route's launcher refuse before anything is written or started detached when the checkout's docs/loop/private is not the main checkout's private folder (the guard's own resolution), with an executed proof and a neutralisation.

## 111. A route launch from a CRLF checkout refuses only at admission, and the admission drops its children's output (lane/route-merge-1116, 16 November 2026)

- What. The route gate's first admission (11:58) refused "ordinary_final_bound_reverify.py refused G1115_B1" with no reason: admit runs the reverify and preflight children with capture_output and discards their output. The cause was a CRLF worktree (the machine's global core.autocrlf=true): the bundles sealed on the instance from git objects hash LF controller files, so all 14 controller hashes differed, each matching once read as LF.
- Evidence. The refused admission kept as route_gate\admitted.refused; the hash comparison against the worktree. On this machine `git -c core.autocrlf=false checkout-index -f` left the files CRLF; writing each tracked file's blob bytes where the disk copy differed by CRLF only (2611 files, 0 other differences) fixed it, and the second admission admitted 2 of 2. Under the global autocrlf=true plain `git status` then lists those files as modified though `git diff HEAD` is empty, so a clean check reads content.
- Why left. Found during the gate; the rule "an LF worktree for every route launch" (beside L-18) was applied by hand.
- What would settle it. admit appends each child's last lines to the staging gate_log and to the raised error; the route's request command or launcher refuses early on a CRLF controller file in the checkout; route worktrees are made with core.autocrlf=false at worktree level. Each with a proof and a neutralisation.

## 112. Back-to-back route part launches collide on the ledger lock (lane/route-merge-1116, 16 November 2026)

- What. b2's first launch (12:34) refused at 0 USD, "Another launch holds the ledger lock", because b1's launch still held it; b2 relaunched at 12:38:29 once the lock was free (the refused folder kept as run_b2.refused_1).
- Evidence. The two ledger launch lines (12:36:20 and 12:38:29) and the refused folder.
- Why left. Relaunched by hand during the gate.
- What would settle it. The route's launcher waits, bounded, for the previous part's ledger launch line or a free lock before starting the next part, and refuses when the wait passes.

## 113. A fresh worktree lacks the untracked frozen model files a seal request names (lane/route-merge-1116, 16 November 2026)

- What. The route gate's first request write refused under L-18, "A frozen model file is missing": the frozen adapter files are untracked, so a new worktree has none of them. The 7 files were hard-linked from the main checkout by hand, each digest-checked against config/final_models.json.
- Evidence. The 10:59 refusal; the 11:02 write that followed.
- Why left. Linked by hand for the gate.
- What would settle it. The request command's refusal names the main checkout's copies as the source to link (or links them itself after the digest check), with a proof.

## 114. AM-1 and AM-2 are not yet in the negotiation benchmark's scorer (lane/neg-rescore, 16 November 2026)

- **What.** The plan amendments (docs/loop/stages/NEG_PLAN_AMENDMENTS.md) bind both negotiation plans, but this lane built them only into the pilot's scorer, tools/score_neg_advisor.py. NEG_DRAFT_BENCH_PLAN.md and its scorer are not in this lane's tree.
- **Evidence.** No NEG_DRAFT_BENCH_PLAN.md under docs/ at f64f756d; the lane's brief named the advisor scorer only (D-693).
- **Why left.** Outside the lane's scope; the benchmark scorer is written on its own lane.
- **What would settle it.** The benchmark's scorer calls the same rules (agreement and at_bar for AM-1; held_red_line, red_line_outcome and red_line_part for AM-2), reused or imported, with their proofs, before any benchmark read. The lead renumbers this item at merge if 114 is taken.

## 115. The vLLM server is stopped, not put to sleep, when the card goes back (lane/vllm-yield, 16 November 2026)

- What. #297's fix shuts the server down before any transformers model loads and starts it again on the next routed call, so each change from a transformers model back to a routed agent costs one server start (A5: about 2 minutes cold, 30 seconds warm). vLLM's sleep mode would keep the engine and free its share, but it is unmeasured with bitsandbytes 4-bit and would add protocol operations. Separately, scripts/execution_topology_checks.py fails test_reference_ast_contract on this CRLF worktree with or without the change (seen on 96254d3b unchanged).
- Evidence. The run's vllm_server_yield telemetry events and the reply records' attention.server_start count the changes in a run; the fixture proofs in scripts/vllm_link_checks.py (CardHandback).
- Why left. The first development run shows how many changes a run makes; sleep mode only if their cost matters.
- What would settle it. The development run's vllm_server_yield events and start seconds; if the restarts cost more than a few minutes a run, a measured sleep-mode variant with its own proof. 
- Update (lead, 18 November 2026). Settled by the development run of 17 November (night-gpu-release-part2, one A10, two ContraDoc entries as a b3_only batch, 1.161 USD): tools/gpu_release_read.py on both entries' run folders (external/s05/NIGHT_gpu_release/gpu_release_read_both.json): bar met on all six lines; per entry 81 routed vLLM calls and 7 transformers calls, one server start (118.3 s), one hand-back (closed in at most 2.97 s), 3 loads all ended, 0 failures, exit 0; peak GPU memory 16,530 MiB. One restart of about 2 minutes per entry is below the few-minutes bar, so no sleep-mode variant is built. The second entry's evidence sits in the batch folder (batch/01_5395dcc657ee_B3), not in the session archive, which holds only the last entry. Closed.

## 116. safe_delete_checks' neutralised protected-root proof walks the whole main checkout (lane/shared-config, 16 November 2026)

- What. In tools/loop/safe_delete_checks.py, `proof_protected_root` neutralised (`PROTECTED = []`) calls `sd.check` on the real main checkout's docs/loop/private, output and external and on the main checkout itself, so `scan` walks every file there. Run on the laptop it held 234 MB and ran for minutes before it was stopped; the other proofs, run alone, passed neutralise, fail, restore, pass.
- Evidence. The lane's run of 16 November (stopped by hand); the four other proofs passed through a scratch runner.
- Why left. Not part of this lane's change (the shared-folder configuration); the proof's shape predates it.
- What would settle it. The proof builds a fixture main checkout (a folder with a `.git` folder, named through SHIMMER_MAIN_CHECKOUT, or PROTECTED patched to fixture roots), so neither leg reads the real tree.

## 117. The route's frozen model files still reach a fresh worktree by hand (lane/shared-config, 16 November 2026)

- What. Item 113's frozen adapter files are untracked files under docs/fix, read by `seal_route.frozen_files` from the running checkout only. With no hard link into the main checkout allowed (DELETE-SAFE-A), a fresh worktree needs them copied, digest-checked, before a request is written. The shared folders (ledger, records, wheelhouse) no longer need anything by hand.
- Evidence. tools/seal_route.py `frozen_files` reads `Path(root) / entry['path']`.
- Why left. seal_route.py is a bound controller file and the files are not one of the shared folders this lane was given; changing it is a separate re-seal decision.
- What would settle it. `frozen_files` falls back to the main checkout's copy through tools/loop/shared_paths.py when the checkout has none, the digest check unchanged, with a proof; renumbered 116 and 117 at the merge into lane/speed-lookback (115 was taken).

## 118. The table tool request is built and off; nothing of it is measured (lane/table-tool, 16 November 2026)

- **What.** D-681's table tool request (TABLE-TOOL-A; `scripts/table_tools.py`, `scripts/tool_registry.py`, `config/table_tools.json`, `tools/vet_table_tool.py`) runs only when JUDGE's contract declares `request_tools` under a ratified amendment (`docs/TABLE_TOOL_REQUEST_DELTA_DRAFT.md`, unratified). No run has made a request.
- **Evidence.** Checks 388 to 394 (`scripts/table_tool_checks.py`) on fixtures with a fixture judge; no model, no replay.
- **Why left.** The DELTA needs the operator's word, and the measurement needs a re-seal and a rented instance (D-681 item 5, order 87: no bare-model or cloud re-run).
- **What would settle it.** The lead applies the DELTA approved in advance (D-694 item 2) and re-vets the registry on the operator path (its shipped digests were written by the lane), then a replay of the cell step only on the SciTab quick subset (13 tables, 78 claims), both arms on one instance, within the per-step pre-approval (3 USD when written, 5 USD since D-708); the cell threshold (0.6, measured without tool results) re-measured on development items or reported as an indicator; the request's tokens and time per claim recorded; the replay arm passes the request's RESULTS through `doc_judge.render_choice`'s `tools` slot; renumbered 118 from 108 at the merge into lane/speed-lookback (108 to 117 were taken).

## 119. Table tool request calls are counted but not written in the run summary's sentences (lane/table-tool, 16 November 2026)

- **What.** `paired_review.judging_call_counts` counts a request apart (`request_calls`, written only when one was made, so a run without one is unchanged) and takes it out of `note_calls`, but `summary_generators` renders no sentence for it.
- **Why left.** A new summary sentence changes the reader's text and its localisation; with the request off no run has one.
- **What would settle it.** One sentence and its catalog line when the request is switched on, held by the honest-output checks; renumbered 119 from 109 at the merge into lane/speed-lookback (108 to 117 were taken).

## 120. The request grammar is proven character by character, not token by token (lane/table-tool, 16 November 2026)

- **What.** `contract_decoding.RequestGrammar` runs inside the unchanged `ContractProcessor` (`for_request` in `for_call`); checks 390, 391 and 393 prove the grammar's language and that the request call carries it, without torch.
- **Why left.** A token-level proof needs torch and a fixture tokenizer (as `contract_decoding_checks.py` has); the lane ran no torch-backed gate check.
- **What would settle it.** One case in `scripts/contract_decoding_checks.py` driving `ContractProcessor` with `RequestGrammar` on the fixture tokenizer, run in the Lambda gate; renumbered 120 from 110 at the merge into lane/speed-lookback (108 to 117 were taken).

## 121. The pin of `_paired_convention_review` does not match at the lane's base bcf8f712 (lane/table-tool, 16 November 2026)

- **What.** `execution_topology_checks` `test_reference_ast_contract` and `multi_round_checks` `test_pre_multi_round_pipeline_contract_is_unchanged` both fail on `_paired_convention_review` alone: the actual hash is `5d288e4b...`, the topology pin `cc00c91e...` (D-652 fix 4), the multi-round pin `d68c04e2...` (that file lacks the D-652 fix 4 amendment). The lane did not change the function; its own `_cell_claim_review` amendment is appended to both files and its pin matches.
- **Why left.** Not the lane's change; recording someone else's change needs its reason.
- **What would settle it.** The lead finds the commit that changed `_paired_convention_review` after D-652 fix 4 and appends one amendment to both files (and D-652 fix 4's to the multi-round file), as LOOP_UNDERSTANDING item 80 says; renumbered 121 from 111 at the merge into lane/speed-lookback (108 to 117 were taken).
- **Closed (2026-11-16, issue #290, lane/fix-290).** No commit changed the function after D-652 fix 4: hashed commit by commit on every branch under the unchanged `reference_tree`, fa24d228 (D-652 fix 4 itself) is the only change since D-570 and its own code gives `5d288e4b...`; the `cc00c91e...` its entry recorded is produced by no commit. One amendment is appended to each file: in the topology file a correction from `cc00c91e...` to `5d288e4b...`, in the multi-round file D-652 fix 4's own entry from `d68c04e2...` to `5d288e4b...`. Both tests pass alone.
- 23 Nov 2026: correction of FOR_SECKIN 16 Nov 02:47, which said the two tests above are sub-tests of checks 321 and 333. They are not: they live in scripts/multi_round_checks.py (check 261) and scripts/execution_topology_checks.py; checks 321 (doc_judge_checks) and 333 (auditor_roles_checks) name neither test. At freeze-f 261 and 321 pass; 333 fails with "0 failures, 1 errors" and no traceback, a separate cause not yet read (laptop pass, Linux fail since 12 Nov) (D-947).

## 122. The tool registry has no file guard, and a package tool's wheel is declared, not fetched (lane/table-tool, 16 November 2026)

- **What.** Boot refuses an entry whose vetting digest does not match, but an agent with config write access could edit an entry and re-run `tools/vet_table_tool.py`. A `source` package's `wheel_sha256` is checked for shape only; nothing installs or hashes a wheel.
- **Why left.** Both are operator questions in the design (section 4); no package tool exists.
- **What would settle it.** An INFRA-029-style guard on `config/table_tools.json`, and a registration step that installs the pinned wheel from a local wheelhouse and checks its hash before vetting; renumbered 122 from 112 at the merge into lane/speed-lookback (108 to 117 were taken).

## 123. The file system listing launch arms no watchdog process (lane/fs-listing, 16 November 2026)

- What. tools/loop/fs_listing.py ends its instance in its own finally block (termination requested until the provider lists it terminated, up to 15 minutes) and records a short ledger deadline (30 minutes by default) for tools/loop/instance_reaper.py; unlike the ordinary final controller it starts no separate watchdog process. If the laptop process dies mid-run and Seckin is logged off (the reaper runs only while he is logged on), nothing ends the instance until the reaper runs again. Separately, the listing of `du --max-depth=3` and the name patterns prints folder and file names, so a pattern naming a protected set (for example D-S56) shows that set's member names to that depth; the find for a pattern prints only the matching entry and, for a folder, its size and file count.
- Evidence. tools/loop/fs_listing.py `execute` and `terminate_confirmed`; check 395 (renumbered from 118 and 388 at the merge).
- Why left. A listing runs for minutes, the lead runs it attended, and reusing tools/cloud_run_watchdog.py would mean a run folder in its bound shape; the D-705 brief named the reaper deadline as the guard.
- What would settle it. Arm tools/cloud_run_watchdog.py against the listing's deadline if the listing is ever run unattended; the lead decides per pattern whether a protected set's names may be listed.

## 124. The .docx layers are read and recorded, but nothing reads them yet (lane/reader-docx, 16 November 2026)

- **What.** `text_extract.extract_layers` returns a .docx's tracked insertions and deletions with author and date, comments with their anchors, footnotes and endnotes, each apart; the run prints and writes only the layer record (counts). Issue #280 also asks that the negotiation advisor and the benchmark take the layers in; neither does.
- **Why left.** Outside the lane's scope (the reader and the record); putting comment text and author names on the document or into an artifact needs a consumer and a decision on how the sensitivity layer scrubs them.
- **What would settle it.** The advisor and the benchmark reading `extract_layers` where they read a document, with the redaction gate covering author names and comment text, each with its proof. Renumbered 124 from 123 at the merge into lane/speed-lookback (123 was taken).

## 125. A column with merged cells loses its per-value band checks too, and the refusal is in the pairing map only (lane/reader-docx, 16 November 2026)

- **What.** `paired_review.extract_fields` takes no figure from a column the merged-cell line names, so the band checks on that column's other cells are not made either. The `sum_over_merged_cells` refusal is written to the pairing map's `relation_refusals`; the run summary states only the merged-cell count in the layer record. A header spanning two columns gives both the same label, and the first column's figures are still read. `docs/INPUT_FORMAT.md` does not yet describe the merged-cell line.
- **Why left.** Refusing the whole column is the narrow safe reading (issue #281 gap 14: sums refused); reading each standing cell once is the 1.0 "full docx content" item; the input format guide is a frozen-before-seal draft the lead edits.
- **What would settle it.** A per-cell reading of merged cells (the value once, at its top-left position) with its own proof, and an INPUT_FORMAT section 2 line on the merged-cell note. Renumbered 125 from 124 at the merge into lane/speed-lookback (123 was taken).

## 126. Content controls, text boxes, nested tables, headers and footers are counted, not read (lane/reader-docx, 16 November 2026)

- **What.** `docx_layers` counts each and names it in the layer record's `lost`; none of their text reaches the main text. A tracked change inside a content control is counted in the change layers but its text is not in the main text.
- **Why left.** Their full reading is listed for 1.0 in issue #281 (item 14, "full docx content").
- **What would settle it.** The operator's word on 1.0, then each part read into the main text where Word shows it, with a proof per part. Renumbered 126 from 125 at the merge into lane/speed-lookback (123 was taken).

## 127. The reader's records reach only the run's own corpus load (lane/reader-pdf-html, 16 November 2026)

- **What.** `pipeline._load_corpus` notes every file in `reader_report` and `main` writes `audit/reader_layers.json`, but `adaptive_spawn._load_corpus` still skips an empty file without a word, the multi-round path loads its case documents and returns before the record is written, and the embedding store, the convention parser and the date cascade read files without surfacing a layer record (they still print the reader's WARN lines).
- **Why left.** Each is another caller with its own pinned or measured path; the scope was the run's review and context corpus.
- **What would settle it.** The same `reader_report.note` call in each, and the multi-round path writing the record before it returns, each with a fixture proof. Renumbered 127 from 123 at the merge into lane/speed-lookback (123 to 126 were taken).

## 128. HTML tables keep no spans, and a few HTML parts are not layers (lane/reader-pdf-html, 16 November 2026)

- **What.** `html_layers` does not expand `colspan` or `rowspan`, so a spanned row has fewer cells; a `|` inside a cell is kept and splits the column; a `<title>` is dropped when the body has an `<h1>`; HTML comments are not read as a layer; a change's date is kept as written (an editor's epoch number is not turned into a date); a heading inside a table cell is cell text.
- **Why left.** Each needs a choice about what the unit structure should hold (repeat a spanned cell or refuse the table, like #281 gap 14's merged cells for .docx).
- **What would settle it.** The gap 14 rule applied to HTML (sums over spanned cells refused, spanned cells counted as a layer), and a comments layer with a fixture. Renumbered 128 from 124 at the merge into lane/speed-lookback (123 to 126 were taken).

## 129. A PDF highlight's words, scans and layout are not recovered (lane/reader-pdf-html, 16 November 2026)

- **What.** A highlight, underline, strike-out or squiggle is read with its note and author, but the words it covers are recorded as lost (`highlighted passages`): pypdf gives the marked area (`/QuadPoints`), not its words. No OCR is run, so a scan is an empty input. A reply to an annotation (`/IRT`) counts as one more annotation. PDF headings and tables are not recovered (#281 lists PDF layout recovery for v1.1).
- **Why left.** Each needs positioned text extraction or an OCR model, which is a dependency and a measurement.
- **What would settle it.** Positioned extraction (pypdf's visitor) matched against `/QuadPoints` on fixture PDFs, and the operator's word on OCR and on PDF layout recovery. Renumbered 129 from 125 at the merge into lane/speed-lookback (123 to 126 were taken).

## 130. The replacement-character share is not measured, and beautifulsoup4 is no longer read (lane/reader-pdf-html, 16 November 2026)

- **What.** `config/document_reader.json` declares 0.001 as a starting value, measured against no corpus. `text_extract` no longer imports beautifulsoup4 (HTML is read with the standard library), but `requirements.txt` and `scripts/preflight.py` still install it.
- **Why left.** The share is the operator's to set; dropping a pinned dependency touches the container files and the preflight.
- **What would settle it.** The share of U+FFFD measured over the shipped corpora read as UTF-8 (all should be 0), and the operator's word on removing beautifulsoup4. Renumbered 130 from 126 at the merge into lane/speed-lookback (123 to 126 were taken).

## 131. The negotiation advisor and benchmark do not take the PDF and HTML layers in (lane/reader-pdf-html, 16 November 2026)

- **What.** `pdf_layers.Reading.items` and `html_layers.Reading.items` hold each annotation and change with its author and date, but nothing downstream reads them; only the record's counts reach the run. #280's done-when names the advisor reading the layers.
- **Why left.** The advisor's input is shared with lane/reader-docx's layers; one consumer for every format is the lead's merge step.
- **What would settle it.** After both reader lanes merge, one `text_extract` call that returns the layers for a path, read by the advisor and the benchmark, with a fixture case carrying a deletion and an annotation. Renumbered 131 from 127 at the merge into lane/speed-lookback (123 to 126 were taken).

## 132. The run summary lists each layer record twice, in two forms (merge of lane/reader-docx and lane/reader-pdf-html, 16 November 2026)

- **What.** lane/reader-docx writes each document's record under `## Layers read` (`document_layers.summary_lines`, from the loaded documents, read layers without authors at 0) and lane/reader-pdf-html under `## What the reader read` (`reader_report.summary_lines`, from `audit/reader_layers.json`, through `document_layers.reader_lines`, authors always shown, a format line and one line per lost layer). Both proofs (checks 404 and 408) pin their own section, so the merge kept both. The text-file record is now the reader's own (`format` "text" for .md too), so check 404's printed header for plain.md reads `(text)`.
- **Why left.** Choosing one section changes what one lane's proof states; that is a product decision, not a merge step.
- **What would settle it.** One section and one line form for the record, both proofs moved to it, and the localization patterns of the other removed.

## 133. #281 gaps 8 to 10: what the lane built and did not (lane/audit-redaction-neg, 16 November 2026)

- **What.** (a) Gap 8 reads option labels in English only (`Option N`, `Alt N`, `Alternative N`); other languages' labels are #281's D-668 list. (b) Gap 9 checks an operator rule's listed strings absent after apply; it does not add them to what is scrubbed, so a listed string the redactor missed BLOCKS the document instead of being removed. (c) Gap 10's "intent unknown" fires for every convention no pattern reads while the ensemble cannot run, ordinary review rules included, since no language is detected (that would be a word table). (d) The pre-run hard stop in `pipeline.main` (no operator rule in force) prints the compile warnings but not the intent-unknown list; `main` is pinned, so the stop is unchanged (the stage's own no-rule path carries the list in its escalation detail). (e) Gap 5 (AM-2) was already built at daead5a0 in tools/score_neg_advisor.py with neg_advisor_checks test_37; the benchmark scorer's copy is item 114.
- **Why left.** (a) and (b) change behaviour beyond adding a check; (c) is the honest state while the ensemble is down; (d) needs a pinned-function amendment.
- **What would settle it.** (a) the language list of D-668; (b) an operator word on scrubbing listed strings; (d) a `main` amendment printing `intent_unknown` in the stop line. The gate checks that load the embedding model (41, 43, 45 to 47, 49 to 51, 240 to 243, 258, 320) were not run on the laptop (RAM rule of 16 November 19:27) and run in the lead's Lambda gate. Renumbered 133 from 123 at the merge into lane/speed-lookback.

## 134. The 16 November part set has no cosine-step prompts file in place of the lost G1 (lane/leakage-parts, 16 November 2026)

- What. The part set `parts_2026-11-16` (`gate_set.PART_PATHS_2026_11_16`, issue #301) is declared and proven on fixtures, but LEAKAGE_PROTOCOL.md step 2 needs a document-against-prompt distribution, and its prompts file (external/s05/G1/g1_prompts.json) was lost on 16 November. `gate_set.COSINE_STEP_PROMPTS` declares none for the new set, so `gate_leakage.py cosine-step --part-set parts_2026-11-16` is refused by name before anything is read, and a check on new-set fingerprints is refused without a step 2 record of the same set. Nothing of a real fingerprint was built or counted. The development folder names of the new set are declared from the protocol's list of what was lost, not from a listing of external/s05: a surviving folder left out would make `uncovered` refuse the first real `--count`, and a declared folder that is gone is simply never given.
- Evidence. scripts/gate_set_checks.py proofs "part sets: ..." (check 325); GATE_SET.md section 9's dated addition.
- Why left. The brief said not to build the prompts file; building it needs development documents wrapped in B1's prompt, which is development data work for the lead.
- What would settle it. Write B1's fixed prompt around the ContraDoc development documents through benchmark/baselines/bare_model.py (the same wrapping G1's prompts gave, ids pairing each prompt with its document as `document_id`, with an items file mapping them to `source_document_id`), record its digest, declare its path in `gate_set.COSINE_STEP_PROMPTS["parts_2026-11-16"]` in one commit with the file's provenance, then run `fingerprint --count --part-set parts_2026-11-16` first and the cosine step on the GPU or the EMBED-ROUTE-A route. Renumbered 134 from 124 at the merge into lane/speed-lookback.

## 135. A number whose form leaves its mark undecided is still read by a shipped declaration (lane/audit-numbers-dates, 16 November 2026)

- **What.** READING-A (issue #281 gap 3) reads `1,250` or `1.250` (one mark before exactly three digits, a lead of one to three digits) by the unit's or rule's own numbers when they decide the marks, and otherwise by `config/number_reading.json`, shipped as the reading the review always made (a comma groups, a point ends the whole part). Such a number in a text with no deciding number is therefore still read one way, not refused. The evidence is taken from the same unit (or the same rule), not the whole document, so a unit with only `1.250` in a document whose other units write `1.254.000` reads 1.25.
- **Why left.** Refusing every undecided number refuses the shipped corpora's own figures (`$10,000 to $15,000` in the negotiation mandate, the offers' `5,000` and `7,000`); the locale declaration that would replace the shipped value is proposed for v1.1 in #281 and waits for the operator. Document-wide evidence would make the paired path and the earlier-version path (`pipeline._prior_comparison`, pinned) read one figure two ways.
- **What would settle it.** The operator's locale declaration (or `undecided_single_mark` set to anything else, which refuses); then a measurement on the twelve corpus documents of how many undecided numbers each declaration refuses, and whether document-wide evidence changes any figure on either path. Renumbered 135 from 123 at the merge into lane/speed-lookback.

## 136. Date forms are found by shape, and only on units a duration rule is checked on (lane/audit-numbers-dates, 16 November 2026)

- **What.** `paired_review.other_date_forms` finds three numbers joined by one repeated mark, a day and a four-digit year on either side of a word, and an ISO date and time with a zone. A month written before a year with no day (`March 2026`), a two-digit year after a word, an ordinal suffix, or an ISO time with a zone that the ISO reader does read (`2026-03-01 09:30+03:00`, read as 09:30 with the zone dropped) are not found. The `date_form_not_read` row is written only on a unit where a rule with a duration bound is checked, so a document with no such rule says nothing about its dates; and a number run inside a written date (`15.03.2026`) is refused as a figure and not listed, so a label line holding one keeps no figure.
- **Why left.** Reading more forms, and their day-month order, is the 1.0 item of #281 (more date forms and a locale declaration) and waits for the operator; listing dates no rule asks about would add rows no reader acts on.
- **What would settle it.** The operator's word on the 1.0 date forms; then the zoned-time case read or refused explicitly, with a fixture per form. Renumbered 136 from 124 at the merge into lane/speed-lookback.

## 137. A rule band with a third number is refused even when the third is plainly not a bound (lane/audit-numbers-dates, 16 November 2026)

- **What.** READING-A (gap 15) refuses a rule band when the rule's text holds any third figure: `In year 2 the share must sit inside 40% to 45%` gives `band_mixed_roles`, and a rule naming another rule by a numbered id or a date counts those numbers too. No shipped convention changed (measured on the corpora, dev cases and fixtures), but an operator rule written that way loses its band comparison, visibly.
- **Why left.** Which of three figures bound a band is the decision the issue says Python must not guess; telling a year or a cross-reference apart from a bound would read meaning from words (WORDS-A).
- **What would settle it.** A declared band in the rule heading (for example a `[band: low, high]` declaration) that the operator writes, so the prose is never read for it; needs a ratified DELTA. Renumbered 137 from 125 at the merge into lane/speed-lookback.

## 138. The speed plan's figures rest on one surviving reference launch, and 37 s an entry outside the pipeline is not split (lane/speed-prep, 16 November 2026)

- What. docs/loop/stages/SPEED_PLAN_V1.md reads its per-part split from refpair-a10 and refpair-a100 alone (three exposed entries each), the only launch folders with full timing evidence after the 16 November loss; the quick read's own timing folders are gone, so its figures are instance minutes from GATE_SCOREBOARD only. The same item's VERIFIER reply was 10 KB on one A10 run and 439 bytes on the A100, and the item took 589 s against 332 s on an earlier A10 run, so one run per item gives a direction, not a factor. Separately, about 37 s of every workload lies outside the pipeline (process start, imports, runtime verification, model hashing) and no record splits it.
- Evidence. tools/launch_time_split.py on external/s05/REFPAIR (check 445); D-633's stated limit; the telemetry summaries' pipeline_wall_seconds against batch_workload timing.
- Why left. Measuring needs Lambda launches (the plan's M0), and splitting the 37 s needs a timing line in tools/ordinary_final_run.py, a bound file changed only with a re-seal.
- What would settle it. M0 of the speed plan (each reference item twice on the frozen code) read with tools/launch_time_split.py; a timing line for the runner's start steps in the speed branch's re-seal (S2). Renumbered 138 from 124 at the merge into lane/speed-lookback.

## 139. A seal request's launch still refuses on any foreign ledger line since its read copy; hand copies refuse the admission (lane/seal-parallel, 16 November 2026)

- What. Standing order 99 is met at the seal job's admission (seal_route_driver.admission_stale_reason, loop_record_reason, budget_reason; checks 460 to 464): other instances' complete guarded loop records after the read copy no longer refuse it, while every bundle's sealed cap is held to the guard's decision on the current ledgers. Two places keep the strict rule. (1) The launch of a seal request (ordinary_final_bound_cloud.request_stale_refusal calls seal_route.stale_reason with no own lines) refuses when any line was appended to the budget ledger or R's ledger between writing the request and launching it, for example another launch's termination. (2) At the admission, a line the lead copies by hand from one ledger into the other (copied_from) has no intent before it in that ledger, so it refuses like any launch the guard did not record; a launch line written after the reaper closed its intent refuses as out of order.
- Evidence. tools/ordinary_final_bound_cloud.py request_stale_refusal; tools/seal_route.py stale_reason; tools/seal_parallel_checks.py case "a hand copy of a launch from another ledger".
- Why left. Both stale_reason and the bound wrapper are bound files (CONTROLLER-BINDING: CONTROL_FILES), so changing (1) invalidates every sealed bundle; the admission fix needed no bound change. Writing a request again is laptop-only, 0 USD and minutes. (2) is the safe side: a hand-copied or late line is not a record the admission can read the budget meaning of.
- Also left. tools/seal_route.py's module docstring still says the admission refuses when the ledger moved beyond the job's own launch lines; it is a bound file, so its text waits for the same re-seal.
- What would settle it. With the next planned re-seal: request_stale_refusal reads the same foreign-record rule (loop_record_reason moved into seal_route, the driver importing it), the budget question left to the admission, which sees those lines again and rechecks every bundle; proofs as in checks 460 to 464 on the request path.
## 140. Negotiation advisor round 1: what is left after the Python step (lane/neg-round1, 16 November 2026)

- What. On the 18 development headline items, the system's M1 rose from 0.149 to 0.419 through the Python step alone. M1m (the meaning part), M4 (0.006), M10 (0.109) and M7 (0.70 / 0.61) did not move. The system wrote an entry for only 32 of 179 proposals. Neither local arm ever answered `conflict`, and all their stances were `accept`. The system's drop share is 10.3 percent (20 ids written without `P-`).
- Evidence. docs/loop/stages/NEG_ROUND1.md sections 1 to 3, NEG_ITERATION_LOG.md; check 450.
- Why left. Coverage (the one-entry-per-proposal schema), the position-stance question and a fate forecast all need new model outputs (Lambda L1 to L3, not launched). Reading `17-1` as `P-17-1` is a prefix rule that ANSWER-FORM-A forbids. check 356's test_18i imports torch and was not run on the laptop. The advice allowance of 2,048 tokens is tight for 19 entries. Under the D-709 bar, M1 can pass on these items' class mix without one conflict found (0.637 with every positioned proposal `no_conflict`).
- What would settle it. L0 (the full gate on Lambda), then L1, L2 and L3 of NEG_ROUND1.md section 4, each read on development; the operator's word on the allowance and on a floor for M1m or the conflict class.
## 141. The spending limits are held per launch; a step of several launches and the reaper are not held to them (lane/budget-5-140, 16 November 2026)

- **What.** D-708's two figures (config/loop_spend_limits.json, SPEND-LIMITS-A) are applied by `loop_budget_guard.check` to each launch: its forecast against the 5 USD per-step pre-approval, and spend plus held caps plus its forecast against 140 USD from the 197 USD baseline. A step made of several launches (the final test's machines, a quick read's sessions) passes the per-step rule launch by launch even when their sum is above 5 USD; and the reaper still ends instances only at the ledger's hard stop (600 USD), not at the remaining limit (337 USD), so an instance that runs past its deadline beyond the overrun reserve (for example while the reaper's task does not run, Seckin logged off) can carry the spend past the limit.
- **Why left.** No record groups launches into one step, so the guard cannot sum them; making the reaper stop at the remaining limit would change a bound file's termination rule, which the operator did not ask for. The per-step figure is checked on the forecast, while the per-run cap may still reach 1.5 times it (IV.3).
- **What would settle it.** A step id sealed into each bundle of one step, with the guard summing the open and planned forecasts of that id; or the lead keeps summing a step's launches before it asks (D-692 item 7), as now. The seal route driver (`tools/seal_route_driver.py`) has no approval flag of its own; a seal request passes the sealer's `--step-approval-usd` and `--step-approval-source` in its argv.
## 142. The synthetic item pipeline: what the lane built and left (lane/neg-synth, 16 November 2026)

- **What.** (a) The cue check's rule, read literally from NEG_FINAL_ITEMS_METHOD.md section 2, compares the cue model's macro-F1 with the majority class's; that baseline gives every class but one an F1 of zero, so a cue-free fixture of four balanced fates is flagged (lower bound 0.12 against 0.10). The tool keeps the method's rule as the declared default and always writes a second flag against a label-permutation null. (b) tools/score_neg_advisor.py counts synthetic items but reports no separate synthetic row, which D-706 item 3 asks for. (c) Role V's labeller has no runner: the advisor's `validate` form is bound to Phi-4 (`validate-read` refuses other models), and the labeller must be Llama, Gemma or OLMo (D-706 item 1). (d) No CLAUDE.md or CLAUDE_REFERENCE.md line describes the pipeline; docs/loop/stages/NEG_SYNTH_PIPELINE.md does.
- **Evidence.** tools/neg_synth_checks.py (checks 455 to 459); `flag_majority` and `flag_permutation` in tools/neg_synth_cue.py; score_neg_advisor `handback`'s `synthetic` count.
- **Why left.** (a) Changing which flag rejects a batch changes the written method (the lane's brief: no rule changes). (b) and (c) touch the scorer and the bound runner forms, outside the lane's brief. (d) A new rule block is the lead's to write.
- **What would settle it.** (a) The lead's or operator's word on `screens.cue.baseline` in config/neg_synth.json (recommended: permutation). (b) A per-row split by `synthetic` in `score`. (c) A labelling form for a declared open-weight model of another family, its replies read back to the `compare_labels` input ({item: {POS id: {article, proposal, stance, red_line}}}), proven on fixtures before role V's Lambda move. (d) A NEG-SYNTH-A line, if the lead wants one.
## 143. The role exchange folders and negotiation sets are counted but not yet archived; the restore drill does not reach them (lane/backup-xfer-neg, 16 November 2026)

- What. backup_coverage.py now reports every part of the declared drive-only roots (roles/_xfer/<folder>, roles/N/<folder>, their loose files) and counts them irreplaceable, so until the lead archives them the coverage exits 1 on them. The first read (16 November 2026, about 21:00) found all 16 parts NOT COVERED: 12 under roles/_xfer (about 2.97 GB, 2,456 files) and 4 under roles/N (about 24.9 GB, 14,354 files, of which roles/N/work alone is about 23.9 GB), with 699 names excluded by declaration and never opened. roles/N/work is larger than one tar.gz on Drive comfortably holds beside the 4 GiB floor; whether it is archived whole, split, or partly declared regenerable is the operator's call. No real archive was run by this lane (no Drive writes). restore_drill.py does not pick a drive-only part, so no drill has restored one. The part names (the top-level folder names under _xfer and N) appear in the coverage lines, in backup_log.jsonl and in the archive file names on Drive; names inside a part never do, except in the manifest beside the archive on Drive. The key scan that leaves a file out reads its bytes in memory (nothing printed); backup_records' H5 name patterns are not applied to these parts, which never go to git.
- Evidence. config/backup_extra_roots.json; tools/loop/backup_coverage.py extra_roots, drive_only, public; tools/loop/drive_archive.py gather, left_counts, refuse_drive_inside_backup; tools/loop/backup_records.py snapshot; checks 465 and 466.
- Why left. The lane was told not to run a real archive. A drill of a drive-only part would print mismatching names unless its output is reduced to counts first.
- What would settle it. The lead runs `py -3.12 -X utf8 tools/loop/drive_archive.py --dry-run --all` and then archives each roles/ part, reads the coverage again (COVERED), and a counts-only restore drill for drive-only parts is built with its own proof.

## 144. Negotiation advisor, D-711 to D-713: built and proven on fixtures, not yet run (lane/neg-round1, 16 November 2026)

- What. The basis split (D-711 item 1), record kinds with the per-kind report and the refused bar reading (items 2 and 3), the class floors (D-712), and the two methods reason_first and stepwise (D-713) are built and off by default. No new model output exists for any of them. The step-wise chain runs only through an injected ask: the replay pass cannot yet run a sequential chain. No set yet declares record kinds, so the bar cannot be read anywhere. The masked-party items are role N's (request S31). Before NEG_BAR.md's D-712 section was committed, one development re-read of the pilot's saved answers checked the floors' code on real rows; nothing was chosen on it, and it is logged (NEG_ITERATION_LOG.md look 2).
- Evidence. docs/loop/stages/NEG_ROUND1.md sections 5 and 6, NEG_BAR.md (65b77dbf), checks 466 to 468; check 356's test_18i (torch) still waits for the Lambda gate.
- Why left. Running the methods needs the re-seal batch (scripts/schema_decoding.py, benchmark/baselines/neg_advisor.py, neg_advisor_prompt.json) and Lambda steps S0 to M-step. The validation set and new development sets with both kinds do not exist yet.
- What would settle it. S0 (the chain in the replay pass), the re-seal, then M-plain, M-reason and M-step on two development sets of both kinds, each judged by D-713's adoption rule.
- **Settled (a), D-714 (Seckin 16 November 2026 20:54).** `screens.cue.baseline` is `permutation` in config/neg_synth.json; the majority-class figure and flag stay written beside it as information only (proof 459, `cue_baseline_declared_permutation_by_d714`).
- **Settled (b), (c), (d) and D-711, lane/neg-synth second pass (16 November 2026).** (b) `score_neg_advisor.report` reads real items alone as the headline (figures, cells, claims, bar; the power record through `is_headline`) and synthetic items apart under `synthetic` (check 474). (c) Role V's runner `tools/neg_synth_label.py`, OLMo declared in config/neg_synth.json `labeller` and read live (check 473). (d) NEG-SYNTH-A in CLAUDE.md and docs/CLAUDE_REFERENCE.md. D-711: every set holds complete-record and missing-notes items (check 472). **Still open:** the scorer's code digest changed, so a power record made before this commit (NEG_ADVISOR_POWER.json, NEG_ADVISOR_POWER_k3.json; the k=3 record already named an older digest than the merge base) is refused by `score` on this code: an opening is scored from the commit its record names, or a new record is made; and NEG_BAR.md's reading on both record kinds (D-711 item 3) is not wired into `bar`, which needs the bar's own text.

## 145. The sealed machine image was the inventory's first entry, whatever its region; three gate launches refused at the provider (lead, 16 November 2026)

- **Found.** 21:15 to 21:31, three seal-route launches for the 3daa1c3c gate stopped at `launch_instance` with "provider experiment request failed during transport", 0 USD, no instance. The sealer and the seal route take `provider['images'][0]`; image ids are per region and the inventory's order changed between 20:00 and 21:10, so the first lambda-stack-24-04 24.4.5-4040 entry became us-east-2's, while launches go to us-east-1. Gate 1 at 20:00 worked only because its first entry's id is also us-east-1's.
- **Fix.** lane/fix-image-region: one helper picks the image of the launch region for both sites, the controller refuses a region mismatch before the launch call, and the provider error names the HTTP status (digits only). Bound files change, so the re-seal already planned covers it.

## 146. D-652, D-656, D-663/D-672 and D-694 item 1: read-only tools built, every run planned and none run (lane/contradoc-d652, 16 November 2026)

- What. (a) INFRA-055's effect on ContraDoc is bounded from saved material only (0 of 22 recorded half A answers ok; 0 ABSTAIN in K0's quick read, so 0 of 40 labels can move under v2_primary from the code change alone); the instruction's effect needs a run, and G1 half A's ids file in git hashes to e460abea..., not the b082d594... recorded in D-239. (b) The judge's calibration step is built; D-656 (never calibrate on the pilot) and D-695 (the pilot is development now) conflict, kept on D-656's side; no replacement judge archive exists. (c) The output side's measurement is revised to 12 items in two sets; set 1's before pass is read from the saved pilot replies only if the model digests match. (d) The GPU-release run's third A5 bundle has an empty seal log on the laptop; its workload digests are on the instance file system. `tools/gpu_release_read.py`'s server-start count has no neutralised proof of its own.
- Evidence. docs/loop/stages/CONTRADOC_OK_EFFECT.md, NEG_JUDGE_CALIBRATION.md, PARSE_SWEEP_DEV_MEASUREMENT.md (revised), GPU_RELEASE_DEV_RUN.md; checks 485 to 488 (tools/lane_d652_checks.py).
- Why left. Every run needs the next re-seal on Lambda; the ContraDoc run's option (a) is above the 5 USD per-step line; the pilot-exclusion conflict is a ruling.
- What would settle it. The re-seal; then the GPU-release run (1.29 USD with the saving measures), the output side's run with the judge's decisions in it (2.24 USD), the ContraDoc run's option (b) (3.44 USD), each read by its tool; Seckin's ruling on the pilot exclusion.

## 147. Two cost figures, the no-internet sweep and the Lambda working store: what lane/ops-costs left (16 November 2026)

- What. (1) tools/loop/step_cost.py prices a step from a hand-written step file; nothing in the launch flow calls it yet, so FOR_SECKIN's two figures still depend on the lead writing the step file (the minutes per component come from the plan, not from the tool). The storage price is the operator-recorded 0.20 USD per GiB a month in filesystem_storage.json, because the provider inventory carries no file system price. (2) The sweep changed docs/GUIDE_EN.md, docs/GUIDE_TR.md, README.md and docs/THREAT_MODEL.md where Local was explained as "your own computer" or "this machine"; DECISIONS.md is append-only and was not edited (its D-694 item 3 already states the two rules). The console and the intake wizard say "Local, models on this machine" (scripts/ui/console.html, scripts/ui/localization_catalog.js, scripts/intake_wizard.py): accurate for the machine that runs the server, so left; the startup console proof pins the string. Check 503 reads only the twelve tracked docs/fix bundles, not the sealed bundles under the main checkout's external/s05, which are machine-local. The runner's reset of ambient SHIMMER_ variables on the instance (tools/ordinary_final_run.py, inline, a bound file) is not exercised by checks 502 or 503. (3) The working store move was not made (docs/loop/stages/LAMBDA_WORKING_STORE.md): no guarded send launch exists (fs_listing.py is listing-only), and backup_coverage.py does not read the file system itself.
- Evidence. Checks 500 to 504; tools/loop/step_cost.py, tools/loop/working_store.py, config/working_store.json, scripts/where_work_runs_checks.py; the dry-run plan of 16 November (16.80 GiB candidate, 20.72 GiB already on the store, 0.01 GiB kept local).
- Why left. Nothing was to be launched; a send launch is a new guarded loop launch with its own proofs, and wiring the estimator into the sealer or the route driver touches bound files (a re-seal).
- What would settle it. A guarded send launch in the manner of fs_listing.py (pinned tar-over-ssh into `<mount>/work/` under a .partial name, mv -n, hash check, termination in finally), used only for a part declared in lambda_reads after the planner's two figures; the route driver printing step_cost's two figures beside each request's forecast.
## 148. The two reasoning methods run on the replay pass only, and choice_read reads one candidate a pass (lane/reason-docreview, 16 November 2026)

- **What.** (a) D-713's methods (REASON-METHODS-A, benchmark/baselines/reasoning_methods.py) run where ContraDoc and SciTab are measured, doc_judge.run's choice form on the replay pass; the pipeline's own narrow questions (`_narrow_ask`, `cell_selection.call` and the pair step through `AgentWrapper.call_choice`) are not wired, so a method adopted on the development sets does not yet reach a review. (b) `choice_read.load` reads every choice row of a pass as one candidate and `pass_identity` admits only the base or a trained adapter, so a pass holding a method group cannot be read by name; the plan builds one prompts file per group and reads a method pass's half A rows with the base's reading. (c) The generated steps stop only on the model's own stop token or the allowance (96 tokens): `LocalBackend.generate` takes no stop string, so a rationale written on one line is followed by whatever the model writes next up to the cap, which Python discards but which is paid for in seconds. (d) The comparison step's answers and every step template are a first wording, not measured; the label step keeps the form's answers and classes. (e) Checks 466 and 467 take the numbers above 465 at this lane's base; a lane merged first may take them, and they are then renumbered at merge.
- **Evidence.** tools/reasoning_methods_checks.py (checks 475 and 476, a fake backend); docs/loop/stages/REASONING_METHODS_DOCREVIEW.md (the plan, its forecasts at the cap).
- **Why left.** (a) Wiring a method into the pipeline changes a review's calls and records and is the lead's decision after the adoption rule is read; D-713 says the methods apply before the next seal, and nothing is adopted yet. (b) choice_read.py holds C_BAR's read-once machinery for half B; widening its candidate kinds is a change to the bar's reader, outside this lane's brief. (c) A stop string would be a new decoding value at a generate site, which DECODING-A forbids typing in. (d) Changing a wording after a number is read is a new decision.
- **What would settle it.** (a) After an adoption: the method's chain behind `_narrow_ask`, one reply record per call, the step records in the run's audit folder, with its own check. (b) A `method` candidate kind in choice_read (no adapter, the group named) with its own proof, or the lead's word that the per-group prompts files are enough. Built by lane/replay-methods (18 November 2026, check 516): `--pass NAME=PROMPTS,RUN#GROUP`, `base` reading choice_direct and `reason_first` or `stepwise` the group declaring that method, bound to the base by question, each with its dropped-answer figure; read-a only (read-b still admits the base and the two trained mixes alone, and half B is never read here). (c) The pilot's share of generated steps at the allowance; if above half, a smaller allowance by decision. (d) The pilot's refusal counts by reason.

## 149. TABLE-AUTHORITY-A, D-642 (b) to (d), D-646 and D-670 on SciTab: built and proven on fixtures, no figure read yet (lane/tables-d642, 16 November 2026)

- What.
  - Built: the leaning rule, Python's figure sub-steps, cell-grounded verdicts under the table tool request, the detection_dev scoring with the figure without leanings beside it, and the SEM-TAB-FACTS NOT ENOUGH INFO builder.
  - None has produced a figure yet, for four reasons:
    - no `cell_claim` threshold is shipped;
    - the table tool request is off;
    - G1's keys were lost on 16 November;
    - the SEM-TAB part is not yet leakage-checked.
  - The builder counts 1,209 SEM-TAB dev and test claims (224 not enough info, 461 refutes, 524 supports) on 104 tables from 57 articles. SCITAB_NEI_SOURCES.md recorded 487 entailed where the builder counts 524. The gap is not explained.
- Evidence. docs/loop/stages/SCITAB_INSIDE.md (addendum of 16 November); docs/CLAUDE_REFERENCE.md#table-authority-a; checks 480 to 484.
- Why left.
  - Lane rules: 0 USD, no keys opened, no role B contact. The 2.5 USD half A run is the lead's.
  - "Must cite" is enforced only by lowering the verdict. The request prompt still allows NONE, because changing the prompt would change INFRA-056's measured request.
  - ContraDoc (D-670 item 2) needs Seckin's word.
- What would settle it.
  1. G1 is rebuilt and proven by `keys_sha256`. Then `tools/scitab_leaning_whatif.py --replies ... --key ...` reads the two figures side by side.
  2. Role B runs the leakage check of the `semtab` part against the SciTab gate and quick pools. Then `tools/scitab_nei_dev.py build --clearance` writes the items.
  3. The half A run under its plan: about 2.3 USD with vLLM and image layers, about 3.3 USD without.
  4. Seckin rules on whether the request prompt should require a citation.

## 150. Negotiation party structure, D-668 gaps 4 and 6, D-664 and D-666: built and proven on fixtures, not yet run on a set (lane/neg-structure, 16 November 2026)

- What. (a) The structure tag (Seckin 20:32) is computed and reported; no existing set has been read with it, and no set yet holds both record kinds and two structures, so no bar reading is possible anywhere. Whether the bar must also pass on each structure (not only be reported per structure) is not decided: the code reports it and reads the pass on the record kinds only. (b) Gap 4: party movement is computed from declared stances (key) and from the stances the step-wise chain checked (system); the plain and reason_first replies give no movement of their own, so for them only the approach-against-movement indicator is read; neither the prompt nor the reply schema asks for movement. (c) Gap 6: a coalition's members and on-behalf positions are read when the builder declares them; the frozen pilot and existing build files declare none, and nothing infers membership. A member's own position that contradicts its coalition is shown but not scored as an internal split. (d) D-664: only the source "from the document" exists; the operator-given source is the v1.1 task D-664 item 3 names. (e) D-666: the advisor takes the reader's layers in through the build file; placing each entry on its article is the set builder's (role N/S) work, and the replay pass has not yet rendered an item with layers.
- Evidence. tools/score_neg_advisor.py (structure_of, check_parties, credited, check_layers, structure_figures, neg_bar_reading, movement_report, cell_dimensions, CHECKER_HIDDEN), benchmark/baselines/neg_advisor.py (read_red_lines, red_line_source, layers_from_reader, party_movement, movement_map, party_text, layer_line, the step-wise movement), NEG_BAR.md (party structure section), NEG_ADVISOR_ROLE_BRIEF.md build fields; checks 490 to 494 (tools/neg_structure_checks.py).
- Why left. Running anything needs the re-seal batch (benchmark/baselines/neg_advisor.py is bound) and sets that do not exist yet; the per-structure pass rule is the operator's.
- What would settle it. The operator's word on the per-structure pass rule; role N/S builds development and validation sets that declare record kinds, coalition members where the record names them, and layers from the reader; the re-seal; then a development scoring read per structure.
- Update (records helper, 17 November 2026, order-103 check). The per-structure pass rule is settled: D-715 item 1 (the bar passes only on every held structure and overall), built in af4fd7eb; see item 153. What remains here is the sets, the re-seal and a development read per structure.

## 151. Reader gaps (D-668): what lane/reader-gaps built and left (16 November 2026)

- **What.** (a) Other English-only sentence splitters remain: `claim_classifier._split_sentences`, `adaptive_spawn._sentences`, `reference_builder._SENT_RE` (its sentence flag only) and `reference_tables._SENTENCE_END`; only `passage_pairs` (the passages every pair, contradiction and version-change step reads) uses `sentence_split`. (b) The synthetic adapter (`benchmark/adapters/synthetic/adapter.py` `_slug`) and `adapter_checks._slug` keep the ASCII slug; they equal `pairing_map._slug` for ASCII headings only, which every synthetic heading is. (c) `_norm_label` still drops words of two characters or fewer, so a two-ideograph label is still lost (its own RESIDUAL LIMIT); `_LABEL_LINE` does not take the fullwidth colon, so a `labelï¼švalue` line is no label line. (d) Marks off a Latin letter is a fold: two headings that differ only by accents share a slug (their ordinals still differ). Lowercasing is locale-free, so a Turkish dotted capital I lowercases to i plus a combining dot. (e) PDF layout: widths are estimated from the character count; bold or italic headings of body size, lists, footnotes, multi-line table cells, a table inside a column beside text, and a running line on one page only are not recovered (the last two kept as text, not counted); `pdf_layout` thresholds are starting values, never measured on a real PDF corpus (none is shipped). (f) Thai, Lao, Khmer, Myanmar and Tibetan stops have no name the rule reads, so their lines end only at the line or are refused when long; `LONGEST` is a form threshold, not measured on a corpus in those scripts. The `not_split` rows reach the pairing map row only, not `reviewed_document.md`.
- **Evidence.** checks 495 to 499 (scripts/reader_gaps_checks.py); the measurement on benchmark/ (1317 Markdown files: no non-ASCII heading, no id, label, slug or passage changed, longest passage below LONGEST, nothing refused).
- **Why left.** (a) Changing those splitters changes English output the lane was not asked to change (REF sentence flags, claim spans). (b) The adapter is staged and bound to its own sealed tree. (c) A script-aware length floor changes how every label is cut. (e), (f) Each needs measured PDFs or text in those scripts, and none is shipped. Showing `not_split` in `reviewed_document.md` touches the pinned renderer.
- **What would settle it.** (a) A decision to route the other splitters through `sentence_split`, measured on the corpora first. (c) A script-aware length floor with its own id-and-label measurement. (e), (f) Development PDFs and documents in those scripts, measured before any threshold changes. A `not_read_entries` row for `not_split` with the renderer's amendment.
## 152. The sealed image family and version are the provider's first listed entry's, not declared (lane/fix-image-region, 16 November 2026)

- What. `prepare_ordinary_final_run.region_image` now seals the launch region's image (the seal-route launches of 16 November refused at launch_instance were sealed with us-east-2's id for a us-east-1 launch), and the controller refuses a region mismatch before any launch call. The family, version and architecture are still those of the provider's first listed image, as before, only the region is chosen; nothing declares them. A fallback launch in another region (A10-first fallback, or a declared type offered only elsewhere) is now refused at launch with a clear reason instead of reaching the provider; before it worked only where that region happened to share the id.
- Evidence. external/s05/ROUTE_GATE_3daa1c3c and ROUTE_GATE_08e943ed inputs/provider_inventory.json; checks 505 and 506.
- Why left. Declaring the family and version (config) and sealing one image per candidate region are design choices for the operator; the urgent need was the us-east-1 launch.
- What would settle it. A declared image family and version in config, and either one sealed image per region the candidates may launch in or the candidates' regions restricted to the sealed image's.

## 153. D-715 items 1 and 2: the bar per structure and the named cells, built on fixtures (lane/neg-structure second task, 16 November 2026)

- What. (a) Item 1 settles item 150's open question: the bar now passes only on every held structure and overall. No set yet holds five headline items of two structures and both record kinds, so no bar reading is possible on any existing set; role N and role S must build to that minimum. The minimum is per structure, not per structure and record kind together; whether each structure must also hold both kinds is not decided. (b) Item 2: on the shipped cell-claim path (no table tool request) the judge decides from answer probabilities and writes no text, so `cells_named` is always empty there (`no_text`); a cell is named only with the request tool on, or under the document-review methods. Nothing reads the record yet; making a named cell mandatory is revisited after v1.0 (D-715 item 2).
- Evidence. tools/score_neg_advisor.py (MIN_ITEMS_PER_STRUCTURE, BAR_READ_ON, neg_bar_reading), scripts/cell_selection.py (named_cells), benchmark/baselines/reasoning_methods.py (named_cells, step_row), NEG_BAR.md (D-715 item 1 section); checks 507 to 509 (tools/d715_checks.py).
- Why left. Sets of that size do not exist yet; cell_selection.py and reasoning_methods.py reach a run only through the re-seal.
- What would settle it. The new development and validation sets built to five items a structure; the re-seal; a run whose pairing map carries `cells_named`.

## 154. D-716: role S's tools find the card folder from the set name; role S's own command table not updated (lane/synth-keys-default, 17 November 2026)

- What. (a) `shimmer-roles/S/ROLE_S.md` (outside the repository, the lead's file) still lists `draw --keys`, `coverage --keys`, `assemble --card`, `label-compare --keys` and `select --keys`; role S must use the `--set`/`--item` forms instead, or the permission check refuses the command again. (b) `tools/neg_synth.py` and `config/neg_synth.json` are two of the sampler's VERSION_FILES, so cards drawn after this change carry a new `sampler_sha256`; cards drawn before keep theirs (the sampling itself did not change; nothing compares the digest across cards). (c) Role S's code checkout must be updated to this commit before it uses the new forms.
- Evidence. tools/neg_synth.py (role_root, card_folder, card_path, _keys_dir), config/neg_synth.json `card_folder`; check 510 (tools/neg_synth_checks.py CardFolder).
- Why left. The role folder is the lead's; this lane edits the repository only.
- What would settle it. The lead updates ROLE_S.md's table and role S's checkout; role S's next session runs `coverage --set pilot_1` without a refusal.
- Update (lead, 17 November 2026 00:48). (a) and (c) done: ROLE_S.md's table lists the `--set`/`--item` forms with the full script path, role S's checkout is at 0e822027, and the S1 request carries resume note 2. Settles when role S's next session (morning, D-717) runs `coverage --set` without a refusal.

## 155. Three launch hazards met on the night of 16 to 17 November: a held workload with no targets file, a renamed launch record and a stale inventory (lead, 17 November 2026)

- What. (a) A night-run launcher checked its held workload folders against A5's sealed digests for `context/` and `conventions/` only, so the missing `_review_targets.json` was found by the sealer on the instance (0.45 USD seal job, nothing sealed) rather than by the laptop preflight. Nothing in `seal_route.write_request` or `request_error` checks a route S workload for its targets file before the job is launched. For try 2 the night launcher's preflight now checks the targets file's digest too (external/s05/NIGHT_gpu_release/launch.py EXPECTED_DIGESTS carries `_review_targets.json` for both entries); the route itself still does not. (b) Renaming a past seal job's record folder (`request.run`) made the guard's standing-order check refuse every launch ("launch record(s) cannot be read") until it was put back; one gate launch was lost to it at no cost. (c) A route request written from an inventory read before another job's instance ended is refused for that instance even after the provider has dropped it.
- Evidence. external/s05/NIGHT_gpu_release/README.txt (TRY 1, TRY 2); ex_seal_try1/evidence/seal_job_result.json; external/s05/ROUTE_GATE_90c3ed36/run_part_try1.
- Why left. Found during the night's runs; the fixes touch the seal route and the guard, bound files that force a re-seal.
- What would settle it. `request_error` refuses a route S workload without `_review_targets.json` (a check that fails without it); the standing-order check names the moved record and how to restore it; the request step re-reads the inventory when it is older than the last ledger termination.
- Update (lead, 17 November 2026 01:47). (d) A fourth, met at 01:36: `ordinary_final_bound_cloud.py --batch` with `--output-dir` is refused before the launch intent ("The first batch entry is the session bundle"), because the session bundle becomes the run-folder copy while the b3_only batch names the admitted bundle. 0 USD; the night launcher now runs a batch in place. Settle it by having run_folder map every batch entry to its run-folder copy, or by refusing the pair at argument parsing with a clear message.
- Update (lane, 18 November 2026). All four fixed in code, each proven by a gate check that fails with the fix neutralised (tools/launch_hazard_checks.py). (a) `seal_route.write_request` refuses a request whose `--workload` (folder or test archive) holds no `_review_targets.json` at its top before anything is written, and `request_error` refuses a written request whose workloads archive lacks it: check 511. (b) `standing_orders_check.image_launches` still refuses an unreadable launch record (order 1, unable) and now names it with its restore: a record folder moved or renamed is named with where it is now and the old name to move it back to; a launch.json with no epoch is to be restored from the backup: check 512. (c) `seal_route.write_request` reads the provider inventory again (the one reader, `console_cloud_inventory.inventory`) when its `observed_at` is older than the newest termination line of the main ledger, R's ledger or the budget's ledgers, writes the fresh reading where the job takes it, and refuses a fresh reading that is still older: check 513. (d) `ordinary_final_bound_cloud.py --bundle` with `--batch` and `--output-dir` is refused at argument parsing in one line (`batch_output_refusal`), chosen over mapping each entry to a run-folder copy because that would copy and consume every entry's sealed files in the run folder, while a batch already runs in place: check 514. The seal route, the wrapper and the standing-order check are bound files (CONTROLLER-BINDING): every bundle must be re-sealed. Settles when the lead merges the branch and re-seals.

- Review (vekil, 18 November 2026, before the merge). SERIOUS: check 512 proves a rename that lands between the folder walk and the read; the night's lasting refusal had another cause that no record shows (a finished rename is found under its new name), so (b) is not fully settled: rebuild that night's folder state as a fixture and show the refusal names the move-back. MINOR: a failed provider read in write_request reaches the caller unfiltered (refuse in one line like console_cloud_inventory); the inventory is re-read before the standing-order refusals and rewritten even when the request is refused later; the --workload=path form escapes the targets rule. Merged with these open (lead, D-723); issue #302.

## 156. Advisor passes fail the bound runner's B1 reply-count rule (lead, 18 November 2026)
- Found 2026-11-18 17:31 +0300: NIGHT_parse_sweep part "before" (a51124ba) completed 66 of 66 calls with every reply record back, but its run ended exit 2 with integrity reasons b1_reply_record_missing:before and b1_reply_record_count:before. The runner expects one reply record per prompt (25); the advisor pass writes one more per derived audit (41).
- Not fixed now: the rule is in bound runner code, so a fix forces a re-seal of every bundle. The replies are scoreable as saved (ANSWER-FORM-A reads them again). Fix with the next planned re-seal: count expected records from the pass's declared derived calls.

## 157. A seal admission refuses on a passing capacity gap, and admit.log hides the refusing step's words (lead, 18 November 2026)
- Found 2026-11-18 17:31 +0300: ROUTE_GATE_e21d4b53's admission at 16:53 was refused by ordinary_final_bound_preflight.py ("No declared instance type offered at its sealed rate; poll again later": the two sweep parts had taken the free A10s). admit.log said only "refused"; the words came from a hand rerun. Cost: about 20 minutes.
- Not fixed now (laptop-side, unbound): seal_route_driver.admit should write the refusing step's stdout and stderr tail to admit.log, and an admission should poll for capacity before it takes the ledger lock rather than refuse. For a lane with a check.
- Fixed 2026-11-18 (lane/admit-steps, check 521 proofs 6 and 7): a refusing step's last 20 lines of stdout and stderr, key-like strings masked, go to admit.log before the refusal; before the ledger lock the returned bundles' sealed manifests (read from the verified archive) are held to the free inventory read-only under their sealed type rule, every 120 s up to 60 minutes (config/admit_capacity_wait.json), and past the limit the admission refuses with the lock never taken. A capacity gap that opens between that reading and the preflight under the lock still refuses, now with its words in admit.log.

## 158. Conditional acceptance across rounds is not modelled on the negotiation side (lead, 18 November 2026)
- Found 2026-11-18 18:49 +0300 (D-748): Seckin's rule labels "could support X provided Y" in an intermediate round as conditional acceptance, carried forward only while Y holds. Neither the label schema nor the negotiation advisor, its scoring or the movement measures (NEGOTIATION-MEASURE-A, POSITION-GAPS-A) have a field or step for a condition and its later check.
- Not fixed tonight (Seckin: do not change the schema tonight). Next: a declared condition field in the label schema, Python carrying it forward by round from declared units, a later-round check that marks it met or unmet, and the advisor reading it; with checks.

## 159. A template launch folder under external/s05 carried a live chain.json (lead, 18 November 2026)
- Found 2026-11-18 20:28 +0300: external/s05/V_SYNLAB1_template/chain.json had every prerequisite met once the OLMo admission ran; the launch chain tried its request step at 20:01 and was refused only because the template has no build (its preflight). Role V drives its own copy by hand, so a launch from the template would have doubled the labelling seal. Renamed to chain.json.held_template_only.
- To fix: the launch chain should skip folders that declare themselves templates (a template marker in chain.json), with a proof; for the chain lane.
- Fixed 2026-11-18 (lane/admit-detached): a chain.json with top-level `"template": true` is never planned or launched (`launch_chain.is_template`, read by `chain_folders`); proof template_folder_skipped in check 517. The held file can go back to chain.json once it carries the marker.
- Closed 2026-11-18 20:58 +0300 by 450d379a (merged 20aacd90): a chain.json with "template": true is never planned or launched (check 517 proof).

## 160. The command guard lets a PowerShell Set-Content -Path write into a role exchange folder it should refuse (lead, 18 November 2026)
- Found 2026-11-18 23:28 +0300 while testing the read-only allow on _xfer/lead_to_V (6150081c): the fixture case for the Write tool into _xfer/V_to_lead is refused, but a real `Set-Content -Path C:\...\_xfer\V_to_lead\guard_test.txt -Value x` ran. It left a 3-byte test file there; deleting it needs safe_delete and Seckin's yes. The guard's PowerShell write parsing misses -Path arguments.
- To fix: cover Set-Content, Out-File, Add-Content and redirection with -Path/-LiteralPath in the PowerShell parser, with a proof; for a code lane.
- Closed 2026-11-18 23:52 +0300 by 67d8b9a0: write positions (Set-Content and Add-Content -Path, Out-File, New-Item, Copy-Item and Move-Item destinations, [IO.File] writes, redirection, tee, mkdir) are checked; 50 write refusals and 25 allowed cases in command_guard_checks, PASS.

## 161. SciTab rerun table 80526d752106 returned exit 2 with semantic_incomplete: PROCESSOR delivered 1 of 3 calls (lead, 19 November 2026)
- Found 2026-11-19 03:47 +0300 in external/s05/DEV_scitab_rerun (shard E3, batch 02, code 2a090652): execution_integrity_passed false, pipeline_exit_code 0, single reason semantic_incomplete; its 4 claims were still scored (labels_argmax.json counts 1 semantic-incomplete document, none excluded). Not open item 156 (no b1_reply_record codes).
- Not fixed tonight: needs a look at the PROCESSOR partial delivery on that table (EXTRACTION-C owned_spans_per_request, PAIRING-A partial deliveries) before the next seal; the figure is reported with it included.

## 162. The SEM-TAB-FACTS adapter leaves three things open (lane/semtabfacts-adapter, 19 November 2026)
- Found 2026-11-19 15:56 +0300 while building benchmark/adapters/semtabfacts/adapter.py (D-798 item 4).
- (a) tools/scitab_nei_dev.py (D-642 (c), check 484) still converts SEM-TAB-FACTS into SciTab-shaped records that the SciTab adapter builds under the benchmark name `scitab`, and it skips an unknown type value silently. Under D-798 item 4 that path would mix the set into SciTab; it was not retired here. To settle: the lead decides whether D-798 item 4 replaces it (retire to scripts/archived/ with check 484) or it stays for D-642 alone.
- (b) benchmark/baselines/b1_prompt.json has no `semtabfacts` entry, so a B1 run or a cut-rule build (outside `--development`) of the set refuses. Not added: the file is read by sealed runs, so adding an entry is a re-seal question. To settle: add the entry (SciTab's text) with a re-seal when B1 on this set is planned.
- (c) The XML nesting (rows and statements inside their table, evidence inside a cell) is PROVISIONAL, from role B's element and attribute count only. To settle: role B's first freeze; a statement outside any table is refused and counted (`statement_outside_table`), so a wrong nesting shows in the counts.

## 163. The negotiation conflict fix leaves two causes open (lane/neg-conflict-fix, 19 November 2026)
- Found 2026-11-19 18:50 +0300 while tracing why the stepwise stance step never answers oppose (D-806; docs/loop/stages/NEG_CONFLICT_FIX_REPORT.md). The stance question was fixed behind a switch (C4 `conflict_question: compare`, check 651).
- (a) No negotiation item declares a persona red line (0 of 18 in the pilot prompts), so the chain's second route to a conflict (a crossed red line) is never asked. Not fixed: red lines come from the item build (D-664), a build and labelling question. To settle: role S and role V decide whether the fresh C4 sets declare red lines from the record before they are frozen.
- (b) The plain method's single constrained reply is near-constant accept / no_conflict (9 conflicts in 179); C4 does not touch it. To settle: only if the plain method is run again (D-752 says it is not).
- Update 2026-11-19 19:07 +0300 (lane/neg-round2-candidate, D-814 round 2): (a) has a model-side answer built behind its own switch, R2 `limit_read` (false as shipped, check 652, docs/loop/stages/NEG_ROUND2_CANDIDATE.md): the persona's own positions are read for limits and each read limit's crossing is asked, a second route beside the stance step. Declared red lines from the build stay the first source and are never read again; the build question for role S and role V is unchanged. Open until R2 is measured on its own fresh sets.

## 164. The lead's dedup fingerprint leaves out the large development folders (lane/syn-dedup-inputs, 19 November 2026)
- Found 2026-11-19 18:45 +0300 while building external/s05/SYN_DEDUP_LEAD (reference_lead.json, D-732 wave 1).
- Left out of its parts: external/s05/R2 (662 MB) and R_constraint (134 MB), and the run-evidence folders REFPAIR, ROUTE_GATE_174_340 and T253 (tens of GB of archives, gate_set PART_PATHS_2026_11_16 development part); J1 is no longer on disk. The laptop cannot read them at about 1.4 GiB free RAM (the fingerprint holds every run hash in memory).
- Not fixed: a fingerprint built on the instance itself (the texts read there, hashes and vectors returned) would cover them; a code lane with a proof. Until then the synthetic sets' deduplication states that it was not checked against these folders (docs/loop/stages/SYN_DEDUP_INPUTS_REPORT.md section 3).


## 165. The C4 measurement's preparation leaves five things open (lane/neg-c4-measure-prep, 19 November 2026)
- Found 2026-11-19 19:29 +0300 while preparing the C4 sets and launches (D-789, D-806; docs/loop/stages/NEG_C4_MEASURE_PREP.md). The number may need a renumber at merge: lane/syn-dedup-inputs also names an open item 163.
- (a) The label pass reads a sheets file only for a set name of the form `name_N` (benchmark/baselines/neg_synth_label_pass.py SET_NAME): `validation` and `validation_strata` do not match, so the D-798 validation set's labelling through build-pass is refused as named. Not changed: the pass is bound (re-seal). To settle: name the sheets by a matching alias in role V's launch folder, or widen the form with the next re-seal. The C4 sets' names match (check 644 proof 6).
- (b) The C4 sets are frozen as a dry run by role N (exact and 5-gram leakage, the set digest); the cosine rule runs in role B's deduplication against role N's embedded fingerprint. To settle: if the scorer refuses a dry-run freeze, role N stops with FREEZE_ROUTE and the embedded freeze takes one more rented-route step (freeze --export-records, embed, freeze --vectors).
- (c) `neg_synth_dedup.py within` counts pairs but does not name a pair's sets, so a C4 item near an earlier set's item is found only by comparing three pair counts (all, C4 only, earlier only); role B stops with CROSS. To settle: a `--against` form of `check` that takes candidates files as the reference, if CROSS ever fires.
- (d) The C4 start files check their prerequisite hand-backs with Python one-liners that role_start_check.py cannot evaluate (it reads `if [not] exist` guards only), so a PASS now does not mean the prerequisite is there; the precheck refuses at start time and writes `<tag>_precheck.txt`.
- (e) Role S's hand-on of kept synthetic sets to role N (`_xfer/S_to_N`, KEPT.json and the kept build folders) and role N's `score_neg_advisor.py build` on such a folder are new paths, untried on a real hand-on.

## 166. The short README leaves two references behind (lane/readme-short, 19 November 2026)
- Found 2026-11-19 21:39 +0300 while applying D-816 (docs/loop/stages/README_SHORT_REPORT.md).
- (a) The container image copies only README.md and docs/RUNTIME_REFERENCE.md, so the README's links to docs/RESULTS.md, METHOD.md, LIMITATIONS.md and INSTALL.md do not resolve inside the image. To settle: copy those pages in the image build, with the image hash re-checked (IMAGE-A).
- (b) The loop specification's testing rule (prompts/, Annex 11.11) still says no number is quoted publicly before three sealed tests. Not edited: operator job specs are his. To settle: Seckin's word on whether the spec text follows D-816.

## 167. A launch folder's watch.py reads a step's first ended record after a retry (SYNLAB2R, 19 November 2026)
- Found 2026-11-19 22:32 +0300: in V_SYNLAB2 the retried seal (22:02) was not watched, because `watch.py seal` returned at once on the first seal's ended record (18:27) still in the ledger; the role session stopped after step 3 and `launch.py status` showed the first seal's 0.258 USD beside the new run's phase.
- Not fixed in that folder (role V's copy). To settle: the watch and status of the launch-folder template read the newest run of a step (by launch time or run folder), with a fixture proof of a retried step; then every live launch folder copies it.

## 168. Role V's C4LAB settings deny its own _handoff files (V_C4LAB, 20 November 2026)
- Found 2026-11-20 02:47 +0300: session V_C4LAB finished (1360 of 1360 positions labelled, 2.021 USD) but could not write `_handoff/V_C4LAB_HEARTBEAT.txt` or `V_C4LAB_DONE.json`: its settings deny every write to `_handoff\`. The lead wrote `V_C4LAB_DONE.json` from the session result, marked as lead-written. S6's precheck reads `V_to_S/V_C4LAB_HANDBACK.json`, which role V did write, so nothing waits on it.
- The watcher of 167 bit here too: the label watcher outlived the one-hour call limit, so the session read `launch.py status` once more. That is allowed during a wait.
- To settle: the next V role settings draft allows writes to its own `_handoff/V_<TAG>_*` files (allow-listed per session), with role_start_check reporting the gap.

## 169. Earlier synthetic negotiation figures were measured before their deduplication (SYNDEDUP2, 20 November 2026)
- Found 2026-11-20 04:20 +0300: role B's SYNDEDUP2 (a37ccd7f, rented A10 vectors, 4414 rows) kept pilot_1 30 of 31, dev_1 57 of 65 (reference_N drops 7: exact 1, runs 7) and validation 49 of 53, 136 of 149 in all. The R1 and R2 negotiation figures on pilot_1 and dev_1 were measured on the undeduplicated sets.
- Not re-scored now. To settle: report the earlier synthetic figures again on the kept items only (counts already apart under NEG-SYNTH-A), beside the originals, once the C4 rule question is answered; the kept lists are with role S (B_to_S, file SHA-256 562f225a).

## 170. disk_sweep.py --dry-run stops after "index: 500 files read" (20 November 2026)
- Found 2026-11-20 06:25 +0300: the mechanism watchdog marked disk_sweep_dry_run overdue (last 18 Nov 14:52). Two dry runs (05:05 for 500 s, 06:15 for 590 s with --top 10) both printed "index: 500 files read" and nothing more until the timeout; no file was touched (dry run). The restore drill, overdue too, passed at 06:11 (git and Drive parts restored).
- Not traced now. To settle: find where the index stalls after its first progress line (a folder it walks slowly, a lock, or a read of a cloud-only file), fix with a fixture proof, and run the dry run again so the watchdog's overdue line clears.

## 171. A launch chain pass held its lock for over 50 minutes with no step launched (20 November 2026)
- Found 2026-11-20 10:07 to 10:40 +0300: the pass that began at 09:49 (pid 29012), right after the pass that launched NEG_c4_pilot's part, held `launch_chain.lock` with no child process and no trace line. It used CPU the whole time (about 1100 s CPU in 49 minutes). Meanwhile TABLE_TOOL_MEASURE_ON/OFF's requests and NEG_c4_validation's request sat ready, and the mechanism watchdog marked launch_chain overdue.
- The lead wrote the two table requests, their seals and admits and the validation request by hand, under the chain's own rule (status read right before each launch).
- Not traced now. Likely cause: the in-process archive_closure before a seal over 38-bundle folders (about 11 minutes per folder when run alone), possibly repeated per folder within one pass. To settle: time each stage of a pass (status read, closure, preflight) in the trace, move closure to a child process with its own timeout, and prove on a fixture that a slow closure never holds every other folder.

## 172. A local admit holds the budget ledger lock for its whole run, so a seal launched meanwhile is refused (20 November 2026)
- Found 2026-11-20 10:42 +0300: NEG_c4_validation's `launch.py seal` was refused with GuardRefusal "Another launch holds the ledger lock (... by pid 22044 (running))". pid 22044 was TABLE_TOOL_MEASURE_OFF's admit, a laptop-side admission with no instance, which held the lock for over 8 minutes.
- Handled: the lead relaunches the seal once the lock is gone (a background wait).
- To settle: decide whether an admit needs the ledger lock at all, or only for its ledger line; if only the line, take the lock for the append alone. Prove with a fixture that a seal and an admit can overlap.

## 173. safe_delete.py reports 0 hard-linked files on Windows, always (20 November 2026)
- Found 2026-11-20 12:00 +0300 by both deletion checkers (Opus and Fable): `tools/loop/safe_delete.py` lines 69 and 137 read `st_nlink` from `os.scandir` entries, which Windows returns as 0; `os.stat` on the same file returns 20 (the five frozen model files hard-linked into every gate worktree).
- Effect: report only. Deleting a hard link leaves the main checkout's copy, so no deletion was unsafe; but every dry run's "0 hard-linked files" was unverified on this laptop, and its freed-bytes total is overstated (about 141 MB per gate tree stays on disk).
- To settle: read the count with `os.stat(path, follow_symlinks=False)` per file, report linked files and the bytes that stay, and prove it with a fixture that makes a hard link.


## 174. Hand launches of later measurement parts do not check the previous part's exit codes (20 November 2026)
- Found: the table tool measurement's V2 parts were launched by hand while OFF V1 had four tables with exit 2. The chain would have held them (TABLE_TOOL_MEASURE_PLAN 5.4), but the hand path has no such check. The lead read the form check from request counters only (D-836).
- Not fixed in code now (alpha deadline, D-834). Practice until fixed: before any hand launch of part N+1, count `exit_code` in every `workload_return.json` of part N in both arms.
- Fix later: `launch.py <part>` refuses when an earlier part of either arm has a table with a non-zero exit code, unless a decision id is given.

## 175. Four SciTab validation tables end semantic_incomplete (exit 2) in the table tool measurement (20 November 2026)
- 1872a2acdac6 (both arms), 3fbb76b81239, 43ee685e8150 and 6643c8e64d5d (OFF V1). Their claims are labelled ABSTAIN (`s6_semantic_incomplete`).
- Not traced now (alpha deadline). Beta work: find why, before the measurement is repeated.
- 23 Nov 2026: cause traced from saved evidence (docs/loop/private/TABLE_TOOL_HALF_FINISHED_20261121.md, D-947). Four of five cases: the PROCESSOR instruction offers {"items":[],"status":"refused"} "if unable to complete" (scripts/compact_contracts.py:19) while compact_contracts.envelope refuses a refusal ("refusal is not acceptance", :41), so run_completion marks semantic_complete false and the run ends exit 2; the model chose it on number-only table spans and an 18-character title span, table tool on or off. One case: LEGAL_ANALYST left out items[0].verdict once. Fix (beta, re-seal and re-measure): count a span with no sentence as empty in Python or state that case in the instruction; put LEGAL_ANALYST's reply under the envelope constraint.
- 27 Nov 2026 15:11 +03:00 (branch wed/tables321, #321, check 808): fixed in code, not yet measured. Read again from the saved replies: the refused span in all three PROCESSOR tables is s12, the passage span with a caption sentence and the table (s0 is the title heading), and the same span shape is answered `empty` or `extracted` in the other 11 tables of OFF V1, so a "no sentence" rule would complete none of the three, and the instruction is pinned (EXTRACTION-A). The refusal is now withheld on the changed-input retry's own asks only (config/contract_decoding.json last_ask_refusal "withheld", semantic_waves marks them `_last_ask`), where an admitted refusal could only end the run exit 2; first asks admit it as before. LEGAL_ANALYST is declared in config/envelope_decoding.json (no leading key): 32 of its 33 saved replies in OFF V1 and ON V1 stay inside the language character by character, the 6643 failure does not. Re-measure rides the next freeze (re-seal from the new commit). Amended 27 Nov 2026 15:40 +03:00 (D-1036): the shipped value is last_ask_refusal "admitted"; "withheld" is declared and off until the operator switches it on; a prevented refusal is marked model-written, not promoted and not checked, and counted apart as refusal_counts in run_completion and the run summary. Corrected 27 Nov 2026, 21:00 +03:00 (D-1039, a second reader from the evidence archives): each of these tables has two spans, s0 (the 18-character heading, no sentence end) and s1 (the passage); "s12" above means s1. The refused last asks were s0 and s1 in 1872a2acdac6 and 43ee685e8150, s1 only in 3fbb76b81239; 6643c8e64d5d had no refusal.

## 176. fs_trim deletes about one archive a minute on the network disk, so 90 entries do not fit its 900 s bound (20 November 2026)
- Third run: 18 of 90 deleted (2,375,083,220 bytes) in the 900 s bound, 0.473 USD; 72 untouched; the outcome lines were kept (FS-TRIM-A).
- Not done now (alpha deadline, D-834): the remaining 72 (about 9.5 GB, about 1.9 USD a month at 0.20 USD per GB a month) wait until after the alpha. Then either chunks of 15 entries per launch or a time bound read from the list size, under the same D-827 approval.

## 177. Negotiation round 2 (R3, R3b): what was left out (20 November 2026)
- R3b reads the echoed id in Python; the `changes` template still shows `{proposal_id}: {proposal}`. Not changed, so the saved C4 replies stay readable by form and the prompts of every earlier run replay byte for byte. A template without the id is a later, separately sealed change.
- The saved C4 step records cannot be composed again under `changes_id_echo`: `recompose_stepwise` refuses a record saved as refused that the chain now accepts. Line 5 on the C4 replies is therefore counted by form only (NEG_ROUND2_M4_M10.md section 1), not re-scored; a declared re-read mode would be needed.
- R3 sets the stance from the room fate, so M5 (stance consistent with conflict) may fall; M5 is reported, not a bar line.
- Check number 686 was chosen by the lane without a central registry; renumber if another lane took it.

## 178. Round 2 on the D-798 pool: what was left out (20 November 2026)
- Role B's dedup code (in role B's tree) was not checked for the set names `validation` and `validation_strata`; the label pass's SET_NAME now takes them (check 687).
- The reason field's refusals are step refusals and enter the drop share of bar line 5; role N reports the line with and without them. A declared measure of the reason's content does not exist.
- The party frame and mandate blocks repeat the same text before every step: prompt length grows by about 300 to 600 tokens a step. A trimmed frame per step kind is a later change.
- No operator red lines file exists yet, so the #278 trial cannot start until the operator writes one.

## 179. #309 difference check: what was left out (20 November 2026)
- The check is a post step on a finished run folder (tools/diff_check.py write_run); the pipeline does not call it. Wiring it into the run's end touches scripts/pipeline.py, a bound runtime file, so every later bundle would need a re-seal: a separate decision after the alpha measurements.
- No threshold is measured (tools/diff_check.json threshold null), so even switched on it settles nothing; the accuracy pass is held in external/s05/DIFF309_ACC (seal 0.70 USD, pass 0.84 USD by step_cost.py).
- The accuracy set is 24 pairs written by the lane, one change each; a multi-sentence rewrite and a change spread over two sentences are not in it, and the similarity floor 0.5 is a conventional figure.
- Draft mode has no source text, so the check has nothing to compare there.
## 180. Bound trees read their own disk floor; a stopped table tool part kept an open ledger row (20 November 2026)
- The round 2 and #309 bound worktrees (fea8347d, c09ba309) predate D-849, so their tools/loop/launch_floors.py reads config/laptop_disk_floor.json from the bound tree (12 GiB) while the main checkout says 10. Requests were refused at 11.7 GiB free (15:26 to 15:41); handled by deleting five finished worktrees (12.5 GiB). A bound tree's floor should be read from the main checkout through tools/loop/shared_paths.py; that is a bound change, after the alpha.
- TABLE_TOOL_MEASURE_OFF V3 (ttm-off-v3): its instance was terminated and verified at 13:19 (D-836), but the ledger has no close row, so `launch.py status` showed it running and its estimate rose to its 16:10 deadline (about 4 USD shown, about 0.3 USD real). The local controller (pid 20536) kept polling. The reaper closes the row at the deadline; the ledger total overstates spend by about 3.6 USD until then.
- D-852 (TRIAL40 built at 5aad34a5, sealed at d12da1cd) was accepted by a diff check in build.py; a role request should name the folder's commit at the time of the start, read from launch.py, never a copy.
- (16:52) A launch_chain pass (pid 18484, started 16:34) held the chain lock for 18 minutes with no child process and no trace line after the NEG_r2_redlines admit; later passes were refused (task result "already running"). The lead stopped it; the OS lock released and the 16:52 pass went on (D798_DEDUP_EMBED admit). Where it hung is not known; the chain has no per-pass time limit. Role V's first D798LAB session also ended 2 minutes in, after starting its seal detached; a continuation (start_v_d798lab2.cmd, steps 6 to 9) was started at 16:48.
- (17:39) Cause of the "stuck" chain passes found with a traceback dump: not a hang. Before a launch, launch_chain.archive_problems runs tools/loop/archive_closure.py check_folder, whose closure reads the bound tree one `git` subprocess per object (archive_closure._git), about 10,700 files for a whole-tree bundle; a pass then takes 15 to 20 minutes and every scheduled pass in between is refused as locked. Two passes were stopped by the lead by mistake (16:51, 17:09; nothing was half-launched). Fix after the alpha: one `git cat-file --batch` for the whole closure.
- (18:45) Second cause: the ShimmerLaunchChain task runs at BelowNormal priority (Task Scheduler default), so a pass with a whole-tree archive closure (809 s at normal priority for QUICK_READ_ALPHA's six bundles) took over 57 minutes while roles and runs used the CPU. Pass 24680 was stopped and one pass run by the lead at normal priority. archive_closure._parse now keeps each parsed tree (716 s, check 660 PASS); the main cost is elsewhere in the closure. After the alpha: raise the task's priority and batch the closure's reads.

## 181. One-shot ssh calls in the cloud controller have no retry (20 November 2026)
- Found: two QUICK_READ_ALPHA parts (cd1 at 21:54, st1 at 22:08, two machines) stopped on one "Connection timed out" at batch_project_from_store_start: a fresh ssh with ConnectTimeout=10 on the command line and no retry (tools/ordinary_final_cloud.py; only the detached status polls tolerate a lost connection, near line 1096). Nine entries lost their run; their bundles are single-use (LAUNCH_INTENT.json in every batch bundle at start), so they are sealed again in QUICK_READ_ALPHA_R (D-858).
- Done now, no re-seal: %USERPROFILE%\.ssh\config `Host *` / `ConnectionAttempts 3` (D-859), read by both installed ssh clients.
- Not fixed (bound files, CONTROLLER-BINDING forces a re-seal): a bounded retry with backoff around every one-shot ssh and scp call (start commands, transfers, hashes), and a batch that, on a transport failure, ends the current entry and goes on with the next instead of stopping the part. After the release.
- Also seen on 20 Nov 23:02 (minor): tools/loop/drive_archive.py crashed (FileNotFoundError in archive_part's size sum) when a running part's controller removed its temporary ssh_identity between listing and sizing. The next round went on. Not fixed: a file that vanishes between listing and reading should be skipped and counted, not fatal. After the release.
- Also seen (20 Nov 23:25): the daily disk sweep dry run (ShimmerDiskSweepDaily, checker_tasks.py disksweep) has timed out after 7200 s on 19 and 20 Nov (exit 124, trace mechanism disk_sweep_dry_run), so the mechanism watchdog reports it overdue every pass. The last good run was 18 Nov 14:52. Not fixed: find the slow walk in tools/loop/disk_sweep.py (likely a full walk of worktrees or external) and bound it. After the release; disk was cleared by hand under D-808 today.
- Also seen (21 Nov 00:00): NR_R2DEV_VAL_B's stepwise reasoning ran at about 10 reply records a minute against val_a's 26, with 56 calls classed crashed and no traceback, and timed out (exit 124, D-862). Not diagnosed: which steps crashed, whether long items or the stepwise retry path cause it. The scoring reports that half as partial. After the release.
- 23 Nov 2026: the 56 "crashed" calls were not crashes. In val_b's evidence (stepwise_steps/audit/model_replies, 480 files) all 56 have backend_ok false with error_category method_refused: 26 "reason no_effect" (the rationale reply had no effect line, neg_advisor.py:1128-1130) and 30 "changes not_in_the_proposal". The "Not diagnosed: which steps crashed" above is answered; why this half gave more refusals and slower replies is still open (D-947). Fix (beta, bound files): count a refused step as refused, not crashed; bound repetition or max_new_tokens on the reason and changes steps.
- 25 Nov 2026 (issue #322, check 708, wed/cap322): a generated step whose output reached its declared max_new_tokens and which the form check refused is now written as `step_cap_reached: <step>` (own error category) and counted as `<step>:step_cap_reached` in `steps_refused`; a refusal short of the cap keeps its form reason. The 512 figure stays declared in the prompts config and is not raised: no record shows the cap cut a valid step. Bound file (neg_advisor.py, replay pass): takes effect at the next re-seal.
- Also seen (21 Nov 00:15): tools/loop/command_guard.py approved() splits DELETE_APPROVALS lines on whitespace, so a path with a space (the Drive folder "G:\My Drive\...") can never be approved for safe_delete --execute. Three dead .partial archives (about 1.3 GB, left by drive_archive pauses) stay on Drive for now. Not fixed: match the exact path text before the first " | " instead of splitting on spaces; check 52x for the guard. After the release.

## 182. Alpha SciTab table path silent on the quick subset; README and RESULTS show the development argmax figure (21 November 2026, D-867)
- Found: role B's QUICKSCORE3 (01:51) counts 78 of 78 SciTab claims silent on the frozen alpha (official path 0.190, the same as 18 November and as K0 as shipped on 13 November). README.md:28 and docs/RESULTS.md show 0.517, the development reading of the model's most likely answer on 47 other claims (official path there 0.225). The release text (#314 to #318) must name both and say the alpha's table path writes no verdict on this subset.
- Also found: the per-item B1, cloud, K0 and K1 rows on the quick subset are gone (external/s05/GATE/quick_read, probably the 16 November loss); only the recorded point figures survive. Paired intervals wait for the full release's re-measurement (#292).
- Not fixed now: the cause of the silence on the shipped table path (K1 and K3 measurement branches were not shipped); beta.
- 23 Nov 2026: the cause is known (D-870): the frozen alpha (d12da1cd) asks every cell question and saves its probabilities, but config/semantic_thresholds.json has no cell_claim value, so every decision is unsettled (cells_no_threshold, scripts/cell_selection.py:769 today) and no record is written. v1.0-alpha-freeze-f (f1d58f93) carries cell_claim 0.40 and the not-enough-info floor 0.70 (D-870, D-897), chosen post hoc on development records. Still open for the beta: the threshold written before a clean run (D-869) (D-947).

## 183. Two checks that repeat needlessly (21 November 2026, G-20261121-0251, docs/loop/private/CHECK_COSTS_20261121.md)
- Gate check 320 (scripts/reviewed_document_checks.py) takes 759 of the gate's 2,672 seconds on the A10 (28 percent): each of its 73 tests calls observe() about four times and every observe() builds three mocked pipeline runs again. Thinning, every proof kept: build the runs once where a neutralisation patches only the render. Saving about 10 minutes and 0.22 USD a gate. Not done tonight: each neutralisation must first be sorted into "patches the run" or "patches the render".
- tools/loop/disk_sweep.py --dry-run hit its 2-hour timeout on 19 and 20 November (exit 124), so the watchdog reads the last sweep as 18 November. It hashes every file again daily. Fix: reuse a digest when size and modification time are unchanged. It touches the deletion tool, so it goes through the deletion rules' review (D-808) before it lands.

## 184. The launch chain reads a batch-form part as failed (21 November 2026, D-882)
- tools/loop/launch_chain.py judges a part by workload_return at the bundle top; a batch-form run (form b3_only) keeps one workload_return per entry under batch/, so QUICK_READ_ALPHA_B r1 (entry exit 0, evidence verified) was alerted as "failed, exit_code None". Fix: read every batch/*/workload_return.json when the bundle has batch_manifests.json, failed only if any entry failed or is missing. Not done tonight; the lead reads the entries by hand meanwhile.

- 21 Nov 2026 (lead): launch_chain.batch_state reads a batch part as failed when a pass lands during the brief terminate_instance phase (DEV_contradoc_decision D2, 13:58: all 7 entries exit 0, termination verified a minute later). The next pass reads it done and nothing waits on it, but the ALERT line is false. Not fixed now (G-1258: score work only); fix in the beta by treating terminate_instance as still running.

- 21 Nov 2026 (lead): task ShimmerUntScitabAfter, run through external/s05/UNT_after_gated.pyw, returned 1 at 20:49 and 20:54 after the part had ended. The same delivery run by hand (py and pythonw, from System32 or the folder) delivered at once. Cause not found; the D1/D2 task, which calls launch.py directly, worked. The ContraDoc and negotiation delivery tasks now call launch.py directly. Trace it in the beta.

## 2026-11-22 12:01 +03:00, desk fix D-935 (G-20261122-1155): found and not fixed
- Desk: the token form stays visible in keyless mode; the confirm box is not unticked when files, roles or privacy change; Approve and Deny send with no confirm step; no Turkish desk; no expected duration before start; sealed is not explained on the page (fable.md items 8 to 12).
- Desk: findings load only after model findings succeed (sonnet.md step 1).
- Check 309 errors on this laptop with the newer fastapi installed into Python 3.12 on 22 November (get_flat_dependant import); an environment fault, not the desk change.

## 185. Compaction summary (22 November 2026, beta item, Seckin 15:06 through G-20261122-1508)
- When a long session or run has its context compacted, the system writes a markdown summary file saying what was done, what stays open and which decisions were taken. Scope (which session, where it is written, who reads it) is to be settled in the beta design; Seckin did not name it, so nothing is assumed here. No code, no measurement.
- Public line for the README beta list, pushed on 22 November 2026 16:28 (public main 19f52dc, tag code-2026-11-22-i, G-20261122-1614): "A summary file the system writes when a long session has to be compacted. Planned for beta."

## 186. A 22 GiB asset archive kept by name in old session scratchpads (22 November 2026, D-939)
- %TEMP%\claude\...\b547ef8e...\scratchpad (6 November) holds assets.tar under many hard-linked names (route_gate, c4\quick53, gate_g, a5route2), one file of 22.2 GB. Deleting some names frees nothing; whether another name lives outside the temp folder was not checked. Left: not a finished copy the lead could prove regenerable in this short job. Settle in the beta: list every name of that file (fsutil hardlink list), and if all are in old scratchpads, delete them through safe_delete with two checks.

## 187. Others using Shimmer by connecting to their own rented machine (22 November 2026, beta item, Seckin 16:27 through G-20261122-1630)
- "Others using it by connecting to their own rented machine: the scope is to be settled in the beta design, at the very end of the list." Not to be considered now; scope not guessed or widened here. Not in public text. No code, no measurement, no paid work.
## 188. Drive archive write speed not measured (22 November 2026, D-941)
- QUICK_READ_ALPHA (711.8 MB, 5139 files) took 4 min 49 s to write, about 2.5 MB/s. Possible causes, none measured: drive_archive reads each small file twice (the key scan in gather, then the tar), checks the pause floor and reads its config per file, and writes straight into the Drive app folder (a virtual file system, possibly scanned by antivirus). Not changed in D-941 because each change adds risk. Settle: time one part's gather, hash and write apart on a local folder copy, then decide.

## 2026-11-23 18:00 +03:00, beta items 25, 26 and 28 (helper B2, not merged): found and not fixed
- Item 25: tools/loop/prior_parts.py refuses a part while an earlier part of this or another arm failed, but each launch folder's launch.py is untracked and copied per folder, so the lines in docs/loop/LAUNCH_CHAIN.md "Earlier parts" must be added to every live launch folder (and to the folder a new one is copied from) by the lead; no live folder was changed.
- Item 26: the cause of ShimmerUntScitabAfter's exit 1 is its argument `...\external\s05$d` (a shell variable never expanded): the wrapper's working folder did not exist. ShimmerUntScitabPrepare and ShimmerUntContradocPrepare carry the same `s05$d`. All three are disabled; tools/loop/task_args_check.py names them. Not done: re-registering or deleting them (a task change for the lead), and wiring the check into the watchdog.
- Item 28 (bound, separate patch): the retry, the cat-file closure and the main checkout's disk rule reach a run only through a new bundle sealed from a commit that holds them (CONTROLLER-BINDING). Measured on the laptop at normal priority: the closure of QUICK_READ_ALPHA_B 19.1 s to 6.1 s, of ROUTE_GATE_F_f1d58f93 (whole tree, 10,742 files) 57.6 s to 26.0 s; the 15 to 20 minute passes were also slowed by the chain task's BelowNormal priority, which is not changed here.

## 2026-11-26 03:05 +03:00, second freeze general check (D-960): found and not fixed
- A detached controller that refuses at the launch guard (ordinary_final_cloud.execute, the require on the loop cap against the sealed hard cap) left an empty controller_detached.log and no controller_failure.json, so the launch folder's status read "not launched" and the refusal looked like a killed process. Seen twice on 26 Nov (02:48, 02:55); the message showed only when the controller was run attached. Not fixed now: the controller and its bound wrapper are bound files (CONTROLLER-BINDING), so a fix needs a re-seal; settle at the next freeze by making the detached path write the refusal to controller_failure.json, with a check that a guard refusal in detached mode is recorded.
- A launch folder's launch.py FORECAST must equal its requests.json --forecast-minutes; the copy for ROUTE_GATE_G_9c53d4ce changed one and not the other (the lead's error, D-960). Not fixed in the template: a preflight line comparing the two would catch it; add it to the gate folder template.
- 2026-11-26 09:43 (D-970): the archive closure proof did not follow a module loaded by file path (importlib spec_from_file_location through a project _load helper), so generation attempt 2 sealed an archive without five tools files and stopped with ModuleNotFoundError. Fixed on wed/genfix2 (not merged until a rented pass). Still open: a load whose path is computed at run time (not a literal chain) is not seen; such a load should be listed as unknown, not passed silently.
- 2026-11-26 11:03 (D-973): items 185 and 187 scoped by two blind Opus agents. 185 is built on wed/genfix2 (PreCompact summary, check 735), not merged until a rented pass. 187 is a private scope note only (docs/loop/private/WED_20261125/SCOPE_187.md); building waits for the end of the beta list.

- 2026-11-26 11:22 (item 186, checked by the lead): no folder of session b547ef8e exists under any of the six session roots in %TEMP%\claude (35408decb430c8a9, 52cbad30fd43abda, 8033e7b211012e69, 98615fb4d64ceccf, bash-edit-diff, bb527b01350a2fc5), so none of the scratchpad names of the 22.2 GB file remains. Nothing deleted. If the file still exists, it is only through names under external/s05, a protected root (D-S7x hard links), which this item never covered. Laptop free disk 11.9 GiB at this check; no heavy job is held by the floor.

- 2026-11-26 12:32 (D-980): PII masking (#313, #190) and the desk access key, credentials and security (#340, split from #338) moved from the beta to v1.1 by the operator's word; the partial PII work merged with freeze 2 stays. Public pages corrected in the push clone, to go out with the next public push.

## 2026-11-26 (D-989): attempt 3's instance seal lost its create_environment phase
- Found: the phase's wrapper started, then left no exit-code file and no output (remote_work dead after 8 s). The cause is not proven (a lost write in the run root, a killed wrapper, a transient fault).
- Not fixed now: two blind Opus agents held attempt 3. The next idea is unpaid: read free space and inodes of the run root's volume after asset_copy_use, from a laptop-side step that edits no bound file. A paid step needs a new decision.
## The lead's copies of the public pages are older than main (26 Nov 2026, 20:5x, found during D-995 and D-996)
- README.md, docs/RESULTS.md, docs/LIMITATIONS.md and docs/progress/index.html on lead/night-20261119 lack the alpha-era public text (the score tables and the three-way comparison). That text was written directly in the push clone. The lead's D-992 and D-995 edits went into these older copies, so the public text was edited again in the clone (main 4d80dca).
- Not fixed tonight. A plain copy from main was tried and taken back (20:5x): the lead copies also hold lines main lacks (the 19 November first-results section, the withheld-agents note, the D-992 paragraph), and docs/progress/ does not exist on the lead. A line-by-line merge is needed, with a second model checking that no line is lost.
- 21:0x: the merge is built on branch wed/pages-sync (75658e86, then ce8b72dc). A second-model check (Opus) found four lead facts the first pass dropped. Two are restored: the constitution line, and the publication date with the freeze tag. Two are covered elsewhere: "expect gaps and changes" is in the public LIMITATIONS, and INFRA-052 is in the constitution. Not merged: README and RESULTS strings may be read by gate checks, and the gate is not run on the laptop, so the merge waits for the next rented general check.
## safe_delete reports 0 hard-linked files on Windows (27 Nov 2026, 12:34, found by two of three pre-delete checkers)
- tools/loop/safe_delete.py line 69 takes the link count from a scandir entry (stat with follow_symlinks False), which Windows reports as 0, so the dry run says "0 hard-linked files" when the frozen model files are hard links (link count 10 by os.stat). The deletion itself is safe: os.unlink removes only that name, and the main checkout keeps its copy (checked after the 27 Nov 12:3x deletion of gg-6d2ce347 and gg-3032b6ec).
- Not fixed now: the tool is guard code, and the fix (os.stat on the path) needs its own proof; the report line is wrong, the behaviour is not.
## A lost space in a v2 compare_labels status string (27 Nov 2026, 12:34, found by the review of 3032b6ec..d0fcbd44)
- tools/neg_synth.py about line 1856: "for information only (D-1022):the D-748 ..." lacks the space after the colon; the string is written as conditional_stance.status in every v2 label-compare report; nothing pins it.
- Not fixed now: tools/neg_synth.py is bound to the rented check of d0fcbd44 that is running; the fix goes in after the merge.
## OLMo generation and annotation parked until v1.1 or later (27 Nov 2026, 15:10, D-1034)
- The OLMo 2 route ended without a usable item (D-1009); the beta uses the Claude API (D-1025). The operator parked OLMo: the first retry in v1.1 or later uses allenai/Olmo-3-7B-Instruct, not OLMo 2, as one rented step of about 3 to 4 USD (a generation smoke after fixing the "about half kept" against revision_share 0.30 to 0.70 mismatch, and a 20-item annotator pilot as a non-Claude family); the 32B model only if the 7B misses.
- Not done now: by the operators word, nothing runs and no money moves for it in the beta.

## Branch wed/freeze2 is not on the private backup (27 Nov 2026 15:42 +03:00)
- **What it is.** tools/loop/backup_private.py refuses wed/freeze2 (tip 30a94502; 7 commits not in the lead, 26 Nov, D-959 era). Its scan flags scripts/verify_session1.py in commits 2105f6ad and e93a47d0 at ten lines for the Anthropic key prefix.
- **Checked.** Each flagged string is the bare 7-character prefix, written as a detection-pattern literal in a comment or a check. None is a key value, so nothing needs rotating. The lead's own copy holds the same literal at line 667 and is backed up, so the scan treats the commits unique to freeze2 differently.
- **Why not fixed now.** The scan is a guard and is not weakened. The branch's 7 commits exist only on the laptop.
- **What would settle it.** Either the scan learns this literal exactly as the lead's history is treated (with its own proof), or the 7 commits are read against the lead to see whether their work already went in. If they did, the branch is recorded as superseded. If not, it is merged.
- **Settled (27 Nov 2026 15:46 +03:00).** A read-only check (Sonnet) found all 7 commits in the lead in substance, redone under new ids: e93a47d0 via 8df3a69c, 2105f6ad as 08fe45f8, 02b28071 as 16a66efd, 61113986 as f89eeabd, 67b9e95b as 61765120, 754b1ea0 as d081b597, and 30a94502 superseded by 9dd8ae3f. The lead defines the checks it names (check_711 to check_714 among them; the lead runs to 793). wed/freeze2 is SUPERSEDED and is never merged, since a merge would bring back older files. Its laptop-only copy holds nothing the lead lacks.

## safe_delete_checks.py proof_protected_root walks the main checkout when neutralised (27 Nov 2026 16:24 +03:00)
- **What it is.** In tools/loop/safe_delete_checks.py, the older proof proof_protected_root calls sd.check(sd.MAIN) on its neutralised path, which walks the whole main checkout. Run in full, the file hung on the laptop (found while building check 796 on wed/delete-links).
- **Why not fixed now.** It predates that change. Check 796 runs only its own proof.
- **What would settle it.** Point the proof at a small fixture folder that holds a protected-root marker, so that it never walks the real checkout. Prove it under the same neutralise, fail, restore, pass pattern.
- (28 Nov 2026, 02:38) The mechanism watchdog lists branch_backup as overdue since 25 Nov 23:50 because every branch backup run ends FAILED on the one known refusal of wed/freeze2 (prefix literals in scripts/verify_session1.py at 2105f6ad and e93a47d0; the branch is superseded, its commits are in the lead under new ids). All other branches push in each run (latest lead tip on backup-private). Not fixed: admitting those blobs through tools/loop/backup_allowlist.json would loosen the key scan and needs its own reviewed decision; deleting the branch would remove git history. The overdue line is a known false alarm until one of those is decided.

- 2026-11-28 19:13 GEN_API4 (pre-existing, not fixed): tools/neg_synth_small.py _revision_values next_word is the whitespace-split word and can carry punctuation; start_kept compares with punctuation kept, so a reply writing the bare word passes. Behaviour unchanged by 3279336c.
- Fixed on wed/delete-links (27 Nov 2026): tools/loop/safe_delete.py now counts hard links with os.lstat(path).st_nlink (link_count); no refusal rule or deletion behaviour changed; proof in tools/loop/safe_delete_checks.py (proof_counts_hard_links), gate check 796.
- 2026-11-29 15:42 +03:00 (branch wed/graph-relations, INFRA-058 draft, D-1096, checks 809 to 816): the relations mode of config/ontology_runtime.json is built into the passage pair step and ships off; relations is refused at boot until INFRA-058 is appended (after INFRA-057, D-1095). Consciously not done: (1) no graph-on measurement (the operator's word is needed); (2) graph_pairs is shipped as 10 of 40, a declared value with no evidence under it, to be confirmed or changed before the measurement and recorded in the run; (3) sibling edges join units next to each other under one parent only, not every pair of siblings, so a long list of sections becomes a chain; (4) the audit rows name the document by the SHA-256 of its text, not its id, because passage_pairs.review is not given the id and the pinned _passage_pair_review was left unchanged; (5) a switch made invalid after boot is not read again mid-run, the boot record is used; a caller that never boots (a fixture, the harness) reads the switch at its own call time and a refusal there stops the step as raised Refused; (6) the stores proof (check 814) watches file opens through an audit hook added once per gate process.
- 2026-11-30 02:42 +03:00 (lead, lane/beta-cloud-sets merged as 1be43835 after a blind MERGE-OK): consciously not done: (1) the overlap guard in gate_score.declared_set is neutralised as one piece; separate proofs that dropping only the item half or only the document half is caught are not written; (2) frozen_set_ids indexes frozen rows directly, so a malformed frozen row ends as KeyError (still nothing sent) instead of a clean Stop; the files are digest-pinned; (3) the reviewer could not compare the pins in config/cloud_reference_sets.json against the validation id lists; that comparison is part of the beta cloud preregistration review. Also: a stray file counts_assumed.json under a C:\c\ path in an old scratchpad is read by nothing; left as is.

- 2026-11-30 06:18: a lead-written file in _xfer/lead_to_S/gen/GEN_API11_TOOLS (kept_ids.py) was not found by the next role S session minutes after the previous session hashed it; cause unknown (the lead cannot list that folder). Re-copied; watch for it on the next role request and add a presence guard to the start file if it recurs.

- 2026-11-30 06:21: docs/loop/private/DECISIONS_stray_moved_20261130.md holds four lines the lead wrote to a wrong path 05:56 to 06:18; they are now in docs/loop/DECISIONS.md. Delete the stray copy later only with the three checks.

- 2026-11-30 07:53: the kept_ids.py copy in _xfer/lead_to_S/gen/GEN_API11_TOOLS failed its SHA-256 check again (KEPT_IDS_A3, 07:49) after it was there and correct at 06:15 and in the FINISH_A2/B2 sessions; something changes or removes that file between role S sessions (the lead cannot read the folder to see what). Re-copied each time. RESOLVED 08:05: the cause was Git Bash stripping the backslashes of the unquoted certutil path inside the role S session (the KEPT_IDS_B3 session's own message: certutil "file not found", while the start file's cmd hash guard found the file with the right hash). The file was never changed. Requests now give the path in double quotes. The 06:13 "not found" of KEPT_IDS_B1 had the same cause.

- 2026-11-30 09:31 (lead): docs/loop/private/panel/build_panel_update.py writes the v1.05 part count into any bar whose title starts with "Beta" (the "Beta" bar would read 30 of 30). Until fixed, the lead sends BARS by hand in the extra. Fix: drop "Beta" from that startswith or give the Beta bar its own counted source.

- 2026-12-02 12:15 +03:00 (helper under D-1150 and D-1152, QUOTE-CHECKED-A phase A, checks 818 to 821): consciously not done: (1) phase B, the quote gate and one bare-model call per unresolved (document, rule) inside one product run, needs an operator-ratified DELTA (draft docs/QUOTE_CHECKED_SYSTEM_DELTA_DRAFT.md, not applied), a reference AST pin amendment and a re-seal; until then a single product run is the pipeline part only and the pipeline writes no audit/quote_gate.json; (2) tools/adapter_lora and the negotiation composing tool (dN) do not import shimmer_system yet; (3) the pinned fallback_read.py keeps its wrong ContraDoc label set and the pinned beta_read b1_arm its floor over missing items; system_read installs fallback_read_v2 and b1_floor_v2 in their place, the pinned files stay byte for byte; (4) the NEG-READING-A direct-call gap (a direct score_neg_advisor.py call is not refused) also bears on (dN); (5) config/factor_record.json does not yet name the factor system composition (FACTORS-A); (6) light_run run-set passes B3,B1 to each chunk and boots the key in each child, not in the parent.

- 2026-12-02 12:30 (lead): CLAUDE.md PARALLEL-LAMBDA-A still says each Lambda step up to 5 USD is pre-approved; config/loop_spend_limits.json has 50 USD since D-1127, and spend_limits_checks.py's PASS message says 5.00 USD. Stale wording only; fix both texts to read the config figure. Also: JUDGE reply records do not carry the LoRA adapter identity (runtime_engine, adapter_sha256) though agent_wrapper.py 1106 to 1110 stamps it into _model_identity; find where the JUDGE path drops it.

- 2026-12-02 12:48 (lead): docs/CLAUDE_REFERENCE.md line 2048 says INFRA-058 is not yet appended; it was appended and operator-approved on 29 Nov (config/constitution.json at e9cccd28). Stale text only.

- 2026-12-02 13:12 (lead): tools/loop/suite_launch_checks.py proof_over_cap still expects the old 5 USD per-step limit (config says 50 since D-1127): stale fixture. proof_key_present failed on a local WSL error on both trees. Neither blocks the leakage-digest kind.

- 2026-12-02 13:30 (lead): benchmark/baselines/cloud_reference_checks.py ends 180 of 191; all 11 failures are in the declared-validation-set proof (D-1110), probably broken when the NEWPOOLS cloud sets were declared (D-1124, D-1135); not caused by 30cde59b's approval change (its proofs pass). To confirm against the code and fix. Also: the causal cloud read is pinned at 3177ff94, whose cloud runner still requires a 'Seckin: evet' line; re-bind it to a commit at or after 30cde59b or have the supervisor write the line.

- 2026-12-02 13:42 (lead): role S's kept_ids.py (c3f4a0ce) reports kept_ids_<step>_file_sha256 as the digest of the JSON text before writing (LF); Path.write_text writes CRLF on Windows, so the recorded value never equals the raw file digest. Rename the field or write with newline='' (a new version; the pinned file stays).

- 2026-12-02 (builder, phase B of QUOTE-CHECKED-A on phaseb/inrun, checks 825 to 830): consciously not done: (1) the reviewed document (READABLE-A) and the desk do not show the in-run bare answer beside its unit; only audit/quote_gate.json and the run summary line carry it. (2) the in-run question is DOCJUDGE-A's G1 form while recorded B1 answers are doc_judge.py's b1 form, so change.equality is measured on classes (tools/quote_checked_equality.py); wording (A) proposed in docs/QUOTE_CHECKED_PHASE_B_BUILT_AS.md. (3) the step stays off (in_run_step absent) until the amendment is appended and the lead switches it on with a re-seal; check 825's shipped case then changes in the same commit.

- 2026-12-02 (builder, phase B review fixes, checks 831 to 836): item (1) of the entry above is closed: the reviewed document shows each unresolved rule's bare answer at its unit, marked (check 836). Items (2) and (3) stand; the JUDGE reply form against INFRA-049 and the equality wording are the lead's to decide.

- 2026-12-02 17:29 (lead): benchmark/baselines/quote_read.py has an uncommitted working-tree change in the main checkout since before this session (not from any helper today); every pinned read uses its committed bytes (dab9b6f4) through the reader trees. To be looked at and either committed with a reason or restored; not touched now.

- 2026-12-02 17:29 (lead): config/backup_extra_roots.json still lists output/cloud_wheels (line 15) after its contents were deleted under D-1198; coverage will name it missing. Remove the entry or point it at the Drive archive.

- 2026-12-02 17:29 (lead): the Claude API spend store holds about 36.86 USD for 15 gen-api and gen-label runs that were never closed; they count against the API ceiling (160) as held. Close each with its real figure from the provider reading (LEDGER-CHECK-A) so the room is not understated.

- 2026-12-02 17:29 (lead): the sealed route from any frozen tree (e9cccd28, 87541262) reads that tree's own config/loop_spend_limits.json, so after any limit raise its guards refuse (D-1206, D-1207). Seal requests and light runs are written from the lead tip with the bound commit as source; a lasting fix would read the limits through shared_paths from the main checkout, which changes a bound file (re-seal). Not done.

- 2026-12-02 17:29 (lead): tools/loop/role_start_check.py passes a start file whose guard line and next command were joined on one line ("exit /b 2)echo start"), which cmd cannot run (AL1 r3, 17:23 and 17:25, exit 255). Add a check that each guard line ends at its closing parenthesis.

- 2026-12-02 17:29 (lead): the JUDGE reply form against INFRA-049 (free text versus the fixed answer set) is still the lead's decision, open item from phase B; decided before in_run_step is switched on.

- 2026-12-02 17:44 (lead): AL1 round 1 closed unscored (D-1213) after three set-up mismatches found only at scoring: the set was not declared for the reader (fixed by al1_sem), the reader carries staged hex ids while al1_rows wants source ids (fixed by al1_idmap), and the staged B1 prompts use groups phi and qwen_tuned that beta_read.b1_arm refuses (not fixed). Before any round 2 draw: declare set, reading, id form and B1 prompt groups, and run the reader once on the staged files (a dry read with no labels) before any machine is launched.

- 2026-12-02 19:55 (lead): external/s05/NEG_ATT4_LIGHT/nat4_wave.py starts a wave's launches 8 s apart; h08 was refused on the ledger lock held by h10's launch (D-1229) and relaunched by hand. Add a wait-and-retry on that one refusal (or space launches by the lock's hold time) before the next wave tool is used.
- 2026-12-02 20:47 (lead): the ContraDoc launch steps (CD_FRESH_LAUNCH_STEPS_20261202.md, start_cd_fresh_n40.cmd) space machines 60 s apart and wait about 50 s for each launch_intent, so the fourth machine's intent fell at T0 + 5.7 minutes against the prereg's T0 + 5 window, and N fell from 40 to 20 with m3 and m4 running unread (about 3.4 USD expected, D-1231). Any future window rule must be checked against the launch spacing it is used with (N machines need about 1.9 minutes each); not fixed here, the prereg is FINAL.
- 2026-12-02 23:07 (lead): phase B gate G1 at 965ff065 (D-1238) SKIPPED check 292, which the G1 launch steps expected to PASS on this tree (it skipped on e9cccd28 too); the skip reason is in the gate log on the Lambda file system, not fetched. Read it before #333's final gate.

## 2026-12-02 23:57 +0300 (lead, D-1250, D-1253, D-1254)
- Ledger: on 1 Dec the reaper wrote a termination row (reason salvage_no_answer) for 17 machines that kept running; the controller's later row carries the real cost and the guard's ledger_view takes it, so spend is right, but the early row is wrong and a raw sum double counts (D-1250).
- Ledger: the suite fixture shimmer-loop-suite-fixture-20261128t071309 wrote 42 rows into the real private budget_ledger.jsonl (0.01 USD counted once); fixtures must use a temporary ledger (D-1250).
- Check 837 (negotiation docx) does not assert which comment mark heads which comment; add an assertion and a neutralisation that swaps them (D-1254).
- AL1 escalation batch BATCH_AL1.jsonl (31 rows) is not self-contained (no statements, no tables); build it in BATCH_NP's form before it goes to a human (AL1 R4 result).

- 2026-12-02 23:50 (helper, D-1245 new Shimmer): neg_position_checks.apply takes the two retries (broken JSON, an audit-unsupported entry) as an ask_again callable, proven on fixtures only; neg_advisor.run does not ask them, so a run with position_checks on repairs, drops and flags but never retries. Wiring them needs one more reply record per retry (REPLIES-A) and the measurement's one record per prompt read again; decide before a dev36 re-run whether the 47 dropped unsupported claims of attempt 3 should instead be asked again. Closed by D-1249: neg_advisor.run now asks both retries (checks 838).

- 2026-12-03 00:46 +0300 (lead, D-1262): causal leakage job: two embed stdout lines say "model loaded on cpu" while the output JSON records embed_device gpu; and the leakage outputs record per-mix hashes, not the two B_INPUTS digest SHA-256 values. Fix the device record and add the digest values before the next leakage use.

- 2026-12-03 01:07 +0300 (lead, D-1266): reviewers and helpers that run gate checks from an extracted tree with GIT_DIR at the main repo mutate the lead branch (7 fixture commits, index, core.autocrlf on 3 Dec 01:00); add a guard in the gate's fixture git helpers that refuses a GIT_DIR outside its own temporary folder.

- 2026-12-03 03:22 +0300 (lead, D-1274, Opus check of nat4_manifest.py 0fbe50a7): no test proves the restored at_allowance ids are the right items (a pass_view that put every id on one valid item would pass); the two pass_view refusals (a prompt id the prompts file lacks, a row already carrying another item_id) have no proof case or neutralisation; no runtime cross-check of group or reply doc_id against the filled item_id; the work folder now holds a second copy of reply records; no R2 file kept to diff against.

- 2026-12-03 03:22 +0300 (lead, D-1275, Opus checks of the quote_read side source): helper/d1272-quote-side-source stays unmerged; a merge needs dated addenda for every prereg pinning quote_read dab9b6f4, config dc83e722, newpools_read e2b8ba29 or a2_compose 7399697e, and a QUOTE-CHECKED-A note; quote_read_side_checks.py has no verify-gate check.

- 2026-12-03 03:22 +0300 (lead, disk): Windows SearchIndexer.exe wrote about 1.3 GB in 20 s while new worktrees were indexed (3 Dec 02:45 to 02:58, free disk down to under 1 GiB); the lead has no admin rights to stop WSearch; worktrees are now marked not content indexed (attrib +I), but new worktrees inherit nothing until marked. safe_delete --execute needs a Seckin line per deletion, so finished helper worktrees pile up (about 0.45 GiB each).

- 2026-12-03 03:22 +0300 (lead, #341): working-tree docs/RESULTS.md lacks the 21 November untouched section that LIMITATIONS links to (only docs/loop/private/REVIEW_COPIES/RESULTS.md holds it).

- 2026-12-03 03:22 +0300 (lead, causal B1 staging D-1271): role B's settings refuse any command line that names the full prompt files; every request that runs a script over them needs a pinned runner holding the arguments (as run_causal_b1_stage.py did); role start check does not see this read rule.

- 2026-12-03 03:25 +0300 (lead, D-1277 Opus check 1): check 325 stops at its known red ("the reply stays the default") and so hides older reds in its other modules: either_test_checks "one file, read once", fresh_test_checks and system_test_checks fail at their first proof with TypeError figures() missing 'setting' (benchmark/baselines/either_test.py:203 calling choice_read.figures, whose signature changed in 286ecd7c on 6 Nov); choice_read_checks did not finish in 500 s. Not caused by D-1277. Fix the call mismatch and make check 325 run every module.

- 2026-12-03 03:27 +0300 (lead, attempt 4 R3b step 11): the smoke rehearsal (4 v2dev_1 items) was refused by nat4_rows: "the health file is not ndev22_health.py output on these items"; the smoke health file wiring in the R3 plumbing does not match what the tool expects; no smoke figure exists (it is never the headline).
- 2026-12-03 02:38 +0300 (builder, D-1277 fixes 1, 2, 3, 6; checks 840 to 843): not done here, on purpose: (4) a second-family pair judge and (5) a whole-unit plan for [compare: passages] (D-1277 says not now). Fix (6) refuses only a VERIFIER figure relation with no figure at all (judged_item_refusal's branch); one whose figures the unit does not state, or whose two figures agree, still keeps record_verdict; a stronger test (both values figures and stated in the unit) needs its own decision. The coverage cap was set by the lead under D-1273's budget: limit_cap 60 (120 calls a document, 1.5 times the old 80), 1 best neighbour per passage, adjacent passages kept while the cap allows. sentence_end.no_space_min_letters 3 splits "etc.The" and "fig.Two"; 4 would keep those whole at the cost of three-letter words ("sat.The"). After the review (N4) the word after the stop must be one capitalised word of letters (second letter lowercase), so "report.PDF" and "obj.Method(arg)" stay whole (check 841); "self.Name", "example.Com" and "etc.The" are still cut, since form alone cannot tell them from a sentence end. The 0.95 value was measured on the passages as split before fixes (2) and (3) (its note says so). Check 325 stays red for its known proof "the reply stays the default" (the shipped form is decision since D-887); not touched here.

- 2026-12-03 03:57 +0300 (lead, D-1282): coverage with relations mode is refused only in passage_pairs.prepare (phase 5.5, after earlier model calls), not at boot beside check 810; check 844 does not reach pair_judge.read, choice_read.reach, judge_calibration.calibrate's guard or prove pair_judge.proposed writes the stamp; the stricter no-space rule keeps some real sentence ends whole ("done.It's", "here.Long-term", "paid.USA": an apostrophe, a hyphen or all capitals after the stop).

- 2026-12-03 12:24 +0300 (lead, SYNC-WATCH-A): tools/loop/sync_watch.py issue_check reads `gh issue list --state all --limit 30`, the 30 newest-created issues, so an update posted on an older open issue (#271, #312, #319 on 3 Dec 11:20) is not seen and "issue update due" fires anyway; the lead posted the same state on #344 to satisfy it. Fix needs a watcher change (sort by updated, or read the sweep record): not done here.
- 2026-12-03 12:24 +0300 (lead, laptop RAM): free RAM stayed under the 2 GiB floor from 11:43 (0.43 to 0.99 GiB) with the operator's own sessions, the desktop app and Chrome holding most of it; the scheduled branch_backup skipped at 12:00 and the lead ran backup_private.py by hand. A RAM floor for an unattended backup that the loop cannot meet by closing its own processes is not fixed here.

- 2026-12-04 00:51 +0300 (lead, D-1376): role S still waits for 2.1 GiB free RAM before its steps (restore2 held at 23:48; restore3 parked from about 00:00 at about 1 GB available); D-1376 says laptop RAM never stops work. The floor lives in the role's own standing text, which the lead does not edit; role requests should carry a D-1376 line telling the role not to wait. Not fixed here.
- 2026-12-04 00:51 +0300 (lead): backup_private.py refused 6 refs on 3 Dec ('pushed refs could not be read'); the key branches are on backup-private. Not investigated.
- 2026-12-04 00:51 +0300 (lead): nd36c3_launch.py check-state reads state.json while light_run.py writes launch_state.json; checked by hand tonight. Not fixed.
- 2026-12-04 00:51 +0300 (lead): unused placements left as written: ND36C3_BUILD (wrong folder name), ND36_RESTORE, ND36_RESTORE2 work folders, start_s_contradoc_look.cmd; nothing deleted.
- 2026-12-04 00:51 +0300 (lead): Corr2Cause c2c machine (light-20261203T231126-e8e591ff) stopped item rx1_m1a after 8 of 10 calls with remote exit 0 and failure counter 0; the 2 count wrong under rule 20. Cause not read.

- 10 Dec 2026: gate checks 118 and 121 fail on scripts/causal_probe_checks.py (it imports causal_probe_cloud, not found under scripts/) and fixtures/vllm_link_stub.py; not from the cut work.
- 10 Dec 2026: check 698 (a measurement launch must pass its own reading check first) went with the Lambda launch chain; nothing enforces that rule on RunPod yet. Add it to tools/runpod before the first measurement.
- 10 Dec 2026: the next sealed bundle would pack scripts/archived; leave it out of the sealer's list (cut plan 2.2).
- 10 Dec 2026: check 348 errors (session_hook_checks.py was overwritten on 18 November); its task is now disabled, so retire the check with stage 3. The Lambda storage line in the ledger view keeps charging daily on paper (plan 4.2). tools/loop/register_backup_task.py still finds the main checkout through the Lambda salvage module.
- 10 Dec 2026: the English guide does not work as written on Linux: shimmer.sh is not executable (mode 100644); the install check is given for Windows only; preflight uses another Python than the one installed; it does not say where the copy and the model files come from (RUNPOD_CHECKS_PREP_20261210.md).
- 10 Dec 2026: negotiation advisor, preview version: the step that takes the bare model's answers can bring back an accept that Python withdrew on a red line; and with written reasons on, Python fills in quotes before the quote check reads them, so that check nearly always passes (found while preparing #373; unchanged).
- 11 Dec 2026: fixed on the lead branch: the English guide items of 10 December above (b8566204); not on public main yet.
- 11 Dec 2026: tools/loop/onedrive_archive_checks.py: the neutralise steps of proof_links_never_followed and proof_manifest_sha_equals_tar_member_bytes fail on FileNotFoundError, never reaching their own assertion, so they prove little (found at cut 2.4).
- 11 Dec 2026: config/drive_no_download.json, drive_archive_exclusions.json and backup_extra_roots.json still name the retired Drive tools in prose, and the disabled task ShimmerDriveBackup points at a moved file (cut plan stage 3).
- 11 Dec 2026: the config prose item above is fixed (D-1448); the disabled task ShimmerDriveBackup still points at a moved file.
- 11 Dec 2026: RunPod, held-out items: rp_model.py now refuses items with held-out marks at prepare, pack and spec; rp_work.py send and rp_launch.py still do not test for them, and the `_xfer` root and the N folder are not closed there. Fix before any held item could be near a RunPod run.
- 11 Dec 2026: rules not enforced on RunPod yet (D-1448): sealed runs; saving evidence before a stop, and the usage and silence triggers; the reading check, standing-orders check and API spend check before a launch; one machine type per comparison; gate parity and a sealed tree; alerts for a late or failed launch; step cost and progress readers; any route for seals, admits, leakage builds and embeddings. Also: a run's kind (smoke or paid) is self-declared, and pod_gate.py installs without hashes.
- 11 Dec 2026: config/launch_ram_floors.json watch step is the one Lambda step that does not refuse (it only reads). The stale 553 and 750 USD figures stay in CLAUDE.md as history.
- 11 Dec 2026: docs/loop/private/STANDING_ORDERS.md has 13 rows standing_orders_check cannot read (from before today; cells missing), so it always ends FAIL.
- 11 Dec 2026: the OneDrive backup leaves docs/loop/private/runpod/ledger.jsonl out every day: the account id counts as a known key value. Harmless, but the ledger then rests on the private git backup alone.
- 11 Dec 2026: a local review is slow on an RTX A5000: 7 model calls took 35 minutes, 8.6 tokens a second measured on the first (4,096 tokens, cut at its limit); the worked case of the install check never finished (check-install-3). Cause not looked for; the per-step decoding constraint is one suspect.
- 11 Dec 2026: after a review in a fresh copy, git shows durable/ as untracked (check-install-3, public v0.9-preview): not ignored there.
- 11 Dec 2026: an ordinary local run (not report_optimized) sends the instruct model raw text, no chat template (scripts/agent_wrapper.py, `template_applied` only under `_optimized_semantics`); in check-install-3 all 7 calls ran to their cap and repeated themselves. Likely cause of the unfinished worked case; settle it by one run with the template on. The chat window's same fault is issue #116. Replaces the 'slow' line above as the first suspect.
- 11 Dec 2026: the decoding constraint cuts local speed from about 20 to about 8.5 tokens a second on an RTX A5000 (check-install-3).
- 11 Dec 2026: the marked advice form (benchmark/baselines/neg_advisor_marked.py) cannot be launched yet, and nothing turns bill rows into its items; "no change" shows to a reader only inside the whole reply (needs a Turkish entry in scripts/ui/).
- 11 Dec 2026: tools/score_neg_advisor.py applies two steps to the system arm alone (lines 1879 to 1884); old comparisons with other arms mix them in. Not edited: frozen; the new scorer is tools/neg_alike_score.py. Neither new check file is in the gate yet.
- 11 Dec 2026: backup coverage ends 1 every day since the Drive archives went to the trash: about 115 parts hold files the OneDrive key scan leaves out (model archives, code archives, old code-check outputs, machine keys). Either declare those kinds regenerable (config/drive_archive_exclusions.json) or find why the scan flags them; do not empty the Drive trash on the strength of a file's name alone if it might be a result.

## 11 December 2026: found beside the chat template fix, not fixed

- JUDGE (phi-4, backend local_auditor) decodes under another model's stop tokens (Phi-3.5's 32000 and 32007): an unconstrained JUDGE reply would not stop on its own end token. Harmless while JUDGE only answers by probability; fix before the in-run step is turned on.
- The producer's frozen policy stops on 151645 only; the model's own list also names 151643.
- scripts/chat.py still sends its local model bare text (issue #116).
- tools/report_recommendations_mutations.py's raw_local mutant no longer fails: that proof is empty. tools/local_inference_probe.py can no longer compare raw with templated calls.
- The install check's "unchanged" step counts the run's own durable/ folder as a change.
- choice_decision_checks.py fails on the laptop, with the fix and without it (BASELINE_FAILED).

## 11 December 2026: the vLLM wiring (#264), off as shipped, left open

- Turning it on is refused for an ordinary two-arm run: B1, the document judge, the replay pass and the causal probe sit in files a preregistration pins by SHA-256. Opening them needs Seckin's word and a decision id.
- With it on, PROCESSOR's last-ask retry (D-1036) fails every time, loudly: the server never sets refusal_withheld. Fix before the first vLLM run.
- Check 852 finds the common forms of a local generation call only (not self._mdl.generate, a new LocalBackend caller, AutoModelForSeq2SeqLM or pipeline()).

## 12 December 2026: the retired-mechanism cut, stages 2.1 to 3.1 continued, left open

- Still in tools/ and kept on purpose: the sealed controller path (ordinary_final_cloud, bound_cloud, run, watchdog, status, live, seal_route, seal_route_driver, asset_build, image_layers, run_remote_experiment, prepare_remote_experiment, deploy_cloud_run, prepare_cloud_run, cloud_run_remote, lambda_experiment_provider, cloud_run_watchdog, console_cloud_inventory). The sealer, the controller checks, score_negotiation.py, beta_read.py and console_cloud.py import them, and CONTROL_FILES stays until the controller is retired (D-1439); moving them forces a re-seal and waits for a RunPod sealed path.
- Kept: the reaper, session_end_salvage and loop_budget_guard (live users: api_spend_warning, console_cloud, the panel, standing order 2); light_run, light_remote and cloud_run_observer (the RunPod tools import them); causal_b_check.py (the CLadder background adapter names it); step_cost.py (STEP-COST-A).
- The old September to October experiment scripts (tools/*_remote.py, prepare_auditor_*, analyze_*, report_auditor_*) stay: config/vllm_sites.json lists them (check 852) and benchmark/baselines/producer_train.py and judge_train.py import producer_v3_remote; they are not Lambda-only.
- launch_floors.py keeps lambda_launch_floor_gib and the where: lambda kinds: only the retired seal route reads them, so a provider-neutral name would claim a rented-launch floor no RunPod step reads. They leave with the seal route.
- tools/loop/standing_orders_check.py (a bound file) still names tools/loop/asset_copy_launch_check.py and upload_losses.py in its text; git still finds the landing at the old path. tools/ordinary_final_controller_checks.py INSTANCE_SIDE_LOOP still names the moved gate_job.py and leakage_job.py (no effect: they are no longer under tools/loop).
- Check 174 fails on config/tier0_jury.json (28 domain terms); not from the cut work.
- Not in this worktree, so not edited: docs/loop/private/STANDING_ORDERS.md (orders 1, 3, 34, 35, 46, 68, 72, 73, 77, 91, 98, 99, 101 name Lambda or Drive; they are Seckin's orders), the loop prompt's dated retirement note (prompts/, gitignored), the scaled-build-practice skill (cut plan 3.3).

## Tier 0 unreadable writer replies and the Markdown input (D-1490, D-1491, 12 December 2026)

- Found: every unreadable reply of the saved Tier 0 runs (9, all in tier0-form3-1, the untrained BEFORE writer; 0 in tier0-train-2 and tier0-train-r2-1; 0 of the 259 training targets) is a CHANGE line that quotes a sentence and gives no new words. None fails at a list mark, a heading or a line break. By structure: 2 of 13 documents with marks, 4 of 61 with bare heading or list lines, 3 of 21 plain prose: no cluster. Now refused under its own reason, change_without_new_words (answer_form.NO_NEW_WORDS), and counted in `unread` where the reply has other readable lines. No saved figure changes: the 9 stay unreadable under both readings.
- Found, not fixed: the document text loses its structure at extraction. benchmark/baselines/output_quality/documents.json and output_quality_ogl.Blocks keep a list item or a heading as a bare paragraph (l01's four bullets, t15's heading). The frozen sets stay as they are; tools/tier0_markdown.py rebuilds the marks from the source page for new runs only.
- Not fixed: under the Markdown-aware reading (config/output_quality_form.json, off as shipped) a quote that leaves out a line mark between its words is placed over the mark, and new words that leave it out too remove it from the built text. It is the reply's own wording; counted by the checks that read the built text.
- Not fixed: l20's second CHANGE line is a rewritten sentence that stands nowhere in the document, after a line quoting the original; pairing two one-sided lines into one change would guess at intent, so both stay unread.

## 12 December 2026 evening: small items left open after separate checks (lead session 13cc0948)

- tools/runpod/rp_smoke.py writes limits_by_form into a smoke record even when the allowance was not applied (a command other than the writer's); limits_used is correct, only the record misleads. Found by the D-1553 re-check. Settles: write it only for the writer command, or add the command head to the record.
- No proof that a rule-writer smoke recorded as tier0 fails (D-1553 re-check); the reasoning holds (rule replies read as unreadable in the tier0 form) but no executed proof.
- .claude/loop_status_history.jsonl grows without bound (about 200 KB a week); usage_pace.py re-reads it whole. Settles: a cap or yearly rotation.
- Fallback demo (D-1563 row 1): the landing page says 'A model wrote this' over invented fixture text; the linked advice.md keeps internal codes (P-A1-1, POS-1, no_conflict, promoted); download paths sit under files/public/. Non-blocking per the GO check.
- The rejected first fallback package output/demo_fallback_20261212 and the CRLF-hash principles prompts output/tier0_dev/principles/principles_prompts.json remain on disk; remove through safe_delete in a cleanup pass.
- An empty untracked file .tmp_train.txt in the main checkout (0 bytes, a builder's stray path); remove through safe_delete.
- Dev-adapter guard (D-1559): a locked text split one word per row with ids between words is not caught by the 12-word shingles (pre-existing limit of the member scan); the adapter-to-run match is a reviewer duty, not code.
