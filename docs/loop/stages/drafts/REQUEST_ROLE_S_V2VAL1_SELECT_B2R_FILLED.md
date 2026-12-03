# REQUEST_ROLE_S_V2VAL1_SELECT_B2

You are role S. Step V2VAL1_SELECT_B2, unpaid: no API call, no key read, no model. Read ROLE_S.md first and keep its rules. Run each command exactly as written, one at a time, from the absolute path given (no cd, no variable prefix, no date command). Do not open, print or copy any card, brief or reply text. Your answers hold counts, digests, positions and fixed names only.

GEN_API11 step B2 of v2val_1, half B: this session selects positions 53 to 60 (6 to finish plus 2 spares) from the existing v2val_1 folder (drawn by step A1; this select never draws). The runner refuses a missing folder or one of another digest, and any card shared with v2dev_1 or v2pilot_1. It checks the digest of positions 1 to 52 (earlier_cards_sha256) against `inputs\earlier_steps.json`, the lead's copy of the select answers of a1, b1 and a2 (positions 1 to 52), already in the launch folder. Clone `<USER_HOME>\local\shimmer-roles\S\trees\GEN_API4_PILOT\wt` at f16924b83744d853473b22c225593ab704f3d585 (do not touch it). Launch folder: `<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_API11_VAL_B2`. Do not edit any file in it. It must hold `launch.py`, `lead_steps.py`, `test_launch.py`, `run_values.json` and `inputs\earlier_steps.json`; if `inputs\earlier_steps.json` is missing, STOP.

(Retry of 30 Nov 05:35: the first try ran the mkdir lines through Git Bash with unquoted backslash paths, so two empty misnamed folders were made inside the S folder and the named ones were not; select then refused and nothing was selected. Leave those two misnamed folders alone. Run each mkdir below through cmd, for example `cmd /c mkdir "<path>"`, or with the path in double quotes, and check each named folder exists before step 2.)

1. Make the work folder and the sealed folder (neither may exist yet; if one exists, STOP; do not make any other folder; the half B hand-back folder <USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\GEN_API11_VAL_B exists already and stays as it is):

```
mkdir <USER_HOME>\local\shimmer-roles\S\GEN_API11_VAL_B2\work
mkdir <USER_HOME>\local\shimmer-roles\S\sealed_v2val_1\GEN_API11_VAL_B2
```

2. Check the clone and the folder. The first must print exactly f16924b83744d853473b22c225593ab704f3d585; the second nothing; the third True (A1 drew the set folder). Otherwise STOP.

```
git -C <USER_HOME>\local\shimmer-roles\S\trees\GEN_API4_PILOT\wt rev-parse HEAD
git -C <USER_HOME>\local\shimmer-roles\S\trees\GEN_API4_PILOT\wt status --porcelain --untracked-files=all
py -3.12 -X utf8 -c "import pathlib; print(pathlib.Path(r'<USER_HOME>\local\shimmer-roles\S\work\keys\v2val_1').exists())"
```

3. Select and status. A refusal or a non-zero exit: STOP, do not run it again.

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_API11_VAL_B2\launch.py select
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_API11_VAL_B2\launch.py status
```

4. Read `inputs\draw_summary.json` (do not edit it).

5. Write `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\GEN_API11_VAL_B\S_V2VAL1_SELECT_B2.json` with the Write tool (do not overwrite an existing one): `result`, `stopped_at_step`, `head_equals_bound`, `clone_clean`, and a `B2` object holding `select_exit_code`, `select_refusal` (or null), `select_lines`, `status_lines`, `digests` (the same key-name and value rule as the A1 request), and `structure_of_positions` (for positions 53 to 60, each position's structure from its card's `stratum` field). Leave out anything naming key status, decidable rows, cannot tell, fates, stances or classes, all card text, every key and every seed value.

STOP. Report in your answer only: result, the step you stopped at if any, and the select exit code.
