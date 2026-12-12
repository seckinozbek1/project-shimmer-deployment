# OneDrive archive, third independent review: the faster key scan (10 December 2026)

**Verdict: GO after fixes.** Two are required (F1, F2). Both are a few lines. F3 to F5 are advised.

Under review: the uncommitted change to `tools/loop/onedrive_archive.py` and `tools/loop/onedrive_archive_checks.py`, against HEAD.

## What I ran

| Test | Result |
|---|---|
| `tools/loop/onedrive_archive_checks.py`, once | PASS, 30 proofs, 5 min 45 s |
| Differential, old tool against new, 7,239 files (seed 2) | **10 files left out by the old scan passed as clean in the new one** (all F1; 8 distinct contents). No other difference of reason or SHA-256 |
| The same files, against a scratch copy with the F1 fix | 0 differences |
| Other seeds (seed 1 as built, 619 files; seed 3 with the F1 fix, 825 files) | 0 differences |
| Wrapped base64 JSON token, 30 offsets by 97 line widths | old caught 2,180; **new missed 145**; with the F1 fix 0 |
| Scans file missing, garbage, wrong id, wrong archive | safe: the full scan comes back |
| File rewritten by a thread during 40 forced archives | 0 keyed bytes in a verified archive (27 refused as changed, 13 verified) |
| Read-ahead order, completeness, missing file | correct |

The differential drew strings from the parsed form of each of the 15 patterns (case, fold letters, dropped or inserted
characters, undecodable bytes), in UTF-8, UTF-16 at even and odd offsets, and base64 (shifted, wrapped, doubled). Contents sat
in 0 to 4 nested archives and at 1 and 2 MiB edges and the overlap start, with and without a drive-only declaration, with the loaded key values
emptied and restored mid-run. Each file was scanned cold, again warm, and from read-ahead bytes; 30% of contents were reused in other containers.
No real key value was read; no rclone or network call was made.

Not tested: the speed gain, and real files of the backup.

## Required fixes

**F1. A key the committed scan catches gets through (lines 669 and 679, `ScanPlan.base64_hit`).**
The old scan searched the four base64 decodings joined by a newline, as one text. The new one searches each alone. The pattern
`"(refresh|access)_token": "[^"]{20,}"` can cross that join: the decoding that holds the token ends without its closing quote
because the base64 line broke there, and a later decoding supplies one. The catch was partly luck, but the content is a real
encoded token, and the loaded-value search does not see it either when it is broken across lines.
It happens at line widths that are not a multiple of 4 (45, 70, 75, 77 and others). The usual 64 and 76 are not affected.

Fix, in both lines: replace `any(self.hit(raw) for raw in base64_bytes(runs))` by

    self.hit(b'\n'.join(base64_bytes(runs)))

The builder's differential proof could not see this: its "reference" (`reference_base64`, checks line 1179) also searches each
decoding alone, so it is not the committed scan. Change it to `reference_hit('\n'.join(reference_base64(text)), ...)` and add a
JSON token in base64 wrapped at width 87, at several offsets.

**F2. A part can be skipped wrongly after a key source failed to load (line 348).**
`KEY_SOURCE_STATE` holds each source's size and time, not whether its values were loaded. If `config.py` cannot be read in one run
(locked file) but can be stat'ed, the part is scanned without those values and recorded. The next run loads them, finds the
same state, and skips. Reproduced: run 1 uploaded a file holding the fixture value; run 2 scanned 0 files and skipped; a
forced run left that file out. The committed tool's run 2 scans everything, leaves the file out and alerts.
There is also a small race: the state is read after the values, so a key file changed in between is recorded as already used.

Fix: in `load_known_values`, take `key_source_state` before reading the sources and again after, and set

    KEY_SOURCE_STATE[:] = [before, after, sources, len(values)]

(`sources` is label to loaded true or false; the count is already logged; no value enters.)

F2 cannot bite the first run with the new tool, since no scans file exists yet; it would bite later runs.

## Advised

- **F3. A verified part can be reported as failed.** `note_scan` (lines 1772, 1834) raises when `os.replace` is refused (a file held
  open). The log line already says verified, but the run writes an error and the left-out alert is lost. Wrap it in `try/except OSError`.
- **F4. An edited scans file can block a part.** If the part's record is a string or list, `scan_held` (line 1421) raises
  `AttributeError` every run. It fails loud and uploads nothing. Treat a non-dict record as absent.
- **F5. The scan id covers this file's code only.** A change to `backup_coverage.excluded_name` (used for names inside archives) does not bring the
  full scan back. Add that module's source hash to `scan_id`.

## The prefilter, pattern by pattern

A window is passed only when a required word is absent from `squeeze(window)`. Squeeze lower-cases, writes the four letters the
`re` module folds (dotted I, dotless i, long s, Kelvin sign) as ASCII, and drops other non-ASCII. UTF-8 "ignore" never drops an ASCII byte, so
every ASCII or fold-letter word contiguous in the text is contiguous in the squeezed form. `WordFinder` looks at every
4-byte group at even offsets; a word of 5 or more characters has one at either parity, a hash collision only adds candidates, and shorter words are always
searched. So it cannot miss if the word below is in every match:

| Pattern | Word needed | Why in every match |
|---|---|---|
| Anthropic, OpenAI project, OpenAI style, AKIA, AIza | the full literal start | leading literal, case-sensitive |
| refresh or access token JSON | `_token"` | literal after the choice |
| private key block | `PRIVATE KEY-----` | literal after the class run |
| `ya29.`, `1//`, `hf_` | itself | leading literal |
| GitHub | one of five `gh?_` | the class is spelled out in full |
| the three case-blind forms | one of the group's words | the pattern opens with that mandatory group |
| Lambda | `secret_` | leading literal |

A case-blind or unparsed pattern yields no word and is then always searched, and base64 runs are then never skipped.

- **Loaded values:** an ASCII form is looked for by its lower-case spelling, then confirmed exactly; a non-ASCII form is searched directly.
- **UTF-16 quick test:** it checks only a necessary condition (eight allowed high bytes two apart), so it cannot miss what the old test found.
- **Base64 memory ("wordless" runs):** decoded runs are joined by NUL, which no word holds, and once any run holds a word all runs
  are searched, so a match crossing runs is still found. The store is emptied with the plan. Apart from F1, sound.

## The cache and the skip

- **Key:** SHA-256 plus depth and declaration; plain content is also asked again for a trailing zip at depth 0. Name rules run before
  it. Patterns or key values changing empties it. Only completed scans are stored as clean; a stored "key" reason can only leave a file out.
- **Changed files:** a reused verdict returns the hash of bytes just read, and the size and upload passes must match it.
- **Skip:** the files and the manifest must agree in path, size and time, as before. A key written into a file with size and time kept is now
  skipped (the old tool scanned it and left it out), but nothing is uploaded; any later full scan catches it.
- **"Verified":** that code is unchanged; I found no way to a wrong verified.

## Fixtures

Throwaway only, in `<USER_HOME>\AppData\Local\Temp\claude\s\625522313144\scratchpad\review_scan\` (`diff.py`, `state.py`, `why2.py`). The running
backup, its lock and its logs were not touched.
