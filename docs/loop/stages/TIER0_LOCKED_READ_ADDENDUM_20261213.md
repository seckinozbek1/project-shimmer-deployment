# Tier 0 locked read of the trained writer: addendum (DRAFT, not ratified, nothing built, fetched or launched)

Written 13 December 2026, before any document of the new batch exists and before any reply to it. Binds to
docs/loop/stages/TIER0_PREREG_20261212.md (sections 4, 5, 6 and 7 carry over unless this file says otherwise) and to
docs/loop/stages/TIER0_WRITER_SMOKE_ADDENDUM_20261212.md (sections 2 and 3: the winner goes once to a locked set, with
its thresholds written first). Decisions: D-1565 (winner: the trained writer), D-1570 (Seckin's yes: one locked read,
thresholds and documents written first, the 40 principle documents excluded), D-1574 (no paid repeat of u01 to u55;
a fresh, never-read held-out batch instead).

Label: pre-registered, hash-pinned single read, not sealed (decision A-0 of D-1570). No sealed launch path exists on
RunPod; nothing here is called sealed.

## 1. Why a new batch

- t01 to t20 informed the writer principles (addendum of 12 December, section 3) and cannot be the locked test.
  l01 to l20 are training-side documents and were never held out.
- u01 to u55 have already been answered by this exact writer: launch tier0-train-2 (12 December, replies.jsonl SHA-256
  7895973e35af12cfca4a75d66f2efe28cda5db9c575bec1d6105ef7197821ae6) used the base unsloth/Qwen2.5-7B-Instruct-bnb-4bit
  at revision bdd40416, adapter weights d05fa32c, greedy decoding, chat template cd8e9439, on an A40: the same settings
  as the development read tier0-trained-1. Those replies were scored and seen (D-1474). A second read would repeat known
  answers, and a threshold fixed now would be fixed after the result is known. So no held-out document that exists today
  is unseen for this writer.

## 2. The new batch (to be built; ids and hashes filled before any reply)

- File: benchmark/baselines/output_quality/documents_3.json, key planted_3.json, ids h001 to h110, split "third".
- Size: 110, not 55, for power (section 6): 22 of each kind (policy, procedure, report, terms, letter), 60 official
  texts under the UK Open Government Licence v3.0 and 50 invented ones marked "synthetic, test only", about a third
  clean, one fault in each faulty document, the same mix of origins and clean share as documents_2.json.
