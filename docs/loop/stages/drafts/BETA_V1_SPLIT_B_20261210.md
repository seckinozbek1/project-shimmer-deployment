# What goes into the beta and what into 1.0: second proposal (10 December 2026)

Draft for the owner. Written without opening the first proposal. Nothing was changed on GitHub. The list is the 236 issues open at the time of writing.

## In plain words

**The beta settles what Shimmer answers. 1.0 settles whether a stranger can use it.** Anything that changes an answer is fixed before the final tests, and then left alone, so the beta's figures stay true for 1.0.

| Place | Issues | What it is |
|---|---|---|
| Beta | 20 | The live negotiation, the few wrong answers worth fixing, the two carried checks, the final tests. Five of these are backup housekeeping already under way |
| 1.0 | 24 | Clean install, honest first screen, working start menu, no dead buttons |
| Later | 89 | Real, but nobody would miss it in 1.0 |
| Close | 103 | Done, dead with Lambda, or part of the autumn plan |

**Beta order:** RunPod trial, live negotiation, four fixes (#104, #49, #41, #38), quote check switched on in a normal run (#344), one freeze and full check, final tests, install proof.

**What would embarrass 1.0:**

1. **The program a stranger starts is not the one we measured.** A normal run gives the pipeline only; the quote check with the bare model's answer behind it is off. This is the most important fix.
2. **Our own check shows 11 known failures**, and a run needs two override switches to start.
3. **The chat window can freeze a laptop**, and the cloud button calls a service we left.
4. **Most people have no 24 GB graphics card.** Their way in is provider keys, and that has never been run.

**Closing.** Nearly half the list is the old plan and the Lambda route. The surest are #321, #247, #55, #179, #204, #158 and #83. Each row says how sure.

**Money.** Trial up to 5, negotiation about 2, smaller beta runs about 5, final tests 8 expected and 19 at most: about 20, at worst 31 of the 40 USD. About 1 more for 1.0. My own sums on the RunPod estimate of 10 December, which no run has confirmed.

## The owner's choices

1. **Privacy in 1.0.** Ship with masking off and say so on the first screen (my choice: days, not weeks), or hold 1.0 until it is on and tested.
2. **The old autumn evaluation** (contracts and finance sets). Drop it for good (my choice), or keep it alive with money beyond the 40 USD. About 40 closures rest on this.
3. **What is left of the 40 USD after the final tests.** Keep it as a reserve for a failed run (my choice), or spend it on the small ablations (#305).

## Every open issue

Size: S is up to a day, M a few days, L more than a week. "Very sure", "sure" and "fairly sure" are my confidence that a close is right. I did not re-run any code; a "later" bug may already be fixed.

| # | Title | Place | Why | Size | Machine cost | Depends on |
|---|---|---|---|---|---|---|
| 38 | The reading agent's claim slot requires claim ids that real ... | beta | The reading agent refuses every claim on real documents; check it is still so, then fix or say so | M | under 1 USD | before #332 |
| 41 | A model's figure relation is kept on a unit that states no figures | beta | A figures complaint kept on a text with no figures; small to refuse | S | none | before #332 |
| 49 | A rule whose text names a document label pairs only with units ... | beta | A rule naming a label is silently never asked; reads as "nothing found" | M | none | before #332 |
| 104 | A false Python missing_field amendment on a summary table read ... | beta | A false amendment written by Python: the one thing the README promises is safe | M | none | before #332 |
| 155 | The proof that a new clone installs and runs from the README alone ... | beta | Owner's carried check: install from the README alone | M | about 1 USD | #148, last tree |
| 211 | A clean install on a fresh rented machine, following the English ... | beta | Owner's carried check: install on a fresh machine, one worked case | M | about 1 USD | #155, #372 |
| 216 | Every benchmark and probe item set needs a leakage proof before ... | beta | Every final set needs its leakage proof first | M | about 1 USD | before #259 |
| 259 | the full-set final test (half-size ContraDoc and SciTab) and the ... | beta | The README says the beta runs the final tests; D-1255 and D-1374 put the full pass here | L | 8 USD expected, 19 at most | #344, #352, #216, #332 |
| 301 | Leakage check for a future evaluation set after the 16 November ... | beta | Old fingerprints were lost; the final sets must say how they were checked | S | none | with #216 |
| 332 | freeze, general check and re-seal (twice in beta) | beta | Owner's carried check. The old text names Lambda; now one freeze, one full check on the tagged tree | M | 0 to 1 USD | every beta code change |
| 344 | answer-quality changes after the beta (layer removal, quote gate ... | beta | Only its item 2: a normal run must give the answer we measure. The step is built and ratified (INFRA-059) but off | M | about 1 USD | before #332 |
| 351 | Negotiation measure: advice quality measures (own position, red ... | beta | The negotiation measures the final test will use | S | none | before #259 |
| 352 | justified abstention bonus beside every benchmark score (D-1310, ... | beta | Owner's order (D-1310): every table needs it, so before the final tests | M | none | before #259 |
| 357 | Transition: first full OneDrive backup, then a daily one | beta | Housekeeping under way, own milestone; blocks no product work | S | none | none |
| 363 | Transition, cut 2b: switch off the daily backup to the previous store | beta | Housekeeping, own milestone | S | none | #357 |
| 368 | Transition: prune local copies already archived to OneDrive | beta | Housekeeping, own milestone; needs the owner's yes per batch | S | none | #357 |
| 369 | Transition: retire the previous cloud store as a backup target | beta | Housekeeping, own milestone; owner's exact list | S | none | #357 |
| 370 | Transition: withdraw the copy tool's cloud permissions | beta | Housekeeping, own milestone | S | none | #369 |
| 372 | Transition: RunPod setup | beta | Nothing paid can run without it; finish the first model trial | M | 5 USD ceiling | owner's yes |
| 373 | beta, first task: live negotiation simulation, on the research ... | beta | Owner's first task | M | about 2 USD (my guess) | #372 |
| 70 | Drive the chat window (launcher menu option 2) and record what works | 1.0 | Chat window: try it, then fix or take it off the menu | S | none | #115, #116 |
| 111 | Bring start_shimmer.bat up to date again at the loop's end | 1.0 | The Windows start file must match the final tree | S | none | last tree |
| 114 | A gate leaves an empty durable/ tree behind, so check 01's result ... | 1.0 | One of the causes of a check that changes its answer | S | none | #282 |
| 115 | The chat window loads the local model on the first request with no ... | 1.0 | Chat loads a 7B model with no memory check; can freeze a laptop | S | none | or remove chat |
| 116 | The chat window sends the model raw text, not the instruct model's ... | 1.0 | Chat sends the model the wrong form of prompt | S | none | or remove chat |
| 117 | The chat window offers the model no `qa` action | 1.0 | Chat cannot answer "why was this flagged" well | S | none | or remove chat |
| 119 | The chat window's set cutoff writes a tracked config file | 1.0 | Chat changes a tracked settings file | S | none | or remove chat |
| 120 | `shimmer.sh` hands `/tmp` paths to Python, which a Windows Python ... | 1.0 | Start script can fail on Windows Git Bash | S | none | none |
| 123 | shimmer.sh: a child process can consume piped input meant for the ... | 1.0 | Start script can swallow the answers typed into it | S | none | none |
| 124 | A local draft under the final profile is written by the tuned ... | 1.0 | A local draft is written by a model trained for another job | M | under 1 USD | none |
| 125 | A draft memo cut at its output cap goes to review with nothing ... | 1.0 | A draft cut short is passed on as if whole | S | none | none |
| 140 | The README has no short hardware summary from S9 | 1.0 | README does not say what machine is needed; only a link | S | none | #211's figures |
| 148 | The gate runs on a system-wide Python 3.12, not the project's ... | 1.0 | The check runs on system Python, not what a stranger installs | S | none | #155 |
| 154 | The Docker image build and the offline container gate are not ... | 1.0 | INSTALL gives container commands nobody has run: prove or remove | M | 0 to 1 USD | #372's image |
| 156 | The Cloud path has not been run with real provider keys | 1.0 | Most strangers have no large graphics card, so they will use provider keys; that path has never run | M | about 2 USD API, no machine | #291 |
| 190 | What the redaction's matcher does not read | 1.0 | The limits of masking, written for the reader; no more matcher work | S | none | #313 |
| 212 | The console's cloud mode: a real review on a rented machine ... | 1.0 | The button drives Lambda, which is gone. For 1.0 only switch it off and fix the guides; rebuild later | S | none | #366 |
| 282 | Conditional gate checks: each check runs under the conditions it ... | 1.0 | The check shows 11 known failures and 6 skips; a stranger reads "broken". Fix or explain each | M | none | #332 |
| 291 | claim_classifier names its provider model in code, against the ... | 1.0 | The same path still names gpt-4o in code (claim_classifier.py line 112) | S | none | none |
| 313 | personal data checks, masking and the sensitive mode, built and tried | 1.0 | Privacy layer ships off and runs need two override switches: switch on, or say so on screen one | L | none | owner's privacy choice |
| 323 | declare table or passage comparison in an operator rule when one ... | 1.0 | No shipped rule asks for table or passage comparison, so a stranger never sees them; ship one example rule | S | none | owner's rule text |
| 340 | review desk access key, credentials and security (moved from the beta) | 1.0 | Keyless desk is fine on one's own machine; need a key, or a plain refusal elsewhere that is tested | M | none | owner's privacy choice |
| 366 | Transition, cut 3: remove retired provider, backup and container code | 1.0 | A stranger should not meet dead Lambda code and guides | M | none | after #332's beta freeze |
| 367 | Transition, cut 4: bring rules, settings and the spend record up ... | 1.0 | Same, for rules and settings | S | none | #366 |
| 1 | The preamble unit picks up two field labels from prose that no ... | later | Wrong field labels from prose; small noise | S | none | after 1.0 |
| 2 | Every run makes one model call on the sheet header that Python ... | later | One wasted model call per run | S | none | after 1.0 |
| 3 | Gate check 256 failed once and nothing watches for it to fail again | later | A check that failed once | S | none | after 1.0 |
| 5 | Rehearsal polarity folders keep the previous run's results and ... | later | Developer rehearsal folder | S | none | after 1.0 |
| 6 | The label reader does not admit a comma inside a label, so one ... | later | A label with a comma; documented limit | M | none | after 1.0 |
| 8 | A side gate rewrites a tracked log file, so running it changes the ... | later | A side check rewrites a log | S | none | after 1.0 |
| 9 | A docstring in the pipeline cites the wrong gate check for LAW-III | later | A wrong comment; touching it moves a pinned hash | S | none | after 1.0 |
| 12 | Em and en dashes remain in 32 files under scripts/, tools/ and config/ | later | Dashes in old comments; no reader sees them | S | none | after 1.0 |
| 14 | negotiation_r2_to_r3: the labels and answer key measure the ... | later | Old test set measures itself; list it as not evidence | S | none | after 1.0 |
| 15 | negotiation_r3_to_r4: same construction as TCR-001 and shares a ... | later | As #14 | S | none | after 1.0 |
| 16 | clinical_reference: a convention was changed after results were seen | later | As #14 | S | none | after 1.0 |
| 17 | device_log_review: the test was edited in place after a run | later | As #14 | S | none | after 1.0 |
| 18 | device_log_review_clean: the clean twin was edited in place after ... | later | As #14 | S | none | after 1.0 |
| 26 | An in-range value under a range the rule states costs a model call | later | A wasted model call | S | none | after 1.0 |
| 27 | No per-test settings are read from a test bundle | later | Per-test settings; nobody asks | M | none | after 1.0 |
| 28 | Ten parser and scorer defects found while settling the input format | later | Ten parser and scorer defects; take out the ones a user meets if #211 shows any | M | none | after 1.0 |
| 31 | Nothing hands a sealed run's folder to the scorer | later | Scoring convenience for sealed runs | S | none | after 1.0 |
| 34 | The contract-terms generator's twin is not a multi-round twin | later | A generator's twin | M | none | after 1.0 |
| 35 | The general cloud path's generated score command cannot find its ... | later | A score command for a set with no key in a fresh copy | S | none | after 1.0 |
| 36 | The Python-only baseline (B2) does not run the earlier-version ... | later | The Python-only comparison arm | M | none | after 1.0 |
| 37 | Five gaps left by the change that keeps answers on uncomputable ... | later | Five small gaps, none shows a wrong amendment | M | none | after 1.0 |
| 40 | The scorer's twin comparison cannot read a Python-only run, which ... | later | Scoring tool gap | S | none | after 1.0 |
| 45 | A batch launch with --output-dir is always refused | later | A refused option of the retired launcher | S | none | after 1.0 |
| 46 | The multi-round strategic layer still sends the whole case in one ... | later | A long call only when strategy is asked for | M | none | after 1.0 |
| 50 | negotiation_r2_to_r3 and negotiation_r3_to_r4: completeness rules ... | later | As #14 | S | none | after 1.0 |
| 92 | Build the Python package 0.1.0rc1 after the loop (stage S12, ... | later | A clone installs; a package helps later | M | none | after 1.0 |
| 102 | The envelope constraint can force a PRACTICE_AUDITOR explanation ... | later | Over-long explanation; run survives | M | none | after 1.0 |
| 103 | VERIFIER's one-item-per-reference list can run past 4,096 tokens | later | Over-long list; run survives | M | none | after 1.0 |
| 105 | The multi-round strategic VERIFIER call is decoded under an ... | later | Unmeasured corner | M | none | after 1.0 |
| 106 | Under the envelope constraint PRACTICE_AUDITOR's forced ... | later | Forced explanations often wrong; already marked as not checked | M | none | after 1.0 |
| 109 | The replies view does not show decoding-constraint intervention counts | later | A missing count on a view | S | none | after 1.0 |
| 112 | Pass over the console views and launchers for S6's additions | later | A look over old console views | S | none | after 1.0 |
| 121 | A comment in `pipeline.main` calls the draft model the strong ... | later | A wrong comment (still there) | S | none | after 1.0 |
| 122 | The loop's pinned-baseline helper writes a fixed date | later | A fixed date in a helper | S | none | after 1.0 |
| 127 | Check 313 copies the local remap of `pipeline.main` instead of ... | later | A check copies code | S | none | after 1.0 |
| 144 | Multi-round movement records are always `unknown`, and nothing ... | later | Movement always "unknown"; say so in the guide | M | none | after 1.0 |
| 160 | Old commits may stay visible on GitHub through pull-request refs, ... | later | Old commits visible through GitHub: the owner should look once, no code | S | none | after 1.0 |
| 161 | The pre-push guard is reached through core.hooksPath in an ... | later | A push guard in a private folder | S | none | after 1.0 |
| 163 | Removing a binary file or a content hit from the history needs a ... | later | Removing a file from history; only if the owner names one | S | none | after 1.0 |
| 171 | The console's GET /reports route in the S7 plan was not built | later | A console page not built | S | none | after 1.0 |
| 181 | A carry check also fires on a unit whose opening row was ... | later | A second flag on a truly wrong row | S | none | after 1.0 |
| 182 | The new relations still get a judging call under semantic waves | later | A wasted model call | S | none | after 1.0 |
| 183 | The scorer's section for relations Python never writes has no ... | later | A report section with nothing in it | S | none | after 1.0 |
| 184 | G1's quote rule checks that a quote occurs, not that it bears on ... | later | A quote can be real but beside the point; the limit is stated | M | none | after 1.0 |
| 185 | A G1 pass records the model it loaded but does not check it ... | later | Development tool check | S | none | after 1.0 |
| 186 | The adapters' keys cannot tell a part kept only to mid-text from ... | later | A scoring detail | S | none | after 1.0 |
| 188 | Check 321's trace of who opens an answer key watches only open and ... | later | A check's blind spot | S | none | after 1.0 |
| 191 | A finding on a unit that ends inside a code block is shown after ... | later | A finding shown one unit late inside code | S | none | after 1.0 |
| 192 | A column figure below a band is conditional on its own column ... | later | A figure held back, not a wrong one | M | none | after 1.0 |
| 198 | Causal-readiness probe: plan, engine, runner and scorer ... | later | Causal probe; calculator has results without it | M | none | after 1.0 |
| 200 | The ontology unit-pair ranker passed its measurement but is not ... | later | Knowledge graph; off as shipped | M | none | after 1.0 |
| 201 | The technical report needs a checked rule for which figures may be ... | later | Which figures may be compared; README already keeps to it | S | none | after 1.0 |
| 202 | The time study is written by hand; its tracked reader is not built | later | Time study script | S | none | after 1.0 |
| 207 | The judge's calibration includes order-control rows, so no ... | later | Calibration tool defect; no shipped threshold depends on it, as far as I read | S | none | after 1.0 |
| 208 | The system read does not refuse thresholds that do not come from a ... | later | As #207 | S | none | after 1.0 |
| 218 | The ontology's update rule is not yet calibrated, and the system ... | later | Knowledge graph | L | none | after 1.0 |
| 219 | Opt-in ontology updates on a user's own material, after deployment | later | Knowledge graph | L | none | after 1.0 |
| 232 | Train every model in the run-time form of its own roles; the ... | later | Training: no money | L | 20+ USD | after 1.0 |
| 241 | Speed-ups that cost no accuracy: batched judging calls, long ... | later | Speed: RunPod figures first | M | 1 to 3 USD | after 1.0 |
| 242 | established PII and secret-scan tools beside ours (Presidio; ... | later | Better secret scanners | M | none | after 1.0 |
| 243 | lm-sys llm-decontaminator as a second contamination check beside ... | later | Second leakage checker | M | none | after 1.0 |
| 244 | packaging: BLAKE3 seals, sealing on Lambda with laptop-computed ... | later | Faster sealing; mostly the retired route | M | none | after 1.0 |
| 246 | Retry a refused or truncated extraction request with smaller requests | later | Built on a branch, unproven | M | none | after 1.0 |
| 249 | Agent-need voter: local Qwen P(yes) (GLiClass out, D-587) | later | Agent voter | M | none | after 1.0 |
| 250 | LAW-III as self-revision, then external audit: reconfigure the ... | later | Large redesign | L | none | after 1.0 |
| 254 | NOT ENOUGH INFO decided from evidence | later | "Not enough information"; useful but unproven | M | 2 USD | after 1.0 |
| 255 | Instruction optimisation on the development set (MIPROv2-style) | later | Instruction tuning | L | 5+ USD | after 1.0 |
| 260 | SEM-TAB-FACTS as development material for NOT ENOUGH INFO | later | More development data | M | none | after 1.0 |
| 261 | a learned update method for the ontology (pair-aware model); two ... | later | Graph training; failed twice | L | 10+ USD | after 1.0 |
| 264 | vLLM everywhere on Lambda once it passes its bar: propagation list ... | later | Faster model server; #372 covers the part needed | L | ? | after 1.0 |
| 265 | Auto-Ontology as an alternative builder of the default ontology: ... | later | Graph builder comparison | L | none | after 1.0 |
| 271 | One custom negotiation benchmark: pilot, track A (about 40 items), ... | later | Bigger negotiation benchmark | L | 10+ USD | after 1.0 |
| 278 | operator-given red lines (the party's mandate), used with red ... | later | Given red lines work in the advisor; measuring waits | M | none | after 1.0 |
| 281 | Capability audit of 15 November: input and logic hard-coded to one ... | later | Audit list: visible refusals are in place; the rest waits | M | none | after 1.0 |
| 284 | Next development goal: recall of findings and output that makes ... | later | The goal after 1.0 | L | none | after 1.0 |
| 285 | Productize and launch the product publicly | later | Public launch: follows 1.0 | M | none | after 1.0 |
| 287 | Explain what the two reported scores 0.9495 and 0.9514 measure | later | Explain two old scores | S | none | after 1.0 |
| 295 | A counter per item set: how many times it was looked at, and which ... | later | A counter per test set; matters after the final test | S | none | after 1.0 |
| 305 | the ablations | later | Ablations: small only (D-1393); run only if money is left after #259 | M | 7 to 14 USD | after 1.0 |
| 308 | path-count link suggestion on the knowledge graph, rule written ... | later | Graph link method | M | none | after 1.0 |
| 309 | flag legally significant changes between source and proposed text | later | Flag changes of legal effect: a good first feature after 1.0 | M | 2 USD | after 1.0 |
| 312 | counterfactual step in the negotiation game (other tables and the ... | later | Counterfactual step: built, off | M | 2 USD | after 1.0 |
| 320 | set production with almost no Claude usage (open model on a rented ... | later | Cheap test sets | M | none | after 1.0 |
| 322 | stepwise reasoning steps run to their output cap and are ... | later | Stepwise method is off as shipped | S | none | after 1.0 |
| 330 | larger SciTab set and an extra table-claim set as development ... | later | Larger table sets | M | 4 to 8 USD | after 1.0 |
| 335 | red lines read out of the document text | later | Red lines read from text: built, unmeasured | M | 2 USD | after 1.0 |
| 342 | OLMo retry with Olmo-3-7B-Instruct for set generation and as a ... | later | Another model for test sets | M | none | after 1.0 |
| 347 | Shimmer harness adapter (LoRA on Phi-4 for the layer roles), ... | later | Model training; the last adapter reading did not hold | L | 10+ USD | after 1.0 |
| 349 | Knowledge graph for v1.0: entity and event graph that grows as ... | later | Growing knowledge graph; large, off today | L | 10+ USD | after 1.0 |
| 20 | producer_coverage_amendment_v1: superseded and recorded as NOT_READY | close | Superseded set; recorded in docs/test_change_requests.md. Sure | - | none | - |
| 21 | producer_coverage_amendment_v2: superseded, and all its labels are ... | close | As #20. Sure | - | none | - |
| 22 | machine_adjudication_v1: superseded by v2 | close | As #20. Sure | - | none | - |
| 23 | auditor_external_relation_v1: appears superseded by v2, not yet ... | close | As #20, but its own text says not confirmed: read the v2 report first. Fairly sure | - | none | - |
| 24 | second_tuning_eval_runtime_v2: superseded by v2.1 | close | As #20. Sure | - | none | - |
| 42 | The S8 report must state that D-069's acceptance test could not ... | close | Part of the old autumn plan (old stages, preregistration version 3 or the old whole-system read); overtaken by #259 and the 1 December rules. Sure it is stale, the owner confirms | - | none | - |
| 44 | Preregistration section 13 leaves duties for the S8 report on how ... | close | Part of the old autumn plan (old stages, preregistration version 3 or the old whole-system read); overtaken by #259 and the 1 December rules. Sure it is stale, the owner confirms | - | none | - |
| 47 | The multi-round scorer does not check the operator's rule id | close | Part of the old autumn plan (old stages, preregistration version 3 or the old whole-system read); overtaken by #259 and the 1 December rules. Sure it is stale, the owner confirms | - | none | - |
| 51 | Run the S8 roles in separate sessions, so that no role sees what ... | close | Part of the old autumn plan (old stages, preregistration version 3 or the old whole-system read); overtaken by #259 and the 1 December rules. Sure it is stale, the owner confirms | - | none | - |
| 52 | Run checker rounds at the S5 close and at every later stage close | close | Part of the old autumn plan (old stages, preregistration version 3 or the old whole-system read); overtaken by #259 and the 1 December rules. Sure it is stale, the owner confirms | - | none | - |
| 53 | Evaluate on both synthetic and real material in S8 | close | Part of the old autumn plan (old stages, preregistration version 3 or the old whole-system read); overtaken by #259 and the 1 December rules. Sure it is stale, the owner confirms | - | none | - |
| 54 | Reach a defensible result: frozen preregistration, S8 evaluation ... | close | Part of the old autumn plan (old stages, preregistration version 3 or the old whole-system read); overtaken by #259 and the 1 December rules. Sure it is stale, the owner confirms | - | none | - |
| 55 | Rewrite the README against the code (S11) and finish every ... | close | README rewritten 10 Dec (12afc2c, 1cd9dbb, ed4abcc); package is #92. Very sure | - | none | - |
| 57 | Restore the agent settings file as the very last step of S14 | close | Last step of the old loop. Fairly sure | - | none | - |
| 58 | Merge the loop branch into main and push it with the ... | close | Main is fed by snapshots, not a merge (comment of 22 Nov). Sure | - | none | - |
| 61 | Re-weigh the remaining stages' progress weights by the evidence ... | close | Part of the old autumn plan (old stages, preregistration version 3 or the old whole-system read); overtaken by #259 and the 1 December rules. Sure it is stale, the owner confirms | - | none | - |
| 62 | Finish the brought-back S5 work: re-run the failed suite entries, ... | close | Part of the old autumn plan (old stages, preregistration version 3 or the old whole-system read); overtaken by #259 and the 1 December rules. Sure it is stale, the owner confirms | - | none | - |
| 63 | Run the look-back sweep at every stage close, before that stage's ... | close | Part of the old autumn plan (old stages, preregistration version 3 or the old whole-system read); overtaken by #259 and the 1 December rules. Sure it is stale, the owner confirms | - | none | - |
| 64 | Run a look-back sweep over S0 to S13 before the S14 report | close | Part of the old autumn plan (old stages, preregistration version 3 or the old whole-system read); overtaken by #259 and the 1 December rules. Sure it is stale, the owner confirms | - | none | - |
| 69 | Run a real review and a real draft from the launcher menu on the ... | close | Draft and review ran from the menu (L14c, D-167); #211 repeats it. Fairly sure | - | none | - |
| 71 | Measure the FinDVer changes on development items: long filings in ... | close | Old sealed evaluation on FinDVer, CUAD or ContractNLI; no money in 40 USD. The owner confirms it is dropped | - | none | - |
| 72 | Measure CUAD as a claim check on development contracts | close | Old sealed evaluation on FinDVer, CUAD or ContractNLI; no money in 40 USD. The owner confirms it is dropped | - | none | - |
| 73 | Report two labelled numbers, with and without advice counted, in ... | close | Part of the old autumn plan (old stages, preregistration version 3 or the old whole-system read); overtaken by #259 and the 1 December rules. Sure it is stale, the owner confirms | - | none | - |
| 74 | Make preregistration version 3: re-size, checker attack, C0 run, ... | close | Part of the old autumn plan (old stages, preregistration version 3 or the old whole-system read); overtaken by #259 and the 1 December rules. Sure it is stale, the owner confirms | - | none | - |
| 75 | Measure the GNN and the deterministic baseline on a graph from a ... | close | Measured (D-059, issue #142). Sure | - | none | - |
| 77 | Answer in the S14 report whether the public benchmarks are a fair ... | close | Part of the old autumn plan (old stages, preregistration version 3 or the old whole-system read); overtaken by #259 and the 1 December rules. Sure it is stale, the owner confirms | - | none | - |
| 78 | Make every development entry, B3 and B1, end with execution ... | close | Part of the old autumn plan (old stages, preregistration version 3 or the old whole-system read); overtaken by #259 and the 1 December rules. Sure it is stale, the owner confirms | - | none | - |
| 80 | Re-run every failed entry of L7, L8, L10 and L11, then L9a and L9b | close | Part of the old autumn plan (old stages, preregistration version 3 or the old whole-system read); overtaken by #259 and the 1 December rules. Sure it is stale, the owner confirms | - | none | - |
| 83 | Re-read free disk and purge the pip cache once S10 passes | close | Disk is at about 137 GB (issue #154, 10 Dec). Very sure | - | none | - |
| 84 | Gate each stage merge on the request-ledger check and on that ... | close | Part of the old autumn plan (old stages, preregistration version 3 or the old whole-system read); overtaken by #259 and the 1 December rules. Sure it is stale, the owner confirms | - | none | - |
| 87 | Close each issue only with a comment naming evidence the ledger ... | close | Part of the old autumn plan (old stages, preregistration version 3 or the old whole-system read); overtaken by #259 and the 1 December rules. Sure it is stale, the owner confirms | - | none | - |
| 88 | Fail the stage gate when a stage milestone holds an open issue not ... | close | Part of the old autumn plan (old stages, preregistration version 3 or the old whole-system read); overtaken by #259 and the 1 December rules. Sure it is stale, the owner confirms | - | none | - |
| 90 | Request an outside audit at every stage close and fix every ... | close | Part of the old autumn plan (old stages, preregistration version 3 or the old whole-system read); overtaken by #259 and the 1 December rules. Sure it is stale, the owner confirms | - | none | - |
| 94 | Run S5 launches two at a time where the order allows, and decide ... | close | Part of the old autumn plan (old stages, preregistration version 3 or the old whole-system read); overtaken by #259 and the 1 December rules. Sure it is stale, the owner confirms | - | none | - |
| 98 | Move the listed steps after v1 without dropping them | close | Part of the old autumn plan (old stages, preregistration version 3 or the old whole-system read); overtaken by #259 and the 1 December rules. Sure it is stale, the owner confirms | - | none | - |
| 100 | preregistration version 3 on ContractNLI and SciTab, then the ... | close | Old sealed evaluation on FinDVer, CUAD or ContractNLI; no money in 40 USD. The owner confirms it is dropped | - | none | - |
| 108 | Arm L counts only the Python children that report themselves | close | Counting detail of the launcher test arm that ran on Lambda. Sure | - | none | - |
| 129 | Corrections to the format drafts held for the next preregistration ... | close | Part of the old autumn plan (old stages, preregistration version 3 or the old whole-system read); overtaken by #259 and the 1 December rules. Sure it is stale, the owner confirms | - | none | - |
| 138 | Some request-ledger rows, the ledger's header and its count line ... | close | Old ledger rows. Sure | - | none | - |
| 139 | The cloud replay of EDITOR_CLERK's envelope constraint, promised ... | close | Old forecast for a replay; the agent is measured since. Fairly sure | - | none | - |
| 142 | Branch loop/s06c (the GNN laptop measurement) and its correction ... | close | Branch loop/s06c not merged; superseded by later graph work; branch is backed up. Fairly sure | - | none | - |
| 143 | Two old virtual environments kept in the main checkout have no ... | close | Same as #368 (the two folders are still there). Sure | - | none | - |
| 145 | The seeded review of model-written text is not evidenced for the ... | close | Evidence for one October run. Sure | - | none | - |
| 147 | The S8 report must give the sealed cost per correct FLAG item for ... | close | Part of the old autumn plan (old stages, preregistration version 3 or the old whole-system read); overtaken by #259 and the 1 December rules. Sure it is stale, the owner confirms | - | none | - |
| 149 | Preregistration version 3 must state the S5 process departures ... | close | Part of the old autumn plan (old stages, preregistration version 3 or the old whole-system read); overtaken by #259 and the 1 December rules. Sure it is stale, the owner confirms | - | none | - |
| 150 | One full gate run covers several commits, though the gate should ... | close | Rule now is one check per push. Sure | - | none | - |
| 151 | Two stage tags carry `-open` because their exit criteria are not ... | close | Tags of the old stages. Sure | - | none | - |
| 153 | The loop's gate memory floor was lowered from 4 GB to 2 GB and ... | close | A memory floor, since replaced. Sure | - | none | - |
| 158 | The money left does not cover every moved step after v1 | close | Money for the old plan; replaced by 40 USD on RunPod (D-1435). Very sure | - | none | - |
| 162 | After the history rewrite, outside documents cite old commit ... | close | Old documents cite old commit numbers; README names new ones. Fairly sure | - | none | - |
| 164 | Roles are separated by sessions, not by separate operating-system ... | close | Roles no longer run as before; a known limit. Sure | - | none | - |
| 166 | The later sealed evaluation (FinDVer, ContraDoc, CUAD-claim and ... | close | Old sealed evaluation on FinDVer, CUAD or ContractNLI; no money in 40 USD. The owner confirms it is dropped | - | none | - |
| 167 | FinDVer development dry runs of up to five documents were not run | close | Old sealed evaluation on FinDVer, CUAD or ContractNLI; no money in 40 USD. The owner confirms it is dropped | - | none | - |
| 168 | CUAD development dry runs on contracts 2 to 5, and CUAD-claim ... | close | Old sealed evaluation on FinDVer, CUAD or ContractNLI; no money in 40 USD. The owner confirms it is dropped | - | none | - |
| 169 | The ContractNLI span-part cost was never measured on its own | close | A cost on Lambda. Sure | - | none | - |
| 170 | The 10 USD reserve for infrastructure re-runs in the sealed ... | close | A 10 USD reserve in the same old plan. Very sure | - | none | - |
| 172 | Ignored files inside removed worktrees were lost, and their ... | close | Lost and unknowable. Very sure | - | none | - |
| 173 | Some check logs were not kept; their results live only in DECISIONS.md | close | Lost and unknowable. Very sure | - | none | - |
| 174 | Parallel patches, G1 and R1 before version 3 freezes | close | Part of the old autumn plan (old stages, preregistration version 3 or the old whole-system read); overtaken by #259 and the 1 December rules. Sure it is stale, the owner confirms | - | none | - |
| 177 | Version 3: not-mentioned reachable, labels from silence reported apart | close | Part of the old autumn plan (old stages, preregistration version 3 or the old whole-system read); overtaken by #259 and the 1 December rules. Sure it is stale, the owner confirms | - | none | - |
| 179 | Nothing is pushed from the local repository between v1 and S14 item 8 | close | Main has been pushed often since 22 Nov (last ed4abcc). Very sure | - | none | - |
| 199 | Benchmark adapters for one or two light benchmarks from other domains | close | ContraDoc, SciTab, SEM-TAB added. Sure | - | none | - |
| 204 | The asset upload's fixed 10,800 s scp limit fails when several ... | close | Upload limit of the Lambda route; route retired (D-1433). Very sure | - | none | - |
| 205 | The pre-read gate needs a held-out development set no attempt was ... | close | Part of the old autumn plan (old stages, preregistration version 3 or the old whole-system read); overtaken by #259 and the 1 December rules. Sure it is stale, the owner confirms | - | none | - |
| 209 | Measure the cloud reference on the pre-read gate's items | close | Part of the old autumn plan (old stages, preregistration version 3 or the old whole-system read); overtaken by #259 and the 1 December rules. Sure it is stale, the owner confirms | - | none | - |
| 213 | Run the worked cases again on the product as it stands, by the ... | close | The launch from the console's Lambda mode is gone; #211 and #373 cover a worked case. Fairly sure | - | none | - |
| 215 | Standing orders | close | A list of standing orders, kept in the rules file. Sure | - | none | - |
| 220 | One current standard, a sweep for contradictions and orphans ... | close | One standard: RULES_20261201.md now plays that part. Fairly sure | - | none | - |
| 221 | Requests recorded privately: ledger ids D-S105.3, D-S117.1, ... | close | Private loose ends from before 12 Nov; not readable from outside. Fairly sure | - | none | - |
| 223 | The fresh-read scorer's lane fails its checks on the merged tree, ... | close | Part of the old autumn plan (old stages, preregistration version 3 or the old whole-system read); overtaken by #259 and the 1 December rules. Sure it is stale, the owner confirms | - | none | - |
| 224 | Producer and auditor replacement attempts under their committed rules | close | Part of the old autumn plan (old stages, preregistration version 3 or the old whole-system read); overtaken by #259 and the 1 December rules. Sure it is stale, the owner confirms | - | none | - |
| 225 | Record discipline: corrections from the look-back, a ... | close | Record habits; in the rules. Sure | - | none | - |
| 226 | The progress page: four series per benchmark, the scoreboard ... | close | The old progress page, replaced by the panel. Fairly sure | - | none | - |
| 229 | Builds and bundles that carry an old B1 prompt digest must be ... | close | Part of the old autumn plan (old stages, preregistration version 3 or the old whole-system read); overtaken by #259 and the 1 December rules. Sure it is stale, the owner confirms | - | none | - |
| 233 | Every model-backed role through design, roles, training where it ... | close | Part of the old autumn plan (old stages, preregistration version 3 or the old whole-system read); overtaken by #259 and the 1 December rules. Sure it is stale, the owner confirms | - | none | - |
| 239 | Regular code pushes with a pre-push scan, tags and .gitignore ... | close | A habit, not a task; followed. Sure | - | none | - |
| 240 | Six rules for long jobs on the laptop: GPU queue, the check-310 ... | close | Rules for long laptop jobs; none run there now. Sure | - | none | - |
| 247 | Declare SPEECH_ACT_TAGGER and LEGAL_ANALYST envelopes under the ... | close | Both agents are now in config/envelope_decoding.json. Very sure | - | none | - |
| 248 | Agent-assignment layer per unit, with the rule floor | close | Built (ASSIGN-A); no rule uses it yet. Fairly sure | - | none | - |
| 252 | Field-standard sealing and sealing on Lambda | close | Sealing on Lambda; route retired (D-1433). Very sure | - | none | - |
| 262 | Negotiation advisor test set from public multi-round negotiations ... | close | Test set built and read (40 items, 3 Dec); rest is #259. Fairly sure | - | none | - |
| 263 | Usage cut: CLAUDE.md slimmed, fewer concurrent agents, cheaper ... | close | A usage rule; replaced by later ones (D-1314, D-1395). Sure | - | none | - |
| 266 | Automated sweep of regenerable project files (D-611) | close | tools/loop/disk_sweep.py exists and is in the rules. Sure | - | none | - |
| 267 | Private off-laptop backup of branches and tags (D-612) | close | Backups built; what is left is #357. Very sure | - | none | - |
| 270 | K4 (a stronger reader) is held: plan only, no money on the judging ... | close | On hold, no money. Not planned. Sure | - | none | - |
| 276 | Laptop memory budget: heavy steps go to Lambda, at most 3 helpers | close | A laptop rule, in the rules now. Sure | - | none | - |
| 277 | Ledger lock held only for the consistency checks, never across a ... | close | Fix c674e74a, but collisions came back 2 Dec; the Lambda ledger is now unused. Fairly sure | - | none | - |
| 279 | No answer dropped for its form: tolerant parsers and scorers ... | close | Built (tools/answer_form.py) and a rule now. Fairly sure | - | none | - |
| 283 | Reinforcement learning for the judge: deferred, not started | close | Deferred, never started. Not planned. Sure | - | none | - |
| 286 | Research the cost and time of the end to end verifier step (V1) ... | close | A cost note for a decision nobody is waiting on. Sure | - | none | - |
| 292 | After beta: re-measure the cloud and bare models on the same items ... | close | Same work as #259; carry its "same items, same scorer" line there. Sure | - | none | - |
| 294 | Synthetic items for development and pilots when real data runs short | close | Synthetic items built and used (40 items, 3 Dec). Sure | - | none | - |
| 298 | Steps that could stall on laptop RAM or disk run on Lambda (D-676, ... | close | Moving laptop steps to Lambda; route retired. Very sure | - | none | - |
| 300 | Data loss on the build machine (16 Nov): recovery, guard and backup | close | Guard built; everything copied off the laptop (update of 10 Dec). Its item 1 waits on the owner: ask first. Fairly sure | - | none | - |
| 302 | Launch hazards of 16-17 November: targets file, moved launch ... | close | Lambda launch hazards; route retired. Very sure | - | none | - |
| 303 | Session start hook crash on Turkish text, and a compliance checker ... | close | Old session hook and 2-hour checker; not re-tested. Fairly sure | - | none | - |
| 306 | CLadder and Corr2Cause as further benchmarks, with an internal ... | close | CLadder and Corr2Cause measured; README and RESULTS. The API part is not checked. Fairly sure | - | none | - |
| 321 | a refused table extraction is never asked again (C09) | close | Landed 29 Nov, commit 0c7ee476, D-1086. Very sure | - | none | - |
| 327 | launcher fixes from the 24 November launches (ssh retries, archive ... | close | Lambda launcher fixes; route retired. Very sure | - | none | - |
| 339 | the archive closure proof did not follow modules loaded by file ... | close | Proof for the Lambda archive; light runs send no such archive. Sure | - | none | - |
| 345 | lighter run locking (commit, image digest, provenance file) and ... | close | Light runs exist (RULES rule 18); fast model loading is in #372. Fairly sure | - | none | - |
| 346 | 1 December 2026 working rules | close | Rules live in RULES_20261201.md; change the pointer in CLAUDE.md first. Fairly sure | - | none | - |
| 348 | Negotiation chunk run takes about 90 minutes against a 43-minute ... | close | 90 minutes on a machine type no longer used; use it as the RunPod time basis. Sure | - | none | - |

