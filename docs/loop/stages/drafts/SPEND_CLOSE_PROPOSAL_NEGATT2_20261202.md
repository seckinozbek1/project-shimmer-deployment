# Proposed close lines for the 15 open intents in the spend store (DRAFT, 2 December 2026 18:15 +0300)

Written by a lead helper under D-1216 (LEDGER-CHECK-A). A proposal only: nothing was written to
`docs/loop/private/cloud_reference_spend.jsonl`, which was read only. No reply, label or item was opened; the figures
come from the lead-side start logs (counts and dollars only) and the launch folders' `run_values.json`.

Store at 17:50: 88.4351 USD closed, 36.86 USD held by 15 intents with no close line (14 at 2.49, 1 at 2.00).

## 1. The 14 GEN_LABEL2 NEGATT2 labelling intents (1 Dec 17:22 to 17:39 UTC): real figures exist

Each item ran once, detached, from `docs/loop/private/role_starts/start_s_genlabel2_negatt2_iNN_label.cmd`
(all 14 started 20:46:47 to 20:47:29 +0300 on 1 Dec, `s_negatt2_label_start_all_exit.txt`). Every exit file reads
`label exit 0` then `exit 0` (settle), and every log ends `label: ... 0 refused, complete` and
`settle: ... 0 refused, complete`. Each item's `external/s05/GEN_LABEL2_NEGATT2/INN/run_values.json` names the
intent run id below (checked: all 14 match the open intents). The close step was never run: the store has no close
line for any of the 14, so all 14 are still counted at their 2.49 caps.

Proposed spent per run = label USD + settle USD as the log prints them (4 decimals):

| Item | Run id | Held | Label calls, USD | Settle calls, USD | Proposed spent_usd | Log SHA-256 (16) | Exit file SHA-256 (16) |
|---|---|---|---|---|---|---|---|
| I01 | `gen-label2-adf3a296cdca` | 2.49 | 80, 0.4524 | 8, 0.0785 | 0.5309 | `5bb987af16368f6d` | `5cefb14bca1ec59d` |
| I02 | `gen-label2-cdb513ebd467` | 2.49 | 88, 0.4310 | 2, 0.0168 | 0.4478 | `0ee71a2ed21f8d0e` | `add2ba6c50517c8c` |
| I03 | `gen-label2-02567e11ded0` | 2.49 | 72, 0.4271 | 4, 0.0410 | 0.4681 | `4f166b7ee218575d` | `b06d0696a7fea02a` |
| I04 | `gen-label2-add0bfb4bccd` | 2.49 | 68, 0.3169 | 16, 0.1298 | 0.4467 | `d23b8a0f9dc01ade` | `765d92ca99313e9a` |
| I05 | `gen-label2-0e13f602890d` | 2.49 | 60, 0.2854 | 12, 0.0994 | 0.3848 | `c6e78347b602658f` | `de388637eef7d65f` |
| I06 | `gen-label2-a8b044f507a3` | 2.49 | 64, 0.3313 | 8, 0.0718 | 0.4031 | `84c77b7107b39af7` | `cfa87a769c8eaff0` |
| I07 | `gen-label2-04583cdd7380` | 2.49 | 108, 0.5618 | 32, 0.2884 | 0.8502 | `68a4c25f3e0b815c` | `f7ced1e4b3927c30` |
| I08 | `gen-label2-6506b9856854` | 2.49 | 32, 0.1314 | 4, 0.0280 | 0.1594 | `1b1de7e2d2c2a2ce` | `63b3506c820e1554` |
| I09 | `gen-label2-cf814044d6d3` | 2.49 | 56, 0.2535 | 10, 0.0786 | 0.3321 | `a8b7505b44464ee2` | `414695d11694fcde` |
| I10 | `gen-label2-5b04e7c90250` | 2.49 | 32, 0.1425 | 2, 0.0153 | 0.1578 | `f0986f1ddc13b34a` | `f593ae276752f8d8` |
| I11 | `gen-label2-3fbb7a735d0b` | 2.49 | 28, 0.1506 | 0, 0.0000 | 0.1506 | `3a08c8604602142e` | `e4a92c8651cee4c8` |
| I12 | `gen-label2-3f8d046b6d07` | 2.49 | 152, 0.7841 | 10, 0.0892 | 0.8733 | `0bfad8258959d265` | `c877f9a4bb5c5d22` |
| I13 | `gen-label2-5cecf96f4296` | 2.49 | 76, 0.3898 | 16, 0.1416 | 0.5314 | `e63cca60caaa31f3` | `14e1f1356cd64610` |
| I14 | `gen-label2-9496a0edee8e` | 2.49 | 52, 0.2650 | 2, 0.0178 | 0.2828 | `17406c4396b969c1` | `d565f9dfe8d0a4f6` |

