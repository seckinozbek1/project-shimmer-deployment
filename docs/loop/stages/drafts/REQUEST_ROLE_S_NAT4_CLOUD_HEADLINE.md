# REQUEST_ROLE_S_NAT4_CLOUD_HEADLINE (lead, 2 Dec 2026; negotiation attempt 4, prereg docs/loop/stages/NEG_DEV_ATTEMPT4_PREREG.md B4, B6 item 4, B9, B10; D-1210, D-1212)

DRAFT, not placed. Placed by place_nat4_cloud.py --part headline, only after the smoke go is written in DECISIONS.md;
the placing stamps written and answer_by from the clock.

written: 2026-12-02 18:40 +0300
answer_by: 2026-12-02 19:40 +0300

You are role S. Step NAT4_CLOUD_HEADLINE, paid through the cloud runner only: 40 calls to the cloud model, cap 3.10
USD, under the role C intent named in RUN_headline.json. Read ROLE_S.md first and keep its rules. Do not open, print
or copy any card, build, item, prompt or reply text, and never print the key or its file. Your answers hold counts,
figures, digests, paths and fixed names only.

How to run commands: run each command exactly as written, one per tool call, one at a time. Never join commands with
&&, ; or |, never use cd, never put a variable before a command, never wrap a command in cmd /c or another shell. Use
git -C with the absolute path for git. Every path is absolute. Keep the double quotes around certutil paths. Every
command is run once; a non-zero exit is recorded with its last line, not retried. For the two nat4_cloud_run.py
commands use a Bash timeout of 2,700,000 ms.

Purpose: the cloud reference's headline part on the 40 v2val_1 items, from the working copy your NAT4_CLOUD_SMOKE step
made at 849e4cc23bd8a9809ba6ce47af63b0fef644de27: the unpaid precheck, then the paid part.

The lead delivered in `<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_CLOUD`: RUN_headline.json and
FOR_SECKIN_copy_headline.md (nat4_cloud_run.py is the one already there).

1. Check the cloud working copy: the first must print exactly 849e4cc23bd8a9809ba6ce47af63b0fef644de27, the second
nothing at all. Otherwise STOP.

```
git -C <USER_HOME>\local\shimmer-roles\S\trees\NAT4_CLOUD\wt rev-parse HEAD
```

```
git -C <USER_HOME>\local\shimmer-roles\S\trees\NAT4_CLOUD\wt status --porcelain --untracked-files=all
```

2. Check the delivered files; the first printed hash must equal
0bcc0b4cfcb78e465d144942073e3aca5effff3aefb2c711539e6c3432933989 (case ignored), otherwise STOP; record the other two.

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_CLOUD\nat4_cloud_run.py" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_CLOUD\RUN_headline.json" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_CLOUD\FOR_SECKIN_copy_headline.md" SHA256
```

3. The unpaid precheck. It must exit 0 and print a line ending "precheck passed: no call made". Otherwise record the
last line and go to step 5 (do not run step 4).

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_CLOUD\nat4_cloud_run.py --part precheck-headline --run <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_CLOUD\RUN_headline.json
```

4. The paid headline part (40 calls). Record its exit code and its last printed line.

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_CLOUD\nat4_cloud_run.py --part headline --run <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_CLOUD\RUN_headline.json
```

5. Check the cloud working copy again: the two commands of step 1 (the same expected output).

6. Write `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\NEGATT4\S_NAT4_CLOUD_HEADLINE.json` with the Write tool
(do not overwrite): `result` ("done" or "stop"), `stopped_at_step`, `copy_head_equals`, `copy_clean`,
`runner_digest_equal`, `run_json_sha256`, `for_seckin_copy_sha256`, `precheck_exit_code`, `precheck_last_line`,
`headline_exit_code`, `headline_last_line`, the after-check of step 5, and `outputs` (the file names present in
`<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\NEGATT4\CLOUD_HEADLINE`). Nothing else: no key, item id, prompt or
reply text.

STOP. Report only: result, the step you stopped at if any, and the two exit codes.

## Notes for the lead

- Only after the smoke go line in DECISIONS.md (B6 item 4), with chunk wave 1. Before placing: the FOR_SECKIN heading
  "NEGATT4 CLOUD headline" with its rule-4 line; `open-role-c --cap-usd 3.10 --seckin-approved "NEGATT4 CLOUD
  headline"`; the API check (P12); RUN_headline.json and its copy by make_nat4_run.py; the deprecation reading of the
  run's own day. Then place_nat4_cloud.py --part headline and start_s_nat4_cloud_headline.cmd.
- After the hand-back: append CLOUD_HEADLINE\spend.jsonl before any other paid run or launch.
