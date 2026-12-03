# Attempt 4 cloud runner (P13; lead helper, 2 Dec 2026 17:45 +0300; route `lead` added 17:50 under D-1212)

Update under D-1212 (2 Dec 17:50 +0300): the stop-reasons change (cloud_reference_b1.py and its checks only, the
diff of negatt4/form against the lead tip) is on the lead branch: fix/negatt4-stop-reasons 73e5f715 in a worktree,
check 339 PASS alone there (cloud reference 191 of 191, steering 31 of 31, B1 path 58 of 58), merged as 849e4cc2.
At 849e4cc2: cloud_reference_b1.py 9a96fb36... (byte for byte the bound one), cloud_reference_b1_checks.py 3281b7eb...
(the prereg B12 pin), cloud_reference.py 01842549... (accepts the rule-4 line). Neither file is in the sealed runtime
file set (prepare_ordinary_final_run names only tools/loop/cloud_reference_spend.py), so no re-seal. The runner
gains route `lead` pinned to 849e4cc2 and those two blobs: nat4_cloud_run.py now
0bcc0b4cfcb78e465d144942073e3aca5effff3aefb2c711539e6c3432933989, proof test_nat4_cloud_run.py
19edaf2a9bfac5e120dbdf83380a583bcd4bb68ecad2c3e664605f3b6b68ffa4, 15 of 15 PASS (check 8 now uses an undeclared
name; check 10 runs the merge commit's own check_approval, which accepts; check 14 the lead pins equal the blobs at
849e4cc2 and the runner there carries NEG_STOPS_FILE). Role S needs a working copy at exactly 849e4cc2: bundle made and
verified, not placed, external/s05/NEG_ATT4_CLOUD/deliver/nat4_cloud_code.bundle (ref xfer/nat4-cloud-849e4cc2,
prerequisite 2a23674d, 4,119,307 bytes, SHA-256 c01bb4db683ba55933eec398a8e987bb5700b6c4a93f82fb9f6861a0889b3910).
RUN.json: `"route": "lead"` and `"code"` that working copy. Section 3's blocker is closed by this; the tables below
keep the first version's pins for the record (82134a26 and 23c5e8de are void).

