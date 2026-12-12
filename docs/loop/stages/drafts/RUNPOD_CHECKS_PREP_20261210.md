# RunPod: the clean install and the full code check, ready to start (10 December 2026)

Preparation only. RunPod not called, nothing spent, nothing committed. Code: `tools/runpod_jobs/`. Route: the one without a volume (`RUNPOD_MODEL_TRIAL_20261210.md`), which has itself never run on RunPod yet.

## 1. The two runs

| | Full code check (#332) | Clean install (#155, #211) |
|---|---|---|
| What it does | Copies the public v0.9-preview (a53cd941), installs its packages, runs all 637 checks | Follows `docs/GUIDE_EN.md` word for word, then one worked case with the models |
| Needs a GPU | No, but this route rents nothing else | Yes, 24 GB, for the worked case only |
| RAM and disk | 10 GB RAM for two copies of the gate at once, 20 for four; about 15 GB disk (estimate) | 16 to 20 GB RAM; about 35 GB disk (estimate). Both ask for 60 GB |
| Time | 30 to 45 minutes (estimate; the gate alone took 51 on the A10, one check at a time) | 45 to 60 minutes (estimate) |
| Card | cheapest in stock at 0.90 USD an hour or less, the L4 too | the same list, without the L4 |
| Expected cost | 0.15 (A5000) to 0.65 USD (RTX 4090) | 0.20 to 0.85 USD |
| Worst cost, 60 minutes | 0.32 (A5000), 0.67 (A40), 0.78 (A6000, L4), 1.01 USD (RTX 4090) | the same |

Both together: expected about 0.9 USD on an A40, worst 2.02 USD. No monthly cost.

## 2. What counts as a pass

**Full code check.** Every check gave a result, and every failure is a known one. The report has three separate lists: known failures (the eleven of every rented gate, plus 505), missing package (named), and new. One new failure or one missing package is NOT PASSED. Each of those is run again alone, so that a check that fails only beside others shows. A failure is called known by its number only, so a known check that fails for a new reason still reads as known.

**Clean install.** All 19 steps pass. If any step had to be done differently from the guide, the result says "PASSED, but not by the guide's words alone". From reading the guide this is already certain, so a plain PASSED is not possible before the guide is corrected.

## 3. What the guide gets wrong (recorded, not changed)

1. **`./shimmer.sh` will not start on Linux:** the file is not marked as a program in the repository (mode 100644). Certain.
2. The check's command is given in Windows form only (`py -3.12`, backslash).
3. `python scripts/preflight.py` uses a different Python from the one the guide just installed into; it will probably report packages as missing.
4. It does not say where to get the copy, nor that git is needed.
5. It does not say which model files, how large, or how to get them.
6. The launcher may ask "Continue to the menu anyway?"; the guide does not mention it.

Items 1, 2, 3 and 6 are checked on the machine.

## 4. What cannot be tested this way

Everything Windows (`start_shimmer.bat`, the starter window, `py`), clicking in a browser, the demo, the Cloud choice, a Sensitive run, negotiation rounds, macOS, an 8 GB card, and whether a person finds the guide easy. #155 asks for the final tree; this runs the tag, so #155 stays open until the last version. The README's way of starting the review desk is included.

## 5. What the owner decides

1. **Yes to each run.**
2. **The money ceiling.** RunPod launches may hold 5 USD together for the first trial. The three empty pods count at 3.00 until their bill is read (real cost about 0.36), so 2.00 is left, and the model trial needs 1.06 to 3.36 of it. Recommended: read the bill first; if the model trial runs on a dear card, allow 7 USD.
3. **The clean install's time.** Recommended: raise the one-hour limit for this run to 90 minutes (`smoke_max_minutes`, worst case 0.97 USD on an A40). Setting up takes about 25 minutes, leaving about 15 for the review at 60 minutes; the same case took 20 minutes on Lambda. At 60 the review may read "not finished", and the install steps are still measured.

## 6. Steps

Commit `tools/runpod/` and `tools/runpod_jobs/` first. The watchman ok, `launches_enabled` true, the laptop awake.

```
W=output/runpod_work/checks
py -3.12 -X utf8 tools/runpod_jobs/rp_jobs.py pack --work $W --commit HEAD                  (prints the workload SHA)

py -3.12 -X utf8 tools/runpod_jobs/rp_jobs.py pick gate --work $W --workload SHA --launch-id check-gate-1
py -3.12 -X utf8 tools/runpod/rp_launch.py $W/check-gate-1.json --execute
py -3.12 -X utf8 tools/runpod/rp_door.py check-gate-1 --execute                          (at once, in the background)
py -3.12 -X utf8 tools/runpod_jobs/rp_jobs.py report check-gate-1

py -3.12 -X utf8 tools/runpod_jobs/rp_jobs.py pick install --work $W --workload SHA --launch-id check-install-1      (with 90 minutes allowed: --minutes 90)
py -3.12 -X utf8 tools/runpod/rp_launch.py $W/check-install-1.json --execute
py -3.12 -X utf8 tools/runpod/rp_door.py check-install-1 --execute                       (at once, in the background)
py -3.12 -X utf8 tools/runpod_jobs/rp_jobs.py report check-install-1
```

Refused for stock: pick again with a new launch id. The two are independent; start with the code check (no model, so the fewest unknowns).

## 7. Uncertain

- The gate is run in parts, through its own `--checks` option, to fit the hour. Earlier rented gates ran it whole. A check that leans on another running before it could differ; the run-again list would show it.
- Earlier gates had our model files, an A10 and the full private history. Here there are none of the first and last, so some new failures may be about that; the report says so where the text shows it.
- The worked case uses the base models and ended incomplete on Lambda in an older version. A review that ends badly is a finding about the review, and the install then reads NOT PASSED with every install step shown as passed.
- Package and model download speed on the pod.
