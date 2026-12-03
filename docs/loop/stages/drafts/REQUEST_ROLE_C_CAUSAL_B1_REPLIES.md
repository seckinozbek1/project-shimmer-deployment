# Request to role C: recompute the causal B1 replies list on your own copy (digest check before the Shimmer pass)

written: WRITTEN
answer_by: ANSWER_BY (the first line of ACK within 5 minutes of the start)
ACK: write `<USER_HOME>\local\shimmer-roles\_handoff\ACK-REQ-CAUSAL-B1-REPLIES-20261203.md` (one line: "taken" and the time from your own clock) before step 1.

Written 3 December 2026 under D-1247 (addendum point 5: role C recomputes the B1 replies list on its own copy before
the Shimmer pass), the causal local arms pre-registration (notes B4 and B5) and the B1 launch steps section 9 step 4.
One session, unpaid: no model call, no API call, no web request, no embedding. Counts and digests only: you open no
reply, no prompt and no result record; the digest script hashes the files' bytes and prints counts and digests.

Paths: R = `<USER_HOME>\local\shimmer-roles`; IN = `R\_xfer\lead_to_C\causal_b1_replies` (this folder);
LOCAL = `R\_xfer\R_to_C\causal_b1_local`; WORK = `R\C\causal_b1_replies`; HB = `R\_handoff\CCAUSAL_B1_REPLIES.json`;
STOPPED = `R\_handoff\CCAUSAL_B1_REPLIES_STOPPED.json`. Every Python command runs as `py -3.12 -I -X utf8`, from
`R\C\`, with the absolute paths written below. The commands write paths with forward slashes on purpose (the
Bash tool drops unquoted backslashes); run them exactly as written.

A stop at any step: write STOPPED (status `stopped`, the time, the step number, one line of reason with names and
counts only), then STOP. Write nothing to HB on a stop.

## What the lead placed

| File | Bytes | SHA-256 |
|---|---|---|
| `IN\causal_b1_replies_digest.py` (the digest script, reviewed form of 3 Dec) | 6,639 | `477e71db353b44a1264d37f5e38966f3d4c06aaa2765b07dd3815ccfa551cc38` |

and, from the lead's copy (O5), LOCAL holding `m1\<one run folder>\` and `m2\<one run folder>\` (each with
`results\`, `plan.json`, `light_run_summary.json`) and `staged\` (the staged prompts files, which you do not open), and at its top `B1_REPLIES_DIGESTS.txt` and
`CAUSAL_B1_RUNS_MANIFEST.json` (the lead's own outputs of 02:13).

## 1. Check the inputs

1. The digest script's size and SHA-256 equal the table. One command:

   ```
   py -3.12 -I -X utf8 -c "import hashlib,os,sys; p=sys.argv[1]; print(os.path.getsize(p), hashlib.sha256(open(p,'rb').read()).hexdigest())" <USER_HOME>/local/shimmer-roles/_xfer/lead_to_C/causal_b1_replies/causal_b1_replies_digest.py
   ```

   It must print `6639 477e71db353b44a1264d37f5e38966f3d4c06aaa2765b07dd3815ccfa551cc38`, else STOP.
2. The run folder names, names only (no file opened):

   ```
   py -3.12 -I -X utf8 -c "import os,sys; [print(m, sorted(os.listdir(os.path.join(sys.argv[1], m)))) for m in ('m1','m2')]" <USER_HOME>/local/shimmer-roles/_xfer/R_to_C/causal_b1_local
   ```

   Each of `m1` and `m2` must hold exactly one entry, a folder whose name starts with `light-20261203T` and ends with
   `-7eef5b61`, and the two names must differ; else STOP. Call them M1RUN and M2RUN below.
3. WORK, HB and STOPPED do not exist yet; if any exists, STOP.

## 2. Recompute the list

Make WORK (one command):

```
py -3.12 -I -X utf8 -c "import os; os.makedirs('<USER_HOME>/local/shimmer-roles/C/causal_b1_replies')"
```

Then one command (one line), with M1RUN and M2RUN put in from step 1.2:

```
py -3.12 -I -X utf8 <USER_HOME>/local/shimmer-roles/_xfer/lead_to_C/causal_b1_replies/causal_b1_replies_digest.py --run m1=<USER_HOME>/local/shimmer-roles/_xfer/R_to_C/causal_b1_local/m1/M1RUN --run m2=<USER_HOME>/local/shimmer-roles/_xfer/R_to_C/causal_b1_local/m2/M2RUN --out-list <USER_HOME>/local/shimmer-roles/C/causal_b1_replies/B1_REPLIES_DIGESTS.txt --out-manifest <USER_HOME>/local/shimmer-roles/C/causal_b1_replies/CAUSAL_B1_RUNS_MANIFEST.json
```

Exit 2 prints `refused: <reason>`: that is a STOP; put the reason line in STOPPED and change nothing (no rerun, no
edit, no flag changed). Exit 0 prints four lines: `files {...}; reply records N`, `list_sha256 ...`,
`reply_records_list_sha256 ...` and `manifest_sha256 ...`. Keep them as printed.

## 3. Compare (digests only)

One command; it prints SHA-256 values and one JSON key set, nothing else:

```
py -3.12 -I -X utf8 -c "import hashlib,json,sys; h=lambda p: hashlib.sha256(open(p,'rb').read()).hexdigest(); mine, theirs = sys.argv[1], sys.argv[2]; print('my_list', h(mine+'/B1_REPLIES_DIGESTS.txt')); print('delivered_list', h(theirs+'/B1_REPLIES_DIGESTS.txt')); print('my_manifest', h(mine+'/CAUSAL_B1_RUNS_MANIFEST.json')); print('delivered_manifest', h(theirs+'/CAUSAL_B1_RUNS_MANIFEST.json')); d=json.load(open(theirs+'/CAUSAL_B1_RUNS_MANIFEST.json',encoding='utf-8')); print('delivered', json.dumps({k: d.get(k) for k in ('files','reply_records','list_sha256','reply_records_list_sha256','plan_sha256','script_sha256')}, sort_keys=True))" <USER_HOME>/local/shimmer-roles/C/causal_b1_replies <USER_HOME>/local/shimmer-roles/_xfer/R_to_C/causal_b1_local
```

A missing delivered file is a STOP. Expected, and checked by you value by value:

- files m1 161 and m2 160; reply records 269;
- your list_sha256 equals your `my_list` and the delivered manifest's list_sha256 and `delivered_list`;
- your reply_records_list_sha256 equals the delivered manifest's;
- your manifest_sha256 equals `my_manifest` and `delivered_manifest` (the two manifests are byte-equal when every
  field agrees, the plan SHA-256 per machine and the script's own SHA-256 included).

A difference is not a stop: it is reported in HB as found, with both values, and nothing is fixed, rerun or changed.

## 4. Hand-back

Take the time from your own clock:

```
py -3.12 -I -X utf8 -c "import datetime; print(datetime.datetime.now().astimezone().strftime('%Y-%m-%d %H:%M:%S %z'))"
```

Write HB, JSON, these keys only:

```
{
  "status": "equal" or "differs",
  "time": "<the printed time>",
  "script_sha256": "477e71db353b44a1264d37f5e38966f3d4c06aaa2765b07dd3815ccfa551cc38",
  "runs": {"m1": "<M1RUN>", "m2": "<M2RUN>"},
  "files": {"m1": <n>, "m2": <n>},
  "reply_records": <n>,
  "list_sha256": "<printed>",
  "reply_records_list_sha256": "<printed>",
  "manifest_sha256": "<printed>",
  "delivered_list_sha256": "<delivered manifest's list_sha256>",
  "delivered_reply_records_list_sha256": "<delivered manifest's>",
  "delivered_manifest_sha256": "<delivered_manifest>",
  "delivered_list_file_sha256": "<delivered_list>",
  "differences": ["<one line per difference: the field, your value, the delivered or expected value>"]
}
```

`status` is `equal` only when every check of section 3 holds and `differences` is empty. Then STOP.

## 5. What must never come back to the lead

No reply text, no prompt text, no result record content, no item id, no path under `results\` (the list file's lines
stay in WORK), no answer key. Counts, SHA-256 values, the two run folder names and the status word only.

## 6. What role C never does here

No model, API or web call; no Read of a file under `results\`, `audit\model_replies\` or a `replay_prompts.json`; no
edit, move or deletion of anything under `_xfer\`; no edit of the digest script; nothing written in a repository; no
ALLOWED_STARTS.json; no rerun after a refusal. When HB is written, STOP.

## Notes for the lead

(Cut at placement; role C never sees this section.)

- The place script fills WRITTEN (the placing time from Get-Date) and ANSWER_BY (placing time plus 20 minutes; O6
  expects an answer within about 15) in the two header lines; the start file refuses while the request still holds
  `ANSWER_BY` or `TO_FILL`. Placeholders are upper case on purpose: findstr is case-sensitive, and "written" and
  "answer_by" in lower case stay in the header keys.
- The request carries no expected digest value in its text: role C compares its recomputation with the lead's own
  outputs copied into `LOCAL\` (O5 placed `B1_REPLIES_DIGESTS.txt` and `CAUSAL_B1_RUNS_MANIFEST.json` there),
  and the lead then compares HB with DECISIONS 02:13: list_sha256 afdb0420..., reply_records_list_sha256
  a12049ab..., manifest a7d6f1a6.... If O5 does not copy those two files into `staged\`, section 3 stops; then either
  copy them or cut section 3 to the counts check.
- Output names in WORK equal the lead's on purpose: the script writes the list file's base name into the manifest
  (`list_file`), so equal names make the two manifests byte-equal and manifest_sha256 a single check.
- The script is run in place from IN (its `script_sha256` field reads its own bytes, so the place does not matter).
- The ACK goes to `_handoff\` (role C writes nowhere under `_xfer\`; the settings allow `_handoff\C*` and this ACK
  name only).
- role_start_check: the request's commands start with `py`; the settings allow Bash whole and deny only network,
  model and API commands, so all should judge ALLOWED. The lead runs `role_start_check` on the placed start file.
