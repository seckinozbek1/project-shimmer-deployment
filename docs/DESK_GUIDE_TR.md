# Sade inceleme sayfası: kısa kılavuz

Sade inceleme sayfası, tek bir incelemeyi başlatıp sonuçlarını okuyabileceğiniz basit bir sayfadır. 22 Kasım 2026'daki v1.0-alpha kod dondurması (eski adlandırma) için yapıldı ve sonra düzeltildi; 0.9.0 sürümlü araştırma önizlemesinin (3 Aralık 2026, etiket v0.9-preview) parçasıdır. Bu sürüm hedeflerine ulaşmış bir yayın değil, kodun dondurulmuş hâlidir. Her şeyi tam konsolla aynı sunucu üzerinden yapar; yani burada başlattığınız inceleme, konsolun başlatacağı incelemenin aynısıdır. Sayfa varsayılan olarak İngilizce açılır. Sayfanın üstündeki **Dil** alanından Türkçeyi seçebilirsiniz. Seçiminiz yalnızca bu tarayıcıda saklanır ve dili değiştirirken sunucuya hiçbir şey gönderilmez. Bu kılavuzun İngilizcesi [DESK_GUIDE.md](DESK_GUIDE.md) dosyasındadır.

Sayfanın üstünde incelemenin nerede yapıldığı yazar. Yerel (Local): inceleme, sunucuyu çalıştıran bilgisayarda yerel bir modelle yapılır; belge metni model sağlayıcılarına gönderilmez ve sağlayıcı ücreti yoktur. Bulut (Cloud): belge metni ayarlanmış model sağlayıcılarına gönderilir ve kullanım ücreti alınır. Maliyetler ve çalışma raporları tam konsoldadır.

Shimmer'ı kurmak ve belgelerinizi yerine koymak için [operatör kılavuzunun](USER_GUIDE.md) 1 ile 3. bölümlerine bakın (kılavuz İngilizcedir).

## 1. Sayfayı açma

1. Shimmer'ı her zamanki gibi başlatın. Windows'ta masaüstü başlatıcı sayfayı kendisi açar (başlatıcı penceresindeki **Open review desk** düğmesi; bu pencere yalnızca İngilizcedir). Linux veya macOS'ta menü başlatıcı konsol adresini yazar ve size bir erişim kodu verir. Sunucuyu elle başlatmak için `SHIMMER_KEYLESS_LOCAL=1` ve `SHIMMER_HOST=127.0.0.1` ayarlayıp `python scripts/server.py` çalıştırın (ikisi de gerekir; bkz. [INSTALL.md](INSTALL.md), İngilizce).
2. Sayfa açılmadıysa konsol adresini tarayıcınızda açın ve sonuna `?view=desk` ekleyin. Örneğin `http://127.0.0.1:8000/console?view=desk` (bağlantı noktanız farklı olabilir). Tam konsolda da sayfaya giden bir bağlantı vardır (**Sade inceleme sayfası**; konsol İngilizceyse **Simple review desk**).
3. Yalnızca sayfa isterse: erişim kodunu **Erişim kodu** alanına yapıştırıp **Bağlan** düğmesine basın. Düğmenin yanındaki durum "bağlı" olur.

Bu araştırma önizlemesinde erişim kodu istemeyen bağlantı yalnızca bu bilgisayarda yerel deneme içindir; başka bir adresten bağlanmak için erişim kodu gerekir. Masaüstü başlatıcı sunucuyu 127.0.0.1 adresinde, erişim kodu istemeyen yerel deneme moduyla açar. Bu yüzden sayfa kendiliğinden bağlanır ("bağlı (yerel deneme: bu bilgisayarda erişim kodu gerekmez)") ve 3. adım gerekmez. Bu modda erişim kodu alanı gizlidir. Bu mod açıkken yalnızca bu sayfa değil, sunucunun erişim koduyla korunan bütün bölümleri erişim kodu olmadan açılır: tam konsolun verileri, çalışma başlatma, bir çalışmanın sorularını yanıtlama, günlükler ve indirmeler. Bu bilgisayardaki her program ve her kullanıcı bunları kullanabilir; başka bilgisayarlardan gelen istekler reddedilir. Sunucu bu modu başka hiçbir adreste açmaz. Erişim kodunun istenmesi için Shimmer'ı başlatmadan önce `SHIMMER_KEYLESS_LOCAL=0` olarak ayarlayın.

