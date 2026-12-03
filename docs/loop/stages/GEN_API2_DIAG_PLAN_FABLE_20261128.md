# GEN_API2 reply_form diagnosis: Fable's plan, 28 Nov 2026 16:15 +03:00

Planning only. Fable read the code at ba91ceef, the GEN_API2 runner, the probe log and the pre-registrations; it wrote nothing and opened no private or role folder. Its only run was the bound `parse_lines` in memory, on made-up sentences. Open choices O1 to O7 go to two blind Opus agents.

## Two corrections to the record

- The probe did not show the form was fine. external/s05/GEN_API_PROBE/probe_log.txt ends "card generated: 23 calls, 6 retries, failed fields {"example_copy": 15}". "complete True" means only that the calls finished; probe.py never calls reply_problems. So 6 of 9 statement calls were already retried there, and D-1068's "then fixed" is not shown by the log.
- variants_alike is not a second cause. Blank versions compare equal (neg_synth.py 1544-1545), so a slot with two or more blank versions also gets this code. Per item, reply_form is about 5 times variants_alike (221 to 44, 125 to 26, 74 to 14, 71 to 13, 23 to 4, 21 to 4), which means about 105 statement slots ended with all five versions blank.

## How the code decides

- In small-call mode no JSON is asked; Python builds the reply object. `reply_form:<field>` only means that the field is an empty string (neg_synth.py 1373-1374). Fences, prose around JSON and key spelling cannot be causes.
- 129 retry_statement calls for about 145 statement slots, and no retry_slot, retry_title or retry_chapeau calls. The problem is the statement call, on the first call and on retry alike.
- (a) counts a whole slot as five failed fields once variants_alike fires (launch.py 1309-1310). That is the pre-registered definition, and it makes 0.357 lower than a per-field count would be.

## 1. Likely causes, ranked

1. The worked-example rule blanks statement fields on the first call. A field that shares 5 consecutive words with the call's worked example is set to empty (neg_synth_small.py 310-315; example_run_words 5 in config/neg_synth_small_calls_v2.json).
   - The statement example uses stock phrases ("We accept this wording as it stands", "We cannot support this wording because", "We object to this wording as written, but we would agree to it if"), and the instruction itself says "as it stands".
   - The rules text never tells the model not to reuse the example's words, so the validator is stricter than the prompt.
   - In Fable's in-memory test, 7 of 9 ordinary sentences were blanked. This is a content rule recorded under a form code.
2. The retry does not repair. A whole-slot retry writes over all five versions, including good ones (neg_synth_small.py 531-532, 583-584). The statement retry prompt carries no description of the five versions, a WORDING example, or the six band lines (540-564). Retry replies are checked only against the WORDING example (264-266), yet about 105 of 129 came back all blank. Either the label lines were not read (cause 3) or the model answered something else.
3. The label reader is strict (neg_synth_small.py 190-191, 224-227). These shapes read 0 of 5: "1. IN FAVOUR:", "## IN FAVOUR" with no colon, a dash for the colon, a party name before the label, and a bare label followed by a blank line. "CONDITIONAL OFFER:" loses that one field. These would be true form drops, and no counter records them.
4. A reply at the allowance (307-309) blanks the last field only. Unlikely: the allowance is 512 tokens, and the probe's replies were about 200.
5. The start rule for revision and earlier calls (471-473, 498-500): small, with 7 and 6 retries.

Not a cause: size refusals (the calls by kind sum to the 383 API calls).

## 2. Counts-only diagnosis by role S (new code, tier 1)

Existing tools cannot do it. reread_replies.py has only the advisor, negotiation and b1 modes. answer_form.py reads JSON objects and declared values, not labelled lines. The final .reply.json files are written by Python, so there is nothing to recover from them.

The new script is a read-only file beside the runner, for example external/s05/GEN_API2_DIAG/diag.py, run by role S in plain cmd.exe as `py -3.12 -X utf8 diag.py counts`.
- It reads MANIFEST.json, the .first.json and .reply.json files, and the 383 records under <run>/audit/model_replies, which hold each prompt and raw reply.
- It imports parse_lines from the clean ba91ceef worktree and first checks that the strict re-parse reproduces the saved first and final digests; if not, it stops.
- It writes one JSON to S_to_lead, holding only integers and declared reason names, with no key read and no network.

Counts it returns:
- A. Per call kind, first call or retry: calls, fields asked, fields read, fields blank.
- B. Blank fields by one sub-reason each: no_text, example_rule, at_allowance, start_not_kept, stray_label, label_numbered, label_heading_no_colon, label_other_separator, text_before_label, label_spelling, bare_label_blank_line, no_label_at_all, other.
- C. Form-only recovery: the fields a tolerant label reading fills, and how many of those then hold their own checks with the example rule kept on.
- D. Slots: all five blank at first, all five blank at the end, and retries that replaced a filled version with a blank.
- E. Counterfactuals, labelled as not measurements: field first pass with the tolerant reading; items with zero problems when each field takes its latest readable reply; the same with the example rule off, for sizing only.

## 3. What the outcome decides

- Mostly true form drops (the label rows of B are large and C is high). A re-reader fix is allowed by ANSWER-FORM-A and costs nothing. It is not a new measurement: the pre-registered figures stay the result, and the re-read is a secondary figure reported beside them. It does not lift the (f) hold or start GEN_API3, and it cannot replay the retry chain, so (b) can only be a counterfactual. neg_synth_small.py changes only with a new commit and a new pre-registration.
- Mostly the example rule, or retries that hold no usable answer. The fix is a prompt or rule change: new example sentences or a stated "do not reuse the example", a statement retry that describes the five versions, and a retry of only the failed versions. It needs a new dated pre-registration, a new launch folder, a paid step and the operator's own line.
- Answers poor even with the tolerant reading and the example rule off: the Claude generator route ends.
- GEN_API_FALLBACK_PLAN_20261127.md is the plan for the Claude route itself, not a fallback from it. Its stop line says the Claude generator ends for this beta on a miss, with no second generator. What follows is the operator's decision.

## 4. Wording for the operator (Fable's draft)

"The 6-item Claude generation step ended at 0.357 field first pass beside a target of 0.80, 0 of 6 items assembled beside 3, 0.833 of first revisions inside the band beside 0.90, and 3 of 4 conditional slots not accepted beside a target of every slot, for 1.52 USD of the 2.00 cap. The route is held with no further paid step; an unpaid count on role S's saved replies will show how many of the 535 empty fields come from the worked-example rule, from label reading or from the answers themselves, and that count decides between a new pre-registered paid step needing your own line and ending the Claude generator route."

## Open choices

- O1. Where the diagnosis lives: a script under external/s05 with two reviews (recommended), or a new generator mode in tools/reread_replies.py with a check (only if a re-read is adopted).
- O2. May the counterfactual with the example rule off (E) be computed at all? Recommended: yes, for sizing only, labelled.
- O3. May a re-read figure be reported beside the pre-registered one, and can it ever lift the hold? Recommended: beside, yes; lift, no.
- O4. Fix the decision lines of section 3 before role S runs the count, so the branch is not chosen after seeing it.
- O5. Which stop wording governs: the fallback plan's "ends for this beta" or the FINAL (f) and its 18:41 amendment, "holds"? Fable reads the later FINAL file as governing.
- O6. May the unused 15:01 six-item retry line carry a changed-prompt run? Recommended: no, a fresh SORU, since what was approved differs (D-1071 Q2).
- O7. Correct the record: amend D-1068's "then fixed", and state in D-1075 that variants_alike follows from the blanks.
