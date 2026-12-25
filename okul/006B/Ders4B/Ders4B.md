# Dibekgoz 006B · Ders 4B: Hangi deneyim kalıcı öğrenmeye değer?

**Hüküm: BELİRSİZ.** Bu deney hiçbir sonuçta ana öğrenciye otomatik geçiş sağlamaz. Geçiş önerilmez.

- E, F'yi düzeltilmiş eşikte geçemedi: seçimin faydası gösterilmedi.
- En az bir düzeltilmiş aralık sıfırı kapsıyor. Bu, fark olmadığını veya becerilerin korunduğunu göstermez; pilot küçük bir etkiyi ayıramamış olabilir.
- E'nin hem C'yi hem D'yi geçtiği gösterilmedi: önem ile hatayı birleştirmenin üstün olduğu söylenemez.
- ZARAR UYARISI (ihtiyat amaçlı): E−A yaşam ortalaması ana panelde düştü; E−A yaşam ortalaması gecikmeli panelde düştü; gecikmeli panelde yerleşik beceride en az 5 puan kayıp: demir toplama. 22 beceri ve iki panel birlikte bakıldığı için rastlantı payı vardır.
- Yeni belleğin ödüle katkısı bu panelde belirsiz. Aktarımın başarısızlığı da konsolidasyon fikrine genellenemez.
- E ile F örneklerinin %83,5 kadarı ortak. KL farkları E−F için 0,000124, B−F için 0,000424. E ve F aynı rastgele sayıları kullanır. B bağımsız çekilir ve tüm adımları kullanır. Bu sıralama seçimin gücünü ölçmez.
- E−F'nin belirsiz çıkması, seçimin önemsiz olduğunu göstermez.

Deney `5ab2cf0ca9b1` · Tesla T4 · ana öğrenci değişmedi. Bütün kollar 3. ders sonu öğrencisinin araştırma kopyalarıdır. Bu pilotta bütün geçici izler kontrol amacıyla silindi; seçici budama veya özerk seçim sınanmadı.

## Birincil sonuç: izler silindikten sonra bölüm başına ödül

Eşli dünya farkı, ortalama [%95 aralık]. Kararlar yuvarlanmamış değerlerle verildi; tablo iki basamağa yuvarlıdır.

| Birincil kıyas | Ana panel (512 dünya) | Düzeltilmiş %98,33 | Gecikmeli panel (256 dünya) |
|---|---|---|---|
| E−F | +0,00 [-0,12; +0,13] | [-0,15; +0,15] | -0,51 [-0,81; -0,20] |
| E−A | +0,07 [-0,13; +0,27] | [-0,18; +0,32] | -0,23 [-0,51; +0,07] |
| E−B | +0,13 [-0,03; +0,29] | [-0,06; +0,32] | -0,15 [-0,43; +0,13] |

| Keşifsel kıyas (hükme girmez) | Ana panel | %98,33 | Gecikmeli panel |
|---|---|---|---|
| E−C | -0,00 [-0,13; +0,13] | [-0,15; +0,16] | -0,21 [-0,49; +0,06] |
| E−D | -0,09 [-0,23; +0,04] | [-0,26; +0,07] | -0,21 [-0,48; +0,07] |
| C−F | +0,00 [-0,11; +0,11] | [-0,13; +0,14] | -0,30 [-0,60; +0,01] |
| D−F | +0,09 [-0,03; +0,22] | [-0,05; +0,24] | -0,30 [-0,60; +0,01] |

