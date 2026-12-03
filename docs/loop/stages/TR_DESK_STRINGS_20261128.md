# Sade inceleme sayfası (desk): kullanıcının gördüğü İngilizce metinler ve önerilen Türkçe

Kaynak: scripts/ui/desk.html (543 satır). Satır numaraları bu dosyaya göre. Değişken parçalar `{...}` ile gösterilir.

Çevrilmeyecekler: run_id, doc_id, unit_id, kural kimlikleri, dosya adları, sunucu mesajları (FastAPI `detail`), modelin yazdığı metin, `input/conventions` gibi yollar, `--sensitivity-layer-inactive-override` gibi bayraklar, belgenin kendi metni (incelenmiş belge, kayıt).

Düğme ve alan adları Türkçe kılavuzla aynı olmalı (Normal, Hassas, Onayla gibi). Kılavuzdaki "Sade inceleme sayfası" adı burada da kullanılır.

| # | Kaynak | İngilizce | Önerilen Türkçe |
|---|---|---|---|
| 1 | desk.html:2 | `<html lang="en">` | lang değeri seçilen dile göre ("tr") |
| 2 | desk.html:6, 22 | Project Shimmer: Review desk | Project Shimmer: Sade inceleme sayfası |
| 3 | desk.html:23 | Alpha prototype, below its accuracy targets. | Alfa deneme sürümü, doğruluk hedeflerinin altında. |
| 4 | desk.html:23 | Findings can be wrong or missing, and no run certifies that every problem was found. English only in the alpha. | Bulgular yanlış ya da eksik olabilir; hiçbir çalışma her sorunun bulunduğunu garanti etmez. (Son cümle, "Alfada yalnızca İngilizce var", Türkçe açıkken silinir.) |
| 5 | desk.html:359 | Measured results: (docs/RESULTS.md bağlantısı) | Ölçülen sonuçlar: |
| 6 | desk.html:24 | Connect to see where this server runs the review. | İncelemenin bu sunucuda nerede yapıldığını görmek için bağlanın. |
| 7 | desk.html:25 | A plain page for starting a review, answering a run's questions, following its progress and reading the reviewed document. Costs, run reports and everything else are in the full console at /console. | İnceleme başlatmak, çalışmanın sorularını yanıtlamak, ilerleyişini izlemek ve incelenmiş belgeyi okumak için sade bir sayfa. Maliyetler, çalışma raporları ve geri kalan her şey /console adresindeki tam konsoldadır. |
| 8 | desk.html:27 | Token | Erişim kodu |
| 9 | desk.html:28 | Connect | Bağlan |
| 10 | desk.html:28 | not connected | bağlı değil |
| 11 | desk.html:521 | connected (local trial: no token needed on this computer) | bağlı (yerel deneme: bu bilgisayarda erişim kodu gerekmez) |
| 12 | desk.html:521 | connected | bağlı |
| 13 | desk.html:528 | not connected: {mesaj} | bağlı değil: {mesaj} |
| 14 | desk.html:30 | In place | Hazır olanlar |
| 15 | desk.html:30 | Connect to list the inputs. | Girdileri listelemek için bağlanın. |
| 16 | desk.html:74 | input/{name} (alt başlık) | değişmez (yol adı) |
| 17 | desk.html:75 | This folder is not present. | Bu klasör yok. |
| 18 | desk.html:76 | No files. | Dosya yok. |
| 19 | desk.html:77, 220 | {n} bytes | {n} bayt |
| 20 | desk.html:78 | {n} files; the first {m} are listed. | {n} dosya; ilk {m} tanesi listelendi. |
| 21 | desk.html:81 | Compiled rules | Okunan kurallar |
| 22 | desk.html:83 | No rules read yet: the rules in input/conventions are read when a run starts. | Henüz okunmuş kural yok: input/conventions içindeki kurallar bir çalışma başlarken okunur. |
| 23 | desk.html:83 | (Technical detail: config/convention_registry.json is absent or empty.) | (Teknik ayrıntı: config/convention_registry.json yok ya da boş.) |
| 24 | desk.html:31 | Start a review | İnceleme başlat |
| 25 | desk.html:32 | Files are sent to this server the same way the console sends them. Nothing starts until you confirm the plan. | Dosyalar bu sunucuya konsolun gönderdiği gibi gönderilir. Planı onaylayana kadar hiçbir şey başlamaz. |
| 26 | desk.html:33 | Files | Dosyalar |
| 27 | desk.html:34, 217 | Choose files, then give each one a role. | Dosyaları seçin, sonra her birine bir rol verin. |
| 28 | desk.html:35 | Framing question (optional) | Çerçeve soru (isteğe bağlı) |
| 29 | desk.html:36 | Privacy: | Gizlilik: |
| 30 | desk.html:37 | Normal | Normal |
| 31 | desk.html:38 | Sensitive | Hassas |
| 32 | desk.html:40 | I have read this plan | Planı okudum |
| 33 | desk.html:41 | Start the review | İncelemeyi başlat |
| 34 | desk.html:157 | Review target | İncelenecek belge |
| 35 | desk.html:157 | Earlier version | Önceki sürüm |
| 36 | desk.html:157 | Reference (background) | Kaynak (arka plan) |
| 37 | desk.html:157 | Rules file (the server decides) | Kural dosyası (sunucu belirler) |
| 38 | desk.html:218 | File / Role (tablo başlıkları) | Dosya / Rol |
| 39 | desk.html:162 | Local: the review runs on the computer that runs this server, with a local model. Document text is not sent to model providers and there are no provider charges. | Local: inceleme, bu sunucuyu çalıştıran bilgisayarda yerel bir modelle yapılır. Belge metni model sağlayıcılarına gönderilmez, sağlayıcı ücreti de yoktur. |
| 40 | desk.html:163 | Cloud: document text is sent to the configured model providers, and their usage charges apply. The cost of each run is in the full console. | Cloud: belge metni ayarlanmış model sağlayıcılarına gönderilir ve onların kullanım ücretleri geçerlidir. Her çalışmanın maliyeti tam konsoldadır. |
| 41 | desk.html:164 | Where this server runs the review is not known (no backend profile reported). | Sunucunun incelemeyi nerede yaptığı bilinmiyor (arka uç profili bildirilmedi). |
| 42 | desk.html:170 | Sensitive: the privacy protection is active, so redaction stays on and the server adds no override flag. | Hassas: gizlilik koruması açık; bu yüzden karartma (gizleme) açık kalır ve sunucu hiçbir atlatma bayrağı eklemez. |
| 43 | desk.html:171 | Sensitive cannot start here: the privacy protection is inactive (not switched on) in this alpha, so the server refuses a Sensitive review before any file is used. | Hassas inceleme burada başlatılamaz: bu alfa sürümünde gizlilik koruması kapalı (açılmamış). Sunucu Hassas bir incelemeyi, hiçbir dosyayı kullanmadan reddeder. |
| 44 | desk.html:174-175 | Normal: nothing in the documents is redacted (blacked out) for this run. Technical detail: the server adds --sensitivity-layer-inactive-override and --no-redaction-override for this run, as it does for the console. | Normal: bu çalışmada belgelerdeki hiçbir şey karartılmaz (gizlenmez). Teknik ayrıntı: sunucu bu çalışma için, konsolda yaptığı gibi, --sensitivity-layer-inactive-override ve --no-redaction-override bayraklarını ekler. |
| 45 | desk.html:177 | Choose Normal or Sensitive. The privacy protection is active. / inactive in this alpha, so only Normal can start. | Normal ya da Hassas seçin. Gizlilik koruması açık. / bu alfa sürümünde kapalı, bu yüzden yalnızca Normal başlatılabilir. |
| 46 | desk.html:184 | Two selected files are named {f}. Rename one and choose them again. | Seçilen iki dosyanın adı aynı: {f}. Birinin adını değiştirip dosyaları yeniden seçin. |
| 47 | desk.html:189 | Choose at least one file. | En az bir dosya seçin. |
| 48 | desk.html:190 | Mark at least one file as a review target. | En az bir dosyayı incelenecek belge olarak işaretleyin. |
| 49 | desk.html:191 | Choose Normal or Sensitive. | Normal ya da Hassas seçin. |
| 50 | desk.html:193 | Sensitive cannot start while the privacy layer is inactive. Nothing will be uploaded. | Gizlilik katmanı kapalıyken Hassas inceleme başlatılamaz. Hiçbir şey yüklenmeyecek. |
| 51 | desk.html:229 | Plan | Plan |
| 52 | desk.html:232 | Review | İncelenecek |
| 53 | desk.html:233 | Earlier versions | Önceki sürümler |
| 54 | desk.html:234 | Reference and rules files | Kaynak ve kural dosyaları |
| 55 | desk.html:226 | none | yok |
| 56 | desk.html:234 | (sent the same way: the server reads each one and decides whether it is a rules file; otherwise it is background, with the documents already in input/context) | (aynı şekilde gönderilir: sunucu her birini okuyup kural dosyası olup olmadığına karar verir; değilse arka plan olur, input/context içindeki belgelerle birlikte) |
| 57 | desk.html:235 | The rules already in input/conventions stay in force. A file whose name exists with different content is refused by the server, never overwritten. | input/conventions içindeki kurallar geçerli kalır. Adı var olan ama içeriği farklı bir dosyayı sunucu reddeder, üzerine yazmaz. |
| 58 | desk.html:239-240 | Queued as {id} ({mode} review, Sensitive/Normal). Open it under Runs to follow its progress. | {id} olarak sıraya alındı ({mode} inceleme, Hassas/Normal). İlerleyişini izlemek için "Çalışmalar" bölümünden açın. |
| 59 | desk.html:408 | Connect first. | Önce bağlanın. |
| 60 | desk.html:409 | Read the plan and tick the box first. | Önce planı okuyup kutuyu işaretleyin. |
| 61 | desk.html:409 | The plan is refused; nothing was sent. | Plan reddedildi; hiçbir şey gönderilmedi. |
| 62 | desk.html:413 | Sending... | Gönderiliyor... |
| 63 | desk.html:418 | Refused, nothing started: {mesaj} | Reddedildi, hiçbir şey başlamadı: {mesaj} |
| 64 | desk.html:43 | Waiting for a decision | Karar bekleyenler |
| 65 | desk.html:43 | Connect to list pending decisions. | Bekleyen kararları listelemek için bağlanın. |
| 66 | desk.html:319 | No run is waiting for a decision. | Karar bekleyen çalışma yok. |
| 67 | desk.html:322 | sealed run, timings only | mühürlü çalışma, yalnızca süreler |
| 68 | desk.html:322 | no message recorded | kayıtlı mesaj yok |
| 69 | desk.html:93, 323 | Open | Aç |
| 70 | desk.html:44 | Runs | Çalışmalar |
| 71 | desk.html:44 | Connect to list the runs. | Çalışmaları listelemek için bağlanın. |
| 72 | desk.html:88 | No runs yet. | Henüz çalışma yok. |
| 73 | desk.html:89 | Run / State / Outcome / Submitted | Çalışma / Durum / Sonuç / Gönderildi |
| 74 | desk.html:91 | (sealed: counts only) | (mühürlü: yalnızca sayılar) |
| 75 | desk.html:53, 92 | not known; none yet | bilinmiyor; henüz yok |
| 76 | desk.html:45 | Run | Çalışma |
| 77 | desk.html:45 | Choose a run. | Bir çalışma seçin. |
| 78 | desk.html:98 | No progress reading. | İlerleme ölçümü yok. |
| 79 | desk.html:100 | not measurable: {neden} / no reading | ölçülemiyor: {neden} / ölçüm yok |
| 80 | desk.html:101 | Progress (measured) | İlerleme (ölçülen) |
| 81 | desk.html:102 | Documents done / {n} of {m} | Biten belgeler / {m} belgeden {n} |
| 82 | desk.html:103 | Elapsed / min | Geçen süre / dk |
| 83 | desk.html:104 | Rate / documents/min | Hız / belge/dk |
| 84 | desk.html:105 | Remaining at that rate / min | Bu hızla kalan / dk |
| 85 | desk.html:112 | Stopped: {kod}, {ayrıntı} | Durdu: {kod}, {ayrıntı} |
| 86 | desk.html:114-115 | Sealed run: counts and timings only. {n} of {m} documents done. Findings and the reviewed document are not shown for a sealed run. | Mühürlü çalışma: yalnızca sayılar ve süreler. {m} belgeden {n} tanesi bitti. Mühürlü bir çalışmada bulgular ve incelenmiş belge gösterilmez. |
| 87 | desk.html:118 | Documents | Belgeler |
| 88 | desk.html:120 | Read reviewed document | İncelenmiş belgeyi oku |
| 89 | desk.html:121 | in progress / not finished | sürüyor / bitmedi |
| 90 | desk.html:122 | No document has reached the review phase yet. | Henüz inceleme aşamasına gelen belge yok. |
| 91 | desk.html:123 | The cost of this run and its full report are in the full console. | Bu çalışmanın maliyeti ve tam raporu tam konsoldadır. |
| 92 | desk.html:129 | Findings / No findings were recorded for this run. This does not certify a clean review. | Bulgular / Bu çalışma için bulgu kaydedilmedi. Bu, incelemenin temiz olduğu anlamına gelmez. |
| 93 | desk.html:130 | Findings ({n}); Document / Unit / Rule / Verdict / Written by / Explanation | Bulgular ({n}); Belge / Birim / Kural / Karar / Yazan / Açıklama |
| 94 | desk.html:134 | model. {işaret} / Python | model. {işaret} / Python (işaret sunucudan gelir, çevrilmez) |
| 95 | desk.html:143 | Model findings, not promoted ({n}) | Model bulguları, öneriye dönüştürülmedi ({n}) |
| 96 | desk.html:149 | Reviewed document: {id} | İncelenmiş belge: {id} |
| 97 | desk.html:254 | All deliverables | Tüm çıktılar |
| 98 | desk.html:262 | Cancel this run | Bu çalışmayı iptal et |
| 99 | desk.html:262 | Cancelling stops further work and deletes nothing; partial output stays. | İptal, sonraki işi durdurur ve hiçbir şey silmez; o ana kadarki çıktı kalır. |
| 100 | desk.html:263 | Show the end of the log | Kaydın sonunu göster |
| 101 | desk.html:265 | Download (zip): | İndir (zip): |
| 102 | desk.html:272 | Nothing was deleted; whatever the run wrote before the stop stays in its folder. | Hiçbir şey silinmedi; çalışmanın durmadan önce yazdığı her şey kendi klasöründe kalır. |
| 103 | desk.html:278 | Waiting for your decision | Kararınızı bekliyor |
| 104 | desk.html:280 | Sealed run: the question is not shown, timings only. Asked {zaman}. | Mühürlü çalışma: soru gösterilmez, yalnızca süreler. Sorulduğu an: {zaman}. |
| 105 | desk.html:286 | The run recorded no message for this question. Read the log before answering. | Çalışma bu soru için mesaj kaydetmedi. Yanıtlamadan önce kaydı okuyun. |
| 106 | desk.html:288 | With no answer by {zaman}, it defaults to {DEFERRED}. | {zaman} anına kadar yanıt gelmezse {DEFERRED} olarak kalır (değer sunucudan gelir). |
| 107 | desk.html:289 | Rationale (optional) | Gerekçe (isteğe bağlı) |
| 108 | desk.html:290 | Approve | Onayla |
| 109 | desk.html:291 | Deny | Reddet |
| 110 | desk.html:298 | Decision recorded: {karar}. Recorded is not resumed: the run reads the decision the next time it checks, and its state here changes when it does. | Karar kaydedildi: {karar}. Kaydedilmesi çalışmanın devam ettiği anlamına gelmez: çalışma kararı bir sonraki kontrolünde okur ve buradaki durumu o zaman değişir. |
| 111 | desk.html:313 | no message; (code {n}) | mesaj yok; (kod {n}) |
| 112 | desk.html:334 | End of the log ({n} lines) | Kaydın sonu ({n} satır) |
| 113 | desk.html:338 | Partial archive: the run has not finished successfully, so documents or files may be missing. | Eksik arşiv: çalışma başarıyla bitmediği için bazı belgeler ya da dosyalar eksik olabilir. |
| 114 | desk.html:338 | Complete archive. | Eksiksiz arşiv. |
| 115 | desk.html:485 | Cancel run {id}? Further work stops; nothing is deleted. | {id} çalışması iptal edilsin mi? Sonraki iş durur; hiçbir şey silinmez. |
| 116 | desk.html:493 | Deny / Approve for run {id}? The run reads this answer the next time it checks. | {id} çalışması için reddedilsin mi / onaylansın mı? Çalışma bu yanıtı bir sonraki kontrolünde okur. |

