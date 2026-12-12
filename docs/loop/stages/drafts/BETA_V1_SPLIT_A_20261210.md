# What goes into the beta and what into 1.0 (proposal A, 10 December 2026)

A proposal to discuss. Nothing on GitHub was changed. It covers all 236 open issues.

## In short

| Place | Issues | What it means |
|---|---|---|
| **Beta** | 11 | Show Shimmer live, check it properly, find out how good it is |
| **1.0** | 32 | Make it something a stranger can install, use and trust |
| Later | 61 | Real ideas and small faults that should hold up neither |
| Close | 122 | Done, overtaken, or tied to Lambda |
| Stays as it is | 10 | The 8 transition issues, the rules page (#346), the closing rule (#87) |

**The beta would be five jobs, in this order.** It starts once RunPod works (#372, in the transition list).
1. The live negotiation simulation (#373).
2. The full check on the released code (#332), then the clean install on a fresh machine (#155 and #211, one job).
3. Getting the final test ready: proof that its items were never seen before (#301), a record that they are opened
   once (#295), a simple, pinned way of running (#345).
4. The final test: contradictions, table claims and negotiation, against the bare model and the cloud model on the
   same items (#259, #292), with the reasons for unanswered items read too (#352).
5. Small ablations, which show what each part of Shimmer adds (#305).

The beta is done when those figures are published, good or bad. No new feature goes in.

**1.0 would be five things.** It installs easily (#92, #154); the menu, chat and drafts work (#69, #70 and their small
faults); what it shows is right and readable (#104, #106, #284); personal data and access are safe (#313, #190, #340);
and a normal run is the real Shimmer (#344). Then it is launched (#285).

**Why close so many.** Most are steps of the October and November work plan that ended or changed. Three groups stand
out: the test plan on ContractNLI and CUAD, dropped in D-226; everything built for Lambda, retired in D-1433; and
things already done but left open (#321, #122, #339, #247). Each should be closed with its own sentence of evidence;
the table has a first version of it. Closing loses nothing, and any of them can be reopened.

**Money.** About 20 USD of the 40 at the expected figures, and close to 40 at the worst. The final test and the
ablations are most of it (the RunPod estimate, 0.27 USD an hour). The full check and install are my own guesses, about
1 USD together. If the cheap card lacks memory and the dearer one is needed, costs double: cut the ablations first. The
cloud model's answers are separate, about 15 USD of Claude API credit. 111.57 USD of that credit expires on 20
December, but the 61.69 USD you bought is enough, so there is no need to rush.

## Three choices that are yours

1. **How is the final test locked?** The old sealing only worked on Lambda. *I suggest* writing the rules down and
   fixing the code version beforehand, with a separate session doing the scoring. Rebuilding the seal for RunPod is
   large work, for protection few readers would notice. But your rules call for a sealed final test, so this needs
   your word.
2. **Whose computer is 1.0 for?** *I suggest* someone with a strong graphics card, or who rents a machine by following
   our guide. The other routes move to later: a rent button in the console (#212, large) and paid cloud models (#156,
   which go against your "open model only" rule). On 3 December you had put both in what is now the beta.
3. **Should a normal run include the quote check?** Today the README says Shimmer is the quote-checked system, but
   someone who runs it gets only half of that. The missing half is built and switched off; turning it on needs your
   constitution amendment. *I suggest* yes, in 1.0, if the final test supports it.

## Two gaps no issue covers

- The rule that a paid measurement must first pass its own reading check lost its enforcement when the Lambda tools
  went (OPEN_ITEMS, 10 December). It should be back before the final test; add it to #345.
- The full check already has 11 known failures (D-1306), and its tooling changed this week. #332 should say which
  failures are acceptable before it runs.

## Every open issue

Size: S up to a day, M a few days, L a week or more (my estimates). Costs marked only for rented machines; those
outside the beta are rough guesses. For issues to close, "Why" is a first draft of the closing comment.

| # | Issue | Now | Place | Why | Size | Rented machines, USD | Waits for |
|---|---|---|---|---|---|---|---|
| 1 | The preamble unit picks up two field labels from prose that no rule... | beta | later | Two extra labels no rule names; no wrong finding recorded | S | 0 |  |
| 2 | Every run makes one model call on the sheet header that Python... | beta | later | Costs one model call on one sample sheet, no wrong result | S | 0 |  |
| 3 | Gate check 256 failed once and nothing watches for it to fail again | beta | close | No second failure found in the records; check 256 is not among the 11 known reds of the 3 Dec gate (D-1306) |  |  |  |
| 5 | Rehearsal polarity folders keep the previous run's results and look... | beta | close | Its tool is retired: scripts/archived/ordinary_final_rehearsal.py (9451b3d9) |  |  |  |
| 6 | The label reader does not admit a comma inside a label, so one rule... | beta | later | Comma in a label on one sample sheet; OPEN_ITEMS 6 says measured, refused and contained | S | 0 |  |
| 8 | A side gate rewrites a tracked log file, so running it changes the... | beta | later | Still there (final_integration_no_generation_gate.py:32); a developer's side check only | S | 0 |  |
| 9 | A docstring in the pipeline cites the wrong gate check for LAW-III | beta | later | One wrong check number in a docstring; fix it when #12 touches the file | S | 0 | #12 |
| 12 | Em and en dashes remain in 32 files under scripts/, tools/ and config/ | beta | 1.0 | Still true: 23 Python files in scripts/ and tools/ hold em dashes; our own hard rule, public code | S | 0 |  |
| 14 | negotiation_r2_to_r3: the labels and answer key measure the corpus,... | beta | close | Old home-made case with known bad labels; the final tests do not use it. Leave a warning in docs/benchmarks |  |  |  |
| 15 | negotiation_r3_to_r4: same construction as TCR-001 and shares a... | beta | close | Fact on record; no published result rests on this case |  |  |  |
| 16 | clinical_reference: a convention was changed after results were seen | beta | close | Fact on record; nothing left to build |  |  |  |
| 17 | device_log_review: the test was edited in place after a run | beta | close | Fact on record; nothing left to build |  |  |  |
| 18 | device_log_review_clean: the clean twin was edited in place after a run | beta | close | Fact on record; nothing left to build |  |  |  |
| 20 | producer_coverage_amendment_v1: superseded and recorded as NOT_READY | beta | close | Replaced by v3, which is in benchmark/ |  |  |  |
| 21 | producer_coverage_amendment_v2: superseded, and all its labels are... | beta | close | Replaced by v3, which is in benchmark/ |  |  |  |
| 22 | machine_adjudication_v1: superseded by v2 | beta | close | Replaced by machine_adjudication_v2, in benchmark/ |  |  |  |
| 23 | auditor_external_relation_v1: appears superseded by v2, not yet... | beta | close | Replaced by tuning/auditor_external_relation_v2 |  |  |  |
| 24 | second_tuning_eval_runtime_v2: superseded by v2.1 | beta | close | Replaced by tuning/second_tuning_eval_runtime_v2_1 |  |  |  |
| 26 | An in-range value under a range the rule states costs a model call | beta | later | A wasted model call, no wrong result | S | 0 |  |
| 27 | No per-test settings are read from a test bundle | beta | later | For test authors, not users | M | 0 |  |
| 28 | Ten parser and scorer defects found while settling the input format | beta | 1.0 | A user's own files can meet these reader faults; at least one of ten is already fixed (BOM, text_extract.py:275) | M | 0 |  |
| 31 | Nothing hands a sealed run's folder to the scorer | beta | close | Overtaken: the sealed Lambda hand-over is retired (D-1433); light runs fetch results themselves |  |  |  |
| 34 | The contract-terms generator's twin is not a multi-round twin | beta | later | Test generator detail | S | 0 |  |
| 35 | The general cloud path's generated score command cannot find its... | beta | close | The old cloud path's score command; that route is retired (D-1433) |  |  |  |
| 36 | The Python-only baseline (B2) does not run the earlier-version... | beta | later | The Python-only baseline is not in the beta's tests | S | 0 |  |
| 37 | Five gaps left by the change that keeps answers on uncomputable plans | beta | later | Three of five parts closed in D-268; two small ones left | S | 0 |  |
| 38 | The reading agent's claim slot requires claim ids that real... | beta | 1.0 | Real documents lose the reading agent's claims; check first whether EXTRACTION-B already covers it | M | 0 |  |
| 40 | The scorer's twin comparison cannot read a Python-only run, which... | beta | later | The Python-only baseline is not in the beta's tests | S | 0 |  |
| 41 | A model's figure relation is kept on a unit that states no figures | beta | later | Shown marked as unchecked; never becomes an amendment | S | 0 |  |
| 42 | The S8 report must state that D-069's acceptance test could not see... | beta | close | A duty of the S8 report, which was replaced by the final test (#259) |  |  |  |
| 44 | Preregistration section 13 leaves duties for the S8 report on how... | beta | close | Same: S8 report replaced by #259 |  |  |  |
| 45 | A batch launch with --output-dir is always refused | beta | close | The batch launcher for Lambda; retired route (D-1433) |  |  |  |
| 46 | The multi-round strategic layer still sends the whole case in one... | beta | later | Only the old strategic request; the advisor took its place | M | 0 |  |
| 47 | The multi-round scorer does not check the operator's rule id | beta | later | Scorer detail for the old sample cases | S | 0 |  |
| 49 | A rule whose text names a document label pairs only with units... | beta | later | Found on CUAD, which was dropped (D-226); may matter for a user's rules later | M | 0 |  |
| 50 | negotiation_r2_to_r3 and negotiation_r3_to_r4: completeness rules... | beta | close | Old home-made cases, not used in the final tests |  |  |  |
| 51 | Run the S8 roles in separate sessions, so that no role sees what it... | beta | close | Process rule of the finished S8 stage; role sessions are now standard |  |  |  |
| 52 | Run checker rounds at the S5 close and at every later stage close | beta | close | Process rule of finished stages |  |  |  |
| 53 | Evaluate on both synthetic and real material in S8 | beta | close | Done: both kinds are measured and published (docs/RESULTS.md) |  |  |  |
| 54 | Reach a defensible result: frozen preregistration, S8 evaluation and... | beta | close | Overtaken by #259, the beta's final test |  |  |  |
| 55 | Rewrite the README against the code (S11) and finish every remaining... | beta | close | README rewritten and live (12afc2c, 1cd9dbb, D-1434); the package is #92 |  |  |  |
| 57 | Restore the agent settings file as the very last step of S14 | beta | later | Restore the laptop's agent settings once the work ends | S | 0 |  |
| 58 | Merge the loop branch into main and push it with the... | alpha | close | The alpha and the preview are out (v0.9-preview); public main is at ed4abcc or later |  |  |  |
| 61 | Re-weigh the remaining stages' progress weights by the evidence... | beta | close | Stage process, finished |  |  |  |
| 62 | Finish the brought-back S5 work: re-run the failed suite entries,... | beta | close | Old stage runs, never to be run again on Lambda |  |  |  |
| 63 | Run the look-back sweep at every stage close, before that stage's merge | beta | close | Replaced by the standing orphan watch (D-1428) |  |  |  |
| 64 | Run a look-back sweep over S0 to S13 before the S14 report | beta | close | Same as #63 |  |  |  |
| 69 | Run a real review and a real draft from the launcher menu on the... | beta | 1.0 | One real review and one draft from the menu; a stranger's first action | S | 0.5 | #211 |
| 70 | Drive the chat window (launcher menu option 2) and record what works | beta | 1.0 | The chat window must work or be removed from the menu | S | 0 | #115, #116 |
| 71 | Measure the FinDVer changes on development items: long filings in... | beta | close | FinDVer is not in the final test (#259 is ContraDoc, SciTab, negotiation) |  |  |  |
| 72 | Measure CUAD as a claim check on development contracts | beta | close | CUAD dropped for poor fit (D-226) |  |  |  |
| 73 | Report two labelled numbers, with and without advice counted, in... | beta | close | S8 report duty; current reporting rules are 20, 21 and 31 |  |  |  |
| 74 | Make preregistration version 3: re-size, checker attack, C0 run,... | beta | close | Preregistration version 3 overtaken by #259 |  |  |  |
| 75 | Measure the GNN and the deterministic baseline on a graph from a... | beta | close | The learned graph method failed twice (D-820); #261 holds any later try |  |  |  |
| 77 | Answer in the S14 report whether the public benchmarks are a fair... | beta | close | Answered by events: ContractNLI and CUAD dropped as unfair (D-226) |  |  |  |
| 78 | Make every development entry, B3 and B1, end with execution... | beta | close | Old development runs; every paid run now passes a smoke test first (rule 32) |  |  |  |
| 80 | Re-run every failed entry of L7, L8, L10 and L11, then L9a and L9b | beta | close | Old Lambda runs |  |  |  |
| 83 | Re-read free disk and purge the pip cache once S10 passes | beta | close | Disk is at 129 GB free; laptop cleanup is #368 |  |  |  |
| 84 | Gate each stage merge on the request-ledger check and on that... | beta | close | Stage process, finished |  |  |  |
| 87 | Close each issue only with a comment naming evidence the ledger... | beta | stays | A rule we should follow here: each closing gets its own evidence comment, never in bulk |  | 0 |  |
| 88 | Fail the stage gate when a stage milestone holds an open issue not... | beta | close | Stage process, finished |  |  |  |
| 90 | Request an outside audit at every stage close and fix every finding... | beta | close | Stage process; replaced by two independent reviewers |  |  |  |
| 92 | Build the Python package 0.1.0rc1 after the loop (stage S12,... | 1.0 | 1.0 | pip install is what a stranger expects; no pyproject.toml found | M | 0 | #285 |
| 94 | Run S5 launches two at a time where the order allows, and decide S8... | beta | close | Old launch order |  |  |  |
| 98 | Move the listed steps after v1 without dropping them | beta | close | A list of old moved steps; each has its own issue |  |  |  |
| 100 | preregistration version 3 on ContractNLI and SciTab, then the sealed... | beta | close | ContractNLI dropped (D-226); SciTab is in #259 |  |  |  |
| 102 | The envelope constraint can force a PRACTICE_AUDITOR explanation... | beta | close | Same fault as #106, keep that one |  |  |  |
| 103 | VERIFIER's one-item-per-reference list can run past 4,096 tokens | beta | later | Long reply cut off; recorded when it happens | M | 0 |  |
| 104 | A false Python missing_field amendment on a summary table read from... | beta | 1.0 | A wrong finding made by Python itself is the worst kind for a user | M | 0 |  |
| 105 | The multi-round strategic VERIFIER call is decoded under an envelope... | beta | later | Only the old strategic request | S | 0 | #46 |
| 106 | Under the envelope constraint PRACTICE_AUDITOR's forced explanation... | beta | 1.0 | A forced explanation is mostly wrong, and the reader sees it | M | 0.5 |  |
| 108 | Arm L counts only the Python children that report themselves | beta | close | Arm L ran on Lambda only; retired (D-1433) |  |  |  |
| 109 | The replies view does not show decoding-constraint intervention counts | beta | later | A count missing from one console view | S | 0 |  |
| 111 | Bring start_shimmer.bat up to date again at the loop's end | beta | 1.0 | Bring start_shimmer.bat up to date as the last 1.0 step | S | 0 | #154, #344 |
| 112 | Pass over the console views and launchers for S6's additions | beta | close | Folded into #69, the menu walk |  |  |  |
| 114 | A gate leaves an empty durable/ tree behind, so check 01's result... | beta | 1.0 | A stranger's self-check must give the same answer twice | S | 0 |  |
| 115 | The chat window loads the local model on the first request with no... | beta | 1.0 | Chat can exhaust a user's memory | S | 0 |  |
| 116 | The chat window sends the model raw text, not the instruct model's... | beta | 1.0 | Chat sends the model the wrong form; no chat template in chat.py | S | 0 | #70 |
| 117 | The chat window offers the model no qa action | beta | 1.0 | Chat's model cannot answer plain questions | S | 0 | #70 |
| 119 | The chat window's set cutoff writes a tracked config file | beta | 1.0 | Chat changes a tracked file (chat.py:286) | S | 0 | #70 |
| 120 | shimmer.sh hands /tmp paths to Python, which a Windows Python cannot... | beta | 1.0 | Start script fails in one Windows set-up (shimmer.sh:235, 259, 311) | S | 0 |  |
| 121 | A comment in pipeline.main calls the draft model the strong Claude model | beta | later | One wrong comment (pipeline.py:5643) | S | 0 | #12 |
| 122 | The loop's pinned-baseline helper writes a fixed date | beta | close | Fixed: amend_pinned_baselines.py now requires --date |  |  |  |
| 123 | shimmer.sh: a child process can consume piped input meant for the... | beta | 1.0 | Start script misreads piped answers | S | 0 |  |
| 124 | A local draft under the final profile is written by the tuned... | beta | 1.0 | Drafts are written by the wrong model setting | S | 0 |  |
| 125 | A draft memo cut at its output cap goes to review with nothing saying so | beta | 1.0 | A cut-off draft goes out with no warning | S | 0 |  |
| 127 | Check 313 copies the local remap of pipeline.main instead of calling it | beta | later | Test detail | S | 0 |  |
| 129 | Corrections to the format drafts held for the next preregistration... | beta | close | Tied to preregistration version 3, overtaken |  |  |  |
| 138 | Some request-ledger rows, the ledger's header and its count line are... | beta | close | Old request list, no longer the tracker (issues are, rule 7) |  |  |  |
| 139 | The cloud replay of EDITOR_CLERK's envelope constraint, promised in... | beta | close | Overtaken: ENVELOPE-B settled this agent another way |  |  |  |
| 140 | The README has no short hardware summary from S9 | beta | 1.0 | Say in the README what computer is needed; numbers come from #211 | S | 0 | #211 |
| 142 | Branch loop/s06c (the GNN laptop measurement) and its correction to... | beta | close | The branch is kept in the private backup; the method it measured failed (D-820) |  |  |  |
| 143 | Two old virtual environments kept in the main checkout have no... | beta | close | Laptop cleanup, covered by #368 |  |  |  |
| 144 | Multi-round movement records are always unknown, and nothing plans... | beta | close | Built since: CASE-QUESTIONS-A and POSITION-GAPS-A |  |  |  |
| 145 | The seeded review of model-written text is not evidenced for the... | beta | close | Evidence for one October run; cannot be recovered |  |  |  |
| 147 | The S8 report must give the sealed cost per correct FLAG item for... | beta | close | S8 report duty; costs are in PER_ITEM_TIME_COST_20261209 |  |  |  |
| 148 | The gate runs on a system-wide Python 3.12, not the project's... | beta | close | Accepted practice; the clean install (#155) tests the project's own set-up |  |  |  |
| 149 | Preregistration version 3 must state the S5 process departures... | beta | close | Preregistration version 3, overtaken |  |  |  |
| 150 | One full gate run covers several commits, though the gate should be... | beta | close | Accepted practice; the beta's full check is #332 |  |  |  |
| 151 | Two stage tags carry -open because their exit criteria are not yet met | beta | close | Old stage tags |  |  |  |
| 153 | The loop's gate memory floor was lowered from 4 GB to 2 GB and then... | beta | close | Overtaken by rule 17 (heavy checks run on rented machines) |  |  |  |
| 154 | The Docker image build and the offline container gate are not done:... | beta | 1.0 | Container install; the old Docker disk is off the laptop, so it starts fresh | M | 1 | #285 |
| 155 | The proof that a new clone installs and runs from the README alone... | beta | beta | Owner's decision: the clean install (one job with #211) | M | 0.5 | #332 |
| 156 | The Cloud path has not been run with real provider keys | beta | later | Contradicts rule 1 (open model only); owner's choice 2 | S | 0 |  |
| 158 | The money left does not cover every moved step after v1 | beta | close | Settled: Lambda closed at 783.82 USD (D-1442), RunPod limit 40 |  |  |  |
| 160 | Old commits may stay visible on GitHub through pull-request refs,... | beta | close | Folded into #162, one publication check |  |  |  |
| 161 | The pre-push guard is reached through core.hooksPath in an... | beta | later | The push guard lives in a private folder; laptop matter | S | 0 |  |
| 162 | After the history rewrite, outside documents cite old commit numbers... | beta | 1.0 | Check what of the old history is publicly visible before launch | S | 0 | #285 |
| 163 | Removing a binary file or a content hit from the history needs a... | beta | close | No such removal is wanted; reopen if #162 finds something |  |  |  |
| 164 | Roles are separated by sessions, not by separate operating-system... | beta | close | Accepted limit, stated |  |  |  |
| 166 | The later sealed evaluation (FinDVer, ContraDoc, CUAD-claim and the... | beta | close | FinDVer and CUAD-claim are no longer planned (D-226 for CUAD) |  |  |  |
| 167 | FinDVer development dry runs of up to five documents were not run | beta | close | FinDVer no longer planned |  |  |  |
| 168 | CUAD development dry runs on contracts 2 to 5, and CUAD-claim beyond... | beta | close | CUAD dropped (D-226) |  |  |  |
| 169 | The ContractNLI span-part cost was never measured on its own | beta | close | ContractNLI dropped (D-226) |  |  |  |
| 170 | The 10 USD reserve for infrastructure re-runs in the sealed... | beta | close | Old budget |  |  |  |
| 171 | The console's GET /reports route in the S7 plan was not built | beta | close | Not built, and the console already shows reports (CONSOLE-A) |  |  |  |
| 172 | Ignored files inside removed worktrees were lost, and their content... | beta | close | Cannot be recovered; deletions are now guarded (DELETE-SAFE-A) |  |  |  |
| 173 | Some check logs were not kept; their results live only in DECISIONS.md | beta | close | Cannot be recovered |  |  |  |
| 174 | Parallel patches, G1 and R1 before version 3 freezes | beta | close | Preregistration version 3, overtaken; the patches went in (INFRA-045, D-197) |  |  |  |
| 177 | Version 3: not-mentioned reachable, labels from silence reported apart | beta | close | ContractNLI dropped (D-226) |  |  |  |
| 179 | Nothing is pushed from the local repository between v1 and S14 item 8 | beta | close | Overtaken: public main takes plain pushes from a clean clone (#239, 10 Dec) |  |  |  |
| 181 | A carry check also fires on a unit whose opening row was mis-carried... | beta | later | Scoring detail for made-up cases | S | 0 |  |
| 182 | The new relations still get a judging call under semantic waves | beta | later | A wasted model call | S | 0 |  |
| 183 | The scorer's section for relations Python never writes has no... | beta | close | The scorer section has nothing to report, by its own title |  |  |  |
| 184 | G1's quote rule checks that a quote occurs, not that it bears on the... | beta | later | Needed only if doc_judge scores again; it matters more once #344 uses it | M | 0 |  |
| 185 | A G1 pass records the model it loaded but does not check it against... | beta | later | doc_judge record detail | S | 0 |  |
| 186 | The adapters' keys cannot tell a part kept only to mid-text from... | beta | later | Test key detail | S | 0 |  |
| 188 | Check 321's trace of who opens an answer key watches only open and... | beta | later | Widen one test | S | 0 |  |
| 190 | What the redaction's matcher does not read | 1.0 | 1.0 | Personal data the masking misses | M | 0 | #313 |
| 191 | A finding on a unit that ends inside a code block is shown after the... | beta | 1.0 | A finding shown in the wrong place in the reviewed document | S | 0 |  |
| 192 | A column figure below a band is conditional on its own column (open... | beta | later | A figure marked more cautiously than needed | S | 0 |  |
| 198 | Causal-readiness probe: plan, engine, runner and scorer (engineering... | 1.0 | close | Done as a measurement: results published in docs/RESULTS.md (12afc2c) |  |  |  |
| 199 | Benchmark adapters for one or two light benchmarks from other domains | beta | close | Done: SEM-TAB-FACTS, CLadder and Corr2Cause were added |  |  |  |
| 200 | The ontology unit-pair ranker passed its measurement but is not adopted | beta | later | Graph suggestions are off as shipped; needs an amendment | M | 1 |  |
| 201 | The technical report needs a checked rule for which figures may be... | beta | close | Done in substance: docs/loop/stages/REPORT_COMPARABILITY.md and FACTORS-A |  |  |  |
| 202 | The time study is written by hand; its tracked reader is not built | beta | later | Times are in PER_ITEM_TIME_COST_20261209; the automatic reader can wait | S | 0 |  |
| 204 | The asset upload's fixed 10,800 s scp limit fails when several... | beta | close | Lambda upload; weights now come from the hub (RunPod estimate) |  |  |  |
| 205 | The pre-read gate needs a held-out development set no attempt was... | beta | close | The pre-read gate was replaced by the final test (#259) |  |  |  |
| 207 | The judge's calibration includes order-control rows, so no threshold... | beta | close | Corrected in D-373; a threshold has been read since (D-918, D-1277) |  |  |  |
| 208 | The system read does not refuse thresholds that do not come from a... | beta | later | A safeguard for typed-in thresholds | S | 0 |  |
| 209 | Measure the cloud reference on the pre-read gate's items | beta | close | Folded into #292 |  |  |  |
| 211 | A clean install on a fresh rented machine, following the English... | beta | beta | Owner's decision: the clean install with one worked case (one job with #155) | M | 0.5 | #332 |
| 212 | The console's cloud mode: a real review on a rented machine started... | beta | later | Renting a machine from the console must be rebuilt for RunPod; owner's choice 2 | L | 1 | #372 |
| 213 | Run the worked cases again on the product as it stands, by the... | beta | close | Tied to the Lambda console and an 11 November date; #211 runs one worked case |  |  |  |
| 215 | Standing orders | beta | close | Duplicate of the rules page #346; parts still describe Lambda |  |  |  |
| 216 | Every benchmark and probe item set needs a leakage proof before its... | beta | close | Folded into #301 |  |  |  |
| 218 | The ontology's update rule is not yet calibrated, and the system... | beta | close | Measured 27 November: the learning curve is on the issue |  |  |  |
| 219 | Opt-in ontology updates on a user's own material, after deployment | beta | later | Set by the owner for after deployment | L | 0 |  |
| 220 | One current standard, a sweep for contradictions and orphans against... | beta | close | Overtaken by RULES_20261201.md and the orphan watch (D-1428) |  |  |  |
| 221 | Requests recorded privately: ledger ids D-S105.3, D-S117.1,... | beta | later | Private items; the owner's own list should settle them | S | 0 |  |
| 223 | The fresh-read scorer's lane fails its checks on the merged tree,... | beta | close | The fresh read is no longer planned (D-592 note on the issue) |  |  |  |
| 224 | Producer and auditor replacement attempts under their committed rules | beta | close | Old training attempts behind a gate that no longer exists |  |  |  |
| 225 | Record discipline: corrections from the look-back, a status-evidence... | beta | close | Clock rule and records in force; what is left is habit |  |  |  |
| 226 | The progress page: four series per benchmark, the scoreboard fields... | beta | close | Rebuilt 20 November (1277050c); a status page, not a release item |  |  |  |
| 229 | Builds and bundles that carry an old B1 prompt digest must be... | beta | close | The old sealed packages are retired |  |  |  |
| 232 | Train every model in the run-time form of its own roles; the current... | beta | later | Training; no money in the 40 USD | L | 5 or more |  |
| 233 | Every model-backed role through design, roles, training where it... | beta | later | Same programme as #232 | L | 5 or more | #232 |
| 239 | Regular code pushes with a pre-push scan, tags and .gitignore | beta | close | Working: main carries the preview and later updates |  |  |  |
| 240 | Six rules for long jobs on the laptop: GPU queue, the check-310... | beta | close | Laptop rules, replaced by rules 17, 18 and 25 |  |  |  |
| 241 | Speed-ups that cost no accuracy: batched judging calls, long... | beta | later | Speed; the 10 December comparison is in the timing record | M | 2 |  |
| 242 | established PII and secret-scan tools beside ours (Presidio;... | 1.0 | later | Outside tools as a second look; pick up with #313 only if it is weak | S | 0 | #313 |
| 243 | lm-sys llm-decontaminator as a second contamination check beside... | 1.0 | later | A second leakage tool; nice to have | S | 0 |  |
| 244 | packaging: BLAKE3 seals, sealing on Lambda with laptop-computed... | 1.0 | close | Faster seals on Lambda; the route is retired |  |  |  |
| 246 | Retry a refused or truncated extraction request with smaller requests | beta | close | Built: the changed-input retry (b906ae90) |  |  |  |
| 247 | Declare SPEECH_ACT_TAGGER and LEGAL_ANALYST envelopes under the... | beta | close | Both agents are declared in config/envelope_decoding.json |  |  |  |
| 248 | Agent-assignment layer per unit, with the rule floor | beta | close | Built: ASSIGN-A is in force |  |  |  |
| 249 | Agent-need voter: local Qwen P(yes) (GLiClass out, D-587) | beta | later | Optional model vote on which agents to run; no user need shown | M | 1 |  |
| 250 | LAW-III as self-revision, then external audit: reconfigure the... | beta | 1.0 | The outside-audit rule (INFRA-054) is in the constitution, but its check found gaps; confirm or state them | M | 0 |  |
| 252 | Field-standard sealing and sealing on Lambda | beta | close | Lambda sealing; retired (D-1433) |  |  |  |
| 254 | NOT ENOUGH INFO decided from evidence | beta | later | Better "cannot tell" answers on tables; quality work after the final test | M | 2 |  |
| 255 | Instruction optimisation on the development set (MIPROv2-style) | beta | later | Automatic prompt tuning | L | 3 |  |
| 259 | the full-set final test (half-size ContraDoc and SciTab) and the... | beta | beta | The beta's one real question: how good is it on unseen items | M | 8 (at most 19) | #373, #332, #301 |
| 260 | SEM-TAB-FACTS as development material for NOT ENOUGH INFO | alpha | close | Done: SEM-TAB-FACTS is in and measured (README, 409 statements) |  |  |  |
| 261 | a learned update method for the ontology (pair-aware model); two GNN... | beta | later | Two attempts failed (D-820); must not hold the beta | L | 2 |  |
| 262 | Negotiation advisor test set from public multi-round negotiations | alpha | close | The pilot set exists and was read; #259 runs the negotiation test |  |  |  |
| 263 | Usage cut: CLAUDE.md slimmed, fewer concurrent agents, cheaper... | beta | close | Done: the rules file is slim; token care is standing practice |  |  |  |
| 264 | vLLM everywhere on Lambda once it passes its bar: propagation list... | beta | close | Titled for Lambda; vLLM on RunPod is inside #372 |  |  |  |
| 265 | Auto-Ontology as an alternative builder of the default ontology: fit... | beta | later | Another way to build the graph; must not hold the beta | M | 1 |  |
| 266 | Automated sweep of regenerable project files | beta | close | Built: DISK-SWEEP-A; disk is no longer short |  |  |  |
| 267 | Private off-laptop backup of branches and tags | beta | close | Built and running; new backups are #357 |  |  |  |
| 270 | K4 (a stronger reader) is held: plan only, no money on the judging model | beta | later | A stronger reader; held by the owner, no money | M | 2 |  |
| 271 | One custom negotiation benchmark: pilot, track A (about 40 items),... | alpha | close | The benchmark exists and is published in RESULTS.md; its test is in #259 |  |  |  |
| 276 | Laptop memory budget: heavy steps go to Lambda, at most 3 helpers | beta | close | Laptop memory rule, replaced by rules 17, 18 and 25 |  |  |  |
| 277 | Ledger lock held only for the consistency checks, never across a... | beta | close | No refusal in the last records (D-1232); reopen if it returns |  |  |  |
| 278 | operator-given red lines (the party's mandate), used with red lines... | beta | 1.0 | A person gives their own red lines: the one new negotiation feature worth having | M | 1 |  |
| 279 | No answer dropped for its form: tolerant parsers and scorers... | beta | close | Built: ANSWER-FORM-A and EMPTY-TAG-A |  |  |  |
| 281 | Capability audit of 15 November: input and logic hard-coded to one... | beta | 1.0 | Remaining input gaps (most of the 16 are done, four larger ones are not); refuse openly what is not read | M | 0 | #28 |
| 282 | Conditional gate checks: each check runs under the conditions it... | beta | later | Cheaper self-check; do the two repeated checks then | S | 0 | #332 |
| 283 | Reinforcement learning for the judge: deferred, not started | beta | later | Reinforcement learning, deferred by the owner | L | 5 or more | #232 |
| 284 | Next development goal: recall of findings and output that makes... | 1.0 | 1.0 | Findings a reader understands: the quality bar for 1.0, set from the beta's result | M | 0 | #259 |
| 285 | Productize and launch the product publicly | 1.0 | 1.0 | The launch itself, with a small outside trial | L | 0 | #92, #154, #344 |
| 286 | Research the cost and time of the end to end verifier step (V1)... | beta | close | Estimate for an option nobody is pursuing |  |  |  |
| 287 | Explain what the two reported scores 0.9495 and 0.9514 measure | beta | close | Two October-era scores no longer shown; one line in the closing comment is enough |  |  |  |
| 291 | claim_classifier names its provider model in code, against the... | beta | 1.0 | Still there: claim_classifier.py:112 names gpt-4o; breaks our own rule | S | 0 |  |
| 292 | re-measure the cloud and bare models on the same items as Shimmer | beta | beta | The final test needs the bare and cloud models on the same items. Cloud: about 15 USD of API credit | S | 2 (inside #259) | #259 |
| 294 | Synthetic items for development and pilots when real data runs short | beta | close | Built: NEG-SYNTH-A, sets already used |  |  |  |
| 295 | A counter per item set: how many times it was looked at, and which... | beta | beta | Proves the final test was opened once | S | 0 | #259 |
| 298 | Steps that could stall on laptop RAM or disk run on Lambda | beta | close | Titled for Lambda; rule 25 says the same for any rented machine |  |  |  |
| 300 | Data loss on the build machine (16 Nov): recovery, guard and backup | beta | close | Recovered and guarded (safe_delete); the new backup is #357 |  |  |  |
| 301 | Leakage check for a future evaluation set after the 16 November loss | beta | beta | Leakage proof of the final items, before they are opened | S | 0 to 1 |  |
| 302 | Launch hazards of 16-17 November: targets file, moved launch record,... | beta | close | Lambda launch hazards; the tools are archived (9451b3d9) |  |  |  |
| 303 | Session start hook crash on Turkish text, and a compliance checker... | beta | close | Hook fixed (264a6906); the old task is disabled |  |  |  |
| 305 | the ablations | beta | beta | Small ablations (D-1393); first thing cut if money runs short | M | 9 (at most 15) | #259 |
| 306 | CLadder and Corr2Cause as further benchmarks, with an internal... | 1.0 | later | Development results are out; a larger causal test can wait | M | 2 |  |
| 308 | path-count link suggestion on the knowledge graph, rule written... | 1.0 | later | Optional graph method; do not let it hold 1.0 | M | 1 |  |
| 309 | flag legally significant changes between source and proposed text | beta | later | Legal-change warning: the check is in the code, off; measure after the final test | M | 1 |  |
| 312 | counterfactual step in the negotiation game (other tables and the... | beta | later | Built and off; unmeasured option | M | 1 |  |
| 313 | personal data checks, masking and the sensitive mode, built and tried | 1.0 | 1.0 | A stranger's documents hold personal data; today the layer is off | L | 0 |  |
| 320 | set production with almost no Claude usage (open model on a rented... | beta | later | The beta needs no new set | L | 1 | #372 |
| 321 | a refused table extraction is never asked again (C09) | beta | close | Landed 29 November (0c7ee476, D-1086) |  |  |  |
| 322 | stepwise reasoning steps run to their output cap and are mislabelled... | beta | later | The stepwise method is off as shipped | S | 0 |  |
| 323 | declare table or passage comparison in an operator rule when one... | beta | later | Waits for a rule of the owner's that needs it | S | 0 |  |
| 327 | launcher fixes from the 24 November launches (ssh retries, archive... | beta | close | Lambda launcher; retired (D-1433) |  |  |  |
| 330 | larger SciTab set and an extra table-claim set as development... | beta | later | More development items; not needed for the final test | M | 2 |  |
| 332 | freeze, general check and re-seal (twice in beta) | beta | beta | Owner's decision: the full check on the released code. Reword: no re-seal (choice 1) | S | 0.5 | #372 |
| 335 | red lines read out of the document text | beta | later | Red lines found by the model; first let people state their own (#278) | M | 1 | #278 |
| 339 | the archive closure proof did not follow modules loaded by file path... | beta | close | Fixed: archive_closure.py follows file-path loads (line 282, D-970) |  |  |  |
| 340 | review desk access key, credentials and security (moved from the beta) | 1.0 | 1.0 | Access key for the review screen, before anyone puts it on a network | M | 0 |  |
| 342 | OLMo retry with Olmo-3-7B-Instruct for set generation and as a... | none | later | A small open model for making sets | M | 2 |  |
| 344 | answer-quality changes after the beta (layer removal, quote gate in... | none | 1.0 | Keep one part: the quote check inside a normal run (choice 3). The other five parts are research, later | M | 1 | #259 |
| 345 | lighter run locking (commit, image digest, provenance file) and... | none | beta | The light, pinned way of running: the final test needs it on RunPod | S | 0 | #372 |
| 346 | 1 December 2026 working rules | none | stays | The rules page; stays pinned, belongs to no release |  | 0 |  |
| 347 | Shimmer harness adapter (LoRA on Phi-4 for the layer roles),... | none | later | Training an adapter; not adopted (D-1190) | L | 3 | #232 |
| 348 | Negotiation chunk run takes about 90 minutes against a 43-minute... | none | close | Lambda timing; the forecast was corrected (D-1259); measure afresh on RunPod |  |  |  |
| 349 | Knowledge graph for v1.0: entity and event graph that grows as... | beta | later | The document graph proposed pairs on few documents; a research idea | L | 0 |  |
| 351 | Negotiation measure: advice quality measures (own position, red... | none | close | The measures are built and published (12afc2c); #259 uses them |  |  |  |
| 352 | justified abstention bonus beside every benchmark score | beta | beta | The owner's rule for the full-set test; two Opus readers instead of Fable (D-1395) | S | 0 | #259 |
| 357 | Transition: first full OneDrive backup, then a daily one | transition | stays | Transition: backup run in progress |  | 0 |  |
| 363 | Transition, cut 2b: switch off the daily backup to the previous store | transition | stays | Transition |  | 0 | #357 |
| 366 | Transition, cut 3: remove retired provider, backup and container code | transition | stays | Transition |  | 0 |  |
| 367 | Transition, cut 4: bring rules, settings and the spend record up to date | transition | stays | Transition |  | 0 |  |
| 368 | Transition: prune local copies already archived to OneDrive | transition | stays | Transition |  | 0 | #357 |
| 369 | Transition: retire the previous cloud store as a backup target | transition | stays | Transition; only for the list the owner approves |  | 0 | #357 |
| 370 | Transition: withdraw the copy tool's cloud permissions | transition | stays | Transition |  | 0 | #369 |
| 372 | Transition: RunPod setup | transition | stays | Transition; the only one the beta waits for |  | 1 (at most 2) |  |
| 373 | live negotiation simulation, on the research preview version 0.9.0 | beta | beta | Owner's decision: the first task | M | 0.4 (at most 1.1) | #372 |
