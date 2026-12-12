# Tier 0 jury: a judge in place of Mistral Small (12 December 2026)

Decision: G-20261212-1045 (Seckin), D-1480. The training reasons were written by Mistral-Small-24B
(config/output_quality_ogl.json `reason`), so a Mistral judge may favour their style and leaves the jury. Rule: no judge
of the writer's family (Qwen2.5-7B-Instruct) or of a training-reason writer's family (Mistral); open models only; a
licence that allows commercial use with no added use terms; Claude outputs never a writer target.

Note of 12 December 2026 11:38 +03:00 (D-1488, D-1489): the last clause above is narrowed. The writer's training data is
human text plus Claude suggestions the operator approved item by item (each row tagged "claude-suggested, seckin-approved"
with batch and time); unreviewed Claude text never; classifier agent labels stay allowed; test-side documents never
enter training. The judge rule (families, open models, licence) is unchanged.

## The two candidates, read from the public hub on 12 December 2026

| | OLMo 2 32B Instruct | GLM-4-32B-0414 |
|---|---|---|
| Official repo, revision | allenai/OLMo-2-0325-32B-Instruct @ 6be039a1d9a088cf7f1b835cf1f570d0eac956f8 | zai-org/GLM-4-32B-0414 (formerly THUDM) @ 077b5c2f5c43bd3239fd605a0600229e8facbd4a |
| Licence field | apache-2.0 | mit; LICENSE file is the plain MIT text (Copyright 2025 Zhipu AI) |
| Extra terms on the card | yes: "intended for research and educational use", Ai2 Responsible Use Guidelines, and "subject to additional terms: Gemma Terms of Use" for its fine-tuning data | none |
| Gated | no | no |
| 4-bit repo, revision | unsloth/OLMo-2-0325-32B-Instruct-bnb-4bit @ 4813b832db03325ff33363319cac3f51349fd2cf (apache-2.0) | unsloth/GLM-4-32B-0414-unsloth-bnb-4bit @ 6ed5c70867677a28a64899230ec5e5157f6de300 (mit) |
| 4-bit size (all files) | 18.2 GB | 20.2 GB (nf4, double quant; lm_head and the block 59 MLP kept in 16-bit) |
| Loads with the pinned lock? | untested; models/olmo2 is in transformers 4.51.3 | untested on a card; models/glm4 is in transformers 4.51.3 (the wheel of install.lock, its SHA-256 fd3279...8a83 checked); config keys head_dim and partial_rotary_factor known there; bitsandbytes 0.48.2 reads the nf4 quantization_config |
| Family vs barred (Qwen, Mistral) | OLMo, clear | GLM, clear |

The pinned lock read is the one in the tier0 work folder (install.lock: transformers 4.51.3, bitsandbytes 0.48.2,
torch 2.5.1+cu121, accelerate 1.10.1). Nothing was loaded on the laptop: the wheel was opened as a zip and the GLM
tokenizer.json read with the tokenizers library alone.

## Choice: GLM-4-32B-0414 (unsloth 4-bit)

1. Plain licence first: GLM is MIT with nothing added; OLMo 2's card adds research and educational use and the Gemma
   Terms of Use. This alone decides it.
2. Fits one 48 GB A40 with room: 20.2 GB of weights, one juror on the card at a time (Phi 4 is freed first), prompts
   of a few thousand tokens with no cache.
3. Quality: both are 32B instruction models of 2025; no figure of ours tells them apart, so quality did not decide.

One difference the jury code had to take: GLM's chat template ends at `<|assistant|>` and its replies open with a new
line, so the first word would be the new line and every verdict `none`. The juror entry declares `prompt_tail: "\n"`,
which jury_ask.py appends to the rendered turn for that juror only. In the pinned tokenizer.json Yes, No, A and B are
one token each, the new line another.

## What changed (commit 2315c6b9, and the fixes after the separate check's NO-GO)

- config/tier0_jury.json v2: jurors Phi 4 and GLM-4-32B, every file with bytes and SHA-256 (large files from the hub's
  record, small ones hashed after fetching), each with its family and base model; `barred_families` Qwen (aliases qwen,
  qwq) and Mistral (mistral, mixtral, ministral, codestral, mathstral, magistral, devstral, pixtral); Mistral Small moved
  to `retired`, still pinned for the reason job (pod_reason.py and tools/output_quality_ogl.py look there too).
