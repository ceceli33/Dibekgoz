# Dibekgoz 006B · Ders 4D: Aynı andan karşılaştırmalı öğrenme ve ek sinir yolu

**Hüküm: BELİRSİZ.** Bu deney hiçbir sonuçta ana öğrenciye otomatik geçiş sağlamaz. Geçiş önerilmez.

- E−A belirsiz: toplam fayda gösterilmedi (1/3 tekrar pozitif). Bu, etki olmadığını göstermez.
- E−C belirsiz: ek sinir yolunun faydası gösterilmedi (2/3 tekrar pozitif). Bu, etki olmadığını göstermez.
- E−D belirsiz: karşılaştırmalı hedefin GAE'ye göre faydası gösterilmedi (3/3 tekrar pozitif). Bu, etki olmadığını göstermez.
- E−F belirsiz: doğru eşlemenin faydası gösterilmedi (1/3 tekrar pozitif). Bu, etki olmadığını göstermez.
- İHTİYAT UYARISI: E−A yaşam ortalaması gecikmeli panelde düştü; E−C yaşam ortalaması gecikmeli panelde düştü. Aralıklar ve tekrarlar aşağıda; belirsiz bir düşüş kesin zarar değildir.
- Öğrenme sinyali üç kayıtlı ölçütü de geçti: adaylar ayrışıyor, tekrarda tutarlı ve çapraz doğrulanmış kazanç pozitif.
- E karşılaştırmalı hedefi beklenen yönde izledi.
- Aktarım sonunda politikaları neredeyse aynı olan çiftler: E−C (KL 0,000002). 4B'de KL'si 0,000124 olan iki kopya 16 güncelleme sonra 0,51 ödül ayrılmıştı. Bu kıyaslardaki gecikmeli fark ek eğitimin rastlantısını yansıtabilir; üç tekrar bunu azaltır, ortadan kaldırmaz.
- Ek yolu kapatmanın gecikmeli ödüle etkisi belirsiz.

Deney `7c4b967fbcbe` · Tesla T4 · ana öğrenci değişmedi. Bütün kollar 3. ders sonu öğrencisinin araştırma kopyalarıdır. Dallanma, simülatör kullanan bir eğitim provasıdır; öğrencinin öğrenilmiş dünya modeli yoktur. Ek yolu araştırmacı ekledi; öğrenci kendi mimarisini geliştirmedi.

## İlk bakış: beş ayrı soru

| Soru | Bulgu |
|---|---|
| 1 · Bilgi değeri | Üç aday eşit: %32,3. Tek en iyinin tekrarda uyuşması: %62,9 (rastgele %33,3). Çapraz doğrulanmış kazanç +0,0489 [+0,0322; +0,0655] |
| 2 · Ağırlıklara aktarım | E−G: karşılaştırmalı z + iken +0,08, − iken -0,06 puan. C−B: +0,06 / -0,06 puan |
| 3 · Yeni dünyada oyun (silmeden hemen sonra) | E−A +0,12 [-0,07; +0,32] · E−C -0,01 [-0,07; +0,04] |
| 4 · Kalıcılık (ek öğrenmeden sonra) | E−A -0,01 [-0,20; +0,18] · E−C +0,08 [-0,09; +0,26] |
| 5 · Mimari maliyeti | 99954 parametre (mevcut 97618). Yolun ortalama logit katkısı 0,0061. Aynı E ağırlıklarında yol açık − kapalı gecikmeli ödül -0,06 [-0,13; +0,00] |

### Birincil kıyaslar: gecikmeli bölüm ödülü

Eşli dünya farkı, 3 tekrarın eşit ağırlıklı ortalaması. Tekrar başına 256 dünya. Aralıklar gerçekleşen 3 ek eğitime koşulludur; 768 dünya 768 bağımsız eğitim değildir. Kararlar yuvarlanmamış değerlerle verildi.

| Birincil kıyas | Ortalama [%95] | Düzeltilmiş %98,75 | Tekrar 1 / 2 / 3 | Ana panel (512 dünya) |
|---|---|---|---|---|
| E−A | -0,01 [-0,20; +0,18] | [-0,25; +0,23] | -0,30 / -0,02 / +0,30 | +0,12 [-0,07; +0,32] |
| E−C | +0,08 [-0,09; +0,26] | [-0,14; +0,31] | -0,14 / +0,20 / +0,20 | -0,01 [-0,07; +0,04] |
| E−D | +0,06 [-0,12; +0,24] | [-0,17; +0,28] | +0,04 / +0,13 / +0,01 | -0,09 [-0,23; +0,04] |
| E−F | +0,03 [-0,16; +0,21] | [-0,21; +0,26] | -0,14 / -0,02 / +0,23 | -0,01 [-0,15; +0,12] |

| Keşifsel (hükme girmez) | Ortalama [%95] | Düzeltilmiş %98,75 | Tekrar 1 / 2 / 3 | Ana panel (512 dünya) |
|---|---|---|---|---|
| C−B | -0,10 [-0,28; +0,08] | [-0,33; +0,12] | +0,08 / -0,22 / -0,16 | -0,02 [-0,15; +0,11] |
| D−B | -0,08 [-0,25; +0,09] | [-0,30; +0,14] | -0,10 / -0,16 / +0,03 | +0,06 [+0,02; +0,10] |
| E−G | +0,02 [-0,17; +0,20] | [-0,21; +0,25] | -0,37 / +0,02 / +0,41 | -0,06 [-0,19; +0,06] |
| (E−D)−(C−B) etkileşimi | +0,16 [-0,09; +0,41] | [-0,14; +0,47] | -0,04 / +0,35 / +0,17 | -0,07 [-0,15; -0,00] |
| E yol açık − E yol kapalı | -0,06 [-0,13; +0,00] | [-0,15; +0,02] | -0,15 / -0,05 / +0,01 | +0,02 [-0,04; +0,08] |