| Kol | Ödül: ana, silinmiş | Ödül: ana, bellekli | Ödül: gecikmeli | Yaşam: ana | Yaşam: gecikmeli | Ölüm/1.000 geçiş: ana |
|---|---|---|---|---|---|---|
| A · ek güncelleme yok | 17,39 | 17,44 | 17,33 | 455,1 | 453,8 | 2,193 |
| B · bütün adımlardan rastgele (4A yöntemi) | 17,33 | 17,38 | 17,26 | 435,2 | 474,1 | 2,285 |
| C · sonuç önemine göre | 17,46 | 17,36 | 17,32 | 428,2 | 455,4 | 2,326 |
| D · risk tahmini hatasına göre | 17,55 | 17,38 | 17,32 | 444,1 | 421,4 | 2,239 |
| E · önem ve hata birlikte (birincil aday) | 17,46 | 17,29 | 17,11 | 437,5 | 441,3 | 2,281 |
| F · aynı geçerli havuzdan rastgele (birincil kontrol) | 17,46 | 17,29 | 17,62 | 437,1 | 474,3 | 2,279 |

## Hangi örnekler seçildi?

Seçim kuralı insan tasarımıdır; öğrenilmiş bir önem politikası değildir. Son 4 güncellemenin her birinde kol başına 512 örnek. Geçerli havuz: 7745, 7744, 7745, 7744 / 8192 adım.

| Kol | Tehlike | Ölüm | Kazanç | Olaysız | Kaynak dünya | Benzersiz tehlike olayı | Benzersiz kazanç olayı | Olay başına örnek | Aynı olayda en çok | Ardışık örnek çifti | Uykuda |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Geçerli havuz | %14,4 | %1,8 | %15,4 | %71,8 | 64,0 | 640 | 781 | 7,55 | 8 | 30722 | %18,1 |
| B | %13,1 | %1,6 | %15,2 | %73,2 | 64,0 | 232 | 301 | 1,23 | 4 | 127 | %18,0 |
| C | %19,6 | %2,2 | %26,1 | %56,6 | 64,0 | 337 | 464 | 1,35 | 5 | 135 | %15,2 |
| D | %19,8 | %2,0 | %22,1 | %60,2 | 64,0 | 328 | 394 | 1,33 | 4 | 142 | %14,6 |
| E | %19,6 | %2,1 | %24,0 | %58,7 | 64,0 | 329 | 433 | 1,34 | 4 | 131 | %15,1 |
| F | %12,6 | %1,2 | %15,2 | %73,6 | 64,0 | 231 | 294 | 1,23 | 3 | 122 | %18,1 |
| Tanı: E'nin puanı karıştırılmış | %12,7 | %1,1 | %15,6 | %73,0 | 64,0 | 241 | 298 | 1,23 | 4 | 127 | %18,1 |

Paylar, 8 adımlık penceresinde olay bulunan örneklerin oranıdır; bir örnek hem tehlike hem kazanç taşıyabilir. Aynı olay birçok ardışık pencerede görünür: örnek sayısı bağımsız olay sayısı değildir. Tanı satırı eğitilmedi; havuza benzerliği tek başına nedensel kanıt sağlamaz. Uykuda seçilen eylem ortamca yok sayılır.

| Örnek örtüşmesi | C | D | E | F |
|---|---|---|---|---|
| B | %6,7 | %6,3 | %6,5 | %6,4 |
| C |  | %84,9 | %91,9 | %83,0 |
| D |  |  | %92,8 | %79,4 |
| E |  |  |  | %83,5 |

### Örnek bileşimi
Tanı seçimi, aynı havuzda aynı çekilişle E puanlarını örnekler arasında karıştırır. Bu tek karıştırma yalnız örnek bileşimini betimler. Tanı için ayrı öğrenci eğitilmez.
| Seçim | Ortalama önem | Ortalama tahmin hatası | Olay içeren pencere |
|---|---|---|---|
| E | 0,14944 | 0,12574 | %41,3 |
| F | 0,09410 | 0,08465 | %26,4 |
| Puanı karıştırılmış E | 0,09551 | 0,08655 | %26,9 |

## Yaşam ve beceriler

