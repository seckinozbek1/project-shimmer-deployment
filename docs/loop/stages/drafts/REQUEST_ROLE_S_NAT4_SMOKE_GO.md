# REQUEST_ROLE_S_NAT4_SMOKE_GO (lead, 2 Dec 2026; negotiation attempt 4, prereg docs/loop/stages/NEG_DEV_ATTEMPT4_PREREG.md B6 item 1, B9; D-1210, D-1212; spec docs/loop/stages/drafts/NAT4_SMOKE_GO_SPEC.md)

DRAFT, not placed. Placed by place_nat4_smoke_go.py, which stamps written and answer_by from the clock; only after
your NAT4_CLOUD_SMOKE step has handed back DONE.

written: 2026-12-02 18:40 +0300
answer_by: 2026-12-02 19:40 +0300

You are role S. Step NAT4_SMOKE_GO, unpaid: no API call, no key read by you, no model call, no network. Read ROLE_S.md
first and keep its rules. Do not open, print or copy any card, build, item, prompt, label or reply text. Your answers
hold counts, figures, digests, paths and fixed names only.

How to run commands: run each command exactly as written, one per tool call, one at a time. Never join commands with
&&, ; or |, never use cd, never put a variable before a command, never wrap a command in cmd /c or another shell. Use
git -C with the absolute path for git. Every path is absolute. Make a folder only with
`py -3.12 -c "import os; os.makedirs(r'PATH', exist_ok=False)"`, never with cmd /c mkdir. Keep the double quotes around
certutil paths. Every command is run once; a non-zero exit is recorded with its last line, not retried.

Purpose: the smoke's mechanical go per arm (B1, QS, QSR, cloud) by nat4_smoke_go.py from the smoke's own records:
nat4_smoke_spec.py unpacks the smoke run's results (held to their SHA-256), reads the answers through the bound
checkout's neg_advisor.py, takes the 4 smoke ids from your own smoke set folder (held to the hand-back digest) and
writes the spec; nat4_smoke_go.py then decides go or no-go per arm.

The lead delivered in `<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_SMOKE_GO`: smoke_results.tar.gz (the
smoke run light-20261202T181214-87541262's results archive), nat4_smoke_spec.py and nat4_smoke_go.py.

1. Check your bound working copy (from NEGATT4_BUILD). The first must print exactly
`87541262f11a53cb367f3015f8b208c9a64a3968`, the second nothing at all. Otherwise STOP.

```
git -C <USER_HOME>\local\shimmer-roles\S\trees\NEGATT4\wt rev-parse HEAD
```

```
git -C <USER_HOME>\local\shimmer-roles\S\trees\NEGATT4\wt status --porcelain --untracked-files=all
```

2. Check the delivered files, one command each; each printed hash must equal the value after the arrow (case
ignored). Otherwise STOP.

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_SMOKE_GO\smoke_results.tar.gz" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_SMOKE_GO\nat4_smoke_spec.py" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_SMOKE_GO\nat4_smoke_go.py" SHA256
```

Expected, in that order: ee3fa5114cc3f2defe35e8fc0fcace0f72658732ba3b745d1b296c8bf27cdff4 (smoke_results.tar.gz,
87,201 bytes); e1fc48f1666d0793fb5b2fc5b61c83bfd31cb618e44a8655fb4ab051447b3af2 (nat4_smoke_spec.py);
d49d6bad49355707b78dcc476476154b7c6ac17b763ce8a2f4db48b1da72cab7 (nat4_smoke_go.py, prereg B12 item 7).

3. Check that your cloud smoke ended: this must print a hash (the file exists). Otherwise STOP.

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\NEGATT4\CLOUD_SMOKE\NAT4_CLOUD_SMOKE_DONE.json" SHA256
```

4. Make the go output folder (once):

```
py -3.12 -c "import os; os.makedirs(r'<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\NEGATT4\SMOKE_GO', exist_ok=False)"
```

5. Build the spec. It must exit 0 and print a line starting "NAT4 smoke spec written". Otherwise record the last line
and go to step 8.

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_SMOKE_GO\nat4_smoke_spec.py --repo <USER_HOME>\local\shimmer-roles\S\trees\NEGATT4\wt --results-tar <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_SMOKE_GO\smoke_results.tar.gz --expect-results-sha256 ee3fa5114cc3f2defe35e8fc0fcace0f72658732ba3b745d1b296c8bf27cdff4 --smoke-set <USER_HOME>\local\shimmer-roles\S\NEG_ATT4\build\sets\smoke --nat4 <USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\NEGATT4 --cloud-handback <USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\NEGATT4\CLOUD_SMOKE\NAT4_CLOUD_SMOKE_HANDBACK.json --cloud-work-root <USER_HOME>\local\shimmer-roles\S\NEG_ATT4\cloud --work <USER_HOME>\local\shimmer-roles\S\NEG_ATT4\smoke_go\work --spec <USER_HOME>\local\shimmer-roles\S\NEG_ATT4\smoke_go\spec.json
```

6. The go. Exit 0 means every arm go, 2 an arm no-go, 4 a malformed spec; record the exit code and every printed line
(they hold arm names, go or NO-GO, coverage and row counts and the no-go reasons only).

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_SMOKE_GO\nat4_smoke_go.py --spec <USER_HOME>\local\shimmer-roles\S\NEG_ATT4\smoke_go\spec.json --out <USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\NEGATT4\SMOKE_GO\smoke_go.json
```

7. Hash the two outputs:

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\NEGATT4\SMOKE_GO\smoke_go.json" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\S\NEG_ATT4\smoke_go\spec.json" SHA256
```

8. Check the bound working copy again: the two commands of step 1 (the same expected output).

9. Write `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\NEGATT4\S_NAT4_SMOKE_GO.json` with the Write tool (do not
overwrite): `result` ("done" or "stop"), `stopped_at_step`, `copy_head_equals`, `copy_clean`, `digests_equal` (the
three step 2 hashes in order), `cloud_smoke_done`, `spec_exit_code`, `spec_last_line`, `go_exit_code`, `go_lines` (the
lines step 6 printed), `smoke_go_sha256`, `spec_sha256`, and the after-check of step 8. Nothing else: no item id,
prompt, label or reply text.

STOP. Report only: result, the step you stopped at if any, and the go exit code.

## Notes for the lead

- Delivery: place_nat4_smoke_go.py (scratchpad) copies smoke_results.tar.gz (from the run folder
  output/light_runs/NEGATT4/light-20261202T181214-87541262, ee3fa511), nat4_smoke_spec.py and nat4_smoke_go.py with
  exclusive create and SHA-256 before and after, and this request cut here and stamped. Start file
  start_s_nat4_smoke_go.cmd.
- What the go decides (B6): per arm, mechanical go or no-go only: (a) provenance exact, (b) no_reply 0 over the 4
  smoke items, (c) the known reading sample passes, (d) the oddity alarm silent, (e) the retrieval block in every QSR
  prompt and in no other arm's. Coverage per arm is printed, never a gate. Any arm no-go: no chunk machine and no
  headline cloud run; the smoke's replies are still scored (B6 items 2 to 4). The lead writes the go per arm, the
  smoke_go.json SHA-256 (nat4_rows.py `--expect-smoke-go-sha256`), the planned chunk launch C and the read time
  R = C + 3 + 211 minutes in DECISIONS.md before the first chunk launch.
