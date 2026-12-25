# Dibekgoz 006B · Ders 4C planı: Sonuçtan öğrenen düzeltici hedef

Durum: kod ve testler hazır, **T4 koşusu yapılmadı**. Deney kimliği `8e411d8b82f2`, kod etiketi `de70117445678ef5`. Kod, kaynak, kollar, hedef kuralı, anahtarlar, bütçe ve eşiklerden biri değişirse kimlik de değişir.

## Koşudan önce bilinmesi gereken: düzeltme ağırlıklara neredeyse geçmiyor

Gerçek 3. ders kaydıyla, NumPy taklidinde dört güncellemelik akış üretildi ve talimattaki kural aynen uygulandı. 28 ısınma güncellemesi atlandı, ödül ölçülmedi, deneyin kendi örnekleme anahtarı kullanılmadı.

| Ölçü | Sonuç |
|---|---|
| Uygun ve uyanık aday / güncelleme | 6.360 – 6.786 (512 gerekli) |
| Örneklerde avantaj işareti | 842 pozitif, 1.206 negatif, 0 sıfır |
| Hedefte seçilen eylemin olasılığı | avantaj + iken +2,2 puan, − iken −2,5 puan |
| Hedefler arası KL, C−B | 0,0057 |
| Aktarımdan sonra seçilen eylem, C − B | avantaj + iken −0,01 puan, − iken −0,12 puan |
| Silinmiş politikalar arası KL (yalnız 64 gözlem) | C−B 0,00005 · C−D 0,00009 · C−A 0,041 |

Yani sinyal var ve hedef değişiyor, ama 32 yardımcı güncellemeden sonra C ile B neredeyse aynı politika oluyor. Olası neden: avantaj, öğrencinin kendi beklentisine göre sapmadır ve benzer durumlarda artılarla eksiler birbirini büyük ölçüde götürür.

**4B bunun neden önemli olduğunu gösterdi.** E ile F'nin politikaları orada da neredeyse aynıydı (KL 0,00012), ama 16 PPO güncellemesinden sonra gecikmeli panelde 0,51 ödül ayrıldılar. Bu denli yakın kopyalarda gecikmeli fark, müdahaleden çok eğitim rastlantısını yansıtabilir. Dünya bootstrap aralığı bu rastlantıyı kapsamaz.

**Beklenti:** C−B ve C−D büyük olasılıkla ya belirsiz çıkar ya da düzeltmeye bağlanamayacak bir işaret verir. Kuralı değiştirmedim, çünkü talimat onu sabitliyor. Rapor iki uyarıyı kendisi yazar: C hedefi beklenen yönde izlemediyse ve C−B veya C−D politika uzaklığı 4B'deki 0,000124 değerinin altındaysa. Uyarılar hükmü değiştirmez.

**Seçenek:** Soruyu gerçekten sınamak için düzeltmenin ağırlıklara geçmesi ve kol başına birden çok bağımsız ek eğitim tekrarı gerekir. Bu, yeni deney kimliği ve önceden yazılmış gerekçe ister.

## Soru ve kollar

Öğrencinin deneyim anındaki kararını, gerçekleşen sonucun kendi beklentisinden sapmasına göre düzeltmek, geçici bellek silindikten ve olağan öğrenme sürdükten sonra işe yarıyor mu?

| Kol | Hedef |
|---|---|
| A | Ek güncelleme yok |
| B | Bellekli öğretmen, düzeltmesiz |
| C | Bellekli öğretmen + kendi sonucu · **birincil aday** |
| D | Bellekli öğretmen + başka örneğin sonucu · eşleşme kontrolü |
| E | Belleksiz öğretmen + C ile aynı sonuç |

- **Kural:** z = kırp(avantaj / RMS, ±2), hedef = log_softmax(L + 0,5 · z · seçilen eylem). Avantaj, PPO'nun kendi ham GAE değeridir.
- **Örnekler:** 32 ortak PPO güncellemesinin son dördünden 512'şer, toplam 2.048. B, C, D ve E aynı adımları aynı sırada işler.
- **Aktarım:** 32 yardımcı güncelleme, hız 1e−4. Yalnız `orta` ve `eylem` katmanları değişir, son 21 satır donuktur.
- Seçilmeyen eylemlere getiri uydurulmaz. Avantaj nedensel doğruluk etiketi değildir.

## Ölçüm ve hüküm

- **Birincil sonuç:** 16 ek PPO güncellemesinden sonra, bellek silinmişken bölüm ödülü. 256 gecikmeli dünya; kıyaslar C−A, C−B, C−D.
- **Olumlu pilot:** üç düzeltilmiş (%98,33) alt sınır > 0, ana paneldeki (512 dünya) üç ortalama > 0, teknik denetimler tam ve müdahale ayrışmış.
- **Olumsuz işaret:** üç gecikmeli kıyastan birinin düzeltilmiş üst sınırı < 0. Teknik ihlal geçersizdir, kalanı belirsizdir.
- **Zarar uyarısı:** C−A yaşamı bir panelde düşerse veya A'da ≥ %80 olan bir beceri bir panelde ≥ 5 puan kaybederse.
- C−E ve E−B keşifseldir. Hiçbir sonuç ana öğrenciyi değiştirmez.

## 4B 1.1'den değişenler

1. Akıştan ek iz: seçilen eylemin log olasılığı, değer, süre sınırı değeri ve ham avantaj. PPO, rastgele akış ve bellek yazımı aynıdır.
2. Örnek seçimi yalnız 4B'nin F yöntemi; eylemden önce uykuda olan adımlar artık bütün kollardan çıkarılır.
3. Altı seçim kolu yerine beş hedef kolu.
4. Birincil sonuç gecikmeli panel.
5. Yeni anahtarlar. 4A ve 4B dünyalarıyla çakışma denetlenir.
6. 4A ve 4B klasörleri de SHA-256 ile izlenir.
7. Fazla, yinelenen veya yer değiştirmiş ölçüm partisi hükmü durdurur.

## Güvenlik ve süre

- Yazma yalnız `Dibekgoz/006B/Ders4C/8e411d8b82f2/` altındadır. Örnekler, hedefler ve avantajlar yalnız RAM'dedir.
- Araştırma kopyalarının 64 yuvalık bellek durumu, sürdürme ve bellekli ölçüm için `ortak.npz` içinde tutulur. Ayrı anı arşivi yoktur.
- Kesintide örnekler yeniden üretilir ve özetleri karşılaştırılır. Tutmazsa bütün kollar yeni denemede birlikte kurulur.
- 102 ölçüm partisi ve 112 PPO güncellemesi. 4B'nin T4 sürelerine göre ön kontrolle birlikte yaklaşık 16–18 dakika.
