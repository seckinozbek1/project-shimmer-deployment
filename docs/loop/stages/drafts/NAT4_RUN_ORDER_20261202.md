# Negotiation attempt 4: run order after the smoke (lead draft, 2 Dec 2026 19:05 +0300)

Prereg docs/loop/stages/NEG_DEV_ATTEMPT4_PREREG.md, FINAL at 14b20fd8 (file SHA-256
3694741ecaaa980bd0c1387f790d356e9c230d4dc0cb16186cadd0d2ebfc6cfa); D-1207, D-1210, D-1212. Nothing here is placed,
started, launched or spent. Request drafts at 9d08b03c; tools at 696f5a4f and earlier.

## 0. Where things stand

- Smoke machine: output/light_runs/NEGATT4/light-20261202T181214-87541262, remote_exit 0, smoke_qs 0, smoke_qsr 0,
  T0 18:13:04, terminated (remote 1911 s, total 2359 s). results.tar.gz SHA-256
  ee3fa5114cc3f2defe35e8fc0fcace0f72658732ba3b745d1b296c8bf27cdff4 (87,201 bytes). Both replay measurements complete,
  their prompts digests equal to the build hand-back's (smoke_qs fab803c1, smoke_qsr 5c5f08b1).
- Cloud smoke: not run yet. The prereg orders it "with the smoke machine" and the go covers four arms (B1, QS, QSR,
  cloud), so the go cannot run before it. Order now: cloud smoke, then the go, then the waves with the headline cloud.
- Guard at 19:04 (read only, nat4_wave.guard_reading): spend 684.89, 0 running, committed 685.04, ceiling 750 (D-1164).
  Ten chunk machines at caps: 685.04 + 10 x 4.7795 + 9 x 0.1505 = 734.19, inside 750 (15.8 left). Each wave fits on
  its own reading; committed after each wave at caps: W1 699.7, W2 714.5, W3 729.1, W4 733.9.

## 1. Cloud smoke (P13, paid, cap 0.40 USD, rule 4)

1. Deprecation reading of the day (read 2 Dec 2026 from the page; claude-opus-4-8, the LEGAL_ANALYST seat, Active,
   retirement not sooner than 28 May 2027):
   `https://platform.claude.com/docs/en/about-claude/model-deprecations, 2026-12-02, not deprecated`
   The runner refuses another date: if the run slips past midnight, read the page again and write the new date.
