# Dibekgoz 006B · Ders 4C: Sonuçtan öğrenen düzeltici hedef

**Hüküm: BELİRSİZ.** Bu deney hiçbir sonuçta ana öğrenciye otomatik geçiş sağlamaz. Geçiş önerilmez.

- C−A gecikmeli panelde belirsiz: ek işlemin net faydası gösterilmedi. Bu, etki olmadığını veya eşdeğerliği göstermez.
- C−B gecikmeli panelde belirsiz: sonuca göre düzeltmenin ek faydası gösterilmedi. Bu, etki olmadığını veya eşdeğerliği göstermez.
- C−D gecikmeli panelde belirsiz: sonucun kendi eylemiyle doğru eşleşmesinin önemi gösterilmedi. Bu, etki olmadığını veya eşdeğerliği göstermez.
- C−E belirgin ayrışmadı: hedefte bellekli dağılıma özgü bir üstünlük ilan edilemez.
- ZARAR UYARISI (ihtiyat amaçlı): C−A yaşam ortalaması ana panelde düştü. 22 beceri ve iki panel birlikte bakıldığı için rastlantı payı vardır.
- C'nin ağırlıkları düzeltilmiş hedefi izledi, ama oyunda kalıcı kazanç gösterilmedi. Hedefe yakınlık tek başına başarı değildir.
- Politikalar neredeyse aynı: C−B KL 0,000068, C−D KL 0,000072. 4B'de bu kadar yakın iki kopya 16 PPO güncellemesinden sonra 0,51 ödül ayrılmıştı. Bu kıyaslardaki gecikmeli fark, hangi yönde olursa olsun, tek başına düzeltmeye bağlanamaz.
- Yeni belleğin ödüle katkısı bu panelde belirsiz.
- Gecikmeli farklar tek eğitim akışından gelir. Aralıklar test dünyalarını örnekler; 16 PPO güncellemesinin eğitim rastlantısını kapsamaz.

Deney `8e411d8b82f2` · Tesla T4 · ana öğrenci değişmedi. Bütün kollar 3. ders sonu öğrencisinin araştırma kopyalarıdır. Düzeltme kuralı insan tasarımıdır; özerk anı seçimi, seçici budama veya kendi mimarisini geliştirme gösterilmedi.

## Birincil sonuç: silme ve 16 olağan güncellemeden sonra ödül

Eşli dünya farkı, ortalama [%95 aralık]. Hüküm gecikmeli panelin düzeltilmiş %98,33 aralığına bakar; kararlar yuvarlanmamış değerlerle verildi.

| Birincil kıyas | Gecikmeli panel (256 dünya) | Düzeltilmiş %98,33 | Ana panel, silmeden hemen sonra (512 dünya) |
|---|---|---|---|
| C−A | +0,09 [-0,17; +0,35] | [-0,23; +0,40] | -0,12 [-0,32; +0,08] |
| C−B | +0,08 [-0,23; +0,40] | [-0,29; +0,47] | -0,05 [-0,16; +0,06] |
| C−D | -0,00 [-0,26; +0,25] | [-0,32; +0,31] | -0,04 [-0,15; +0,07] |

| Keşifsel kıyas (hükme girmez) | Gecikmeli panel | %98,33 | Ana panel |
|---|---|---|---|
| C−E | -0,10 [-0,43; +0,24] | [-0,50; +0,31] | -0,02 [-0,24; +0,19] |
| E−B | +0,18 [-0,16; +0,51] | [-0,24; +0,59] | -0,03 [-0,25; +0,19] |

C−A toplam katkı, C−B düzeltmenin ek etkisi, C−D sonuç eşleşmesi, C−E hedefteki bellekli dağılımın katkısıdır. E, bellekli akışın avantajını kullanır; C−E belleğin geçmişteki bütün etkilerini ayırmaz. E−B birden fazla fark içerir.

