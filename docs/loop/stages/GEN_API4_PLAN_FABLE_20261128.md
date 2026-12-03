# GEN_API4 (a new try of the Claude API generator, with a fixed prompt): Fable's plan, 28 Nov 2026 18:40 +03:00

This is planning only: Fable read the code and records, wrote nothing, and opened no private, _xfer or role folder. The operator chose this route in D-1079. Open choices O1 to O10 go to two blind Opus agents. The five module files are byte-identical between ba91ceef and the lead's tip.

## Three findings from the code

- F1. Why retries rewrote all five versions. A blank version gives `reply_form:statement:<slot>:<v>` (neg_synth.py 1373-1374). Two or more blanks also give `variants_alike:<slot>` (1544-1545), which `unit_of` maps to "*" (neg_synth_small.py 531-532). Line 671 then asks for all five, and `_apply` (583-584) overwrites all five. So one blank pair costs three good versions.
- F2. Why retry replies were unreadable. The statement retry prompt (template `retry`, config line 88) contains:
  - the worked example `WORDING: ...` (line 97);
  - six band lines (70-77);
  - the reason "a labelled line was missing or empty" (114);
  - no description of the versions (`retry_context.statement`, line 106).

  A model that follows the example answers with a `WORDING:` line, which parse_lines skips as a stray (210-214). That fits stray_label 307 and no_label_at_all 186. The 14 at-allowance hits are off-form replies running long, not good answers cut short.
- F3. The statement example (config line 96) is made of stock openers, and the instruction itself (line 87) says "as it stands". Stating the rule alone will not be enough; the example sentences must change too.

## 1. Changes: a new bound commit on a branch cut from ba91ceef (for example wed/genapi4-fix)

Config only, in config/neg_synth_small_calls_v2.json, edited in place with the schema name kept:
- C1, line 51 `rules`: "Do not reuse the worked example: an answer that repeats five or more consecutive words of the example is thrown away."
- C2, line 96 `examples.statement`: five new sentences in which every five-word window holds a word of the example's own subject, so no ordinary opener can collide. Line 87: reword "as it stands" so that it shares no five-word run with the example.
- C3, line 114 `retry_reasons.reply_form`: "a line was missing, empty, or repeated five or more consecutive words of the worked example; write it in different words." Line 122 `variants_alike`: "two versions said the same thing".
- C4: a new table `variant_descriptions` (one sentence per version) and a new key `statement_retry: "failing_fields"`. Line 106 `retry_context.statement` gains `{asked}` (the described versions to write) and `{kept}` (the versions already written, as plain sentences, "keep, do not repeat").
- C5, lines 86, 89, 105 and 107 (the revision and earlier prompts and their retry contexts): "The wording's next word is "{next_word}"; your next word must be another word." This targets (c).
- C6, line 3 `purpose` and line 49 `limits_note`: one sentence each naming the new decision.
- Allowance: no figure changes (tokens_per_word 2.0, margin 32, example_run_words 5; D-1077 O2).
- config/neg_synth_v2.json, tools/neg_synth.py and tools/neg_synth_api.py: unchanged.

Code, in tools/neg_synth_small.py only, all behind `small.get("statement_retry") == "failing_fields"`, so the v1 file (the OLMo path, checks 742 to 746) behaves byte for byte as before:
- K1, line 671 and a helper near 587-598: the fields asked are the versions named by a problem code, plus, for variants_alike, only the later of two equal non-blank versions; never "*" as all five. If no field is left, no call is made.
- K2, lines 558-562 (`_retry_prompt`, statement branch): fill `{asked}` and `{kept}`; pass `example=` only the asked labels' lines of `examples.statement`, and `bands=` only the statement band. The form lines stay `LABEL: ...`.
- K3, lines 265-266 (`_example`): retry_statement is checked against the statement example it was shown.
- K4, lines 440-448 (`_revision_values`): add `next_word`.
- K5, docstring lines 25-33: two sentences.
- `_refresh_statements` (631-641) stays as it is.