| E − A | Ana | Gecikmeli |
|---|---|---|
| Yaşam (adım) | -17,6 [-47,1; +12,1] | -12,5 [-58,0; +32,0] |
| Başarım | +0,1 [-0,1; +0,3] | -0,2 [-0,5; +0,1] |
| Su içme | -0,4 [-1,2; +0,5] | -0,7 [-2,1; +0,7] |
| Beslenme | -0,1 [-0,4; +0,2] | +0,0 [-0,4; +0,4] |
| Demir | -0,0 [-0,2; +0,1] | -0,1 [-0,3; +0,1] |
| Araç | -0,1 [-0,2; +0,0] | -0,1 [-0,3; +0,1] |
| Yaratık hasarı | +0,2 [-0,5; +1,0] | -0,7 [-1,8; +0,5] |
| Kritik susuzluğu giderme | +0,1 [-0,1; +0,3] | -0,2 [-0,5; +0,1] |
| Uykuda adım | -6,8 [-15,4; +1,8] | -6,2 [-18,7; +6,2] |

| Beceri · Ana panel, silinmiş | A | B | C | D | E | F | E − A |
|---|---|---|---|---|---|---|---|
| odun toplama | %100,0 | %100,0 | %100,0 | %100,0 | %100,0 | %100,0 | +0,0 [+0,0; +0,0] puan |
| masa kurma | %99,6 | %100,0 | %100,0 | %99,8 | %99,8 | %100,0 | +0,2 [+0,0; +0,6] puan |
| inek yeme | %96,5 | %97,3 | %95,1 | %97,3 | %95,7 | %95,3 | -0,8 [-3,1; +1,6] puan |
| fidan toplama | %99,2 | %99,2 | %99,0 | %99,0 | %99,0 | %99,2 | -0,2 [-0,6; +0,0] puan |
| su içme | %82,2 | %87,1 | %86,1 | %86,5 | %86,7 | %85,7 | +4,5 [+0,8; +8,2] puan |
| tahta kazma | %99,6 | %99,8 | %99,8 | %99,8 | %99,8 | %99,8 | +0,2 [+0,0; +0,6] puan |
| tahta kılıç | %97,7 | %98,2 | %98,0 | %98,4 | %98,0 | %97,9 | +0,4 [-1,2; +2,0] puan |
| fidan dikme | %99,2 | %99,2 | %99,0 | %99,0 | %99,0 | %99,2 | -0,2 [-0,6; +0,0] puan |
| zombi yenme | %96,7 | %96,1 | %98,0 | %97,1 | %98,8 | %97,5 | +2,1 [+0,4; +3,9] puan |
| taş toplama | %99,4 | %99,8 | %99,8 | %99,8 | %99,8 | %99,8 | +0,4 [+0,0; +1,0] puan |
| taş koyma | %98,6 | %99,4 | %99,4 | %99,8 | %99,2 | %99,8 | +0,6 [-0,6; +1,8] puan |
| bitki yeme | %1,8 | %1,6 | %1,2 | %1,2 | %1,4 | %1,0 | -0,4 [-2,0; +1,0] puan |
| iskelet yenme | %79,7 | %80,9 | %83,4 | %83,2 | %81,1 | %81,2 | +1,4 [-3,1; +5,9] puan |
| taş kazma | %96,7 | %96,3 | %97,1 | %98,0 | %97,7 | %97,3 | +1,0 [-0,8; +2,7] puan |
| taş kılıç | %95,9 | %94,9 | %96,1 | %96,1 | %95,9 | %95,9 | +0,0 [-2,1; +2,1] puan |
| uyanma | %90,0 | %89,1 | %88,3 | %91,6 | %90,4 | %89,5 | +0,4 [-3,1; +3,9] puan |
| fırın kurma | %97,7 | %96,5 | %97,9 | %96,9 | %98,0 | %97,7 | +0,4 [-1,4; +2,1] puan |
| kömür toplama | %91,6 | %91,4 | %93,4 | %94,1 | %93,0 | %92,8 | +1,4 [-1,6; +4,3] puan |
| demir toplama | %86,7 | %83,8 | %87,1 | %87,7 | %85,9 | %87,1 | -0,8 [-4,5; +2,9] puan |
| elmas toplama | %1,2 | %0,8 | %0,8 | %1,0 | %1,4 | %0,6 | +0,2 [-1,2; +1,6] puan |
| demir kazma | %62,1 | %55,7 | %58,8 | %62,5 | %59,0 | %60,7 | -3,1 [-8,8; +2,5] puan |
| demir kılıç | %56,6 | %55,5 | %57,4 | %55,7 | %56,1 | %57,4 | -0,6 [-6,4; +5,3] puan |