## Birincil sonuç, bütün kollar

| Kol | Ödül: gecikmeli | Ödül: ana, silinmiş | Ödül: ana, bellekli | Yaşam: gecikmeli | Yaşam: ana |
|---|---|---|---|---|---|
| A · ek güncelleme yok | 17,28 | 17,34 | 17,24 | 460,5 | 461,2 |
| B · bellekli öğretmen, düzeltmesiz | 17,29 | 17,27 | 17,18 | 476,2 | 440,8 |
| C · bellekli öğretmen + kendi sonucu (birincil aday) | 17,37 | 17,22 | 17,16 | 469,1 | 458,2 |
| D · bellekli öğretmen + karıştırılmış sonuç | 17,37 | 17,26 | 17,21 | 461,4 | 452,4 |
| E · belleksiz öğretmen + kendi sonucu | 17,46 | 17,24 | 17,29 | 459,1 | 470,8 |

## 1 · Sinyal var mı?

| Kaynak güncelleme | 28 | 29 | 30 | 31 |
|---|---|---|---|---|
| Adım | 8192 | 8192 | 8192 | 8192 |
| Tam pencereli adım | 7745 | 7744 | 7762 | 7744 |
| Uykuda olduğu için dışlanan | 1404 | 1520 | 1364 | 1487 |
| Uygun ve uyanık aday | 6341 | 6224 | 6398 | 6257 |
| Seçilen örnek | 512 | 512 | 512 | 512 |
| Avantaj RMS | 0,4965 | 0,4170 | 0,4177 | 0,4382 |
| Avantaj ortalaması | -0,0087 | 0,0028 | -0,0637 | 0,0188 |
| En büyük mutlak avantaj | 3,460 | 2,459 | 2,790 | 2,576 |
| Adaylarda + / − / 0 | 2756 / 3585 / 0 | 2895 / 3329 / 0 | 2550 / 3848 / 0 | 2985 / 3272 / 0 |
| Örneklerde + / − / 0 | 194 / 318 / 0 | 206 / 306 / 0 | 223 / 289 / 0 | 256 / 256 / 0 |
| Örneklerde kırpılan (mutlak avantaj > 2·RMS) | 33/512 (%6,4) | 33/512 (%6,4) | 34/512 (%6,6) | 36/512 (%7,0) |
| Tehlike / ölüm / kazanç penceresi | 78 / 12 / 71 | 79 / 9 / 77 | 80 / 9 / 84 | 74 / 9 / 71 |
| Kaynak dünya | 64 | 63 | 64 | 64 |
| Öğretmen ile akış log olasılığı farkı | 3.2e-06 | 4.8e-06 | 5.0e-06 | 4.8e-06 |

Seçilen örneklerin eylemleri: etkileş 544, yukarı 360, sağ 267, sol 228, aşağı 200, taş koy 87, fırın kur 59, demir kılıç 53, demir kazma 46, tahta kılıç 43, fidan dik 37, uyu 34, bekle 30, masa kur 22, taş kazma 15, taş kılıç 13, tahta kazma 10.

Ardışık adımlar bağımsız değildir. Avantaj, eylemin nedensel olarak doğru veya yanlış olduğunu söylemez.

## 2 · Hedef değişti mi?

| Hedef | Kendi z'si + iken seçilen eylem (puan) | Kendi z'si − iken (puan) | Özgün avantaj + iken | Özgün avantaj − iken | En olası eylemi değişen | Düzeltilmemiş öğretmene KL |
|---|---|---|---|---|---|---|
| C | +2,36 | -2,51 | +2,36 | -2,51 | %2,5 | 0,00647 |
| D | +3,30 | -2,56 | -0,23 | +0,09 | %3,7 | 0,00847 |
| E | +2,33 | -2,41 | +2,33 | -2,41 | %2,4 | 0,00640 |

