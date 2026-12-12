# RunPod tools: design and first build (10 December 2026)

Stage 4 of RETIRED_MECHANISMS_CUT_PLAN_20261210.md. Built under `tools/runpod/`, with `config/runpod_limits.json`.
Nothing has contacted RunPod; no task is registered; nothing is committed. RunPod's REST v1 is gone, so everything
is written for v2, from the documentation pages listed in `rp_api.py`. No real answer has been seen yet. Findings 1 to 5 and 7 to 10 of
RUNPOD_TOOLS_REVIEW_20261210.md are fixed, and so are R2 to R4; finding 6 is built, see "Code in, results out" below.

## Parts

| File | What it does |
|---|---|
| `rp_reaper.py` | The watchman. Every 5 minutes: lists pods, terminates ours that should not run, confirms by listing again, flags leftovers, leaves one trace line and a heartbeat |
| `rp_core.py` | Limits read at every call, the key loader, the ledger and the spend view |
| `rp_launch.py` | Starts one pod, once. Dry run unless `--execute` |
| `rp_close.py` | Terminates and confirms by listing again; `--reconcile` records RunPod's billed figure |
| `rp_api.py` | The API calls; any answer other than the documented one is "unreadable" |
| `rp_stop.py` | The stop order: ends all of ours now, exit 0 only at a confirmed zero |
| `rp_ledger.py` | Opens the ledger, once; until then every launch is refused |
| `rp_smoke.py` | Writes the smoke record a paid run needs |
| `rp_work.py` | Sends a code package to the volume; fetches and checks a launch's results |
| `rp_s3.py` | Put and get on one network volume, through RunPod's S3 API |
| `pod_entry.py` | What a working pod runs: checks the package, runs the work, keeps each item's record, writes RESULT.json last |
| `rp_watch.py` | Notices a dead watchman; called by another task |
| `runpod_checks.py` | 124 proofs against a fake RunPod, network and processes blocked; each also fails with its guard off |
| `Dockerfile.plan` | Plan only |

Records: `docs/loop/private/runpod/` (ledger, heartbeat, trace, and the `STOP_ALL` stop file for RULES rule 24).
They are made by the first pass.

## Decisions

- **Terminate or alert.** Ours (name prefix `shimmer-rp-`, or id in the ledger): terminated when there is no ledger
  entry, when past deadline or cost cap, closed, exited, a second pod of one launch, the limit is spent, or a stop is
  ordered. Anything else on the account: alerted, never touched. It may be the owner's own work, and a termination
  cannot be undone.
- **Ending never asks the limits file.** `launches_enabled` (was `api_enabled`) and the limits govern starting only, so
  `false` is not an emergency stop; `rp_stop.py` is. The watchman therefore contacts RunPod whenever it is run and a
  key exists, its dry run included.
- **Unreadable pod list:** the overdue pods the ledger names by id are ended blind, with an alert, and stay open in the
  ledger. Launches are refused until a good pass.
- **Missing, cut or unreadable ledger:** every launch is refused; only the deadlines in pod names (and a stop) end pods.
- **Deadlines that do not need the laptop.** The watchman runs only while the laptop is awake. So the pod's command
  runs under `timeout` with restarts NEVER and terminateOnExit (the pod deletes itself), and RunPod's `stopAt` is set
  to the deadline. `timeout` starts only with the container, so a pod stuck before that has `stopAt` and the watchman.
- **No persistent pod disk is ever asked for,** so a pod that only stops should bill nothing (container disk is free
  while stopped, per the pricing page).
- **Spend.** A launch must fit its own cap at the highest declared price to its deadline plus 7 minutes. The cap (or
  our clock figure, if more) counts until RunPod's bill is read, two hours after the close or later; the watchman
  reads it (on the first day only a bill of 90 percent of our figure or more is taken; it is read once more after a
  day, and the larger holds). It also alerts when the account spends more per hour than our own pods explain. Network volumes count only when declared in the limits file; an
  undeclared one refuses launches.
- **A create with no clear answer is never repeated** (RunPod documents no idempotency key). The pod is looked for by
  name; otherwise the cap stays reserved until the launch is closed.

## What the first real trial needs

From the owner:
1. His total limit in USD, `hard_limit_usd`, and his ceiling for one smoke run, `smoke_max_usd` (both 0 now, which
   refuses everything).
2. A RunPod account with credit, and his choice on auto-pay. Auto-pay off makes the credit a second hard stop.
3. An API key as `RUNPOD_API_KEY` in his config outside the repository. Scopes used: pods read and write; volumes,
   serverless, clusters, catalog, billing and account read. For model work also an S3 key (a separate pair), as `RUNPOD_S3_ACCESS_KEY` and
   `RUNPOD_S3_SECRET_KEY` in the same file, and a network volume in a data center with the S3 API, declared in the
   limits file.
4. His yes to the first trial.

From the lead, in this order:
1. Gate checks registered; commit; the watchdog change below; `rp_ledger.py --spent-so-far 0 --execute`.
2. One dry watchman pass (reads only) against the real account: the first test of our
   reading of the API.
3. Register the watchman task, and wait for an "ok" heartbeat:

```
$a = New-ScheduledTaskAction -Execute "<pythonw 3.12>" -Argument '-X utf8 "<main checkout>\tools\runpod\rp_reaper.py" --execute'
$t = New-ScheduledTaskTrigger -Once -At (Get-Date) -RepetitionInterval (New-TimeSpan -Minutes 5)
$s = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -MultipleInstances IgnoreNew -StartWhenAvailable -ExecutionTimeLimit (New-TimeSpan -Minutes 4)
Register-ScheduledTask -TaskName ShimmerRunpodReaper -Action $a -Trigger $t -Settings $s -RunLevel Limited
```

