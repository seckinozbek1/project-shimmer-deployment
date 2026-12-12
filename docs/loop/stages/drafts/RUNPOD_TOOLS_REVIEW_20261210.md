# RunPod tools: independent review (10 December 2026)

**Verdict: GO after fixes (findings 1 to 5) for a first smoke pod. NO-GO for model work until findings 6 to 10 are also closed.**

Read: every file in `tools/runpod/`, `config/runpod_limits.json`, the design, RULES 24 to 32. Run: `runpod_checks.py` (42 proofs, 0 bad, exit 0) and 26 probes of my own against the same fake API. No RunPod API call, account, task or git write. "Probe X" below names a block in
`<USER_HOME>\AppData\Local\Temp\claude\s\625522313144\scratchpad\review_rp\probes.py`.

The base is sound: one create only, intent on disk first, the listing believed over the delete's answer, other people's pods left alone, and time limits on the pod itself. Findings 1 to 4 share one cause: the watchman stops acting in exactly the cases where it is needed, and only an alert line, or nothing, remains. The pod's own `timeout`, `terminateOnExit` and `stopAt` then become the only protection, and they have not been tried yet.

## Blocks a first smoke pod

**1. Switching RunPod off, or a broken limits file, blinds the watchman, the close tool and STOP_ALL.**
Evidence: `rp_api.require_switch` runs before any call, deletes included. Probe B: pod 9.5 hours past its deadline; limits file cut short, absent, missing one field, or `api_enabled` false. Every time the pass was "refused" and nothing was deleted, STOP_ALL included. This contradicts `limit_spent`'s own line "an unreadable limits file never ends a run (deadlines still do)", which holds only with an injected client, as in the proofs. `api_enabled: false` looks like the emergency switch and is the opposite. RULES rule 24 fails in this state.
Fix: the switch and the limits file govern creation only. Listing, reading and deleting stay allowed while the ledger has an open launch or STOP_ALL exists. If the limits cannot be read, deadlines and STOP_ALL still act. Add a proof that goes through `one_pass` and `net_transport`'s switch.

**2. One unreadable entry or a failed listing ends nothing, although the ledger knows what is overdue.**
Evidence: `Client.pods` rejects the whole list if any pod, the owner's own included, has a `cost` or `createdAt` it cannot read. Probe A: an owner pod with `cost: null` left our pod running 9.5 hours past its deadline. The same for an HTML page, 503, 429, or a missing page mark. A lasting fault of this kind leaves our pod running for as long as it lasts, with one alert an hour.
Fix: (a) require only `id`, `name` and `status` for watching; keep an entry with unreadable cost or date. (b) When the list is unreadable, still send DELETE for each ledger `pod_id` that is past deadline, or for all of them under STOP_ALL, and report it as unconfirmed. (c) Retry a read once, honouring Retry-After on 429.

**3. A missing or shortened ledger reads as "nothing ever spent".**
Evidence: `view` returns an empty ledger when the file is absent. Probe C: limit 5 USD, 4.90 spent, launch refused; with the ledger absent the same launch went through. Emptied, or cut at a line end: status "ok", the live pod is ended as `no_ledger_entry`, and used launch ids are free again. The private folder was lost once already (16 November).
Fix: keep the line count and a running hash in the heartbeat. A ledger absent or shorter while a heartbeat or trace exists raises `LedgerError`. Also compare with RunPod's own account total (finding 8).

**4. Nobody notices when the watchman itself stops.**
Evidence: the heartbeat is checked only at launch. `mechanism_watchdog.py` has no RunPod entry. Silent ways to stop:
- `core.Ctx()` in `main` is built outside `one_pass`, so a failure to find the records folder leaves no trace, heartbeat or alert (probe U).
- An `os.replace` refused by Windows also escapes without an alert (probe Y).
- The planned task sets no execution time limit, and the 30 second network timeout applies per read, so one hung pass plus `IgnoreNew` skips every later pass, for up to the Windows default of three days.
- The task runs only while the owner is logged on, so a restart overnight stops it.
- Once committed, checking out a branch without `tools/runpod/` removes the script.

Fix: add RunPod to `mechanism_watchdog.py` (a different task): alert when a launch is open and the heartbeat is over 15 minutes old or not "ok". In the task: `-ExecutionTimeLimit (New-TimeSpan -Minutes 4)` and `-StartWhenAvailable`, both checked by `task_problem`. Move `Ctx()` and `leave_trace` inside the guarded part.

