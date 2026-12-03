# REQUEST_ROLE_S_GENLABEL2_V2VAL1_PREREG_FETCH

(Lead, 30 Nov 2026; unpaid; D-1118.)

You are role S. Step GENLABEL2_V2VAL1_PREREG_FETCH, unpaid: no API call, no key read, no card opened. Read ROLE_S.md first and keep its rules. Run each command exactly as written, one at a time; put every path in double quotes. Your answer holds exit codes, commit ids and fixed names only.

The lead committed the FINAL label pre-registration of the v2val_1 labelling (docs/loop/stages/GEN_API_V2_LABEL_PREREG_V2VAL1_20261130.md, commit 2d8a79230f8c86f4323011ccb0d20b27c564f65c, file SHA-256 e9bbf1c9d91850f002d6c8d0dc6096066c02da5e4f28ce423f505476629442a5) and put an incremental bundle (SHA-256 a243c1dca9ff7092f8d211f21af59e8900df7b2a4a3001bb32089ebc899ac043, 3,547,510 bytes, ref refs/heads/lead/night-20261119 at 585a00063f6c702def545cace58269af807641b1, prerequisite 752ae4d7, the pilot FINAL your labelling clone already holds) at "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_LABEL2_V2VAL1_TOOLS\shimmer_label_v2val1_prereg.bundle".

1. Check the bundle's SHA-256, then verify and fetch it into the labelling clone as a remote ref. A different hash or a non-zero exit: STOP.

```
certutil -hashfile "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_LABEL2_V2VAL1_TOOLS\shimmer_label_v2val1_prereg.bundle" SHA256
git -C "<USER_HOME>\local\shimmer-roles\S\trees\GEN_LABEL2_PILOT\wt" bundle verify "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_LABEL2_V2VAL1_TOOLS\shimmer_label_v2val1_prereg.bundle"
git -C "<USER_HOME>\local\shimmer-roles\S\trees\GEN_LABEL2_PILOT\wt" fetch "<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_LABEL2_V2VAL1_TOOLS\shimmer_label_v2val1_prereg.bundle" refs/heads/lead/night-20261119:refs/remotes/lead/label-v2val1-prereg
```

2. Check. The first must print exactly 2a23674dce440d46070866756600db45915a0005 (HEAD does not move), the second nothing, the third exactly 585a00063f6c702def545cace58269af807641b1, the fourth exactly e9bbf1c9d91850f002d6c8d0dc6096066c02da5e4f28ce423f505476629442a5 somewhere in its output. Otherwise STOP.

```
git -C "<USER_HOME>\local\shimmer-roles\S\trees\GEN_LABEL2_PILOT\wt" rev-parse HEAD
git -C "<USER_HOME>\local\shimmer-roles\S\trees\GEN_LABEL2_PILOT\wt" status --porcelain --untracked-files=all
git -C "<USER_HOME>\local\shimmer-roles\S\trees\GEN_LABEL2_PILOT\wt" rev-parse refs/remotes/lead/label-v2val1-prereg
git -C "<USER_HOME>\local\shimmer-roles\S\trees\GEN_LABEL2_PILOT\wt" show 2d8a79230f8c86f4323011ccb0d20b27c564f65c:docs/loop/stages/GEN_API_V2_LABEL_PREREG_V2VAL1_20261130.md | sha256sum
```

3. Write `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\GEN_LABEL2_V2VAL1\S_GENLABEL2_V2VAL1_PREREG_FETCH.json` with the Write tool (do not overwrite an existing one): `result`, `stopped_at_step`, `bundle_sha256_ok`, `bundle_verify`, `fetch_exit_code`, `head`, `clone_clean`, `prereg_ref`, `prereg_file_sha256`.

STOP. Report in your answer only: result and the step you stopped at if any.