Tekrar ortalamalarının en küçüğü ve en büyüğü: E−A -0,30 … +0,30; E−C -0,14 … +0,20; E−D +0,01 … +0,13; E−F -0,14 … +0,23.

| Kol | Ödül: gecikmeli | Tekrar 1 / 2 / 3 | Ödül: ana, silinmiş | Ödül: ana, bellekli | Yaşam: gecikmeli | Yaşam: ana |
|---|---|---|---|---|---|---|
| A · mevcut ağ, ek aktarım yok | 17,38 | 17,54 / 17,42 / 17,18 | 17,26 | 17,48 | 442,8 | 424,2 |
| B · mevcut ağ + GAE düzeltmesi | 17,39 | 17,30 / 17,43 / 17,44 | 17,42 | ölçülmedi | 457,2 | 442,6 |
| C · mevcut ağ + karşılaştırmalı hedef | 17,29 | 17,37 / 17,21 / 17,28 | 17,40 | 17,46 | 440,3 | 440,8 |
| D · genişletilmiş ağ + GAE düzeltmesi | 17,31 | 17,19 / 17,27 / 17,47 | 17,48 | ölçülmedi | 438,6 | 459,8 |
| E · genişletilmiş ağ + karşılaştırmalı hedef (birincil aday) | 17,37 | 17,23 / 17,40 / 17,48 | 17,39 | 17,46 | 434,9 | 444,6 |
| F · genişletilmiş ağ + karıştırılmış karşılaştırma | 17,35 | 17,37 / 17,42 / 17,24 | 17,40 | ölçülmedi | 464,3 | 450,4 |
| G · genişletilmiş ağ + düzeltmesiz öğretmen | 17,35 | 17,60 / 17,39 / 17,07 | 17,45 | ölçülmedi | 447,4 | 451,1 |

### Mimari karar

Bulgular tek bir mimari kararı ayırmadı. Geçmiş tanısına ve ihtiyaçlar arası girişime bakmadan ağı büyütme. Ders 4E kendiliğinden başlamaz.

## 1 · Bilgi değeri

| Kaynak güncelleme | 28 | 29 | 30 | 31 |
|---|---|---|---|---|
| Uygun ve uyanık aday adım | 6084 | 6481 | 5985 | 6515 |
| Seçilen an | 512 | 512 | 512 | 512 |
| GAE RMS | 0,4068 | 0,4389 | 0,4594 | 0,4284 |
| Karşılaştırma ölçeği s | 0,28758 | 0,28749 | 0,26426 | 0,27471 |
| Karşılaştırma sinyali sıfır mı | hayır | hayır | hayır | hayır |
| Karşılaştırmalı z: + / − / 0 (üç aday) | 543 / 560 / 433 | 491 / 490 / 555 | 502 / 520 / 514 | 517 / 533 / 486 |
| GAE z: + / − / 0 | 252 / 260 / 0 | 215 / 297 / 0 | 247 / 265 / 0 | 254 / 258 / 0 |
| Kırpılan: GAE / karşılaştırma | 42 / 110 | 40 / 108 | 35 / 100 | 30 / 89 |
| Simülasyon adımı / üst sınır | 48596 / 49152 | 48629 / 49152 | 48637 / 49152 | 48940 / 49152 |
| Kısa ufuklu an | 0 | 0 | 0 | 0 |
| Aynı ana dönüşte yeniden örneklenince ayrılan eylem | 0 | 0 | 0 | 0 |

Karşılaştırma sinyali sıfır olan blok sayısı: 0.

| Ölçü | Değer |
|---|---|
| Üç adayın iki tekrar ortalaması eşit | %32,3 |
| Tek tekrarda üç aday eşit (1. / 2.) | %40,4 / %41,5 |
| En iyi aday bağlı | %44,7 |
| İki tekrarda da tek en iyi bulunan an | 725/2048 (%35,4) |
| Bunlarda en iyi aynı / farklı | %62,9 / %37,1 |
| Çapraz kazanç: bir tekrarda seçilenin öbüründe gerçek eyleme farkı | +0,04892 [+0,03222; +0,06554] |
| Çapraz kazanç + / − / 0 | %25,4 / %28,4 / %46,2 |
| Karşılaştırma için: aynı tekrarın kendi maksimumu (iyimser, başarı değildir) | +0,18142 |
| Aday getirileri, ortalama (gerçek / 2. / 3.) | 0,5709 / 0,5326 / 0,5263 |
| Farklı ilk eylem, aynı sonraki gözlem / aynı sonraki durum (çift) | %14,3 / %13,4 |
| Değer eklenince en iyi aday değişen / çift sırası ters dönen / bağı çözülen | %50,8 / %12,4 / %29,1 |
| Ödül bütün dallarda eşit | %32,2 |
| Ödül eşit ama can, hasar veya ihtiyaç farklı | %15,5 |
| Ödül eşit ama yaşanan adım farklı | %0,0 |

| Gerçek eylemde GAE işareti | Karşılaştırma − | Karşılaştırma 0 | Karşılaştırma + |
|---|---|---|---|
| − | 313 | 411 | 356 |
| 0 | 0 | 0 | 0 |
| + | 286 | 252 | 430 |

