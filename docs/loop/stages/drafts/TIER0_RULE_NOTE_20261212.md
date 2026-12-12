# Tier 0 training data rule: note of 12 December 2026 11:38 +03:00 (D-1488, D-1489)

This note belongs beside docs/loop/stages/TIER0_PREREG_20261212.md and is not part of it. It is kept in its own file so
that the pre-registration stays byte-identical and its binding commit does not move (its lines 5 to 7: the commit that
last changes that file binds it).

The registered text is unchanged and still binds this trial. Section 3's line "no word of a row is Claude's" describes
this trial's data (131 public pairs, none of the operator's), which stays as registered. From D-1488 on, the rule for the
writer's training data in later runs is: human text plus Claude suggestions the operator approved item by item, each
such row tagged "claude-suggested, seckin-approved" with its batch and time so it can be counted and filtered; where an
approved item restores a planted fault, the original public source sentence is the target; unreviewed Claude text never;
classifier agent labels stay allowed; test-side (held-out) documents never enter training (their approved items go into
the answer key, labelled). The code that enforces the old rule (train_ask.check_file, output_quality_train.py) is
changed on its own branch.

## Binding commit (2026-12-12 12:40 +03:00)

Commit 0cd4588c added the note to docs/loop/stages/TIER0_PREREG_20261212.md and e7102a06 took it out again; the two cancel out, the file's content equals 5a710240 exactly (git diff 5a710240 e7102a06 on that file is empty), and the binding commit of the pre-registration stays 5a710240, not e7102a06, whatever git log --follow names last.
