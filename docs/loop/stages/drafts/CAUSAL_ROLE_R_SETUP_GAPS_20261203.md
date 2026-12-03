# Role R set-up for the causal cloud read: what is missing and how to close it (draft, 3 December 2026)

Lead helper, D-1265. Nothing placed, created, started, spent or committed. Read: DECISIONS ("role R": D-394, D-1219,
D-1224, D-1247, D-1262, D-1265), `docs/loop/stages/CAUSAL_PROBE_ROLE_R.md`,
`docs/loop/stages/drafts/REQUEST_ROLE_R_CAUSAL_CLOUD.md` (52162cc5...), `CAUSAL_CLOUD_R_PLACE_STEPS_20261203.md`,
the names in `docs/loop/private/role_starts/`, and role B, N and S start files' settings through
`tools/loop/role_start_check.py --print-patterns` (Bash rules only). Role folders were checked by existence only.

## 1. How role R was set up before

It never was. D-394 (9 Nov) moved the causal cloud arm from role C to role R (role C holds the keys); D-1224 (2 Dec)
gave `causal_probe_cloud.py` a role-side store form for it (7b3f0357). No `start_r_*.cmd` exists in
`docs/loop/private/role_starts/` (the only `start_r*` names are `start_ratchet_*`, another job), and no decision
records a role R session. The earlier cloud reads ran on role N's side (`start_n_ncloud.cmd`, `ncloud_run.py`,
`RUN.json` from the lead's `open-role-c`; `start_c_ncloud.cmd` is marked superseded) and on the lead side. So role R's
folder is set up from the pattern of roles B, N and S: a rules file appended by `--append-system-prompt-file`, a
settings file by `--settings` (each of B, N and S allows Bash whole; their other keys were not read), `--restricted`,
`--tools "Read,Edit,Write,Bash"`, the `--add-dir` list of the role's exchange folders, model sonnet.

## 2. Exactly what is missing (existence checked 3 Dec)

| # | Item | State | Close with |
|---|---|---|---|
| R1 | `shimmer-roles\R\ROLE_R.md` | absent (`R\` exists, empty of these) | copy of `docs/loop/stages/drafts/ROLE_R_DRAFT_20261203.md` from "You are role R" to the end; record its SHA-256 |
| R2 | `shimmer-roles\R\role_settings_R.json` | absent | copy of `docs/loop/stages/drafts/role_settings_R_DRAFT_20261203.json` (drop `_note` if the loader refuses it); record its SHA-256 |
| R3 | `shimmer-roles\R\handback\` | absent | `mkdir` (the request writes `R\handback\causal_spend_part<k>.jsonl`; the start file's guard tests `handback\causal_spend_part1.jsonl` only) |
| R4 | `shimmer-roles\_xfer\R_to_lead_dev\` | absent (the start file's guard stops on it) | `mkdir <USER_HOME>\local\shimmer-roles\_xfer\R_to_lead_dev` |
| R5 | `shimmer-roles\_xfer\lead_to_R\` | absent | created by the place script (`causal_beta\`, exclusive) |
| R6 | the bundle of 7b3f0357 | branch `xfer/causal-cloud-7b3f0357` absent; the scratchpad `shimmer_causal_cloud.bundle` (b67dc50a..., 70,912,329 bytes) holds only `xfer/causal-cloud-e0f72699` and must not be used | place steps section 2 step 4 (below) |
| R7 | the deprecations page reading (request step 1.4, "taken that day by R") | the start file gives R no web tool (`--tools "Read,Edit,Write,Bash"`) | lead decision, section 4 |
| R8 | role V's check of role B's sample for this phase (request header condition) | not found in the records read | lead confirms or records why not needed |
| R9 | `start_r_causal_cloud.cmd` in ALLOWED_STARTS.json as its own entry | not yet (written at placement) | place steps section 4 |

`_xfer\R_to_C\` and `_xfer\B_to_R\` exist (the subset file 725814... and its manifest 01a451ea... are there).
`R\code\` and R's store are made by role R itself from the bundle (request section 0), not by the lead.

## 3. Commands for R3, R4 and R6 (lead, main checkout M = <USER_HOME>\local\shimmer-deployment)

```
mkdir <USER_HOME>\local\shimmer-roles\R\handback
mkdir <USER_HOME>\local\shimmer-roles\_xfer\R_to_lead_dev
mkdir M\external\s05\CAUSAL_CLOUD_R
git -C M branch xfer/causal-cloud-7b3f0357 7b3f035798b668a01f1c2929fb483d7729b40f87
git -C M bundle create M\external\s05\CAUSAL_CLOUD_R\shimmer_causal_cloud.bundle refs/heads/xfer/causal-cloud-7b3f0357
git -C M bundle verify M\external\s05\CAUSAL_CLOUD_R\shimmer_causal_cloud.bundle
git -C M bundle list-heads M\external\s05\CAUSAL_CLOUD_R\shimmer_causal_cloud.bundle
certutil -hashfile M\external\s05\CAUSAL_CLOUD_R\shimmer_causal_cloud.bundle SHA256
```

`list-heads` must print exactly `7b3f035798b668a01f1c2929fb483d7729b40f87 refs/heads/xfer/causal-cloud-7b3f0357`.
7b3f0357 exists, is an ancestor of the lead tip and is on `backup-private/lead/night-20261119` (checked 3 Dec), so the
new branch adds no new commit; it goes to backup-private at the next `tools/loop/backup_private.py` run, never to
origin. Then copy R1 and R2 into `shimmer-roles\R\` and record both SHA-256 in DECISIONS.

## 4. The deprecations reading (R7): two ways, the lead's choice

- (a) Recommended, no change to the pinned start file or request: the lead takes the reading on the day, as it did
  for D-1225 and D-1230 (`https://platform.claude.com/docs/en/about-claude/model-deprecations, <date>, not
  deprecated`), and the place script writes it into the placed request's step 1.4 in place of "taken that day by R".
  That edits the draft, so `DRAFT_SHA` in `place_causal_cloud_r.py` is re-pinned.
- (b) Give R a web tool: add `WebFetch` to the start file's `--tools` and `--allowedTools` (the draft settings already
  allow `WebFetch(domain:platform.claude.com)` and `docs.claude.com` only). That edits section 7 of the draft, so
  `make_r_causal_cloud_start.py` is re-run and `START_SHA` re-pinned.

## 5. Why the settings allow Bash whole

The placed request names lead-only commands in backticks (`open-role-r`, `cloud_reference_spend.py
append-handed-back`, `git bundle create`). `role_start_check.py` extracts every backticked command and judges it
against the settings: a narrow allow list leaves them NOT ALLOWED and a Bash deny rule makes them DENIED, either a
FAIL. Run on the draft request (cut at "## Notes for the lead") with the draft settings, `commands_in` finds 13
commands and `judge` passes all 13. The boundary is held by the Read, Edit and Write path rules (main checkout,
`api_keys`, other roles, `B_to_C`, `B_to_V`, `R_to_C` reads, reply folders), the start file's `--add-dir` list, and the
runner's refusals (`lead_store_reachable`, the approval copy, `R_PARTS.json`). The path rules use Claude Code's
`//c/...` absolute form; the lead checks that form on this machine before placing (a rule that does not match is a
silent allow, not a refusal).

## 6. Order

R8, then R1 to R4 and R6, then the place steps' sections 2 (approval, intents) to 4 (R9 and the start through
`role_starter.py`, role_start_check PASS). Nothing here is paid; the paid parts start only with the session.
