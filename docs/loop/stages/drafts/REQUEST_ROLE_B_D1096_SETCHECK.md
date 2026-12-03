# Request to role B: D1096_SETCHECK, verify that two held sets are unread (D-1096, D-798, D-879, D-848; written 29 Nov 2026, 15:33 +03:00)

Written by a helper of the lead under D-1096 (Seckin 29 Nov 2026 15:22: ContraDoc is measured only on the unread BDRAW1
contradoc_val set, after it is verified unread; SciTab on a set Shimmer never ran or was tuned on). Your role rules are
ROLE_B_GATE.md. Unpaid: no model call, no rented machine, no network, no launch. Python through Bash, every command with
absolute paths, no `cd`. You never print or hand back a key, a label of one item, a gold value, a document text or an id
of either set: you hand back counts and digests only. No id of either set reaches `_xfer` or `_handoff`.

## Never end silently

If you must end before the hand-back for any reason (a missing input, a digest mismatch, a look on record, a command
refused, an error), write `<USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev\D1096_SETCHECK_STOP.txt` first: the
step, the command, the error text (no key, label, id or text). Then end.

## Folders

- `I` = `<USER_HOME>\local\shimmer-roles\_xfer\lead_to_B\d1096_setcheck` (this request, `quick_set_ids.json`
  SHA-256 `0127b0809d762fcd4d33602e54cb4ef39a9e727442fcccbdf541104e3283a1f1`, `claim_set_ids.json` SHA-256
  `b0a942ad5dd3ba9a544beb4296056d030b73a8e8a18dd0e98e39ecee66d2357e`, and `INPUT_SHA256.txt`). Check both digests
  first; a mismatch stops (status INPUT_MISMATCH).
- `W` = `<USER_HOME>\local\shimmer-roles\B\d1096_setcheck_work` (new; refuse to start if it exists). Your scripts,
  id lists and intermediate files stay here, never in `_xfer`.
- The answer file: `<USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev\D1096_SETCHECK_DONE.json`.

## Your own inputs (in your folders, named by your own records)

- The BDRAW1 declarations (19 Nov 2026, D-798): `<USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev\BDRAW1\draws.json`
  and `<USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev\BDRAW1_DONE.json`, and the frozen id lists and look
  counters they name in your own folder. Record the SHA-256 of every file you read.
- Your sealed pool, its near-duplicate split and your keys, as BDRAW1 used them (same digests as in its record; a
  different digest stops, status INPUT_MISMATCH).
