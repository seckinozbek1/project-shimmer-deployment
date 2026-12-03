# REQUEST_ROLE_S_V2VAL1_KEPT_IDS_B1

(Lead, 30 Nov 2026. Your FINISH_B1 session stopped at step 4 because no tool computed the set rule; this request gives you one.)

You are role S. Step V2VAL1_KEPT_IDS_B1, unpaid: no API call, no key read, no card opened or printed. Read ROLE_S.md first and keep its rules. Run each command exactly as written, one at a time, from the absolute path given (no cd, no variable prefix, no date command). A refusal or a non-zero exit is a STOP, never a reason to run it again or to run another command.

The tool `<USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_API11_TOOLS\kept_ids.py` (SHA-256 c3f4a0ce7dd6ee72ed11dd8f7e954eedfb2434aa1f12a0d0404cd5054b64601d) computes the pre-registered set rule with launch.py's own functions: it imports the named launch folder's launch.py, takes the card folder in seed order through its ordered_cards() and each structure through the bound neg_synth.stratum_of, the same rule launch.py's measure uses. It prints counts, positions and digests only, and never a card, brief, reply or seed. You do not open any card yourself.

1. Check the tool's digest:

```
certutil -hashfile <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_API11_TOOLS\kept_ids.py SHA256
```

It must print c3f4a0ce7dd6ee72ed11dd8f7e954eedfb2434aa1f12a0d0404cd5054b64601d. Otherwise STOP.

2. Cross-check against the A1 file your A1 session wrote. This is a retry: the first session stopped at a mkdir. No folder is made now; the check file goes into the existing A1 work folder. Run:

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_API11_TOOLS\kept_ids.py --launch <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_API11_VAL_B1 --assembled A1=<USER_HOME>\local\shimmer-roles\S\GEN_API11_VAL_A1\work\assembled.json --assembled B1=<USER_HOME>\local\shimmer-roles\S\GEN_API11_VAL_B1\work\assembled.json --write A1 --out <USER_HOME>\local\shimmer-roles\S\GEN_API11_VAL_A1\work
```

Its `kept_ids_sha256` must be exactly 2724f229ff6e43ed8010897ba89cdcf4fc952dff41214c8b74fafc910716b688 (the A1 id list digest of your FINISH_A1 answer), and its `set_rule` must equal the one in S_V2VAL1_FINISH_A1.json. Otherwise STOP and report only which of the two differs.

3. Write the B1 file:

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_API11_TOOLS\kept_ids.py --launch <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_API11_VAL_B1 --assembled A1=<USER_HOME>\local\shimmer-roles\S\GEN_API11_VAL_A1\work\assembled.json --assembled B1=<USER_HOME>\local\shimmer-roles\S\GEN_API11_VAL_B1\work\assembled.json --write B1 --out <USER_HOME>\local\shimmer-roles\S\sealed_v2val_1
```

4. Write `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\GEN_API11_VAL_B\S_V2VAL1_KEPT_IDS_B1.json` with the Write tool (do not overwrite an existing one): `result` (done or stopped), `stopped_at_step`, `tool_sha256_ok`, `a1_cross_check` (match or differs, and which), and from step 3's printed line only `kept_count`, `kept_positions`, `kept_ids_file_sha256` (as `kept_ids_B1_file_sha256`), `kept_ids_sha256` (as `kept_ids_B1_sha256`) and `set_rule`. Nothing else: no id, no seed, no figure from any hand-back.

STOP. Report in your answer only: result and the step you stopped at, if any.
