# Live negotiation session: a thin option, priced (draft, 2 December 2026 23:20 to 23:50 +0300)

Answer to Seckin's 23:19 question ("must the live session be this expensive?"). Pricing only: nothing launched,
spent, built or committed. No card, item, reply, label or score opened. Figures are **measured** (with record) or
**estimate**. Cap rule used throughout: cap = hold minutes x 0.0419 USD (1.29 an hour x 1.3 x 1.5 / 60).
Billed rate: 1.29 USD an hour = 0.0215 USD a minute (one gpu_1x_a10).

Full plan priced against: docs/loop/stages/drafts/LIVE_NEG_SESSION_PLAN_20261202.md revision 2 (D-1201, D-1202,
D-1203): build T0 + 38 to 46 h; rented at caps 36.47 (expected 18 to 22); API cap 20; January 31.44 at caps plus API
about 15 (needing about 20 more rented money above the 800 ceiling unless the beta comes in under 18.5).

**Status: the thin option below is the beta plan** (Seckin 23:20, relayed G-20261202-2323: "canlı oturum betada
KÜÇÜK deneme olsun"). The full plan of 16:29 moves to 1.0 (section 1b). The 800 ceiling stays, but the beta stays
inside 750 if it fits. The start is still one SORU to Seckin ("canlı oturum başlasın mı?") after the other beta work
has ended (D-1203 unchanged).

## 1. The beta plan: the thin option

### What it is
- One scenario: one development card (v2dev_1, picked by role S by seed and counts; the lead never opens it), or
  the demo-only card if role S's generation is approved later.
- One machine: one gpu_1x_a10 on the light path, through the existing #241 demo path (tools/demo241_launch_plan.py,
  start_demo241.cmd pattern, light_run.py `--keep-warm` across its own calls only, per G-20261202-2141; the last
  call without `--keep-warm`, then it ends). No second warm machine.
- Round 1 live: one reuse call gives side X's advice (Shimmer quote-checked, as attempt 4's QS arm) and the bare
  answer (B1) on the round's proposals; the quote gate and compose run on the laptop, unchanged.
