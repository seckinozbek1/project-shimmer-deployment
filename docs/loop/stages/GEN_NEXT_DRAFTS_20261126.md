# Generation trial: next-step drafts A and B (2026-11-26)

DRAFT, not sealed, not run; for the operator's choice (D-997).

Nothing here is applied. No config, code or pre-registration file was changed; the diffs are text only. Line numbers
are from the lead branch tip (98d3523f) and will drift.

## 0. What attempt 4 showed (BETA_PREREG.md sections 5 and 7)

- First-pass validator rate 0 of 24 = 0.00 against the fixed 0.70. Section 5 says: below 0.70 the generator switches to
  Granite 8B and the trial is repeated once. Section 7 (attempt 4) says: any paid failure stops it, with no attempt 5.
- Split: 10 not valid JSON (8 malformed inside, 2 cut off); 14 parsed with the wrong structure (top-level keys 7,
  titles 4, articles 3, slot 3; statements naming wrong identifiers about 12; word checks 5).
- Cause in the code: the prompt shows a placeholder schema (config/neg_synth_generator.json `reply_form`, rendered at
  tools/neg_synth.py:686 as `<article id>`, `<slot>`) while `reply_problems` (tools/neg_synth.py:795-859) demands
  exact key sets (`_keys_exact`, :791) built from the card's own ids. The model must invent the ids from prose lines.
- Draft A changes the model and leaves the prompt. Draft B changes the prompt and leaves the model. They are not
  exclusive in principle, but one trial changes one thing, so each is written as its own single-change trial.

## 1. Draft A: the pre-registered Granite 8B switch

### 1.1 Config keys that change (config/neg_synth.json, `generation` block, lines 94-113)

| key | now (line) | Draft A |
|---|---|---|
| generation.generator_family | "olmo" (96) | "granite" |
| generation.generator_decision | D-955 text (97) | add the new decision id and the section 5 trigger |
| generation.generator_candidates | two OLMo repos (98) | one Granite 8B repo id (operator confirms the exact id; the check fixtures at tools/neg_synth_gen_checks.py:233 use `ibm-granite/granite-3.3-8b-instruct` only as an example of a refused id) |
| generation.generator_terms_required | "apache-2.0" (99) | unchanged, but the live card must state it (Granite 3.x is declared Apache-2.0; verify on the instance) |
| generation.generator_fallback | family granite, active false (101) | active true, note updated; the key stays as the record of the switch |
| generation.families_never_generator | qwen, phi, claude, gpt (102) | unchanged (granite is not in it) |
| generation.decoding / trial | policy_from qwen_local, 3072 tokens; gen_trial_1, 0.70 (108-112) | unchanged (same set, same threshold, same allowance) |
| labeller block (81-93) | olmo, same_family_rule (D-955) | unchanged; generator and labeller now differ in family, so the same-family rule is not needed for this trial (it stays declared for any later OLMo generation) |

### 1.2 Checks and code that refuse Granite today (file:line)

- tools/neg_synth.py:1146: `fam != gen["generator_family"]` refuses any family but the declared one. Passes once the
  config key changes. No code edit.
- tools/neg_synth.py:1153: the model id must contain the family string; "granite" is inside the Granite repo id. Passes.
- tools/neg_synth.py:1155: dated snapshot ids refused (`_DATED`, :119); a bare alias is recorded. Passes for a bare repo id.
- benchmark/baselines/neg_synth_gen_pass.py:88-93 (`check_model`), :146-152 (`check_file`) and :193-202 (`resolve`) run
  the same refusal over the prompts file's generator block; they read the config block, so no code edit.
- tools/neg_synth_gen_checks.py:233-235 and :268: proof 732 asserts `granite` is "refused" with family olmo; it must
  now assert "ok" for Granite and "refused" for an OLMo id. The expected table `expected_model_and_decoding` (:261-272)
  changes with it; :226-231 use `generator_candidates[1]` (the second OLMo repo), which no longer exists with one
  candidate, so the "second after first passed over" proof needs two Granite fixtures or a fixture override.