Sıfırlar dışında işaret uyumu %53,6. İki ölçünün ufku ve referansı farklıdır; uyuşmazlık doğrudan GAE hatası değildir. Çapraz kazanç aralığı ardışık anları bağımsız sayar, gerçek belirsizlik daha geniştir.

**Geçmiş tanısı.** Aynı ihtiyaçlarda, zaman komşuları dışlanınca karşılaştırılabilir 1742 an çifti var. Temsili benzer (kosinüs ≥ 0,99) 0 çiftin ölçülemedi kadarında tercih farklı; benzer olmayanlarda oran %37,8. Bu, geçmiş bilgisinin eksik olduğunu tek başına kanıtlamaz: tercih gürültüsü de aynı görünümü verir.

## 2 · Hedefler ve ağırlıklara aktarım

| Hedef | Öğretmene KL, ortalama | Medyan / %90 / %99 | En olası eylemi değişen | Kendi z'si + (puan) | Kendi z'si − (puan) |
|---|---|---|---|---|---|
| GAE (B ve D) | 0,00811 | 0,0007 / 0,0234 / 0,1086 | %2,9 | +2,90 | -2,91 |
| Karşılaştırmalı (C ve E) | 0,01667 | 0,0001 / 0,0521 / 0,2471 | %2,8 | +2,86 | -2,67 |
| Tanı: karşılaştırma yalnız gerçek eylemde (eğitilmedi) | 0,00556 | 0,0000 / 0,0133 / 0,1014 | %1,6 | +2,56 | -2,89 |
| Karıştırılmış (F) | 0,01883 | 0,0001 / 0,0531 / 0,2926 | %3,8 | +2,97 | -2,86 |

Düzeltmenin örnek başına RMS normu: GAE 0,876, karşılaştırmalı 1,333, yalnız gerçek eylemde 0,775. Etkin örnek: GAE %100,0, karşılaştırmalı %67,7. İki hedef farklı sayıda eylemi etkiler; farkları yalnız bilgi kalitesine bağlanamaz. F'de değeri gerçekten değişen düzeltme %58,4, örnek %67,7.

Eğitimde kullanılan aynı 2048 gözlemde, yeni bellek boş ve kapalı. Bu uyum yeni dünya başarısı değildir. A satırı aktarım öncesidir.

| Politika | GAE hedefine KL | Karşılaştırmalı hedefe KL | Karıştırılmış hedefe KL | Düzeltmesiz öğretmene KL |
|---|---|---|---|---|
| A | 0,05607 | 0,06686 | 0,07070 | 0,04973 |
| B | 0,03237 | 0,04305 | 0,04759 | 0,02666 |
| C | 0,03323 | 0,04268 | 0,04829 | 0,02714 |
| D | 0,03229 | 0,04297 | 0,04750 | 0,02659 |
| E | 0,03317 | 0,04261 | 0,04821 | 0,02708 |
| F | 0,03309 | 0,04357 | 0,04640 | 0,02673 |
| G | 0,03241 | 0,04269 | 0,04691 | 0,02620 |

| Olasılık farkı (puan) | Karşılaştırmalı z + | Karşılaştırmalı z − | GAE z +, gerçek eylem | GAE z −, gerçek eylem | Karşılaştırma yönüne uyum | KL |
|---|---|---|---|---|---|---|
| C−A | +0,41 | -0,00 | +0,24 | +0,45 | %49,4 | 0,017767 |
| C−B | +0,06 | -0,06 | -0,07 | +0,05 | %52,3 | 0,000198 |
| D−B | -0,00 | -0,00 | +0,00 | +0,00 | %48,7 | 0,000002 |
| D−G | +0,02 | -0,01 | +0,08 | -0,08 | %49,8 | 0,000081 |
| E−A | +0,41 | -0,00 | +0,24 | +0,45 | %49,4 | 0,017724 |
| E−C | -0,00 | -0,00 | +0,00 | +0,00 | %50,1 | 0,000002 |
| E−D | +0,06 | -0,06 | -0,07 | +0,05 | %52,5 | 0,000203 |
| E−F | +0,13 | -0,09 | +0,08 | +0,02 | %53,0 | 0,000398 |
| E−G | +0,08 | -0,06 | +0,01 | -0,03 | %52,8 | 0,000173 |
| F−G | -0,05 | +0,03 | -0,08 | -0,06 | %47,8 | 0,000187 |

Eğitimde kullanılmayan 2048 ortak gözlemde, silinmiş politikalar:

| Kol | Tam öğretmene KL | Yalnız uyanık KL | Aynı en olası eylem | Değer sapması (A'dan) | Risk sapması (A'dan) |
|---|---|---|---|---|---|
| A | 0,04498 | 0,05032 | %90,7 | 0,0000 | 0,0000 |
| B | 0,02671 | 0,02895 | %91,3 | 0,0132 | 0,0041 |
| C | 0,02713 | 0,02937 | %91,0 | 0,0145 | 0,0044 |
| D | 0,02670 | 0,02892 | %91,3 | 0,0128 | 0,0040 |
| E | 0,02712 | 0,02934 | %91,0 | 0,0139 | 0,0043 |
| F | 0,02689 | 0,02912 | %91,6 | 0,0138 | 0,0042 |
| G | 0,02694 | 0,02919 | %91,2 | 0,0141 | 0,0041 |

