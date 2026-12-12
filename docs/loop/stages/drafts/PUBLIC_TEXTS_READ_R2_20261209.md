# Public texts: read-only problem list, reviewer 2 of 2 (9 December 2026)

Status: findings only. No text was changed and nothing was committed. Reviewer 1's file was not read.
Scope: README.md; docs/release/drafts/MEDIUM_ARTICLE_DRAFT_20261203.md; LINKEDIN_PROJECT_SECTION_DRAFT_20261203.md;
README_UPDATE_DRAFT.md; NARRATIVE_SKELETON_20261203.md; RELEASE_NOTE_v0.9-preview_TEXT.md. Each was read start to end.
Records used: docs/loop/DECISIONS.md, docs/RESULTS.md, docs/loop/RULES_20261201.md, docs/release/drafts/CLOSING_CHANGES_20261204.md,
docs/loop/stages/drafts/ISSUE341_*.md, docs/loop/private/BETA_FINAL_TABLE_20261203.md and CLOUD_GAP_TABLE_20261203.md (read only),
docs/loop/stages/ADAPTER_IN_SHIMMER_PREREG_20261202.md, VERSION, CITATION.cff, CHANGELOG.md, local git tags.

Live pages fetched read-only (public URLs from the ISSUE341 records; nothing private sent): seckinozbek.com,
seckinozbek.com/projects, github.com/seckinozbek1/project-shimmer-deployment (public README). The public README
matches the local README (all 17 result rows, including the 4 December restore, rationale and split rows).
Medium and LinkedIn were not fetched: the records say both refuse automated reads (Medium 403, LinkedIn browser
check), and the Medium and LinkedIn texts here are unpublished drafts.

Em dashes: none in any of the six files (also no en dashes), none on the fetched pages.

Severity: High = a wrong or unsourced figure, a broken project rule, or a claim the records contradict;
Medium = a missing caveat, a stale fact, a contradiction between texts, layered growth; Low = wording.

---

## Cross-text findings (apply to several texts)

X1. "12 to 17 points behind the cloud model". README lines 70 to 71; release note line 65; Medium line 85; LinkedIn line 35.
Problem: the figure has no source in DECISIONS.md. Its only source is the private CLOUD_GAP_TABLE_20261203.md line 36:
"best (a) 0.617, (b) 0.625, (d) 0.717 against 0.783, 0.792, 0.833", i.e. the best value of each measure picked from
different versions ((a) and (b) from the before-fix arm 814ce7f8, (d) from C1 8b0e1adb). That is a cross-version
composite, which D-1243 forbids ("no figure is compared across versions") and which README line 58 itself forbids.
For the latest versions the gap is larger: C2 and C3 (a) 0.558 against 0.783 is 22.5 points, C3 (b) 0.558 against
0.792 is 23.4, C3 (d) 0.733 against 0.833 is 10.0. LinkedIn makes it worse: "the latest versions score 0.56 to 0.73
on the automatic measures, 12 to 17 points behind a cloud model" is false for the latest versions (10 to 23 points).
Evidence: DECISIONS 11481 (C3), 11443 (C2), 11387 (cloud 0.783, 0.792, 0.833); CLOUD_GAP_TABLE line 36.
Severity: High.

X2. CLadder "with background" placed in one row or sentence with the registered "graph withheld" figure.
README line 49 (one table row: "26 of 144 right (0.181) against 35 of 144 (0.243) on the old input"); release note
line 68; Medium lines 75 to 77; LinkedIn line 36 ("26 of 144 right against 35").
Problem: CLAUDE.md CLADDER-BACKGROUND-A and D-1339 say the background figures are "never in one row with the 'graph
withheld' figures (check 848)"; the result record itself says "Beside, never in one row (registered, old input ...):
B1 C35". The 35 of 144 is exactly that registered figure. The README even states the rule three lines later
(lines 71 to 73) while breaking it in row 49.
Evidence: DECISIONS 11419 (D-1339), 11462.
Severity: High.