- tools/neg_synth_family_checks.py:48-49 and :55 (check 710): `id_not_family` uses a granite id under family olmo
  (still refused, now by the other direction, change the fixture to an olmo id under family granite) and `fallback`
  expects `["granite", False]`; it must become the new active value.
- docs/CLAUDE_REFERENCE.md NEG-SYNTH-A and BETA_PREREG.md section 5 name OLMo as generator; add the dated record.
- No code reads `generator_fallback.active` (grep over tools/ and config/): the flag is a declaration only today.

### 1.3 Are the Granite weights declared anywhere?

No. Grep of config/ finds "granite" only in config/neg_synth.json:101. There is no asset declaration, no
`labeller_preflight.json` entry and no sealed-cache entry for it; OLMo's copy came from the ASSET_OLMO2 build (named in
config/launch_ram_floors.json:19,33, a launch folder outside config/). `resolve` (neg_synth_gen_pass.py:186) refuses with
"not_sealed" when the cache lacks the repo. So Draft A needs an ASSET-BUILD-A step first: one declared model fetched once
on Lambda (network to the hub hosts for the fetch alone) into an archive on the persistent file system, file list and
SHA-256 kept on the laptop, MATCH on the instance or the run stops. Also needed: the pinned transformers must load the
`granite` model type (`loadable` in `lp.sealed_info`); unverified here, the asset step's preflight reads it.

### 1.4 What a re-seal needs

CONTROLLER-BINDING: a sealed bundle is bound to controller source hashes. Config files in the bound set change the
bound hash; the generation prompts file names the pre-registration SHA-256 and the template SHA-256
(neg_synth_gen.py:89), so adding a pre-registration section changes the first. Therefore: a new prompts file
(`neg_synth_gen.py build-pass`), a new seal of the generation bundle, a new launch folder with chain.json, the
pre-registration commit before the first launch (section 7 time rule), its hash and time in DECISIONS.md.

### 1.5 Diff (text, not applied)

```
--- a/config/neg_synth.json
+++ b/config/neg_synth.json
@@ generation
-    "generator_family": "olmo",
-    "generator_decision": "D-955: the generator is the OLMo model already sealed ... under labeller.same_family_rule",
-    "generator_candidates": ["allenai/Olmo-3-7B-Instruct", "allenai/OLMo-2-1124-7B-Instruct"],
+    "generator_family": "granite",
+    "generator_decision": "D-<new>: section 5 switch after attempt 4 read 0 of 24 against 0.70; Granite 8B, one trial; OLMo stays the labeller (different families, same_family_rule not used)",
+    "generator_candidates": ["ibm-granite/granite-3.3-8b-instruct"],
@@
-    "generator_fallback": {"family": "granite", "size": "8B", "active": false, "note": "declared fallback only (D-955); ..."},
+    "generator_fallback": {"family": "granite", "size": "8B", "active": true, "note": "activated by D-<new>; the primary generator for the next trial"},
--- a/tools/neg_synth_gen_checks.py
+++ b/tools/neg_synth_gen_checks.py
@@ :233 and :268
-        for name, mid in (("qwen", ...), ("granite", "ibm-granite/granite-3.3-8b-instruct"), ("dated", ...), ("claude", ...)):
+        for name, mid in (("qwen", ...), ("granite", GRANITE), ("olmo", "allenai/Olmo-3-7B-Instruct"), ("dated", ...), ("claude", ...)):
-            "qwen": "refused", "granite": "refused", "dated": "refused", "claude": "refused",
+            "qwen": "refused", "granite": "ok", "olmo": "refused", "dated": "refused", "claude": "refused",
--- a/tools/neg_synth_family_checks.py
+++ b/tools/neg_synth_family_checks.py
@@ :48-49, :55
-            "id_not_family": gen("olmo", "granite-8b-fixture"), ...
+            "id_not_family": gen("granite", "olmo-fixture"), ...
-            "fallback": ["granite", False]}
+            "fallback": ["granite", True]}
--- a/docs/loop/stages/BETA_PREREG.md
+++ b/docs/loop/stages/BETA_PREREG.md
+## 9. Generation trial with Granite 8B (written <date time>, before any paid step; D-<new>)
+- Trigger: section 5 as written. Attempt 4 read 0 of 24 = 0.00 on the first-pass validator against the fixed 0.70.
+  That figure stays as it is and is shown beside this trial. Section 7's "no attempt 5" is not breached: this is the
+  section 5 switch, a different generator, not a repeat.
+- Target and measure: unchanged (first-pass validator rate on 24 items, 0.70). Set gen_trial_1, seeds, items.json
+  hash unchanged. Same validator, same prompt template bytes, same decoding policy and allowance.
+- Generator: Granite 8B; the labeller stays OLMo in a separate blind pass (now different families, stated).
+- Result rule: a rate read on all 24 items, any value. Below 0.70 again: stop and report to the operator; no further
+  generator is chosen here. Any paid failure stops the trial with no repeat.
```