| Kolların politikaları | E−A | E−C | E−D | E−F | C−B | D−B | E−G |
|---|---|---|---|---|---|---|---|
| KL | 0,014785 | 0,000002 | 0,000145 | 0,000302 | 0,000142 | 0,000002 | 0,000132 |
| Aynı en olası eylem | %92,1 | %99,9 | %99,4 | %98,8 | %99,1 | %99,7 | %99,3 |

## 3 · Ek sinir yolu

| Kol | Ortalama logit katkısı | En büyük | Etkin boyut (16 üzerinden) | U değişimi | b normu | V normu | Yol kapanınca KL | Yol kapanınca aynı en olası eylem |
|---|---|---|---|---|---|---|---|---|
| D | 0,0060 | 0,023 | 6,93 | 0,0217 | 0,0027 | 0,0204 | 0,000009 | %99,8 |
| E | 0,0061 | 0,020 | 6,87 | 0,0223 | 0,0027 | 0,0198 | 0,000010 | %100,0 |
| F | 0,0058 | 0,022 | 6,88 | 0,0214 | 0,0025 | 0,0195 | 0,000008 | %99,9 |
| G | 0,0060 | 0,023 | 6,91 | 0,0215 | 0,0025 | 0,0206 | 0,000009 | %99,8 |
| E, tekrar 1 sonunda | 0,0151 | 0,063 | 4,99 | 0,0935 | 0,0064 | 0,0597 | 0,000127 | %96,9 |
| E, tekrar 2 sonunda | 0,0166 | 0,080 | 4,73 | 0,0941 | 0,0051 | 0,0654 | 0,000148 | %96,9 |
| E, tekrar 3 sonunda | 0,0239 | 0,082 | 4,27 | 0,1141 | 0,0071 | 0,0722 | 0,000253 | %100,0 |

Parametre artışı, hesaplama ve güncelleme serbestliğini de artırır; sonuç benzersiz bir mimari üstünlük olarak sunulamaz. Ek yol yalnız orta temsili görür; temsilde kaybolmuş geçmiş bilgisini geri getiremez. Yol kapatma, ortak ağırlıklardaki değişimi geri almaz.

## 4 · Yaşam ve beceriler

| Ana panel, silinmiş (512 dünya) | A | B | C | D | E | F | G |
|---|---|---|---|---|---|---|---|
| Ödül / bölüm | 17,26 | 17,42 | 17,40 | 17,48 | 17,39 | 17,40 | 17,45 |
| Yaşam (adım) | 424,2 | 442,6 | 440,8 | 459,8 | 444,6 | 450,4 | 451,1 |
| Ölüm / 1.000 geçiş | 2,353 | 2,251 | 2,260 | 2,166 | 2,245 | 2,211 | 2,217 |
| Başarım / bölüm | 18,16 | 18,32 | 18,30 | 18,38 | 18,29 | 18,30 | 18,35 |
| Ölüm anında su 0 | 325/511 (%63,6) | 329/510 (%64,5) | 326/510 (%63,9) | 327/510 (%64,1) | 323/511 (%63,2) | 348/510 (%68,2) | 321/512 (%62,7) |
| Ölüm anında besin 0 | 71/511 (%13,9) | 57/510 (%11,2) | 73/510 (%14,3) | 63/510 (%12,4) | 68/511 (%13,3) | 69/510 (%13,5) | 69/512 (%13,5) |
| Su ≤ 3'e düşüşlerden içerek çıkış | 536/985 (%54,4) | 557/1013 (%55,0) | 566/1023 (%55,3) | 598/1055 (%56,7) | 593/1054 (%56,3) | 567/1035 (%54,8) | 575/1030 (%55,8) |
| Su içme / bölüm | 5,87 | 6,27 | 6,24 | 6,75 | 6,32 | 6,37 | 6,51 |
| Beslenme / bölüm | 3,11 | 3,29 | 3,18 | 3,40 | 3,20 | 3,29 | 3,31 |
| Can kaybı / bölüm | 15,46 | 15,92 | 15,70 | 16,23 | 15,89 | 15,81 | 15,85 |
| Demir / bölüm | 2,17 | 2,29 | 2,21 | 2,29 | 2,20 | 2,26 | 2,29 |
| Araç / bölüm | 5,27 | 5,38 | 5,40 | 5,41 | 5,41 | 5,40 | 5,44 |
| Uykuda adım payı | %16,8 | %17,6 | %17,3 | %18,1 | %17,5 | %17,5 | %17,7 |

