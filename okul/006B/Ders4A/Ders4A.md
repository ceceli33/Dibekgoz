# Dibekgoz 006B · Ders 4A: Geçici anıdan kalıcı öğrenmeye

**Hüküm: BELİRSİZ.** Ana öğrenciye geçiş önerilmez.

- Yaşam veya yerleşik becerilerde zarar kuşkusu var. Gecikmeli beceri uyarıları — uyanma
- En az bir düzeltilmiş aralık sıfırı kapsıyor. Bu, fark olmadığını veya bilginin korunduğunu göstermez; pilot küçük bir etkiyi ayıramamış olabilir.
- C’nin ortalama KL uzaklığı en küçük. Bu sıralama tek başına özgül anı aktarımını kanıtlamaz. Bu, ödül kazancı demek değildir; iki sonuç ayrıdır.
- Duyarlılık panelinde yeni bellek açıkken ödül daha yüksek.
- Bellek açıkken kazanç var, silince C kolunda gösterilemedi: geçici belleğe bağımlılık sürüyor olabilir.

Deney `e4f25ce7bf19` · Tesla T4 · ana öğrenci değişmedi. Bütün kollar 3. ders sonu öğrencisinin araştırma kopyalarıdır.

## Birincil sonuç: izler silindikten sonra ödül

Eşli fark, ortalama [%95 aralık]. Hüküm yalnız ana panelin düzeltilmiş %98,33 aralığına ve gecikmeli panelin yönüne bakar.

| Kıyas | Ana panel (128 dünya) | Düzeltilmiş %98,33 | Gecikmeli panel (128 dünya) | Duyarlılık paneli (1024 dünya, hükme girmez) |
|---|---|---|---|---|
| C−A | +0,08 [-0,32; +0,46] | [-0,40; +0,54] | +0,33 [-0,15; +0,81] | +0,07 [-0,07; +0,21] |
| C−B | -0,05 [-0,41; +0,30] | [-0,49; +0,38] | -0,01 [-0,41; +0,42] | +0,03 [-0,12; +0,17] |
| C−D | +0,23 [-0,10; +0,58] | [-0,19; +0,66] | +0,26 [-0,21; +0,76] | -0,09 [-0,19; +0,02] |

| Kol | Ödül: ana, silinmiş | Ödül: ana, bellekli | Yaşam: ana, silinmiş | Ödül: gecikmeli | Yaşam: gecikmeli |
|---|---|---|---|---|---|
| A · ek güncelleme yok | 17,27 | 17,48 | 444,3 | 17,12 | 423,3 |
| B · bellek kapalı öğretmen | 17,40 | 17,50 | 451,8 | 17,46 | 440,0 |
| C · tam bellekli öğretmen (konsolidasyon) | 17,35 | 17,34 | 441,4 | 17,45 | 472,4 |
| D · içeriği karıştırılmış öğretmen | 17,11 | 17,50 | 448,1 | 17,19 | 511,3 |

## Yeni bellek kaynağı işe yarıyor mu?

3. ders öğrencisinde belleği kapatmak, gözlemlerin %11,3'inde en olası eylemi değiştirdi (KL 0,0302).

| Karşılaştırma | Ödül farkı | Yaşam farkı |
|---|---|---|
| 3. ders öğrencisi, açık − yalnız maske kapalı | +0,50 [+0,02; +1,00] | +8,7 [-54,9; +71,0] |
| 3. ders öğrencisi, açık − fiziksel olarak boş | +0,50 [+0,02; +1,00] | +8,7 [-54,9; +71,0] |
| 3. ders öğrencisi, açık − ortalamada sabit | +0,15 [-0,30; +0,58] | +3,8 [-68,8; +72,4] |
| Ortak kopya, açık − silinmiş (ana panel) | +0,20 [-0,18; +0,59] | -7,2 [-64,5; +46,1] |
| Ortak kopya, açık − silinmiş (duyarlılık paneli) | +0,19 [+0,03; +0,34] | +7,8 [-13,1; +28,4] |

## Davranış aktarımı (serbest oyundan ayrı)

| Kol, bellek silinmiş | Tam öğretmene KL | Aynı en olası eylem | Değer sapması | Risk sapması |
|---|---|---|---|---|
| A | 0,05977 | %88,9 | 0,0000 | 0,0000 |
| B | 0,05772 | %88,6 | 0,0186 | 0,0043 |
| C | 0,03515 | %90,4 | 0,0411 | 0,0057 |
| D | 0,04022 | %89,6 | 0,0499 | 0,0051 |

