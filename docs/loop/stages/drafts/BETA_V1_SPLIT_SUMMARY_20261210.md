# Beta ve 1.0: iki bağımsız önerinin özeti (10 Aralık 2026)

RunPod kurulumundan sonra Seçkin'le konuşulacak. GitHub'da hiçbir şey değiştirilmedi. Tam listeler: BETA_V1_SPLIT_A_20261210.md ve BETA_V1_SPLIT_B_20261210.md.

## Anlaştıkları (236 açık konunun 162'si)

| Yer | Kaç | Hangileri |
|---|---|---|
| Beta | 7 | Müzakere simülasyonu (#373), tam kod kontrolü (#332), temiz kurulum (#155, #211), son testler ve sızıntı denetimi (#259, #301), çekimserlik puanı (#352) |
| 1.0 | 17 | Menü ve sohbet penceresi (#70, #111, #114 ile #117, #119, #120, #123 ile #125), Docker imajı (#154), kişisel veri koruması (#313), erişim anahtarı (#340), donanım özeti (#140), model adının koddan çıkması (#291), #190 |
| Sonra | 48 | |
| Kapat | 90 | Bırakılan sözleşme testleri, yalnız Lambda'ya ait işler, bitmiş ya da yinelenen konular. Her biri kendi kanıtıyla kapatılmalı |

## Ayrıldıkları önemli yerler

1. **Alıntı kontrolü normal çalıştırmada (#344).** B: betada; A: 1.0'da. README alıntısı denetlenen sistemi anlatıyor, normal çalıştırma ise yalnız inceleme hattını veriyor. A kural değişikliği gerektiğini sanmıştı, gerekmiyor: Seçkin 2 Aralık'ta onayladı (INFRA-059). **Öneri: beta.** Testten önce açılmazsa son test yayımlanandan farklı bir sistemi ölçer.
2. **Cevapları bozan üç kusur (#38, #41, #104).** B hepsini betaya alıyor, çünkü son test bunlarla koşulursa sonuç eksik çıkar. A ikisini 1.0'a, #41'i sonraya bırakıyor. **Öneri: beta**; önce hâlâ geçerli mi diye bakılır.
3. **Küçük ablasyonlar (#305).** A: betada; B: sonra, para yedekte kalsın. **Öneri: para kalırsa betada, son iş olarak.**
4. **Bulut düğmesi (#212) ve gerçek sağlayıcı anahtarları (#156).** A: sonraya, 1.0 güçlü ekran kartı olanlarla sınırlı; B: 1.0'da düzeltilsin. **Seçkin'in kararı.**

## Para

İkisi de 40 doların yaklaşık 20'sini öngörüyor; en kötü durum A'ya göre 40'a yakın, B'ye göre 31. Gerçek bir model koşusu yapılmadan kesinleşmez.

## Seçkin'in kararları

1. 1.0 kime? Güçlü ekran kartı olan ya da makine kiralayabilen kullanıcıya (öneri), yoksa bulut düğmesiyle herkese mi?
2. 1.0 kişisel veri maskelemesi kapalı ve bunu açıkça söyleyerek çıkabilir mi (B), yoksa maskeleme beklensin mi (A)?
3. 90 konunun toplu kapatılması: liste ayrıca getirilecek.
