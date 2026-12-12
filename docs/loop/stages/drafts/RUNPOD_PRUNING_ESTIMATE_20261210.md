# RunPod: what goes to the persistent disk, and the renewed cost estimate (10 December 2026)

Read only. Sizes come from OneDrive file lists (no data file downloaded) and the saved offload manifests. Prices are RunPod's public pages. No RunPod API call, no account page, nothing created, nothing spent, nothing deleted. GB means 10^9 bytes. Labels: **measured** (record named), **public** (URL named), **estimate** (basis named).

**Result.** A 30 GB network volume in Secure Cloud, 2.10 USD a month, holding four model folders fetched from the hub. Of about 473 GB on OneDrive nothing large is uploaded to RunPod: only about 0.15 GB of adapters plus small per-run inputs, all of which exist in the checkout. Recommended card: RTX A5000, 0.27 USD an hour (Lambda A10: 1.29), on one condition: the runs must fit in about 25 GB of machine RAM, which is not measured (section 2.4).

## 1. Pruning table

### 1.1 lambda-shimmer-filesystem-20261209 (739 files, 189.2 GB)

| Item | GB | On RunPod? | Why, and the smallest form |
|---|---|---|---|
| image/model (4 archives) | 19.22 | The content yes, the archives no | Qwen2.5-7B 4-bit 5.56, Phi-4 4-bit 9.10, Phi-3.5-mini 4-bit 2.27, bge-m3 2.29. All four are in the light-run pin. Fetch from the public hub straight into the volume at the pinned revisions and check SHA-256 against the pin. Checked on the hub's public API today for all four: not gated, and the pinned revision is the current one. For bge-m3 fetch only the pinned files: the hub also holds a .bin and an ONNX copy, 4.5 GB unused. OneDrive stays the fallback. |
| assets-750cf50d tar | 22.25 | No | **Duplicate:** the same four models (19.22) plus the wheels (3.03). |
| assets-b9882e77 tar | 36.86 | No | Larger than 750cf50d by 14.61 GB, which the records tie to OLMo, the synthetic-item generator and labeller (the archive itself was not opened). Needed only if an OLMo pass returns; then fetch that model from the hub (+14.6 GB, a 50 GB volume). |
| image/env (4 layers) | 23.00 | No | **Duplicates:** four copies of one environment. 24,966 files each, 58 differ between any two, the ones sampled being launcher scripts and RECORD files that carry the folder path. Becomes one Docker image built from pinned versions. |
| image/wheels | 3.03 | No | Also inside both assets archives. Input to the image build; pinned versions install from the public indexes. |
| projects (585 archives) | 77.26 | No | **Near-duplicates:** one code-tree snapshot per sealed launch, 131.6 to 132.2 MB each. A light run sends about 5.3 MB of code instead (measured, median of 122 uploads). Keep on OneDrive as provenance. |
| work.tar (trained LoRA) | 6.10 | No | Mostly training checkpoints (91 of 126 members). Only its two final adapter folders would ever travel, and only for an ablation of that adapter. |
| causal_leakage.tar | 1.32 | No | A finished check's inputs and fingerprints. |
| light.tar, gate_runs | 0.16 | No | Lambda run remains. |
| _manifests | 0.02 | No | Proofs of the copy. |

### 1.2 The other OneDrive copies

| Item | GB | On RunPod? | Why |
|---|---|---|---|
| laptop-disks: Docker disk | 107.56 | No | A laptop image store. The RunPod image is built fresh; RunPod takes an image from a registry, not a disk file. |
| laptop-disks: Ubuntu disk | 46.85 | No | Laptop Linux; no run uses it. |
| google-drive: Shimmer_backups | 122.77 | No | Backups only. Contains 19.17 GB of unfinished files (.partial, .writing), 15.37 GB of older dated versions of the same 75 parts, and 3.01 GB of wheels already counted above. |
| google-drive: the rest | 4.57 | No | Personal and coursework, never to a rented machine. |
| laptop-parts (still growing) | 1.86 | No | Evidence of finished runs. |

### 1.3 What does go to RunPod

| Item | GB | From |
|---|---|---|
| Four model folders | 19.22 | hub, into the volume |
| Two tuned adapters (checkpoints 168 and 896) | 0.14 | the checkout (S3 upload or with the job) |
| Code and items per run | about 0.005 a run | the checkout, as now |
| Results waiting to be fetched, working room | 3 to 5 | made on the machine |
| **Total** | **about 23 to 25** | |

Answer keys, held items and credentials do not go, as before.

## 2. Volume, image, start-up, runs