| Beceri · Gecikmeli panel, silinmiş | A | B | C | D | E | F | E − A |
|---|---|---|---|---|---|---|---|
| odun toplama | %100,0 | %100,0 | %100,0 | %100,0 | %100,0 | %100,0 | +0,0 [+0,0; +0,0] puan |
| masa kurma | %100,0 | %100,0 | %100,0 | %99,6 | %100,0 | %99,6 | +0,0 [+0,0; +0,0] puan |
| inek yeme | %94,5 | %96,1 | %96,1 | %95,7 | %96,9 | %97,3 | +2,3 [-0,8; +5,5] puan |
| fidan toplama | %98,8 | %98,8 | %98,4 | %97,3 | %98,4 | %99,6 | -0,4 [-1,2; +0,0] puan |
| su içme | %82,0 | %87,9 | %85,9 | %84,4 | %85,5 | %91,0 | +3,5 [-2,0; +9,0] puan |
| tahta kazma | %100,0 | %100,0 | %100,0 | %99,6 | %100,0 | %99,6 | +0,0 [+0,0; +0,0] puan |
| tahta kılıç | %97,7 | %95,3 | %98,8 | %98,8 | %97,3 | %98,8 | -0,4 [-2,3; +1,6] puan |
| fidan dikme | %98,8 | %98,8 | %98,4 | %96,9 | %98,4 | %99,2 | -0,4 [-1,2; +0,0] puan |
| zombi yenme | %96,9 | %96,5 | %98,0 | %96,9 | %94,9 | %98,0 | -2,0 [-5,5; +1,6] puan |
| taş toplama | %99,6 | %99,2 | %99,2 | %99,2 | %99,6 | %99,2 | +0,0 [-1,2; +1,2] puan |
| taş koyma | %98,8 | %98,0 | %98,8 | %98,0 | %99,2 | %98,4 | +0,4 [-0,8; +2,0] puan |
| bitki yeme | %0,8 | %0,4 | %0,8 | %1,6 | %0,8 | %2,7 | +0,0 [-1,6; +1,6] puan |
| iskelet yenme | %80,1 | %79,7 | %82,4 | %78,1 | %78,1 | %84,0 | -2,0 [-8,6; +4,7] puan |
| taş kazma | %97,3 | %96,1 | %97,7 | %96,9 | %95,7 | %97,3 | -1,6 [-4,7; +1,6] puan |
| taş kılıç | %94,1 | %94,5 | %95,3 | %95,7 | %92,6 | %96,1 | -1,6 [-5,9; +2,3] puan |
| uyanma | %91,0 | %91,4 | %90,6 | %89,1 | %87,1 | %94,9 | -3,9 [-9,4; +1,6] puan |
| fırın kurma | %96,9 | %97,7 | %98,8 | %98,0 | %97,7 | %97,3 | +0,8 [-1,6; +3,1] puan |
| kömür toplama | %92,6 | %90,2 | %87,9 | %91,0 | %88,7 | %93,8 | -3,9 [-8,6; +0,8] puan |
| demir toplama | %88,3 | %82,0 | %85,2 | %86,7 | %83,2 | %87,5 | -5,1 [-10,5; +0,4] puan |
| elmas toplama | %0,4 | %1,6 | %0,0 | %0,0 | %0,0 | %0,0 | -0,4 [-1,2; +0,0] puan |
| demir kazma | %56,6 | %50,0 | %54,7 | %49,2 | %52,0 | %52,0 | -4,7 [-12,9; +3,5] puan |
| demir kılıç | %57,8 | %60,9 | %54,3 | %68,8 | %54,7 | %65,2 | -3,1 [-10,5; +4,7] puan |

