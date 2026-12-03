# REQUEST_ROLE_S_NAT4_CLOUD_SMOKE (lead, 2 Dec 2026; negotiation attempt 4, prereg docs/loop/stages/NEG_DEV_ATTEMPT4_PREREG.md B4, B6, B9, B10; D-1210, D-1212)

DRAFT, not placed. Placed by place_nat4_cloud.py --part smoke, which stamps written and answer_by from the clock.

written: 2026-12-02 18:40 +0300
answer_by: 2026-12-02 19:40 +0300

You are role S. Step NAT4_CLOUD_SMOKE, paid through the cloud runner only: 4 calls to the cloud model, cap 0.40 USD,
under the role C intent named in RUN_smoke.json. Read ROLE_S.md first and keep its rules. Do not open, print or copy
any card, build, item, prompt or reply text, and never print the key or its file. Your answers hold counts, figures,
digests, paths and fixed names only.

How to run commands: run each command exactly as written, one per tool call, one at a time. Never join commands with
&&, ; or |, never use cd, never put a variable before a command, never wrap a command in cmd /c or another shell. Use
git -C with the absolute path for git. Every path is absolute. Keep the double quotes around certutil paths. Every
command is run once; a non-zero exit is recorded with its last line, not retried. For the two nat4_cloud_run.py
commands use a Bash timeout of 2,700,000 ms.

Purpose: make a working copy of the lead branch at the merge 849e4cc23bd8a9809ba6ce47af63b0fef644de27 (the cloud tool
with the rule-4 approval and the stop-reasons writer, D-1212), then run the cloud reference's smoke part on the 4
smoke items through nat4_cloud_run.py: first its unpaid precheck, then the paid part.

The lead delivered in `<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_CLOUD`: nat4_cloud_run.py,
nat4_cloud_code.bundle, RUN_smoke.json and FOR_SECKIN_copy_smoke.md.

1. Check your labelling working copy (used only to reach your repository, not changed). The first must print exactly
`2a23674dce440d46070866756600db45915a0005`, the second nothing at all. Otherwise STOP.

```
git -C <USER_HOME>\local\shimmer-roles\S\trees\GEN_LABEL2_PILOT\wt rev-parse HEAD
```

```
git -C <USER_HOME>\local\shimmer-roles\S\trees\GEN_LABEL2_PILOT\wt status --porcelain --untracked-files=all
```

2. Check the delivered files, one command each; the first two printed hashes must equal the values after the arrow
(case ignored), otherwise STOP; record the other two.

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_CLOUD\nat4_cloud_run.py" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_CLOUD\nat4_cloud_code.bundle" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_CLOUD\RUN_smoke.json" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_CLOUD\FOR_SECKIN_copy_smoke.md" SHA256
```

Expected: 0bcc0b4cfcb78e465d144942073e3aca5effff3aefb2c711539e6c3432933989 (nat4_cloud_run.py);
c01bb4db683ba55933eec398a8e987bb5700b6c4a93f82fb9f6861a0889b3910 (nat4_cloud_code.bundle, 4,119,307 bytes).

3. Fetch the merge commit and make the working copy (verify, fetch, add; each once). The bundle holds the one ref
refs/heads/xfer/nat4-cloud-849e4cc2 with prerequisite 2a23674dce440d46070866756600db45915a0005, so the verify must end
with "is okay".

```
git -C <USER_HOME>\local\shimmer-roles\S\trees\GEN_LABEL2_PILOT\wt bundle verify <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_CLOUD\nat4_cloud_code.bundle
```

```
git -C <USER_HOME>\local\shimmer-roles\S\trees\GEN_LABEL2_PILOT\wt fetch <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_CLOUD\nat4_cloud_code.bundle refs/heads/xfer/nat4-cloud-849e4cc2:refs/remotes/lead/nat4-cloud-849e4cc2
```

```
git -C <USER_HOME>\local\shimmer-roles\S\trees\GEN_LABEL2_PILOT\wt -c core.autocrlf=false worktree add --detach <USER_HOME>\local\shimmer-roles\S\trees\NAT4_CLOUD\wt 849e4cc23bd8a9809ba6ce47af63b0fef644de27
```

4. Check the new working copy: the first must print exactly 849e4cc23bd8a9809ba6ce47af63b0fef644de27, the second
nothing; the third 9a96fb36a0fa2ee85955dee926d148c06f16920a324692ea33ea826bc6ecd8bf and the fourth
018425499c4bb46bbbcba9cafbbfae426044239d4ebec781f12524e7e4267e41. Otherwise STOP.

```
git -C <USER_HOME>\local\shimmer-roles\S\trees\NAT4_CLOUD\wt rev-parse HEAD
```

```
git -C <USER_HOME>\local\shimmer-roles\S\trees\NAT4_CLOUD\wt status --porcelain --untracked-files=all
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\S\trees\NAT4_CLOUD\wt\benchmark\baselines\cloud_reference_b1.py" SHA256
```

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\S\trees\NAT4_CLOUD\wt\benchmark\baselines\cloud_reference.py" SHA256
```

5. The unpaid precheck. It must exit 0 and print a line ending "precheck passed: no call made". Otherwise record the
last line and go to step 7 (do not run step 6).

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_CLOUD\nat4_cloud_run.py --part precheck-smoke --run <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_CLOUD\RUN_smoke.json
```

6. The paid smoke part (4 calls). Record its exit code and its last printed line.

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_CLOUD\nat4_cloud_run.py --part smoke --run <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\NAT4_CLOUD\RUN_smoke.json
```

7. Check both working copies again: the two commands of step 1 and the first two of step 4 (the same expected output).

8. Write `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\NEGATT4\S_NAT4_CLOUD_SMOKE.json` with the Write tool (do
not overwrite): `result` ("done" or "stop"), `stopped_at_step`, `label_copy_head_equals`, `label_copy_clean`,
`digests_equal` (the first two step 2 hashes), `run_json_sha256`, `for_seckin_copy_sha256`, `bundle_verified`,
`new_copy_head_equals`, `new_copy_clean`, `runner_files_equal` (the two step 4 hashes), `precheck_exit_code`,
`precheck_last_line`, `smoke_exit_code`, `smoke_last_line`, the after-checks of step 7, and `outputs` (the file names
present in `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\NEGATT4\CLOUD_SMOKE`). Nothing else: no key, item id,
prompt or reply text.

STOP. Report only: result, the step you stopped at if any, and the two exit codes.

## Notes for the lead

- Before placing: the FOR_SECKIN heading "NEGATT4 CLOUD smoke" written in docs/loop/private/FOR_SECKIN.md with its
  line "Onay: kural 4, D-<n> (<time>)" (NAT4_CLOUD_RUNNER.md section 5); `open-role-c --cap-usd 0.40 --seckin-approved
  "NEGATT4 CLOUD smoke"` from the main checkout (lead tip); RUN_smoke.json and the copy made by
  external/s05/NEG_ATT4_CLOUD/make_nat4_run.py; the deprecation reading of the day the runner runs (it refuses another
  date). Then place_nat4_cloud.py --part smoke and start_s_nat4_cloud_smoke.cmd through role_starter.
- After the hand-back: append CLOUD_SMOKE\spend.jsonl with tools/loop/cloud_reference_spend.py append-handed-back
  before any other paid run or launch (D-401 item 11).