Draft for the lead. Nothing run on real data, nothing placed in _xfer, no role started, no intent opened, nothing spent.
Source of every rule: docs/loop/stages/NEG_DEV_ATTEMPT4_PREREG.md B4 (cloud reference on B1's texts byte for byte, live
model id recorded), B6 (the cloud smoke with the smoke machine; the headline run only after the go), B7 item 1 (the
cloud's at-allowance count from stop_reasons.json), B9 (6,144 max tokens, max_retries 0, the role C intent), B10 (cloud
cap 3.5 under the API's own 160 USD ceiling, warning 150).

## 1. Files (outside git, pinned here)

| File | SHA-256 |
|---|---|
| external/s05/NEG_ATT4_CLOUD/nat4_cloud_run.py | 82134a266c90515908f8c319e3f676e52dfc521a1081b7ff5b7e8d20fa049701 |
| external/s05/NEG_ATT4_CLOUD/test_nat4_cloud_run.py | 23c5e8de8b4e7e38103494a49f3a7e92d8c6aba89efac5515d039a236bafa4bc |

Based on attempt 3's external/s05/NEG_ATT3_CLOUD/nat3_cloud_run.py, re-pinned to attempt 4's files:
- parts `smoke` (NAT4_cloud_smoke_prompts.json, 4 calls, cap 0.40) and `headline` (NAT4_cloud_prompts.json, 40 calls, cap
  3.10), 3.50 together (B10); `--max-calls` the part's item count; the prompts file's own allowance (6,144);
- unpaid `precheck-smoke` and `precheck-headline`: every check up to the first call, no key, no provider call, written
  to NAT4_CLOUD_<PART>_PRECHECK.json; the paid part runs the same checks first;
- the code tree pinned by a declared route: HEAD and the SHA-256 of cloud_reference_b1.py and cloud_reference.py;
- the prompts digest held to RUN.json (copied by the lead from the build hand-back's DECISIONS line) and to role S's
  NAT4_HANDBACK.json, with the item and prompt counts;
- approval: exactly one heading naming the part's words with exactly one line "Onay: kural 4, D-<n> (<time>)" under
  it; any "Seckin: evet" line in the copy is refused; then the tree's own cloud_reference.check_approval is run on the
  copy in a child process, unpaid, and its refusal stops the part before any call;
- deprecation check of the day: RUN.json `deprecation_checked` in the runner's form with today's local date, else
  refused before any call; the runner itself then resolves the live model and reads its record for a deprecation
  field before its first call (cloud_reference_b1.run_negotiation: `cr.resolve`, `cr.model_record`);
- the hand-back adds the at-allowance count read from stop_reasons.json (`max_tokens`), the SHA-256 of texts.json and
  stop_reasons.json (both stay in role S's work folder), the approval heading and line, the route, the deprecation
  reading.

## 2. Fixture proof

`py -3.12 -X utf8 -B test_nat4_cloud_run.py`, run 2 Dec 17:43 +0300 on the laptop: 14 of 14 PASS, "ALL PASS". Synthetic
prompts files and a stub runner (no key, no provider, no real item):
1. precheck passes on a rule-4 copy, the runner not called;
2. paid smoke with the stub: DONE, 4 calls, at allowance 1, stop reasons hashed, the rule-4 line recorded;
3. paid headline: 40 calls, cap 3.10;
4. a copy holding "Seckin: evet" is refused before any call;
5. a deprecation reading of another day is refused before any call;
6. a prompts digest other than RUN.json and the hand-back is refused;
7. neutralised: a runner file other than the route pin is refused;
8. an undeclared route is refused;
9. one run id for both parts is refused;
10. real code, by git archive into throwaway trees: the bound commit 87541262's own check_approval refuses the rule-4
    copy (it asks for "Seckin: evet"); the lead tip's accepts it (two checks);
11. a tree whose check_approval refuses the rule-4 line stops the part at `approval`, before any call;
12. the bound route's pins equal the committed blobs at 87541262 (cloud_reference_b1.py 9a96fb36...,
    cloud_reference.py 11a8ea21...);
13. caps 0.40 and 3.10 make 3.50; max calls 4 and 40.

## 3. Blocker: no declared route can run today (lead decision needed)

- Route `bound` (87541262, the only route declared): its cloud_reference_b1.py writes stop_reasons.json (needed by B7
  item 1), but its cloud_reference.check_approval accepts only "Seckin: evet (<time>)" (proof 10). Under the rule-4
  line the precheck stops at `approval` (proof 11), unpaid. Writing an evet line is not allowed (D-1205).
- The lead tip (cloud_reference.py 018425499c..., with 30cde59b's rule-4 acceptance) accepts the line, but its
  cloud_reference_b1.py (0973078b...) has no stop_reasons.json and no at_allowance count: the attempt 4 change is on
  negatt4/form only (git diff 87541262 HEAD: NEG_STOPS_FILE and the stops dict absent at HEAD). A lead-tip run would
  leave the cloud's at-allowance line of B7 item 1 with no source.
- Smallest fix, for the lead to decide (not done here): bring the negatt4/form stop-reasons change of
  cloud_reference_b1.py (and its checks, cloud_reference_b1_checks.py) onto the lead branch as its own commit, then
  add a route `lead` to ROUTES pinned to that commit and its two blobs, re-run this proof, and record the new runner
  digest. The cloud tool then runs from the lead tip as light_run does (D-1207), on the B1 texts built at 87541262.

## 4. Cap note (not a change)

The runner starts a call only when spent plus that call's worst case (its input plus 6,144 output tokens at 25 USD per
million, about 0.15 plus about 0.05) fits under the part's cap. With the headline cap 3.10 all 40 calls start as long
as the average call costs at most about 0.074 USD (39 x c + 0.20 <= 3.10). Attempt 3 averaged 0.056 a call (2.02 USD
for 36 calls at a 2,048 allowance); attempt 4's replies are longer (the checklist and a quote on every entry), so a
cut near the last calls is possible. Any cut gives QS "no claim (cloud cut)" (B7 item 9). Raising the cap is a prereg
change (B10) for the lead; the API room at 17:13 was 160 - 125.30 = 34.70 USD.

## 5. FOR_SECKIN heading text (one copy file per part; the lead fills the time from Get-Date and the decision id)

Smoke part:

```
## <YYYY-MM-DD HH:MM +0300>: Bilgi: NEGATT4 CLOUD smoke, müzakere denemesi 4, bulut karşılaştırma kolunun 4 çağrılık deneme parçası
- 1 Aralık kurallarının 4. maddesiyle onaylı, sorulmaz, bilgi içindir: yalnız karşılaştırma için bulut kolu; tavan 0,40 dolar, Claude API'nin 160 dolarlık tavanının içinde. Onay satırını lead yazdı.

Onay: kural 4, D-<n> (<2 Aralık HH:MM>)
```

Headline part (only after the smoke go is written in DECISIONS.md, B6 item 4):

```
## <YYYY-MM-DD HH:MM +0300>: Bilgi: NEGATT4 CLOUD headline, müzakere denemesi 4, bulut karşılaştırma kolunun 40 çağrılık asıl parçası
- 1 Aralık kurallarının 4. maddesiyle onaylı, sorulmaz, bilgi içindir: yalnız karşılaştırma için bulut kolu; tavan 3,10 dolar, iki parça birlikte en çok 3,50 dolar, Claude API'nin 160 dolarlık tavanının içinde. Onay satırını lead yazdı.

Onay: kural 4, D-<n> (<2 Aralık HH:MM>)
```

D-<n> is the lead's decision line that records the cloud part's launch (rule 4 standing approval); the line must match
`Onay: kural 4, D-<digits> (<time>)` exactly, with nothing after it. No "Seckin: evet" line is ever written under these
headings (D-1205).

## 6. Order at launch (for the steps file)

1. The deprecations page read that day; `open-role-c` intents for both parts (caps 0.40 and 3.10, seckin-approved the
   part's words); RUN.json written with the route, the two run ids, the credit left, the deprecation reading, the two
   copy names and the two prompts digests from the build hand-back.
2. `--part precheck-smoke` (unpaid) on role S's side; PRECHECK_PASS read.
3. `--part smoke` with the smoke machine (P12 checked first).
4. After the smoke go line: `--part precheck-headline`, then `--part headline`.
5. The lead appends each spend.jsonl (tools/loop/cloud_reference_spend.py append-handed-back) before its next paid run
   or launch.
