# Interface text check, English and Turkish (10 December 2026)

Asked by Seckin (G-20261210-1140): are the interface texts sound, natural Turkish and English, and consistent with the
research preview naming. A read-only check by a fresh Opus high agent; nothing was changed. 44 findings: wrong 12,
unnatural 16, consistency 15, typo 1.

Scope: scripts/ui/desk.html, docs/DESK_GUIDE.md, docs/DESK_GUIDE_TR.md, docs/GUIDE_EN.md, docs/GUIDE_TR.md read in
full; scripts/ui/console.html, demo.html, cloud_mode.js and localization_catalog.js (the console's Turkish table)
searched only for release names, em dashes and the terms the guides quote. Every desk key has an English and a
Turkish text; the desk files hold no em dash.

The main point: the desk and all four guides still call the current release "alpha" or "v1.0-alpha".

## scripts/ui/desk.html

Wrong
- L56 `alpha_head`: "Alpha prototype, below its accuracy targets." / "Alfa deneme sürümü, doğruluk hedeflerinin altında." Proposed: "Research preview (version 0.9.0), below its accuracy targets." / "Araştırma önizlemesi (sürüm 0.9.0), doğruluk hedeflerinin altında."
- L98 `privacy_sensitive_off`: "in this alpha" / "bu alfa sürümünde". Proposed: "in this research preview" / "bu araştırma önizlemesinde". Turkish also: "Sunucu Hassas bir incelemeyi, hiçbir dosyayı kullanmadan reddeder." Proposed: "Sunucu, Hassas bir incelemeyi daha hiçbir dosyaya dokunmadan reddeder."
- L102 `protection_inactive`: "in this alpha" / "Bu alfa sürümünde". Same replacement as L98.

Unnatural
- L117 `queued` (tr): "({mode} incelemesi, {privacy})" renders "geniş incelemesi". Proposed: "({mode} inceleme, {privacy})".
- L137 to L138 (tr): "sınav çalışması" / "sınavdır" (a school exam). Proposed: "test çalışması" / "testtir" (the console says "Mühürlü test").
- L113 `expected_value` (tr). Proposed: "{n} belge için yaklaşık {x} dk (daha önce biten {k} çalışmanın ortancasına göre belge başına {m} dk)."
- L114 `expected_none` (tr). Proposed: "daha önce bitmiş ve belge başına süresi ölçülmüş bir çalışma yok."
- L161 `cost_note` (tr). Proposed: "Bu çalışmanın maliyeti ve raporunun tamamı tam konsolda yer alır."
- L163 `findings_none`: "This does not certify a clean review." Proposed: "This does not mean the document has no problems." / "Bu, belgede sorun olmadığı anlamına gelmez."
- L173 `model_findings_h` (tr). Proposed: "Model bulguları, değişiklik önerisine dönüştürülmedi ({n})".
- L189 `decision_note` (en): "Recorded is not resumed:". Proposed: "Recorded does not mean resumed:".
- L196 to L197 `confirm_approve` / `confirm_deny` (en): "Approve for run {id}?". Proposed: "Approve the question from run {id}?" / "Deny the question from run {id}?".
- L69 `in_place` (en): "In place". Proposed: "Inputs already in place".

Consistency
- L137 `sealed_what` (tr): "Bkz. kullanım kılavuzu, bölüm 3." points at GUIDE_TR, but section 3 is in the desk guide. Proposed: "Bkz. sayfanın kılavuzu (DESK_GUIDE_TR.md), bölüm 3."
- L106 `err_sensitive_off` (en): "privacy layer"; every other key says "privacy protection".
- L195 `confirm_cancel` (tr): "Sonraki iş durur" against `cancel_note`'s "kalan işi". Proposed: "Kalan iş durur".
- L178, L192 (tr): "Kayıt" for the log. Proposed: "Günlüğün sonunu göster", "Günlüğün sonu ({n} satır)".
- L214 `defaultLabel` translates only DEFERRED; a timeout default of APPROVE or DENY shows in English on the Turkish screen.
- L54 `title` (tr): "Sade inceleme sayfası", while the console calls the desk "İnceleme masası".

## docs/DESK_GUIDE.md

- L3, wrong: "built for v1.0-alpha ... fixed after the alpha freeze, on 22 November 2026". Proposed: "built for the v1.0-alpha freeze of 22 November 2026 (an older naming scheme) and fixed after it; it is part of the research preview, version 0.9.0 (3 December 2026, tag v0.9-preview), a freeze of the code, not a release that met its targets."
- L21, wrong: "Alpha: keyless for local trial only (loopback);". Proposed: "In this research preview, keyless mode is for local trial only (loopback);".
- L48, consistency: "In keyless local mode the Token field is hidden." sits in step 5; move it to section 1.

## docs/DESK_GUIDE_TR.md

- L3, wrong: "v1.0-alpha için yapıldı ...". Proposed: "22 Kasım 2026'daki v1.0-alpha kod dondurması (eski adlandırma) için yapıldı ve sonra düzeltildi; 0.9.0 sürümlü araştırma önizlemesinin (3 Aralık 2026, etiket v0.9-preview) parçasıdır. Bu sürüm hedeflerine ulaşmış bir yayın değil, kodun dondurulmuş hâlidir."
- L15, wrong: "Alfa sürümü: kodsuz bağlantı...". Proposed: "Bu araştırma önizlemesinde erişim kodu istemeyen bağlantı...".
- L69, unnatural ("yerine" twice). Proposed: "Doğrulama kapısının 662 numaralı denetimi, sunucuyu bir deneme klasöründe, gerçek inceleme hattının yerini tutan bir deneme bileşeniyle başlatır."
- L37, consistency: "kuralı, kararı" against the desk column "Değerlendirme". Proposed: "kuralı, değerlendirmesi".
- L39, unnatural: "(yalnızca sırada ya da çalışırken)". Proposed: "(yalnızca sıradayken ya da sürerken)".

## docs/GUIDE_EN.md

- L40, wrong: "In this version (v1.0-alpha)". Proposed: "In this version (research preview 0.9.0)".
- L46, consistency: add "The console opens in English; opening a run switches it to that run's language." (the Turkish guide says it).
- L70, unnatural: "One run works at a time". Proposed: "Runs go one at a time".

## docs/GUIDE_TR.md

- L40, wrong: "Bu sürümde (v1.0-alpha)". Proposed: "Bu sürümde (araştırma önizlemesi 0.9.0)".
- L105, wrong (meaning differs from English): "tırnak içinde ve modelin adıyla verilir". Proposed: "tırnak içinde verilir ve modele ait olduğu belirtilir."
- L86, unnatural: "Çok turlu konum analizi". Proposed: "Çok turlu tutum analizi" (and the console table L278).
- L66, unnatural: "Kaynak malzemesi veya inceleme kuralları". Proposed: "Kaynak malzeme ya da inceleme kuralları" (and the console table L298).
- L70, unnatural: "Aynı anda yalnızca tek çalışma yürür". Proposed: "Çalışmalar sırayla, birer birer yürütülür".
- L7, consistency: "işletim kılavuzu" names RUNBOOK.md here and USER_GUIDE.md in DESK_GUIDE_TR L7. Proposed: "çalıştırma el kitabı" (RUNBOOK.md), "operatör kılavuzu" (USER_GUIDE.md).
- L116 against L117, consistency: "Değişiklik önerisine dönüşür mü" against the mark "Değişikliğe dönüştürülmedi". Proposed: the console table mark (L2047) "Değişiklik önerisine dönüştürülmedi".
- L84, typo: "tam hali". Proposed: "tam hâli".

## scripts/ui/localization_catalog.js (console Turkish table)

- L605, wrong: "Basit inceleme masası (yalnız İngilizce)"; the desk now has Turkish. Proposed: "Sade inceleme sayfası".
- L1981, house style: "Decide the existential editorial question [em dash] whether..." holds an em dash; it comes from config/agent_registry.json and config/agent_harness.json, so it is fixed there and in the table key together.
- L603 to L604, consistency: "İnceleme masası". Proposed: "Sade inceleme sayfası".
- L219 to L227, L1179 to L1181, consistency: "erişim belirteci"; desk and guides say "erişim kodu".
- Register: the console says "sen" ("değiştir", "iste"); desk and guides use "siz" ("-in"). Proposed: the "-in" forms.

## Across the desk and guides

Neither the desk nor any guide says that a review started there runs the pipeline part only, while "Shimmer" has meant
the quote-checked system since 2 December 2026 (README lines 21 to 28). Proposed sentence for the desk notice and
section 5 of each guide: "A review started here runs the review pipeline only; the quote check and the bare model's
answer, which together make up Shimmer since 2 December 2026, are combined afterwards." / "Buradan başlatılan inceleme
yalnızca inceleme hattını çalıştırır; 2 Aralık 2026'dan bu yana Shimmer'ı oluşturan alıntı denetimi ve yalın modelin
yanıtı sonradan birleştirilir."

## Glossary: one Turkish term each

| English | Now in use | Proposed |
|---|---|---|
| research preview | absent ("alfa" used) | araştırma önizlemesi |
| review desk | Sade inceleme sayfası / İnceleme masası / Basit inceleme masası | Sade inceleme sayfası |
| token | erişim kodu / erişim belirteci | erişim kodu |
| sealed test | sınav çalışması / mühürlü test | mühürlü test |
| log | kayıt | günlük |
| verdict | değerlendirme / karar | değerlendirme |
| not promoted | kesinleşmiş bulguya yükseltilmedi / değişikliğe dönüştürülmedi | değişiklik önerisine dönüştürülmedi |
| keyless mode | kodsuz kip / erişim kodu istemeyen kip | erişim kodu istemeyen mod |
| positioning | konum analizi / tutum | tutum |
| freeze | kesinleşme | kod dondurma |
| runbook / operator guide | both "işletim kılavuzu" | çalıştırma el kitabı / operatör kılavuzu |

## What a fix takes

The desk texts live in one table checked by the gate (check 794, both languages for every key); the console table and
two config files (the em dash) are code and configuration, so the fix is one commit with the gate's desk and language
checks run on it, then a push on Seckin's word. The guide changes are text only.
