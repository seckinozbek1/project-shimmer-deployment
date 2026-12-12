# Change to config/locked_test_items.json for the third held-out batch (DRAFT, not applied)

Binds to docs/loop/stages/TIER0_LOCKED_READ_ADDENDUM_20261213.md section 10 (D-1574). Apply in one reviewed commit after
documents_3.json exists and its SHA-256 is known, and before any launch. config/locked_test_items.json is not edited by
the commit that carries this file.

## The exact edits (four keys; nothing else moves)

1. `allowed_looks`

       before: ["D-1463", "D-1467"]
       after:  ["D-1463", "D-1467", "D-1574"]

   `allowed_looks_note`: append "D-1574, the locked read of the trained writer on h001 to h110
   (TIER0_LOCKED_READ_ADDENDUM_20261213.md)". docs/loop/DECISIONS.md must hold D-1574's own entry line (a heading
   `## D-1574` or a list line starting with a date, a time, +03:00 or +0300 and D-1574); a mention is not enough.

2. `id_patterns`

       before: ["t(0[1-9]|1[0-9]|20)|u(0[1-9]|[1-4][0-9]|5[0-5])"]
       after:  ["t(0[1-9]|1[0-9]|20)|u(0[1-9]|[1-4][0-9]|5[0-5])|h(00[1-9]|0[1-9][0-9]|10[0-9]|110)"]

   `id_patterns_note`: "exactly t01 to t20, u01 to u55 and h001 to h110; u00, t21, u100, h000, h111 and t1 are not locked.
   Matched only in id positions (see note)."

3. `text_files`: add, after documents_2.json,

       "benchmark/baselines/output_quality/documents_3.json"

   The note's rule (3) then also matches the h documents' whole-text SHA-256 and any 12-word run, anywhere in a package.

4. `text_sha256`: add, after the documents_2.json line (comma on the previous line),

       "benchmark/baselines/output_quality/documents_3.json": "<SHA256_OF_documents_3.json_CRLF_READ_AS_LF>"

   The placeholder is filled from the batch commit's id-and-hash record (addendum section 2); it is not guessed. A file
   that differs refuses every launch with no reads_locked. `text_sha256_note`: add "documents_3.json at its batch commit
   (D-1574)".

Also `id_keys_note`: "clean and faulty are the lists of planted.json, planted_2.json and planted_3.json".

## Reviewed with it

- tools/runpod/runpod_checks.py, an_entry_line_with_an_offset_of_either_form_counts, pins the shipped allowed_looks: its
  expected list gains D-1574 in the same commit.
- A launch that carries h ids or the documents_3 texts without reads_locked D-1574 must refuse after the change, and a
  launch with reads_locked D-1574 must pass for the three development prompts at the head of the workload plus the 110
  locked ones (the smoke carries the locked texts although it answers none: the spec names reads_locked as the addendum
  section 9 says).
- tools/output_quality_review.py HELD_OUT_IDS is ("t", "u"); "h" is added there in the same commit (review and operator
  build refuse a held-out id on the training side).
- Neither the held-out launch guard nor rp_model's held-out refusal reads ids from code: the guard reads this file, so
  until it is applied an h id is not locked. Do not run any step that makes documents_3.json prompts before it is.
