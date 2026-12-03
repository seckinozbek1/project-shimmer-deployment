# REQUEST_ROLE_S_NEG_DEV22_HEALTH

You are role S. Step NEG_DEV22_HEALTH, unpaid: no API call, no key read by the lead, no model, no network. Read ROLE_S.md first and keep its rules. Run each command exactly as written, one at a time, from the absolute path given (no cd, no variable prefix, no date command). Do not open, print or copy any card, build, sheet, label, key or reply text. Your answers hold counts, figures, digests, paths and fixed names only.

Purpose: the free health counts of docs/loop/stages/NEG_SCALE_AND_BAR_DATED_20261129.md sections 2.1, 2.2, 4 and 6 for the B1 and cloud development reading (pre-registration docs/loop/stages/NEG_DEV22_B1_CLOUD_PREREG_20261129.md section 2), before any B1 or cloud reply exists: on the 24 pilot items the per-measure label ceilings of M1, M5, M2 and RL (each labeller's round-1 labels scored against the card answer through score_neg_advisor item_parts, lower labeller, mean beside, BCa interval with 2000 resamples and seed 20261113, items as clusters) and the floors; on the 22 dev items the floors of M1, M5, M2 and RL; and the health and narrow-scale table of every measure by the frozen rules (M10 and M4 from the rule-ceiling values already handed back). The script `<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NEG_DEV22_HEALTH\ndev22_health.py` reads the pilot builds, the two pooled round-1 label files, the four batches' final_labels.json (conditional rows only), the 22-item dev set's keys and the lead's RULE_VALUES_DEV22.json, and writes one JSON of counts and figures (no item id, position id, label or text).

Values filled by the lead (30 November 2026): the working copy is <USER_HOME>\local\shimmer-roles\S\trees\GEN_LABEL2_PILOT\wt at 2a23674dce440d46070866756600db45915a0005. tools/score_neg_advisor.py, tools/score_negotiation.py, config/neg_advisor_dev.json, scripts/neg_advisor.py and benchmark/baselines are byte-equal between 2a23674d and the bound commit fc3ff657 (git diff in the main repository). The two pooled round-1 label files and their full SHA-256 are those listed in S_GENLABEL2_PILOT24_COMBINE.json label_files. RULE_VALUES_DEV22.json (beside the script) holds the M10 and M4 all-rows values of S_NEG_RULE_CEILING_DEV22.json section 8 (SHA-256 296f938d095a3e27c74bf1550bf031a34f13c16b73eba0c348431b4f5ed07d2d).

1. Check the working copy. The first must print exactly `2a23674dce440d46070866756600db45915a0005`; the second nothing at all. Any other result: STOP.

```
git -C <USER_HOME>\local\shimmer-roles\S\trees\GEN_LABEL2_PILOT\wt rev-parse HEAD
git -C <USER_HOME>\local\shimmer-roles\S\trees\GEN_LABEL2_PILOT\wt status --porcelain --untracked-files=all
```

2. Make the output folder (it must not exist yet; if it exists, STOP; if a parent is missing, make it with its parent):

```
mkdir <USER_HOME>\local\shimmer-roles\S\NEG_DEV22\work\health2
```

3. Health counts (unpaid; it writes the one JSON only). A non-zero exit or a line starting `refused:`: record it, do not run it again, do not remove anything, and go on to step 4.

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NEG_DEV22_HEALTH\ndev22_health.py --code <USER_HOME>\local\shimmer-roles\S\trees\GEN_LABEL2_PILOT\wt --pilot-builds <USER_HOME>\local\shimmer-roles\S\GEN_API10_PILOT_STEP1\work\sets\v2pilot_1 --pilot-builds <USER_HOME>\local\shimmer-roles\S\GEN_API10_PILOT_STEP2\work\sets\v2pilot_1 --pilot-builds <USER_HOME>\local\shimmer-roles\S\GEN_API10_PILOT_STEP4\work\sets\v2pilot_1 --opus <USER_HOME>\local\shimmer-roles\S\GEN_LABEL2_PILOT24_COMBINE\work\pilot24_round1_labels_opus.json --haiku <USER_HOME>\local\shimmer-roles\S\GEN_LABEL2_PILOT24_COMBINE\work\pilot24_round1_labels_haiku.json --expect-opus-sha 6d25c4efa21b0c972b38b56afa9917b3dd7d752bb6734d87ab25d6b37dca35df --expect-haiku-sha dc8341ff0be7f237d2a8ee2155d562d3acd0cf5c8e14f20f4f06ae6055d3ec95 --conditional <USER_HOME>\local\shimmer-roles\S\GEN_LABEL2_PILOT24_B1\work\final_labels.json --conditional <USER_HOME>\local\shimmer-roles\S\GEN_LABEL2_PILOT24_B2\work\final_labels.json --conditional <USER_HOME>\local\shimmer-roles\S\GEN_LABEL2_PILOT24_B3\work\final_labels.json --conditional <USER_HOME>\local\shimmer-roles\S\GEN_LABEL2_PILOT24_B4\work\final_labels.json --dev-set <USER_HOME>\local\shimmer-roles\S\NEG_DEV22\work\sets\dev22 --expect-dev-ids-sha256 0c59c1f21368f8e289af3f4f69ee999aa9ca94b4199e2f07105540932d00e965 --rule-values <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NEG_DEV22_HEALTH\RULE_VALUES_DEV22.json --out <USER_HOME>\local\shimmer-roles\S\NEG_DEV22\work\health2\HEALTH_DEV22.json
```

4. Check the working copy again with the two commands of step 1 (the same expected output).

5. Copy the health file (it holds counts and figures only) to `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\GEN_API7_PILOT\NEG_DEV22\HEALTH_DEV22.json` (do not overwrite an existing one), then write `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\GEN_API7_PILOT\NEG_DEV22\S_NEG_DEV22_HEALTH.json` with the Write tool (do not overwrite an existing one): `result` ("done" or "stop"), `stopped_at_step`, `head_equals_bound`, `clone_clean`, `clone_clean_after`, `health_exit_code`, `health_lines` (every line the script printed, as printed: counts, figures, intervals, verdicts, the output name and its SHA-256), and `health_sha256` (from that line). Nothing else: no item id, position id, label, key or other text.

STOP. Report in your answer only: result, the step you stopped at if any, and the health exit code. Do not run the scorer, any build, launch, label or API step.
