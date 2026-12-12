# RunPod tools: second independent review (10 December 2026)

**1. First smoke pods, no volume: GO, after S1 to S3 (one settings change, one commit, a corrected test plan). No code fault found that blocks them.**
**2. Code in, results out: sound in design, NO-GO for model work until M1 to M3 are fixed. A trial of the path with a trivial workload may go first.**

Read: all of `tools/runpod/` as in the working tree, the limits file, the watchdog block, `smoke_gate.py`, `backup_records.py`, the earlier review, the design, RULES 24 to 32, and RunPod's public documentation of today. Run: `runpod_checks.py` (109 proofs, 0 bad) and ten probes against its fake, in
`<USER_HOME>\AppData\Local\Temp\claude\s\625522313144\scratchpad\review2\probes.py`. RunPod itself was not contacted.

## Before the first smoke pod

**S1. Three smoke pods may promise 15 USD, not 5.** `smoke_max_usd` is checked per launch. Probe `three_smokes`: three launches of 5 USD each were all accepted, 15.00 promised.
Fix: set `hard_limit_usd` to 5 for the trial (it counts all launches together and is already enforced), and give each pod a cap of about 1 USD. Back to 40 afterwards.

**S2. The three tests as planned do not prove what they claim.** `stopAt` is launch time plus `minutes`; the pod's `timeout` is container start plus `minutes`, so it is always later. RunPod's own stop therefore comes first, within about 90 seconds by its documentation, and the watchman looks only every five minutes.
- Test B (ended by the watchman): letting the deadline pass tests `stopAt`. Instead create the `STOP_ALL` file while the pod runs and wait for the scheduled pass; then remove the file, or every later launch is refused.
- Test C (watchman off, "timeout alone"): it proves `stopAt` alone, which is still worth having. Expect an EXITED pod that stays listed: `stopAt` only stops. End it with `rp_close.py`.
- `timeout`: prove it in test A, with the command `timeout 300 sleep 3600`, since a time-out is just an exit followed by `terminateOnExit`.
- Test A can look good when it failed: an image whose `timeout` has no `--kill-after` (Alpine, BusyBox) exits at once and the pod deletes itself. Use a Debian or Ubuntu image by digest, and count A as passed only if the pod was seen RUNNING for about five minutes.
- Test C: turn the task off after the launch (it is refused otherwise); turn it on again after. Alerts during C are expected.

**S3. Commit before launching.** Tracked `rp_launch.py` now imports `rp_work.py` and `rp_s3.py`, which are untracked, and the watchman runs from this same working tree. A half-saved edit or a branch change stops it while a pod runs (noticed after about 15 minutes).

Also, before `launches_enabled` goes true: the dry watchman pass must print `"ours": 0`. Anything else is a pod the first real pass would delete. Keep the laptop awake and someone watching: while it sleeps, only the pod's own untried limits hold.

### Question by question

| Risk | Finding |
|---|---|
| Overspend | S1. Otherwise held: the cap counts until the bill is read, one create only. The 40 USD is our own limit, not RunPod's: with the laptop off and the pod's limits failing, only account credit stops spend |
| Runs unseen | Not found. Lost creates, odd listings and failed ledger writes are all alerted or ended. The remaining case is laptop off plus `stopAt` failing. Hourly alerts about the owner's own pods, volumes and spend rate (by design) can bury a real one: after the first pass, record what is normal |
| Ends someone else's pod | Only one whose name starts `shimmer-rp-` (probe: `shimmer-rp-notebook` was deleted; earlier finding 12). Small fix: for a pod with no ledger entry, require the full name pattern |
| Leaks the key | No route found on the smoke path. The API key can delete the owner's pods; only this code holds it back |
| False "zero" | Not found. It can refuse a true zero: for ten minutes after a launch whose pod already ended by itself it says "NOT confirmed". Right side to err on. "Zero" covers pods; a declared volume goes on billing |
| False "finished" | Bare smoke pods claim nothing. For work: M1, M2 |
| Counts the owner's other work | **Yes, in one case (S4)** |

**S4 (fix soon; does not block).** When a create's answer is lost and no pod is found, the bill read a day later is everything the account spent on pods our ledger does not know, the owner's included. Probe `owners_bill_counted`: 60 USD of his work was booked to Shimmer, the 40 USD limit read as spent, new launches refused and a healthy pod of ours was ended. Fix: do not call `billed_elsewhere`; keep the launch at its cap, and alert.

## Before model work