Yerleşik becerilerde (A'da ≥ %80) en az 5 puanlık kayıp: gecikmeli: demir toplama. Aralıklar 22 beceri için çoklu ölçüm düzeltmesi taşımaz. Craftax Classic zırh sunmaz.

## Uyku ve uyanma

Uyku fırsatı: Bir adımın başında uyanık ve enerji 9'un altında olmak. Craftax Classic'te uyku eylemi yalnız bu durumda etkilidir. Resmî uyanma başarımı sağ uyanmayla aynı şey değildir: ortam, uyuyan öğrenciye zombi vurunca da, vuruş öldürücü olsa bile başarımı verir. Bu nedenle ikisi ayrı sayıldı.

| Ana panel, silinmiş | A | B | C | D | E | F |
|---|---|---|---|---|---|---|
| Uyku fırsatı olan dünya | 512/512 (%100,0) | 512/512 (%100,0) | 512/512 (%100,0) | 512/512 (%100,0) | 512/512 (%100,0) | 512/512 (%100,0) |
| Uykuya giren | 476/512 (%93,0) | 468/512 (%91,4) | 464/512 (%90,6) | 474/512 (%92,6) | 472/512 (%92,2) | 470/512 (%91,8) |
| Uykuya hiç girmeyen | 36 | 44 | 48 | 38 | 40 | 42 |
| Resmî uyanma başarımı, bütün dünyalar | 461/512 (%90,0) | 456/512 (%89,1) | 452/512 (%88,3) | 469/512 (%91,6) | 463/512 (%90,4) | 458/512 (%89,5) |
| Resmî uyanma, uykuya girenlerde | 461/476 (%96,8) | 456/468 (%97,4) | 452/464 (%97,4) | 469/474 (%98,9) | 463/472 (%98,1) | 458/470 (%97,4) |
| En az bir kez sağ uyanan, girenlerde | 442/476 (%92,9) | 435/468 (%92,9) | 440/464 (%94,8) | 438/474 (%92,4) | 445/472 (%94,3) | 440/470 (%93,6) |
| Sağ uyanmadan uykuda ölen | 34 | 33 | 24 | 36 | 27 | 30 |
| Sağ uyanmadan süre sınırına gelen | 0 | 0 | 0 | 0 | 0 | 0 |
| Resmî başarımı var ama sağ uyanmamış | 22 | 25 | 16 | 31 | 20 | 21 |
| Uyku sayısı → dinç / bölünerek uyanma / ölüm / kesilme | 1356 → 1025 / 157 / 174 / 0 | 1304 → 978 / 154 / 172 / 0 | 1264 → 908 / 166 / 190 / 0 | 1332 → 989 / 175 / 168 / 0 | 1287 → 941 / 151 / 195 / 0 | 1327 → 964 / 168 / 195 / 0 |

| Gecikmeli panel, silinmiş | A | B | C | D | E | F |
|---|---|---|---|---|---|---|
| Uyku fırsatı olan dünya | 256/256 (%100,0) | 256/256 (%100,0) | 256/256 (%100,0) | 256/256 (%100,0) | 256/256 (%100,0) | 256/256 (%100,0) |
| Uykuya giren | 238/256 (%93,0) | 241/256 (%94,1) | 242/256 (%94,5) | 239/256 (%93,4) | 232/256 (%90,6) | 246/256 (%96,1) |
| Uykuya hiç girmeyen | 18 | 15 | 14 | 17 | 24 | 10 |
| Resmî uyanma başarımı, bütün dünyalar | 233/256 (%91,0) | 234/256 (%91,4) | 232/256 (%90,6) | 228/256 (%89,1) | 223/256 (%87,1) | 243/256 (%94,9) |
| Resmî uyanma, uykuya girenlerde | 233/238 (%97,9) | 234/241 (%97,1) | 232/242 (%95,9) | 228/239 (%95,4) | 223/232 (%96,1) | 243/246 (%98,8) |
| En az bir kez sağ uyanan, girenlerde | 222/238 (%93,3) | 233/241 (%96,7) | 224/242 (%92,6) | 219/239 (%91,6) | 209/232 (%90,1) | 241/246 (%98,0) |
| Sağ uyanmadan uykuda ölen | 16 | 8 | 18 | 20 | 23 | 5 |
| Sağ uyanmadan süre sınırına gelen | 0 | 0 | 0 | 0 | 0 | 0 |
| Resmî başarımı var ama sağ uyanmamış | 15 | 4 | 9 | 11 | 14 | 3 |
| Uyku sayısı → dinç / bölünerek uyanma / ölüm / kesilme | 708 → 549 / 74 / 85 / 0 | 803 → 602 / 110 / 90 / 1 | 708 → 539 / 71 / 98 / 0 | 649 → 459 / 86 / 104 / 0 | 565 → 407 / 72 / 86 / 0 | 831 → 628 / 110 / 93 / 0 |

E − A: ana panelde uykuya giren oranı -0,8 puan, resmî başarım +0,4 puan, girenlerde sağ uyanma +1,4 puan; gecikmeli panelde uykuya giren oranı -2,3 puan, resmî başarım -3,9 puan, girenlerde sağ uyanma -3,2 puan. Uykuya girme, ölüm veya fırsat değişimi tek başına unutma diye yorumlanamaz.

## Davranış aktarımı (serbest oyundan ayrı)

| Kol, bellek silinmiş | Tam öğretmene KL | Yalnız uyanık KL | Aynı en olası eylem | Değer sapması (A'dan) | Risk sapması (A'dan) | Değer sapması (öğretmenden) | Risk sapması (öğretmenden) |
|---|---|---|---|---|---|---|---|
| A | 0,04993 | 0,05722 | %90,2 | 0,0000 | 0,0000 | 0,2444 | 0,0224 |
| B | 0,02898 | 0,03208 | %90,0 | 0,0493 | 0,0059 | 0,2046 | 0,0184 |
| C | 0,03008 | 0,03332 | %89,7 | 0,0473 | 0,0065 | 0,2034 | 0,0179 |
| D | 0,02988 | 0,03307 | %89,7 | 0,0462 | 0,0076 | 0,2052 | 0,0173 |
| E | 0,03011 | 0,03336 | %89,8 | 0,0452 | 0,0072 | 0,2056 | 0,0177 |
| F | 0,02972 | 0,03297 | %89,8 | 0,0487 | 0,0064 | 0,2020 | 0,0181 |

| Kolların politikaları arasındaki KL | E−F | E−A | E−B | E−C | E−D | C−F | D−F | B−F |
|---|---|---|---|---|---|---|---|---|
| Ortak gözlem | 0,00012 | 0,02508 | 0,00058 | 0,00008 | 0,00016 | 0,00008 | 0,00012 | 0,00042 |

B−F yalnız betimleyici bir kıyastır. Aday havuzu ve ortak rastgele sayı kullanımı E−F ile aynı koşullarda değildir.

KL küçüldü diye beceri veya özgül anı aktarıldı denemez. Öğretmen öğrencinin kendi politikasıdır; yanlış kararları da taklit edilir.

## Yeni bellek açıkken

| Kol | Açık − silinmiş ödül, ana panel | Açık − silinmiş yaşam |
|---|---|---|
| A | +0,05 [-0,17; +0,28] | -14,9 [-44,9; +15,3] |
| B | +0,05 [-0,17; +0,27] | +3,3 [-26,0; +32,6] |
| C | -0,10 [-0,30; +0,11] | +7,7 [-19,2; +34,8] |
| D | -0,17 [-0,37; +0,03] | +0,9 [-28,8; +30,5] |
| E | -0,17 [-0,38; +0,04] | +6,2 [-24,2; +36,8] |
| F | -0,17 [-0,37; +0,04] | -17,2 [-45,9; +11,2] |

## Bütünlük

| Sınama | Sonuç |
|---|---|
| Aynı girdide 3. dersin PPO güncellemesiyle en büyük fark | 6.0e-08 |
| Risk tahmini eylemden önceki gözlemden yeniden hesaplanınca fark | 4.8e-06 |
| Resmî iki kümede ödül (ders 3) | 17,54 (17,54) · 17,30 (17,30) |
| Maskeyle kapatma ile fiziksel silme farkı | 0.0e+00 |
| Silinmişken içerik değişince fark | 0.0e+00 |
| Boş bellekte okuma ağırlığı | 0.0e+00 |
| Beş kolun ağırlıkları geri alınınca A'dan en büyük fark | 0.0e+00 |
| Temiz CPU sürecinde en büyük fark (aktarım sonrası / gecikmeli) | 1.1e-05 / 1.5e-05 |
| Panel, eğitim ve 4A dünyaları | 2752 başlangıç, çakışma yok |
| Teknik denetimler | hepsi tam |
| Ana kayıt ve ders arşivleri | başta ve sonda aynı SHA-256 |

## Maliyet

| Aşama | Süre | Ayrıntı |
|---|---|---|
| Ortak öğrenme ve seçim | 20 sn | 32 PPO, 262144 geçiş, 224 bellek yazma |
| Aktarım A | 2.48 sn | atıl kopya, ağırlık değişmedi |
| Aktarım B | 2.56 sn | 32 yardımcı güncelleme, KL 0.06053 → 0.02252 |
| Aktarım C | 2.43 sn | 32 yardımcı güncelleme, KL 0.04609 → 0.02822 |
| Aktarım D | 2.27 sn | 32 yardımcı güncelleme, KL 0.04382 → 0.03223 |
| Aktarım E | 2.25 sn | 32 yardımcı güncelleme, KL 0.04847 → 0.02207 |
| Aktarım F | 2.24 sn | 32 yardımcı güncelleme, KL 0.03743 → 0.01897 |
| Kısa dayanıklılık eğitimi | 50 sn | kol başına 16 PPO, 131072 geçiş |
| Ölçümler | 689 sn | en yüksek VRAM 0.25 GB · oturum 1 |

## Sınırlar

- Tek eğitim akışı ve tek örnekleme çekilişi var. Aralıklar yalnız test dünyası çeşitliliğini kapsar; eğitim ve seçim rastlantısını kapsamaz.
- Seçim kuralı sabit ve insan tasarımıdır. Önem puanı bir eylemin doğru olduğunu söylemez.
- Öğretmen, kayıp ve bütçe bütün kollarda aynıdır. Öğretmenin kendi hatasını düzeltmesi bu derste sınanmadı; Ders 4C hipotezidir.
- Gecikmeli panel yalnız 16 ek PPO güncellemesi sonrasını ölçer: kısa dayanıklılıktır, uzun süreli kalıcılık değildir.
- 512 ve 256 dünya küçük ödül farklarını kesin ayırmayı garanti etmez.

## Ders 4C önerisi

Bulgular tek bir adayı ayırmadı. Önce öğretmen hedefinin gerçekten yararlı olduğu durumları ölç; örnek seçimini büyütme.

Ders 4C kendiliğinden başlamaz.

Kod `006B-Ders4B-1.1` (`d948a30d330365b4`) · JAX 0.11.1 · Craftax 1.7.0 · yapılandırma ölçümden önce `yapilandirma.json` dosyasına yazıldı.