| Gecikmeli panel, 3 tekrar birlikte, silinmiş (768 dünya) | A | B | C | D | E | F | G |
|---|---|---|---|---|---|---|---|
| Ödül / bölüm | 17,38 | 17,39 | 17,29 | 17,31 | 17,37 | 17,35 | 17,35 |
| Yaşam (adım) | 442,8 | 457,2 | 440,3 | 438,6 | 434,9 | 464,3 | 447,4 |
| Ölüm / 1.000 geçiş | 2,258 | 2,184 | 2,265 | 2,274 | 2,299 | 2,142 | 2,232 |
| Başarım / bölüm | 18,28 | 18,29 | 18,18 | 18,21 | 18,27 | 18,24 | 18,25 |
| Ölüm anında su 0 | 484/768 (%63,0) | 454/767 (%59,2) | 438/766 (%57,2) | 462/766 (%60,3) | 468/768 (%60,9) | 411/764 (%53,8) | 456/767 (%59,5) |
| Ölüm anında besin 0 | 117/768 (%15,2) | 110/767 (%14,3) | 84/766 (%11,0) | 106/766 (%13,8) | 110/768 (%14,3) | 126/764 (%16,5) | 106/767 (%13,8) |
| Su ≤ 3'e düşüşlerden içerek çıkış | 922/1576 (%58,5) | 957/1613 (%59,3) | 946/1597 (%59,2) | 926/1592 (%58,2) | 795/1461 (%54,4) | 1053/1675 (%62,9) | 865/1511 (%57,2) |
| Su içme / bölüm | 6,47 | 6,92 | 6,58 | 6,51 | 6,20 | 7,41 | 6,68 |
| Beslenme / bölüm | 3,15 | 3,36 | 3,38 | 3,24 | 3,04 | 3,37 | 3,25 |
| Can kaybı / bölüm | 16,03 | 16,38 | 16,04 | 15,98 | 15,72 | 16,55 | 15,93 |
| Demir / bölüm | 2,12 | 2,22 | 2,05 | 2,07 | 2,21 | 2,20 | 2,18 |
| Araç / bölüm | 5,32 | 5,38 | 5,26 | 5,26 | 5,39 | 5,28 | 5,40 |
| Uykuda adım payı | %17,9 | %18,1 | %17,7 | %17,6 | %17,4 | %18,8 | %17,8 |

Ölüm anında su veya besinin 0 olması eşzamanlılıktır, ölüm nedeni değildir.

| E−A | Gecikmeli | Tekrar 1 / 2 / 3 | Ana |
|---|---|---|---|
| Yaşam (adım) | -7,9 [-31,1; +15,5] | -48,7 / +23,2 / +1,8 | +20,4 [-8,2; +49,6] |
| Başarım | -0,0 [-0,2; +0,2] | -0,3 / -0,0 / +0,3 | +0,1 [-0,1; +0,3] |
| Su içme | -0,3 [-1,0; +0,4] | -1,4 / +0,5 / +0,0 | +0,5 [-0,4; +1,3] |
| Beslenme | -0,1 [-0,3; +0,1] | -0,5 / +0,0 / +0,1 | +0,1 [-0,2; +0,4] |
| Can kaybı | -0,3 [-0,9; +0,3] | -0,8 / +0,3 / -0,4 | +0,4 [-0,3; +1,2] |
| Demir | +0,1 [-0,0; +0,2] | -0,2 / +0,0 / +0,4 | +0,0 [-0,1; +0,2] |
| Araç | +0,1 [-0,1; +0,2] | -0,2 / +0,1 / +0,3 | +0,1 [+0,0; +0,3] |
| Kritik susuzluğu giderme | -0,2 [-0,3; +0,0] | -0,5 / +0,1 / -0,1 | +0,1 [-0,1; +0,3] |
| Uykuda adım | -3,5 [-10,1; +3,2] | -20,8 / +6,9 / +3,5 | +6,5 [-1,7; +14,7] |

| E−C | Gecikmeli | Tekrar 1 / 2 / 3 | Ana |
|---|---|---|---|
| Yaşam (adım) | -5,4 [-29,8; +18,0] | -35,4 / +11,2 / +8,2 | +3,8 [-6,2; +14,0] |
| Başarım | +0,1 [-0,1; +0,3] | -0,1 / +0,2 / +0,2 | -0,0 [-0,1; +0,0] |
| Su içme | -0,4 [-1,1; +0,4] | -1,9 / +0,4 / +0,3 | +0,1 [-0,2; +0,4] |
| Beslenme | -0,3 [-0,6; -0,1] | -0,6 / -0,3 / -0,1 | +0,0 [-0,1; +0,1] |
| Can kaybı | -0,3 [-0,9; +0,3] | -1,4 / +0,4 / -0,0 | +0,2 [-0,1; +0,5] |
| Demir | +0,2 [+0,0; +0,3] | -0,2 / +0,3 / +0,4 | -0,0 [-0,1; +0,0] |
| Araç | +0,1 [+0,0; +0,2] | +0,0 / +0,2 / +0,2 | +0,0 [-0,0; +0,1] |
| Kritik susuzluğu giderme | -0,2 [-0,4; -0,0] | -0,6 / +0,0 / +0,0 | +0,1 [-0,0; +0,1] |
| Uykuda adım | -2,3 [-9,2; +4,4] | -11,4 / +2,3 / +2,2 | +1,6 [-1,3; +4,5] |