Sayfanın kendisinde veri yoktur. Bağlanana kadar hiçbir şey gösterilmez; erişim kodu adres çubuğuna yazılmaz ve sayfa onu saklamaz.

## 2. Ekranlar, yukarıdan aşağıya

**Hazır olanlar**, `input/conventions`, `input/context` ve `input/operational` klasörlerindeki dosyaları (yalnızca ad ve boyut; içerik asla gösterilmez) ve o ana kadar okunmuş inceleme kurallarını kimlikleriyle listeler.

**İnceleme başlat**
1. **Dosyalar**: bu inceleme için dosyaları seçin.
2. Her dosyaya bir rol verin: **İncelenecek belge** (asıl incelenen belge), **Önceki sürüm** (belgenin eski bir sürümü), **Kaynak (arka plan)** ya da **Kural dosyası (sunucu belirler)**. İlk dosya başlangıçta incelenecek belge sayılır. Kaynak ve kural dosyaları aynı biçimde gönderilir: sunucu her birini okuyup kural dosyası olup olmadığına kendisi karar verir.
3. **İncelemeye yön veren soru (isteğe bağlı)**: incelemenin göz önünde tutacağı bir soru.
4. **Gizlilik**: **Normal** ya da **Hassas** seçin. Gizlilik koruması açılmamışsa Hassas reddedilir; sayfa bunu, hiçbir şey gönderilmeden önce söyler.
5. Sayfanın gösterdiği planı okuyun, **Planı okudum** kutusunu işaretleyin ve **İncelemeyi başlat** düğmesine basın. Kutuyu işaretlemeden hiçbir şey gönderilmez. Dosyalarda, rollerde, gizlilikte ya da soruda yapacağınız her değişiklik işareti kaldırır. Planın **Beklenen süre** satırı, belge sayısının bu sunucuda biten önceki çalışmaların belge başına ortanca dakikasıyla çarpımıdır; biten çalışma yoksa henüz tahmin olmadığını söyler.

**Karar bekleyenler**, size bir şey sormak için duran çalışmaları listeler. Çalışmayı açın, soruyu okuyun, isterseniz bir gerekçe yazın, **Onayla** ya da **Reddet** düğmesine basın ve açılan pencerede onaylayın. Yanıtınız kaydedilir; çalışma onu bir sonraki kontrolünde okur. Yani "kaydedildi", henüz "devam etti" demek değildir.

**Çalışmalar**, her çalışmayı durumu ve sonucuyla listeler. Birini görmek için **Aç** düğmesine basın.

**Çalışma**, seçtiğiniz çalışmayı gösterir:
- durumu, sonucu ve belgeleri;
- **İlerleme (ölçülen)**: biten belgeler, geçen süre, hız ve bu hızla kalan süre. Henüz ölçülemeyen bir değerin yerinde "ölçülemiyor" yazar ve nedeni söylenir;
- **Bulgular**: her bulgu belgesi, birimi, kuralı, değerlendirmesi ve onu kimin yazdığıyla birlikte gösterilir. Bir modelin yazdığı bulgu bu şekilde işaretlenir: değişiklik önerisine dönüştürülmemiştir ve Python tarafından denetlenmemiştir;
- **İncelenmiş belgeyi oku**: bulguların ilgili bölümlerin altına alıntılandığı belge;
- **Bu çalışmayı iptal et** (yalnızca sıradayken ya da sürerken): kalan işi durdurur. Hiçbir şey silinmez; çalışmanın yazdıkları kendi klasöründe kalır;
- **Günlüğün sonunu göster**: çalışma günlüğünün son 40 satırı;
- **İndir (zip)**: tüm çıktılar ya da tek bir belgenin çıktıları. Başarıyla bitmemiş bir çalışmanın arşivine eksik arşiv denir.

