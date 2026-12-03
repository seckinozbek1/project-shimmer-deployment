# REQUEST_ROLE_S_GENAPI9_PREREG_FETCH

You are role S. Step GEN_API9_PREREG_FETCH, unpaid: no API call, no key read, no card opened. Read ROLE_S.md first and keep its rules. Run each command exactly as written, one at a time, from the absolute path given (no cd, no variable prefix). Your answers hold exit codes, commit ids and fixed names only.

The lead committed the GEN_API9 FINAL pre-registration (commit beccb1939acca98e75b71e00164fd62f4c00fee9) and put an incremental bundle at `<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_API9_MAIN\shimmer_genapi9_prereg.bundle`. Fetch it into your clone so the runner can read the pre-registration at that commit. HEAD stays at b7febf48 and the work tree is not touched.

1. Verify and fetch. A non-zero exit: STOP.

```
git -C <USER_HOME>\local\shimmer-roles\S\trees\GEN_API4_PILOT\wt bundle verify <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_API9_MAIN\shimmer_genapi9_prereg.bundle
git -C <USER_HOME>\local\shimmer-roles\S\trees\GEN_API4_PILOT\wt fetch <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_API9_MAIN\shimmer_genapi9_prereg.bundle refs/heads/lead/night-20261119:refs/remotes/lead/genapi9-prereg
```

2. Check. The first must print exactly b7febf482866c34be40252ba5dcc931d49744ec7, the second nothing at all, the third exactly beccb1939acca98e75b71e00164fd62f4c00fee9. Any other result: STOP.

```
git -C <USER_HOME>\local\shimmer-roles\S\trees\GEN_API4_PILOT\wt rev-parse HEAD
git -C <USER_HOME>\local\shimmer-roles\S\trees\GEN_API4_PILOT\wt status --porcelain --untracked-files=all
git -C <USER_HOME>\local\shimmer-roles\S\trees\GEN_API4_PILOT\wt rev-parse refs/remotes/lead/genapi9-prereg
```

3. Write `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\GEN_API7_PILOT\S_GENAPI9_PREREG_FETCH.json` with the Write tool (do not overwrite an existing one): `result` ("done" or "stop"), `stopped_at_step`, `bundle_verify` ("ok" or "failed"), `fetch_exit_code`, `head`, `clone_clean`, `prereg_ref`.

STOP. Report in your answer only: result and the step you stopped at if any.
