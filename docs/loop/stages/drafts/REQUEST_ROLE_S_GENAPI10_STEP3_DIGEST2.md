# REQUEST_ROLE_S_GENAPI10_STEP3_DIGEST2

You are role S. Step GEN_API10_STEP3_DIGEST2 (the first script stopped at a wrong call before reading any card; this one is fixed), unpaid: no API call, no key read, no card text opened or printed. Read ROLE_S.md first and keep its rules. Run the command exactly as written, once, from the absolute path given (no cd, no variable prefix). Your answer holds the printed lines, an exit code and fixed names only.

The lead needs the digest of v2pilot_1 positions 1 to 29 (for GEN_API10 pilot step 3's earlier_cards_sha256). The script below uses the step 2 launch folder's launch.py functions unchanged, checks itself against the step 1 and step 2 cards digests, and prints two lines. It writes nothing. Do not edit it.

1. Run:

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_API10_DIGEST\earlier_digest2.py
```

A non-zero exit or any line other than the two expected ones: STOP.

2. Write `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\GEN_API7_PILOT\S_GENAPI10_STEP3_DIGEST2.json` with the Write tool (do not overwrite an existing one): `result` ("done" or "stop"), `exit_code`, `lines` (the printed lines exactly).

STOP. Report in your answer only: result and the exit code.
