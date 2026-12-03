# Issue #341: site ve kanallar için değişiklik listesi (Seçkin için, 3 Aralık 2026)

Kaynak: docs/loop/stages/drafts/ISSUE341_LANGUAGE_REVIEW_20261203.md (Fable incelemesi). Bu sayfalara dokunulmadı; değişiklikleri sen yapacaksın. Her rakam yanında Shimmer sürümünü taşır ve sürümler arasında karşılaştırma yapılmaz (D-1243). 21 Kasım'daki dokunulmamış madde sonuçları yalın Shimmer ile, alfa kodunda (commit f1d58f93) alındı. Önce güçlü yanlar, sınırlar bir kez ve sakin bir dille (D-1252).

## seckinozbek.com (ana sayfa, İngilizce)

1. "Version 1 is public." yerine: "An alpha version is public on GitHub." (1.0 henüz yayımlanmadı.)
2. "Its first results on development material, weak ones included" yerine: "Its first results on items it had never seen are on the projects page."
3. "The final test set has not been run yet." cümlesini buradan sil; projeler sayfası bunu bir kez söylüyor.
4. Tanıtım paragrafını güçlü yanlarla değiştir: "Project Shimmer reviews documents against rules that a person writes down and advises on negotiation drafts. It runs on open-weight models, checks every figure it can in plain code, and returns proposed changes as a Word file with tracked changes for a person to accept or reject. Several agents on different model families check each other under a written constitution."
5. "A causal-inference-based extension" yerine "A causal-inference extension".

## seckinozbek.com/projects (İngilizce)

