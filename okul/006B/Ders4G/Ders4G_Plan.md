# Ders 4G planı · Geçmişin içeriği kararı ve suya dönüşü etkiliyor mu?

25 Aralık 2026 · Ölçümden önce sabitlendi. **Bu belgede 4G sonucu yoktur.** Deney kimliği `b6ecef3ed682`, kod özeti `b034c43bccf97778`.

## Soru

Dibekgoz susuz ve suyu artık göremiyor. Suya dönerken geçmişinin **yön içeriğinden** yararlanıyor mu? Bu ders tanıdır: hiçbir ağırlık öğrenmez, ağa yeni yol eklenmez.

## Doğrulanan başlangıç

| Kaynak | Sonuç |
|---|---|
| 4F koşusu `289be4a5378d`: TAMAM.json (dosya ve iç zarf), Ders4F.json, Ders4F.md | talimattaki SHA-256 ile aynı |
| Koşan `.py` ile teslim edilen `.py` | aynı (`e0b671ee…a80`) |
| 12 kopya: akış 1–4 × C, D, E, 48. güncelleme | TAMAM.json özetleriyle aynı; her birinde 121.788 parametre, 64 dolu yuva |
| son.npz ve ders_0003.npz | aynı (`4bd0ab17…0445`) |

4F bulgusu Ders4F.json'dan yeniden hesaplandı. Ortak gözlemlerde 29.024 satırda m'yi sıfırlamak 157, başka dünyanın m'si 3 satırda en olası eylemi değiştiriyor. E'nin kendi oyununda 61.045 satırda 604 ve 5. O sınamada başka dünyanın su yönü farklı olmak zorunda değildi; 4G bunu düzeltir.

## Ölçüm

1. **Yeni dünyalar.** Akış başına E ve D için 256 kalibrasyon dünyası, sonra 16 blok × 128 dünya: 64 alıcı, 64 verici, roller sabit. C için akış başına 128 dünya. Toplam 9.728 yeni başlangıç haritası ve 128 deneme haritası. Bölüm sınırı 2.048 adım.
2. **Olay.** Su 3'ün üstünden 3 veya altına indikten sonraki ilk karar. Uyanık, su görünmüyor, son 1–32 karar içinde görülmüş, en az 32 adım kalmış. Bütün dışlamalar sayılır.
3. **Yön.** Suyun son göründüğü karedeki en yakın su hücresi eksi bugünkü gerçek konum. Eksen eşitse yatay. Yalnız ölçüm tarafında tutulur, ağa girmez.
4. **Eşleme.** Her alıcıya aynı yönde (U) ve tam karşıt yönde (T) iki ayrı verici dünyası. Gecikme dilimi ve su düzeyi aynı. Eşleme özetle kilitlenir, sonuç sonra hesaplanır.
5. **Müdahale.** Alıcının eylemden hemen önceki tam durumu kopyalanır. Yalnız ilk karara giren m bir kez değişir.

| Koşul | İlk karara giren m |
|---|---|
| K | kendi geçmişi |
| U | yönü uyumlu yabancı geçmiş |
| T | yönü ters yabancı geçmiş |
| S | sıfır |
| O | kalibrasyon ortalaması |

6. **İlk karar.** Y = p(suya doğru hareket) − p(karşıt hareket). Ayrıca toplam değişim, KL, logit farkı, en olası eylem ve ilk iki eylem farkı.
7. **Oyun.** K, U, T, S × 4 tekrar × 32 adım; koşullar aynı çevre anahtarını ve eylem gürültüsünü paylaşır. Başarı: ölmeden su > 3.
8. **Bilgi ve kullanım.** Kalibrasyonda kurulan doğrusal yön okuyucuları, m'nin çeşitliliği, kapı doygunluğu ve politika katkısı. Okuyucular ajana bağlı değildir.
9. **Susuz olmayan ikincil grup.** Su ≥ 6; yalnız Y, gözlemsel.

## İki birincil ölçü ve hüküm

- E'de yön duyarlılığı: Y(U) − Y(T).
- E'de oyun yararı: toparlanma K − T.

Tekrar → olay → akış → dört akışın eşit ortalaması. 20.000 yeniden örnekleme önce akışları, sonra 16 bloğu çeker. Destek için düzeltilmiş %97,5 bootstrap ve t(3) aralıkları sıfırı aynı tarafta dışlamalı, tek akış çıkarmaları yönü korumalıdır.

Asgari kalite, her E akışında: ≥ 64 tam eşleşme, ≥ 8 dolu blok, her yönde ≥ 5 alıcı, bütün eşleme ölçülerinde |SMD| ≤ 0,20. Sağlanmazsa ölçüler yazılır, ana hüküm **BELİRSİZ** olur. İkincil ölçüler hükmü yükseltmez. Hiçbir sonuç terfi, konsolidasyon, yeni mimari veya 4H başlatmaz.

## Ön benzetimden iki uyarı

Gerçek Craftax kuralları ve gerçek 1. akış E ağırlığıyla, yalnız deneme anahtarıyla, NumPy taklidinde 128 dünya ilk 600 adım oynatıldı. Yalnız olaylar sayıldı; Y veya toparlanma hesaplanmadı. Hiçbir sayı veya eşik buna göre değiştirilmedi.

1. **Kapsama yeterli görünüyor.** 128 dünyanın 48'inde 57 uygun olay çıktı. Rolleri rastgele bölen benzetimde akış başına yaklaşık 300 eşleşme beklenir; en az 64 gerekir.
2. **Denge eşiği büyük olasılıkla aşılacak.** Aynı yönden uzaklaşmış iki öğrencinin görüntüsü birbirine daha çok benziyor. Bu yüzden U vericileri alıcıya T vericilerinden daha yakın çıkıyor: gözlem uzaklığında ortalama SMD −0,22, akışların %60'ında 0,20 aşıldı. 60 benzetilmiş deneyin hiçbirinde dört akışın tamamı bütün denge ölçülerini sağlamadı. Tahmin tek akıştan ve 57 olaylık küçük bir havuzdan gelir. Sözleşme değişmediği için güçlü bir etki olsa bile ana hüküm BELİRSİZ çıkabilir. Rapor bu durumda hangi ölçünün aştığını ve aralıkların işaretini ayrıca yazar; işaret hükme girmez.

## İş ve süre

| İş | Sayı |
|---|---|
| Dünya çakışma denetimi | 1 |
| Kalibrasyon | 8 |
| Ölçüm bloğu | 128 |
| C yalıtımı | 4 |

Tahmin 30–45 dakika: ön kontrol ve derleme 7–12, ölçüm 20–30, rapor 1–2. 4F'nin T4 ölçüm hızından (64 dünya, 2.048 adım, 5,8 sn) türetildi; 4G T4'te henüz çalışmadı. Ön kontrol tam boy bir bloğu iki kez oynatır, gerçek hızı ve tepe VRAM'i yazar. Bütçe kendiliğinden küçülmez.

## Kesinti ve kayıt

Her iş tek küçük dosyadır: atomik yazma, geri okuma, SHA-256. Kesintide yalnız eksikler yapılır. Bozuk dosya ayrı adla saklanır ve iş yinelenir. Harita, gözlem ve m dizileri diske yazılmaz; kalibrasyondan yalnız ölçekler, ortalama m ve okuyucu katsayıları kalır. Teknik hatada `DURDU.json` nedeni ve son güvenilir işi yazar. Bitmiş deneyde yeniden Run yalnız raporu açar.