**M1. Results can be lost silently and the run still reads "ended well".** `pod_entry.py` merges the work's error output with its normal output. A progress bar (vLLM shows one by default) writes without a line end, so the next `SHIMMER_ITEM` no longer starts its line; it goes to `run.log` as ordinary text. Probe `tqdm_swallow`, real subprocess: 10 items printed, **2 kept, 0 bad, exit 0, "ended well"**.
Fix: send error output to its own file (`err.log`), and count a line holding `SHIMMER_ITEM ` anywhere but at its start as a bad item.

**M2. A run that did 1 of 600 items "ended well".** At least one item is the only test (probe `silent_short`).
Fix: an `items_expected` field in the launch spec, kept in the intent line, and `result_problem` requires exactly that count. It also closes M1's silence.

**M3. Results do not belong in `docs/loop/private/runpod/results/`.** Reasons, in order:
- Full answers may hold negotiation and held-out texts. `config/backup_extra_roots.json` says negotiation texts never go to git; this folder is pushed, and git history keeps it. The backup's refusal looks at `roles/` paths only, so it would not catch this.
- The lead reads this folder freely; result access follows the roles.
- The git backup leaves out files over 50 MB and holds back any with a name or key hit, so a large result would look backed up when it is not.
- Its key scan does not know RunPod's key forms (`rpa_`, `rps_`), and `run.log` holds whatever the work prints.

Fix: change `rp_work.home` to a folder under a root already declared backup-only, not git: `shimmer-roles\_xfer\runpod_results\` fits today; confirm the role rules agree. Ledger, package lists and the count-only smoke record stay where they are. Until then fetch only public or development items.

### Smaller, same pass

- **M4.** One output file with a space, `+` or an odd character makes the whole run unfetchable: "RESULT.json cannot be used" (probe `odd_name`). Have `pod_entry.py` treat such a name as a failed run and still list the other files.
- **M5.** `--input` refuses three folders only. Files under `shimmer-roles` (roles B, V, R, C, `_seckin`) and anything named `answer_key` pass (probe `sources`). Refuse what `backup_extra_roots.json` excludes.
- **M6.** RunPod does not say whether a deleted pod answers 404 or 200 with TERMINATED. If the latter, a finished launch never closes: probe `gone_200`, 30 hours, status "ok", no alert, 30 USD counted on a 2 USD cap, until the limit reads as spent. Accept TERMINATED as gone.
- **M7.** A download broken off in the middle is not resumed; run `fetch` again. RunPod suggests ten tries on 502; we make two.

### What holds

The hash chain (spec, list, each file, `pod_entry.py`), a used launch id refused on the volume, RESULT.json last and with sizes and hashes, only declared volumes used, secrets kept out of the work's environment, a missing RESULT.json never read as success.

## To try on a real pod first

On the bare pods: A to C as corrected; the bill against our figure after two hours; what `GET /v2/pods/{id}` says of a deleted pod (M6); whether a pod without mounts has a volume disk; whether the key's scopes make every listing readable.

Then one volume pod on the cheapest GPU, a trivial script, no model:
1. `send`: signature accepted, read back equal.
2. The vLLM image has GNU `timeout`, `sh`, `sha256sum`, `python3`; mount path right; pull time fits `minutes`.
3. Ten items with a progress bar running (M1), one 600 MB output, `fetch`: how soon and how fast. RunPod says it computes checksums for files a pod wrote, which may exceed our 60 second wait.
4. A run that overruns: stopped three minutes before the deadline, RESULT.json says 124.
5. A run killed by force: no RESULT.json, partial files fetched, launch not "ended well".
6. After each, the pod is gone and the volume's files are still there.

## Claims checked in RunPod's documentation

Right: create, list, billing, balance and spend-rate fields as `rp_api.py` uses them; `price.secure` is per GPU; `stopAt` and `terminateOnExit`; 202 only when a queue is asked for, which we never do; all 15 S3 data centers, upper-case region, 500 MB per put, one hour clock tolerance. [Create](https://docs.runpod.io/api-reference-v2/pods/create-a-pod.md), [lifecycle](https://docs.runpod.io/pods/pod-lifecycle.md), [S3](https://docs.runpod.io/storage/s3-api.md). Not stated there: any grace period or signal at `stopAt` or DELETE; what a deleted pod answers; when a pod's file becomes visible through S3.

## Not checked

Anything against the real account: key, scopes, credit, auto-pay, what else runs there. Whether the watchman task is registered or runs under `pythonw`. Linux-only parts of `pod_entry.py` (signals, alarm, process groups) were read, not run. Earlier findings 12 to 17 were not worked through again beyond 12; none seen blocks a smoke pod.