| Hedefler arası | KL | En olası eylemi farklı |
|---|---|---|
| C−B | 0,00647 | %2,5 |
| C−D | 0,01577 | %4,8 |
| C−E | 0,04941 | %9,3 |
| E−B | 0,05557 | %10,2 |

D eşlemesi: değeri değişen örnek %99,7, işareti değişen %50,0, özgün z ile korelasyon -0,034. z dağılımı ve normu korundu. D bir eşleşme kontrolüdür, doğal bir öğrenme rakibi değildir.

## 3 · Ağırlıklara geçti mi?

Eğitimde kullanılan aynı 2048 gözlemde, yeni bellek boş ve kapalı. Bu uyum yeni dünya başarısı değildir. A satırı yardımcı eğitim öncesidir.

| Politika | B hedefine KL | C hedefine KL | D hedefine KL | E hedefine KL | Seçilen eylem, avantaj + | Seçilen eylem, avantaj − | B'ye göre fark, avantaj + (puan) | B'ye göre fark, avantaj − (puan) | Kendi z yönünde, B'ye göre |
|---|---|---|---|---|---|---|---|---|---|
| A | 0,06310 | 0,06589 | 0,07064 | 0,01857 | %66,3 | %62,2 | -0,78 | -0,61 | yok |
| B | 0,02898 | 0,03277 | 0,03709 | 0,03525 | %67,1 | %62,8 | +0,00 | +0,00 | yok |
| C | 0,02932 | 0,03274 | 0,03742 | 0,03454 | %67,1 | %62,7 | +0,01 | -0,11 | %55,6 |
| D | 0,02915 | 0,03292 | 0,03692 | 0,03476 | %67,1 | %62,7 | -0,02 | -0,02 | %52,1 |
| E | 0,05742 | 0,06012 | 0,06518 | 0,00946 | %66,4 | %62,3 | -0,68 | -0,49 | %49,6 |

C kendi hedefine yaklaştı; B'ye göre avantaj işaretini izledi.

Eğitimde kullanılmayan 2048 ortak gözlemde, silinmiş politikalar:

| Kol | Tam öğretmene KL | Yalnız uyanık KL | Aynı en olası eylem | Değer sapması (A'dan) | Risk sapması (A'dan) | Değer sapması (öğretmenden) | Risk sapması (öğretmenden) |
|---|---|---|---|---|---|---|---|
| A | 0,05799 | 0,06500 | %89,7 | 0,0000 | 0,0000 | 0,2729 | 0,0231 |
| B | 0,03391 | 0,03641 | %89,9 | 0,0308 | 0,0062 | 0,2535 | 0,0240 |
| C | 0,03409 | 0,03661 | %90,1 | 0,0246 | 0,0057 | 0,2612 | 0,0234 |
| D | 0,03376 | 0,03625 | %90,1 | 0,0290 | 0,0057 | 0,2558 | 0,0236 |
| E | 0,06744 | 0,07472 | %89,2 | 0,0237 | 0,0038 | 0,2933 | 0,0245 |

| Kolların politikaları | C−A | C−B | C−D | C−E | E−B |
|---|---|---|---|---|---|
| KL | 0,02844 | 0,00007 | 0,00007 | 0,02585 | 0,02593 |
| Aynı en olası eylem | %89,5 | %99,7 | %99,7 | %90,5 | %90,2 |

## 4 · Oyun iyileşti mi?

