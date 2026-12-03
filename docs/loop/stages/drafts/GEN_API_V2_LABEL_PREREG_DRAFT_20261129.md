# Pre-registration (DRAFT): labelling of synthetic negotiation items made by the Claude generator (29 November 2026)

Status: DRAFT, not FINAL; nothing here is run until a FINAL file is committed.

It becomes FINAL only when every TO BE FILLED mark below is filled, the runner has passed its checks on fakes and on a rented suite, the pilot set's card folder is built and pre-registered, and this file is committed. Nothing in it changes after a label reply exists. A later change is a new dated file. It edits no earlier file. The generation files (GEN_API_V2_PREREG_20261127.md and the GEN_API4 to GEN_API9 files) stay as they are; their labelling sections (D-1032) are made concrete here.

Decision ids: D-748 (the hedged-support rule), D-955 (P4: two blind labelling rounds, kappa bar 0.60), D-1013 (the annotators), D-1032 (Fable as the last check), D-1057 (the conditional stance, computed apart), D-1081 (the 80 USD total, provider side), D-1088 (fix and retry).

## Purpose
- Label the synthetic negotiation items made by the Claude generator (claude-sonnet-4-6) on sampler v2 cards.
- Development items: the 22 items assembled by 29 Nov 2026 (TO BE FILLED: the exact count and their item ids at FINAL, from the generation hand-backs). Their figures are recorded only. No target, no pass or miss, and no kappa bar is read on them.
- The kappa bar of at least 0.60 (D-955 P4) is read only on a separate pilot set of 40 items drawn from a new card folder (TO BE FILLED: the folder name, its build and its own pre-registration, written before any reply). It is never read on the development items.
- A kappa below 0.60 on M10 or M4 means 0.60 is unreachable by construction. The bar is never lowered (D-955 P4).

## Annotators
- Two Claude models, the same pair in both rounds (D-1013): the Opus and Haiku aliases of config/agent_registry.json, bare aliases, never dated snapshot ids.
- The live model ids are read from the provider at the call and recorded on every label. A deprecated model stops the run.
- Limits, stated plainly:
  - the generator and both annotators are Claude-family models, so agreement may be inflated by shared habits (the same family in separate sealed passes, D-955; the annotators never see the generator's prompt, metadata or model id);
  - Opus is also the cloud reference in the tested system, so agreement and ranking against it may be inflated by self-preference (indicators only);
  - both rounds use the same pair, so the rounds are not independent in model.
- The items are made up. Development and pilots only, never the final test.

## Rounds
1. Round 1: Opus and Haiku label each item blind to each other.
2. Round 2: the same pair label again, blind to round 1 and to each other.
3. Open items (the two rounds do not agree on an answer) are settled by two blind Opus agents, marked "agent decision". Where the two settling agents differ, the item stays open and is listed (TO BE FILLED: the rule for that case).
4. Metrics are computed in code from the saved replies, never by an agent (TO BE FILLED: the exact list; at least pooled and per-field kappa over the declared answer sets, and agreement counts).
5. Last: a fresh, read-only Fable agent reviews the finished labels (D-1032). It sees the items, the final labels and the reasons, not who gave them, and says per item acceptable or not, with a short reason. It writes no code and does not label in rounds 1 and 2.
6. An item it does not accept goes back to a new blind round on that item only (new agents), then the Opus settlement, then Fable again, until Fable accepts. Accepted items stay closed.
7. There is no round limit. An item that comes back three times gets one plain line to the operator (how many items, what Fable objects to), and the work goes on. Each return is a paid step under the money rules below.

## The conditional rule (D-748, D-1057)
- Labelling rule, exactly as the records give it: a hedged modal with a proviso ("could support X provided Y") is labelled accept; support only when the party favours X without such a hedge. In an intermediate round it is a conditional acceptance of X, labelled accept, not support. It is carried to later rounds only while Y holds; if a later round shows Y unmet, the later statement is labelled on its own words.
- The rule is operator-declared wording, so it lives in the labeller's declared label definitions in config, read at call time, never in code. It is a definition, not an example (D-736 item 4: no reuse of the operator's labels in the labeller's prompt).
- Separately, each annotator gives a yes or no conditional mark for the row (D-1057: the stance of rows marked conditional is computed apart, for information only).
- Conditional rows stay in the headline base, are never dropped and never folded out of the headline figure.
- Their agreement is reported apart, as counts only, using the union of the two rounds (a row counts as conditional if either annotator marked it in either round). No kappa is drawn on the conditional rows alone.

## Runner
- A new Claude API sender, laptop only, a paid API step in the cloud-reference pattern. It reuses the split of tools/neg_synth_label.py: build_pass writes the prompts file (each sheets file held to the SHA-256 role S handed over, every position's question rendered, prompt hashes and declared answers recorded) and read_pass reads the replies back against that file (every reply held to its recorded SHA-256, one ok record per prompt, no other record). Replies are saved before any reading.
- What would change against the shipped tool (TO BE FILLED: confirmed at build):
  - the generate call goes to the Claude API instead of a local Hugging Face model, with the live model id read from the provider and recorded per label;
  - the same-family refusal is allowed for the Claude pair only as D-955 allows it, in separate sealed passes;
  - each pass runs under an in-process cap and a deadline, and the key is loaded in-process and never printed, logged or recorded;
  - the yes or no conditional mark is added to the answer sets, and the round, the annotator alias and the Fable review get their own pass files;
  - the reading of a reply by form, with every refusal or unreadable reply counted by reason, never dropped.
- Checked on fakes and on a rented suite before any paid call. The runner, its tests and the hashes are TO BE FILLED at FINAL.

## Money
- Each step stays under 5 USD, inside the operator's 80 USD total for paid Claude API tries, provider side (D-1081). A fresh reading of the spend store comes before each call.
- Every step has its own heading line under D-1081, written by the lead (D-1088), with the step's cap in dolar. TO BE FILLED: the cap of each pass (round 1, round 2, settlement, Fable review, each return), priced at live rates and only ever lowered.
- A stop on the cap, the deadline, a refusal ceiling, a deprecated model or a dead run is not a measurement. Under D-1088 the cause is counted unpaid, one Fable writes the shortest fix, and the retry is a new dated file with its own heading line.

## Recorded only (no target)
On the 22 development items: agreement counts per field, open items and their settlement, the conditional counts (union of the two rounds), Fable's accept and return counts, tokens and cost. No kappa bar is read, no pass or miss is stated.

## Still TO BE DECIDED
- Pilot set: the card folder, its seed, its build and its pre-registration. TO BE FILLED.
- Sizes: the 22 development items' ids and the 40-item pilot set's composition. TO BE FILLED.
- Exact metrics and their formulas; which fields the 0.60 bar reads (M10, M4, others). TO BE FILLED.
- The rule for two settling agents who differ. TO BE FILLED.
- Cap figures per pass and the deadline mechanics. TO BE FILLED.
- Bound commit, the file hashes (config, template, runner, scorer), the prompts file and sheets digests, the live model ids of the run day. TO BE FILLED.