```
{"event": "close", "run_id": "gen-label2-adf3a296cdca", "spent_usd": 0.5309, "kind": "neg-synth-api-labelling", "complete": true, "seckin_approved_heading": "### 2026-12-01 Bilgi: GEN_LABEL2 NEGATT2 etiketleme, madde I01 (14 maddeden), en çok 2,49 dolar (Claude API)", "evidence": "docs/loop/private/role_starts/s_genlabel2_negatt2_i01_label_log.txt"}
{"event": "close", "run_id": "gen-label2-cdb513ebd467", "spent_usd": 0.4478, "kind": "neg-synth-api-labelling", "complete": true, "seckin_approved_heading": "### 2026-12-01 Bilgi: GEN_LABEL2 NEGATT2 etiketleme, madde I02 (14 maddeden), en çok 2,49 dolar (Claude API)", "evidence": "docs/loop/private/role_starts/s_genlabel2_negatt2_i02_label_log.txt"}
{"event": "close", "run_id": "gen-label2-02567e11ded0", "spent_usd": 0.4681, "kind": "neg-synth-api-labelling", "complete": true, "seckin_approved_heading": "### 2026-12-01 Bilgi: GEN_LABEL2 NEGATT2 etiketleme, madde I03 (14 maddeden), en çok 2,49 dolar (Claude API)", "evidence": "docs/loop/private/role_starts/s_genlabel2_negatt2_i03_label_log.txt"}
{"event": "close", "run_id": "gen-label2-add0bfb4bccd", "spent_usd": 0.4467, "kind": "neg-synth-api-labelling", "complete": true, "seckin_approved_heading": "### 2026-12-01 Bilgi: GEN_LABEL2 NEGATT2 etiketleme, madde I04 (14 maddeden), en çok 2,49 dolar (Claude API)", "evidence": "docs/loop/private/role_starts/s_genlabel2_negatt2_i04_label_log.txt"}
{"event": "close", "run_id": "gen-label2-0e13f602890d", "spent_usd": 0.3848, "kind": "neg-synth-api-labelling", "complete": true, "seckin_approved_heading": "### 2026-12-01 Bilgi: GEN_LABEL2 NEGATT2 etiketleme, madde I05 (14 maddeden), en çok 2,49 dolar (Claude API)", "evidence": "docs/loop/private/role_starts/s_genlabel2_negatt2_i05_label_log.txt"}
{"event": "close", "run_id": "gen-label2-a8b044f507a3", "spent_usd": 0.4031, "kind": "neg-synth-api-labelling", "complete": true, "seckin_approved_heading": "### 2026-12-01 Bilgi: GEN_LABEL2 NEGATT2 etiketleme, madde I06 (14 maddeden), en çok 2,49 dolar (Claude API)", "evidence": "docs/loop/private/role_starts/s_genlabel2_negatt2_i06_label_log.txt"}
{"event": "close", "run_id": "gen-label2-04583cdd7380", "spent_usd": 0.8502, "kind": "neg-synth-api-labelling", "complete": true, "seckin_approved_heading": "### 2026-12-01 Bilgi: GEN_LABEL2 NEGATT2 etiketleme, madde I07 (14 maddeden), en çok 2,49 dolar (Claude API)", "evidence": "docs/loop/private/role_starts/s_genlabel2_negatt2_i07_label_log.txt"}
{"event": "close", "run_id": "gen-label2-6506b9856854", "spent_usd": 0.1594, "kind": "neg-synth-api-labelling", "complete": true, "seckin_approved_heading": "### 2026-12-01 Bilgi: GEN_LABEL2 NEGATT2 etiketleme, madde I08 (14 maddeden), en çok 2,49 dolar (Claude API)", "evidence": "docs/loop/private/role_starts/s_genlabel2_negatt2_i08_label_log.txt"}
{"event": "close", "run_id": "gen-label2-cf814044d6d3", "spent_usd": 0.3321, "kind": "neg-synth-api-labelling", "complete": true, "seckin_approved_heading": "### 2026-12-01 Bilgi: GEN_LABEL2 NEGATT2 etiketleme, madde I09 (14 maddeden), en çok 2,49 dolar (Claude API)", "evidence": "docs/loop/private/role_starts/s_genlabel2_negatt2_i09_label_log.txt"}
{"event": "close", "run_id": "gen-label2-5b04e7c90250", "spent_usd": 0.1578, "kind": "neg-synth-api-labelling", "complete": true, "seckin_approved_heading": "### 2026-12-01 Bilgi: GEN_LABEL2 NEGATT2 etiketleme, madde I10 (14 maddeden), en çok 2,49 dolar (Claude API)", "evidence": "docs/loop/private/role_starts/s_genlabel2_negatt2_i10_label_log.txt"}
{"event": "close", "run_id": "gen-label2-3fbb7a735d0b", "spent_usd": 0.1506, "kind": "neg-synth-api-labelling", "complete": true, "seckin_approved_heading": "### 2026-12-01 Bilgi: GEN_LABEL2 NEGATT2 etiketleme, madde I11 (14 maddeden), en çok 2,49 dolar (Claude API)", "evidence": "docs/loop/private/role_starts/s_genlabel2_negatt2_i11_label_log.txt"}
{"event": "close", "run_id": "gen-label2-3f8d046b6d07", "spent_usd": 0.8733, "kind": "neg-synth-api-labelling", "complete": true, "seckin_approved_heading": "### 2026-12-01 Bilgi: GEN_LABEL2 NEGATT2 etiketleme, madde I12 (14 maddeden), en çok 2,49 dolar (Claude API)", "evidence": "docs/loop/private/role_starts/s_genlabel2_negatt2_i12_label_log.txt"}
{"event": "close", "run_id": "gen-label2-5cecf96f4296", "spent_usd": 0.5314, "kind": "neg-synth-api-labelling", "complete": true, "seckin_approved_heading": "### 2026-12-01 Bilgi: GEN_LABEL2 NEGATT2 etiketleme, madde I13 (14 maddeden), en çok 2,49 dolar (Claude API)", "evidence": "docs/loop/private/role_starts/s_genlabel2_negatt2_i13_label_log.txt"}
{"event": "close", "run_id": "gen-label2-9496a0edee8e", "spent_usd": 0.2828, "kind": "neg-synth-api-labelling", "complete": true, "seckin_approved_heading": "### 2026-12-01 Bilgi: GEN_LABEL2 NEGATT2 etiketleme, madde I14 (14 maddeden), en çok 2,49 dolar (Claude API)", "evidence": "docs/loop/private/role_starts/s_genlabel2_negatt2_i14_label_log.txt"}
```

