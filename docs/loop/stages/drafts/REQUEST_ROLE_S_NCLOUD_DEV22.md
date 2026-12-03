# REQUEST_ROLE_S_NCLOUD_DEV22

You are role S. Step NCLOUD_DEV22: the cloud reference on the 22 development prompts. It is unpaid for the lead; the one paid step happens on your side, through the runner only (cap 2 USD, run id role-c-705e4673462a, Seckin's approval of 2026-11-30 03:41, D-1101, D-1103). Read ROLE_S.md first and keep its rules. Run the one command exactly as written, from the absolute path given (no cd, no variable prefix, no date command). Never open, print or copy a prompt, a reply (texts.json), a key or the key file. Your answer holds the exit code and the runner's printed summary line only.

The start file has set the key location in the environment already; do not set or print it.

1. Check the three conditions. All must hold, else STOP and say which one failed:

```
dir <USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\GEN_API7_PILOT\NEG_DEV22\NDEV22_DONE.json
dir <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\ncloud_dev22\RUN.json
dir <USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\GEN_API7_PILOT\NCLOUD_DEV22
```

NDEV22_DONE.json must exist, RUN.json must exist, and the third must NOT hold NCLOUD_DONE.json or NCLOUD_BLOCKED.json (the folder itself may be missing: that is fine, the runner makes it and the work folder S\NEG_DEV22\work\ncloud). Do not make any folder yourself.

2. Run the runner, once (its defaults name the right paths; give it no argument):

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\ncloud_dev22\ncloud_run.py
```

The run can take a long time (22 calls): let it finish, wait for it in the foreground with the long timeout the session has. Never run it a second time, whatever it prints or however it ends, and do not remove, move or edit anything it wrote. It ends by printing one line: `NCLOUD done: answered N of 22, spent X USD, <state>` or `BLOCKED at <step>: <error>` (exit 2) or one of the plain waiting lines (exit 1).

3. Report in your answer only: the exit code and the runner's last printed line, as printed. Do not open NCLOUD_HANDBACK.json, spend.jsonl, texts.json or any prompt file; the lead reads them.

STOP. Do not run the scorer, any build, launch, label or other API step.
