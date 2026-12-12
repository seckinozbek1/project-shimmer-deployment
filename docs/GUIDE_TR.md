# Shimmer kullanım kılavuzu

Bu kılavuzun İngilizcesi: [GUIDE_EN.md](GUIDE_EN.md).

Shimmer, bir belgeyi ve sizin yazdığınız kuralları okur; belgenin bu kurallara nerede uymadığını bildirir. Belgenin kendi sayılarından çıkarılabilen her şeyi Python hesaplar. Geriye kalan sorular bir dil modeline sorulur ve modelin yazdığı her şey açıkça işaretlenir.

Bu kılavuz sizi kurulumdan ilk sonuçları okumaya kadar götürür. Her ekranın ayrıntısı [çalıştırma el kitabında](RUNBOOK.md), kuralların nasıl yazılacağı [girdi biçimi belgesinde](INPUT_FORMAT.md), bir çalışmanın yazdığı dosyaların tamamı [çıktı biçimi belgesinde](OUTPUT_FORMAT.md) anlatılır. Bu üç belge İngilizcedir.

## Kurulum

Python 3.12'ye, git'e ve bu deponun bir kopyasına ihtiyacınız var. Kopyayı alıp klasörüne geçin:

```
git clone https://github.com/seckinozbek1/project-shimmer-deployment.git
cd project-shimmer-deployment
```

Sonra Windows'ta şu komutları çalıştırın:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Linux veya macOS'ta:

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

Paketler PyTorch'u da içerdiği için birkaç gigabayt yer kaplar.

Kurulumu model, ekran kartı ya da sağlayıcı anahtarı olmadan denemek için deponun yeni bir kopyasında şu komutu çalıştırın. Komuta, deponun dışında yeni bir klasör adı verin. Windows'ta:

```powershell
py -3.12 tools/clean_install_check.py --venv ..\shimmer_check_env
```

Linux veya macOS'ta:

```bash
python3.12 tools/clean_install_check.py --venv ../shimmer_check_env
```

Bu komut yeni bir ortam kurar, paketleri yükler, örnek vakada Shimmer'ın hesaplama bölümünü modelsiz çalıştırır, konsolu açıp kapatır. Her adımın sonucunu yazar; yalnızca hepsi geçerse 0 koduyla biter. Modelle yapılan bir inceleme hakkında hiçbir şey söylemez.

## Üç kullanım yolu

- Demo: kurulum gerektirmez, kayıtlı örnekleri gösterir. İki örnek vakanın kayıtlı sonuçlarını gösteren sabit bir sayfadır. Kurmanız ya da yazmanız gereken bir şey yoktur. `tools/build_demo.py` onu bir demo klasöründe oluşturur, open_demo.bat ile açılır; sunucu ve erişim kodu gerekmez. Demo yalnızca kayıtlı örnekleri gösterdiği için belgeleriniz hiçbir yere gitmez. Bu depoda henüz hazır bir demo yok; konsolun alt bilgisinde adı geçer.
- Güçlü bir ekran kartı olan kendi bilgisayarınızda: Shimmer belgelerinizi bilgisayarınızdaki modellerle inceler ve belgeleriniz bilgisayarınızdan çıkmaz. Ayarlarda tanımlı model dosyalarının model önbelleğinde olması ve CUDA destekli bir ekran kartı gerekir; yukarıdaki paketlerin içinde bu dosyalar yoktur. Ölçtüğümüz bütün çalışmalarda 24 GB belleği olan kiralık bir ekran kartı kullandık. 8 GB'lık bir dizüstü kartında bir çalışma saatler sürer. Bu dosyaları nasıl indireceğiniz bir sonraki bölümde anlatılır.
- Kiralık bir bulut makinesinde: çalışma için bir makine kiralanır, iş bitince kapatılır. Belgeleriniz kiralanan makineye gider ve makineyle birlikte silinir. Konsolda bu seçenek var (`docs/CLOUD_CONSOLE.md`), ama yalnızca sahte bileşenlerle denendi; gerçek bir makine henüz başlatmadı. O zamana kadar kiralık bir çalışma, `docs/CLOUD_RUN_PREPARATION.md` dosyasındaki işletim araçlarıyla başlatılır.

Başlatma penceresindeki **Local** ve **Cloud** seçenekleri bunlardan ayrı şeylerdir ve Shimmer'ın nerede çalıştığıyla ilgili değildir. **Local**, Shimmer'ın kendi içindeki modelleri kullanır ve internete hiçbir şey göndermez: web araması yapılmaz, sağlayıcıya çağrı gitmez. Çalışma bilgisayarınızda da olsa kiralık bir makinede de bu böyledir. **Cloud** ise bunların yerine sağlayıcıların modellerini kullanır. Bu durumda belgelerinizin metni sağlayıcılara gider ve her çağrı ücretlidir. Cloud için Anthropic ve OpenAI anahtarlarının deponun dışındaki bir dosyada durması gerekir. Shimmer bu dosyayı `SHIMMER_CONFIG_PATH` ortam değişkeninden, deponun yanındaki `../api_keys/config.py` dosyasından ya da `.env_path` dosyasında yazılı yoldan bulur. Anahtarı asla depoya koymayın.