X3. Blind-reading paragraph mixes three readings and keeps a claim a later reading overturned.
README lines 63 to 69; README_UPDATE_DRAFT line 25; release note lines 61 to 65; Medium lines 86 to 87.
Problem: "C1 gives one coherent advice far more often" rests on the 17:25 reading (C1 25 against before-fix 0). The
21:21 re-read of the same stored answers gave before-fix 24 and C1 26, so the claim does not hold. Drift is
understated: the text names only "before-fix coherence 24 to 12", but between 17:25 and 21:21 before-fix coherence
went 0 to 24, B1 0 to 23, cloud 0 to 24 and C1 strategy 16 to 5. C2's own pass-line reading (24, 3, 2, 9, 2) is not
shown; only the later, more favourable re-read (23, 5, 9, 4) is. The two readings also use different criteria sets
(five then four) in one paragraph. Who read (three Opus sessions standing in for Fable under G-1517, against rule 30's
"two independent Fables") is said only in the release note.
Evidence: DECISIONS 11397 (17:25), 11448 (21:21, drift line), 11483 (23:50); RULES rule 30.
Severity: High.

X4. Medium and LinkedIn thesis overclaims. Narrative skeleton item 2 ("closes this gap"), Medium line 40 ("can close
this gap"), Medium title option 2 ("Values trained into a model weaken under pressure"), LinkedIn lines 18 to 21.
Problem: no record measures Shimmer under in-context pressure, so "closes" or "can close" claims a result that does
not exist. The citation check in the skeleton itself (line 27) says the paper does not claim that trained values give
way in general, only that the midtraining advantage attenuates under in-context pressure or conflict; title option 2
and LinkedIn's first clause state the general claim anyway. CLOSING_CHANGES line 68 already flagged this and left it.
Severity: High (D-1342: restraint without giving up ambition; "every claim rests on a number or a source").

X5. "The Shimmer negotiation benchmark, which measures behaviour under pressure". Skeleton item 3; Medium lines 57 to 60;
LinkedIn lines 29 to 32.
Problem: no measure of "behaviour under pressure" exists in the records. The README (lines 146 to 149) says the
benchmark "will measure" advice quality, and that M4 and M10 measure prediction of what happened next, not advice
quality (#351). The website meanwhile presents attempt 4 M4 figures as "negotiation advice" scores (see X9).
Severity: High (overclaim; contradiction between texts).

X6. Weak figures on public pages against the texts' own rule. Medium header line 5, LinkedIn header line 6, skeleton
line 13 say weak figures are not written; D-1342 repeats it. Yet the README, Medium and LinkedIn carry: C2 not held,
C3 not met, "a step back" (README row 51), "smoke check failed" (row 49), "no success figure" (row 53), "no separate
result recorded" (row 54), CLadder background "did not help", Corr2Cause 4 of 30.
Problem: either the rule or the figures must go; CLOSING_CHANGES line 67 says they were filled only because the task
said to fill every slot. Severity: Medium (policy contradiction; the D-1252 tone rule also says limits once, calmly).

X7. "Weak beta figures" means two different releases. Medium line 5, LinkedIn line 6, skeleton line 13 use "beta" in
the pre-D-1374 sense (the release now called the research preview), while the same files' bodies use "the beta" in
the new sense (the next release). Under D-1393 item 3 (9 Dec: the research-preview scheme everywhere) the headers
are outdated names. Severity: Medium.

X8. Missing strongest true evidence (underselling). README "First results"; release note "Measured results"; Medium;
LinkedIn.
Problem: none carries the untouched-item results of 21 November (ContraDoc 0.875, SciTab 0.846 answered and 0.733
at full coverage, negotiation conflict 0.955 on 31 items; docs/RESULTS.md line 91 onward), the held-out attempt 4
reading on v2val_1 (M1 QS 0.643 against B1 0.480, +0.163 [0.101, 0.224]; DECISIONS 11269, with the side measure that
most of that gap was scorer asymmetry, 11277), or the quote-gate system's SciTab and SEM-TAB results (D-1142: (d)
minus B1 +1.99 [+0.09, +5.28]; 10974). The README even says "no figure here shows accuracy on unseen documents" and
"These are first results on development and validation material", while the project holds untouched-item figures
and the CHANGELOG (alpha entry) says they "are on the README". Each would need its version, caveat and the bare and
cloud figures beside it. Severity: High (D-1342 ambition side; the CHANGELOG pointer is now false).

X9. Website against README (fetched pages). seckinozbek.com/projects: "Negotiation advice in the beta version, measured
3 December 2026" (old name for the research preview, D-1393); "bare model scored 0.404, Shimmer with the quote check
0.462 and Shimmer with retrieval 0.481" (attempt 4 M4, DECISIONS 11269) shown without the cloud 0.532 beside it and
without M10, where QS is below B1 (0.322 against 0.332); "multi-agent system for reviewing regulated documents" and
"local open-weight models or cloud backends" (ISSUE341 findings still open). Home page: "The final test set has not
been run yet." still in the opening (ISSUE341 Text 3 finding 3). The README has none of the attempt 4 figures the
site shows. Severity: Medium (not one of the six files, listed because the texts must agree).

X10. Release names in public texts. README line 31 "v1.0-alpha ... is kept as frozen as v1.0-alpha-freeze-f" puts a
"v1.0" release before a "0.9.0" release with no word of explanation; README line 130 calls v1.0-alpha "the current
state of the code" (no longer true). CHANGELOG (linked from README line 154) still says "v1.0 measures the finished
system" and "Credentials return in v1.1" (old names). Severity: Medium.

---

## Text 1: README.md

R1-1. Lines 21 to 28, "What 'Shimmer' means from 2 December 2026." A dated paragraph header in the opening; layered
growth. "On those sets it is at the bare model's level, not shown above it" undersells SciTab, where the named quote
gate system is above B1 by an interval clearing zero (D-1142), and sits before any strength is stated. Medium.

R1-2. Line 30, Status. "A development prototype, published on GitHub on 2 November 2026" is a leftover from the
prototype status, appended to the research preview line. The public commit (a53cd94) and tag commit (c1e6723c,
DECISIONS 2026-12-04 00:12 Push) are not given; only the internal 935d6673. Medium.

R1-3. Line 31: gate detail ("636 checks, 619 PASS, 6 SKIP, exactly the 11 known reds (rented A10, 63 minutes)") is
internal process in a newcomer's opening; "11 known reds" is unexplained to an outside reader. Low.

R1-4. Lines 38 to 56, table order. Rows grew by layers: 18 November rows at top and bottom, 4 December rows (restore,
rationale, split) wedged between 3 December rows; the update draft asked for "newest first". Rows 41 and 43 read
"references: reference, not Shimmer (bare local model, cloud model)", which is garbled. Medium.

R1-5. Rows 41 and 43, steering subsets "does not count (void on integrity)". Runs the README itself says do not count
are kept with 55.0 against 52.5 and 90.0 and 0.190 against 55.8 and 81.7 (mixed scales). ISSUE341 asked the site to
drop them; the README keeps them, plus a second paragraph on them (lines 75 to 79). Medium.

R1-6. Rows 40, 42, 56: no bare or cloud figure beside ("not measured on these items"); row 42 (SciTab 0.776 2-class)
omits that the threshold 0.40 was chosen on these same 47 claims (D-870 grid, DECISIONS 8706). Row 56 sets 0.629 beside
bare 0.217 (older saved answers) and cloud 0.648 on 14 of the 18 items: different code and item sets in one cell
(ISSUE341 Text 4 finding 4). Medium.

R1-7. Rows 44 (restore) and 45 (C3): no commit. D-1243 asks every row to name its version by commit; the restore
branch commit is 43ac6382 and its tree cb099ebd (DECISIONS 11467, 11503); the C3 build is on fix/nd36-coherent3
(e8d8caf9 is the pre-study candidate; final commit not in the public record, CLOSING_CHANGES line 65). Medium.

R1-8. Row 44 restore: "(d) 0.917" for C1 is above the cloud 0.833, shown without saying it is a replay on the items the
fix was chosen on with no new model call (BETA_FINAL_TABLE row 12: "not a bar result"); "its pass line held" may read
as a release result. The figures themselves match DECISIONS 11503. Medium.

R1-9. Row 49 also breaks X2. Row 50 and Medium/LinkedIn: Corr2Cause "4 right, 0 wrong, 26 no answer" is given without
the full-coverage figure rule 20 requires (4 of 30 = 0.133), and "quote-checked Shimmer 4 right" is the calculator's
own 4 (QS C4 W0 A26 equals E, DECISIONS 11462). High for LinkedIn (see LinkedIn L-2), Medium here.

R1-10. Rows 51 and 52 (rationale wording fix): figures trace only to the private BETA_FINAL_TABLE (rows 11a, 11b), not
to a DECISIONS result line. They were scored by Sonnet sessions under D-1382 and D-1383 ("Opus okuyucu olmadan"), with
the rationale reader agree, third and final steps not run; the rows do not say so. Row 52: "5 right, 2 wrong, 11
abstained, 2 no reply (2 ... count as wrong)" counts the 2 both apart from and inside "wrong". Medium.

R1-11. Row 54, constrained decoding: "no separate result recorded in this release" is not true. Its rule 32 smoke ran
and FAILED (wrong form 3 of 5 on CLadder), and the 20 + 20 validation was therefore not launched (DECISIONS 11409).
Medium (a recorded negative presented as absent).

R1-12. Lines 35 to 36 and 87 to 89 against rows 49 to 52. "If more than 5 percent of the items lack the system's own
answer (empty, a default, or withheld), the figure is refused" sits beside figures with 106 of 144 and 26 of 30 items
unanswered. If abstentions are exempt, the text must say so; as written the README contradicts itself. Medium.

R1-13. Lines 58 to 61: the not-run 2x2 test explained in the results section; internal detail ("no model-side decline
path to switch", "a fixed part of the decoding"). Low.

R1-14. Lines 116 to 120, Phi-4 adapter: "0.8583 against 0.7895 for plain Shimmer on 247" sets an adapter run in the
training harness against the pipeline; the prereg shows both (section 1, lines 19 to 20). Left out: on the in-Shimmer
reading, quote-checked Shimmer without the adapter scored 0.8624 and with it 0.8578 (DECISIONS 11088, run not valid for
the adapter arm). Showing only the plain-Shimmer comparison when the current Shimmer is quote-checked is selective.
Medium.

R1-15. Lines 129 to 132, desk bullet. 90-plus words; "The alpha snapshot, public commit ce8854a on main, stays as it
was" is stale (public main is a53cd94 since 4 December); keyless warning said twice in a row ("opens every protected
route ... other computers are refused" then "Keyless for local trial only (loopback); a non-local address needs the
token"). ISSUE341 Text 1 finding 19, still open. Medium.

R1-16. Lines 140 to 144: "In a development measurement, a graph ... proposes new passage pairs on only 12 of 60
untouched ContraDoc documents" is a count with no model (KG_UNIT_COUNT, DECISIONS 11018), not a measurement; "only"
is self-belittling. Low.

R1-17. Line 16: a 40-word bullet with a dangling clause ("its development figures name the commit they were run at");
not native rhythm beside the other bullets. Line 31 "is kept as frozen as" is awkward. Low.

Verdict README: whole rewrite of "Status", "First results" and the paragraphs under the table (layered, rule breaks X1
to X3, missing strongest evidence X8); targeted edits elsewhere (desk bullet, adapter lines, knowledge-graph line).
"Fine-tuned local models" and "How figures are checked" need only targeted edits.

---

## Text 2: RELEASE_NOTE_v0.9-preview_TEXT.md

N-1. Line 9: "Release date: 3 December 2026 ... tag v0.9-preview, created at the public export commit on 4 December
2026". The tag was pushed 4 December 00:12 (c1e6723c); the date line and the tag line disagree for a reader. Also the
internal tag v1.0-beta and its package 1.0.0b1 are disclosed while the note says that tag "stays private". Low.

N-2. Lines 56 to 73 lag the README: no restore replay, no rationale wording rows, no ContraDoc split try (all in the
public README since 4 December 01:31, commit 26532b98). Line 72 says the split fix is "built but not yet measured",
but it ran on 6 documents with no success figure (DECISIONS 2026-12-04 01:07). Contradiction between texts. Medium.

N-3. Line 58 "Every figure names its Shimmer version", but C3 (line 61), all causal bullets (66 to 71) and the n41
line (72) name no commit. Medium.

N-4. Line 65 carries X1 and adds "closing this gap is the beta's first work"; line 61 to 64 carry X3. High (as X1, X3).

N-5. Line 72: "ContraDoc n41 (14 documents): the official figures 6, 6 and 8" gives no unit (documents right of 14)
and has no row in the README (CLOSING_CHANGES line 73). Medium.

N-6. Line 79 "Negotiation is validated on synthetic and public items only" against line 73 "negotiation validation:
not measured in this release". "Validated" overclaims. Medium.

N-7. Line 22 "New Shimmer ... built and switched off until measured": it was measured (dev36, three times). Stale. Low.

N-8. Line 95 "about 748 USD of the 765 USD ceiling": the final table records 751.30 USD at 01:10 on 4 December
(BETA_FINAL_TABLE line 4), and the 765 ceiling was lifted on 9 December (D-1384). Stale and below the record. Medium.

N-9. Line 29 "credentials and the desk access key stay in 1.0 (#340)": "stay" means the opposite of what is meant
("come in 1.0"). Lines 9 and 49 carry internal detail (billed minutes, USD, "suite_launch kind gate", reds by number)
an outside reader cannot use. Low.

N-10. Line 3, the status line of the draft, is itself a layered note ("filled on 4 December", "replaces ...
v1.0-beta_TEXT.md"); fine for a draft but must not ship. Low.

Verdict release note: targeted edits for the "What is in this release" block; whole rewrite of "Measured results"
(lags the README, carries X1, X2, X3) and the spend line.

---

## Text 3: MEDIUM_ARTICLE_DRAFT_20261203.md

M-1. Title option 2, line 16, and thesis line 40: X4. High.

M-2. Section 3, lines 57 to 60: X5. High.

M-3. Section 1, lines 25 to 33: the quote's section or table is still unknown (bracket note); the venue was corrected to
arXiv, but section 5 line 96 still says "the Oxford AAAI-27 paper", and the skeleton item 1 still says AAAI-27 AI
Alignment Track. A superseded passage kept beside its correction. Medium.

M-4. Section 4, lines 71 to 82: weak, development-only figures against the header's own rule (X6); CLadder line breaks
X2; "On the earlier development step, the causal calculator got 12 of 60 right and quote-checked Shimmer 20 of 60" has
no bare or cloud figure beside and no version. Corr2Cause "4 right, none wrong" lacks 4 of 30 at full coverage. Medium.

M-5. Line 85: X1. High.

M-6. Section 4 omits every strong result (X8). Section 5 is empty ("Not written yet"), section 8 is a bracket. The
draft is a skeleton with filled slots, not an article. Medium.

M-7. Section 7, line 118: "Building causal structure from text itself. Not measured in this release." The slot fill
reads as a stub, not a hypothesis. Low.

M-8. Header line 5: X7. Medium.

Verdict Medium: whole rewrite when the new results come (thesis, measure and evidence sections rest on claims the
records do not support; the literature section is unwritten).

---

## Text 4: LINKEDIN_PROJECT_SECTION_DRAFT_20261203.md

L-1. Lines 34 to 36: X1, stated as a property of "the latest versions", which is false (10 to 23 points). High.

L-2. Line 36 to 37: "on 30 new Corr2Cause items the causal calculator got 4 right and none wrong" without "26 of 30
unanswered". In a 2,000-character profile this reads as a clean success. High (overclaim by omission).

L-3. Lines 18 to 21 and 29: X4 and X5. High.

L-4. Line 36: X2. High.

L-5. Line 27 "Python decides every check that arithmetic can decide" drops "or a field" from the README; minor drift.
Line 29 "I am building" against the README's planned wording; fine. Low.

L-6. Line 6: X7; lines 14 to 16: the character count was never retaken after the fills (CLOSING_CHANGES line 28). Low.

L-7. The strongest evidence (X8) is absent; the evidence paragraph leads with figures that fall short. Medium.

Verdict LinkedIn: whole rewrite of the description (opening claim and evidence paragraph); the LoRA line and the skills
table can stay with targeted edits.

---

## Text 5: README_UPDATE_DRAFT.md

U-1. Line 32 "`VERSION` now reads 1.0.0b1": false; VERSION and CITATION.cff read 0.9.0. Medium.

U-2. Line 5: "TO_FILL(public commit after the push)" never filled, though the push record gives a53cd94 and tag commit
c1e6723c. Medium.

U-3. Sections 3 and 4 lag the README (no restore, rationale or split rows) and carry X1, X2, X3. Medium.

U-4. Line 34: "Fable reads, a non-Fable model fixes" is overtaken by D-1395 (Fable read as Opus high). Low.

U-5. The draft is a working file whose instructions say "Applied in README.md"; it duplicates the README and will drift
further. Low.

Verdict README update draft: retire it as record once the README rewrite is done; if kept, targeted edits (U-1, U-2).

---

## Text 6: NARRATIVE_SKELETON_20261203.md

S-1. Item 1, line 5: AAAI-27 venue and "weakens under in-context pressure and conflict" stated flatly; the same file's
citation check (line 27) corrects both. Superseded text kept above its correction. Medium.

S-2. Item 2, line 6: "closes this gap" (X4). High.

S-3. Item 3, line 7: "measures behaviour under pressure" (X5). High.

S-4. Item 4, line 8: "This evening's dev36 C2 ..." is time-bound and C2 has since been superseded by C3 and the restore
replay. Line 13: X7. Low.

Verdict skeleton: targeted edits (items 1 to 4); its tone rules stand and are the right yardstick for the others.

---

## Top 10 problems (by severity)

1. X1: "12 to 17 points behind the cloud" is a cross-version best-of composite with no DECISIONS source; latest versions
   are 10 to 23 points behind (README, release note, Medium, LinkedIn).
2. X2: CLadder "with background" in one row or sentence with the registered "graph withheld" 35 of 144, against D-1339
   and check 848 (all four outward texts).
3. X3: blind-reading paragraph keeps "C1 gives one coherent advice far more often", which the 21:21 re-read overturned,
   understates reader drift (0 to 24 on several arms) and shows C2's more favourable re-read only.
4. X4: "oversight ... closes / can close this gap" and "values trained into a model weaken under pressure": no measure
   supports the first, the cited paper does not say the second.
5. X5: "the negotiation benchmark measures behaviour under pressure": no such measure exists; the README says it
   "will measure" advice quality.
6. X8: the strongest true evidence (21 November untouched-item results, attempt 4 held-out M1, quote-gate SciTab result)
   is missing from every text, while weak development rows fill the README.
7. L-2 / R1-9: Corr2Cause "4 right, none wrong" without "26 of 30 unanswered" (0.133 at full coverage).
8. R1-11: the constrained-decoding row says "no separate result recorded"; the record shows its smoke gate failed.
9. N-2 / U-3: release note and README update draft lag the public README (restore, rationale, split rows missing; split
   fix called "not yet measured").
10. R1-12: the README says a figure is refused when over 5 percent of items lack an answer, beside figures with 74 to 87
    percent unanswered.

Per-text verdicts: README, whole rewrite of Status and First results, targeted edits elsewhere; release note, rewrite
"Measured results", targeted edits elsewhere; Medium, whole rewrite; LinkedIn, rewrite the description; README update
draft, retire; narrative skeleton, targeted edits.
