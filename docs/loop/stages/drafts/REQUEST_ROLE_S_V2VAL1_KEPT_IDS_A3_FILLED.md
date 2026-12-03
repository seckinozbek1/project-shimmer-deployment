# REQUEST_ROLE_S_V2VAL1_KEPT_IDS_A3

(Lead, 30 Nov 2026. Your FINISH_A3 session stopped at step 4 because the request named SHA356, a typing slip of the lead; assemble and measure are done and are not run again. This request runs only step 4 and writes its own answer file.)

You are role S. Step V2VAL1_KEPT_IDS_A3, unpaid: no API call, no key read, no card opened or printed. Read ROLE_S.md first and keep its rules. Run each command exactly as written, one at a time, from the absolute path given (no cd, no variable prefix, no date command). A refusal or a non-zero exit is a STOP, never a reason to run it again or to run another command. Do not run assemble, measure, generate, preflight or select.

1. The set rule and this step's kept ids (fixed in the generation pre-registration before any reply), over every finished step so far (A1, B1, A2, B2 and A3), through the kept-ids tool (SHA-256 c3f4a0ce7dd6ee72ed11dd8f7e954eedfb2434aa1f12a0d0404cd5054b64601d; check it first with `certutil -hashfile <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_API11_TOOLS\kept_ids.py SHA256`, a different value or a missing file is a STOP). Then run:

```
py -3.12 -X utf8 <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_API11_TOOLS\kept_ids.py --launch <USER_HOME>\local\shimmer-roles\_xfer\lead_to_S\gen\GEN_API11_VAL_A3 --assembled A1=<USER_HOME>\local\shimmer-roles\S\GEN_API11_VAL_A1\work\assembled.json --assembled B1=<USER_HOME>\local\shimmer-roles\S\GEN_API11_VAL_B1\work\assembled.json --assembled A2=<USER_HOME>\local\shimmer-roles\S\GEN_API11_VAL_A2\work\assembled.json --assembled B2=<USER_HOME>\local\shimmer-roles\S\GEN_API11_VAL_B2\work\assembled.json --assembled A3=<USER_HOME>\local\shimmer-roles\S\GEN_API11_VAL_A3\work\assembled.json --write A3 --out <USER_HOME>\local\shimmer-roles\S\sealed_v2val_1
```


2. Write `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\GEN_API11_VAL_A\S_V2VAL1_KEPT_IDS_A3.json` with the Write tool (do not overwrite an existing one): `result` (done or stopped), `stopped_at_step`, `tool_sha256_ok`, and from step 1's printed line only `set_rule`, `kept_count`, `kept_positions`, `kept_ids_file_sha256` (as `kept_ids_A3_file_sha256`) and `kept_ids_sha256` (as `kept_ids_A3_sha256`). Nothing else.

STOP. Report in your answer only: result and the step you stopped at, if any.