## Local için model dosyalarını indirme

Bu bölüm yalnızca kendi bilgisayarınızda Local ile çalışacaksanız gereklidir. Önce neyin eksik olduğuna bakın; bu komut hiçbir şeyi değiştirmez. Windows'ta:

```powershell
.venv\Scripts\python.exe scripts/preflight.py --check-startup --backend-profile local
```

Linux veya macOS'ta:

```bash
.venv/bin/python scripts/preflight.py --check-startup --backend-profile local
```

Komutun yerel modeller satırı, incelemenin gerektirdiği bütün modellerin adını verir; biri eksikse hepsini sıralar, hangisinin eksik olduğunu söylemez. Her birini, `MODEL_NAME` yerine o adı yazarak indirin; zaten inmiş dosyalar yeniden indirilmez. Windows'ta:

```powershell
.venv\Scripts\huggingface-cli.exe download MODEL_NAME
```

Linux veya macOS'ta:

```bash
.venv/bin/huggingface-cli download MODEL_NAME
```

Metin bölümlerini karşılaştıran bir model daha vardır; bu listede adı geçmez: `BAAI/bge-m3`. Makine internete bağlıysa ilk kullanımda kendiliğinden iner; bir incelemenin buna hiç gerek duymaması için onu da şimdi aynı yolla, `MODEL_NAME` yerine bu adı yazarak indirin. Böylece hazır kurulumda toplam dört model olur: komutun saydığı inceleme modelleri ve bu model. Dosyaların tamamı gigabaytlarca yer kaplar. Denetim komutunu, model dosyalarının hazır olduğunu yazana kadar yeniden çalıştırın.

## Konsolu açma