- Rounds 2 and 3 replayed: recorded once at the rehearsal launch (their cards built by Python from declared move ids,
  the full plan's component 3), shown on screen as "recorded at the rehearsal of <date>, no model call".
- Players: no API driver. Moves are declared move ids typed by the presenter (or taken from the recording). API 0.
- No speed work (no kept-loaded engine, no one-wave, no carried proposals, no larger machine): the round clock is
  shown as it is.

### Round time (from measured figures)
| Source | Figure | Record |
|---|---|---|
| Attempt 4 chunks, 4 items each, groups b1, QS and QSR (hNN_qs: b1 plus system_advice; hNN_qsr: QSR system_advice), remote stage | 1339 to 3253 s a chunk, median 1776 s (10 chunks) | output/light_runs/NEGATT4_logs/h01 to h10.log `timing.remote` (**measured**) |
| Per item, remote stage (b1, QS and QSR, plus weights and env set-up of about 60 to 80 s an item) | 335 to 813 s, median 444 s (5.6 to 13.6 min, median 7.4) | chunk / 4 (**derived**) |
| Per item, run stage alone | 262 to 745 s, median 373 s | chunk run stage / 4 (**derived**) |
| Attempt 4 smoke, B1 on smoke_qs, cold machine | 967.6 s (16.1 min); smoke remote 1911.3 s, total 2359.0 s | DEMO241 report line 15; NEGATT4_logs/smoke.log (**measured**) |
| Warm call overhead (#241, documents) | start-up 27 to 28 s | DEMO241_logs/report.md calls 2 and 4 (**measured**) |
| Cold start-up | 579 s (#241); attempt 4 activation 159 to 396 s plus launch request 48.8 to 254.6 s, median 84.7 s (smoke 51.7 s) | DEMO241 call 1; NEGATT4 logs (**measured**) |

**Expected live round, warm machine: about 5 to 7 minutes (estimate: run stage less the QSR share, which the live
round does not run), gate and compose on the laptop about 1 minute more.** Conservative ceiling: 7 to 9 minutes
(range 6.5 to 14.5, the remote stage with QSR and set-up included). Cold first round adds about 10 minutes. The
smoke's B1 reading (967.6 s, 16.1 min) is under 20 minutes; only a cold first round at the worst reading (about 24 to
25 minutes) passes the 20-minute line. The round misses the full plan's proposed 4-minute line, which is why later rounds are replayed.

### Build (helpers in parallel, no rented spend)
| Piece | Reuses | Hours (estimate) |
|---|---|---|
| Role S stages one v2dev_1 card in attempt 4's form (D-1228's N3 route) and the appended-round cards from move ids | attempt 4 stager, card validator | 1.5 to 2 |
| Thin driver: one reuse call per round through light_run, read answers, run neg_quote_gate.py and neg_quote_compose.py, write a round record with seconds per step | demo241_launch_plan.py, light_run.py | 2 to 3 |
| Round view: a static page per round record (live round 1, recorded 2 and 3, labels of section 4 of the full plan) | DEMO-A static builder pattern, not build_demo.py | 1.5 to 2 |
| Start files (CRLF, role_start_check PASS), fixture checks run singly | start_demo241.cmd | 1 |
| **Total** | | **6 to 8 helper hours, about 4 to 5 hours wall with 2 to 3 helpers** |

Not built: API player driver, counterpart view, desk routes and DESK_TEXT entries, resident engine, the scoped
800 guard row (see the money note below).

### Rented money (one A10; cap = hold x 0.0419)
| Launch | When | Hold | Cap (worst) | Expected billed | Expected USD |
|---|---|---|---|---|---|
| T1: one cold live round on the dev card, timing | beta | 60 | 2.51 | 20 to 27 min | 0.43 to 0.58 |
| T2: rehearsal: warm-up, round 1 live, rounds 2 and 3 recorded | beta | 90 | 3.77 | 45 to 65 min | 0.97 to 1.40 |
| T3: spare window (only if T1 or T2 fails) | beta | 90 | 3.77 | 0 if unused | 0 (up to 1.40) |
| **Beta** | | | **10.05** | | **1.4 to 2.0 (3.4 with the spare)** |
| Dress rehearsal | 6 January | 90 | 3.77 | 55 min | about 1.2 |
| Demo day, one machine started 45 min early | 10 January | 90 | 3.77 | 70 to 80 min | 1.5 to 1.7 |
| **January** | | | **7.54** | | **2.7 to 2.9** |
| **Thin, all** | | | **17.59** | | **4.1 to 6.3** |

API: **0** (moves typed by the presenter). Optional: Claude playing both sides through the API on the rehearsal
only, cap 3 (one session, about 3 USD is the full plan's own forecast, not measured).

**Within 750 with the current spend.** Spend about 709 at 23:10. Still queued tonight under D-1193 (worst at caps,
from PLAN_750 and the reserve): machine N 3.35, the rest of R 5.17, the causal local machines (L3, L4) about 5 each
at most, G2 if needed about 3, the clean install: about 709 + 3.35 + 5.17 + 10 + 3 = about 730.5 worst before the
live session. The beta's live session at caps is 10.05: about 742 of 750 with the guard's overrun and margin, so it
fits at worst caps with about 8 to spare; expected far lower (spend after the queue about 715 to 720, plus 1.4 to 3.4). Rule: the T1 and T2 launches
go only when the guard's own reading (committed spend plus running caps plus this cap) is under 750; they run one
after the other, never beside other work, so they never take one of the 4 machine slots (D-1232) from it. If the
reading at T0 leaves less than 10.05, T3 (the spare) is dropped first (cap 6.28), then T1's hold shortened to 45
(cap 1.89); only if even that does not fit is Seckin asked about the 800 row. The full plan's section 7 guard code
(scoped 800 row, with re-seal proofs for every sealed bundle) is therefore not built in the beta: about 3 to 4 hours
and a bound-file change saved. January's 7.54 at caps belongs to 1.0's budget and is asked then.

### Build steps in order (after the SORU answer, T0)
1. Role S request: stage one v2dev_1 card (seed, structure counts; retired from later v2dev_1 measurement by a
   DECISIONS line before first use) in attempt 4's form, and the appended-round card builder from move ids (Python,
   validator, D-716 lookup). In parallel:
2. Thin driver `tools/neg_live_thin.py`: per round one reuse call through light_run (purpose live-neg-thin),
   answers back, neg_quote_gate.py and neg_quote_compose.py unchanged, round record with seconds per step. Fixture
   check.
3. Static round view builder (own folder kind, labels of the full plan's section 4: "written by the model", "found
   in the text by Python", "recorded at the rehearsal of <date>, no model call", "warm machine, start-up not
   included"); DEMO-A text in CLAUDE.md and CLAUDE_REFERENCE.md names the folder. Fixture check.
4. Start files live_thin_t1.cmd and live_thin_t2.cmd (CRLF, role_start_check PASS), money read first.
5. T1 (one cold live round, timing), then T2 (rehearsal; rounds 2 and 3 recorded), then the recorded view built.
6. FOR_SECKIN: round seconds, money spent, the view's path; the beta's live session is closed.

### Time
After T0 (D-1193 items ended and Seckin's SORU answered): build T0 + 4 to 5 h; T1 T0 + 5 to 6 h; T2 T0 + 6.5 to
8 h; recorded rounds and view done **T0 + 8 to 10 h** (full plan: T0 + 38 to 46 h).

### What drops versus the full plan (one line)
Only round 1 is live (rounds 2 and 3 are a labelled replay), no Claude players (moves by hand), no speed work so the
round takes about 5 to 7 minutes on screen (7 to 9 at the conservative ceiling), no spare machine on the demo day (fallback is the recorded showing), and
no all-rounds-live go or no-go.

## 1b. What moves to 1.0 (the 16:29 full plan, LIVE_NEG_SESSION_PLAN_20261202.md revision 2)
- All rounds live: the speed windows L2 to L5 (model kept loaded, one wave, carried proposals, limits) and the
  all-live go or no-go.
- Claude playing both sides through the API (player prompts, counterpart view, API cap 20).
- The desk round view on token-gated routes with DESK_TEXT (EN, TR); the beta has a static view only.
- The demo-only card set generated fresh by role S (the beta uses one retired v2dev_1 card unless generation is
  approved anyway).
- The scoped 800 guard row and its code (section 7), if 1.0's money needs it.
- January: dress rehearsal and demo day on two machines (31.44 at caps plus API about 15), the second warm machine,
  the hall network test; with the thin form kept, January is 7.54 at caps instead.

## 2. Status of D-1193's '#312 plus two-sided simulation' (PLAN_750 items 8 and 9, machine N)

Line in PLAN_750_20261202.md: N, one A10, hold 80, cap 3.35, worst once ended 3.14, expected 1.8 (shared by items 8
and 9); simulation API walk-through cap 5 (own 160 ceiling). Planned at L2, expected about 20:50; not in tonight's
time list.

| Prerequisite (PLAN_750 L2 row and the two preregs) | State at 23:25 |
|---|---|
| G1 and machine A ended | G1 ended 23:07 (D-1238, 1.419 USD). Machine A (adapter items 6, 7): AL1 R4 stopped at its dry stage (23:08 note); no machine of A's is recorded running |
| Attempt 4's read time passed | read time 23:26 (D-1229, 20:38 note): passes now |
| #312 prereg committed before that read | **done**: CF312_PILOT_PREREG_20261202.md committed b8a8e52d at 15:17 (that commit adds only this file); tools/cf312_order.py is be9b5287 at 15:15 |
| #312 on-arm commit built and recorded | **not yet, and it comes before role S stages anything**: 87541262 with the three files of 6adabfbb applied, its digests still TO_FILL in CF312_PILOT_PREREG_20261202.md lines 38 to 49 |
| #312 items drawn | not yet: `cf312_order.py --expect-count 40 --seed 20261202` runs only after the read time |
| Role S's cf312 staged folder (on arm, attempt 4 form) | **no request drafted or placed** (no REQUEST_ROLE_S_CF312* in drafts) |
| Simulation: one v2dev_1 card staged by role S by seed | **no request drafted or placed**; NEG_SIM_DESIGN rev 2 (d774a12c) lists missing tooling: card picker by counts, counterpart view, stager, API walk-through runner, timing reader |
| Simulation design recorded | done (d774a12c, 15:18) |
| D-1232: at most 4 machines at once | N is one machine: needs one free slot at launch (the causal local arms also want slots) |

**Money tonight:** spend about 709 (23:10); D-1193's R reserve 6.59 less G1's 1.42 = 5.17 left. N's cap 3.35 gives
709 + 3.35 = 712.35, or 717.5 with the rest of R held; under 750 as long as the other running caps at N's launch stay
below about 30.8. The guard reads this at launch; it fits under every reading recorded tonight. The simulation's API
cap 5 is on the separate 160 ceiling (about 97 to 100 used).

**Can it run tonight:** #312 (item 8), yes: after 23:26, the lead first builds and records the #312 on-arm commit
(87541262 with the three files of 6adabfbb applied; its digests filled in CF312_PILOT_PREREG_20261202.md lines 38 to
49; about 20 to 30 minutes, estimate), runs cf312_order.py, then places one role S request (stage the on arm for the
drawn items and, in the same request, one v2dev_1 card in attempt 4's form for item 9's machine call), role S builds
(about 45 to 75 minutes), then one start file. **Expected: N launched about 01:05 to 01:45, ended about 02:25 to
03:05** (hold 80 is the hard end). Item 9's machine part fits on N only if role S can
stage the card in attempt 4's form without the missing picker and stager; else the PLAN_750 give-way 4 applies
(Shimmer advice call alone) or item 9 moves to tomorrow. The API walk-through needs the runner that is not built, so
it is not tonight (expected 3 December, after the runner, about 2 to 3 hours of build).

Not verified here: the current running machines and caps (read from the ledger by the lead at launch); whether role
S is free tonight; whether the cf312 on-arm commit (cf312/build 6adabfbb) is the one the prereg binds.

## 3. Seckin için kısa tablo

| | Tam plan (1.0'a kaydı) | İnce seçenek (beta planı) | Yalnızca kayıttan gösterim |
|---|---|---|---|
| Hazırlık süresi | 38 ile 46 saat (iş sırası bittikten sonra) | 8 ile 10 saat (4 ile 5 saati yapım) | 3 ile 4 saat |
| Kiralık makine, betada | en kötü 36,5 dolar, beklenen 18 ile 22 dolar | en kötü yaklaşık 10 dolar, beklenen 1,4 ile 2 dolar (yedek pencere kullanılırsa 3,4 dolara kadar) | 0 dolar, kayıt gerekirse yaklaşık 1 dolar |
| Claude kullanımı (API) | 20 dolara kadar | 0 dolar (hamleleri sunum yapan kişi girer) | 0 dolar |
| Ocak (prova ve gösteri günü) | makine en kötü 31,4 dolar artı API yaklaşık 15 dolar | makine en kötü yaklaşık 7,5 dolar, beklenen yaklaşık 3 dolar | 0 dolar |
| Ne gösterir | Bir senaryo, 3 tura kadar canlı; iki taraf da Claude ile oynar; hız iyileştirmeleri; yedek makine | Bir senaryo, ilk tur canlı (yaklaşık 5 ile 7 dakika, en fazla 7 ile 9), sonraki iki tur provadan kayıt; hamleleri sunum yapan kişi seçer | Bir turun tavsiyeleri ve alıntıları, kayıttan, hiç canlı model yok |
| Eksiği | Pahalı ve uzun | Yalnızca ilk tur canlı; ekranda tur saati olduğu gibi görünür | Canlılık yok; ayrıca gösterilebilecek bir kayıt henüz yok (deneme 4'ün maddeleri gösterime açılmıyor), kayıt için bir kez yaklaşık 1 dolarlık makine gerekebilir |

Recorded showing only, priced: build 3 to 4 hours (a static view builder over one saved round record, its fixture
check, the labels); 0 dolar if a displayable development round record exists, else one machine call of about 1
dolar (one A10, hold 60, cap 2.51, expected about 20 to 27 billed minutes, 0.43 to 0.58 USD) to record one round.

## 4. FOR_SECKIN için plan metni (Türkçe)

Canlı oturum betada küçük deneme olarak yapılacak. Tek senaryo, tek makine: ilk tur canlı, sonraki iki tur provadan kayıtla gösterilecek.
Hamleleri sunum yapan kişi seçecek, Claude oyuncu olarak kullanılmayacak. Bu yüzden API harcaması olmayacak.
Hazırlık yaklaşık 4 ile 5 saat sürecek, iki deneme çalıştırmasıyla birlikte toplam 8 ile 10 saat.
Kiralık makine en kötü durumda yaklaşık 10 dolar, beklenen 1,4 ile 2 dolar (yedek pencere kullanılırsa 3,4 dolara kadar). Bu tutar 750 sınırının içinde kalıyor, 800 sınırına gerek görünmüyor.
Canlı bir tur ekranda yaklaşık 5 ile 7 dakika sürecek, en fazla 7 ile 9 dakika. Hızlandırma çalışması yapılmayacak.
Tüm turların canlı olması, Claude ile oynanan iki taraf, yedek makine ve Ocak'taki tam gösteri 1.0 sürümüne kaldı.
Başlamadan önce diğer beta işleri bitince size "canlı oturum başlasın mı?" diye soracağız.