| Ana panel, silinmiş (512 dünya) | A | B | C | D | E |
|---|---|---|---|---|---|
| Ödül / bölüm | 17,34 | 17,27 | 17,22 | 17,26 | 17,24 |
| Yaşam (adım) | 461,2 | 440,8 | 458,2 | 452,4 | 470,8 |
| Ölüm / 1.000 geçiş | 2,164 | 2,264 | 2,178 | 2,198 | 2,103 |
| Başarım / bölüm | 18,24 | 18,17 | 18,12 | 18,15 | 18,13 |
| Ölüm anında su 0 | 313/511 (%61,3) | 302/511 (%59,1) | 317/511 (%62,0) | 282/509 (%55,4) | 299/507 (%59,0) |
| Ölüm anında besin 0 | 70/511 (%13,7) | 70/511 (%13,7) | 66/511 (%12,9) | 60/509 (%11,8) | 83/507 (%16,4) |
| Su ≤ 3'e düşüşlerden içerek çıkış | 691/1125 (%61,4) | 599/1028 (%58,3) | 658/1087 (%60,5) | 661/1083 (%61,0) | 682/1095 (%62,3) |
| Su içme / bölüm | 7,13 | 6,51 | 6,96 | 7,04 | 7,66 |
| Beslenme / bölüm | 3,39 | 3,27 | 3,43 | 3,42 | 3,42 |
| Can kaybı / bölüm | 16,44 | 15,66 | 16,12 | 15,79 | 16,21 |
| Demir / bölüm | 2,30 | 2,01 | 2,09 | 2,10 | 2,21 |
| Araç / bölüm | 5,40 | 5,36 | 5,33 | 5,38 | 5,49 |
| Uykuda adım payı | %17,9 | %17,5 | %18,0 | %17,6 | %18,3 |

| Gecikmeli panel, silinmiş (256 dünya) | A | B | C | D | E |
|---|---|---|---|---|---|
| Ödül / bölüm | 17,28 | 17,29 | 17,37 | 17,37 | 17,46 |
| Yaşam (adım) | 460,5 | 476,2 | 469,1 | 461,4 | 459,1 |
| Ölüm / 1.000 geçiş | 2,172 | 2,092 | 2,123 | 2,159 | 2,161 |
| Başarım / bölüm | 18,18 | 18,18 | 18,27 | 18,27 | 18,36 |
| Ölüm anında su 0 | 148/256 (%57,8) | 144/255 (%56,5) | 155/255 (%60,8) | 142/255 (%55,7) | 158/254 (%62,2) |
| Ölüm anında besin 0 | 46/256 (%18,0) | 34/255 (%13,3) | 45/255 (%17,6) | 38/255 (%14,9) | 36/254 (%14,2) |
| Su ≤ 3'e düşüşlerden içerek çıkış | 320/524 (%61,1) | 344/564 (%61,0) | 335/551 (%60,8) | 349/562 (%62,1) | 333/547 (%60,9) |
| Su içme / bölüm | 7,36 | 7,62 | 7,29 | 7,46 | 6,98 |
| Beslenme / bölüm | 3,22 | 3,48 | 3,35 | 3,39 | 3,38 |
| Can kaybı / bölüm | 16,13 | 16,51 | 16,40 | 16,46 | 16,20 |
| Demir / bölüm | 2,10 | 2,10 | 2,35 | 2,07 | 2,28 |
| Araç / bölüm | 5,36 | 5,40 | 5,47 | 5,41 | 5,52 |
| Uykuda adım payı | %17,6 | %19,0 | %17,9 | %17,9 | %17,7 |

Sayaçlar ölçüm döngüsünden gelir; paydalar tabloda yazar. Ölüm anında su veya besinin 0 olması ölüm nedeni değildir.

| C − A | Gecikmeli | Ana |
|---|---|---|
| Yaşam (adım) | +8,6 [-34,1; +51,6] | -3,0 [-33,9; +27,6] |
| Başarım | +0,1 [-0,2; +0,3] | -0,1 [-0,3; +0,1] |
| Su içme | -0,1 [-1,4; +1,3] | -0,2 [-1,1; +0,8] |
| Beslenme | +0,1 [-0,2; +0,5] | +0,0 [-0,2; +0,3] |
| Can kaybı | +0,3 [-0,9; +1,4] | -0,3 [-1,1; +0,5] |
| Demir | +0,2 [+0,0; +0,5] | -0,2 [-0,4; -0,1] |
| Araç | +0,1 [-0,1; +0,3] | -0,1 [-0,2; +0,1] |
| Yaratık hasarı | +0,1 [-1,1; +1,3] | -0,4 [-1,2; +0,4] |
| Kritik susuzluğu giderme | +0,1 [-0,3; +0,4] | -0,1 [-0,3; +0,2] |
| Uykuda adım | +3,3 [-9,0; +15,6] | -0,2 [-9,1; +8,6] |

