# Dibekgoz 006B · Ders 4A planı

## Geçici anıdan kalıcı öğrenmeye

**Soru:** Bir deneyimin karara etkisi, geçici kaydı silindikten sonra da sürüyor mu?

**Durum:** Kod hazır, gerçek T4 koşusu yapılmadı. Bu belgede Ders 4A'ya ait deney sonucu yoktur.

## Kapalı döngü

Yaşantı geçici bellekte iz bırakır. İz, öğrencinin kendi kararını etkiler. Bu etki sinir ağının ağırlıklarına aktarılır. İz fiziksel olarak silinir. Öğrenci yalnız ağırlıklarıyla yeni dünyalarda sınanır, sonra yeniden öğrenir ve bir kez daha sınanır.

Dış model, metin arşivi, vektör veritabanı veya dosyadan anı okuma yoktur. Öğretmen, öğrencinin o andaki kendi bellekli hâlidir. Örnekler yalnız RAM'de durur ve aktarımdan sonra atılır.

## Deney

| Aşama | İçerik |
|---|---|
| Kaynak | 3. ders sonu öğrencisi SHA-256, ağırlık kimliği ve sayaçlarla doğrulanır. Resmî iki kümede sonucu yeniden üretilir. |
| Bellek yararı | Açık, maske kapalı, fiziksel boş ve ortalamada sabit; 128 yeni dünya |
| Ortak öğrenme | 32 PPO güncellemesi, 262.144 geçiş. Son dört güncellemenin her birinden 512 örnek. |
| Dört kol | A: ek güncelleme yok · B: bellek kapalı öğretmen · C: tam bellekli öğretmen · D: içeriği karıştırılmış öğretmen |
| Silme | Altı bellek alanı boşaltılır. Geri alma, sızıntı ve ayrı süreç sınamaları yapılır. |
| Ana panel | 128 yeni dünya, bütün kollarda izler silinmiş |
| Kalıcılık | Kol başına 16 olağan PPO güncellemesi, sonra ayrı 128 yeni dünya |
| Duyarlılık | 1.024 yeni dünya. Hükmü değiştirmez. |

**Birincil sonuç:** silmeden sonra bölüm başına ödül. C−A, C−B ve C−D farklarının üçünde de düzeltilmiş %98,33 aralığın alt sınırı sıfırın üstünde olmalı. Gecikmeli panel de aynı yönü göstermeli. Aksi hâlde "olumlu pilot" denmez.

Hipotezler, eşikler ve rastgele anahtarlar ilk ölçümden önce `yapilandirma.json` dosyasına yazılır.

## Koşudan önce bilinmesi gerekenler

**1. 128 dünya küçük etkileri ayıramaz.** 3. dersteki aralık genişliğine göre bu panel ancak yaklaşık 0,8 ve üstü ödül farkını güvenle ayırır. Yeni belleğin o derste ölçülen toplam katkısı 0,27'ydi ve o da belirsizdi. Bu nedenle ana hükmün "belirsiz" çıkması olasıdır. Hüküm kuralını değiştirmedim. Bunun yerine önceden kaydedilmiş 1.024 dünyalık duyarlılık panelini ekledim.

**2. Aktarım adımı gerçek öğrencide işliyor, ama içeriğe özgü bölüm küçük görünüyor.** Yayımlanmış 3. ders ağırlıkları ve belleğiyle, gerçek Craftax kaynağında ama GPU'suz bir ön ölçüm yaptım. Ortak PPO aşaması bu ölçümde yoktu. Aktarımda kullanılmayan 2.048 gözlemde, tam bellekli öğretmene uzaklık (KL):

| Kol | KL |
|---|---|
| A · ek güncelleme yok | 0,0444 |
| B · bellek kapalı öğretmen | 0,0446 |
| C · tam bellekli öğretmen | 0,0228 |
| D · karıştırılmış öğretmen | 0,0255 |

C, farkın yaklaşık yarısını ağırlıklara taşıdı. D de neredeyse aynı kadar yaklaştı. Aktarılanın büyük bölümü tek tek anılara değil, belleğin genel etkisine ait olabilir. C−D bu yüzden en zor kıyastır. Bu ölçüm davranış benzerliğidir, ödül kazancı değildir. Öğrenme hızını ve güncelleme sayısını buna bakarak değiştirmedim.

## Talimata göre yorumladığım noktalar

- **Örnek geçerliliği:** Biten dünya sıfırlandığı için bütün eylem öncesi gözlemler geçerlidir. Bölüm sonu gözlemi örneğe girmez.
- **Güncellenen ağırlıklar:** orta katman ve eylem başlığı. Orta katmanda yeni okumaya ait 21 satır donuktur; eski alarm ve izlerin satırları güncellenebilir.
- **Karıştırma:** Tehlike ve kazanç grupları ayrı karıştırılır, hiçbir kayıt yerinde kalmaz. Yalnız grup içindeki içeriğin özgüllüğü sınanır.
- **Kesinti:** GPU bire bir aynı sonucu her zaman üretmeyebilir. Örnek tamponu yeniden üretilemezse ortak aşama ve bütün kollar birlikte yeniden kurulur. Farklı tamponlar kıyaslanmaz.
- **Kalıcılık eğitimi:** Yeni bellek her güncellemeden sonra yeniden boşaltılır, böylece hiçbir kararda okunmaz.
- **Temiz süreç:** Ağırlık dosyaları, örneklere ve ana kayda erişimi olmayan ayrı bir Python sürecinde CPU'da yüklenir ve karşılaştırılır. Panel ölçümleri ana süreçte GPU'dadır; ağırlıklar kaydedilen dosyadan okunur.

## Ana öğrencinin korunması

Bütün yazmalar tek bir kapıdan geçer ve yalnız `Ders4A/<deney>/` altına gider. `son.npz`, `onceki.npz` ve ders arşivlerinin SHA-256 değerleri başta, aşama aralarında ve sonda karşılaştırılır. Kodda GitHub'a gönderim, otomatik geçiş veya Ders 4B başlatma yoktur. Araştırma kopyaları ayrı bir şema taşır; önceki ders kodları onları öğrenci kaydı olarak açamaz.

## Sınırlar

- Tek eğitim akışı vardır. Aralıklar eğitim rastlantısını kapsamaz.
- Örnek seçme kuralı insan tasarımıdır. Bu ders özerk anı seçimini veya ağ büyümesini göstermez.
- Kalıcılık kısa bir ek öğrenmeden sonra ölçülür. Sınırsız kalıcılık iddia edilmez.
- Genel davranış ölçülür, tekil anının ayrıntısı ölçülmez.
- 97.618 parametre ve 64 yuva bu deneyin başlangıcıdır, Dibekgoz için bir tavan değildir.