## 2. Draft B: attempt 5, same generator, a per-item JSON skeleton in the prompt

### 2.1 Idea

Python writes each item's exact reply skeleton from the card's STRUCTURE (never `hidden`, never `declared_key`) and the
prompt says "fill the empty values, change no key". Keys, article ids, wording slots, statement slots and variant names
are then given, not invented. The model supplies values only. This targets the 14 wrong-structure replies directly
(top-level keys, titles, articles, slot) and most of the "wrong identifier" statements; word checks (5) and the 10
bad-JSON replies are helped less (see 2.4).

### 2.2 Where the prompt is built

- tools/neg_synth.py:645-661 `brief_view` (the structure-only projection: titles ids, article ids with slots,
  statement slots) already holds everything the skeleton needs.
- tools/neg_synth.py:664-692 `render_prompt` fills `{reply_form}` from `gen["reply_form"]` (:686, :690).
- tools/neg_synth.py:695-697 `brief_of` is the one entry; tools/neg_synth_gen.py:80 (`build_pass`, :65-89) calls it per
  card, so one edit reaches every prompt and checks 730 and 731 (laptop-side prompt equals the card's brief) keep a
  single source.
- config/neg_synth_generator.json: the `template` last paragraph ("in exactly this form (every slot named above...)")
  and `reply_form` (:5-14); the template SHA-256 is recorded in the prompts file (neg_synth_gen.py:89).

### 2.3 Diff (text, not applied)

```
--- a/tools/neg_synth.py
+++ b/tools/neg_synth.py
@@ def render_prompt (after bands, ~:685)
-    reply_form = json.dumps(gen["reply_form"], indent=1, ensure_ascii=False)
+    reply_form = json.dumps(skeleton_of(view, cfg), indent=1, ensure_ascii=False)
@@ new function before render_prompt
+def skeleton_of(view, cfg):
+    """The reply's exact keys for this card, from its structure alone (brief_view). Values are a fixed empty-value
+    marker carrying the word band; the model writes the values, Python wrote every key."""
+    g = cfg["generation"]; b = g["word_bands"]
+    def blank(field):
+        return "WRITE %d-%d WORDS" % tuple(b[field])
+    variants = sorted(set(g["variants"].values()))
+    arts = {}
+    for a in view["articles"]:
+        if a["agreed"]:
+            arts[a["id"]] = {"agreed_text": blank("agreed_text")}
+        else:
+            arts[a["id"]] = {"chapeau": blank("chapeau"),
+                             "wordings": {s: {"wording": blank("wording"), "revision": blank("revision")}
+                                          for s in a["slots"]}}
+    return {"titles": {t: blank("title") for t in view["titles"]},
+            "articles": arts,
+            "statements": {x["slot"]: {v: blank("statement") for v in variants} for x in view["statements"]}}
--- a/config/neg_synth_generator.json
+++ b/config/neg_synth_generator.json
@@ template (last paragraph)
-Return one JSON object and nothing else, in exactly this form (every slot named above, no other field):\n{reply_form}\n
+Return one JSON object and nothing else. Below is the object for this negotiation with every key already written. Keep
+every key exactly as given, add none and remove none, and replace each WRITE ... WORDS value with your text of that
+length, in double quotes. Do not use line breaks inside a value except where a paragraph break is asked for.\n{reply_form}\n
@@ "reply_form" (:5-14)
-  "reply_form": { ...placeholder schema... },
+  "reply_form_note": "retained for attempts 1 to 4 only; the per-item skeleton of attempt 5 is made by tools/neg_synth.py skeleton_of",
```

Judgement left to the operator: the skeleton carries the band hint in each value; if that is thought to be too much of a
change beside "the same prompt", the marker can be a plain `""` and the bands stay in the rules paragraph.

### 2.4 Optional: JSON-constrained decoding (DECODING-B)

- What exists: DECODING-B (docs/CLAUDE_REFERENCE.md:2839) builds a per-request logits constraint from the request's own
  declaration (scripts/contract_decoding.py: `Grammar` :145, `ContractProcessor` :729, `RequestGrammar` :869,
  declared in config/contract_decoding.json). The label pass already runs a fixed-key grammar this way
  (`LabelGrammar`, benchmark/baselines/neg_synth_label_pass.py:358, processor built at :478).
- What does not exist: the generation pass has no constraint. `make_generate` (neg_synth_gen_pass.py:238-254) calls
  `model.generate` with the frozen kwargs and no logits processor. The label grammar covers a few enumerated values,
  not 40-word free strings with keys fixed.
- So it is NEW code, not a switch: a `Grammar` subclass that fixes every key of the skeleton and lets each value be a
  free JSON string up to an allowance, wired through `ContractProcessor`, with its own signature recorded in the
  measurement and its own proof (a new check beside 730-734). It would remove the 8 malformed and most of the 2 cut-off
  failures. Recommendation: do NOT bundle it into attempt 5. Run the skeleton alone first (one change, one cause); if
  bad JSON is still the main loss, constraint is the next draft. Bundling is a second departure and a re-seal of the
  decoding path as well.
- The 2 cut-off replies: the allowance is 3072 new tokens (config/neg_synth.json:108). A per-item skeleton may shorten
  replies by removing prose; changing the allowance would be a further departure and is not proposed.

### 2.5 Pre-registration text (to be added before any paid step; dated at writing)

```
## 9. Generation trial, attempt 5: per-item reply skeleton (written <date time>, before any paid step; D-<new>)
- Departure from section 5 and from section 7 (attempt 4): section 7 said any paid failure of attempt 4 stops it with
  no attempt 5, and section 5 says a rate under 0.70 switches the generator to Granite 8B. This attempt does neither:
  it keeps OLMo and changes the prompt. Reason: attempt 4 read 0 of 24, and 14 of the 24 failures were reply-form
  errors (wrong top-level keys, titles, articles, slots) of a kind that a prompt showing a placeholder schema while the
  validator demands exact ids produces; the failure therefore says the prompt, not the model, was the first thing
  wrong. The operator chose this on <date time> (D-<new>). The Granite switch stays pending, not cancelled.
- Kept: set gen_trial_1, seeds 30000 to 30047, items.json hash, the 0.70 threshold, the validator (reply_problems and
  key_problems unchanged, code hashes written before the seal), the decoding policy and the 3072 allowance.
- Attempt 4's 0.00 stays in every report, shown beside this attempt, never replaced or pooled. This attempt is labelled
  attempt 5 and is the only departure; the threshold is not changed after the result.
- Changed (the single change): the prompt's reply form is the per-item skeleton of tools/neg_synth.py skeleton_of,
  made from the card's structure alone. Template and code hashes are written into DECISIONS before the seal.
- Result rule: a rate read on all 24 items, any value. At or above 0.70 the OLMo generator is kept. Below 0.70 the
  section 5 switch to Granite 8B (Draft A) applies as written, with no further prompt change first. Any paid failure
  stops the trial; no attempt 6.
```

## 3. Steps on the rented machine, and gate checks (both drafts)

Common steps (the loop's existing route; laptop writes requests, the instance seals and runs; no pipeline run from this machine):

1. Operator picks A or B. Write the decision id, the pre-registration section and its hash; commit and back up
   (BACKUP-NEVER-LAPSE-A) before any generation launch (section 7 time rule).
2. Make the config and code changes above on a branch; run only the checks that are fixtures (no model). Gate stays green.
3. `tools/neg_synth_gen.py build-pass --prereg docs/loop/stages/BETA_PREREG.md --out <work outside repo>/gen_pass_prompts.json --set gen_trial_1`.
4. Seal the generation bundle on the instance (ROUTE-S-A; CONTROLLER-BINDING re-seal, the bound files changed).
5. Price with tools/loop/step_cost.py; the step is under the 5 USD line (D-708) through tools/loop_budget_guard.py
   under LOOP-LAUNCH-A; launch through the launch folder's chain.json (LAUNCH-CHAIN-A), one launch.
6. Evidence is backed up as made (EVIDENCE-BACKUP-A); fetch `collected_evidence.tar.gz`.
7. `neg_synth_gen.py read-pass --prompts ... --evidence ... --out ...` on the laptop; the reporter prints first-pass
   rate by reason over regeneration 0 (check 734 path). Record the figure beside attempt 4's 0.00; STOP-POLL-A applies.
8. Draft A only, before step 3: the Granite asset build (ASSET-BUILD-A, 1.3) with its file list and SHA-256 kept on the
   laptop, MATCH on the instance, then the preflight reads `sealed`, `loadable`, terms. Extra cost line for the fetch.
9. Draft B only: no asset step (OLMo is already sealed on the file system).

Gate checks that would change:

| check | Draft A | Draft B |
|---|---|---|
| 710 (neg_synth_family_checks.py:48-55) | fallback expectation, id_not_family fixture | none expected; re-run |
| 730 round_trip | prompts file now names a Granite block and new template/prereg hashes; expected values refresh | prompts differ per item (skeleton); expected values refresh |
| 731 generator_blind | none expected | add a proof that the skeleton holds structure ids only (no `hidden`, no stance, no fate), key set equals `reply_problems`' expected sets |
| 732 model_and_decoding (gen_checks.py:204-272) | granite and olmo expectations swap; second-candidate fixture | none |
| 733 trial_declared | re-run (generator block changed) | none |
| 734 first_pass_rate | none | none |
| new | none | skeleton_of proof: for every fixture card, the skeleton, filled with in-band text, passes `reply_problems` with zero problems (the round trip of 2.3) |

Nothing is run yet; the check list is from reading, so the real list is what the gate reports on the branch.

## Web research (26 Nov 2026, 20:4x; the operator's 11:38 rule)
- Constrained decoding: JSONSchemaBench https://arxiv.org/abs/2501.10868. Small models gain most: https://arxiv.org/pdf/2502.14969. Small-model structured output: https://www.ijcai.org/proceedings/2026/0267.pdf. The format cost to reasoning: https://arxiv.org/abs/2408.02442.
- Outlines with HF transformers (the API changed at 1.0): https://github.com/rlouf/outlines
- Retry with validator feedback (weak evidence): https://arxiv.org/pdf/2610.33949 and https://docs.spring.io/spring-ai/reference/api/structured-output/validation.html
- Granite tool calling, which is not strict-JSON evidence: https://www.ibm.com/think/tutorials/granite-function-calling
- Not found: a controlled study of a filled skeleton against a placeholder schema; any OLMo 2 structured-output claim.