| Kol | Bellek açık − silinmiş ödül, ana panel | Açık − silinmiş yaşam |
|---|---|---|
| A | -0,10 [-0,31; +0,11] | -33,9 [-65,3; -2,5] |
| B | -0,09 [-0,31; +0,13] | +15,6 [-16,4; +47,4] |
| C | -0,06 [-0,28; +0,16] | -14,0 [-47,0; +18,4] |
| D | -0,05 [-0,26; +0,17] | +0,3 [-34,7; +34,9] |
| E | +0,05 [-0,16; +0,26] | -35,3 [-67,2; -3,9] |

| Beceri · Ana panel, silinmiş | A | B | C | D | E | C − A |
|---|---|---|---|---|---|---|
| odun toplama | %100,0 | %100,0 | %100,0 | %100,0 | %100,0 | +0,0 [+0,0; +0,0] puan |
| masa kurma | %99,8 | %99,8 | %99,8 | %99,8 | %99,8 | +0,0 [+0,0; +0,0] puan |
| inek yeme | %96,3 | %96,1 | %96,7 | %96,7 | %95,3 | +0,4 [-1,6; +2,5] puan |
| fidan toplama | %98,6 | %98,6 | %98,8 | %98,6 | %99,0 | +0,2 [+0,0; +0,6] puan |
| su içme | %85,0 | %85,4 | %85,0 | %86,1 | %85,4 | +0,0 [-3,5; +3,5] puan |
| tahta kazma | %99,8 | %99,8 | %99,8 | %99,8 | %99,8 | +0,0 [+0,0; +0,0] puan |
| tahta kılıç | %98,6 | %98,8 | %99,0 | %99,0 | %98,8 | +0,4 [-0,6; +1,6] puan |
| fidan dikme | %98,6 | %98,6 | %98,8 | %98,6 | %98,8 | +0,2 [+0,0; +0,6] puan |
| zombi yenme | %98,0 | %98,0 | %97,9 | %98,4 | %96,3 | -0,2 [-1,8; +1,6] puan |
| taş toplama | %99,6 | %99,6 | %99,6 | %99,6 | %99,6 | +0,0 [-0,6; +0,6] puan |
| taş koyma | %99,4 | %98,0 | %98,0 | %98,4 | %98,4 | -1,4 [-2,7; -0,2] puan |
| bitki yeme | %1,4 | %0,6 | %1,2 | %1,2 | %0,8 | -0,2 [-1,6; +1,0] puan |
| iskelet yenme | %79,3 | %79,9 | %79,1 | %77,5 | %76,6 | -0,2 [-4,7; +4,3] puan |
| taş kazma | %97,9 | %97,7 | %97,1 | %97,5 | %97,5 | -0,8 [-2,5; +1,0] puan |
| taş kılıç | %94,5 | %92,4 | %92,0 | %92,8 | %96,1 | -2,5 [-5,3; +0,2] puan |
| uyanma | %88,9 | %90,2 | %89,3 | %89,3 | %89,6 | +0,4 [-3,1; +3,9] puan |
| fırın kurma | %98,6 | %98,2 | %97,9 | %97,7 | %98,0 | -0,8 [-2,1; +0,6] puan |
| kömür toplama | %90,8 | %90,2 | %90,4 | %89,3 | %90,2 | -0,4 [-3,5; +2,7] puan |
| demir toplama | %86,1 | %84,2 | %83,8 | %84,8 | %85,0 | -2,3 [-6,2; +1,6] puan |
| elmas toplama | %0,8 | %0,4 | %0,4 | %1,0 | %0,4 | -0,4 [-1,2; +0,4] puan |
| demir kazma | %49,8 | %48,4 | %46,1 | %49,2 | %50,6 | -3,7 [-9,2; +1,8] puan |
| demir kılıç | %62,1 | %61,7 | %61,1 | %60,0 | %57,0 | -1,0 [-6,6; +4,7] puan |