- Made the way documents_2.json was made, since that file has no builder script and no seed (it was written by hand in
  commit 9eae73ef: official pages fetched on 11 December with one fault planted by hand, invented documents written by
  hand, the key checked by an independent reader before any reply was seen). A new seed of a script therefore does not
  apply. The faults are not made by tools/output_quality_ogl.py's planting code: the trained writer learned from rows
  of that code, and a batch planted by it would favour the trained arm (D-1505's caveat).
- tools/tier0_dev_set.py is used for two parts only: drawing GOV.UK pages with a recorded new seed (proposed 1574)
  through its fetch step, and its overlap proof.
- Held apart, by source URL and by any 12 words in a row (the prereg's own overlap length, as
  output/tier0_dev/trained_arm/overlap_check.py and tier0_dev_set.build compute it, the prompt form's own words left
  out): documents.json (t01 to t20, l01 to l20), documents_2.json (u01 to u55), ogl_batch_1.json, the training rows
  (output/tier0_train/f2/training.json SHA-256 f5c7df61..., ogl_rows.jsonl SHA-256 976bff97..., the public correction
  rows 53ec46ad...), the development batches v1 (output/tier0_dev/dev_batch.json) and v2 (output/tier0_dev_v2,
  batch SHA-256 9c61b479...), the operator's principle and rating exports (output/tier0_operator/) and
  config/tier0_principles.json. Any hit refuses the document; the proof (counts and ids only) goes into the batch's
  manifest.
- The key is checked by a second reader who did not write it, before any reply exists; readings it adds are recorded
  in the key's note, as for planted_2.json.
- Once built, one commit adds to this section only: the id list, the SHA-256 of documents_3.json and planted_3.json,
  the keyed count (N_keyed), the clean count, and the copy-the-input score on `right`. That commit precedes any launch;
  nothing else in this file changes after it.

### 2a. Filled 13 December 2026 (batch built; no reply exists)

- Ids: h001 to h110, every id in the range, none missing (110 documents, 22 per kind).
- documents_3.json SHA-256 43f52c917b33fdff3bfc7dab4f34d6178695d23a86903701fd0424e158b2f1df.
- planted_3.json SHA-256 df239e36c3fd817ba408035de234bbcffbb4a733c207959b83d3fbff5b2f2898.
- N_keyed 110 (every document has a known right answer); clean 38; faulty 72, one fault each.
- Copy-the-input score on `right`: 38 of 110 (right on the 38 clean documents, a fix on none of the 72).
- Built in two halves (documents_3a/planted_3a h001 to h055, documents_3b/planted_3b h056 to h110, kept as the
  source record) and combined; overlap proof on the combined 110: 0 shared URLs and 0 shared 12-word runs against every
  set listed above and inside the batch.
- Second reading: an independent Opus reader who wrote none of it read all 110 before any reply
  (docs/loop/stages/drafts/TIER0_BATCH3_KEY_READ_20261213.md: 82 agreed, 18 disagreed, 10 doubtful); every change it
  asked for was applied (h057 and h092 replaced, second slips removed, wrong or-fixes removed, accept lists widened,
  plain apostrophes in accept wordings).
- Departure from section 2's mix, stated now: the clean documents are not split by origin as in documents_2.json
  (first half 9 official and 10 invented against documents_2's 4 and 15). `right` is scored per document, so the split
  changes no rule; it is reported beside the figures.

## 3. The arms, the same items, the same card

- Trained: the base above with the recipe 1 adapter, weights d05fa32cb89fb2cc0f79419f85e85ea36941a1c144f3e9d5ed137c66b61954ba,
  config a095183eb5e3738d971e58a242d9ff3fe5996804dfbc0e115ab831f2b9aebb9d (dev_adapters entry of
  config/locked_test_items.json, D-1559), form 3 (benchmark/baselines/output_quality/prompt.json SHA-256
  9522afa9...), greedy (do_sample false, one beam), max_new_tokens as in the dev read's prompts, ids `<doc>@trained`.
- Baseline: form 3 on the same base, no adapter, the same prompts byte for byte apart from the id suffix, ids
  `<doc>@form3`.
- Both on NVIDIA A40 (same_card_as tier0-form3-1), the same image digest
  python@sha256:fd3817f3a855f6c2ada16ac9468e5ee93e361005bd226fd5a5ee1a504e038c84, the same commit. pod_tier0.py asks
  one model per launch (tier0_ask.arm_reader takes one arm), so the two arms run as two launches on the same card type,
  not in one pod; making one pod ask both would be a code change with its own check, not taken here. One reply per
  document and arm, never asked again.

## 4. Measures, exactly as the prereg defines them

- Primary, tested: `right` (prereg section 4, criterion 9) over the N_keyed documents of the new batch whose right
  answer is known: every known fault put right, or a clean document left alone.
- "Does the reason belong to this change" (Phi 4 alone) is not tested: no kappa with the operator can be computed (D-1502),
  so by prereg section 4 only `right` is tested, still at 0.025. No jury runs for this read.
- Secondary, described: fault_fixed, left_alone, the number of replies that change nothing, every check of criteria 1
  to 8, Edit F1, the copy-the-input score, and the severity report (tools/tier0_severity.py) beside the frozen figures.

## 5. The rule, fixed now

Exact two-sided paired sign test over the documents whose `right` differs between the arms, alpha 0.025 (prereg
section 5). The trained writer passes if, and only if, all hold:

1. `right` is better than the form 3 baseline on the same items by that test (p at most 0.025);
2. `right` is above copying the input (more than the copy-the-input count written into section 2);
3. fault_fixed is higher than the baseline's. If 1 and 2 hold and 3 does not, the result is reported as "it changes
   less", never as "it reviews better", and it is not a pass.

"Worse" is claimed by the same test. Anything else is "not shown", which is not the same as absent. The 95 percent
document-resampled intervals (10,000 draws, seed 20261211) are printed beside and decide nothing.

## 6. Size and power

Assumed effect, from the one held-out comparison of this writer that exists (D-1474: 28 of 74 documents differ on
`right`, 20 better and 8 worse): exact power of the sign test at 0.025, computed for this file:

| keyed documents | power at 20 of 28 better | power at 65 percent better |
|---|---|---|
| 54 | 0.30 | 0.13 |
| 108 | 0.66 | 0.32 |
| 162 | 0.86 | 0.51 |

55 documents would most likely end "not shown" even if the gain is real. 110 is the proposal; 165 if Seckin wants a
read that settles it more often (about half again the build work, a few cents more on the card).

## 7. Earlier held-out figure for this adapter (D-1474, seen 12 Dec), given as description only

tier0-train-2 answered the 75 documents of t01 to t20 and u01 to u55 with this adapter. Against BEFORE (form 3,
tier0-form3-1): `right` 22 to 34 of 74 (better 20, worse 8, p 0.036, short of the 0.025 bar); fault_fixed 16 to 8 of 48
(p 0.008); left_alone 6 to 26 of 26; the input returned unchanged on 59 of 75 (BEFORE 10). Reading at the time: the
writer mostly learned to change less. These figures were seen before this file was written, they include the 20
documents that informed the principles, and they are not part of the rule in section 5.

## 8. Rules 20 and 21

- Rule 20: every arm gets a number on every item. An unreadable, empty, cut or missing reply counts wrong (not right,
  fault not fixed, clean document not left alone), and the full-coverage figure is reported for both arms. A smoke or
  coverage gate result is stated in one line beside the figure, never in its place.
- Rule 21: the writer has no declared "I am not sure" form, so abstentions A are 0 and every non-answer is a format
  failure F; budgeted accuracy BA = C / N equals the full-coverage share of `right`, reported for both arms. Nothing goes
  to the escalation queue from this read.

## 9. The single-workload smoke design (one per arm)

A paid run needs a smoke of the same workload (rp_launch.smoke_problem: same gpu, image and workload_sha256) with at
least smoke_min_replies (3) replies, and a smoke may not answer a locked item. So each arm's workload is:

- prompts.json: three development prompts first, dev-0001, dev-0002 and dev-0003 of development set v2, byte-identical
  to the ones tier0-trained-1 (trained) and the dev form 3 baseline answered, then the 110 locked prompts.
- Smoke spec: kind smoke, command python3 -u tools/runpod_jobs/pod_tier0.py --first 3, items_expected 3, minutes 40,
  cap 0.50 USD, same_card_as tier0-form3-1, reads_locked D-1574 (the package carries the locked texts although the
  smoke answers none of them; the guard refuses it otherwise).
- Paid spec: kind paid, the same command without --first, items_expected 113, smoke_launch_id the smoke above, the same
  gpu, image and workload_sha256, same_card_as tier0-form3-1, reads_locked D-1574, cap from rp_tier0.py pick at the
  live price.
- The three development replies of the paid run are compared byte for byte with the earlier dev read's: a
  reproducibility check, described only. Only the h ids are scored for section 5.

## 10. Guard change needed before any launch (written here, not applied)

In config/locked_test_items.json, in one reviewed commit after the batch exists and before any launch:

- allowed_looks: ["D-1463", "D-1467"] becomes ["D-1463", "D-1467", "D-1574"], with the note naming this addendum; the
  guard also needs D-1574's own entry line in docs/loop/DECISIONS.md.
- id_patterns: the one pattern gains the new ids:
  "t(0[1-9]|1[0-9]|20)|u(0[1-9]|[1-4][0-9]|5[0-5])|h(00[1-9]|0[1-9][0-9]|10[0-9]|110)", and id_patterns_note says so.
- text_files gains "benchmark/baselines/output_quality/documents_3.json", and text_sha256 gains its SHA-256 (CRLF read
  as LF), so that no other launch can carry the new texts.
- The runpod checks that pin the shipped allowed_looks (tools/runpod/runpod_checks.py, an_entry_line_with_an_offset_of_either_form_counts)
  are reviewed with it.

## 11. Code steps before the read (each with its own check)

- tools/output_quality_set.py: a third held-out file and split ("third"), scored alone; the u and t sets unchanged.
- The workload builder: rp_tier0.prepare with the three development prompts first; its held-out refusal must accept the
  h ids under reads_locked only.

## 12. Scoring (laptop, frozen scorer, small files)

R_T and R_B are the replies.jsonl of the trained and baseline paid launches as fetched. In this order, each once,
nothing chosen in between:

    py -3.12 -X utf8 tools/output_quality_train.py same --before R_B --after R_T
    py -3.12 -X utf8 tools/output_quality_set.py score --replies R_B --split third --out BASE_H.json
    py -3.12 -X utf8 tools/output_quality_set.py score --replies R_T --split third --out TRAINED_H.json
    py -3.12 -X utf8 tools/output_quality_set.py compare --before BASE_H.json --after TRAINED_H.json --out COMPARE_H.json
    py -3.12 -X utf8 tools/tier0_severity.py (as in output/tier0_dev/trained_arm, on the h ids)

The first line must pass (the same prompts in the same form), or prereg section 7 applies. The rule of section 5 is read
from COMPARE_H.json.

## 13. Cost and time (estimate, before any yes)

- Build: on the laptop and by agents, no rented machine: a polite GOV.UK fetch of about 120 pages (light), writing 50
  invented documents and 110 planted faults, an independent key check, the overlap proof. About 4 to 6 hours of agent
  time; no RunPod spend.
- Read: tier0-trained-1 took 12 minutes on the pod for 143 prompts (18:31 to 18:43 UTC, 12 December). Two arms of 113
  prompts each, each with a smoke: about 0.15 to 0.25 USD a paid launch and about 0.10 a smoke at the A40 price, about
  0.7 USD in all; caps about 0.65 a paid launch and 0.50 a smoke, 2.3 USD at worst. About 1 hour of wall time, the two
  arms in parallel. Every paid RunPod run waits for Seckin's yes (D-1442).
