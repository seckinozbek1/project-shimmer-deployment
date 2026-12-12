# README fix, three passages (draft for Seckin; nothing pushed before his yes)

Asked for in G-20261210-0011 (Seckin 00:11, "Olur"), ahead of the full rewrite of the public texts. Found by two independent Opus high first reads (D-1403). Only these three places in README.md change; every other line stays as it is.

## 1. The cloud gap (README.md line 70)

Wrong because "12 to 17 points" takes the best score of each measure from different Shimmer versions, which the project's own rule forbids (D-1243). Each version must be compared with the cloud model on its own.

Now:

> On the automatic scores Shimmer is 12 to 17 points behind the cloud model; the project's line is at most 10 points behind.

New:

> Compared version by version on the 26 dev36 items, the latest reruns C2 and C3 are 10 to 23 points behind the cloud model; the project's line is at most 10 points behind.

Source: the table rows above it (cloud (a) 0.783, (b) 0.792, (d) 0.833; C2 0.558, 0.583, 0.683; C3 0.558, 0.558, 0.733).

## 2. The CLadder row with the background sentence (README.md line 49)

Wrong because the "with background" figure (26 of 144) sits in one row with the registered "graph withheld" figure (35 of 144), which D-1339 and check 848 forbid. The registered figure is not shown next to it.

Now (last column):

> bare model 26 of 144 right (0.181) against 35 of 144 (0.243) on the old input; it answered fewer items (no answer 89 to 106, exact paired p 0.016) and was not more accurate (p 0.20); cloud not measured

New (last column):

> bare model 26 of 144 right (0.181), no answer on 106; cloud not measured

## 3. The pointer to docs/RESULTS.md (README.md lines 71 to 73)

Found while checking fix 2: docs/RESULTS.md has no CLadder row, so the pointer leads nowhere.

Now:

> The registered CLadder figures carry the note "graph withheld: 84 of 144 items not decidable from the input" and are kept on their own row in [docs/RESULTS.md](docs/RESULTS.md).

New:

> The registered CLadder figures carry the note "graph withheld: 84 of 144 items not decidable from the input" and are not set beside the background-sentence row.

## How it would go out

On his yes: the two edits on the lead branch, the usual export through the clean push clone (export_public_tree.py, plain fast-forward push of one snapshot commit, key and private-term scans first, PUSH_RECORD entry), no new tag. Word count: the three changed passages go from 89 to 73 words.