Doğru ve karıştırılmış içerik arasındaki KL 0,03280. 64 dolu yuvanın 58'inde içerik gerçekten değişti. Bu değer küçükse C ile D'nin öğretmenleri zaten benzerdir ve kıyas zayıftır. Karıştırma tehlike ve kazanç gruplarını ayrı tuttuğundan yalnız grup içindeki içeriğin özgüllüğünü sınar.

## Yaşam ve beceriler

| C − A | Ana | Gecikmeli | Duyarlılık |
|---|---|---|---|
| Yaşam (adım) | -2,9 [-67,3; +61,9] | +49,1 [-10,0; +110,0] | +16,0 [-6,1; +38,0] |
| Başarım | +0,1 [-0,3; +0,5] | +0,3 [-0,1; +0,8] | +0,1 [-0,1; +0,2] |
| Su içme | -0,7 [-2,7; +1,4] | +1,3 [-0,5; +3,2] | +0,4 [-0,3; +1,1] |
| Beslenme | +0,0 [-0,6; +0,6] | +0,6 [+0,1; +1,2] | +0,1 [-0,1; +0,3] |
| Demir | +0,3 [-0,1; +0,6] | +0,1 [-0,3; +0,4] | +0,1 [-0,0; +0,2] |
| Araç | +0,2 [-0,1; +0,5] | +0,3 [-0,0; +0,6] | +0,1 [-0,0; +0,2] |
| Kritik susuzluğu giderme | -0,3 [-0,8; +0,1] | +0,2 [-0,2; +0,7] | +0,1 [-0,1; +0,2] |

| Ana panel, silinmiş | A | B | C | D |
|---|---|---|---|---|
| Ölüm / 1.000 geçiş | 2,22 | 2,21 | 2,25 | 2,21 |
| Ölüm anında su 0 | %51,6 | %60,2 | %54,3 | %61,4 |
| Su ≤ 3'ten içerek çıkış | %62,0 | %56,6 | %55,0 | %56,8 |
| Can kaybında yaratık payı | %84,5 | %80,9 | %81,6 | %80,8 |

| Beceri | A | C | C − A, ana | C − A, gecikmeli |
|---|---|---|---|---|
| odun toplama | %100,0 | %100,0 | +0,00 [+0,00; +0,00] | +0,00 [+0,00; +0,00] |
| masa kurma | %100,0 | %100,0 | +0,00 [+0,00; +0,00] | +0,01 [+0,00; +0,02] |
| inek yeme | %96,9 | %96,9 | +0,00 [-0,04; +0,04] | +0,05 [+0,00; +0,09] |
| fidan toplama | %100,0 | %100,0 | +0,00 [+0,00; +0,00] | +0,02 [-0,02; +0,05] |
| su içme | %89,1 | %89,1 | +0,00 [-0,07; +0,07] | -0,01 [-0,08; +0,06] |
| tahta kazma | %99,2 | %100,0 | +0,01 [+0,00; +0,02] | +0,02 [+0,00; +0,04] |
| tahta kılıç | %99,2 | %98,4 | -0,01 [-0,02; +0,00] | +0,03 [+0,01; +0,06] |
| fidan dikme | %100,0 | %100,0 | +0,00 [+0,00; +0,00] | +0,02 [+0,00; +0,05] |
| zombi yenme | %97,7 | %93,8 | -0,04 [-0,09; +0,01] | +0,00 [-0,03; +0,03] |
| taş toplama | %99,2 | %99,2 | +0,00 [-0,02; +0,02] | +0,02 [+0,00; +0,04] |
| taş koyma | %98,4 | %98,4 | +0,00 [-0,03; +0,03] | +0,02 [-0,02; +0,06] |
| bitki yeme | %1,6 | %0,0 | -0,02 [-0,04; +0,00] | -0,01 [-0,04; +0,02] |
| iskelet yenme | %73,4 | %77,3 | +0,04 [-0,06; +0,14] | +0,01 [-0,09; +0,10] |
| taş kazma | %96,9 | %95,3 | -0,02 [-0,05; +0,02] | +0,00 [-0,05; +0,05] |
| taş kılıç | %94,5 | %93,0 | -0,02 [-0,07; +0,04] | +0,02 [-0,04; +0,07] |
| uyanma | %95,3 | %93,0 | -0,02 [-0,09; +0,04] | -0,11 [-0,17; -0,05] |
| fırın kurma | %99,2 | %98,4 | -0,01 [-0,03; +0,02] | +0,04 [+0,00; +0,08] |
| kömür toplama | %89,8 | %89,8 | +0,00 [-0,07; +0,07] | +0,05 [-0,01; +0,10] |
| demir toplama | %85,9 | %85,2 | -0,01 [-0,09; +0,07] | +0,03 [-0,05; +0,12] |
| elmas toplama | %0,0 | %0,0 | +0,00 [+0,00; +0,00] | +0,00 [+0,00; +0,00] |
| demir kazma | %41,4 | %53,1 | +0,12 [-0,01; +0,24] | +0,10 [-0,02; +0,23] |
| demir kılıç | %58,6 | %63,3 | +0,05 [-0,07; +0,16] | +0,04 [-0,08; +0,16] |

