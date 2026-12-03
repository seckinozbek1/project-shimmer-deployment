# Request to role B: D1098_SEMTAB_DRAW, draw about 30 unread SEM-TAB-FACTS tables for SciTab reading B and leak-check them (D-1096, D-1097, D-1098, D-848, D-828; written 29 Nov 2026)

Written by a helper of the lead. Basis: BETA_PREREG section 10, SciTab reading B ("unread SEM-TAB-FACTS tables (about 30) for the third class, three-class macro-F1, cluster = table, a class below 5 rows gives its count only"; reading B does not start without this draw). Your role rules are ROLE_B_GATE.md. Unpaid: no model call, no rented machine, no network, no launch, no build, bundle, score or adapter run, and no look line. Python through Bash, every command with absolute paths, no `cd`. You hand back counts and digests only: no table id, claim id, label of one item, claim text or table text reaches `_xfer` or `_handoff`. Ids, texts and intermediate files stay in your own work folder.

## Never end silently

If you must end before the hand-back for any reason (a missing input, a digest mismatch, a look on record, a refused command, an error, a STOP rule below), first write `<USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev\D1098_SEMTAB_DRAW_STOP.txt` with the Write tool (do not overwrite): the step, the command, the error text or the counts (no key, id, label or text). Then end.

## Folders

- `W` = `<USER_HOME>\local\shimmer-roles\B\d1098_semtab_draw_work` (new; refuse to start if it exists). Scripts, id lists and intermediate files stay here.
- The answer file: `<USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev\D1098_SEMTAB_DRAW_DONE.json`.

## Inputs (your own records; the lead could not read them)

Record the SHA-256 of every file you read. Questions for you to answer from your own records, never guessed:

