# Causal-readiness probe: the request to role R (D-S78, D-398, D-400)

For the lead to hand to a role R session, for the probe's cloud reference arm only. Role R runs it
because role C holds the keys and generates no reply, and no builder-side agent holds the sealed
prompts (H17, D-360). It follows `CAUSAL_PROBE_PLAN.md` (the plan) section 4.3 and section 7, and
`CAUSAL_PROBE_ROLE_B.md`. Every command runs with `py -3.12 -I` from `R\code\`, the frozen tag the
manifests name. The two sealed local bundles are launched as the plan's section 8 says; this file is
the cloud arm alone.

## 1. Before any request (stop on any failure)

1. The frozen tag's files have the plan's section 9 digests (CRLF folded to LF), the cloud arm's
   runner, declaration and ceiling among them.
2. Each prompts file in `_xfer\B_to_R\` has the SHA-256 B's manifest gives it, and is byte for byte
   the `replay_prompts.json` sealed in that set's test archive.
3. Seckin's yes in words for this run (D-S106 item 2), with the prompt count (1,464) and the
   figures of the plan's section 7 (17.2 USD expected; 83.0 USD worst at the 2,048 allowance), and
   his answer on sending the probe's items to the provider (D-S35 against D-S102 item 2), are both
   recorded in the lead's decision before R starts. Without them, nothing is sent.
4. The deprecations page reading, `<url>, <YYYY-MM-DD>, not deprecated`, taken that day.
5. The shared spend store exists; the cap is what the ceiling leaves after every earlier spend.

## 2. The run, in chunks

Per set, into a folder of R's own outside the repository (the runner refuses one inside it):

    benchmark/baselines/causal_probe_cloud.py run --prompts <set's prompts file> --out <R folder>/cloud_<set>
        --cap-usd <credit left> --total-usd <credit left> --input-per-mtok 5 --output-per-mtok 25
        --prices-source "<the price table's page and date>" --deprecation-checked "<reading>"
        --seckin-approved "<his words and time>" --chunk-prompts <n>

`--chunk-prompts` is the plan's section 7 chunk (900, then the rest), or smaller when the credit left
is lower (other paid runs on the same credit lower it): the runner refuses a chunk whose worst case
passes 90 percent of the cap, so take at most 0.9 x (credit left) / 0.060 prompts. A pass that
stops (its chunk asked, the cap, a provider error such as a credit refusal) keeps every reply; the
next pass, the same command in the same folder, asks only the prompts not yet answered and refuses
to merge with a pass on another resolved model or other decoding settings. It prints counts and
timings only.

## 3. What goes where

- Each set's cloud pass folder (`replay_measurement.json`, `audit/model_replies/`, `cloud_pass.json`)
  to `_xfer\R_to_C\`, unread.
- `_handoff\RCAUSAL_CLOUD_DONE.json`: status word, time, and per set `answered` of `of` from
  `cloud_pass.json`. A set not fully answered is "incomplete: n of N", never complete.

## 4. What role R never does

No read of a reply, no change to a prompts file, the runner, its declaration or a chunk rule, no
send without Seckin's recorded yes, and nothing written in the repository.

## 5. Forecast

Two to four passes of minutes each (1,464 calls; seconds a call at the provider), 17.2 USD expected
against the 61.69 USD credit. About 30 minutes of one role session.