| Beceri · Ana panel | A | B | C | D | E | F | G | E − A |
|---|---|---|---|---|---|---|---|---|
| odun toplama | %100,0 | %100,0 | %100,0 | %100,0 | %100,0 | %100,0 | %100,0 | +0,0 [+0,0; +0,0] puan |
| masa kurma | %100,0 | %99,8 | %99,8 | %99,8 | %99,8 | %99,8 | %99,8 | -0,2 [-0,6; +0,0] puan |
| inek yeme | %94,9 | %95,5 | %95,5 | %96,3 | %95,1 | %96,5 | %95,5 | +0,2 [-2,1; +2,5] puan |
| fidan toplama | %99,2 | %98,8 | %98,8 | %99,0 | %98,8 | %98,8 | %98,6 | -0,4 [-1,2; +0,4] puan |
| su içme | %83,4 | %87,1 | %85,4 | %87,7 | %85,2 | %83,8 | %86,3 | +1,8 [-2,0; +5,3] puan |
| tahta kazma | %100,0 | %99,8 | %99,8 | %99,8 | %99,8 | %99,8 | %99,8 | -0,2 [-0,6; +0,0] puan |
| tahta kılıç | %97,7 | %97,9 | %98,0 | %97,9 | %97,9 | %98,0 | %97,9 | +0,2 [-1,4; +1,8] puan |
| fidan dikme | %99,2 | %98,8 | %98,8 | %99,0 | %98,8 | %98,6 | %98,6 | -0,4 [-1,2; +0,4] puan |
| zombi yenme | %98,0 | %97,1 | %95,7 | %97,5 | %95,9 | %97,3 | %97,3 | -2,1 [-4,3; -0,2] puan |
| taş toplama | %99,4 | %99,8 | %99,8 | %99,8 | %99,8 | %99,6 | %99,4 | +0,4 [-0,4; +1,2] puan |
| taş koyma | %98,2 | %99,4 | %98,8 | %99,4 | %98,8 | %99,2 | %99,0 | +0,6 [-0,6; +2,0] puan |
| bitki yeme | %0,6 | %0,6 | %0,8 | %0,6 | %0,8 | %1,4 | %1,6 | +0,2 [-0,8; +1,2] puan |
| iskelet yenme | %81,2 | %77,5 | %77,7 | %78,5 | %77,5 | %79,5 | %77,3 | -3,7 [-8,4; +1,0] puan |
| taş kazma | %96,9 | %98,0 | %97,7 | %98,0 | %97,7 | %97,5 | %97,7 | +0,8 [-1,0; +2,5] puan |
| taş kılıç | %94,5 | %95,9 | %95,9 | %96,3 | %95,7 | %96,1 | %96,3 | +1,2 [-1,0; +3,5] puan |
| uyanma | %90,2 | %90,8 | %91,0 | %91,4 | %91,2 | %91,8 | %90,8 | +1,0 [-2,1; +4,3] puan |
| fırın kurma | %98,4 | %99,0 | %98,6 | %98,8 | %98,6 | %98,4 | %98,6 | +0,2 [-1,0; +1,4] puan |
| kömür toplama | %89,3 | %91,4 | %92,6 | %91,8 | %92,2 | %91,2 | %92,8 | +2,9 [+0,0; +5,9] puan |
| demir toplama | %86,3 | %88,9 | %87,3 | %88,3 | %87,9 | %86,5 | %87,7 | +1,6 [-2,0; +5,1] puan |
| elmas toplama | %0,4 | %0,0 | %0,6 | %0,0 | %0,8 | %0,4 | %0,4 | +0,4 [-0,6; +1,4] puan |
| demir kazma | %55,1 | %55,7 | %57,6 | %56,8 | %57,6 | %56,2 | %57,2 | +2,5 [-2,9; +8,0] puan |
| demir kılıç | %52,9 | %59,8 | %59,2 | %60,9 | %58,6 | %59,2 | %62,1 | +5,7 [+0,2; +11,1] puan |

| Beceri · Gecikmeli panel, 3 tekrar birlikte | A | B | C | D | E | F | G | E − A |
|---|---|---|---|---|---|---|---|---|
| odun toplama | %100,0 | %100,0 | %100,0 | %99,9 | %100,0 | %100,0 | %100,0 | +0,0 [+0,0; +0,0] puan |
| masa kurma | %99,3 | %99,7 | %99,9 | %99,7 | %99,5 | %99,9 | %99,9 | +0,1 [-0,4; +0,7] puan |
| inek yeme | %94,9 | %95,2 | %95,3 | %94,4 | %96,5 | %94,4 | %96,0 | +1,6 [-0,4; +3,5] puan |
| fidan toplama | %99,6 | %99,0 | %98,7 | %99,5 | %99,2 | %98,7 | %99,2 | -0,4 [-0,9; +0,0] puan |
| su içme | %84,9 | %88,0 | %85,4 | %86,1 | %86,6 | %87,8 | %84,8 | +1,7 [-1,4; +4,8] puan |
| tahta kazma | %99,3 | %99,7 | %99,9 | %99,7 | %99,5 | %99,9 | %99,9 | +0,1 [-0,4; +0,7] puan |
| tahta kılıç | %98,4 | %98,3 | %98,3 | %97,4 | %98,3 | %97,3 | %98,7 | -0,1 [-1,3; +0,9] puan |
| fidan dikme | %99,5 | %98,8 | %98,6 | %99,3 | %99,2 | %98,6 | %99,2 | -0,3 [-0,8; +0,3] puan |
| zombi yenme | %96,9 | %96,0 | %96,7 | %96,5 | %97,1 | %96,0 | %96,4 | +0,3 [-1,4; +2,0] puan |
| taş toplama | %99,3 | %99,6 | %99,2 | %99,5 | %99,1 | %99,6 | %99,7 | -0,3 [-1,0; +0,4] puan |
| taş koyma | %98,6 | %99,3 | %98,6 | %99,1 | %98,8 | %99,1 | %99,0 | +0,3 [-0,8; +1,3] puan |
| bitki yeme | %1,4 | %1,0 | %0,4 | %1,6 | %0,9 | %1,3 | %0,1 | -0,5 [-1,6; +0,5] puan |
| iskelet yenme | %81,1 | %81,8 | %79,8 | %79,8 | %77,7 | %78,4 | %75,5 | -3,4 [-7,3; +0,5] puan |
| taş kazma | %96,6 | %97,0 | %96,6 | %97,1 | %96,6 | %96,6 | %97,0 | +0,0 [-1,7; +1,7] puan |
| taş kılıç | %94,1 | %94,4 | %94,8 | %94,7 | %95,3 | %93,4 | %94,5 | +1,2 [-0,9; +3,3] puan |
| uyanma | %93,8 | %93,5 | %91,4 | %93,9 | %89,8 | %96,5 | %94,1 | -3,9 [-6,5; -1,3] puan |
| fırın kurma | %99,0 | %98,3 | %98,3 | %97,7 | %97,9 | %98,2 | %98,2 | -1,0 [-2,2; +0,1] puan |
| kömür toplama | %92,3 | %91,0 | %91,4 | %91,1 | %93,0 | %90,8 | %91,5 | +0,7 [-1,8; +3,1] puan |
| demir toplama | %86,2 | %85,9 | %86,1 | %85,4 | %85,9 | %86,1 | %85,7 | -0,3 [-3,5; +3,0] puan |
| elmas toplama | %0,7 | %0,7 | %0,7 | %0,4 | %0,5 | %0,9 | %0,5 | -0,1 [-0,9; +0,7] puan |
| demir kazma | %54,4 | %48,8 | %52,7 | %52,9 | %53,5 | %54,8 | %52,3 | -0,9 [-5,5; +3,6] puan |
| demir kılıç | %57,6 | %62,6 | %55,7 | %55,2 | %62,0 | %56,2 | %62,9 | +4,4 [-0,4; +9,1] puan |

