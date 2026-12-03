# Negotiation attempt 4: the 20 confirmation items, drawn and locked (D-1334, D-1335)

Written by the lead at 2026-12-03 18:39 +0300. The draw was made by role S at 18:3x on 3 December 2026, before any dev36 C2 output existed. No C2 reply exists at the time of writing. Item ids are only in role S's private folder. This file holds the seed, the rule and the hashes, and it is locked: any later edit or redraw voids the confirmation run.

- Source: attempt 4 validation set val40 (40 items).
  - Ids SHA-256, sorted with LF endings: 7a78c82d6cf5d8100e6b4e65e584e27649f0f84bc79cb728884ef17f76eea75c.
  - This equals the items digest in NAT4_HANDBACK.json (record SHA-256 dc370ad05fe384cbc932dc49a3b1f73472017dc153293c8877ef5868c78652ca).
- Structure: score_neg_advisor.structure_of (file SHA-256 b55e2cc79747f0d089702adabd2b421917aeb1fc93ce38a474c107314f8f1a92), unchanged.
- Seed: 20261203. The rule was written in the draw script before the draw:
  - Divide 20 equally across the structures present.
  - Within each structure, take the sorted ids and draw with random.Random(20261203).sample.
  - Leftovers and shortfalls follow sorted structure order.
- Draw script: role S negatt4_confirm/draw20.py, SHA-256 d07fbf3b164223139cce9612b6448ef7d4801c4826c0fc59060147a5f29a2991.
- Counts per structure (in the 40, then in the 20):

| Structure | In the 40 | In the 20 |
|---|---|---|
| one_vs_coalition | 10 | 5 |
| teams | 10 | 5 |
| three_or_more | 10 | 5 |
| two_singles | 10 | 5 |

- CONFIRM20_IDS.txt: SHA-256 e751d7684a42a050ffdebac71fa8f4c3b663ebe202a69448f3c0900e71e36529 (20 ids, 420 bytes).
- HELD20_IDS.txt: SHA-256 48f5db17c2a8dc88b5d00511c5dd464803d65c2c25701d2bd78289857670cd03 (20 ids, 420 bytes).
- Stored answers on the 20 (counts):
  - B1, QS, QSR and cloud: 20 of 20 each.
  - pipeline alone: 19 of 20.

## What runs, and only if

The confirmation run happens only if dev36 C2 passes docs/loop/stages/ND36_C2_PASS_LINE_20261203.md. It is one run of the Shimmer arm on these 20 items, with C2's package.
- "Shimmer" is QS, the quote-checked system (D-1150): system_advice with C2's config, composed with the stored B1 answers. QSR is not run.
- It is compared on these 20 with the stored B1, QS (attempt 4) and cloud answers.
- The criteria, the automatic scores and the same three blind readers are written in a separate pass line before the run.

If C2 fails, nothing runs, and whether to try dev36 again goes to the operator as a SORU.

After this run the 20 items no longer count as validation. In v1.0 they are replaced by 20 newly generated items (AFTER_V1_PLAN, D-1334).
