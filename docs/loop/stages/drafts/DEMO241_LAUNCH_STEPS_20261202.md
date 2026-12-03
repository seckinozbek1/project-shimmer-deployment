# #241 speed measurement on the demo path: launch steps (draft, nothing launched)

Written 2 Dec 2026 about 19:25 +0300 by a lead helper, for DEMO_PLAN_20261202.md section 4 as cut by PLAN_750_20261202.md
item 3 (four calls, hold 52, the last call without `--keep-warm` then `terminate`). Seckin's targets (DEMO_PLAN's last
section, G-20261202-1755): **8 minutes for the short document check, 20 minutes for the negotiation round**. Nothing was
launched, placed, spent or written under docs/loop/private or _xfer. Timings only: no reply, label or score is read.

Files (fixture proofs below):

| File | SHA-256 |
|---|---|
| `tools/demo241_launch_plan.py` (plan, dry, money, launch, end, report) | cfe382d4c219e69a7037ca4ea94cccf2ac5048dc813d1254724bf3695bf2e813 |
| `tools/demo241_launch_plan_checks.py` (36 fixture checks, 3 of them with a guard switched off) | c1a2783f0547989042dbf5bdafb912ca1d14727248497e11e5761d796bc7d926 |
| `docs/loop/stages/drafts/start_demo241.cmd` (CRLF, 39 lines, ASCII) | 36ed563b73be0673542e7fd1ed7a3110c8a0da1a0d6f58efbdfe88fbeee20805 |

## 1. Decisions needed before placing (marked)

- **DECISION N (call 3, the negotiation round).** No development negotiation item is staged in a form the laptop's reader
  admits. The attempt 2 and 3 items (ndev36, dev) are refused by `light_run.item_list` since 3ce59fbd changed the advice
  template ("the advice template fills {retrieved} once"; checked on both smoke chunks, read only). The one staged item
  that passes is attempt 4's `smoke_qs` (4 items, b1 and system_advice, 8 prompts) under `external/s05/NEG_ATT4_LIGHT`, at
  attempt 4's form commit 87541262: v2val_1 material, already run once at 18:12 (light-20261202T181214-87541262). Whether
  the smoke chunk is among the 40 cannot be told without opening the hand-back, which this helper did not do. Options:
  (N1) run it, timing only, under a dated decision passed as `NEGDEC` (its outputs land in `output/light_runs/DEMO241/c3`
  and are never read); (N2) skip call 3 (the default: `NEGDEC` empty, call 4 follows call 2 with `--after 2`), and the 20
  minute target is read only against attempt 4's own smoke record (B1 967.6 s on a cold machine), labelled "not
  measured on the demo path"; (N3) role S stages one development item in the attempt 4 form (a v2dev_1 card), then one
  constant block (`NEG`, `NEG_COMMIT`) changes and `dry` and the checks run again. Helper's recommendation: N2 now, N3
  for the rehearsal window; N1 only if attempt 4's owner confirms the smoke chunk is outside the 40.
- **DECISION D (the demo document).** The fresh demo document of DEMO_PLAN section 2 is not built (no builder, no
  `external/s05/DEMO_FRESH`, nothing on any branch). Calls 1 and 2 use DEMO_PLAN section 4's own fallback,
  `contradoc_val34_03` (BETA_CD_VAL, dev; the document is 2,213 bytes, the shortest of 01 to 03). Confirm, or wait for
  the builder and change the `CALLS` items.
