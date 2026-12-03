# REQUEST_ROLE_S_V2VAL1_KEPT_IDS_CHECK (lead, 2 Dec 2026; closing check after the kept-40 rule ceiling round 2)

written: 2026-12-02 13:55 +0300
answer_by: 2026-12-02 14:40 +0300

Why: in round 2 of the kept-40 rule ceiling, five of your six KEPT_IDS files did not match the file digests your earlier answers recorded (A1 matched). The lead traced it to the form of the record, not to your files: kept_ids.py recorded the digest of its JSON text with LF line endings, then wrote the file with Windows line endings (CRLF). This step checks that, and nothing else.

You are role S. Step V2VAL1_KEPT_IDS_CHECK, unpaid: no API call, no model, no network, no key read by you. Read ROLE_S.md first and keep its rules. Do not open, print or copy any KEPT_IDS file's content, any card, key or text. The check tool reads the six files itself and prints true or false, counts and digests only, never an id.

How to run commands: run each command exactly as written, one per tool call, one at a time. Never join commands with &&, ; or |, never use cd, never put a variable before a command (no "VAR=x py"), never wrap a command in cmd /c or another shell, and do not append anything to a command. Every path is absolute and in double quotes, as written. Every command is run once; a non-zero exit is recorded with its last line, not retried.

1. Check the two files of the check. The printed hashes must equal, case ignored: keptcheck.py 274dee84b2e82f4be4462b0d767d1f6753f9b046babf66d87e7bbcba036a59c0, expected_v2val1.json 2469579891c91ba13fba844d145ffed0e07c3144c6248b9c8d2f041a147b1382. Otherwise STOP.

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\KEPT_IDS_CHECK\keptcheck.py" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\KEPT_IDS_CHECK\expected_v2val1.json" SHA256
```

2. Run the check once. Exit 0 means every comparison is true, 1 that at least one is false, 2 that a file could not be read. Any exit is recorded, not retried.

```
py -3.12 -X utf8 "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\KEPT_IDS_CHECK\keptcheck.py" --kept-dir "<USER_HOME>\local\shimmer-roles\S\sealed_v2val_1" --expected "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\KEPT_IDS_CHECK\expected_v2val1.json"
```

## Hand-back

3. Write `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\DEVBAR\S_V2VAL1_KEPT_IDS_CHECK.json` with the Write tool (do not overwrite an existing one): `result` ("done" or "stop"), `stopped_at_step`, `tool_hashes_equal`, `exit_code`, `lines` (every line step 2 printed, as printed). No id, key or text.

4. Write `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\DEVBAR\S_V2VAL1_KEPT_IDS_CHECK.md` with the Write tool (do not overwrite): result, the exit code and the step 2 lines, nothing more.

STOP. Report only: result, the step you stopped at if any, and the exit codes.

## Notes for the lead

- keptcheck.py 274dee84 and expected_v2val1.json 24695798 are pinned in external/s05/NEG_ATT4_LIGHT/rule_ceiling_kept40/keptcheck/ with prove_keptcheck.py: 5 of 5 PASS (an A1-style raw file, a bare list with a BOM, a file written exactly as kept_ids.py writes it on Windows; a changed id gives false and exit 1; a missing file exit 2; the CRLF form neutralised reads false, restored true).
- Expected values, all from role S's own answers in _xfer\S_to_lead\GEN_API11_VAL_A and _B: file and id-list digests per step (FINISH_A1, FINISH_A2, FINISH_B2, KEPT_IDS_A3, KEPT_IDS_B1, KEPT_IDS_B3) and the joined digest da40d1cf of the 40 in step order (KEPT_IDS_HANDBACK, D-1118 records).
- Reading: all_equal true settles that the KEPT_IDS files are the recorded ones byte for byte (A1 by raw form, the five kept_ids.py files by the CRLF-to-LF form) and their ids are the recorded lists. Any false on an ids_digest_equal line is a v2val_1 data integrity question to report, not to work around.
