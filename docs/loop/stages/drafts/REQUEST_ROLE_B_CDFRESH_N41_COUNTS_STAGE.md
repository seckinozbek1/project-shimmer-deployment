# REQUEST_ROLE_B_CDFRESH_N41_COUNTS_STAGE (DRAFT, not placed, not started)

Written 2026-12-03 04:20 +0300 by a lead helper under D-1273, D-1277, D-1279, D-1280 and D-1282, for
docs/loop/stages/drafts/CONTRADOC_NEWSHIMMER_PREREG_20261203.md TO_FILL 3, the role B parts of TO_FILL 4 and the open
part of TO_FILL 7 (sections 2, 3, 5, 6 and 8). Modelled on REQUEST_ROLE_B_CDFRESH_PREFINAL_COUNTS.md,
REQUEST_ROLE_B_CDFRESH_CLOUD_SUBSET.md (both worked) and REQUEST_ROLE_B_CAUSAL_B1_STAGE.md (the pinned-runner pattern
of D-1271). Unpaid: no model call, no API call, no rented machine, no network. The lead never reads a set file, a held
folder, a staged workload or a prompts file; it passes their paths to the light runner, the cloud runner and the
scorer. No reply of these 14 documents exists and none is read.

id: REQ-CDFRESH-N41-COUNTS-STAGE-20261203
written: TO_FILL (the lead writes the time from Get-Date in the same command that places the file)
answer_by: TO_FILL (the lead writes it from Get-Date when placing, written plus 60 minutes; the prereg's FINAL and the launch wait for this)
ACK: write `<USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev\CDFRESH_N41_STAGE\ACK-REQ-CDFRESH-N41-COUNTS-STAGE-20261203.md` (one line: "taken" and the time from your own clock) before step 0.

Paths: R = `<USER_HOME>\local\shimmer-roles`; IN = `R\_xfer\lead_to_B\cdfresh_n41_stage` (where the lead's place
script puts this request, the bundle and the runner); OUT = `R\_xfer\B_to_lead_dev\CDFRESH_N41_STAGE`; WORK =
`R\B\cdfresh_work\n41_14\` (your own work folder, never in `_xfer`); STOPPED = `OUT\BLOCKED.md`.

How to run commands (your Bash refuses compound commands): one plain command per Bash call. Never join commands with
`&&`, `;` or `|`, and never use `cd`. Give git the folder with `git -C <absolute path>` and give every file as an
absolute path. Never set GIT_DIR or any other environment variable. Every Python command runs as
`py -3.12 -I -X utf8`. Make folders with one `py -3.12 -c "import os; os.makedirs(r'<absolute path>', exist_ok=True)"`
call, never `cmd /c mkdir`. To compute a SHA-256 use `certutil -hashfile "<absolute path>" SHA256` (path in double
quotes) or one `py -3.12 -c` call. If a single command is still refused, write the refused command and the refusal
text to `OUT\BLOCKED.md` and stop.

Time limits: your start file sets BASH_MAX_TIMEOUT_MS; honour it. Run every long step (staging, prompt builds, digest
checks) in the foreground with a Bash timeout up to that limit, never in the background: an earlier part B run in the
background was killed at the 10-minute background limit. If a step would pass the limit, STOP with the step's name.

You are role B. Read ROLE_B_GATE.md first and keep its rules. Run each step as written, one at a time. Do not print,
list or copy any item or document id, any document text, label, gold, key, reply or prompt text, anywhere (screen,
log, result, the hand-back JSON). The opaque ids may and must appear inside the delivered set, held and workload
files of part B (set_ids.json, held\items.json, the staged workloads, which stage_workload names by id); never in
printed output, in BLOCKED.md or in the hand-back JSON. Your answer carries counts, yes or no, key names, bundle and file names, file paths inside the
repository, and SHA-256 digests only. No label goes to the lead beyond class counts. Copy every hash from this request
character by character.

A STOP at any step: write `OUT\BLOCKED.md` (the time, the part and step, one line of reason with names and counts only,
never an id or a text), then STOP. A later part never starts after a failed part. Write no DONE file on a stop. Do not
delete a partly written OUT; say in BLOCKED.md that it exists.

Context: your CDFRESH_DRAW hand-back (2 Dec 14:12) staged 60 ContraDoc documents as `cd_fresh_60_01` to
`cd_fresh_60_60` in a sealed order at e9cccd28. That seal cannot carry the D-1277 fixes and is not used. This run takes
the 14 bundles `cd_fresh_60_41` to `cd_fresh_60_54` (the set name `cd_fresh_60_n41_14`), staged fresh at the merge
commit 35ecbe91 ("new Shimmer 35ecbe91"), on the light path (development, unsealed, from a bound commit). Documents
`_21` to `_40` and `_55` to `_60` are not touched, not counted and stay unread.

## What the lead placed in IN

| File | Bytes | SHA-256 |
|---|---|---|
| `lead_31c856c3.bundle` (git bundle, one head, tip `31c856c3b6a3d5dc93df5f08813cb94b155bf5bb`) | 3,933,491 | `60700b61584547b1f7c374bfec8fd4f260c676c6ebe4e1e5f16b08e10284e343` |
| `cdn41_stage_run.py` (the pinned runner, see part B) | 29,986 | `432fdbb63156e6c5bb9d7e9176556e4ba5e3310fe7e53a914c17e5994e75d72f` |

## Part 0. Checks (any difference: STOP, build nothing)

- Each file in IN above: size and SHA-256 equal to the table.
- `OUT\CDFRESH_N41_STAGE_DONE.json` and `OUT\BLOCKED.md` do not exist.
- Your CDFRESH_DRAW hand-back is unchanged: `MANIFEST_CDFRESH.json` SHA-256
  b572027690d0db641fd5279f0435ab9bcc7871005b291d77ab14d1b147dd4f61, `cloud\cd_fresh_60\set_ids.json` SHA-256
  db9f030b31abcb4243f34f16e622004855749366f5e15dff639889808c1faf4c (report only the count of manifest files checked
  and the count differing).
- The bundle, in your code store (the one holding `refs/remotes/lead/beta-freeze-2`), in order:
  - `git -C <code store> bundle verify <IN>\lead_31c856c3.bundle`; a non-zero exit is a STOP (a missing
    prerequisite is named in BLOCKED.md by its commit id);
  - `git -C <code store> bundle list-heads <IN>\lead_31c856c3.bundle` shows exactly one head; fetch it as
    `refs/remotes/lead/n41-31c856c3` (`git -C <code store> fetch <IN>\lead_31c856c3.bundle <head>:refs/remotes/lead/n41-31c856c3`);
  - `git -C <code store> rev-parse refs/remotes/lead/n41-31c856c3` prints `31c856c3b6a3d5dc93df5f08813cb94b155bf5bb`;
  - `git -C <code store> merge-base --is-ancestor 35ecbe911bae93f576e1f5553f4d3343c1e661e1 31c856c3b6a3d5dc93df5f08813cb94b155bf5bb`
    exits 0, and `git -C <code store> rev-parse 35ecbe91^{tree}` prints `675214f47bed30eaea8a673b513b2bf21e244320`;
  - two detached worktrees, new folders: `R\B\code_n41_stage\` at 35ecbe911bae93f576e1f5553f4d3343c1e661e1 (the
    staging tree) and `R\B\code_n41_read\` at 31c856c3b6a3d5dc93df5f08813cb94b155bf5bb (the reader tree). If a folder
    exists from an earlier start, its HEAD must be that commit and `git status --porcelain` empty, else STOP;
  - git blob ids (`git -C <code store> rev-parse <commit>:<path>`), else STOP:

    | Commit | Path | Blob id |
    |---|---|---|
    | 31c856c3 | benchmark/baselines/cd_split_counts.py | 5877293dce32d5b19f0d3ff2dccdd79922a606a2 |
    | 31c856c3 | benchmark/baselines/newpools_read.py | a3f2736898982441234e6a5a54c1b1d330712d24 |
    | 31c856c3 | benchmark/baselines/cd_cloud_rows_capture.py | 115483350d9437e581aa281ce9823ee168447b0b |
    | 35ecbe91 | tools/stage_workload.py | fe9a830deaa425bb6a14530e246b9931d9bf5bc1 |
    | 35ecbe91 | benchmark/baselines/replay_prompts.py | 466a8638fee0b9f2e6d3a43867adf08f2acb0b80 |
    | 35ecbe91 | benchmark/baselines/cloud_reference.py | 28e6a8eacf5abaa92997906fd5322f47ef4c0d2e |
    | 35ecbe91 | benchmark/baselines/gate_score.py | 1c105e1744570ac97d031d5793964df264b7d857 |
    | 35ecbe91 | benchmark/baselines/b1_prompt.json | aed1480a0f8e799d53b2f1da1cfc033aba717cb9 |

  - SHA-256 of the files in the worktrees (LF bytes as checked out from the commit): in `code_n41_read`
    cd_split_counts.py `719ffd5587a0bc938d2459a634ed5fcbd754b647f6106e79fa53df452be324a9`, newpools_read.py
    `9f9d838a011743ecd642c823469b0df482095be5f96e22a57683abdb1a45942d`, cd_cloud_rows_capture.py
    `0690af2ba2b0d82ac4537e99a925d30c0caa3101d1c232690b22189fb74f3d65`; in `code_n41_stage` b1_prompt.json
    `1ae97a76503bf068df30e83ed700c6bcafc1987e9c1de1bb5065a5445d6ae0ee`. If your checkout turned LF into CRLF, report
    the SHA-256 of the LF form (CRLF replaced by LF) and say so.
- Change no other ref; touch nothing in your other code trees.

## Part A. Class counts of the 14 (prereg TO_FILL 3)

1. In WORK only, through your bundle-to-id map, the opaque document ids of the bundles `cd_fresh_60_41` to
   `cd_fresh_60_54`, the bundle number taken from the bundle name, never from any sort of ids. STOP if a bundle name is
   missing from the map, a document appears twice, or a document is not in `cloud\cd_fresh_60\set_ids.json`. Print
   the count only (14).
2. By your own key, counts only: positive and negative documents of the 14, and per tier (0, 1, 2) the positive and
   negative counts. No id, no label of an id.
3. Checks against the counts already recorded for `_41` to `_60` (19 positive and 1 negative; tier 1 18 and 0, tier 2
   1 and 1; tier 0 none). STOP if: the total is not 14; positives are not 13 or 14; negatives are more than 1; tier 0
   holds any document; tier 1 holds a negative or more than 14 positives; tier 2 holds more than 1 positive or more
   than 1 negative.
4. From the counts: the majority floor (larger class over 14) and the minority floor (smaller class over 14), each to
   four decimals, and the `--expect-counts` value of benchmark/baselines/cd_fresh_classes.py (the class counts largest
   first, comma joined, for example "13,1"; a single class gives "14" and you say so: balanced accuracy is then
   undefined, "no negative document").

## Part B. Staging at 35ecbe91 (prereg TO_FILL 4, role B parts)

Your settings refuse a command line that names a full prompts file (D-1271). Every step below that writes or reads a
prompts file (the B1 `replay_prompts.json` and the cloud `b1_prompts.json`) runs only through the pinned runner
`<IN>\cdn41_stage_run.py`. Copy it to `R\B\work\cdn41_stage\cdn41_stage_run.py` (a new folder) and check its SHA-256 is
still the one in the IN table; do not edit it. Each runner call is one command, `py -3.12 -I -X utf8
R\B\work\cdn41_stage\cdn41_stage_run.py <subcommand> ...` with the flags its own `--help` prints; it prints counts and
digests only. Exit 2 prints `refused: <reason>`: that is a STOP; copy the reason line into BLOCKED.md, no rerun, no
edit, no flag changed.

The runner's defaults are this request's paths: `--code` is `R\B\code_n41_stage`, the staged folder `OUT\staged`, the
cloud folder `OUT\cloud\cd_fresh_60_n41_14`, the passes file `OUT\passes_cd_n41_14.json` and the token file
`OUT\TOKEN_COUNTS_N41_14.json`. Every part first checks that `code_n41_stage` is at
35ecbe911bae93f576e1f5553f4d3343c1e661e1 with `git status --porcelain` empty. The commands below are each one line.
Below, RUN stands for `py -3.12 -I -X utf8 <USER_HOME>\local\shimmer-roles\B\work\cdn41_stage\cdn41_stage_run.py`;
write it out in full in every command.

1. Workloads: one keyless bundle a document for the 14, staged by `tools/stage_workload.py` in `code_n41_stage` from
   your CDFRESH_DRAW source material for `_41` to `_54` (the same documents, byte-unchanged inputs; the adapter
   layout `context\` and `conventions\` that stage_workload reads, with the build's `items.json`). Item ids
   `cd_fresh_60_41` to `cd_fresh_60_54`. Layout as light_run reads it: `OUT\staged\<item>\workload\` and
   `OUT\staged\<item>\b1\items.json` (stage_workload's `--items-out`). First write, in WORK only, the sources file
   `WORK\n41_sources.json`: `{"items_json": "<absolute path of the build's items.json>", "bundles":
   {"cd_fresh_60_41": "<absolute path of that bundle's source folder>", ..., "cd_fresh_60_54": "..."}}` (exactly the
   14 names; it is never printed and never goes to `_xfer`). Then:
   `RUN stage --sources <USER_HOME>\local\shimmer-roles\B\cdfresh_work\n41_14\n41_sources.json`
   It prints `bundles`, `members`, `items` (14 and 14 expected) and `multi_round` (0).
2. B1 replay prompts, form b1 (the contradoc entry of b1_prompt.json 1ae97a76; doc_judge.build --b1 under J1's config,
   form b1 kept, as CD_FRESH_60 was built, then read back by the bound reader replay_prompts.load_prompts):
   `RUN b1`
   It writes `OUT\staged\<item>\b1\replay_prompts.json` for each item and prints `items` (14), `prompts` (28, two an
   item) and each file's SHA-256. Then the B1 passes file:
   `RUN passes --compare <the full path of the CD_FRESH_60 passes file you hold>`
   It prints `passes_sha256` (expected 3ba37325b172943663657c41928d4a07be2e762f1a7be7d68e548658669f922f, the
   lead's CD_FRESH_60 passes_b1.json) and `passes_equal_cd_fresh_60` (yes or no). If you hold no CD_FRESH_60 passes
   file, run `RUN passes` and report "no file held". `passes_equal_cd_fresh_60` = no, or a `passes_sha256` other than
   the expected one, is a STOP.
3. `OUT\staged_digests.json` (beside `OUT\staged\`; the lead's integrity record of the staging, in the shape of
   light_run's staged_digests; this development-path run reads `staged\<item>` directly through `--staged`) (`commit` 35ecbe91, `workloads` {item: {path:
   SHA-256}}, `b1_items` {item: {sha256, replay_prompts_sha256}}), and its one check (every file of `OUT\staged\`
   equals staged_digests.json file by file):
   `RUN digests`
   It prints `staged_digests_sha256`, `staged_files_checked` and `staged_files_differing`; any difference is a STOP.
4. Cloud layout of the 14, in `OUT\cloud\cd_fresh_60_n41_14\` (built as in your CDFRESH_CLOUD_SUBSET hand-back):
   - `held\`: the held document folders of exactly the 14, copied unchanged from `cloud\cd_fresh_60\held\`, and one
     `held\items.json` holding exactly the rows of `cloud\cd_fresh_60\held\items.json` whose `document_id` is among
     the 14, each row unchanged, same order (`benchmark` is `contradoc`);
   - `set_ids.json` in gate_score.set_items' contradoc shape: exactly the rows of `cloud\cd_fresh_60\set_ids.json`
     whose `document_id` is among the 14, each row unchanged, same order, under the top key `contradoc`;
   - `b1_prompts.json`, through the runner, which calls `benchmark\baselines\cloud_reference.py gate-prompts` in
     `code_n41_stage` (no provider call; both groups, form b1), then checks the points below, once `held\` and
     `set_ids.json` are written:
     `RUN cloud`
     It prints `b1_prompts_sha256`, `set_ids_sha256`, `prompt_count` (28), `prompts_per_group` (14 and 14),
     `documents` (14), `items` (14), `held_documents` (14) and `label_like_fields` (0).
   - STOP if `set_ids.json` does not list exactly 14 documents and 14 items, if its items differ from
     `held\items.json`'s, if the prompts file does not hold exactly one judge_direct and one judge_reason prompt an
     item (28 prompts, 14 a group), or if any item is missing or extra in it (the runner refuses on each).
   - Keyless: no label, gold, answer, expected, truth, verdict or key field in any delivered file (by field name, and
     none of the bundle-to-id map's keys appear). The runner checks the prompts files by field name (the carried
     `b1_prompt` template and `config` apart); check `held\`, `set_ids.json` and the map's keys yourself. Any such
     field found, by the runner or by you, is a STOP (name the file and the field name only, never its value).
5. Pins, computed in `code_n41_stage` by `gate_score.id_list_digest` over the opaque ids of `set_ids.json`, no id
   printed: `document_ids_joined`, `document_ids_lines`, `item_ids_joined`, `item_ids_lines`, the counts `documents`
   and `items`, the SHA-256 of `set_ids.json` and of `b1_prompts.json`. Check them once by `gate_score.declared_set`
   on a fixture copy of the sets file in WORK (an entry `cd_fresh_60_n41_14` with these four pins and counts,
   benchmark contradoc); print only "declared_set ok" or its refusal text. Never write to the config of any checkout.
   `RUN pins --fixture <USER_HOME>\local\shimmer-roles\B\cdfresh_work\n41_14\sets_fixture_n41.json`
   (a new file; the runner copies `config\cloud_reference_sets.json` of `code_n41_stage` into it with the entry added
   and prints the pins, counts, both SHA-256 and the `declared_set` line).
6. Token counts, as TOKEN_COUNTS_CDFRESH_SUBSET.json, key `cd_fresh_60_n41_14`, counts and digests only: `prompts`,
   `prompts_per_group`, `documents`, `chars_total`, `chars_max_prompt`, `chars_max_document`, `b1_prompt_sha256`
   (expected 1ae97a76503bf068df30e83ed700c6bcafc1987e9c1de1bb5065a5445d6ae0ee), `prompt_digest_cloud` and
   `prompt_digest_bundles` (from `doc_judge.build --b1` over the 14 staged bundles), through the runner. The two
   digests must be equal, else STOP. No Anthropic count_tokens call.
   `RUN tokens`
   (writes `OUT\TOKEN_COUNTS_N41_14.json`; a prompt's characters are its system turn plus its user turn; the digest is
   the SHA-256 of the sorted per-prompt SHA-256 of system + LF + user, joined by LF).
7. Not-sure forms on the new material, from the pinned prompts only (never a reply). For each source report the
   repository or bundle path of the file and the field holding the option list, `present` (yes or no: does it offer a
   "not sure", "cannot tell", abstain or equivalent answer among its allowed answers), and when present the SHA-256 of
   the exact option wording (UTF-8, the option string as written, no quotes, no trailing newline) and its character
   count. Do not print the wording.
   - B3: the prompt whose answer becomes the document's binary label in B3 on these 14 staged bundles (name the file
     inside the workload); expected as at e9cccd28: none. If B3 has more than one such prompt, report each.
   - B1: the contradoc entry of b1_prompt.json at 35ecbe91; expected `06be3f2d231bc4d7ba0893df393c1e2619214ecb62cbf891e1ecf8e0b7d03a31`, label "undecided" (you may print this label name), offered, not invited.
   - cloud: the judge_reason group of `OUT\cloud\cd_fresh_60_n41_14\b1_prompts.json`; expected the b1 form's
     06be3f2d; say whether every judge_reason prompt carries the same option set (yes or no, and the count of distinct
     option-set digests).
   Then one line: do the three sources offer the same not-sure option (same digest), yes or no. A difference from the
   expected values is reported, not a STOP. The B1 and cloud lines come from `RUN notsure` (it prints, for each, the
   path, the field, `present`, `option_sha256`, `chars`, `invited`, and for the cloud `distinct_option_sets`); the B3
   line is yours.
8. Light-path pin inputs: the install lock your staging used (the `install.lock` of the B3 support files at 35ecbe91):
   its SHA-256 in LF form, and yes or no that it begins `2e585327`. The lead builds the pin itself (`light_run.py pin`)
   and checks it against `56eedc87`; if your staging writes a B3 or B1 manifest, report each one's path and SHA-256
   so the lead can build it. A difference is reported, not a STOP.

## Part C. Drafted cloud_reference_sets entry (fragment only)

You do not edit the repository config. Write `OUT\CLOUD_REFERENCE_SETS_N41_ENTRY.json`, one JSON object for the
`sets` array of config/cloud_reference_sets.json, shaped as below, with every pin from part B step 5 written in full
(64 hex) and the counts from it:

```
{
 "name": "cd_fresh_60_n41_14",
 "benchmark": "contradoc",
 "documents": 14,
 "items": 14,
 "source": "CONTRADOC_NEWSHIMMER_PREREG_20261203.md sections 2 and 4, cd_fresh_60_41 to cd_fresh_60_54 of the CD_FRESH_60 sealed order, staged at 35ecbe91, cloud reference judge_reason (decision id: the lead's)",
 "pins": [
  {"over": "document_ids", "forms": ["joined"], "sha256": "<document_ids_joined>"},
  {"over": "document_ids", "forms": ["lines"], "sha256": "<document_ids_lines>"},
  {"over": "item_ids", "forms": ["joined"], "sha256": "<item_ids_joined>"},
  {"over": "item_ids", "forms": ["lines"], "sha256": "<item_ids_lines>"}
 ]
}
```

Leave the decision id words as written; the lead adds the entry with its decision id and runs check 339 alone.

## Part D. rows_capture.py (prereg TO_FILL 7)

Report the full SHA-256 of your own `rows_capture.py` (the copy your NEWPOOLS_AFTER and CDFRESH_PREFINAL_COUNTS
hand-backs used; not tracked in git) and yes or no that it begins `54b7d954`. Run nothing with it. A different hash is
a STOP for the scoring only: report it, do not change the file.

## Deliver

To `OUT\`, keyless only:
- `staged\` and `passes_cd_n41_14.json` (part B steps 1 to 3), `cloud\cd_fresh_60_n41_14\` (step 4),
  `CLOUD_REFERENCE_SETS_N41_ENTRY.json` (part C);
- `TOKEN_COUNTS_N41_14.json` (step 6);
- `CDFRESH_N41_STAGE.json`: `{"commit_staged": "35ecbe91", "reader_commit": "31c856c3", "counts": {"total",
  "positive", "negative", "tiers": {"0": {"positive", "negative"}, "1": {...}, "2": {...}}, "majority_floor",
  "minority_floor", "expect_counts"}, "staging": {"staged_digests_sha256", "passes_sha256", "passes_equal_cd_fresh_60",
  "staged_files_checked", "staged_files_differing"}, "cloud": {"set_ids_sha256", "b1_prompts_sha256", "prompt_count",
  "prompts_per_group", "documents", "items", "first_bundle": "cd_fresh_60_41", "last_bundle": "cd_fresh_60_54",
  "pins": {"document_ids_joined", "document_ids_lines", "item_ids_joined", "item_ids_lines"}, "declared_set": "ok" or
  the refusal}, "not_sure": {"B3": [{"path", "field", "present", "option_sha256", "chars"}], "B1": {...}, "cloud":
  {..., "distinct_option_sets"}, "same_everywhere"}, "light_path": {"install_lock_sha256", "begins_2e585327",
  "manifests": {path: SHA-256}}, "entry_sha256": "<SHA-256 of CLOUD_REFERENCE_SETS_N41_ENTRY.json>",
  "rows_capture_sha256", "rows_capture_begins_54b7d954", "runner_sha256", "bundle_tip": "31c856c3"}`;
- `CDFRESH_N41_STAGE_RESULT.md`: the part 0 to D results in plain lines (every count and digest, the declared_set
  line, the not-sure lines), the SHA-256 of CDFRESH_N41_STAGE.json;
- last, `CDFRESH_N41_STAGE_DONE.json`: `{"status": "DONE", "result_sha256": "<SHA-256 of CDFRESH_N41_STAGE.json>",
  "staged_digests_sha256": "<...>", "set_ids_sha256": "<...>"}`.

Keep the bundle-to-id map, the list of the 14 and every key and label in your sealed pool; you score later. Never put
any of them into `_xfer`.

Looks: staging and counting are not a look; the look counter of the set stays 0 in your records. No generation call,
no reply read, no embedding, no edit of the runner, a prompts file or any repository file, no ALLOWED_STARTS.json, no
deletion. Report counts and digests only, then STOP.

---

## Notes for the lead (not part of what role B reads; delete before placing)

- Bundle: make `lead_31c856c3.bundle` from a new ref at 31c856c3 (tip `31c856c3b6a3d5dc93df5f08813cb94b155bf5bb`)
  excluding a commit role B already holds (e9cccd28 or later), run `git bundle verify`, and fill its bytes and SHA-256
  in the IN table. 35ecbe91 is an ancestor of 31c856c3 (checked 04:20; 10 commits between). Blob ids and SHA-256 in
  part 0 were taken from `git rev-parse` and `git show <commit>:<path> | sha256sum` at 04:20 on 3 Dec.
- Folder: decided 04:35, IN is `_xfer\lead_to_B\cdfresh_n41_stage\` (inside the `--add-dir` the earlier start files
  already give role B); the bundle, runner and request go there. Opus check 04:33 (NOT-READY, 5 items) answered:
  ids allowed inside delivered files only, a STOP on a label-like field, a STOP on unequal passes, IN fixed, and
  staged_digests.json named the lead's integrity record (the development path reads staged\<item> through --staged;
  light_run's sealed-set path alone reads staged_digests.json and needs a plan.json, not used here).
- Runner: `cdn41_stage_run.py` written 3 Dec (scratchpad `cdn41stage\cdn41_stage_run.py`, 29,986 bytes, SHA-256
  432fdbb6..., LF; digests moved beside staged at 04:30). Parts stage, b1, passes, digests, cloud, pins, tokens, notsure; `--dry-run` on each prints the
  git checks and subprocess lines and writes nothing. replay_prompts.py has no builder, so the B1 replay prompts are
  built by doc_judge.build --b1 under J1's config (CD_FRESH_60 build.py's b1_replay_prompts rule) and read back by
  replay_prompts.load_prompts. Grep this request's commands against role B's settings deny rules (role_start_check)
  before placing.
- After the hand-back (all unpaid): TO_FILL 3 from `counts`; TO_FILL 4 from `staging`, `cloud`, `not_sure` and
  `light_path` (build the pin with `light_run.py pin`, compare with 56eedc87); add the part C entry to
  config/cloud_reference_sets.json with a new decision id in its `decisions` list, then check 339 alone; TO_FILL 7
  from `rows_capture_sha256`.
- Start file: model on start_b_cdfresh_prefinal_counts.cmd (CRLF line ends; BASH_MAX_TIMEOUT_MS=2700000,
  CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0, KMP_DUPLICATE_LIB_OK=TRUE, HF_HUB_OFFLINE=1, PYTHONDONTWRITEBYTECODE=1);
  guards: request present, CDFRESH_DRAW_DONE.json present, CDFRESH_N41_STAGE_DONE.json absent. Start through
  tools/loop/role_starter.py (allow-listed, role_start_check PASS, at most two role starts at once). Write `written`
  and `answer_by` from Get-Date in the placing command.