Yerleşik becerilerde 5 puanı aşan düşüş görülmedi. Bu, korunma kanıtı değildir. Ölüm anında suyun 0 olması ölüm nedeni değildir. Aynı su kaynağına dönüş bu derste ölçülmedi.

## Bütünlük

| Sınama | Sonuç |
|---|---|
| Aynı girdide 3. dersin PPO güncellemesiyle en büyük fark | 1.2e-07 |
| Resmî iki kümede ödül (ders 3) | 17,54 (17,54) · 17,30 (17,30) |
| Maskeyle kapatma ile fiziksel silme farkı | 0.0e+00 |
| Silinmişken içerik değişince fark | 0.0e+00 |
| Boş bellekte okuma ağırlığı | 0.0e+00 |
| C'nin değişen ağırlıkları geri alınınca A'dan fark | 0.0e+00 |
| Yalnız ağırlık dosyasıyla temiz süreçte fark (CPU, GPU'ya göre) | 1.1e-05 |
| Ana kayıt ve ders arşivleri | başta ve sonda aynı SHA-256 |

## Maliyet

| Aşama | Süre | Ayrıntı |
|---|---|---|
| Ortak öğrenme | 22 sn | 32 PPO, 262144 geçiş, 226 yazma, 226 silme |
| Aktarım A | 2.42 sn | atıl kopya, ağırlık değişmedi |
| Aktarım B | 2.42 sn | 32 yardımcı güncelleme, KL 0.01248 → 0.00498 |
| Aktarım C | 2.22 sn | 32 yardımcı güncelleme, KL 0.08177 → 0.02920 |
| Aktarım D | 2.14 sn | 32 yardımcı güncelleme, KL 0.06146 → 0.02760 |
| Kalıcılık eğitimi | 33 sn | kol başına 16 PPO, 131072 geçiş |
| Ölçümler | 640 sn | en yüksek VRAM 0.19 GB · oturum 1 |

Ortak kopyada bellek: 64 dolu yuva, okuma başına etkin yuva 17,43, “hiçbir şey hatırlama” ağırlığı 0,0000. Etkin yuva, ağırlık dağılımından hesaplanan bir ölçüdür; okunan kayıt sayısı değildir.

## Sınırlar

- Bir eğitim akışı var. Aralıklar test dünyalarını kapsar, eğitim rastlantısını kapsamaz.
- Örnekleme kuralı insan tasarımıdır. Bu ders özerk anı seçimini, sınırsız kalıcılığı veya sinir ağı büyümesini göstermez.
- Öğretmen, öğrencinin bellekli kendi politikasıdır. Yanlış kararları da aktarılabilir.
- Kalıcılık yalnız kısa bir ek öğrenme sonrasında ölçüldü. Tekil anıların ayrıntısı değil, genel davranış ölçüldü.
- Bu ayarla 128 dünya, yalnız görece büyük ödül farklarını güvenle ayırabilir.

## Ders 4B önerisi

Bellek yalnız açıkken yararlı görünüyor. Aktarım yöntemini (örnek seçimi, süre, hedef) kontrollü kopyalarda araştır.

Ders 4B kendiliğinden başlamaz.

Kod `006B-Ders4A-1.1` (`b5bfbf41f398fd62`) · JAX 0.11.1 · Craftax 1.7.0 · yapılandırma ölçümden önce `yapilandirma.json` dosyasına yazıldı.