Toplam: 116 satır (bazı satırlar birden çok cümle ya da kaynak satırı içerir; bağımsız cümle sayısı yaklaşık 135). Çevrilmeyen kimlikler ve sunucu metinleri sayılmadı.

## Dil değiştirme planı

1. Bildirilmiş bir ayar. Dil, kodda gizli bir tahmin ya da tarayıcı dili değil, işletmenin bildirdiği bir değerdir: `config/` altında bir `desk_language` alanı ("en" varsayılan, "tr"). Konsol zaten `sessionStorage` anahtarı `shimmer_output_language` ile çalışıyor; sade sayfa da aynı anahtarı okur ki iki sayfa tutarlı olsun. Bilinmeyen değer "en" sayılır.
2. Metinler tek bir katalogdan. desk.html'deki her kullanıcı metni, İngilizce özgün metni anahtar alan bir kataloga taşınır; DeskViews işlevleri metni mevcut `scripts/ui/localization.js` (`ShimmerLocale.text/message`) ile alır, konsol için yazılan düzen yeniden kullanılır. Parametreli cümleler `_messages` desenleriyle. Katalogda olmayan anahtar İngilizce kalır; uydurma çeviri yapılmaz.
3. Dokunulmayacaklar. Sunucu yolları, istek gövdeleri, `data-*` özellikleri, rota listesi (`DeskViews.plan`, `actions`), mühürlü çalışmanın yalnızca-sayı davranışı, karar değerleri (APPROVE, DENY), sunucu mesajları, çalışma ve belge kimlikleri, belge ve kayıt metni. Yalnızca gösterilen metin değişir; hiçbir rota, alan ya da bayrak değişmez. Mühürlü ve veri taşıyan rotalara (findings, reviewed, log, deliverables) dokunulmaz.
4. Sayfayı yürüyen kontrol. `scripts/review_desk_checks.py` içine, mevcut 620 ile 622 ve 662 numaralı kontrollerin yolundan (gerçek yerel sunucu, sahte boru hattı) giden bir kontrol eklenir: (a) sayfa iki dilde yürünür; her düğme ve bölüm için İngilizce metin katalogda var mı, Türkçe karşılığı boş değil mi, Türkçede kalan İngilizce satırların listesi (izin verilen değişmezler dışında) boş mu; (b) iki dilde `DeskViews.plan` ve `actions` aynı rotaları veriyor mu, mühürlü kayıtta yine yalnızca `/progress` çıkıyor mu; (c) katalogdaki düğme adları docs/GUIDE_TR.md'deki kalın yazılmış adlarla aynı mı. Kapı yeşil ve yazmayan kalır.

## Engeller
- Bu bir kod değişikliğidir (desk.html, katalog, kontrol, CHECKS sayısı); bu işte kod değişmedi.
- Yeni kontrol, CHECKS uzunluğunu ve DESK-A satırını (CLAUDE.md, CLAUDE_REFERENCE.md#desk-a) değiştirir.
- wed/guide-tr dalı main'den 1036 dosya uzakta; kılavuz taslağı bir sonraki dondurmada (freeze) birleştirilmeli.
- desk.html mühürlü paketin bağlı dosyaları arasındaysa değişiklik yeniden mühür ister (CONTROLLER-BINDING); bu kontrol edilmedi.
- Sayfa Türkçeleşince DESK_GUIDE.md ile kılavuzdaki "yalnızca İngilizcedir" cümleleri güncellenmeli.