Sum: 6.0190 USD proposed against 34.86 USD held, so closing them frees about 28.84 USD of API room.

How to apply (not by hand): in each launch folder, `py -3.12 -X utf8 lead_steps.py close` (clean form). It reads the
hand-back in `shimmer-roles\_xfer\S_to_lead\GEN_LABEL2_NEGATT2\INN\` (`S_GEN_LABEL2_SPEND_LINES.jsonl` and
`S_GEN_LABEL2_HANDBACK.json`), checks run id, heading, kind, the lines file SHA-256 and spent_usd against the
hand-back, then appends the close line under the store lock (over the cap is flagged, never refused). The hand-back's
exact figure wins over the table above, whose figures are the log's 4-decimal print; a difference over 0.0001 USD
per run, or a refusal, is a stop to report, not a reason to type a line. This helper could not check the hand-back
files (the role folders are not read here). `--unclean` must not be used: it books the full 2.49 cap and refuses a
hand-back with spend lines.

The JSON lines above (with an `evidence` field the store does not carry) only show the figures each close should
produce; they are not to be appended as written.

## 2. The GEN_API1 retry intent `gen-api1-v2-c101729b5b77` (27 Nov 19:44 UTC, held 2.00): no real figure

The records show no real spend for it. D-1048: 251 API calls, then role S's session harness killed the runner at its
command time limit, so no close line and an empty spend lines file. D-1050 kept it open on purpose, to be booked
once with the provider's usage reading in hand (through `close_killed.py`; dry run with a test value only, D-1050
progress 28 Nov 01:54). The only estimate is "1.00, lower bound" (DECISIONS line on the 80 USD ceiling, 28 Nov). No
provider reading is recorded since. Proposal: it stays held at 2.00 until the lead reads the provider's usage for
27 Nov 22:53 to 23:13 +0300 and books it with `close_killed.py`; no close line is proposed here.

## 3. Effect on the causal read

After the 14 closes at these figures: closed about 94.45, held 2.00, so `--total-usd` for the causal read becomes
about 94.45 + 2.00 + 20.00 = 116.45 (at most 160), and the four parts at their caps end near 116.4 of the 160 API
ceiling. Without them: 145.30, still under 160 and under the 150 warning.
