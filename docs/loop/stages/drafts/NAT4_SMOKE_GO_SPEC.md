# Attempt 4 smoke go: spec and mechanical checks (P14; lead helper, 2 Dec 2026 17:35 +0300)

Draft for the lead; nothing run on real data, nothing placed, no role started. Source of every rule:
docs/loop/stages/NEG_DEV_ATTEMPT4_PREREG.md B6 item 1 (the go), B6 items 2 to 4 (what a go or no-go does), B9 (where it
runs), B7 item 1 (how nat4_rows.py reads the go file). Tool: external/s05/NEG_ATT4_LIGHT/nat4_smoke_go.py, SHA-256
d49d6bad49355707b78dcc476476154b7c6ac17b763ce8a2f4db48b1da72cab7 (prereg B12 item 7), unchanged.

## 1. The spec

Template: docs/loop/stages/drafts/NAT4_SMOKE_GO_SPEC_TEMPLATE.json (SHA-256
1ba2e250117cfbe683216ad6dceafbb8cddbcd084208fa8e9e3e9af2248d8c30). Filled now (fixed by the prereg):

| Key | Value | Source |
|---|---|---|
| `repo` | role S's bound checkout `S\trees\NEGATT4\wt` at 87541262 (made by the build request, P3) | B6 (c): the reading sample runs in the bound checkout |
| `expected.b1` | `bdd40416...:99b85155...` (full strings in the template) | B4 provenance; config/final_models.json at 87541262 (producer revision and model.safetensors) |
| `expected.system_advice` | the same plus `+adapter:8354d654...` | B4; final_models.json producer files.adapter |
| `expected.system_audit_model` | `unsloth/Phi-3.5-mini-instruct-bnb-4bit` | B4: "the 4-bit build of the registry's auditor as attempts 2 and 3 loaded it" (registry: microsoft/Phi-3.5-mini-instruct; attempt 3's smoke replay_measurement.json `models.system_audit.model_id`, provenance field only) |

Filled by role S at the smoke go step (ROLE_S_FILL in the template; the lead never sees an id): `smoke_items` (the 4
smoke ids of its NAT4 build record), and per arm the files:

| Arm | prompts | answers (group the tool reads) | measurement or model id |
|---|---|---|---|
| B1 | NAT4_smoke_qs_prompts.json | `neg_advisor.py answers --prompts <qs> --run <smoke_qs results> --out ...` (b1) | the smoke_qs run's replay_measurement.json |
| QS | the same QS file | the same answers file (system_advice) | the same measurement |
| QSR | NAT4_smoke_qsr_prompts.json | `neg_advisor.py answers` on the smoke_qsr results (system_advice) | the smoke_qsr run's replay_measurement.json |
| cloud | NAT4_cloud_smoke_prompts.json | `neg_advisor.py texts --prompts <cloud smoke> --texts <texts.json> --out ...` (b1) | `live_model_id`: the model id the cloud smoke's measurement records |

## 2. What the go checks, mechanically (per arm; B6 item 1)

| Check | Rule in the tool | No-go reason it writes |
|---|---|---|
| (a) provenance exact | B1: `models.b1.digest` equals `expected.b1`; QS and QSR: `models.system_advice.digest` equals `expected.system_advice` and `models.system_audit.model_id` equals `expected.system_audit_model`; cloud: a non-empty live model id | "<group> digest is not the declared string", "system_audit model is not the registry auditor", "cloud live model id not recorded" |
| items | the prompts file's advice item ids equal `smoke_items` | "the prompts file holds other items than the smoke's" |
| (b) no_reply 0 | every smoke item has a reply row of the arm's group | "no_reply <n>" |
| (c) known sample | `tools/neg_reading_att4.py check` in `repo` exits 0 with last line PASS (one run, shared by all arms) | "reading sample failed" |
| (d) oddity alarm silent | rows not answered for a reading reason (no reply, no entry, stance outside ADVICE_STANCES) at most half of the arm's proposal rows; "not sure" counts answered | "oddity alarm: <m> of <n> rows ..." |
| (e) retrieval block | the config's `advice.retrieval.head` is in every QSR prompt and in no B1, QS or cloud prompt | "retrieval block missing from a QSR prompt", "retrieval block in a <arm> prompt" |

Coverage per arm (readable stances, "not sure" included, over rows) is printed and written, never a gate. Exit 0
every arm go, 2 an arm no-go, 4 a malformed spec (a missing `repo`, `smoke_items`, `arms` or expected string).

## 3. Where it runs and what is recorded

- On the laptop in role S's folders (D-1210, P15): Python only; `tools/neg_reading_att4.py check` and the answers
  reading load no model.
- Command: `py -3.12 -X utf8 nat4_smoke_go.py --spec <filled spec> --out <smoke_go.json>`.
- The lead writes to DECISIONS.md, before any chunk reply exists and before the first chunk launch (B6 items 1 and 4):
  per arm go or no-go with its reasons, coverage per arm, the SHA-256 of smoke_go.json (nat4_rows.py
  `--expect-smoke-go-sha256`) and of the filled spec (`spec_sha256` inside smoke_go.json), the time, and in the same
  line the planned chunk launch C and the read time R = C + 3 + 211 minutes (B9, D-1210).
- A no-go of any arm: no chunk machine and no headline cloud run; the smoke's replies are still scored (B6 items 2 to 4).

## 4. Fixture proof

external/s05/NEG_ATT4_LIGHT/test_nat4_smoke_go_spec.py (SHA-256
0239ce94580ac29ad1fd02a558f40a887c3efd9ee91fd4f32b64e2c0621a747a), run 2 Dec 17:33 +0300 on the laptop, synthetic
files only: 7 of 7 PASS, "ALL PASS". 1 the required keys and the four arms; 2 the per-arm fields; 3 the provenance
strings equal final_models.json at 87541262 (git show); 4 the auditor id is the 4-bit build of the registry auditor;
5 a filled spec on synthetic files gives go on every arm through nat4_smoke_go.main (exit 0; the reading sample run
stubbed to PASS); 6 neutralised, no auditor id: malformed (exit 4); 7 neutralised, a wrong b1 string: B1 no-go (exit 2).

## 5. Still open for P14

- Role S's request for the smoke go (with the fetch and answers steps) is not written: it can only name its inputs
  once the smoke has run, so it is written at that step from this spec; its scoring request at the read time is the
  same kind (B7 item 1).
- `live_model_id` comes from the cloud smoke's measurement, so the cloud runner (P13) must have run its smoke part.
