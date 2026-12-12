# Workload spec DRAFT: red-line reading (#335) and given red lines (#278), one RunPod pass

Written 13 December 2026. Nothing here was packed, priced or launched. It follows the conventions of
tools/runpod/rp_model.py (prepare, pack, pick, spec, then rp_launch.py), and says where this workload differs. The
pre-registration is docs/loop/stages/drafts/B_REDLINES_PREREG_20261213.md; this file only says how the pass runs.

## 1. What the pass is

- One model pass: the base producer, sdpa one shot, each prompt's own allowance (256 new tokens), greedy decoding as
  declared (DECODING-A), one reply record per prompt with its text kept (REPLIES-A). Same model, same card and same
  session for both arms.
- Size: at most 36 document prompts plus one given prompt per item that holds given lines (about 18 by the rule's item
  share, not verified): roughly 54 short prompts, each a few hundred tokens in and under 256 out. Seconds per prompt,
  minutes in total; the pod boot and model fetch dominate. Plan estimate for both measurements: 1.8 USD, inside the
  shared session of beta plan section 7B.
- Development items only (restricted false, door spec as the development runs use). Items, prompts and replies never
  go to the repository.

## 2. One difference from the usual route, and the decision it needs

rp_model.py prepare takes recorded light runs. The light path's replay pass hands a prompts file to the bound commit's
replay_prompts.py, which dispatches by file kind. Two facts follow:
- A plain replay file of the proposer form would run the right model, but the generic replay writes hashes only (its
  reply records are written sensitive, texts only in memory), so a reply could not be scored.
- The new file kind (`neg-redline-read-prompts-v1`, benchmark/baselines/neg_redline_read.py) keeps the reply text in
  the reply records and has its own `run`, but replay_prompts.py does not know it yet.

DECISION FOR THE LEAD (a bound file, not edited on this branch): add the same three places every other pass has
(compare is_causal_probe in replay_prompts.py): a lazy `_neg_redline_read()` import with `is_neg_redline_read(path)`,
one line in `load_prompts` (`if is_neg_redline_read(path): return _neg_redline_read().load_prompts(path)["prompts"]`),
and one block in the `run` command (sdpa path alone, no decision, no token allowance, then
`_neg_redline_read().run(args.prompts, args.out)`). That changes a bound file, so the new commit becomes the bound
commit of the pass and its hashes are recorded at the freeze as for any development arm (rule 18; the sealed binding
is not enforced on RunPod). Alternative with no change to a bound file: run `neg_redline_read.py run` directly in the
pod job (the module is standalone, `py -3.12 -X utf8 benchmark/baselines/neg_redline_read.py run --prompts P --out D`);
that needs a small pod job kind in tools/runpod_jobs and is a larger build than the three-line hook. Recommended: the
hook.

## 3. Steps the lead runs (all on the laptop except the pass; each small)

0. The operator's yes for the paid session (D-1442), and the pre-registration's hash recorded in DECISIONS.md.
1. Set the two switches in config/neg_redline_read.json to "on" in a decision commit (they ship "off"; this is the
   operator's choice in that file). Commit the freeze.
2. Build the prompts (laptop, reads item.json files only, no key):
   `py -3.12 -X utf8 benchmark/baselines/neg_redline_read.py build --set DEV36_ADVISOR_SET --out WORK/redline_prompts.json
   --expect-ids-sha256 abd61cf10c0d3a9418222f1e584bdfcad06bccdbb8c1107474969320650c93ff --operator-red-lines WORK/operator.json`
   DEV36_ADVISOR_SET is the set folder that holds items/<id>/item.json (the one `nd36_build.py` hands to
   neg_advisor.read_items). WORK/operator.json is the operator file of the same set (`neg_synth.operator_red_lines_file`
   of its builds, or the file the rebuild already used); it is not in the repository. The build prints counts only:
   check them against the STOP RULE of the pre-registration (10 stored document lines, 6 items with given lines)
   BEFORE any machine is rented.
3. Carry the pass the way the other development passes go (rp_model.py prepare, pack, pick, spec, then rp_launch.py
   with the smoke first, as each earlier run did). The replay prompts file is the one built in step 2; the code is the
   freeze commit's. The paid spec carries the worst-case cap that `rp_model.py spec` computes from the live price; the
   plan's expected spend is about 1.8 USD, which is only an estimate. The pass runs with the shared session's other
   measurements, one machine type, sequentially, so no cross-machine figure arises.
4. Fetch the pass folder (replay_measurement.json and audit/model_replies, small) to WORK/redline_run.
5. Score on the laptop (reads small files, no model):
   `py -3.12 -X utf8 benchmark/baselines/neg_redline_read.py score --set DEV36_ADVISOR_SET --prompts WORK/redline_prompts.json
   --run WORK/redline_run --rows WORK/redline_rows.json --out WORK/redline_summary.json --operator-red-lines WORK/operator.json`
   It prints two true/false lines (the two bars); the summary has counts and figures only, the rows file holds the raw
   record of every item (rule 28) and is read only by an allowed reader.
6. Run check 854 (`py -3.12 -X utf8 tools/neg_red_line_v2_checks.py`, which runs the five proofs of group 854, and
   not scripts/verify_session1.py on the laptop) at the freeze commit.

## 4. Spec skeleton (the numbers come from rp_model.py spec, never typed here)

```
launch_id      : from rp_launch (a smoke first, then paid, the paid one held to the smoke's card type)
kind           : smoke, then paid
gpu / price    : picked by rp_model.py pick from the live stock under pick_max_usd_per_hour
image          : the digest in config/runpod_model.json
minutes        : set by rp_model.py spec; the pass itself is minutes
cost_cap_usd   : the worst case rp_model.py spec computes (ceil to the cent)
restricted     : false (development items only, door spec)
workload       : code.tar.gz of the freeze commit, items/prompt file, plan.json, pin.json, install.lock
```

## 5. What can go wrong, and what each looks like

- The replay hook is not added: the pass cannot start; fix is the decision above, no spend.
- The base model cannot be fetched or does not fit: smoke shows it before the paid run.
- A reply is not a JSON object with `red_lines`: counted unreadable and wrong (rule 20), never guessed; a high count is a
  finding about the reading, reported with the figures.
- Fewer stored lines than the STOP RULE needs: the run is not started; report to the operator; a synthetic top-up is a
  separate costed decision.