### 2.1 Volume
- **30 GB, standard, Secure Cloud: 30 x 0.07 = 2.10 USD a month** (public [1][2]), billed hourly whether or not a pod runs. It can grow but never shrink [2], so start at 30. With OLMo: 50 GB, 3.50 USD.
- Lambda's file system cost about 35 USD a month for the same work (FOR_SECKIN.md, the delete question of 9 December). Uploading the whole 189 GB would be 13.25 USD a month.
- Network volumes exist only in Secure Cloud [2], so Community prices (A5000 0.16) do not apply.
- Choose a data centre that has both A5000 stock and the S3 file interface [3]; stock was not read.
- Keep nothing unique on the volume: at a zero balance pods stop, storage keeps charging, and an unpaid volume may be lost [4].

### 2.2 Docker image
- Main image: about **6.5 GB unpacked, 3.5 GB to pull** (estimate: the measured environment 5.75 GB unpacked and its wheels 3.03 GB, plus a base). No weights inside (BAKE_WEIGHTS=false, already in the Dockerfile).
- vLLM needs a second environment with its own torch. Built as a second image, about 13 to 15 GB unpacked (estimate, not measured), used only by runs that need it. Leave it out of the first trial.
- An image cannot be built inside a RunPod pod [5]; it must be built elsewhere, and the laptop's Docker disk is gone. Where to build it is an open setup choice.

### 2.3 Time to start and load

| Step | Lambda A10, measured median (about 105 to 117 runs) | RunPod, estimate |
|---|---|---|
| Machine ready | 3.8 min | 2 to 5 min, image pull included (no official pull-time figure found) |
| Environment | 1.5 min | 0, in the image |
| Weights from the store | 3.8 min | 0.8 to 1.6 min: 19.2 GB at 200 to 400 MB/s [2] |
| **Ready for the first call** | **about 9 min** | **about 3 to 7 min** |
| First set-up, once | not applicable | about 30 min, fetch and hash check |

The card load itself is in the run time in both columns. At 200 to 400 MB/s the largest model (9.1 GB) reads in 23 to 45 seconds.

### 2.4 Which card

| Card, Secure Cloud | USD an hour [1] | Memory speed, GB/s | View |
|---|---|---|---|
| **RTX A5000, 24 GB** | **0.27** | 768 [6] | **Recommended.** Same generation and memory size as the A10 (600 GB/s [6]), about 12 percent less raw compute. |
| A40, 48 GB | 0.59 | 696 | **Fallback** if machine RAM or card memory is short. |
| RTX 4090, 24 GB | 0.89 | 1,008 | 3.3 times the A5000's price; cannot be 3.3 times faster on memory speed (1.3 times). Only where waiting matters, as on a demo day. |
| L4, 24 GB | 0.69 | 300 | No: dearer and slower. |
| A10 | not offered [7] | 600 | The measured reference. |

**The condition.** RunPod lists the A5000 with 8 or 9 vCPUs and 25 GB of RAM [8]. The light-run pin asks for at least 30 CPUs, 204 GB of RAM (43 GB available at run time), a card named "A10" and 23.0 GB of card memory. Our code would refuse the A5000 today. Those limits describe the Lambda machine, not a measured need, so the first trial must measure the RAM peak. If it passes about 20 GB, take the A40.

### 2.5 Hours and cost per planned run
Hours are Lambda A10 hours carried over one to one; the A5000's speed on this code is not measured. Rate 0.28 (0.27 plus a 40 GB container disk, 0.0055 an hour). A40 column: 0.60.

