# Review: the RunPod door and the model trial (10 December 2026)

Independent, read-only. RunPod not called. Reviewed (md5): pod_door 12366679, rp_door 268ddc43, rp_launch d41adad9, rp_model a0a5aede, pod_model 27bfd4a1, rp_api c46495f1 (its change was committed as b2a4d4b2 during the review).

## Verdict

- **Two-document smoke: GO.**
- **14-document run: GO after findings 1 and 2** (a few lines each). Finding 1 changes `pod_door.py`, so fix it and pack again **before** the smoke; otherwise the run no longer matches the smoke's workload and a second smoke must be paid for.

## Findings

**1. A good 14-document run can be lost although the machine's paid time is not over.** `pod_door.may_close` ends the pod 600 s after the work, even when the deadline is far off (expected 110 of 150 minutes, so about 25 paid-for minutes go unused). Only `rp_door.py` fetches, and nothing restarts it. This laptop is known to kill background processes when memory is low. If that happens unnoticed for ten minutes at the end, RESULT.json is never fetched and up to 2.35 USD of work counts as failed, even with every document's evidence already here.
Fix: once the work has ended, close only on `/done`; the pod's `timeout` and `stopAt` still end it at the deadline, inside the cap. Change the proof `door_waits_a_declared_time_and_then_the_pod_ends` to match, and have the lead check that `rp_door.py` is alive at each wake.

**2. The 5 USD for the whole trial is not held at the launch of a paid run.** Only `rp_model.py`, when it writes the spec, counts every launch. `rp_launch.py` applies the ceiling to smoke launches alone. Probe: smoke holding 2.00, ceiling 5.00, paid spec with cap 4.90: `local_problems` raised only the missing smoke record, nothing about the ceiling. Two run specs picked one after the other, or one picked before another launch, would both start, up to the 40 USD limit.
Fix: while the trial lasts, call `rp_model.trial_problem`'s sum (all `core.counted`) in `rp_launch.local_problems` for both kinds. (`rp_model` imports `rp_launch`, so move the sum to `rp_core`.)

**3. Small: a good smoke can fail to count.** If the watchman's pass falls in the moment RunPod shows the finished pod as EXITED, it closes the launch as `exited`, and `ended_well` accepts only `closed` and `pod_gone`. Probe: result whole, smoke refused. A second smoke costs 0.32 to 1.01 USD. The window is seconds in 300; the earlier pods all closed as `pod_gone` or by the stop. Old code, now with money on it.
Fix: accept `exited` in `ended_well`; the result check still decides.

Nothing else found would hurt.

## The four questions

**1. Strangers.** None of the attempts worked. Against the real door, started by its real launch command on 127.0.0.1: no token, wrong token, its hash, odd methods, junk, an over-long address, negative length, chunked bodies, path tricks, with 400 half-open connections held throughout. The full run still went through (send, a connection cut mid-upload, work, collect, exit 0). Without the token nothing is read into memory or written to disk. HEAD and malformed calls get Python's standard error page instead of the "same empty 404"; it tells nothing of ours. Someone who knows the random pod id could still hold open many connections and slow the machine; they cannot extend its life. The token was in no file but its own, not in the pod's output, command, environment, address or ledger; no RunPod key goes near the pod. The private backup holds pod ids and file hashes, not the token.

**2. False "done", lost runs, the end.** No false success found: launch id, workload, exit code, record count and every file's hash are all checked, again at each reading. Wrong bytes, a missing file, too few records and a missing RESULT.json all read as failed. Lost calls resume. The machine ends by `timeout`, `stopAt` and the watchman independently; the earlier live pods ended that way. The upload is 147 MB and must finish in 15 minutes, so it needs about 1.3 Mbit/s: pause the running backup for it. The laptop never sleeps on mains, after two hours on battery: keep it plugged in.

**3. Money.** Right apart from finding 2. The waiting is inside the cap; the cap covers 7 minutes past the deadline; a card dearer than its spec is ended at once (0.1 percent over is enough) and an unknown rate counts at the declared one.

**4. Trust in the pod.** Outside names, absolute paths, drive letters, Windows device names and colons were all refused. `result.json` in small letters is let through and on Windows is the same file as RESULT.json; harmless, since the checks read it again.

## Also run

- The real package (commit 9f9b820c, the 14 documents, the adapters) packs and unpacks. The launch command is 5.1 KB.
- Lambda's recorded replies, read by `pod_model.replies`, pass the smoke gate: 4 of 4, and 28 of 28. All 28 arms passed integrity there.
- The 20 door proofs pass and fail as they should.

## Not checked

RunPod's proxy itself (whether it keeps our header, passes a 4 MB PUT, shows an odd page while starting); the image and the environment build on a Linux machine with a card; `timeout` around the door (probes ran on Windows); real speeds; whether RunPod's reported rate equals the catalogue's to the last digit (if it is higher, the pod is ended within seconds). The smoke is what tests these.
