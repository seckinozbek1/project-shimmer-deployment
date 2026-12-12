# #312 counterfactual pilot: workload spec (DRAFT; nothing packed, nothing launched)

Follows the conventions of tools/runpod/rp_model.py (prepare, pack, pick, spec; development items only; the pod side is
tools/runpod/pod_model.py; launch only through tools/runpod/rp_launch.py after Seckin's yes, D-1442). Companion of
docs/loop/stages/drafts/B_COUNTERFACTUAL_ADDENDUM_20261213.md. Placeholders in angle brackets are filled by the lead or
role S; no value here is invented.

## Workload

| Field | Value |
|---|---|
| purpose | cf312 pilot, two arms fresh in one pod (D-1577), differing only in the switch |
| code commit | `<commit>`: one commit for both arms; the config file is shipped off, the on arm's prompts file is built under a dated `enabled` true line and loaded under it |
| arms | off and on: quote-checked Shimmer (system_advice, system_audit, then neg_quote_compose.py), the same B1 replies shared by both compositions; position_checks off in both |
| items | 8 development items (2 per structure) from tools/cf312_order.py, seed 20261202; ids from role S, never opened by the lead |
| prompts | two files from one set and one config by `benchmark/baselines/neg_advisor.py build`, switch off then on; in the on file every system_advice prompt is marked `counterfactual` (count equals item count), nothing else differs; each file is loaded under its own switch state |
| model | read from config/agent_registry.json and config/final_models.json, bare alias; a deprecated model stops the run |
| decoding | the frozen policy (DECODING-A), allowance 6,144 as attempt 4; no model call retried |
| card | one card type, the same for both arms; `rp_model.py pick` takes the cheapest usable one under pick_max_usd_per_hour |
| cost | cap = rp_model.py's worst case from the live price, inside config/runpod_limits.json; paid run only after a smoke launch and Seckin's yes |
| out | scores by tools/score_neg_advisor.py through the NEG-READING-A wrapper (known sample first), rows by budgeted_score.py |

## Steps (the lead runs them; none has been run)

1. Role S writes the order record and stages the on-arm items as development runs: `py -3.12 -X utf8
   tools/cf312_order.py order --ids <role S list> --out <role S folder> --expect-count 40 --seed 20261202`.
2. `py -3.12 -X utf8 tools/runpod/rp_model.py prepare --from <recorded run folder> --out <W>`.
3. `py -3.12 -X utf8 tools/runpod/rp_model.py pack --work <W> --commit <commit>` (prints the workload SHA-256).
4. `py -3.12 -X utf8 tools/runpod/rp_model.py pick --work <W> --workload <SHA> --launch-id <L> --kind smoke --minutes <N>`
   then the same with `--kind paid --smoke-launch <L_smoke>` (the card its smoke ran on, no fallback).
5. `rp_model.py spec ...` as `pick` prints, then `tools/runpod/rp_launch.py` on the spec, after Seckin's yes.
6. Fetch by the door (tools/runpod/rp_door.py), score, and write the pilot's figures with the pilot label.

The pod runs the off arm and the on arm one after the other on the one card; the attempt 4 figure is read from its record
and set beside the result as description, never run again and never an arm.

## When the dated switch line goes in and comes out (exact sequence)

`load_prompts` holds a prompts file's marks to the switch read at the moment it loads, so every load, build, run and
answers read of an arm happens under that arm's own switch state. The config file `config/neg_advisor_counterfactual.json`
has two states: as shipped (`enabled` false, SHA-256 TO_FILL) and with the dated line (`enabled` true and nothing else
changed, SHA-256 TO_FILL). The commit is the same throughout; only the working copy of this one file on the pod changes,
and each change is written with the pod's clock time in the run log.

1. Start: the file is as shipped. Its SHA-256 is read and logged.
2. Off arm, switch OFF: build `prompts_off.json` (the build stops when none
   is marked under an on switch); run the off arm's pass (system_advice, system_audit, B1); read its answers
   (`answers`, `load_prompts` under off); save every record to the pod's output folder; compose its quote-checked reply.
3. Line IN (dated): the dated line sets `enabled` true. Its SHA-256 is read and logged against the "with the line"
   digest; a mismatch stops the run.
4. On arm, switch ON: build `prompts_on.json` (the build stops if no system_advice prompt is marked); check the two
   files differ only in the marked system_advice prompts; run the on arm's pass; read its answers under on; save; compose.
   B1's replies come from step 2 and are shared, not run again.
5. Line OUT: the file is restored to the shipped bytes, its SHA-256 is read and must equal step 1's, else the run stops
   before scoring. A load of the on file after this refuses by design, so nothing re-reads it.
6. Both arms are scored after step 5 from saved records by tools/score_neg_advisor.py under the NEG-READING-A wrapper;
   scoring reads rows, not prompts files, so it needs neither state.

Never the line in during step 2, never an arm built in one state and run or read in the other, and the file never
left in the on state when the pod ends (the last logged digest is the shipped one).

## Refusals this spec relies on

- rp_model.py takes development items only and refuses items carrying held-out marks when it prepares, packs or specs.
- The switch names `system_advice` only and refuses `position_checks` on the same group (check 3.8).
- A build under the on switch that marks no prompt stops (check 4.10); a prompts file is refused when its marks do not match the switch read now (check 4.8).
- No sealed path is used; no answer key is opened (benchmark/keys is never read by an agent).
