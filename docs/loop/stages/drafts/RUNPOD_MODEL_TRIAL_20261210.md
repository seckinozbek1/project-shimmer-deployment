# RunPod: the first model run (10 December 2026)

Plan and code only. RunPod not called, nothing spent. Second version: the route without a volume (D-1441).

**The trial:** two pods in any data centre, on the cheapest usable card in stock at 0.90 USD an hour or less: a two-document smoke, then all 14 documents on the same card type. No volume, no monthly cost. **Worst case by card: 1.07 USD (A5000) to 3.47 USD (RTX 4090);** with the 0.36 already spent, under the 5 USD either way. The owner's yes is needed before any paid run (10 December, evening).

## 1. What the records changed

1. **RAM is already measured.** Over the 14 Lambda runs of Shimmer's arm: process peak 8.6 GB, whole machine 6.2 GB, card memory 19.6 GB (`model_telemetry.jsonl`, every two seconds). A 25 GB machine and any 24 GB card fit. (The bare model's arm was sampled for card memory only.)
2. **The vLLM image of `Dockerfile.plan` is the wrong one for this run.** The pin is torch 2.5.1 with CUDA 12.1, transformers 4.51.3, Python 3.12.3.
3. **Blackwell cards cannot run it** (RTX PRO 4000, 4500, 6000, 5090): that torch has no code for them, and RULES rule 9 forbids an engine change.
4. **bge-m3's `model.safetensors` is not at its pinned revision on the hub.** The same bytes are at revision `9a0624b8` (refs/pr/130); the SHA-256 is still the pin's. Every other model file matches the pin (large ones by hash, small ones by size), and so do, by hash, 90 packages on PyPI and torch on its own index.
5. **One package (langdetect) is on no index as pinned,** because we built its wheel. The pod installs the public source; all 69 files match the pin's hashes.

## 2. Image and machine

`python:3.12.3-slim-bookworm` by digest (48 MB). Nothing is built anywhere. Each pod builds the environment from the pin's hash-locked list and checks every installed file against the pin. Cards and floors: `config/runpod_model.json`, apart from Lambda's pin. The L4 is never picked: at about half the A10's memory speed the smoke may not end inside its hour.

## 3. The door

The pod has no disk of ours, so the package goes in and the results come out over RunPod's HTTPS proxy, `https://<pod id>-8080.proxy.runpod.net`.