Yerleşik becerilerde 5 puana ulaşan kayıp görülmedi. Bu, korunma kanıtı değildir. Tekrar bazında: 1: uyanma, demir toplama; 2: yok; 3: yok. Aralıklar 22 beceri için çoklu ölçüm düzeltmesi taşımaz. Craftax Classic zırh sunmaz.

### Uyku ve uyanma

Uyku fırsatı: Bir adımın başında uyanık ve enerji 9'un altında olmak. Craftax Classic'te uyku eylemi yalnız bu durumda etkilidir. Resmî uyanma başarımı sağ uyanmayla aynı değildir: ortam, uyuyan öğrenciye zombi vurunca da, vuruş öldürücü olsa bile başarımı verir.

| Ana panel | A | B | C | D | E | F | G |
|---|---|---|---|---|---|---|---|
| Uyku fırsatı olan dünya | 512/512 (%100,0) | 512/512 (%100,0) | 512/512 (%100,0) | 512/512 (%100,0) | 512/512 (%100,0) | 512/512 (%100,0) | 512/512 (%100,0) |
| Uykuya giren dünya | 475/512 (%92,8) | 479/512 (%93,6) | 478/512 (%93,4) | 481/512 (%93,9) | 478/512 (%93,4) | 483/512 (%94,3) | 479/512 (%93,6) |
| Resmî uyanma başarımı | 462/512 (%90,2) | 465/512 (%90,8) | 466/512 (%91,0) | 468/512 (%91,4) | 467/512 (%91,2) | 470/512 (%91,8) | 465/512 (%90,8) |
| En az bir kez sağ uyanan, girenlerde | 445/475 (%93,7) | 455/479 (%95,0) | 447/478 (%93,5) | 457/481 (%95,0) | 449/478 (%93,9) | 449/483 (%93,0) | 445/479 (%92,9) |
| Dinç uyanış / uyku | 926/1226 (%75,5) | 1036/1380 (%75,1) | 997/1337 (%74,6) | 1095/1449 (%75,6) | 1008/1353 (%74,5) | 1055/1395 (%75,6) | 1047/1370 (%76,4) |
| Saldırıyla sağ uyanış / uyku | 137/1226 (%11,2) | 158/1380 (%11,4) | 158/1337 (%11,8) | 165/1449 (%11,4) | 161/1353 (%11,9) | 167/1395 (%12,0) | 138/1370 (%10,1) |
| Uykuda ölüm / uyku | 163/1226 (%13,3) | 186/1380 (%13,5) | 182/1337 (%13,6) | 189/1449 (%13,0) | 184/1353 (%13,6) | 173/1395 (%12,4) | 185/1370 (%13,5) |
| Süre sınırında uykuda | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

| Gecikmeli panel, 3 tekrar birlikte | A | B | C | D | E | F | G |
|---|---|---|---|---|---|---|---|
| Uyku fırsatı olan dünya | 768/768 (%100,0) | 768/768 (%100,0) | 768/768 (%100,0) | 768/768 (%100,0) | 768/768 (%100,0) | 768/768 (%100,0) | 768/768 (%100,0) |
| Uykuya giren dünya | 741/768 (%96,5) | 732/768 (%95,3) | 719/768 (%93,6) | 739/768 (%96,2) | 703/768 (%91,5) | 746/768 (%97,1) | 734/768 (%95,6) |
| Resmî uyanma başarımı | 720/768 (%93,8) | 718/768 (%93,5) | 702/768 (%91,4) | 721/768 (%93,9) | 690/768 (%89,8) | 741/768 (%96,5) | 723/768 (%94,1) |
| En az bir kez sağ uyanan, girenlerde | 707/741 (%95,4) | 706/732 (%96,4) | 686/719 (%95,4) | 704/739 (%95,3) | 670/703 (%95,3) | 732/746 (%98,1) | 702/734 (%95,6) |
| Dinç uyanış / uyku | 1668/2159 (%77,3) | 1675/2185 (%76,7) | 1546/2086 (%74,1) | 1454/1994 (%72,9) | 1478/1957 (%75,5) | 1749/2329 (%75,1) | 1691/2225 (%76,0) |
| Saldırıyla sağ uyanış / uyku | 235/2159 (%10,9) | 250/2185 (%11,4) | 268/2086 (%12,8) | 266/1994 (%13,3) | 239/1957 (%12,2) | 298/2329 (%12,8) | 261/2225 (%11,7) |
| Uykuda ölüm / uyku | 256/2159 (%11,9) | 260/2185 (%11,9) | 272/2086 (%13,0) | 273/1994 (%13,7) | 240/1957 (%12,3) | 281/2329 (%12,1) | 273/2225 (%12,3) |
| Süre sınırında uykuda | 0 | 0 | 0 | 1 | 0 | 1 | 0 |