Tests on the new commit:
- tools/neg_synth_gen_checks.py: 742 to 746 and 769.
- tools/neg_synth_v2_part4_checks.py: 782, 790 and 793.
- tools/neg_synth_v2_review_checks.py and tools/neg_synth_checks.py.
- One new proof in neg_synth_v2_part4_checks.py, with its scripts/verify_session1.py entry (the next free id above 796). It covers four cases:
  - (i) two blanked versions get a retry asking exactly those two, and the three good versions stay byte-equal;
  - (ii) retry replies in the three real shapes (a WORDING line, no label, at the allowance) leave every good version untouched;
  - (iii) the new example shares no five-word run with the statement template or the retry context;
  - (iv) the v1 file's retry still asks for all five.

  The proof follows neutralise, fail, restore, pass.
- Hygiene: one sentence in CLAUDE_REFERENCE.md NEG-SYNTH-A and in the CLAUDE.md line. Check whether any sealed bundle still to run binds neg_synth_small.py; none is expected.

## 2. Items

- Recommended: 6 new cards, positions 7 to 12 of v2dev_1 in recorded order.
  - (b) stays at 3 of 6, so the result reads beside GEN_API2.
  - It costs about a third of an 18-item run, and spends 6 fresh cards (36 left after it).
  - (b) is the real risk: the best counterfactual still gave 1 of 6, and no fake can show that the retries now repair.
- 18 items (positions 7 to 24, GEN_API3 as built): rejected for this try. About 4.5 USD would be at risk on an unproven fix.
- `select` must report at least one conditional slot and one earlier slot in positions 7 to 12; otherwise (d) is declared not assessable before any reply.

## 3. Runner

- Base it on GEN_API3, not GEN_API2: GEN_API3 has START, select, the first-six pin, the heading-figure guard and the latest-start rule.
- Make a new folder external/s05/GEN_API4 copied from GEN_API3. GEN_API2 and GEN_API3 are never edited; their LF hashes are recorded before and after.
- Constants in launch.py:
  - COUNT 6, START 6, folder floor 12;
  - TARGET_ITEMS_ASSEMBLED 3;
  - caps and APPROVED_STEP_USD 2.0, APPROVED_HEADING_FIGURE '2,00';
  - LATEST_START_DAY the run day, LATEST_START 21:30;
  - the path constants and the S_GEN_API4_V2_* names;
  - GO_DECISIONS plus D-1079 and the new decision;
  - the session name.
- run_values: deadline_seconds 7200 (6 x 123 x 9.6 + 60 = 7,144.8 s), call_margin_seconds 60, approval_day the run day.
- test_launch.py: 6-item figures, fixture positions 7 to 12, cap proofs at 2.00, and every proof with a statement retry recomputed for K1. This is the likeliest slip.
- Suites: one Linux rented launch (GEN_API4_RENTED, the same wheels) runs test_launch.py, test_close_killed.py and the tools check files on the new commit. That is about 10 minutes and under 0.65 USD, inside the 5 USD step pre-approval. Then the Windows suite once, in a clean worktree of the new commit. No full gate run.

## 4. Free dry run before money

- 4a. The checker on known-good text, using the new examples:
  - the three fixture items (258 fields): 0 problems, 0 blanked;
  - the 9 ordinary sentences and the 14 old example sentences: 0 blanked against the new example runs;
  - proof (iii).
- 4b. One item through the real code with a fake client.
  - The first statement replies have 2 of 5 versions carrying an old stock opener.
  - The retry replies are 57 percent a WORDING line, 35 percent no label, 3 percent at the allowance, the rest good.
  - Pass lines, fixed before the run: no good version is ever replaced by a blank; every retry asks only for failing versions; calls per item are at or below the old path's; the cost books under the cap.
  - Then the same fake answers correctly, and the item assembles with zero problems. This shows the plumbing, not the model.
- 4c. Preflight alone on the real folders in plain cmd.exe, with no intent open. The 2,00 intent opens only after it is clean.
- There is no replay of the old 383 replies against the new example: they would pass by construction and read as a result.

## 5. Pre-registration