Bir çalışma sürerken sayfa ilerlemesini birkaç saniyede bir yeniden okur. Çalışma panelini yalnızca durumu ya da belgeleri değiştiğinde yeniden çizer; siz bir gerekçe yazarken çizmez. Açık bir incelenmiş belgeyi, günlüğü ya da kaydedilmiş bir kararı da asla silmez.

## 3. Mühürlü çalışmalar

Mühürlü çalışma, yanıtlarının dışarı sızmaması gereken bir test çalışmasıdır (mühürlü test). Sayfa onu yalnızca sayılar ve sürelerle gösterir: kaç belgenin bittiğini ve ne kadar süre geçtiğini. Belge adı, bulgu, incelenmiş belge, günlük, indirme ya da soru metni göstermez. Mühürlü bir çalışma yine de iptal edilebilir ya da yanıtlanabilir.

## 4. Bir şey ters giderse

| Gördüğünüz | Anlamı |
|---|---|
| "bağlı değil: ... 401" | Erişim kodu yanlış ya da yapıştırılırken fazladan karakter girmiş. Yeniden yapıştırın. |
| "Normal ya da Hassas seçin." | Başlatmadan önce bir gizlilik seçimi yapın. |
| Hassas reddediliyor | Gizlilik koruması açılmamış; Normal'i seçin ya da operatöre sorun. |
| "Reddedildi, hiçbir şey başlamadı" | Sunucu planı geri çevirdi; mesaj nedenini söyler. Hiçbir inceleme başlamadı. |
| Bir çalışma "stopped" (durdu) gösteriyor ve sonucu "succeeded" (başarılı) değil | Çalışmayı açıp günlüğün sonunu okuyun. |
| Bir düğme 403 yanıtı veriyor | Çalışma mühürlü; yalnızca sayılar ve süreler gösterilir. |
| Erişim kodu istemeyen modda 403 koduyla bir yanıt | İstek bu bilgisayardan gelmediği için de reddedilmiş olabilir (başka bir adres, bir ara sunucu ya da bir tünel). |

Sunucunun kendi mesajları, modelin yazdıkları, kimlikler ve dosya adları çevrilmez; olduğu gibi gösterilir.

## 5. Sayfanın yapmadıkları

Buradan başlatılan inceleme yalnızca inceleme hattını çalıştırır; 2 Aralık 2026'dan bu yana hatla birlikte Shimmer'ı oluşturan alıntı denetimi ve yalın modelin yanıtı sonradan birleştirilir.

Hiçbir şey silmez ve inceleme kurallarınızı değiştirmez. Belge metninin model sağlayıcılarına gidip gitmediği sunucunun profiline bağlıdır; bu, sayfanın üstünde yazar (Yerel ya da Bulut). Maliyetler, çalışma raporları ve diğer bütün görünümler (çiftler, değişiklik önerileri, yanıtlar) `/console` adresindeki tam konsoldadır.

## Nasıl denetlendi

Doğrulama kapısının 662 numaralı denetimi, sunucuyu bir deneme klasöründe, gerçek inceleme hattının yerini tutan bir deneme bileşeniyle başlatır. Bu sayfanın her düğmesine sırayla basar ve her birinin doğru sunucu yolunu çağırdığını, doğru kaydı okuyup yazdığını, mühürlü çalışmaların yalnızca sayı gösterdiğini ve hiçbir ekranda erişim kodunun ya da anahtarın görünmediğini denetler. Bunu bir kez daha, hiç erişim kodu olmadan, erişim kodu istemeyen yerel modda yapar. 681 numaralı denetim, bu modun yerel olmayan bir adreste reddedildiğini ve başka bilgisayardan gelen isteklerin geri çevrildiğini kanıtlar. 794 numaralı denetim, sayfadaki her metnin hem İngilizce hem Türkçe olarak tek bir tabloda durduğunu, Türkçe seçilince ekranlarda İngilizce cümle kalmadığını ve dil değiştirmenin sunucuya hiçbir istek göndermediğini gösterir. Bu denetimlerin hiçbiri gerçek bir inceleme çalıştırmaz.