| Kol | Yeni bellek açık − silinmiş ödül, ana panel | Yaşam |
|---|---|---|
| A | +0,22 [+0,01; +0,41] | -2,3 [-28,4; +24,7] |
| C | +0,07 [-0,14; +0,28] | -2,2 [-31,5; +27,3] |
| E | +0,07 [-0,14; +0,28] | -1,4 [-31,6; +28,5] |

## 5 · Bütünlük

| Sınama | Sonuç |
|---|---|
| Aynı girdide 3. dersin PPO güncellemesiyle en büyük fark | 1.2e-07 |
| Ham avantaj, bağımsız GAE hesabıyla fark | 3.1e-06 |
| Aynı ana dönüş: blok sonu dünya, gözlem ve bağlam | tam sayılar aynı, kayan nokta farkı 0.0e+00 |
| Gerçek eylem, özgün alt anahtarla tek dünyada | tam sayılar aynı, kayan nokta farkı 0.0e+00 |
| Ek yol eklenince başlangıç farkı | 0.0e+00 |
| Resmî iki kümede ödül (ders 3) | 17,54 (17,54) · 17,30 (17,30) |
| Kapalı yol sızıntısı (sınır 0) | 0.0e+00 |
| Geniş ve dar ağ log farkı (sınır 1e-4) | 1.9e-05 |
| Olasılık farkı (sınır 1e-5) | 2.5e-06 |
| Maskeyle kapatma ile fiziksel silme farkı | 0.0e+00 |
| Boş bellekte okuma ağırlığı | 0.0e+00 |
| Yol maskesi ile yolu çıkarma farkı | 1.9e-05 |
| Altı kolun eski ağırlıkları geri alınınca A'dan en büyük fark | 0.0e+00 |
| Temiz CPU sürecinde en büyük fark (aktarım sonrası / gecikmeli) | 1.0e-05 / 1.4e-05 |
| Panel, eğitim ve eski ders dünyaları | 5568 başlangıç, çakışma yok |
| Teknik denetimler | hepsi tam |
| Ana kayıt, ders arşivleri, 4A, 4B ve 4C klasörleri | başta ve sonda aynı SHA-256 |

## 6 · Maliyet

| Aşama | Süre | Ayrıntı |
|---|---|---|
| Ortak öğrenme, dallar ve hedefler | 97 sn | 32 PPO, 262144 gerçek geçiş; ayrıca 194802 simülasyon adımı (üst sınır 196608), 8 sn |
| Aktarım B | 2.28 sn | 32 yardımcı güncelleme, minibatch KL 0.04704 → 0.03237, mevcut-97618 |
| Aktarım C | 2.28 sn | 32 yardımcı güncelleme, minibatch KL 0.05345 → 0.04163, mevcut-97618 |
| Aktarım D | 2.47 sn | 32 yardımcı güncelleme, minibatch KL 0.04704 → 0.03233, genis-99954 |
| Aktarım E | 2.53 sn | 32 yardımcı güncelleme, minibatch KL 0.05345 → 0.04163, genis-99954 |
| Aktarım F | 2.27 sn | 32 yardımcı güncelleme, minibatch KL 0.04295 → 0.04637, genis-99954 |
| Aktarım G | 2.27 sn | 32 yardımcı güncelleme, minibatch KL 0.03752 → 0.02403, genis-99954 |
| Ek olağan eğitim | 177 sn | 3 tekrar × 7 kol × 16 PPO |
| Ölçümler | 1047 sn | en yüksek VRAM 0.25 GB · oturum 1 |

## Sınırlar

- Üç tekrar yalnız ek öğrenmenin rastlantısını çeşitlendirir. Ortak öğrenci, dal hedefleri ve aktarım paylaşılır; üç bağımsız tam eğitim değildir ve eğitim değişkenliğini güvenilir biçimde ölçmez.
- Ortak 32 güncelleme, 3. ders öğrencisinin 4A, 4B ve 4C ile aynı deterministik devamıdır; yeni bir bağımsız eğitim değildir.
- Karşılaştırmalı getiri 16 adımla sınırlıdır; daha geç sonuçları göremez. Üç aday 17 eylemin tamamını temsil etmez.
- Dallar öğrencinin kendi donuk politikasıyla sürer. 'Daha iyi eylem', bu politika altında kısa vadede daha iyi demektir.
- Düzeltme kuralı, ufuk, aday sayısı ve ek yol insan tasarımıdır; sonuçlara göre tarama yapılmadı.
- 512 ve tekrar başına 256 dünya küçük ödül farklarını kesin ayırmayı garanti etmez. Belirsizlik eşdeğerlik değildir.

Kod `006B-Ders4D-1.1` (`3c3bfac6b2975531`) · JAX 0.11.1 · Craftax 1.7.0 · yapılandırma ölçümden önce `yapilandirma.json` dosyasına yazıldı.