4. A smoke launch: the cheapest GPU, a few minutes, a command that only sleeps. Let one pod end by itself and have
   the watchman end another, and a third with the watchman task off so `timeout` is proved alone. `launches_enabled`
   goes true here. Only then model work.

### The watchdog change (lead; mechanism_watchdog.py was not edited)

The live task is ShimmerMechanismWatchdog, every 15 minutes. In `tools/loop/mechanism_watchdog.py` `main`, beside the
`promise_watch` block, and `runpod=runpod` in the closing `mc.trace` call:

```
    try:
        sys.path.append(str(Path(__file__).resolve().parents[1] / 'runpod'))
        import rp_watch
        runpod = rp_watch.check()['result']
    except Exception as exc:  # noqa: BLE001 - the watchdog's own line is still written
        runpod = 'error %s' % type(exc).__name__
        mc.alert('runpod:watch', 'The RunPod watchman could not be checked (%s).' % type(exc).__name__)
```

### The stop order (lead)

A stop order in the sense of RULES rule 24 runs `rp_stop.py --execute` first. No code stops Lambda on an order today
(the RULES table marks rule 24 as not enforced), so there is no shared place to call it from; it belongs in the lead's
stop step. STOP_ALL is taken away by hand when the order is lifted.

## Code in, results out (finding 6: built, tried only against the fake)

One small network volume, reached from the laptop through RunPod's [S3 API](https://docs.runpod.io/storage/s3-api).
It works with no pod running, so nothing bills but the disk (0.07 USD per GB a month), and it outlives a pod that
deletes itself.

1. **In.** `rp_work.py send --commit C --path P ... [--input NAME=FILE ...] --volume ID --data-center DC --execute`
   packs the files as committed (line endings included), refuses answer keys, private records and anything that looks
   like an API key, uploads, reads back, and prints the `workload_sha256` for the spec. That hash stands for the
   code, the inputs and `pod_entry.py`. Smoke and paid run use the same package; only `command` and `minutes` differ.
2. **The launch** with a `network_volume` is refused unless that package was sent to that volume. A paid run must have
   a volume; a bare smoke pod need not.
3. **On the pod,** the command checks the SHA-256 of `pod_entry.py` and runs it. It refuses on any mismatch, runs the
   work in the unpacked folder, and stops it three minutes before the deadline.
4. **What the work must do:** print each item, as it finishes, as one line `SHIMMER_ITEM {json}`. For the smoke run
   the json is in smoke_gate.py's reply form (`text`, `ok`, `output_tokens`, `max_new_tokens`), with any other fields
   beside it. Other output goes to `run.log`, error output to `err.log`; files it puts under `$SHIMMER_OUT` are kept
   too. The spec's `items_expected` is the exact number of items: fewer, more, an unreadable one, or the mark anywhere
   but at a line's start, and the run does not count as done. Nor does one with a file name the laptop cannot write. It must not leave a background process holding its
   output open: the run then lasts until its time is up.
5. **Out.** `rp_work.py fetch LAUNCH_ID --execute`, checked by size and hash, to `external/s05/RUNPOD_RESULTS/` of the
   main checkout (outside git and the git backup). "Ended well" needs RESULT.json with exit code 0, the expected
   items and every file whole. With `"restricted": true` in the spec (held or negotiation work) the tool prints ids and
   counts only; who may open the files is the role rules' business.

On the volume: `packages/<workload>/` and `jobs/<launch id>/out/`. Nothing there is ever deleted by these tools. Only
a declared volume is used. A package is at most 64 MiB; weights and adapters come to the volume by a first work run
that fetches them to `$SHIMMER_VOLUME` (its own cheap pod), never from the laptop.

To learn in the trial: whether the S3 API takes our signatures (checked against AWS's published example only) and
shows a file as soon as the pod wrote it; whether the image has `sh`, `sha256sum` and `python3`; whether a pod's
`stopAt` reaches the work as a signal.

## Docker image plan

The first trial needs no build: the public vLLM 0.33.0 image by digest (the version of our last sealed auxiliary
lock, so no engine change). Later, our own thin image adds only bitsandbytes 0.50.2 and vllm-bnb-plugin 0.0.3 from
the hash-pinned lock and fails its build when versions differ. Not yet known: whether the base image's torch and
transformers match our lock, its size, and where it is built (heavy work stays off the laptop, rule 25).

## Open questions

For the owner:
1. Does the RunPod account hold, or will it hold, anything besides Shimmer? The tools assume it may.
2. A watchman off the laptop as well, later? While the laptop sleeps only the pod's own limits protect.

To learn in the trial:
1. Does `stopAt` work on a pod with a network volume, and does `terminateOnExit` delete it as documented?
2. Does a pod with no `mounts` get a volume disk by default? (It would bill while stopped.)
3. Does a GPU host's driver fit the image's CUDA version (`min_cuda` in the spec)?

Known limits: for a launch without a volume, "same workload" is a declared hash only. The watchman and the
watchdog both need the laptop on and the owner logged in. A torn last ledger line needs a repair by hand. The
`smoke_max_*` and `smoke_min_replies` figures other than the dollars are proposals. Review findings 12 to 16 are open.