- Q1. The SEM-TAB-FACTS source pool as your D-828 split (TTM_A, 20 Nov 2026) left it: the reserve of 66 unread tables (the 38-table validation part was read in the table-tool measurement and is excluded). Where are the reserve's table ids, and what is their SHA-256? Does the reserve still hold exactly 66 tables, and is it the "66 unread tables" of the 29 Nov SORU and D-848? If the count differs, STOP with the counts.
- Q2. Your look lists and counters for the reserve: expected empty and 0. Name any entry (time, session, purpose, count read; no id). Any look stops (status LOOK_FOUND).
- Q3. Is the unit of the split an article (your D-828 split took whole articles)? How many articles does the reserve hold, and does any article of the reserve also have a table in the 38 validation tables? If yes, those tables are refused as used.
- Q4. Which claim labels does your key hold per table (supports, refutes, not enough info), and do the reserve's tables carry all three classes? Counts only.
- Q5. The leakage inputs and `gate_leakage.py` of the 29 Nov 16:51 set check (D1096_SETCHECK): its SHA-256 (preregistration 0c1884fb, `gate_leakage.py` 91d0f32d are the digests the lead has on record), the fingerprints, the exclusion file and the cosine record (`cosine_step.json`, threshold .86 by rule, never above .92). Use exactly those; never swap in other inputs. A different digest or a missing file stops (INPUT_MISMATCH or INPUT_MISSING).
- Q6. The comparison sets and their digests as your 16:51 check used them: the development fingerprints, the closed SciTab final 363, the SciTab v3 share, scitab_val2c (papers b5e327d1, claims b3f7ce7a), the seen quick subset 0127b080, the D-879 SciTab 3 papers, and any other SciTab comparison set that check used (name the set, never its ids). Are the four in-context tables of the SciTab exclusion (`2cf68302...`) among them?
- Q7. Does your table text for leakage purposes follow the 16:51 rule (the claim, and the table's caption, header and cells as one text)? For SEM-TAB-FACTS, say what you used.

## Rules fixed now, before any draw or count

1. **Refused tables.** From the reserve, refuse every table already used, looked at, or present in any sealed bundle, build, score, final set, validation set or pilot (including the 38 validation tables and any table of an article that holds one of them). Count the refusals by reason. Search your own records and hand-back folders (`<USER_HOME>\local\shimmer-roles\B`, without `W`; `_xfer\B_to_lead_dev`; `_xfer\B_to_S`; `_handoff`; archive members of `.tar`, `.tar.gz`, `.tgz`, `.zip`) for each reserve table id, as in D1096_SETCHECK step 1. Move or delete nothing. A table found read or used is refused and counted; it is never replaced silently.
2. **Draw rule, seeded and written before any count.** Take the reserve's table ids, minus the refused ones. For each table compute the lowercase hex SHA-256 of the UTF-8 bytes of the string `D-1098 semtab reading B draw` immediately followed by the table id (no separator). Sort ascending by that hex string (ties by id, ascending). Take the first 30 tables in that order. Whole tables only: all of a table's claims come with it, none is dropped or sampled. The order is fixed now; nothing about the string, the order or the number changes after any count is seen.
3. **Class floor.** Over the drawn set, at least 5 claims of each of the three classes (supports, refutes, not enough info). If a class holds fewer than 5, take the next tables in the same order, one at a time, until each class holds at least 5, at most 40 tables in all. If 40 tables do not give 5 of each class, STOP (status CLASS_FLOOR_FAILED) and report the counts per class and the table count; draw nothing else.
4. **Leakage rules** (docs/loop/stages/LEAKAGE_PROTOCOL.md, unchanged, nothing relaxed): (1a) exact text, SHA-256 of the raw text; (1b) normalised text, SHA-256 after NFKC, case folding and collapsed whitespace; (2) at least one shared 8-word run (`\w+` lower-cased, digits-only runs not counted); (3) cosine of bge-m3 unit vectors (NFKC, whitespace collapsed, case kept) at or above .86 from the recorded cosine step, never above .92; (4) group identity: the same table id or the same paper or article id. A hit on one claim or table counts its whole table, and its whole paper for rule 4. Run them with the same `gate_leakage.py` digest and the same fingerprints as the 29 Nov 16:51 set check, against (a) the development fingerprints (the same exclusion file and cosine record), and (b) the SciTab comparison sets named in Q6, including the closed final 363, the v3 share, scitab_val2c and the quick subset. Nothing is opened in a closed set beyond what your 16:51 check's records and the fingerprints already hold; no new embedding of a closed set's texts unless the fingerprints cannot tell, and then say so and STOP.
5. **Hits and replacement.** A table with a hit in any rule against any comparison is dropped and replaced by the next table in the order of rule 2 (counted, with the rule and comparison per dropped table as an index 1 to n in sorted-hex order, not an id). A replacement table is leak-checked the same way and refused if it hits or if it is refused under rule 1. The class floor of rule 3 is then checked again on the kept set. The cap of 40 tables counts drawn tables including dropped ones. If the cap is reached before 30 clean tables, report the clean count and the class counts and STOP (status CAP_REACHED); do not go on.
6. **Nothing else.** No look line is written to any look list (this is a set draw, not a read of any system). Do not open any claim or table text beyond what the leakage rules need.

## Report in the hand-back (counts and digests only)

- Q1 to Q7 answers as counts, digests and fixed names.
- Reserve size, refused tables by reason, tables drawn before leakage, tables dropped by leakage, replacements used, final table count, article count.
- Claims per class over the final set (supports, refutes, not enough info) and tables per class (a table counted under each class its claims hold).
- Ids digest of the final tables in both forms as section 10 defines them: first form, SHA-256 of the sorted ids joined by LF with no trailing LF; second form (BDRAW1 form), one per line with a trailing LF. The same two forms for the claim ids. The count of tables whose claims are all one class.
- Hits per rule (1a, 1b, 2, 3, 4) per comparison set, before replacement and after (after: expected 0 in every cell), with the best-cosine histogram in tenths per comparison and `short_texts`.
- The SHA-256 of every input read, the `gate_leakage.py` digest, the cosine step digest and the fingerprint digests used.
- Status (HANDED, INPUT_MISSING, INPUT_MISMATCH, LOOK_FOUND, CLASS_FLOOR_FAILED, CAP_REACHED; several allowed as a list), the time from the clock.

Write `<USER_HOME>\local\shimmer-roles\_xfer\B_to_lead_dev\D1098_SEMTAB_DRAW_DONE.json` with the Write tool (do not overwrite an existing one). No id of a table, claim or paper, no label of one item, no text.

STOP after D1098_SEMTAB_DRAW_DONE.json. Report in your answer only: status, tables, claims per class, tables dropped by leakage, hits per rule.