| Run | Hours | A5000 USD | A40 USD | Basis |
|---|---|---|---|---|
| First trial: set-up, then a small run already measured on Lambda | 4 (2 to 6) | 1.1 (0.6 to 1.7) | 2.4 | Estimate. Suggested repeat: ContraDoc, 14 documents, both arms, 1.8 machine hours and 2.32 USD on Lambda (PER_ITEM_TIME_COST_20261209.md) |
| Live negotiation simulation (#373) | 1.1 to 1.5; at most 4.0 | 0.3 to 0.4; at most 1.1 | 0.7 to 0.9; at most 2.4 | LIVE_SESSION_THIN_OPTION_20261202.md: T1 and T2, spare window in the maximum. Still that document's "thin" form |
| Beta final tests | 28.7; at most about 69 | 8.0; at most 19 | 17; at most 41 | Recorded 32.1 + 4.9 USD at 1.29 an hour (AFTER_V1_PLAN.md). Maximum from measured per-item costs, bare model included for ContraDoc and SciTab: 115 documents, 182 claims as if each had its own table, 32 negotiation items |
| Ablations, small samples | 26 to 51 | 7 to 14 | 15 to 31 | 5 to 10 ablations of one negotiation round each (6.6 USD, 5.1 hours on Lambda). **The number is not fixed** (#305); D-1393 says about 15 USD |
| **All four, A5000, plus one month of storage** | **about 65** | **about 20 (at most about 39)** | about 41 (64 to 80 at most) | Ablations taken as 6 (about 8.6 USD); in the A5000 maximum, 15 |

Claude reading sessions and the cloud model's API cost are not here; on negotiation runs they cost more than the machine.

## 3. Old and new, side by side

**No complete RunPod estimate exists in the records.** I searched DECISIONS.md, FOR_SECKIN.md, SUPERVISOR_INBOX.md, LOOP_STATE.md and supervisor_reads. G-20261210-1339 speaks of "the current estimate", but no record holds its figures; it may be in the supervising chat only. Old volume size, image size, start time and per-run hours for RunPod: none.

| | Old, as recorded | New (10 December) |
|---|---|---|
| A5000, Secure, per hour | about 0.22 (FOR_SECKIN.md, 13 November) | 0.27 |
| Remaining spend on RunPod | 55 to 90 USD (D-600, 13 November). **Different scope:** the work left then, so not comparable | about 20, at most about 39, for the four runs above |
| Ablations | about 15 USD (D-1393, 9 December), no calculation recorded | 7 to 14; keep 15 as the ceiling |
| Storage per month | no RunPod figure (Lambda: about 35) | 2.10 |
| Image, start-up | no RunPod figure (Lambda: about 9 min to ready) | 3.5 GB pull; about 3 to 7 min |
| The same 65 hours on Lambda | about 84 USD, plus about 35 a month storage | about 18 USD, plus 2.10 a month storage |

What pruning itself saves: storage, 13.25 to 2.10 USD a month. The rest of the fall comes from the cheaper card, not from pruning.

## 4. Assumptions and what is not measured
1. **A5000 speed** on this code. Thirty percent either way moves the four-run total by about 5 USD.
2. **Machine RAM** (section 2.4). If it fails, the total roughly doubles on the A40.
3. **Same answers on another card.** The trial must test this. D-389 forbids comparing arms across machine types, so whatever is set beside a new figure must be run on the same card.
4. **Adapter work.** Image id, paths, hardware limits and the launch, close and reaper tools are Lambda's. Building them costs time, not rent; hours not estimated.
5. **Stock.** One-off pods can meet a busy card. A volume ties work to one data centre, so confirm A5000 stock there first.
6. **Final test size** is the November record (115, 182 and 32 items); beta may change it. Sealed runs may cost more than the light path.
7. The pricing page's Community column came from the page's structured data; it is not used in any cost.

### Sources, all read 10 December 2026
- [1] https://www.runpod.io/pricing, https://docs.runpod.io/pods/pricing, https://www.runpod.io/gpu-models/rtx-a5000, https://www.runpod.io/gpu-models/rtx-4090, https://www.runpod.io/gpu-models/l4, https://www.runpod.io/gpu-models/a40
- [2] https://docs.runpod.io/storage/network-volumes
- [3] https://docs.runpod.io/storage/s3-api
- [4] https://docs.runpod.io/accounts-billing/billing.md
- [5] https://docs.runpod.io/tutorials/pods/build-docker-images
- [6] https://www.gpuperhour.com/compare/a10-vs-rtx-a5000 (third party, search extract)
- [7] https://docs.runpod.io/references/gpu-types
- [8] https://runpod.io/secure-cloud, https://landing.runpod.io/gpu-instance/pricing (search extracts)

## 5. Türkçe özet
RunPod'da 30 GB'lık kalıcı disk yetiyor; ayda 2,10 dolar. OneDrive'daki yaklaşık 473 GB'dan büyük hiçbir şey taşınmıyor: modelleri internetten doğrudan diske indireceğiz. Arşivlerin çoğu zaten birbirinin kopyası.

Önerim RTX A5000, saati 0,27 dolar; Lambda'da 1,29 dolardı. Tahminler: ilk deneme 1 dolar, müzakere simülasyonu 0,3-0,4 dolar, betanın son testleri 8 dolar (en çok 19), ablasyonlar 7-14 dolar. Bir aylık diskle toplam yaklaşık 20, en çok 39 dolar. Aynı işlerin makinesi Lambda'da yaklaşık 84 dolar tutardı.

Kayıtlarda tam bir eski RunPod tahmini yok; yalnızca ablasyonlar için 15 dolar ve kasımdan, kapsamı farklı bir 55-90 dolar var.

En büyük belirsizlik bellek: A5000'in 25 GB'ı yetmezse A40'a geçeriz, toplam iki katına çıkar. Bunu ilk denemede ölçeceğiz.
