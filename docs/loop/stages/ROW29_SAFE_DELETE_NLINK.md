# Beta row 29: safe_delete counts hard links as zero on Windows (parked patch, 28 Nov 2026)

## Cause
`tools/loop/safe_delete.py` line 69 reads `e.stat(follow_symlinks=False).st_nlink` from an `os.scandir` entry. On Windows, the stat cached on a `DirEntry` does not fill the link count, so it reads 0. `os.stat(path)` reads the real count.

Proof on this laptop (28 Nov 2026, Python 3.12, NTFS, a file with one extra hard link made by `os.link`):

```
a.txt DirEntry.stat: 0 | os.stat: 2
b.txt DirEntry.stat: 0 | os.stat: 2
```

## Effect
The count is only printed, in the "%d hard-linked files" part of the dry-run line at line 138. No delete decision reads it, so no wrong delete follows from it. What the bug does: a dry run reports 0 hard-linked files where some exist, and the person or agent checking a delete loses that warning.

## Patch (not applied: no worktree fits under the laptop disk rule tonight; apply at the next freeze on a branch)

```diff
-                    entries.append((p, False, e.stat(follow_symlinks=False).st_nlink))
+                    entries.append((p, False, os.stat(e.path, follow_symlinks=False).st_nlink))
```

## Proof to add to tools/loop/safe_delete_checks.py
`proof_hardlink_counted`: in a temp folder, make a file and one `os.link` to it. Run `scan()` on the folder and assert that both file entries carry nlink 2. Add its blind variant to the self-check table as well: patch `os.stat` to return `st_nlink` 0 and the proof must fail. The gate's safe_delete check then covers it.

## Record
Decision line in docs/loop/DECISIONS.md (28 Nov). Issue: to open (#143 proposed in BETA_TABLE row 29).