| Beceri · Gecikmeli panel, silinmiş | A | B | C | D | E | C − A |
|---|---|---|---|---|---|---|
| odun toplama | %100,0 | %100,0 | %100,0 | %100,0 | %100,0 | +0,0 [+0,0; +0,0] puan |
| masa kurma | %100,0 | %99,6 | %100,0 | %100,0 | %99,6 | +0,0 [+0,0; +0,0] puan |
| inek yeme | %94,9 | %94,1 | %96,5 | %97,7 | %95,7 | +1,6 [-1,6; +4,7] puan |
| fidan toplama | %98,8 | %98,8 | %99,6 | %99,2 | %98,4 | +0,8 [+0,0; +2,0] puan |
| su içme | %86,7 | %90,2 | %85,2 | %91,4 | %88,7 | -1,6 [-6,6; +3,5] puan |
| tahta kazma | %100,0 | %99,6 | %100,0 | %100,0 | %99,6 | +0,0 [+0,0; +0,0] puan |
| tahta kılıç | %100,0 | %98,4 | %96,9 | %99,2 | %98,8 | -3,1 [-5,5; -1,2] puan |
| fidan dikme | %98,8 | %98,8 | %99,6 | %99,2 | %98,4 | +0,8 [+0,0; +2,0] puan |
| zombi yenme | %95,3 | %96,9 | %94,9 | %98,4 | %97,3 | -0,4 [-3,9; +3,1] puan |
| taş toplama | %100,0 | %99,6 | %100,0 | %100,0 | %99,6 | +0,0 [+0,0; +0,0] puan |
| taş koyma | %99,2 | %99,6 | %99,6 | %98,8 | %98,8 | +0,4 [-0,8; +1,6] puan |
| bitki yeme | %1,2 | %1,2 | %1,6 | %1,6 | %1,2 | +0,4 [-1,2; +2,0] puan |
| iskelet yenme | %80,5 | %79,7 | %79,3 | %78,1 | %77,7 | -1,2 [-7,8; +5,5] puan |
| taş kazma | %95,7 | %96,5 | %96,5 | %96,9 | %98,0 | +0,8 [-2,0; +3,5] puan |
| taş kılıç | %94,5 | %93,8 | %94,5 | %91,8 | %95,3 | +0,0 [-2,7; +2,7] puan |
| uyanma | %94,1 | %96,1 | %94,9 | %93,0 | %93,0 | +0,8 [-2,3; +3,9] puan |
| fırın kurma | %98,8 | %96,9 | %96,5 | %98,0 | %97,7 | -2,3 [-4,7; -0,4] puan |
| kömür toplama | %88,3 | %91,0 | %91,4 | %89,8 | %91,8 | +3,1 [-1,2; +7,8] puan |
| demir toplama | %86,3 | %80,9 | %85,5 | %84,8 | %87,9 | -0,8 [-5,9; +4,3] puan |
| elmas toplama | %0,4 | %0,8 | %0,0 | %0,8 | %0,4 | -0,4 [-1,2; +0,0] puan |
| demir kazma | %49,2 | %40,6 | %49,6 | %49,2 | %59,0 | +0,4 [-7,8; +8,6] puan |
| demir kılıç | %55,1 | %65,2 | %64,5 | %59,0 | %59,0 | +9,4 [+1,6; +17,2] puan |