Windows'ta `start_shimmer.bat` dosyasını çalıştırın. Küçük bir pencere açılır; bu pencere yalnızca İngilizcedir. **Local**'i (Shimmer'ın kendi modelleri; internete hiçbir şey gitmez, kendi bilgisayarınızda güçlü bir ekran kartı gerekir) ya da **Cloud**'u (sağlayıcı modelleri) seçin ve **Check and start** düğmesine basın. Eksik olduğu bildirilen bir şey varsa okuyun. Tarayıcınızda, tek bir incelemeyi başlatıp sonucunu okuyabileceğiniz sade bir sayfa açılır (sade inceleme sayfası; İngilizce adı "review desk"). Sayfa İngilizce açılır; üstündeki **Dil** alanından Türkçeyi seçebilirsiniz. Tam konsola bu sayfadaki bağlantıdan geçersiniz. Sayfayı kapatırsanız **Open review desk** düğmesi onu yeniden açar. Küçük pencereyi açık bırakın; Shimmer'ı durdurmak için **Stop Shimmer** düğmesine basın. Tarayıcıyı kapatmak sunucuyu durdurmaz.

Bu sürümde (araştırma önizlemesi 0.9.0) başlatma penceresi sunucuyu yalnızca bu bilgisayardan bağlanılabilecek biçimde açar ve erişim kodu (token) istemeyen yerel deneme modunu kullanır. Bu yüzden sayfa kendiliğinden bağlanır; kod yapıştırmanız gerekmez. Bu mod açıkken yalnızca bu sayfa değil, normalde erişim koduyla korunan bütün bölümler de erişim kodu olmadan açılır: tam konsolun verileri, çalışma başlatma, bir çalışmanın sorularını yanıtlama, günlükler ve indirmeler. Bu bilgisayardaki her program ve her kullanıcı bunları kullanabilir; başka bilgisayarlardan gelen istekler reddedilir. Bu mod açıkken sunucuyu başka bilgisayarların erişebileceği bir adreste başlatmaya çalışırsanız sunucu hiç başlamaz. Sayfanın erişim kodu sormasını isterseniz Shimmer'ı başlatmadan önce `SHIMMER_KEYLESS_LOCAL=0` olarak ayarlayın. O zaman **Copy access token** düğmesine basın, kodu sayfadaki erişim kodu alanına (**Erişim kodu**) yapıştırın ve **Bağlan** düğmesine basın. Sayfa İngilizce açıksa alanın adı Token, düğmenin adı Connect olur.

Linux veya macOS'ta `bash shimmer.sh` komutunu çalıştırın. Önce Local mi Cloud mu kullanılacağı sorulur: Local için Enter'a, Cloud için C'ye basın. Ardından bilgisayarın hazır olup olmadığı denetlenir. Bir sorun bulunursa listelenir ve yine de menüye geçilsin mi diye sorulur: eksik olan bir model dosyasıysa N yanıtını verip önce onu indirin; değilse listeyi okuyun ve devam etmek için Y yanıtını verin. Menüde 3 numaralı seçeneği seçin. Henüz bir erişim kodu yoksa oluşturmayı önerir; Enter'a basın. Erişim kodu bir kez gösterilir, sonra sunucu başlar. Sade inceleme sayfasını açmak için konsol adresinin sonuna `?view=desk` ekleyin. Local ya da Cloud seçilmediği her durumda (komut satırından başlatılan bir çalışmada ya da `SHIMMER_BACKEND_PROFILE` ayarlanmamış bir sunucuda) Shimmer Local'i kullanır.

Sade inceleme sayfasının kısa kılavuzu [DESK_GUIDE_TR.md](DESK_GUIDE_TR.md) dosyasındadır (İngilizcesi [DESK_GUIDE.md](DESK_GUIDE.md)). Bu kılavuzun geri kalanı tam konsolu anlatır.

Konsolun dört sayfası vardır: **Çalışmalar**, **Gönder**, **Ajanlar** ve **Test değişiklikleri**. Konsolun dilini sayfanın üstündeki **Çıktı dili** alanından değiştirirsiniz. Konsol İngilizce açılır; bir çalışmayı açtığınızda konsol o çalışmanın diline geçer. Türkçeyi seçtiğinizde bu kılavuzdaki adlar görünür.

## İnceleme başlatma

İncelenecek belgeye ve bir Markdown dosyasına yazdığınız kurallara ihtiyacınız var. Bir kural şöyle görünür:

```
## CONV-P01 Line arithmetic [required] [conformance]

The line total must equal the quantity times the unit price.
```

Kural, belgenin kendi etiketlerine atıf yapar: burada `line total`, `quantity` ve `unit price`. Shimmer, kuralın belgenin hangi bölümüne ait olduğunu bu etiketlerden anlar. Kural yazmanın geri kalanı [girdi biçimi belgesinin](INPUT_FORMAT.md) 3. ile 5. bölümleri arasında anlatılır.

Belgeleri Markdown olarak yazmak en iyisidir. Word `.docx` dosyası da olur: izlenen değişikliklerin hepsi kabul edilmiş gibi okunur, başlık stilleri bölüm sayılır. Shimmer sayıları düz metinden değil, etiketli satırlardan (`Quantity: 4 box`) ve tablolardan okur.

**Gönder** sayfasında sırayla şunları yapın:

1. **Görev** alanında **İnceleme: belge yükle** seçeneğini seçin.
2. **Dosya seç** düğmesine basıp belgeyi, kurallarınızı ve varsa kaynak malzemeyi ekleyin.
3. Her dosyaya bir rol verin: **İncelenecek belge**, **Kaynak malzeme ya da inceleme kuralları** ya da **Karşılaştırılacak önceki sürüm**.
4. **Gizlilik** alanında **Normal: belgelerin hassas olmadığını beyan ediyorum** seçeneğini seçin. Gizlilik katmanı kapalı geldiği için **Hassas** seçeneği kabul edilmez. Hassas belgeleri Normal olarak göndermeyin.
5. **Çıktı dili** alanını seçin, **Planı incele** düğmesine basın, planı okuyun ve **Onayla ve başlat** düğmesine basın.

Çalışma **Çalışmalar** sayfasında görünür. Çalışmalar sırayla, birer birer yürütülür ve Local bir çalışma uzun sürebilir. Bir çalışmanın bitmesi, her sorunun bulunduğu anlamına gelmez. Bulunanlara olduğu kadar reddedilenlere ve denetlenmeden bırakılanlara da bakın.

Buradan başlatılan inceleme yalnızca inceleme hattını çalıştırır; 2 Aralık 2026'dan bu yana hatla birlikte Shimmer'ı oluşturan alıntı denetimi ve yalın modelin yanıtı sonradan birleştirilir.

Sonuçlar `output/runs/` altında, her çalışmanın kendi klasöründedir. `_run_summary.md` dosyası çalışmanın içindekiler sayfasıdır; her belgenin ayrı bir klasörü vardır. İşe şu dosyalardan başlayın:

| Dosya | İçeriği |
|---|---|
| `reviewed_document.md` | Belgenizin tamamı; her bulgu kendi yerinde |
| `document_summary.md` | Bulguların özeti |
| `review_findings.md` | Önerilen her değişiklik ve gerekçesi |
| `tracked_changes.docx` | Değişiklik önerileri, izlenen değişiklik olarak işlenmiş bir Word dosyasında |
| `review_data.json` | Öteki dosyaların dayandığı ana kayıt |

## Çok turlu bir müzakereyi inceleme

Çok turlu çalışma, bir metnin art arda gelen sürümlerini sırayla okur. Vakayı bir vaka bildirimi dosyasında tanımlarsınız: turlar ve her turun belgeleri, taraflar, konular ve her tarafın tutumunu dile getiren metin parçalarının tam hâli. Alanların tamamı [girdi biçimi belgesinin](INPUT_FORMAT.md) 12. bölümündedir.

**Gönder** sayfasında yukarıdaki gibi inceleme görevini ve Normal gizliliği seçin, sonra **Gelişmiş dosya alımı ve inceleme seçenekleri** bölümünü açın. **Çok turlu tutum analizi (modellerle doğrulanmadı)** kutusunu işaretleyin ve bildirimi **Vaka bildirimi JSON (yalnızca çok turlu analiz)** alanına yapıştırın.

Böyle bir çalışma değişiklik önermez; iki dosya yazar:

- `version_changes.md`, sonraki her sürümün klasöründe bulunur. Önceki sürümden bu yana neyin değiştiğini cümle cümle, tablolarda hücre hücre gösterir. Belgede bulunmayan bir madde ya da fıkraya yapılan atıfları da listeler. Hepsini Python yazar.
- `case_positions.md`, son turun klasöründe bulunur. Tarafların her konudaki tutumunu gösterir. Bir tutumun öteki tarafa yaklaşıp yaklaşmadığı, bir modele sorulmadıkça `unknown` (bilinmiyor) olarak kalır. Her satırda, onu Python'un mu yoksa bir modelin mi yazdığı belirtilir.

Eksiksiz bir örnek `benchmark/dev_cases/host_agreement_three_rounds/` klasöründedir: üç tura yayılan kurgusal bir anlaşma. Metinler izlenen değişiklikleri olan Word dosyalarıdır, heyetlerin notları Markdown'dır. Bu yalnızca bir örnektir; Shimmer'ın ne kadar iyi çalıştığını kanıtlamaz.

## Bir bulguyu okuma

Aşağıdaki değişiklik önerisi aynı örnekten alınmıştır. Orada Ek II'deki bir tablonun toplamı artık tutmuyor. Çıktı dili İngilizce olduğu için metin İngilizcedir:

> Unit u16-annex-ii-annual-contribution-of-the-host (Annex II. Annual contribution of the host state) under rule CONV-005 (operator's id CONV-H05): the values under 'annual contribution' (1200000.0 + 400000.0 + 200000.0 + 300000.0 EUR) add up to 2100000.0 EUR, but the stated total annual contribution is 2200000.0 EUR. Computed in code from the figures in this unit, not judged by a model. Rule CONV-005 (operator's id CONV-H05); cited passage REF-0219.

Şu sırayla okuyun:

- **Birim** (`Unit`), bulgunun ilgili olduğu belge parçasıdır; çoğunlukla bir bölümdür.
- **Kural** iki kez geçer. `CONV-005` Shimmer'ın verdiği numaradır, `CONV-H05` sizin verdiğiniz numara.
- **Sayılar** Python'undur; birimleriyle birlikte en başta gelir. Ardından bir modelin cümlesi geliyorsa tırnak içinde verilir ve modele ait olduğu belirtilir. Yalnızca o alıntı modele aittir.
- **REF numarası**, örneğin `REF-0219`, bulgunun dayandığı metin parçasını gösterir. Konsolda üzerine basarak o parçayı okuyabilirsiniz.

Bulgu bir karar değil, sizin denetleyeceğiniz bir öneridir. Çalışmanın hesaplamayı reddettiği yerlere ve denetlemeden bıraktığı kurallara da bakın; `reviewed_document.md` bunları açıkça yazar.

## Python neyi hesaplar, model neyi yazar

| | Python'un hesapladığı | Modelin yazdığı |
|---|---|---|
| Kapsamı | Toplamlar, çarpımlar, aralıklar, eksik alanlar, önceki sürümle farklar | Python'un çözemediği her şey: sözcüklerin ne anlama geldiği, iki metin parçasının birbiriyle çelişip çelişmediği gibi |
| Her seferinde aynı sonuç | Evet | Hayır; elle denetlenecek bir ipucu olarak düşünün |
| Değişiklik önerisine dönüşür mü | Evet | Asla |
| Nasıl anlarsınız | Python'un sayılarını ve kaynaklarını taşır | Şu işareti taşır: "Bir model tarafından yazıldı. Değişiklik önerisine dönüştürülmedi. Python tarafından denetlenmedi." |

Local çalışmada Shimmer'ın hiçbir parçası internete çıkmaz. Her çalışma, modele yapılan her çağrının yanıtını kendi `audit/model_replies/` klasörüne kaydeder. Böylece modele ne sorulduğunu ve modelin ne yanıt verdiğini görebilirsiniz.