| Question | Answer |
|---|---|
| Who can reach it | Anyone who knows the pod id ([RunPod](https://docs.runpod.io/pods/configuration/expose-ports): "publicly accessible"). Hence the token: without it every call gets the same empty 404 |
| Time limit of a call | 100 seconds (same page). Ours carry at most 4 MB |
| Size limit | Not documented; users report trouble [well above 100 MB](https://github.com/NVIDIA/cuopt/discussions/1379). Ours are far below |
| The token | 256 random bits, one launch, sent only in a header. Kept in one file under `%LOCALAPPDATA%\shimmer_runpod`, outside the repository and the backups, and deleted once the results are here. RunPod's proxy sees it in passing |
| What the pod holds | Only its SHA-256, as `SHIMMER_DOOR_SHA256`. So no secret is in the pod's environment, and the check that refuses secrets in a spec is **not loosened**; it now also refuses a spec that names this variable |
| What may come in | `list.json` first, whose SHA-256 is `workload_sha256`; then only the files it names, each of its size and hash, each once. Nothing else is accepted |
| What is run | `pod_entry.py` as hashed in that list, with the command the launch itself gave; nothing that comes in can name a command |
| What goes out | The plain files of this launch's results folder, looked up by name; no links, no paths |

**Time.** The pod ends itself if the upload is not complete in 15 minutes. The work's own deadline is 10 minutes before the pod's, so results can always be waited for: after the work the door stays open until the laptop says it has everything, or the pod's own deadline. `stopAt`, `timeout`, the deadline in the name and the watchman are as before.

**The laptop.** `rp_door.py LAUNCH_ID --execute` sends, then collects every 30 seconds, and can be stopped and started again. Lost calls go on where they stopped. It says done only when RESULT.json and every file it names are here and whole. If the pod is gone first, the launch has failed: keep the laptop awake and plugged in, and see at each wake that `rp_door.py` still runs.

Restricted work is refused on this route.

## 4. Cost

Worst case, at each launch's cap (smoke 60 minutes, run 150, the waiting included, 3 percent over the catalogue price so that a rounding apart does not end a good pod):

| Card | USD an hour | Smoke | Run | Both | Expected, both |
|---|---|---|---|---|---|
| RTX A5000 | 0.27 | 0.32 | 0.75 | 1.07 | 0.7 |
| RTX 3090 | 0.50 | 0.59 | 1.37 | 1.96 | 1.2 |
| A40 | 0.59 | 0.69 | 1.62 | 2.31 | 1.5 |
| RTX A6000 | 0.69 | 0.81 | 1.89 | 2.70 | 1.7 |
| L40 | 0.82 | 0.96 | 2.24 | 3.20 | 2.0 |
| RTX 4090 | 0.89 | 1.04 | 2.43 | 3.47 | 2.1 |

Expected time (estimate): smoke 35 minutes, run 110: upload 1 to 2, weights and packages 5 to 12, environment 3, documents 11 and 76 on the A10. Waiting for the last fetch is normally under a minute.

A launch counts at its cap until RunPod's bill is read. Two of the three empty pods' bills are in, so they hold 1.12 and every card fits. `rp_launch.py` holds every launch, smoke or paid, to the 5 USD. It will go on doing so after the trial, until the owner sets the next figure.

## 5. What passes, what is measured

- **Pass:** exit 0, 4 item records for the smoke (28 for the run), every arm's integrity passed, and for the smoke `rp_smoke.py` PASS. One record is one bare-model reply, two a document; it reads `ok` only if both arms of its document were good.
- **Speed:** seconds per document and arm beside Lambda's (Shimmer's arm 3,795 s, bare model 766 s over the 14).
- **RAM:** the container's own peak and limit (`ram.json`).
- **Answers:** `rp_model.py compare` sets each arm beside itself on Lambda: calls that asked the same, gave the same reply, the same label. Counts only, no score, no answer key. Differences are expected and do not fail the trial. D-389: no arm on RunPod is ever set against another arm on Lambda.

## 6. Uncertain

- The door, this image and `rp_launch.py`'s 5 KB command have never run on RunPod. The door's real server and client did run together on the laptop.
- Hub speed on the pod; this card's speed; whether RunPod's proxy passes our header and a 4 MB PUT.
- Whether the smoke's card type is in stock again for the run. If not, the run waits, or a new smoke is made on another card.

The volume route is unchanged and unused (`rp_model.py adapters`, `spec --volume`, `rp_work.py send` and `fetch`).

## 7. Steps

The owner's yes first. Commit `tools/runpod/` and `config/runpod_model.json` first. The watchman ok, `launches_enabled` true, the laptop awake.

```
W=output/runpod_work/contradoc14
py -3.12 -X utf8 tools/runpod/rp_model.py pack --work $W --commit HEAD                  (prints the workload SHA)

py -3.12 -X utf8 tools/runpod/rp_model.py pick --work $W --workload SHA --launch-id model-smoke-1 --kind smoke --minutes 60 --items cd_fresh_60_41,cd_fresh_60_42
py -3.12 -X utf8 tools/runpod/rp_launch.py $W/model-smoke-1.json --execute
   (refused for stock: pick again with model-smoke-2, ...)
py -3.12 -X utf8 tools/runpod/rp_door.py model-smoke-1 --execute                        (at once, in the background)

   (when it says done, wait for the watchman to close the launch: its next pass after the pod is ten minutes old)
R=external/s05/RUNPOD_RESULTS/model-smoke-1
py -3.12 -X utf8 tools/runpod/rp_smoke.py model-smoke-1 --replies $R/items.jsonl --require label --require reason --require item_id --spec tools/loop/score_completeness_specs/runpod_trial.json --input docs=$W/model-smoke-1.docs.json --input rows=$R/arms.jsonl

py -3.12 -X utf8 tools/runpod/rp_model.py pick --work $W --workload SHA --launch-id model-run-1 --kind paid --smoke-launch model-smoke-1 --minutes 150
py -3.12 -X utf8 tools/runpod/rp_launch.py $W/model-run-1.json --execute
py -3.12 -X utf8 tools/runpod/rp_door.py model-run-1 --execute                          (at once, in the background)
L=output/light_runs/CD_N41
py -3.12 -X utf8 tools/runpod/rp_model.py compare --from $L/light-20261203T092129-35ecbe91 --from $L/light-20261203T092316-35ecbe91 --launch model-run-1
```

Start `rp_door.py` within 15 minutes of the launch, or the pod ends itself. Between `pack` and the run, no edit of `pod_entry.py` or `pod_door.py`: the launch would be refused.