Yerleşik becerilerde 5 puana ulaşan kayıp görülmedi. Bu, korunma kanıtı değildir. Aralıklar 22 beceri için çoklu ölçüm düzeltmesi taşımaz. Craftax Classic zırh sunmaz.

### Uyku ve uyanma

Uyku fırsatı: Bir adımın başında uyanık ve enerji 9'un altında olmak. Craftax Classic'te uyku eylemi yalnız bu durumda etkilidir. Resmî uyanma başarımı sağ uyanmayla aynı değildir: ortam, uyuyan öğrenciye zombi vurunca da, vuruş öldürücü olsa bile başarımı verir.

| Ana panel, silinmiş | A | B | C | D | E |
|---|---|---|---|---|---|
| Uyku fırsatı olan dünya | 512/512 (%100,0) | 512/512 (%100,0) | 512/512 (%100,0) | 512/512 (%100,0) | 512/512 (%100,0) |
| Uykuya giren dünya | 470/512 (%91,8) | 471/512 (%92,0) | 466/512 (%91,0) | 466/512 (%91,0) | 471/512 (%92,0) |
| Resmî uyanma başarımı | 455/512 (%88,9) | 462/512 (%90,2) | 457/512 (%89,3) | 457/512 (%89,3) | 459/512 (%89,6) |
| En az bir kez sağ uyanan, girenlerde | 437/470 (%93,0) | 437/471 (%92,8) | 436/466 (%93,6) | 441/466 (%94,6) | 451/471 (%95,8) |
| Dinç uyanış / uyku | 1031/1403 (%73,5) | 981/1330 (%73,8) | 1057/1418 (%74,5) | 1042/1380 (%75,5) | 1092/1430 (%76,4) |
| Saldırıyla sağ uyanış / uyku | 196/1403 (%14,0) | 168/1330 (%12,6) | 187/1418 (%13,2) | 155/1380 (%11,2) | 173/1430 (%12,1) |
| Uykuda ölüm / uyku | 176/1403 (%12,5) | 181/1330 (%13,6) | 173/1418 (%12,2) | 183/1380 (%13,3) | 164/1430 (%11,5) |
| Süre sınırında uykuda | 0 | 0 | 1 | 0 | 1 |

| Gecikmeli panel, silinmiş | A | B | C | D | E |
|---|---|---|---|---|---|
| Uyku fırsatı olan dünya | 256/256 (%100,0) | 256/256 (%100,0) | 256/256 (%100,0) | 256/256 (%100,0) | 255/256 (%99,6) |
| Uykuya giren dünya | 246/256 (%96,1) | 251/256 (%98,0) | 249/256 (%97,3) | 243/256 (%94,9) | 242/256 (%94,5) |
| Resmî uyanma başarımı | 241/256 (%94,1) | 246/256 (%96,1) | 243/256 (%94,9) | 238/256 (%93,0) | 238/256 (%93,0) |
| En az bir kez sağ uyanan, girenlerde | 239/246 (%97,2) | 244/251 (%97,2) | 243/249 (%97,6) | 236/243 (%97,1) | 231/242 (%95,5) |
| Dinç uyanış / uyku | 533/700 (%76,1) | 668/853 (%78,3) | 577/777 (%74,3) | 612/775 (%79,0) | 586/753 (%77,8) |
| Saldırıyla sağ uyanış / uyku | 88/700 (%12,6) | 98/853 (%11,5) | 100/777 (%12,9) | 92/775 (%11,9) | 88/753 (%11,7) |
| Uykuda ölüm / uyku | 79/700 (%11,3) | 87/853 (%10,2) | 100/777 (%12,9) | 71/775 (%9,2) | 79/753 (%10,5) |
| Süre sınırında uykuda | 0 | 0 | 0 | 0 | 0 |

## Bütünlük

