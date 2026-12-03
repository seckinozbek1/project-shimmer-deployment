# REQUEST_ROLE_S_V2VAL1_PREREG_FETCH_W1

(Lead, 30 Nov 2026: wave 1. The bound commit is already in the clone from W0, so step 0 is left out.)

You are role S. Step V2VAL1_PREREG_FETCH_W1, unpaid: no API call, no key read, no card opened. Read ROLE_S.md first and keep its rules. Run each command exactly as written, one at a time, from the absolute path given (no cd, no variable prefix). Your answers hold exit codes, commit ids and fixed names only.

The lead committed the FINAL pre-registrations of wave 1 (steps A1 and B1; commit 5d684f22b2ce7da8832c62fb89d515d54dd9bf38) and put an incremental bundle (SHA-256 4c33f18b0e22f9baf451ddc7012c39c172885d723cfa71cc8c29d9602a0c5feb, 838,610 bytes, ref refs/heads/lead/night-20261119 at 5d684f22, prerequisite f16924b8) at `<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_API11_BOUND\shimmer_genapi11_w1_prereg.bundle`.

1. Verify and fetch the pre-registration bundle. A non-zero exit: STOP.

```
git -C <USER_HOME>\local\shimmer-roles\S\trees\GEN_API4_PILOT\wt bundle verify <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_API11_BOUND\shimmer_genapi11_w1_prereg.bundle
git -C <USER_HOME>\local\shimmer-roles\S\trees\GEN_API4_PILOT\wt fetch <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_API11_BOUND\shimmer_genapi11_w1_prereg.bundle refs/heads/lead/night-20261119:refs/remotes/lead/genapi11-w1-prereg
```

2. Check. The first must print exactly f16924b83744d853473b22c225593ab704f3d585, the second nothing, the third exactly 5d684f22b2ce7da8832c62fb89d515d54dd9bf38. Otherwise STOP.

```
git -C <USER_HOME>\local\shimmer-roles\S\trees\GEN_API4_PILOT\wt rev-parse HEAD
git -C <USER_HOME>\local\shimmer-roles\S\trees\GEN_API4_PILOT\wt status --porcelain --untracked-files=all
git -C <USER_HOME>\local\shimmer-roles\S\trees\GEN_API4_PILOT\wt rev-parse refs/remotes/lead/genapi11-w1-prereg
```

3. Write `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\GEN_API11_VAL_A\S_V2VAL1_PREREG_FETCH_W1.json` with the Write tool (do not overwrite an existing one), and the same content to `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\GEN_API11_VAL_B\S_V2VAL1_PREREG_FETCH_W1.json`: `result`, `stopped_at_step`, `bound_moved` (null: the clone stays where W0 put it), `bundle_verify`, `fetch_exit_code`, `head`, `clone_clean`, `prereg_ref`.

STOP. Report in your answer only: result and the step you stopped at if any.