- A new file, docs/loop/stages/GEN_API_V2_PREREG_GENAPI4_<draft day>.md. It is committed as a DRAFT before any reply on the new items, and as FINAL with hashes after the suites. No earlier file is edited.
- Targets at the 27 Nov values, none lowered:
  - (a) field first pass at least 0.80, with the same slot-of-five definition;
  - (b) at least 3 of 6 items assembled;
  - (c) at least 0.90 of first revisions inside the band 0.30 to 0.70;
  - (d) every conditional slot accepted after at most one retry;
  - (e) a cap of 2.00 USD.
- Carried over word for word: the Generator line form, mode and sampler, the D-1019, D-1020 and D-1022 choices, retries_per_field 1, the bands, the folder digest and the first-six pin, the deadline mechanics, the threat model, labelling, limits, the 18:41 amendment, and "No prompt or threshold is changed using these 6 replies" (now for the new 6).
- Changed:
  - the bound commit and the LF hashes of the two changed files (the other five byte-identical);
  - cards 7 to 12 with their digest and slot counts;
  - the D-1079 waiver;
  - the D-1078 counts, as background that sets no target;
  - C1 to C6 and K1 to K4, fixed before any reply;
  - recorded only: example_copy, at_allowance, parse_loss, retries that replaced a filled version (expected 0), calls by kind.
- (f) for this second try: a miss on (a) or (b) ends the Claude generator route for this beta with no third try. A miss on (c) or (d) alone holds the route and goes to Fable and two Opus. A stop of any kind is not a measurement.

## 6. Cost and the SORU

- Measured: 1.5152 USD over 383 calls = 0.003956 USD per call; 63.8 calls per item.
- 6 items: about 300 calls expected, about 1.19 USD. Upper reading 1.74 USD. Cap 2.00 USD.
- 18 items, for comparison: about 4.54 USD.
- The Linux suite costs about 0.22 to 0.65 USD, which is pre-approved. The running API total is to be confirmed from the spend store (about 13.21 of 80 now).
- The SORU goes out on 29 Nov, so that his line and the run fall on the same day: 6 new items (cards 7 to 12), at most 2,00 dolar, expected about 1,2 dolar, targets as on 27 Nov, and the route closes on a miss. The line: "Seckin: evet (6 yeni madde, en çok 2,00 dolar, 29 Nov)".

## 7. Order

1. Tonight, unpaid: D-1080; a Sonnet builder writes C1 to C6, K1 to K5 and the new proof on the branch; the module check files run.
2. Two reviews, a fix round, the bound commit; dry run 4a.
3. GEN_API4 built, its tests on fakes, two reviews; dry run 4b; DRAFT pre-registration; records backup.
4. Linux suite, then the Windows suite, then role S prep (a clone at the new commit as a verified bundle, then select), then FINAL with a tier 1 check.
5. 29 Nov: the SORU; after his line, the lead steps, preflight alone (4c), open, LEAD_GO, generate, finish, close.

Stated plainly: the counts support the fix for (a), (c) and (d). Nothing free can show (b); 3 of 6 may still miss.

## Open choices

- O1. 6 items on positions 7 to 12 with cap 2.00 (recommended), or 18 items with a cap near 6.
- O2. Edit config/neg_synth_small_calls_v2.json in place (recommended), or a new v3 file.
- O3. (f): a miss on (a) or (b) ends the route with no third try (recommended), or holds as before.
- O4. Proof on the new commit: the module check files inside the one Linux suite (recommended), or a full rented gate run.
- O5. Keep the Linux suite at all. Safe option: keep both suites.
- O6. C5 and K4 (the next word in the revision prompt): include them (recommended), or leave the revision prompts untouched.
- O7. K1 for a true variants_alike with no blank: rewrite only the later duplicate (recommended), or all five.
- O8. The new example sentences: accept the "subject word in every five-word window" rule as a proof, or rely only on the fixed-sentence test of 4a.
- O9. Cap 2.00 (recommended), or 3.00 to cover the extrapolated 123 calls per item (2.92).
- O10. Keep (a)'s slot-of-five definition exactly (recommended).
