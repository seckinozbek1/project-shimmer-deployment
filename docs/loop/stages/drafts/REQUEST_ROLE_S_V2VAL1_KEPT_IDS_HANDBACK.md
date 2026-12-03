# REQUEST_ROLE_S_V2VAL1_KEPT_IDS_HANDBACK

(Lead, 30 Nov 2026. Unpaid: no API call, no key read, no card opened. The kept item ids are not a key: they go into the label pre-registration and the label batches' run values, as the pilot's did (GEN_LABEL2 README, item_ids). Ids only, never seeds.)

You are role S. Read ROLE_S.md first and keep its rules. Run each command exactly as written, one at a time; put every path in double quotes (Git Bash strips unquoted backslashes). A refusal or a non-zero exit is a STOP.

1. Read the six files `<USER_HOME>\local\shimmer-roles\S\sealed_v2val_1\KEPT_IDS_A1.json`, `KEPT_IDS_B1.json`, `KEPT_IDS_A2.json`, `KEPT_IDS_B2.json`, `KEPT_IDS_A3.json` and `KEPT_IDS_B3.json` in that folder (each holds the step's kept ids in seed order). If a file is missing, STOP.
2. For each, compute the id-list digest (ids one per line, each ended by LF, UTF-8, SHA-256) and check it against: A1 2724f229ff6e43ed8010897ba89cdcf4fc952dff41214c8b74fafc910716b688, B1 10d92e21012b99d7a446a15ffa303ab014873eec91e78f73d95f590ab6fc395f, A2 40e2c7a72ccca1789e1cb1d663f39ba34506afe837b2bcf9fba6c0220f15c217, B2 04d4c79bf5e7f6c38d92e28365fefd8c822913c68e8ba5c79c37598f530d013f, and for A3 and B3 the kept_ids_A3_sha256 and kept_ids_B3_sha256 values of your answers S_V2VAL1_KEPT_IDS_A3.json and S_V2VAL1_KEPT_IDS_B3.json. Counts must be 16, 15, 3, 2, 2 and 2 (40 in all), with no id twice. Any difference: STOP and report which.
3. Write `<USER_HOME>\local\shimmer-roles\_xfer\S_to_lead\GEN_API11_VAL_A\S_V2VAL1_KEPT_IDS_ALL.json` with the Write tool (do not overwrite an existing one): `result`, `stopped_at_step`, `steps` (a list of {"step", "count", "ids_sha256", "kept_ids"} in the order A1, B1, A2, B2, A3, B3, each kept_ids list in its file's order), `all_count` (40) and `all_sha256` (the digest of all 40 ids in that order, one per line, LF). Nothing else: no seed, no structure, no label, no text.

STOP. Report only: result and the step you stopped at, if any.
