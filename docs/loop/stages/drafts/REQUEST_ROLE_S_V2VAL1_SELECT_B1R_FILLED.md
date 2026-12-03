# REQUEST_ROLE_S_V2VAL1_SELECT_B1

You are role S. Step V2VAL1_SELECT_B1, unpaid: no API call, no key read, no model. Read ROLE_S.md first and keep its rules. Run each command exactly as written, one at a time, from the absolute path given (no cd, no variable prefix, no date command). Do not open, print or copy any card, brief or reply text. Your answers hold counts, digests, positions and fixed names only.

GEN_API11 step B1 of v2val_1, half B: this session selects positions 23 to 44 (18 to finish plus 4 spares) from the existing v2val_1 folder (drawn by step A1, its card folder digest 4d215bd924f1c5bdba31b7fbefbc3317510a30d7f3b8f60f9de35e1b30f51292; this select never draws). The runner refuses a missing folder or one of another digest, and any card shared with v2dev_1 or v2pilot_1. It checks the digest of positions 1 to 22 (earlier_cards_sha256) against `inputs\earlier_steps.json`, the lead's copy of A1's select answer, already in the launch folder. Clone `<USER_HOME>\local\shimmer-roles\S\trees\GEN_API4_PILOT\wt` at f16924b83744d853473b22c225593ab704f3d585 (do not touch it). Launch folder: `<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_API11_VAL_B1`. Do not edit any file in it. It must hold `launch.py`, `lead_steps.py`, `test_launch.py`, `run_values.json` and `inputs\earlier_steps.json`; if `inputs\earlier_steps.json` is missing, STOP.

(Retry of 30 Nov 04:05: the first try made the work folder S\GEN_API11_VAL_B1\work and the hand-back folder S_to_lead\GEN_API11_VAL_B, then select refused because the sealed folder did not exist; nothing was selected. Both folders stay as they are.)

1. Make the sealed folder (it must not exist yet; if it exists, STOP; do not make any other folder):

```
mkdir <USER_HOME>\local\shimmer-roles\S\sealed_v2val_1\GEN_API11_VAL_B1
```

2. Check the clone and the folder. The first must print exactly f16924b83744d853473b22c225593ab704f3d585; the second nothing; the third True (A1 drew the set folder). Otherwise STOP.

```
git -C <USER_HOME>\local\shimmer-roles\S\trees\GEN_API4_PILOT\wt rev-parse HEAD
git -C <USER_HOME>\local\shimmer-roles\S\trees\GEN_API4_PILOT\wt status --porcelain --untracked-files=all
py -3.12 -X utf8 -c "import pathlib; print(pathlib.Path(r'<USER_HOME>\local\shimmer-roles\S\work\keys\v2val_1').exists())"
```

3. Select and status (never the draw or the rule ceiling again). A refusal or a non-zero exit: STOP, do not run it again.

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_API11_VAL_B1\launch.py select
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_API11_VAL_B1\launch.py status
```

4. Read `inputs\draw_summary.json` (do not edit it).

5. Write `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\GEN_API11_VAL_B\S_V2VAL1_SELECT_B1.json` with the Write tool (do not overwrite an existing one): `result`, `stopped_at_step`, `head_equals_bound`, `clone_clean`, and a `B1` object holding `select_exit_code`, `select_refusal` (or null), `select_lines`, `status_lines`, `digests` (the same key-name and value rule as the A1 request), and `structure_of_positions` (for positions 23 to 44, each position's structure from its card's `stratum` field). Leave out anything naming key status, decidable rows, cannot tell, fates, stances or classes, all card text, every key and every seed value.

STOP. Report in your answer only: result, the step you stopped at if any, and the select exit code.