**5. A long overrun is silent, and some spend is undercounted.**
Evidence:
- Probe F: laptop asleep 9 hours, pod ended at 9.00 USD against a 2.00 cap: no alert, because `past_deadline` is not in `ALERT_REASONS`.
- Probe E: the pod is found gone after 10 hours; settled at 0.50 USD, because `closable` counts only to the deadline although the deadline was missed.
- Probe D: a create answer with `cost: 0` is accepted; 20 minutes settled at 0.0023 USD and the dearer-than-declared check passes.
- Probe T: a key of another account gives an empty list, so the launch closes as `pod_gone`, status "ok", no alert, while the real pod is out of view.

Fix: alert on any pod ended more than 7 minutes past its deadline, on any launch settled above its cap, and on a pod gone well before its deadline. In `closable`, count to now unless a bill is recorded. Read `cost` of 0 as unknown and use the declared rate. Record the account id from `GET /v2/account` and refuse or alert when it changes.

## Blocks model work

**6. Nothing carries code in or results out** (known). `terminateOnExit` deletes all but a network volume, and [stopping also wipes the container disk](https://docs.runpod.io/pods/pod-lifecycle). Rules 25, 28, 29 and 30 all need this: per-item raw records, full sentences for two readers, and logs. Needed: a pinned code delivery; a result path (network volume, S3 access to it, or copy out before the end) with sizes and hashes checked **before** the pod deletes itself; saved logs (`GET /v2/pods/{id}/logs`), since [system logs are held in host memory](https://docs.runpod.io/pods/pod-lifecycle). Also: failure must be told from success, which `pod_gone` does not do (record `restarts.lastExitCode` or a result marker).

**7. Rule 32 can be passed without proof.** Probe P: a paid run was accepted on one reply that was empty, because the spec sets its own `smoke_limits` (`empty: 1000000000`), and on a smoke launch that had been closed at once as too dear. The gate file is tied to its launch only by being newer. And `kind: smoke` avoids the rule: 8 GPUs, 60 minutes, 50 USD was accepted as smoke.
Fix: limits live in the config file, default 0; the gate result names the launch id and the replies' SHA-256; the smoke must have ended well; a declared cost ceiling and GPU count for smoke; a minimum reply count.

**8. Spend is never compared with RunPod's books.** `--reconcile` is run by hand; a bill of 50 USD on a 2 USD cap raised no alert (probe Q), and a launch whose create answer was lost cannot be reconciled. Until then the hard limit rests on our estimates.
Fix: the watchman reconciles each closed launch an hour or more later and alerts above the cap. Read [`GET /v2/billing/balance`](https://docs.runpod.io/api-reference-v2/migrate-from-v1) and `spendRate.current` from [`GET /v2/account/limits`](https://docs.runpod.io/api-reference-v2/account/get-account-limits): a spend rate above our open pods' total means something else is billing, whatever our listings say.

**9. A failed ledger write after the create misreports.** Probe I: when the `create_unknown` or `create_refused` line cannot be written (disk full), the error escapes; `main` prints "refused: the spec cannot be read", exit 2, with no alert, while a pod may be running. The watchman still holds the deadline. Fix: wrap both writes like the `created` write, always look for the pod, alert, exit 3.

**10. Rule 24 is not joined up.** Nothing in the loop's stop order writes `STOP_ALL`; the effect waits up to five minutes; and there is no "confirmed at zero" line. Fix: one `rp_stop.py` that writes the file, runs a pass at once and prints the count left, called from the same place that stops Lambda.

## Minor

11. Status `ERROR` is kept until the deadline (probe O). End it like `EXITED`.
12. Any name starting `shimmer-rp-` is ended, so a pod the owner names `shimmer-rp-notebook` is lost (probe J). As designed, and other near names are safe, but tell him; or end an unknown one only when the full name pattern matches.
13. If the recorded pod is missing from one listing while a second pod with its name shows, both launch and pods end as `duplicate` (probe L). Safe for money, loses the run.
14. The spec check does not look for secrets in `command`, nor check `ports`, `min_cuda` or `data_center` (probe W). A network volume without `data_center` may be refused: [the volume must be in the pod's data center](https://docs.runpod.io/api-reference-v2/pods/create-a-pod).
15. Rule 27: three open at once is enforced; "waves 60 s apart" is not, and the owner's own pods are not counted.
16. `create` does not check that the deadline is still ahead after the intent (probe X). RunPod answers 400 to a past `stopAt`, so nothing is lost.
17. A torn last ledger line refuses everything for good, with no repair command. An enormous whole number in the limits file raises `OverflowError` (probe Z).
18. The 42 proofs are not in the verify gate and no file is committed (known).

## What held

Two or four launches at once with room for one: one pod. The same id four times: one pod. A lost create: found by name; or cap held, and a late pod caught, even after its launch was closed. A delete that says yes while the pod stays: "unconfirmed", alert, launch kept open. Clock set back five hours: launches refused, pod ended once the clock was right. Limit lowered mid-run: pods ended or launches refused. Pages, HTML and cut-off answers: never taken as empty. Key: read without being run, and no route found that prints it; redirects are refused, so it is not sent elsewhere.

## Documentation check (read today)

| Claim | Result |
|---|---|
| v1 retired, v2 is the target | **Right.** "[REST API v1 is deprecated and no longer available](https://docs.runpod.io/api-reference-v2/overview)". The [migration guide](https://docs.runpod.io/api-reference-v2/migrate-from-v1) gives 15 November 2026 |
| Endpoints, `pods`/`pagination`/`cost` fields, 201/202/204 | Right, for pods, [list](https://docs.runpod.io/api-reference-v2/pods/list-pods), [terminate](https://docs.runpod.io/api-reference-v2/pods/terminate-a-pod), volumes, queued pods, serverless, clusters. `price.secure` is for one GPU; `cost` is the whole pod's compute rate, without disk |
| `entrypoint`, `cmd`, `stopAt`, `restarts` in create | Right ([create](https://docs.runpod.io/api-reference-v2/pods/create-a-pod)) |
| Pod ends itself | Right: NEVER with `terminateOnExit` deletes it on any exit; `stopAt` stops within about 90 seconds, **but not a locked pod** ([lifecycle](https://docs.runpod.io/pods/pod-lifecycle)). `stopAt` only stops, never deletes |
| Network volumes only on Secure Cloud | Right ([network volumes](https://docs.runpod.io/storage/network-volumes)); the tools ask for SECURE always |
| A stopped pod bills nothing without a volume disk | Right: container disk not charged, volume disk 0.20 USD per GB a month, network volume keeps billing ([pricing](https://docs.runpod.io/pods/pricing)). Not stated: whether a pod with no `mounts` gets a volume disk by default. Check `mounts` on the smoke pod |
| Auto-pay off makes the credit a hard stop | Right, with a limit: at 0 USD pods without a network volume are deleted; with one they are only stopped and storage goes on billing ([billing](https://docs.runpod.io/accounts-billing/billing)) |
| vLLM 0.33.0 image digest | Right on Docker Hub; 9.7 GB compressed, so pull time must fit in `minutes` |

## Rules check

| Rule | State |
|---|---|
| 24 stop at once | Partly: findings 1 and 10 |
| 25 nothing heavy on the laptop | Tools are light. Where weights are fetched and scoring runs is not yet decided |
| 28 log, metric, trace | Watchman has a trace; runs have no logs or item records yet (6) |
| 29, 30 sentences kept and read twice | Nothing keeps outputs yet (6) |
| 31 justified abstention | Not touched by these tools; needs the same saved outputs |
| 32 smoke before paid | Built, can be passed without proof (7) |

## Order to a first smoke pod

1. Fix 1 to 5, each with a proof; register the proofs; commit.
2. Owner: spend limit, account credit with auto-pay off, restricted key, yes.
3. Switch on; one dry pass on the real account; register the task; wait for an "ok" heartbeat and confirm that the independent check sees it.
4. Smoke A: cheapest GPU, sleeps 5 minutes, ends itself. Smoke B: ended by the watchman. Smoke C: **watchman task off**, the command outlives `minutes`, so `timeout` is proved alone. Watch by hand; compare the bill the next hour.

## Recheck (10 December 2026, evening)

**Verdict: GO for a first smoke pod, once the watchdog block is corrected (R1). Findings 1 to 5 and 7 to 11 are fixed, 10 with a remainder (R2). Still NO-GO for model work: finding 6 is unbuilt, and R2 to R4 should be closed first.**

Run: `runpod_checks.py`, 74 proofs, 0 bad, exit 0; my own second set (`probes2.py`, `wdprobe.py`, same scratch folder), fake API only.

| Finding | Tried again | Result |
|---|---|---|
| 1 switch or limits file blinds it | The real transport code with a fake socket; file absent, broken, switch off | Fixed: DELETE goes out, POST is refused, the stop tool works |
| 2 unreadable list | HTML, 503, 429, no page mark, a nameless pod, an owner pod with no cost | Fixed: the overdue pod is ended by id, the launch stays open, an alert |
| 3 missing or cut ledger | Absent, empty, cut, both files absent, cut during a create | Fixed. Left: ledger cut with its mark gone, or an older pair restored from backup, reads as whole |
| 4 dead watchman | Old, not ok or unreadable heartbeat; refused replace | Fixed in code; stands only when the watchdog calls it (R1) |
| 5 silent overrun, undercount | 9 hours late, gone after 10 hours, cost 0, other account | Fixed: each alerts and counts the worst case |
| 7 rule 32 | Empty replies, own limits, 8 GPU "smoke" | Fixed. Left: R4 |
| 8 RunPod's books | Late, zero and large bills, unexplained spend | Fixed. Left: R3 |
| 9 hidden pod on a failed write | All three lines | Fixed |
| 10 stop order | Stuck pod, broken ledger | Fixed, except R2; and no stop step runs it yet |
| 11 ERROR status | One probe | Fixed |

### Judgement A: any watchman run contacts RunPod, its dry run included

**Harmless, and stated clearly enough, with one line to add.** Probe: the dry run sent GET only, under a stop order and an unreadable list too; it wrote no file and no alert. Without a key it stops before any contact. The design says it outright; the script's usage says "reads RunPod". But the dry runs of the launch, close and stop tools say "RunPod not contacted", so a reader will expect the same here. Add to the script's docstring: "Unlike the other tools' dry runs, this one contacts RunPod whenever a key exists, even with launches_enabled false."

### Judgement B: the watchdog block

**Right to add, but not as written: it turns the main gate red (R1).** With that one change, today's state gives no false alert: I ran the block against the real records folder: "idle", no alert. It stays idle with the ledger opened, and with an old heartbeat, as long as no launch is open. Add it in the same commit as `tools/runpod/`; alone, the import fails and alerts every hour.

Two actions would start a repeating false alert before any launch exists (hourly at most):
- running `rp_reaper.py --execute` by hand before the ledger is opened (it leaves a heartbeat that is not ok);
- running `rp_stop.py --execute` with no key or ledger, which the design asks of every stop order **first**. It also prints "NOT confirmed" and delays the Lambda stop. Until `rp_ledger.py` has been run, the lead's stop step should leave it out, or `rp_stop.py` should answer "never opened, nothing to stop" when there is no ledger, mark, heartbeat or key.

### New findings

**R1 (before the smoke pod; before the block is added). The block breaks a gate check.** `launch_chain_checks.observe_watchdog_starts_nothing` runs the whole watchdog and requires that no process is started. `rp_watch.check()` builds `core.Ctx()`, which starts git to find the records folder. Run: without the block (0, ...) PASS; with it (1, ...) FAIL. It would also read the real records inside a fixture. Fix, tried, PASS: `rp_watch.check(rp_watch.core.Ctx(private=mc.PRIVATE))`.

**R2 (before model work). `rp_stop.py` can say "confirmed at zero" when it is not.** (a) With a key of another account the list is empty: exit 0, although the pass inside it found `wrong_account`. (b) With a create under way, zero is reported while the launch is open; the pod then appears. The watchman ends it on its next pass, if it runs. (c) A queued pod is alerted but the line still says zero. Fix: say zero only when the pass status is "ok", no launch is open, and two listings agree.

**R3 (before model work). A partly posted bill is accepted for good.** Two hours after the close any bill of at least half our figure is recorded and never read again (probe: 2.10 against our 4.00; a later bill of 50 was refused). The limit can be undercounted by up to half of each launch. Fix: before 24 hours accept only a bill of 90 percent or more; read once more after 24 hours.

**R4 (before model work). "Ended well" does not mean it worked.** A smoke pod killed by its time limit, or crashed at once, closes as `pod_gone`, which counts as ended well. The replies gate still has to pass, so this is a weak point, not a hole. RESULT.json in the finding 6 design closes it.

Minor: with the list and the ledger both unreadable, STOP_ALL ends nothing (alerted); other pods of the owner alert as "something else is billing" every hour; `config/runpod_limits.json` must be in the same commit as the tools; 12 to 17 stay open, none blocking.