- The leakage inputs BDRAW1's check ran on, as its record names them. Expected the D-S100 inputs in
  `<USER_HOME>\local\shimmer-roles\_xfer\lead_to_B\gate_D-S100\`: `fingerprints.json.gz` (`ad64bab9...`),
  `exclude_ids.json` (`a0bfa6d8...`), `cosine_step.json` (`73f9b6a1...`, threshold .86 by rule); SciTab's exclusion
  adds the four in-context tables (`2cf68302...`). Use exactly what BDRAW1 used and report its digests; never swap in
  other inputs. The same `gate_leakage.py` BDRAW1 ran (report its SHA-256); if you cannot find it, stop (status
  INPUT_MISSING).
- The comparison id sets: the quick subset and the claim set (from `I`); the D-879 untouched sets you recorded on
  21 Nov (ContraDoc 6 groups `f6e10f81...`, SciTab 3 papers `ee922c24...`); the fresh set's 100 ids
  (`contradoc_fresh100_ids.json`, `ec2498fd...`, the copy you used for TRIAL40); the TRIAL40 forty
  (`<USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev\trial40_alpha\trial40_ids.json`, draw digest `77e2e036...`);
  the three BDRAW1 per-fix sets (each a validation and a pilot part: six id lists). Check each digest against your
  record; a mismatch stops (status INPUT_MISMATCH).

## Rules fixed now, before any count

- Id list digest: SHA-256 of the sorted ids joined by a newline, UTF-8, no trailing newline. Also compute the digest
  exactly as the 19 Nov freeze computed it (as its record states) and compare that one with the frozen value.
- Design (ii) choice: in each group, the document whose SHA-256 of the UTF-8 bytes of the string
  `D-1096 contradoc_val one per group` immediately followed by the document id (no separator) is lowest, as a
  lowercase hex string. Nothing about the design, the salt or the rule changes after any count is seen.
- Leakage rules (docs/loop/stages/LEAKAGE_PROTOCOL.md, unchanged, nothing relaxed): (1a) exact text, SHA-256 of the
  raw text; (1b) normalised text, SHA-256 after NFKC, case folding and collapsed whitespace; (2) at least one shared
  8-word run (`\w+` lower-cased, digits-only runs not counted); (3) cosine of bge-m3 unit vectors (NFKC, whitespace
  collapsed, case kept) at or above the threshold in the `cosine_step.json` record BDRAW1 used, never above .92;
  (4) group identity: same document id or same near-duplicate group key (ContraDoc), same paper id or table id
  (SciTab). A candidate text is the benchmark's text only (ContraDoc: the document `text`; SciTab: the claim, and the
  table's caption, header and cells as one text). For SciTab the paper is the leakage unit: a hit on one claim or
  table counts its whole paper.

## Steps

1. **contradoc_val** (expected 40 groups, 71 documents). From its BDRAW1 declaration and your keys, report:
   - group count, document count, and documents per class (counts only; the document-level class the adapter scores),
     and the distribution of group sizes (how many groups hold 1, 2, 3 ... documents);
   - the id list's SHA-256 (both forms), and whether it equals the digest frozen on 19 Nov (true or false);
   - the look list and counter: expected empty and 0. If not empty or not 0, stop here (status LOOK_FOUND) and report
     every entry (time, session, purpose, count read; no id);
   - a search of your own session records and hand-back folders for any build, bundle, score or diagnosis that used a
     contradoc_val id. Search `<USER_HOME>\local\shimmer-roles\B` (recursively, without `W`),
     `<USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev`, `<USER_HOME>\local\shimmer-roles\_xfer\B_to_S` and
     `<USER_HOME>\local\shimmer-roles\_handoff`, every text, JSON and session result file, and the members of
     `.tar`, `.tar.gz`, `.tgz` and `.zip` archives. Leave out, and list by path and SHA-256: the BDRAW1 declaration
     files, the sealed pool, split, manifest and key files. For each other file holding a set id, give its path, the
     hit count and its kind (build, bundle, score, diagnosis, or a check that only compared ids, such as TRIAL40's
     overlap check). Report: files searched, the use count (build, bundle, score or diagnosis; expected 0), the
     check-only count, and separately the number of contradoc_val ids already present in any file under `_xfer` or
     `_handoff` (the folders the lead reads), with those file names. Move or delete nothing.
2. **scitab_val2c** (expected 8 papers, 23 tables, 95 claims, 50 supports and 45 refutes, 0 not enough info, looks 0).
   The same four points as step 1: paper, table and claim counts, claims per class, both digests and the equality with
   the 19 Nov freeze, the look list (a look stops, status LOOK_FOUND), and the same search with its counts.
3. **Leakage** (ids and fingerprints only, by the rules above). For each set, count the candidates hit by each rule
   (1a, 1b, 2, 3, 4) and the groups or papers hit, per comparison:
   - development: the BDRAW1 leakage check rerun on the same fingerprints, exclusion file and cosine record (the
     result's counts by rule and by part);
   - the quick subset 0127b080, the claim set b0a942ad, the D-879 sets (ContraDoc 6 groups; SciTab 3 papers), the
     fresh set (100 ids), the TRIAL40 forty, and the three per-fix sets (six parts): text against text from your own
     pool, all five rule columns.
   The fresh set, TRIAL40 and the per-fix sets are ContraDoc only; write `n/a` for SciTab there. Expected 0 in every
   cell. A non-zero cell is reported (status LEAK_FOUND) and the steps go on; nothing is removed or redrawn. Report
   also the best-cosine histogram in tenths per comparison, and `short_texts` per set.
4. **The two contradoc_val designs** (rules fixed above):
   - (i) all 71 documents, clustered by group: document count, group count, documents per class, groups per class
     (a group counted under each class its documents hold), and the group size distribution;
   - (ii) one document per group by the salted rule: document count (expected 40), documents per class, and the
     SHA-256 of the chosen id list (first form). The chosen ids stay in `W`.
5. **Nothing else.** No build, no bundle, no score, no adapter run, no look line written to any look list (these
   counts are a set check, not a read of any system). Do not open any item text beyond what the leakage rules need.

## Hand-back

`<USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev\D1096_SETCHECK_DONE.json`: status (HANDED, INPUT_MISSING,
INPUT_MISMATCH, LOOK_FOUND, USE_FOUND or LEAK_FOUND; several allowed as a list), the time from the clock, the SHA-256
of every input read, steps 1 to 4 as above (counts and digests only), the excluded-file list of the searches (paths
and digests), and the `gate_leakage.py` digest used. No id of either set, no label of one item, no text.

STOP after D1096_SETCHECK_DONE.json. Reply with counts and digests only.
