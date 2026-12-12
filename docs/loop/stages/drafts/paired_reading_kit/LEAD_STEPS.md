# Paired reading kit: lead steps (D-1377, D-1404 to D-1406; code review of 9b310814)

Design: docs/loop/stages/drafts/PAIRED_READING_DESIGN_20261209.md (revision 4). Proofs:
`py -3.12 -X utf8 -B docs/loop/stages/drafts/paired_reading_kit/proofs.py` (invented fixtures only; 24 proofs, all run
in the main checkout; in role S's kit-only clone 3 are skipped because role_start_check.py and the design are absent).

What the lead reads: exit codes in its own role_starts exit files, and the hand-backs the Python steps write
(SURVEY.json, PREP.json, PROBE.json, AGREE.json, FINAL.json, PAIRED_COUNTS.json). AGREE.json's sessions_validated
is the only per-session count the lead uses: those counts have passed every hand-back check. The lead never opens
DONE.md, a VERDICTS file, a PAIRS.md, a session result JSON, the map, RENDERED.json or anything in control\. Reader
and EXAMPLES session results go to <run>\control\sessions (role S), not to role_starts. Every start file goes
through tools/loop/role_start_check.py before it is started.

1. Commit the kit on its own branch (for example fix/paired-reading-kit), after the staged-diff key scan.
2. Place it: `py -3.12 -I -X utf8 -B <kit>\place_paired.py --repo <main> --ref fix/paired-reading-kit
   --dest <roles>\_xfer\lead_to_S\paired_reading --work <empty scratch folder>`. It makes one orphan commit holding
   only the kit folder (new local branch paired-kit-<orphan8>), bundles it, verifies it inside a fresh clone, and
   prints the bundle name, size, SHA-256, the source commit and the ORPHAN commit. Record them in DECISIONS. Role S
   clones the bundle into a fresh folder of its own (for example <roles>\S\paired\kit_<orphan8>); the kit path below
   is that clone's docs\loop\stages\drafts\paired_reading_kit.
3. Write the kit configuration from kit_config.example.json into <roles>\_xfer\lead_to_S\paired_reading\
   kit_config.json from the records. Leave expect_sha256, render_fields, key_paths and the answer whitelists until
   the survey.
4. Step files: `py -3.12 -I -X utf8 -B <kit>\paired_sessions.py steps --roles <roles> --role-starts
   <main>\docs\loop\private\role_starts --kit <role S kit path> --kit-commit <orphan commit, 40 hex> --run-root
   <roles>\S\paired\PR1 --config <roles>\_xfer\lead_to_S\paired_reading\kit_config.json --written <now>
   --answer-by <time>`. It writes the SURVEY, PREP, PROBE_CHECK, AGREE and FINAL requests and start files and the
   EXAMPLES start file (CRLF). Every one of these start files stops unless the clone is at the orphan commit and
   clean.
5. SURVEY (D-1414). Arm sources not yet known may be globs under a stated role S root ({"root": ..., "glob": ...});
   SURVEY.json lists their matched file names and counts (a name holding an item id redacted and counted; over 50
   names counts only), the old-reading files the same way, the selected count and id digest (b90b9ba3... expected),
   the item-set folder digest and its id digest (compare with abd61cf1... before filling expect_ids_sha256), and per arm the counts of no-text, unparsed,
   raw-text and object answers. Pin every arm's paths from it before PREP (PREP refuses a glob). From SURVEY.json (counts and field names only): record the item set file SHA-256 and the cloud model id
   (printed only if it looks like a model id) in DECISIONS; fill expect_sha256, render_fields, key_paths and the
   answer whitelists; confirm every arm shows the 26 items found and 0 unknown keys, unclassified lines and metadata
   lines.
6. PREP: replace RULE_SHA256 in REQUEST_ROLE_S_PAIRED_PREP.md with the rule file's SHA-256 over LF bytes, then run
   it. PREP.json gives the build id, the kit commit and the sessions (3 or 4 items each) with their characters.
7. Reader start files: `paired_sessions.py starts --handback <PREP.json> --run-root <roles>\S\paired\PR1 --roles
   <roles> --role-starts <role_starts>`; the probe start: the same with `--kind probe`.
8. Probe first: start_s_paired_probe.cmd, then start_s_paired_probe_check.cmd. Go on only if PROBE.json says PASS:
   every session's settings equal the probe's except the reader folders, the probe read its control target and was
   refused every deny target, and the session record lists a permission denial for each.
9. Seats 1 and 2: the S1_K*, S2_K* sessions, at most two at once; then S1_SW and S2_SW after each seat's main ones.
10. AGREE. AGREE.json lists the third seat's sessions; write their start files with `starts --handback <AGREE.json>
    --kind third` and run them.
11. FINAL: replace OLD_READINGS_ARG in REQUEST_ROLE_S_PAIRED_FINAL.md with `--old-readings <files>` (rows made by
    `paired_agree.py old-convert`, if role S can find the old readings) or with nothing (V6 then prints "not
    available"); run it. PAIRED_COUNTS.json is the beside row's source (design 8.2); FINAL also writes the EXAMPLES
    request into control\.
12. EXAMPLES last (start_s_paired_examples.cmd: Read and Write only, the operator's folder its only extra folder);
    its output goes only to _seckin, unopened by the lead.