| Sınama | Sonuç |
|---|---|
| Aynı girdide 3. dersin PPO güncellemesiyle en büyük fark | 1.2e-07 |
| Ham avantaj, bağımsız GAE hesabıyla fark | 3.2e-06 |
| Risk tahmini eylemden önceki gözlemden yeniden hesaplanınca fark | 4.8e-06 |
| Resmî iki kümede ödül (ders 3) | 17,54 (17,54) · 17,30 (17,30) |
| Maskeyle kapatma ile fiziksel silme farkı | 0.0e+00 |
| Silinmişken içerik değişince fark | 0.0e+00 |
| Boş bellekte okuma ağırlığı | 0.0e+00 |
| Dört kolun ağırlıkları geri alınınca A'dan en büyük fark | 0.0e+00 |
| Temiz CPU sürecinde en büyük fark (aktarım sonrası / gecikmeli) | 1.1e-05 / 1.1e-05 |
| Panel, eğitim ve eski ders dünyaları | 3904 başlangıç, çakışma yok |
| Teknik denetimler | hepsi tam |
| Ana kayıt, ders arşivleri, 4A ve 4B klasörleri | başta ve sonda aynı SHA-256 |

## Maliyet

| Aşama | Süre | Ayrıntı |
|---|---|---|
| Ortak öğrenme ve hedefler | 18 sn | 32 PPO, 262144 geçiş, 230 bellek yazma |
| Aktarım A | 2.27 sn | atıl kopya, ağırlık değişmedi |
| Aktarım B | 2.09 sn | 32 yardımcı güncelleme, minibatch KL 0.05458 → 0.02955 |
| Aktarım C | 2.4 sn | 32 yardımcı güncelleme, minibatch KL 0.06331 → 0.03419 |
| Aktarım D | 2.47 sn | 32 yardımcı güncelleme, minibatch KL 0.06261 → 0.03158 |
| Aktarım E | 2.2 sn | 32 yardımcı güncelleme, minibatch KL 0.01888 → 0.00745 |
| Ek olağan eğitim | 40 sn | kol başına 16 PPO, 131072 geçiş |
| Ölçümler | 568 sn | en yüksek VRAM 0.25 GB · oturum 1 |

## Sınırlar

- Aralıklar yalnız test dünyalarını örnekler. 4B'de politikaları neredeyse aynı olan E ve F (KL 0,00012), 16 PPO güncellemesinden sonra 0,51 ödül ayrıldı: tek eğitim akışındaki gecikmeli fark, eğitim rastlantısını da taşır.
- Ortak 32 güncelleme, 3. ders öğrencisinin 4A ve 4B ile aynı deterministik devamıdır; yeni bir bağımsız eğitim tekrarı değildir.
- Avantaj, öğrencinin kendi değer tahminine göre sapmadır. Değer tahmini yanlışsa düzeltme de yanlış yöne çekebilir.
- Düzeltme katsayısı ve kırpma sınırı önceden seçildi; sonuçlara göre tarama yapılmadı.
- Gecikmeli panel yalnız 16 ek PPO güncellemesi sonrasını ölçer: kısa dayanıklılıktır, uzun süreli kalıcılık değildir.
- 512 ve 256 dünya küçük ödül farklarını kesin ayırmayı garanti etmez. Belirsizlik eşdeğerlik değildir.

## Ders 4D önerisi

C düzeltilmiş hedefi izledi ama kalıcı oyun kazancı gösterilmedi. Sıradaki aday, kredi atamasının ve değer tahmininin güvenilirliğidir. Aynı olayı daha çok tekrarlamak kendiliğinden çözüm değildir. Öğretmenin yeni bellekten ne zaman yararlandığını da ayrıca incele.

Ders 4D kendiliğinden başlamaz.

Kod `006B-Ders4C-1.0` (`de70117445678ef5`) · JAX 0.11.1 · Craftax 1.7.0 · yapılandırma ölçümden önce `yapilandirma.json` dosyasına yazıldı.