2. Write the FOR_SECKIN heading (time from Get-Date, D-<n> the lead's decision line for this launch):

   ```
   ## <YYYY-MM-DD HH:MM +0300>: Bilgi: NEGATT4 CLOUD smoke, müzakere denemesi 4, bulut karşılaştırma kolunun 4 çağrılık deneme parçası
   - 1 Aralık kurallarının 4. maddesiyle onaylı, sorulmaz, bilgi içindir: yalnız karşılaştırma için bulut kolu; tavan 0,40 dolar, Claude API'nin 160 dolarlık tavanının içinde. Onay satırını lead yazdı.

   Onay: kural 4, D-<n> (<2 Aralık HH:MM>)
   ```

   Never a "Seckin: evet" line under it (D-1205).
3. Open the intent, from the main checkout:
   `py -3.12 -X utf8 benchmark/baselines/cloud_reference_b1.py open-role-c --cap-usd 0.40 --seckin-approved "NEGATT4 CLOUD smoke"`
   It prints role_c_run_id (role-c-<12 hex>).
4. Write the run file and the copy (refuses an existing file, a missing or doubled rule-4 line, an evet line):
   `py -3.12 -X utf8 external\s05\NEG_ATT4_CLOUD\make_nat4_run.py --part smoke --run-id <role-c id> --credit-usd <API credit left>`
5. Place (dry run first; scratchpad tool, proof 37/37):
   `py -3.12 -X utf8 <scratchpad>\place_nat4_cloud.py --part smoke --dry-run`, then without `--dry-run`.
   It makes lead_to_S\gen\NAT4_CLOUD (exclusive) with nat4_cloud_run.py (0bcc0b4c), nat4_cloud_code.bundle (c01bb4db),
   RUN_smoke.json, FOR_SECKIN_copy_smoke.md, and REQUEST_ROLE_S_NAT4_CLOUD_SMOKE.md cut and stamped.
6. Add `start_s_nat4_cloud_smoke.cmd` to role_starts\ALLOWED_STARTS.json, run role_start_check on the real file
   (PASS expected once placed), start through role_starter.py.
7. Read S_to_lead\NEGATT4\S_NAT4_CLOUD_SMOKE.json and CLOUD_SMOKE\NAT4_CLOUD_SMOKE_DONE.json (exit codes, counts, cost).
   Append the spend before any other paid run or launch:
   `py -3.12 -X utf8 tools\loop\cloud_reference_spend.py append-handed-back <S_to_lead\NEGATT4\CLOUD_SMOKE\spend.jsonl>`

## 2. Smoke go (P14, unpaid)

1. `py -3.12 -X utf8 <scratchpad>\place_nat4_smoke_go.py --dry-run`, then without `--dry-run`. It makes
   lead_to_S\gen\NAT4_SMOKE_GO (exclusive) with smoke_results.tar.gz (ee3fa511), nat4_smoke_spec.py (e1fc48f1),
   nat4_smoke_go.py (d49d6bad), and REQUEST_ROLE_S_NAT4_SMOKE_GO.md (draft 267f5c37) cut and stamped.
2. Allow-list and start `start_s_nat4_smoke_go.cmd` (guards: the cloud smoke DONE and HANDBACK files, the bound copy
   S\trees\NEGATT4\wt, the smoke set; SMOKE_GO and S\NEG_ATT4\smoke_go must not exist yet).
3. What the go decides (B6): per arm, a mechanical go or no-go only: (a) provenance exact, (b) no_reply 0 over the 4
   smoke items, (c) the known reading sample passes, (d) the oddity alarm silent, (e) the retrieval block in every QSR
   prompt and in no other arm's. Coverage is printed per arm, never a gate. Exit 0 all go, 2 an arm no-go, 4 a
   malformed spec. Any arm no-go: no chunk machine and no headline cloud run; the smoke's replies are still scored
   (B6 items 2 to 4).
4. DECISIONS.md line before the first chunk launch: the go per arm, the smoke_go.json SHA-256 (the value for
   nat4_wave.py and nat4_rows.py `--expect-smoke-go-sha256`), the planned first launch C and R = C + 3 + 211 minutes.

## 3. Chunk waves (P16) and the headline cloud, both right after the go line

Each wave by nat4_wave.py (3af840ac, proof 8/8): it refuses unless smoke_go.json is at the given SHA-256, all four arms
go and the reading sample passed, the pins hold (light_run fd87235d, light_remote 749f25de, staged_digests f3ba0cad),
and committed + n x 4.7795 + (n - 1) x 0.1505 stays within 750 on the guard's reading at that moment. It starts one
light_run per chunk (hold 114, run 78, item 56, B1 arm, the D-1207 component text), 8 s apart, logs in
output\light_runs\NEGATT4_logs\<chunk>.log, and writes wave_<N>_<time>.json.

| time | command |
|---|---|
| C | `py -3.12 -X utf8 external\s05\NEG_ATT4_LIGHT\nat4_wave.py --wave 1 --smoke-go <smoke_go.json> --expect-smoke-go-sha256 <sha>` (h01 h02 h03) |
| C | headline cloud: steps 4.1 to 4.4 below, with wave 1 |
| C + 1 min | the same with `--wave 2` (h04 h05 h06) |
| C + 2 min | `--wave 3` (h07 h08 h09) |
| C + 3 min | `--wave 4` (h10) |

`--dry-run` first on wave 1 prints the reading and the commands without starting. A refused single start is run again
alone with `--only hNN` in its wave's place (B9); nothing is retried automatically.

Read time: R = C + 3 + 211 minutes (last launch + 211). Fetch fallback for any chunk: its launch + 201 minutes.
Example if the go line is written at 19:45 and C = 19:47: waves 19:47, 19:48, 19:49, 19:50; fallbacks 23:08, 23:09,
23:10, 23:11; R = 23:21.

## 4. Headline cloud (P13, paid, cap 3.10 USD, rule 4), with wave 1

1. Heading (same rules as 1.2):

   ```
   ## <YYYY-MM-DD HH:MM +0300>: Bilgi: NEGATT4 CLOUD headline, müzakere denemesi 4, bulut karşılaştırma kolunun 40 çağrılık asıl parçası
   - 1 Aralık kurallarının 4. maddesiyle onaylı, sorulmaz, bilgi içindir: yalnız karşılaştırma için bulut kolu; tavan 3,10 dolar, iki parça birlikte en çok 3,50 dolar, Claude API'nin 160 dolarlık tavanının içinde. Onay satırını lead yazdı.

   Onay: kural 4, D-<n> (<2 Aralık HH:MM>)
   ```

2. `py -3.12 -X utf8 benchmark/baselines/cloud_reference_b1.py open-role-c --cap-usd 3.10 --seckin-approved "NEGATT4 CLOUD headline"`
3. `py -3.12 -X utf8 external\s05\NEG_ATT4_CLOUD\make_nat4_run.py --part headline --run-id <role-c id> --credit-usd <API credit left>`
   (the deprecation reading must be of that day; read the page again after midnight).
4. `<scratchpad>\place_nat4_cloud.py --part headline` (dry run first; it adds RUN_headline.json,
   FOR_SECKIN_copy_headline.md and REQUEST_ROLE_S_NAT4_CLOUD_HEADLINE.md, each exclusive), allow-list and start
   `start_s_nat4_cloud_headline.cmd` (guards: S\trees\NAT4_CLOUD\wt, the cloud smoke DONE, SMOKE_GO\smoke_go.json).
5. Append its spend.jsonl as in 1.7.

Cap risk: 40 calls under 3.10 USD means an average of 0.0775 USD per call at most; the smoke's measured cost per call
(1.7) says whether the cap holds before 4.2 is opened. If it does not, the headline stops at its cap with a partial
result: decide before opening, not after.

## 5. Files

| file | SHA-256 | check |
|---|---|---|
| docs/loop/stages/drafts/REQUEST_ROLE_S_NAT4_CLOUD_SMOKE.md | 39128eab0884f842841d49e50f9e0851ccb9731ee8803ec89f66ba36e72b93a0 | role_start_check PASS (scratch copy), 10 commands allowed |
| docs/loop/stages/drafts/REQUEST_ROLE_S_NAT4_SMOKE_GO.md | 267f5c37fdf90ae910b7af37213694eaa04d1ba3ffdcee70d7f234a0d89be201 | PASS, 8 commands allowed |
| docs/loop/stages/drafts/REQUEST_ROLE_S_NAT4_CLOUD_HEADLINE.md | a3b7da15f2bf1c0df99623496c7c0d757186fa41be6242ea2723a422f70d1463 | PASS, 5 commands allowed |
| docs/loop/private/role_starts/start_s_nat4_cloud_smoke.cmd (private) | aaf0eebb513d0fc2189dd059f687c52bbf7c0030f2d95208c22dc7cf8988a407 | 26 CRLF lines, none joined |
| docs/loop/private/role_starts/start_s_nat4_smoke_go.cmd (private) | 1c0473095958ea2a51ee475125290a2d23331eca0e93862d99df4575e1cdc030 | 24 CRLF lines, none joined |
| docs/loop/private/role_starts/start_s_nat4_cloud_headline.cmd (private) | 6bae5eebfbeccd32a430c05cfb5110fb70c6650636b2dedae12f7783f8aece62 | 25 CRLF lines, none joined |
| external/s05/NEG_ATT4_LIGHT/smoke_go/nat4_smoke_spec.py | e1fc48f1666d0793fb5b2fc5b61c83bfd31cb618e44a8655fb4ab051447b3af2 | proof 7/7 |
| external/s05/NEG_ATT4_LIGHT/nat4_wave.py | 3af840ac9c555fb7c588925c56cd5ff7f3b1d346f01a63992c997e0eb97e49cf | proof 8/8 |
| external/s05/NEG_ATT4_CLOUD/make_nat4_run.py | c522f02da6c6da62cd9b4bad8c021ee02143cd2ce3a1d9485710783cce388d85 | proof 5/5 |
| external/s05/NEG_ATT4_CLOUD/nat4_cloud_run.py | 0bcc0b4cfcb78e465d144942073e3aca5effff3aefb2c711539e6c3432933989 | proof 15/15 |

On the real start files role_start_check FAILs only on the files not placed yet and on the earlier steps' outputs
(expected until each step's place script has run); run it again after placing and before starting.