- Not a decision, a note: the recorded showing "built from it, free" needs DEMO_PLAN section 2 item 3 and 4 (the page and
  `build_demo.py`'s DEMO-A path rule, which refuses documents under `external/`); nothing for it is prepared here.

## 2. Staged inputs (found, nothing new staged)

| Call | Input | Where | Digest checked by `dry` |
|---|---|---|---|
| 1, 2 | contradoc_val34_03 | `external/s05/BETA_CD_VAL/staged/contradoc_val34_03` (workload, b1/items.json, b1/replay_prompts.json) | staged_digests.json 36b2953f, passes_b1.json 3ba37325; items list 48113ea49d39 |
| 3 | smoke_qs (DECISION N) | `external/s05/NEG_ATT4_LIGHT/staged/smoke_qs` | staged_digests.json f3ba0cad, passes_nval40.json 72e7077a; items list 2d35a4f39fea |
| 4 | contradoc_val34_01 | `external/s05/BETA_CD_VAL/staged/contradoc_val34_01` | items list 1e92375cef32 |
| all | pin, install lock | `external/s05/LIGHT_RUN/pin_bcv_e9cccd28.json` 56eedc87, `install.lock` 2e585327 | yes |
| all | light_run.py fd87235d, light_remote.py 749f25de (the attempt 4 pins) | `tools/loop/` | yes; a change refuses until the constants are re-pinned |

`dry` at 19:17 (local only: git code package, decoding check against the pin, light_run's own item_list and make_plan):
all four calls PASS; e9cccd28 code archive ca579df29e81 (329 files), 87541262 code archive 8d6e9cdabec9 (342 files).

## 3. The calls, in order (exact light_run arguments; `launch` builds them, `plan` prints them)

All: `py -3.12 -X utf8 -u tools/loop/light_run.py run --pin external/s05/LIGHT_RUN/pin_bcv_e9cccd28.json --install-lock
external/s05/LIGHT_RUN/install.lock --purpose demo241 --types gpu_1x_a10`, plus:

| Call | What | Further arguments | Target |
|---|---|---|---|
| 1 | cold document | `--commit e9cccd28... --staged external/s05/BETA_CD_VAL/staged --items contradoc_val34_03 --b1-passes external/s05/BETA_CD_VAL/passes_b1.json --arms B3,B1 --hold-minutes 52 --run-minutes 30 --item-minutes 15 --keep-warm --out output/light_runs/DEMO241/c1` | 8 min |
| 2 | warm document | same item, `--reuse NAME --run-minutes 12 --item-minutes 10 --keep-warm --out .../c2` | 8 min |
| 3 | warm negotiation round (DECISION N) | `--commit 87541262... --staged external/s05/NEG_ATT4_LIGHT/staged --items smoke_qs --b1-passes external/s05/NEG_ATT4_LIGHT/passes_nval40.json --arms B1 --component "#241 speed measurement, negotiation round timing only (D-1188); negotiation advice form, not the quote-checked composition" --reuse NAME --run-minutes 30 --item-minutes 25 --keep-warm --out .../c3` | 20 min |
| 4 | warm document | `--commit e9cccd28... --items contradoc_val34_01` (BETA_CD_VAL as call 1), `--reuse NAME --run-minutes 12 --item-minutes 10 --out .../c4`, **no `--keep-warm`** | 8 min |
| end | | `demo241_launch_plan.py end`: `light_run.py terminate --name NAME` for any demo241 machine not verified ended, then waits for TERMINATION_VERIFIED.json | |

Calls 1, 2 and 4 are system mode (B3 and B1, no `--component`), as DEMO_PLAN section 4 says; call 3 is one arm
(`--component`, light_run refuses a one-arm run without it).

**How keep-warm works (light_run.py, read at fd87235d).** Only a launch passes the guard; `--reuse NAME` skips it and
packages its own `--commit` on the warm machine (so call 3's other commit is allowed and recorded). With `--keep-warm`
light_run's `finally` never asks for termination, also after an error, so the machine lives to its guard deadline
(launch + cap/1.29 h - 10 min = **91.4 min** at hold 52). Without it light_run writes TERMINATE_REQUEST and waits up to
600 s for the detached watchdog's TERMINATION_VERIFIED.json (the watchdog is the one writer of the ledger's termination
line). `reuse_refusal` admits a warm call only with run-minutes + 10 left to the deadline. A terminate on an ending
machine is refused by `warm_state`, which is why `end` only asks for machines without a request.

**Sequence rules built in:** call 1 runs once (`c1.started`); a warm call runs only if the call it follows finished on
the machine (`remote_exit` present), the machine is not ended or ending, and the deadline leaves run + 10 minutes; else
exit 3 and every later call stops too; `end` then ends the machine (the reaper and the watchdog end it at its deadline
in any case). A transport stop (remote_exit absent) is not fetched: the timing record of that call is incomplete and
the measurement says so.

## 4. Money (cap = hold x 0.0419)

- Call 1 only: hold 52, forecast 52/60 x 1.29 x 1.3 = 1.4534 USD (under the 50 USD step pre-approval, D-1127), **cap
  2.1801 USD**, kept-warm worst (cap - 0.22) 1.96, controller bound as PLAN_750 item 3.
- `money` (read only, the guard's own reading through `cd_fresh_launch_gate.reading`): PLAN_750 rule (a) with attempt
  4 held whole: spend + running caps + 2.1801 + attempt 4 chunk machines without a launch_intent line (`negatt4-h01` to
  `-h10`) x 4.7795 + overrun 0.1505 for every running machine, this one and those + R 6.59 + M 1.5 at most 750. Reading
  at 19:14: spend 684.90, nothing running, 10 attempt 4 machines pending (47.79), overrun 1.66: **744.62 against 750,
  fits**. It refuses while any demo241 machine runs. light_run's own guard decides again at the launch.
- Calls 2 to 4: no new cap (the machine is counted at 2.1801 from call 1); `launch` prints the guard reading before
  each, for the record.
- Expected (estimates from the 1 Dec and 2 Dec records): about 44 billed minutes, **about 0.95 USD** with call 3; about
  27 minutes, about 0.58 USD without it. Worst 1.96 (kept warm to the deadline).

## 5. Expected times (estimates; the run measures them)

| Call | From the records | Against target |
|---|---|---|
| 1 cold document | start-up median 580 s (430 to 1,030) + B3 and B1 about 270 to 300 s (val34_01: 216.7 + 55.0 s) = about 14 to 15 min, range about 12 to 23 | over 8 (expected) |
| 2 warm document | about 30 s + 270 to 410 s = about 5 to 7 min | within 8 |
| 3 warm negotiation round | about 30 s + 967.6 s (attempt 4 smoke_qs B1, cold machine) = about 16.5 min | within 20 |
| 4 warm document | about 5 min (val34_01 271.7 s on 1 Dec), the termination wait (95 to 340 s) not counted | within 8 |

Clock from call 1's launch: call 2 at about 15, call 3 at about 20.5 (must start by 51.4), call 4 at about 37.5 (must
start by 69.4), machine ended about 45.

## 6. Timing records and the report

Each call writes (light_run): `output/light_runs/DEMO241/cN/light-*/light_run_summary.json` (timing: package,
launch_request, activation, ssh_ready, upload, remote, download, terminate, total, reused, start_timeout_probed,
stopped_at_deadline, error), `results/provenance.json` (stage seconds: code, items, weights, frozen, env, run) and
`results/run_results.json` (item, arm, seconds, exit_code). `launch` adds `output/light_runs/DEMO241_logs/calls.jsonl`
(call, begin and end epochs, exit, warm name, decision) and `cN.log`; the start file adds `exit.txt`.

`report` reads only those fields (never `evidence/`, a reply or a label; check 6 spies on every open) and the machine's
TERMINATION_VERIFIED.json, and writes `DEMO241_logs/report.md` and `report.json`: one row a call with click to result
(light_run total minus the termination wait), its target and "within (x min under)" or "over by x min", start-up
(laptop side plus the machine stages before `run`), run stage, per-arm seconds and exit; then the cold line ("one
reading ... beside the 33 cold launches of 1 Dec 2026: start-up 430 to 1,030 s, median 580 s; no comparison is
claimed"), the 1 Dec and 2 Dec reference runs, and the billed minutes and cost.

## 7. Run order for the lead

1. Settle DECISION N and DECISION D (both have defaults that run: N2, fallback item).
2. `py -3.12 -X utf8 tools/demo241_launch_plan_checks.py` (all clean) and `py -3.12 -X utf8 tools/demo241_launch_plan.py dry`.
3. `py -3.12 -X utf8 tools/demo241_launch_plan.py money` on a quiet ledger (one launch at a time; PLAN_750 K2).
4. Copy `docs/loop/stages/drafts/start_demo241.cmd` to `docs/loop/private/role_starts/start_demo241.cmd`, set `NEGDEC`
   if N1 was chosen, record its SHA-256 and the money line in DECISIONS, start it (it runs the checks, dry, the four
   calls, end and the report; about 45 minutes).
5. Read `output/light_runs/DEMO241_logs/report.md` (timings only), check `exit.txt` and that `end` says no demo241
   machine is left, post the table on #241 and in the FOR_SECKIN entry.

## 8. Proofs

- `tools/demo241_launch_plan_checks.py`: 36 checks clean (arguments as declared and parsed by light_run's option set;
  cap 2.1801 and deadline 91.4; money fits at 744.62, does not fit at 692, refuses a second demo241 machine; warm
  preconditions: no summary, unfinished call, `--after 2`, deadline too near, an ending machine; launch refuses call 1
  on money, runs it once, refuses call 3 without a decision, reuses the warm machine; `end` asks for the demo241 machine
  only and reports its billed minutes; the report's rows, targets and verdicts on fixture timings, opening no evidence
  file); the args, money and warm guards each switched off once make their check fail.
- `dry` (local) PASS on all four calls, and `money` (read only) fits, at 19:14 to 19:17.
- The start file ran with stub tools in a scratch folder in both variants (NEGDEC empty: calls 1, 2, 4 with `--after 2`;
  NEGDEC set: calls 1 to 4), then end and report, `exit.txt` lines as expected.