- tools/runpod_jobs/jury_ask.py `seated()`, used by the pod (jury_ask.py, pod_jury.py) and the laptop (rp_jury.py):
  no jury sits unless the writer of config/final_models.json and the reason model of config/output_quality_ogl.json
  each fall under a barred family by the same aliases (the bar is cross-checked against the writers' own configs, both
  now shipped in the jury's package); a juror is refused with no family or base model declared, or where its family,
  model id or base model holds a barred name or alias, letter case aside.
- Each verdict row now also records the juror's `prompt_tail` and `rendered_sha256`, the SHA-256 of the whole rendered
  prompt with the tail.
- Old verdicts (tier0-jury-1, -j2, -after-1, -r2-1) still score: tools/output_quality_jury.py reads jurors from the
  verdict rows, never from the config; compare refuses a report of the old jury beside one of the new.
- Proofs: new checks in tools/output_quality_checks.py (family, model id and base model each with Mixtral, Ministral,
  Codestral, QwQ and the family names in any case; family and base model declared; the writer's config sets the bar;
  the reason writer is barred; the pod ships the writers' configs; old config refused; old verdicts score apart; new
  entry loads pinned; prompt tail; rendered hash in each row), each failing with its rule taken out; 390 of 390 pass. tools/output_quality_ogl_checks.py 65 of 65, tools/runpod_jobs/rp_jobs_checks.py 17
  of 17.

## What the jurors read is unchanged

The rendering code is untouched: tools/output_quality_page.py SHA-256
7ec2a1987b10fc47d8359f7af501a1fe722bb9b136f4e09d61e45e9b10ca44d4, the hash the pre-registration pins. The prompts'
user_sha256 values are unchanged: every one of the new prompts files equals the old jury's verdict rows prompt for
prompt (325 of 325 against tier0-jury-j2, 273 of 273 against tier0-jury-after-1, 533 of 533 against tier0-jury-r2-1).
The prompt tail sits outside both: it is added after the chat template renders the turn, and is recorded per row in
`prompt_tail` and `rendered_sha256`.

## Deviation from the pre-registration (TIER0_PREREG_20261212.md, not edited)

- Line 236: J1 was to run "with the same jurors and jury.json" as tier0-jury-1. The jurors change (Mistral Small out,
  GLM-4-32B in, G-20261212-1045, D-1480); jury.json (the form) is unchanged. J1 and V2 are therefore new-jury runs, and
  the comparison of section 8 is made only between reports of the new jury.
- Lines 258-259: "the jury's and Mistral Small's reason_belongs stand beside it". Mistral Small's reason_belongs figure
  is no longer produced for new juries; GLM-4-32B's alone figure stands in its place, and the primary figure ("reason_belongs,
  phi-4 alone") is unchanged. Mistral Small's figures from the old runs stay on record and are not compared with the new.

## Re-judge plan (not launched)

Three launches, each on the A40 held by same_card_as tier0-jury-1, built with rp_jury.py prepare, pack (commit
56af9627, which ships the writers' configs) and pick from W = the lead's tier0_work4_all; folders beside W in
<USER_HOME>\AppData\Local\Temp\claude\s\696665859086\scratchpad:

| Launch | Replies | Prompts x jurors | Workload | Cap |
|---|---|---|---|---|
| tier0-jury-glm-r1 | BEFORE R1 (tier0-form3-1) alone | 325 x 2 = 650 | 31d306e2... | 0.44 USD |
| tier0-jury-glm-r2 | AFTER recipe 1 R2 (tier0-train-2) against R1 | 273 x 2 = 546 | 75f193f4... | 0.44 USD |
| tier0-jury-glm-r3 | AFTER recipe 2 R3 (tier0-train-r2-1) against R1 | 533 x 2 = 1066 | 9b04840b... | 0.44 USD |

Live A40 price 0.59 USD an hour at pick, 35 minutes each, caps 1.32 USD in all (under 1.5). The old jury's runs took
6 to 9 minutes; the GLM weights add about 20 GB to fetch and a larger model to ask. The BEFORE set needs its own launch
because a report of the old jury cannot be compared with one of the new. Every RunPod run that costs money waits for
Seckin's yes (D-1442); launches_enabled is untouched.

## Risks

- GLM has never run in this environment: a load failure under transformers 4.51.3 with the unsloth dynamic 4-bit
  (one MLP kept in 16-bit) would show only on the pod. Cheapest test: launch r1 first and read its ask.err.log before
  the other two.
- If the prompt tail is wrong for some prompt, GLM answers `none`; score reports `no_answer` per juror, so this is
  visible, not silent.
- Phi 4 and GLM may agree less than Phi 4 and Mistral did; the jury says yes only when both do, so the shares may drop
  for reasons of the judge, not the writer. Figures of the new jury are compared only with the new jury's.