1. "Version 1 was published on GitHub." yerine: "An alpha version is on GitHub."
2. "within 5 points of a cloud reference model" yerine "within 10 points" (20 Kasım 2026'dan beri 10 puan).
3. "First results: Shimmer, development figures" bölümünün tamamını README taslağındaki "First results" bölümüyle değiştir: dokunulmamış maddeler tablosu, bulut karşılaştırması, kısa bir geliştirme paragrafı. Her rakamın yanına "plain Shimmer" yaz. Kendini küçümseyen cümleleri çıkar ("the weak results matter as much as the good ones", "The weak point is plain", "well short of both bars", "nothing here shows how Shimmer does on documents it has never seen"). Bölümü tek sakin bir cümleyle bitir: "The final test set is still to be run; version 1.0 will measure the finished system on every test in one pass."
4. "the new system raised the main conflict measure" yerine: "Within plain Shimmer, the conflict measure rose from 0.419 to 0.629 on 18 development items." Yanındaki yalın model (0.217) ve bulut modeli (0.648) rakamlarını kaldır; farklı kod ve farklı madde setleri.
5. "Shimmer scored 55.0 percent accuracy..." ve "older code left every claim undecided (0.190)" paragraflarını sil; bu rakamlar RESULTS sayfasında koşullarıyla duruyor.
6. "both short of the 0.60 bar" ifadesini kaldır (o eşik bu iki ölçü için 26 Kasım'da kaldırıldı). "stance-against-outcome" yerine "advice matches the next round" yaz. Güncel rakamlar: open point 0.393, advice matches the next round 0.299, 31 madde, plain Shimmer.
7. "The weak point is plain" ile başlayıp "It has not been measured yet." ile biten paragrafı sil; çatışma ölçüsü artık ölçüldü (0.955, 31 sentetik madde, plain Shimmer).
8. Müzakere benchmark'ına kendi başlığını ver ("Negotiation benchmark"). İlk cümle ne ölçtüğünü söylesin: "Given the history of a negotiation, can a system predict what happens to each proposal in the next round?" Sonra nasıl kurulduğu (programın yazdığı sentetik kartlar, Python kontrolü, kör etiketleme), boyut (31 madde, 197 öneri), ölçüler (conflict, open point, advice matches the next round, budgeted accuracy) ve tek cümlelik sınır (sentetik maddeler, küçük set). "the real next round wherever possible" ifadesini çıkar: puanlanan maddeler sentetik. "Local open-weight results are the ones that count" cümlesi anlaşılmıyor, sil. Son cümle: "Every measured attempt is charted on the public progress page." Üç kolun nihai rakamlarını 4. deneme sonucu okunup senin onayınla eklemek gerekiyor (D-1199).
9. "It runs on local open-weight models or cloud backends, in English and Turkish." yerine: "It runs on open-weight models, on a rented GPU or your own machine. Sums, bands and changes from an earlier version are computed in code, and proposed changes come back as a Word file with tracked changes. Summaries can also be written in Turkish."
10. "What comes next. The final test set is read once..." paragrafını 3. maddedeki kapanış cümlesiyle değiştir ("every figure here is a development figure" artık doğru değil).
11. "On its first run, the system spotted a deliberately flawed design" cümlesini yumuşat; tek bir çalıştırmaya dayanan bir başarı iddiası. Öneri (nedensel prereg ile kontrol et): "In a first trial it flagged a planted weak instrument in one synthetic design. It is now being measured on two public sets, CLadder and Corr2Cause, as an indicator."

## seckinozbek.com/research ve /writing (İngilizce)

1. /research: "turns the same audit into a measurable benchmark for frontier models" yerine "a proof of concept that asks the same audit of frontier models and scores the answers".
2. /writing: dil sorunu yok. "Who Checks the Checker" bağlantısı Medium profiline gidiyor; yazının kendisine bağla.

## seckinozbek.com/tr/ (ana sayfa, Türkçe)

1. "İlk sürüm herkese açık." yerine: "Alfa sürümü GitHub'da herkese açık."
2. "Geliştirme malzemesindeki ilk sonuçlarını, zayıf olanlarla birlikte..." yerine: "Daha önce hiç görmediği maddelerdeki ilk sonuçları projeler sayfasında."
3. "Son test seti henüz çalıştırılmadı." cümlesini buradan sil.
4. "Project Shimmer, düzenlemeye tabi belgeleri inceleyen çok ajanlı bir sistem." yerine: "Project Shimmer, belgeleri bir insanın yazdığı kurallara göre inceliyor ve müzakere taslakları için tavsiye veriyor. Açık ağırlıklı modellerle çalışıyor, hesaplayabildiği her rakamı kodla denetliyor ve önerdiği değişiklikleri, kabul ya da ret kararını bir insanın vermesi için, değişiklikleri izlenen bir Word dosyası olarak sunuyor."

## seckinozbek.com/tr/projeler (Türkçe)

1. "İlk sürüm GitHub'da yayımlandı." yerine: "Alfa sürümü GitHub'da."
2. "en fazla 5 puan gerisinde" yerine "en fazla 10 puan gerisinde".
3. "İlk sonuçlar: Shimmer, geliştirme rakamları" bölümünü README taslağındaki "First results" bölümünün Türkçesiyle değiştir. Her rakama sürüm adını yaz (öneri: "yalın Shimmer"; üç sürümün Türkçe adlarını sen belirle: yalın Shimmer, alıntısı denetlenen Shimmer, yeni Shimmer gibi). Şu cümleleri çıkar: "zayıf sonuçlar da iyi sonuçlar kadar önemli", "Zayıf nokta açık", "İki eşiğin de çok gerisinde". Kapanış: "Son test seti henüz çalıştırılmadı; 1.0 sürümünde bitmiş sistem bütün testlerde tek seferde yeniden ölçülecek."
4. "yeni sistem ana çatışma ölçüsünü ... 0,419'dan 0,629'a çıkardı" yerine: "Yalın Shimmer'da çatışma ölçüsü 18 geliştirme maddesinde 0,419'dan 0,629'a çıktı." "tek başına modelin daha önceki cevapları 0,217" ve "Bulut modeli ... 0,648" kısımlarını sil.
5. "yüzde 55,0 doğruluk aldı" paragrafını ve "eski kod hiçbir iddiada karar vermedi (0,190)" kısmını sil.
6. "İkisi de 0,60 eşiğinin altında." ve "Henüz ölçülmedi." cümlelerini sil; yerine güncel rakamlar (open point 0,393, sonraki turla uyum 0,299, çatışma 0,955; 31 sentetik madde, yalın Shimmer).
7. Müzakere benchmark'ına kendi başlığını ver: "Müzakere benchmark'ı". İlk cümle: "Tek bir şeyi ölçüyor: bir sistem, müzakerenin geçmişine bakarak her önerinin bir sonraki turda başına ne geleceğini öngörebiliyor mu?" Ardından nasıl kurulduğu, boyutu, ölçüleri ve tek cümlelik sınır. "Geçerli sayılan sonuçlar yerel açık ağırlıklı modellerin sonuçları" cümlesi anlaşılmıyor, sil.
8. "Yerel açık ağırlıklı modellerle ya da bulutta, Türkçe ve İngilizce çalışıyor." yerine: "Açık ağırlıklı modellerle, kiralık bir GPU'da ya da kendi makinenizde çalışıyor. Toplamları, aralıkları ve önceki sürüme göre değişiklikleri kod hesaplıyor; önerilen değişiklikler, değişiklikleri izlenen bir Word dosyası olarak geliyor. Özetler Türkçe de yazılabiliyor."
9. "İlk çalıştırmada sistem, bilerek kusurlu kurulmuş bir tasarımı tespit etti" yerine (nedensel prereg ile kontrol et): "İlk denemede, sentetik bir tasarıma yerleştirilmiş zayıf bir araç değişkeni yakaladı. Şimdi iki açık veri setinde (CLadder, Corr2Cause) gösterge olarak ölçülüyor."
10. "Sırada ne var. Son test seti ... yalnızca bir kez okunacak." paragrafını 3. maddedeki kapanış cümlesiyle değiştir.

## seckinozbek.com/tr/arastirma

1. "ölçülebilir bir benchmark'a çeviren bir kavram kanıtı" yerine "aynı denetimi öncü modellere yaptırıp cevapları puanlayan bir kavram kanıtı".

## İlerleme sayfası (seckinozbek1.github.io/project-shimmer-deployment/progress/)

1. "It is not a finished release, and it fell short of its targets." yerine: "Alpha is the code as frozen on 22 November 2026. Version 1.0 will measure the finished system on every test." Hemen ardından gelen "The final test set has not been run yet." tekrarını sil.
2. "Current state (alpha, 22 November 2026)" bölümünü push sırasında README taslağından yeniden üret; "Which Shimmer" bloğu (üç sürüm) eklensin. Bölümdeki "public code is commit ce8854a" bilgisi push'tan sonra değişecek.
3. Her tabloya "Version" sütunu ekle ("plain Shimmer" ve commit). "system" ile "earlier system" aynı tabloda durmasın; farklı sürümlerin satırlarını ayrı tablolara böl.
4. "the ranges overlap, so the two are about equal" yerine README'deki ifade: "the ranges overlap, so there is no measurable difference between the two".
5. Hücrelerdeki karar numaralarını (D-709, D-842, D-S99, D-458, D-388) kaldır. Tablonun altına bir kez yaz: "The 0.60 mark for open point and advice matches the next round was retired on 26 November 2026; both are indicators now."
6. "The beta will make the benchmark more reasonable, and it will review..." yerine: "New targets will be written before any new run."
7. "We wrote the marks before we looked at any score" yerine README'nin sesi: "The pass marks were written down before any score was read".
8. "Model-backed roles" tablosunda yalnızca satırı olan rolleri göster; geri kalanı için tek cümle: "No other role has a scoreboard row yet."
9. 15 belgelik ContraDoc rakamı iki sayfada farklı: projeler sayfası 0,667 (19 Kasım geliştirme seti, skorlayıcının varsayılanı sayılarak), ilerleme sayfası 0,533 ("15 seen", dokunulmamış setle aynı puanlama kuralı). İkisi farklı kurallar; her sayfada hangi set ve hangi kural olduğunu yaz.

## Medium ve LinkedIn

İnceleme bu iki sayfayı açamadı (Medium 403, LinkedIn tarayıcı kontrolü). Metinler elindeyken aynı kurallar: "Version 1" değil alfa; önce güçlü yanlar; son test sınırı bir kez; her rakamda sürüm adı; müzakere benchmark'ı kendi başlığıyla. Yayın yalnızca senin onayınla (D-1199).
