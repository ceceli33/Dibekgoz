# Dibekgoz 006B · Ders 4E: İhtiyaca duyarlı öğrenme ve bölüm içi çalışma belleği

**Hüküm: OLUMSUZ İŞARET.** Bu deney hiçbir sonuçta ana öğrenciye otomatik geçiş sağlamaz. Geçiş önerilmez.

- E−C yaşam farkı belirsiz: geçmişin katkısı gösterilmedi (1/3 tekrar pozitif). Bu, etki olmadığını göstermez.
- E şu gecikmeli kıyaslarda daha kısa yaşadı: E−A (toplam fayda), E−D (ihtiyaç bilgisinin katkısı), E−F (doğru ihtiyaç eşlemesinin katkısı).
- E−A oyun ödülünün %95 alt sınırı -0,191; kayıtlı marj −0,20. Ödül bu marj içinde korundu.
- ZARAR UYARISI: düşük can payı arttı (gecikmeli panel); adım başına ölüm arttı (gecikmeli panel). Çok sayıda ölçü bakıldığı için rastlantı payı vardır; uyarı hükümden bağımsızdır.
- Aktarım sonunda politikaları neredeyse aynı olan çiftler: E−D (KL 0,000025), E−C (KL 0,000000), E−F (KL 0,000069). 4B'de KL'si 0,000124 olan iki kopya 16 güncelleme sonra 0,51 ödül ayrılmıştı. Bu kıyaslardaki gecikmeli fark ek eğitimin rastlantısını yansıtabilir.

Deney `7d67623affdf` · Tesla T4 · ana öğrenci değişmedi. Bütün kollar 3. ders sonu öğrencisinin araştırma kopyalarıdır. Oyun ödülü ve PPO aynıdır. İhtiyaç ölçüsünü, ek yolu ve sabit geçmiş izini araştırmacı tasarladı; öğrencinin öğrenilmiş dünya modeli, doğuştan içgüdüsü veya kendi büyüttüğü bir mimarisi yoktur.

## İlk bakış: dört mekanizma sorusu

| Soru | Yanıt | Ölçü |
|---|---|---|
| 1 · İhtiyaç sinyali bağımsız dalda yararlı mı? | Evet: bir tekrarın ihtiyaçlı tercihi, öbür tekrarda yalnız G tercihinden daha iyi ihtiyaç sonucu verdi. | Öbür tekrarda N farkı +0,00093 [+0,00052; +0,00132]; aynı seçimde ham ödül farkı +0,0026 [-0,0005; +0,0058] |
| 2 · Ağırlıklara geçti mi? | E−D olasılık farkı ihtiyaç yönünü beklenen biçimde izlemedi; C−B izlemedi. | E−D: ihtiyaç z + iken +0,05, − iken -0,02 puan · C−B: +0,05 / -0,02 |
| 3 · Geçmiş eylemi ve oyunu değiştiriyor mu? | Aynı E ağırlıklarında geçmişi kapatmak gecikmeli panelde belirsiz bir yaşam etkisi yapıyor; geçmişin karar anında gerekli olduğu söylenemez. | Geçmiş sıfırlanınca KL 0,000000, aynı en olası eylem %100,0. Açık − kapalı yaşam: gecikmeli +1,4 [-4,5; +7,8], ana -3,2 [-12,7; +5,1] |
| 4 · Yuvalar silinip öğrenme sürünce ne kalıyor? | Yuvalar silinip öğrenme sürdükten sonra: E−A ters yönde, E−D ters yönde, E−C belirsiz, E−F ters yönde. | E−A yaşam -32,8 [-57,8; -8,1], ödül -0,01 [-0,19; +0,18] |

Kollar: **A** ortak ağ, ek aktarım yok · **B** anlık yol + oyun getirisi · **C** anlık yol + oyun ve ihtiyaç · **D** zamansal yol + oyun getirisi · **E** zamansal yol + oyun ve ihtiyaç (birincil aday) · **F** zamansal yol + karıştırılmış ihtiyaç · **G** zamansal yol + düzeltmesiz öğretmen.

### Birincil kıyaslar: gecikmeli bölüm yaşamı (adım)

Birincil ölçüt 4D'de ödüldü, 4E'de yaşam süresidir; bu değişiklik ölçümden önce kaydedildi. Eşli dünya farkı, 3 tekrarın eşit ağırlıklı ortalaması, tekrar başına 256 dünya. Aralıklar gerçekleşen 3 ek eğitime koşulludur; 768 dünya 768 bağımsız eğitim değildir. Kararlar yuvarlanmamış değerlerle verildi.

| Birincil kıyas | Ortalama [%95] | Düzeltilmiş %98,75 | Tekrar 1 / 2 / 3 | Ana panel (512 dünya) | Ödül, gecikmeli |
|---|---|---|---|---|---|
| E−A · toplam fayda | -32,8 [-57,8; -8,1] | [-64,8; -1,4] | -15,4 / -21,5 / -61,4 | +3,6 [-26,9; +34,6] | -0,01 [-0,19; +0,18] |
| E−D · ihtiyaç bilgisi, zamansal ağda | -38,8 [-63,5; -14,9] | [-70,0; -8,6] | -54,6 / -41,2 / -20,6 | -0,9 [-19,7; +18,0] | -0,11 [-0,29; +0,07] |
| E−C · geçmişle eğitilme | -7,1 [-30,3; +16,1] | [-36,7; +22,2] | -18,6 / +13,0 / -15,8 | -2,0 [-5,8; +1,4] | -0,03 [-0,20; +0,14] |
| E−F · doğru ihtiyaç eşlemesi | -31,9 [-56,2; -7,9] | [-63,3; -1,2] | -19,1 / -46,8 / -29,8 | -1,9 [-23,0; +19,7] | -0,00 [-0,18; +0,18] |

Kollar: **A** ortak ağ, ek aktarım yok · **B** anlık yol + oyun getirisi · **C** anlık yol + oyun ve ihtiyaç · **D** zamansal yol + oyun getirisi · **E** zamansal yol + oyun ve ihtiyaç (birincil aday) · **F** zamansal yol + karıştırılmış ihtiyaç · **G** zamansal yol + düzeltmesiz öğretmen.

| Keşifsel (hükme girmez) | Ortalama [%95] | Düzeltilmiş %98,75 | Tekrar 1 / 2 / 3 | Ana panel (512 dünya) | Ödül, gecikmeli |
|---|---|---|---|---|---|
| C−B · ihtiyaç bilgisi, anlık ağda | -37,1 [-62,6; -11,9] | [-69,5; -5,2] | -24,0 / -72,5 / -14,9 | +5,8 [-11,5; +23,6] | -0,09 [-0,27; +0,08] |
| D−B · geçmiş, yalnız oyun hedefinde | -5,4 [-31,9; +20,6] | [-38,6; +27,7] | +12,0 / -18,3 / -10,1 | +4,7 [-2,8; +14,7] | -0,01 [-0,19; +0,16] |
| E−G · düzeltmesiz öz taklide ek katkı | -25,8 [-49,0; -2,9] | [-55,2; +3,8] | -50,2 / +2,6 / -29,9 | -9,2 [-37,4; +19,6] | -0,19 [-0,36; -0,02] |
| (E−D)−(C−B) · iki mekanizmanın etkileşimi | -1,7 [-37,7; +34,6] | [-47,3; +44,1] | -30,6 / +31,3 / -5,7 | -6,7 [-17,2; +1,5] | -0,02 [-0,26; +0,23] |
| E açık − E geçmiş kapalı | +1,4 [-4,5; +7,8] | [-6,1; +9,8] | -8,2 / +4,2 / +8,3 | -3,2 [-12,7; +5,1] | -0,00 [-0,03; +0,03] |
| E açık − E ek yol kapalı | -13,4 [-29,7; +2,4] | [-34,4; +6,5] | -15,1 / +1,7 / -26,9 | -5,2 [-24,7; +14,1] | -0,03 [-0,11; +0,05] |

Kollar: **A** ortak ağ, ek aktarım yok · **B** anlık yol + oyun getirisi · **C** anlık yol + oyun ve ihtiyaç · **D** zamansal yol + oyun getirisi · **E** zamansal yol + oyun ve ihtiyaç (birincil aday) · **F** zamansal yol + karıştırılmış ihtiyaç · **G** zamansal yol + düzeltmesiz öğretmen.

E−C, eğitimde geçmişe erişimin etkisidir. E açık − geçmiş kapalı ise aynı eğitilmiş ağın geçmişi kullanmasının etkisidir. İkisi aynı şey değildir.

| Kol | Yaşam: gecikmeli | Tekrar 1 / 2 / 3 | Yaşam: ana | Ödül: gecikmeli | Ödül: ana | Ödül: ana, yuvalar açık |
|---|---|---|---|---|---|---|
| A · ortak ağ, ek aktarım yok | 462,6 | 443,5 / 460,0 / 484,4 | 440,1 | 17,24 | 17,22 | 17,44 |
| B · anlık yol + oyun getirisi | 474,1 | 470,7 / 498,0 / 453,7 | 439,9 | 17,35 | 17,39 | ölçülmedi |
| C · anlık yol + oyun ve ihtiyaç | 437,0 | 446,7 / 425,4 / 438,8 | 445,7 | 17,26 | 17,43 | ölçülmedi |
| D · zamansal yol + oyun getirisi | 468,7 | 482,7 / 479,7 / 443,6 | 444,5 | 17,34 | 17,39 | ölçülmedi |
| E · zamansal yol + oyun ve ihtiyaç (birincil aday) | 429,9 | 428,1 / 438,5 / 423,0 | 443,7 | 17,23 | 17,42 | 17,41 |
| F · zamansal yol + karıştırılmış ihtiyaç | 461,7 | 447,2 / 485,3 / 452,8 | 445,5 | 17,23 | 17,43 | ölçülmedi |
| G · zamansal yol + düzeltmesiz öğretmen | 455,7 | 478,3 / 435,9 / 452,9 | 452,9 | 17,42 | 17,46 | ölçülmedi |

### Mimari karar

İhtiyaç farkı bağımsız dalda yararlı, ama öğrenci hedefi beklenen yönde izlemedi. Öğretmen ile öğrenci arasındaki aktarım kaybını araştır. Aynı olayı tekrar etmek otomatik çözüm değildir. Ders 4F kendiliğinden başlamaz.

## 1 · İhtiyaç sinyali

| Kaynak güncelleme | 28 | 29 | 30 | 31 |
|---|---|---|---|---|
| Uygun ve uyanık aday adım | 6057 | 6444 | 6163 | 6060 |
| Seçilen an | 512 | 512 | 512 | 512 |
| Oyun getirisi ölçeği (RMS) | 0,26560 | 0,27933 | 0,20687 | 0,27633 |
| İhtiyaç ölçeği (RMS) | 0,015424 | 0,021150 | 0,018132 | 0,019880 |
| zG: + / − / 0 | 514 / 531 / 491 | 487 / 502 / 547 | 477 / 497 / 562 | 491 / 514 / 531 |
| zN: + / − / 0 | 537 / 558 / 441 | 541 / 608 / 387 | 576 / 616 / 344 | 530 / 571 / 435 |
| Sınıra dayanan: zG / zN / birleşik | 83 / 50 / 72 | 94 / 34 / 79 | 113 / 59 / 89 | 109 / 45 / 90 |
| Simülasyon adımı / üst sınır | 48014 / 49152 | 48677 / 49152 | 48739 / 49152 | 48243 / 49152 |
| Ölümle biten dal | 136 | 54 | 63 | 111 |
| Kısa ufuklu an | 0 | 0 | 0 | 0 |
| Geçmişi henüz olmayan an | 4 | 1 | 3 | 2 |
| Bölüm içi adım, medyan | 206 | 194 | 246 | 237 |
| İkinci geçişte ayrılan eylem | 0 | 0 | 0 | 0 |

**Bağımsız çapraz seçim.** Tercih ve ölçek yalnız bir tekrardan kuruldu, sonuç yalnız öbür tekrarda okundu. 2048 an, 64 paralel akış. Aralıklar akışları grup olarak yeniden örnekler. İki tercih anların %75,6 / %76,4 kadarında aynıydı.

| Öbür tekrardaki sonuç | G + ihtiyaç − yalnız G | G + ihtiyaç − üç aday ortalaması | Yalnız G − üç aday ortalaması | Seçimde G eşitken: N ile seçilen − üç aday ortalaması |
|---|---|---|---|---|
| Ham ödül G | +0,00263 [-0,00053; +0,00580] | +0,05416 [+0,04076; +0,06773] | +0,05153 [+0,03866; +0,06451] | +0,00080 [-0,00586; +0,00732] |
| Ham ihtiyaç N | +0,00093 [+0,00052; +0,00132] | +0,00261 [+0,00179; +0,00355] | +0,00168 [+0,00096; +0,00249] | +0,00195 [+0,00117; +0,00266] |
| Sağ kalma | -0,00090 [-0,00201; +0,00004] | +0,00212 [+0,00025; +0,00414] | +0,00301 [+0,00137; +0,00474] | -0,00062 [-0,00186; +0,00058] |
| Son can | +0,00704 [-0,00379; +0,01759] | +0,03756 [+0,02311; +0,05108] | +0,03052 [+0,01592; +0,04412] | +0,00632 [-0,01178; +0,02438] |
| Son besin | +0,02201 [+0,00617; +0,03842] | +0,03182 [+0,00887; +0,05372] | +0,00981 [-0,00700; +0,02790] | +0,03955 [+0,00743; +0,07222] |
| Son su | +0,03333 [+0,02349; +0,04289] | +0,04228 [+0,02996; +0,05515] | +0,00895 [+0,00027; +0,01762] | +0,05897 [+0,04488; +0,07272] |
| Son enerji | +0,00553 [+0,00144; +0,01018] | +0,01086 [+0,00466; +0,01837] | +0,00533 [+0,00090; +0,01022] | +0,01280 [+0,00583; +0,02058] |

Yalnız seçim tekrarında G eşit olan an: 891 ve 896 (iki yön), birinde veya ikisinde 1081, ikisinde de 706. N bu anların 384 ve 378 tanesinde adayları ayırdı.

| Ölçü | Oyun getirisi G | İhtiyaç N |
|---|---|---|
| Aday çiftinde iki tekrarın da ayırdığı | 2237/6144 (%36,4) | 2158/6144 (%35,1) |
| Bunlarda aynı yön (rastgele %50) | %66,0 | %68,8 |
| Eşit çift, 1. / 2. tekrar | %53,7 / %53,6 | %51,0 / %51,0 |
| Adaylar arası mutlak ham fark, ortalama | 0,12799 | 0,006107 |
| Medyan / %90 / %99 | 0,02867 / 0,37834 / 1,03177 | 0,00111 / 0,01396 / 0,08825 |

N farkının bileşen RMS'i: besin 0,005866, can 0,004285, enerji 0,001366, ölüm 0,017219, su 0,004856. N'nin tam aralığı −1 ile +1'dir; ölçülen değerler -0,9660 … 0,2159. Ham farkı 0,001'in altında olup sıfır olmayan hücre: %22,7, bunlarda ortalama |zN| 0,022. RMS'e bölmek küçük farkları büyütür; z değeri tek başına önem göstermez.

Ödül bütün dallarda eşit: %34,5. Ödül eşit ama can, hasar veya ihtiyaç farklı: bütün anların %17,1 kadarı (4D ile aynı tanım; orada %15,5), ödülü eşit anların %49,7 kadarı. Yalnız G için 4D tanımlı çapraz kazanç +0,0257 [+0,0100; +0,0418] (4D'de +0,0489); üç aday eşit %34,6 (4D'de %32,3).

## 2 · Hedefler ve ağırlıklara aktarım

| Hedef | z normu | Sınıra dayanan z | Öğretmene KL, ortalama | Medyan / %90 / %99 | En olası eylemi değişen | Gerçek eylemde ortalama kayma (puan) | İhtiyaç z'si + / − (puan) |
|---|---|---|---|---|---|---|---|
| Oyun + ihtiyaç (C, E) | 1,397 | %5,4 | 0,01976 | 0,0005 / 0,0537 / 0,3117 | %5,2 | 3,17 | +1,54 / -1,24 |
| Oyun (B, D) | 1,301 | %6,5 | 0,01589 | 0,0000 / 0,0444 / 0,2888 | %3,6 | 2,48 | +0,57 / -0,44 |
| Oyun + karıştırılmış ihtiyaç (F) | 1,341 | %4,5 | 0,01707 | 0,0004 / 0,0481 / 0,2784 | %5,0 | 2,89 | +0,09 / +0,01 |

Kollar: **A** ortak ağ, ek aktarım yok · **B** anlık yol + oyun getirisi · **C** anlık yol + oyun ve ihtiyaç · **D** zamansal yol + oyun getirisi · **E** zamansal yol + oyun ve ihtiyaç (birincil aday) · **F** zamansal yol + karıştırılmış ihtiyaç · **G** zamansal yol + düzeltmesiz öğretmen.

Hedefler arası KL: ihtiyaçlı−oyun 0,00248, ihtiyaçlı−karıştırılmış 0,00733. zG ile zN arasındaki korelasyon +0,13; ikisi de sıfır değilken aynı işaret %67,3. Ortam ödülü can değişimini zaten içerdiğinden iki kanal bağımsız değildir. Yalnız ihtiyacın ayırdığı an %19,1. Karıştırmada ihtiyaç üçlüsü değişmeden kalan an 534, hedefi aynı kalan an 534 / 2048. Birleşimde kırpılan hücre %3,5.

Eğitimde kullanılan aynı 2048 gözlemde, yuvalar boş ve kapalı. Bu uyum yeni dünya başarısı değildir. A satırı aktarım öncesidir.

| Politika | Oyun hedefine KL | İhtiyaçlı hedefe KL | Karıştırılmış hedefe KL | Düzeltmesiz öğretmene KL |
|---|---|---|---|---|
| A | 0,08333 | 0,08769 | 0,08380 | 0,06676 |
| B | 0,04333 | 0,04713 | 0,04487 | 0,02988 |
| C | 0,04352 | 0,04714 | 0,04512 | 0,03016 |
| D | 0,04334 | 0,04714 | 0,04488 | 0,02988 |
| E | 0,04352 | 0,04715 | 0,04513 | 0,03016 |
| F | 0,04323 | 0,04711 | 0,04464 | 0,02970 |
| G | 0,04361 | 0,04753 | 0,04510 | 0,02868 |

Kollar: **A** ortak ağ, ek aktarım yok · **B** anlık yol + oyun getirisi · **C** anlık yol + oyun ve ihtiyaç · **D** zamansal yol + oyun getirisi · **E** zamansal yol + oyun ve ihtiyaç (birincil aday) · **F** zamansal yol + karıştırılmış ihtiyaç · **G** zamansal yol + düzeltmesiz öğretmen.

| Olasılık farkı (puan) | İhtiyaç z + | İhtiyaç z − | Oyun z + | Oyun z − | İhtiyaç yönüne uyum | KL |
|---|---|---|---|---|---|---|
| C−B | +0,05 | -0,02 | +0,02 | -0,01 | %54,2 | 0,000034 |
| D−B | -0,00 | +0,00 | +0,00 | +0,00 | %46,4 | 0,000000 |
| D−G | +0,02 | -0,01 | +0,12 | -0,10 | %50,4 | 0,000385 |
| E−A | +0,47 | +0,36 | +0,69 | +0,12 | %49,0 | 0,040210 |
| E−C | -0,00 | +0,00 | -0,00 | +0,00 | %46,0 | 0,000000 |
| E−D | +0,05 | -0,02 | +0,02 | -0,01 | %54,2 | 0,000034 |
| E−F | +0,07 | -0,03 | +0,03 | -0,01 | %54,2 | 0,000095 |
| E−G | +0,07 | -0,03 | +0,14 | -0,11 | %51,8 | 0,000508 |
| F−G | +0,00 | -0,00 | +0,10 | -0,10 | %50,1 | 0,000347 |

Kollar: **A** ortak ağ, ek aktarım yok · **B** anlık yol + oyun getirisi · **C** anlık yol + oyun ve ihtiyaç · **D** zamansal yol + oyun getirisi · **E** zamansal yol + oyun ve ihtiyaç (birincil aday) · **F** zamansal yol + karıştırılmış ihtiyaç · **G** zamansal yol + düzeltmesiz öğretmen.

Hedefteki ihtiyaç kaymasının öğrenciye geçen payı (z + / z −): E−D %4,9 / %2,3 · C−B %4,9 / %2,3.

Eğitimde kullanılmayan 2048 ortak gözlemde, silinmiş politikalar:

| Kolların politikaları | E−A | E−D | E−C | E−F | C−B | D−B | E−G |
|---|---|---|---|---|---|---|---|
| KL | 0,032370 | 0,000025 | 0,000000 | 0,000069 | 0,000025 | 0,000000 | 0,000397 |
| Aynı en olası eylem | %87,9 | %99,8 | %100,0 | %99,7 | %99,8 | %100,0 | %99,3 |

Kollar: **A** ortak ağ, ek aktarım yok · **B** anlık yol + oyun getirisi · **C** anlık yol + oyun ve ihtiyaç · **D** zamansal yol + oyun getirisi · **E** zamansal yol + oyun ve ihtiyaç (birincil aday) · **F** zamansal yol + karıştırılmış ihtiyaç · **G** zamansal yol + düzeltmesiz öğretmen.

| Kol | Tam öğretmene KL | Yalnız uyanık KL | Aynı en olası eylem | Değer sapması (A'dan) | Risk sapması (A'dan) |
|---|---|---|---|---|---|
| A | 0,04870 | 0,05477 | %89,5 | 0,0000 | 0,0000 |
| B | 0,03079 | 0,03193 | %90,9 | 0,0311 | 0,0060 |
| C | 0,03106 | 0,03226 | %90,8 | 0,0312 | 0,0062 |
| D | 0,03080 | 0,03193 | %90,9 | 0,0311 | 0,0060 |
| E | 0,03107 | 0,03227 | %90,8 | 0,0312 | 0,0062 |
| F | 0,03061 | 0,03174 | %90,8 | 0,0308 | 0,0060 |
| G | 0,02954 | 0,03054 | %91,1 | 0,0356 | 0,0058 |

Kollar: **A** ortak ağ, ek aktarım yok · **B** anlık yol + oyun getirisi · **C** anlık yol + oyun ve ihtiyaç · **D** zamansal yol + oyun getirisi · **E** zamansal yol + oyun ve ihtiyaç (birincil aday) · **F** zamansal yol + karıştırılmış ihtiyaç · **G** zamansal yol + düzeltmesiz öğretmen.

## 3 · Geçmiş izi ve ek yol

**Ölçek.** Yol girişi x + 0,5·m'dir. 2038 / 2048 eğitim anında geçmiş var. RMS: gövde h 0,543, orta temsil x 0,879, iz m 0,495, eklenen 0,5·m 0,247. ‖0,5·m‖ / ‖x‖: medyan 0,293 (%10–%90: 0,181–0,330). Yön benzerliği (kosinüs) medyan -0,06. Anlar arasında değişen kısım (std): x 0,497, eklenen 0,143. Başlangıç U'sundan geçen RMS: x 0,912, eklenen 0,206. Katsayı bu ölçüme göre ayarlanmadı.

| Kol | Yolun ortalama logit katkısı | Bunun geçmişten gelen değişimi | Eski logit yayılımı | Yol girişi RMS: x / geçmiş | Etkin boyut (16) | V normu | Yol kapanınca KL | Geçmiş kapanınca KL |
|---|---|---|---|---|---|---|---|---|
| B | 0,0089 | 0,00000 | 4,14 | 0,972 / 0,000 | 6,20 | 0,0255 | 0,000029 | 0,000000 |
| C | 0,0089 | 0,00000 | 4,14 | 0,973 / 0,000 | 6,19 | 0,0255 | 0,000030 | 0,000000 |
| D | 0,0094 | 0,00067 | 4,14 | 0,971 / 0,207 | 5,79 | 0,0258 | 0,000033 | 0,000000 |
| E | 0,0094 | 0,00067 | 4,14 | 0,972 / 0,207 | 5,77 | 0,0258 | 0,000033 | 0,000000 |
| F | 0,0094 | 0,00067 | 4,14 | 0,970 / 0,207 | 5,79 | 0,0256 | 0,000032 | 0,000000 |
| G | 0,0096 | 0,00067 | 4,15 | 0,969 / 0,207 | 5,84 | 0,0260 | 0,000032 | 0,000000 |
| E, tekrar 1 sonunda | 0,0133 | 0,00129 | 5,67 | 0,837 / 0,130 | 6,63 | 0,0747 | 0,000100 | 0,000000 |
| E, tekrar 2 sonunda | 0,0117 | 0,00103 | 5,62 | 0,826 / 0,130 | 6,11 | 0,0699 | 0,000109 | 0,000000 |
| E, tekrar 3 sonunda | 0,0129 | 0,00108 | 5,67 | 0,822 / 0,133 | 6,06 | 0,0650 | 0,000076 | 0,000000 |

Kollar: **A** ortak ağ, ek aktarım yok · **B** anlık yol + oyun getirisi · **C** anlık yol + oyun ve ihtiyaç · **D** zamansal yol + oyun getirisi · **E** zamansal yol + oyun ve ihtiyaç (birincil aday) · **F** zamansal yol + karıştırılmış ihtiyaç · **G** zamansal yol + düzeltmesiz öğretmen.

Aynı ağırlık ve gözlemde geçmişi değiştirmek. 2048 gözlem, 1780 uyanık, geçmişi olan ve hesaba giren 1771. Karıştırılmış geçmiş aynı zamandaki başka bir dünyadan alındı.

| Kol | Sıfırlanınca KL | Aynı en olası eylem | Risk farkı | Başka dünyadan KL | Aynı en olası eylem | Risk farkı |
|---|---|---|---|---|---|---|
| D | 0,000000 | %100,0 | 0.0e+00 | 0,000000 | %100,0 | 0.0e+00 |
| E | 0,000000 | %100,0 | 0.0e+00 | 0,000000 | %100,0 | 0.0e+00 |
| F | 0,000000 | %99,9 | 0.0e+00 | 0,000000 | %99,9 | 0.0e+00 |
| G | 0,000000 | %100,0 | 0.0e+00 | 0,000000 | %100,0 | 0.0e+00 |

Kollar: **A** ortak ağ, ek aktarım yok · **B** anlık yol + oyun getirisi · **C** anlık yol + oyun ve ihtiyaç · **D** zamansal yol + oyun getirisi · **E** zamansal yol + oyun ve ihtiyaç (birincil aday) · **F** zamansal yol + karıştırılmış ihtiyaç · **G** zamansal yol + düzeltmesiz öğretmen.

Karar dağılımının değişmesi yarar kanıtı değildir. Risk ve değer çıkışları ek yolu görmediğinden geçmişten etkilenmez; sıfır fark tasarımın sonucudur.

Parametre: A 97618, B–G 99954. Çalışma belleği dünya başına 512 bayt geçmiş izi; hipokampüs yuvaları 346176 bayt ve ayrıdır. İz parametre sayısına girmez.

## 4 · Yaşam, ihtiyaçlar ve su

| Ana panel, silinmiş (512 dünya) | A | B | C | D | E | F | G |
|---|---|---|---|---|---|---|---|
| Yaşam (adım) | 440,1 | 439,9 | 445,7 | 444,5 | 443,7 | 445,5 | 452,9 |
| Ham ortam ödülü / bölüm | 17,22 | 17,39 | 17,43 | 17,39 | 17,42 | 17,43 | 17,46 |
| Ölüm / 1.000 geçiş | 2,264 | 2,273 | 2,239 | 2,245 | 2,250 | 2,244 | 2,195 |
| Süre sınırına ulaşan | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Ölçüm sınırında hâlâ yaşayan | 2 | 0 | 1 | 1 | 1 | 0 | 3 |
| Başarım / bölüm | 18,11 | 18,29 | 18,33 | 18,29 | 18,32 | 18,33 | 18,35 |
| Ölüm anında su 0 | 303/510 (%59,4) | 330/512 (%64,5) | 330/511 (%64,6) | 328/511 (%64,2) | 332/511 (%65,0) | 319/512 (%62,3) | 313/509 (%61,5) |
| Ölüm anında besin 0 | 63/510 (%12,4) | 71/512 (%13,9) | 80/511 (%15,7) | 69/511 (%13,5) | 78/511 (%15,3) | 74/512 (%14,5) | 68/509 (%13,4) |
| Ölüm anında enerji 0 | 14/510 (%2,7) | 21/512 (%4,1) | 21/511 (%4,1) | 21/511 (%4,1) | 21/511 (%4,1) | 21/512 (%4,1) | 22/509 (%4,3) |
| Su içme / bölüm | 6,74 | 6,36 | 6,42 | 6,51 | 6,35 | 6,49 | 6,82 |
| Beslenme / bölüm | 3,21 | 3,22 | 3,28 | 3,26 | 3,26 | 3,23 | 3,35 |
| Can kaybı / bölüm | 15,92 | 16,02 | 15,90 | 16,08 | 15,91 | 16,11 | 16,20 |
| Demir / bölüm | 2,09 | 2,23 | 2,19 | 2,25 | 2,20 | 2,28 | 2,16 |
| Araç / bölüm | 5,31 | 5,46 | 5,50 | 5,46 | 5,48 | 5,50 | 5,43 |
| Uykuda adım payı | %17,7 | %17,5 | %17,7 | %17,6 | %17,6 | %17,7 | %17,8 |
| 4D'nin eski ölçüsü: su ≤ 3'ten süresiz çıkış | 605/1026 (%59,0) | 591/1038 (%56,9) | 601/1044 (%57,6) | 615/1063 (%57,9) | 592/1037 (%57,1) | 611/1057 (%57,8) | 619/1063 (%58,2) |

Kollar: **A** ortak ağ, ek aktarım yok · **B** anlık yol + oyun getirisi · **C** anlık yol + oyun ve ihtiyaç · **D** zamansal yol + oyun getirisi · **E** zamansal yol + oyun ve ihtiyaç (birincil aday) · **F** zamansal yol + karıştırılmış ihtiyaç · **G** zamansal yol + düzeltmesiz öğretmen.

| Ana panel: 32 adımlık kriz ölçüsü | A | B | C | D | E | F | G | E, geçmiş kapalı |
|---|---|---|---|---|---|---|---|---|
| Su krizi: içerek çıkış / değerlendirilen | 236/1026 (%23,0) | 265/1042 (%25,4) | 276/1046 (%26,4) | 271/1067 (%25,4) | 272/1039 (%26,2) | 276/1059 (%26,1) | 271/1064 (%25,5) | 276/1053 (%26,2) |
| Önce ölüm / süre doldu / sansür | 24 / 766 / 0 | 32 / 745 / 0 | 30 / 740 / 0 | 33 / 763 / 0 | 32 / 735 / 0 | 30 / 753 / 0 | 26 / 767 / 1 | 32 / 745 / 0 |
| Kriz yaşamayan / birden çok yaşayan dünya | 36 / 224 | 17 / 222 | 18 / 228 | 17 / 225 | 19 / 225 | 16 / 227 | 20 / 221 | 19 / 224 |
| Başlangıçta su görünür: çıkış | 168/418 (%40,2) | 209/459 (%45,5) | 211/458 (%46,1) | 215/481 (%44,7) | 207/452 (%45,8) | 215/469 (%45,8) | 202/455 (%44,4) | 214/463 (%46,2) |
| Başlangıçta su 1–8 adım önce görüldü: çıkış | 17/85 (%20,0) | 9/77 (%11,7) | 15/83 (%18,1) | 9/79 (%11,4) | 15/83 (%18,1) | 16/91 (%17,6) | 16/89 (%18,0) | 13/86 (%15,1) |
| Başlangıçta su 9–32 adım önce: çıkış | 21/180 (%11,7) | 20/178 (%11,2) | 23/179 (%12,8) | 20/178 (%11,2) | 23/179 (%12,8) | 21/178 (%11,8) | 24/186 (%12,9) | 22/179 (%12,3) |
| Başlangıçta su 33+ adım önce: çıkış | 22/277 (%7,9) | 23/260 (%8,8) | 23/255 (%9,0) | 23/261 (%8,8) | 23/255 (%9,0) | 20/254 (%7,9) | 24/266 (%9,0) | 23/255 (%9,0) |
| Başlangıçta su bu bölümde hiç görülmedi: çıkış | 8/66 (%12,1) | 4/68 (%5,9) | 4/71 (%5,6) | 4/68 (%5,9) | 4/70 (%5,7) | 4/67 (%6,0) | 5/68 (%7,4) | 4/70 (%5,7) |
| Besin krizi: çıkış | 97/356 (%27,2) | 95/361 (%26,3) | 88/364 (%24,2) | 95/363 (%26,2) | 87/361 (%24,1) | 104/373 (%27,9) | 85/369 (%23,0) | 94/371 (%25,3) |
| Enerji krizi: çıkış | 78/458 (%17,0) | 68/451 (%15,1) | 77/446 (%17,3) | 66/450 (%14,7) | 77/446 (%17,3) | 65/446 (%14,6) | 67/472 (%14,2) | 76/446 (%17,0) |
| Can krizi: çıkış | 158/755 (%20,9) | 150/748 (%20,1) | 147/746 (%19,7) | 153/754 (%20,3) | 147/747 (%19,7) | 154/758 (%20,3) | 158/763 (%20,7) | 151/752 (%20,1) |

Kollar: **A** ortak ağ, ek aktarım yok · **B** anlık yol + oyun getirisi · **C** anlık yol + oyun ve ihtiyaç · **D** zamansal yol + oyun getirisi · **E** zamansal yol + oyun ve ihtiyaç (birincil aday) · **F** zamansal yol + karıştırılmış ihtiyaç · **G** zamansal yol + düzeltmesiz öğretmen.

| Ana panel: adım payları | A | B | C | D | E | F | G | E, geçmiş kapalı |
|---|---|---|---|---|---|---|---|---|
| Su görünür | %42,2 | %42,3 | %42,6 | %42,5 | %42,6 | %43,1 | %44,4 | %43,1 |
| Su 1–8 adım önce görüldü | %6,8 | %6,7 | %6,6 | %6,7 | %6,6 | %6,7 | %6,8 | %6,5 |
| Su 9–32 adım önce | %12,4 | %12,2 | %12,0 | %12,2 | %12,1 | %12,0 | %12,2 | %11,9 |
| Su 33+ adım önce | %28,6 | %28,4 | %28,4 | %28,3 | %28,3 | %28,0 | %26,7 | %28,1 |
| Su bu bölümde hiç görülmedi | %9,9 | %10,4 | %10,4 | %10,3 | %10,4 | %10,3 | %9,9 | %10,3 |
| Can ≤ 3 | %10,0 | %10,2 | %10,3 | %10,2 | %10,3 | %10,7 | %10,1 | %10,2 |
| Besin ≤ 3 | %11,4 | %11,6 | %12,2 | %11,7 | %12,3 | %12,5 | %11,9 | %12,4 |
| Su ≤ 3 | %46,4 | %48,4 | %48,3 | %48,5 | %48,3 | %49,4 | %47,6 | %48,2 |
| Enerji ≤ 3 | %14,6 | %14,3 | %14,1 | %14,1 | %14,2 | %14,0 | %15,3 | %14,1 |
| Aynı anda en az iki ihtiyaç ≤ 3 | %23,0 | %23,6 | %23,7 | %23,6 | %23,7 | %24,5 | %23,7 | %23,7 |
| Su ve besin birlikte / su ve enerji birlikte | %8,8 / %11,2 | %9,4 / %11,4 | %10,0 / %11,2 | %9,5 / %11,3 | %10,1 / %11,3 | %10,4 / %11,2 | %8,9 / %12,1 | %10,2 / %11,2 |
| Ortalama kıtlık maliyeti | 0,2000 | 0,2038 | 0,2053 | 0,2039 | 0,2055 | 0,2075 | 0,2035 | 0,2053 |
| Uyanıkken yerinde kalma / bekleme | %57,6 / %2,4 | %54,9 / %1,7 | %55,2 / %1,7 | %54,9 / %1,7 | %55,2 / %1,7 | %55,1 / %1,8 | %54,4 / %1,7 | %55,3 / %1,8 |
| En uzun uyku, ortalama / en büyük | 44,8 / 100 | 44,1 / 100 | 44,8 / 100 | 44,3 / 100 | 44,4 / 100 | 45,0 / 100 | 46,5 / 100 | 44,9 / 100 |

Kollar: **A** ortak ağ, ek aktarım yok · **B** anlık yol + oyun getirisi · **C** anlık yol + oyun ve ihtiyaç · **D** zamansal yol + oyun getirisi · **E** zamansal yol + oyun ve ihtiyaç (birincil aday) · **F** zamansal yol + karıştırılmış ihtiyaç · **G** zamansal yol + düzeltmesiz öğretmen.

| Gecikmeli panel, 3 tekrar birlikte, silinmiş (768 dünya) | A | B | C | D | E | F | G |
|---|---|---|---|---|---|---|---|
| Yaşam (adım) | 462,6 | 474,1 | 437,0 | 468,7 | 429,9 | 461,7 | 455,7 |
| Ham ortam ödülü / bölüm | 17,24 | 17,35 | 17,26 | 17,34 | 17,23 | 17,23 | 17,42 |
| Ölüm / 1.000 geçiş | 2,153 | 2,098 | 2,282 | 2,131 | 2,323 | 2,157 | 2,186 |
| Süre sınırına ulaşan | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Ölçüm sınırında hâlâ yaşayan | 3 | 4 | 2 | 1 | 1 | 3 | 3 |
| Başarım / bölüm | 18,13 | 18,25 | 18,16 | 18,24 | 18,13 | 18,13 | 18,31 |
| Ölüm anında su 0 | 460/765 (%60,1) | 448/764 (%58,6) | 475/766 (%62,0) | 456/767 (%59,5) | 455/767 (%59,3) | 456/765 (%59,6) | 470/765 (%61,4) |
| Ölüm anında besin 0 | 104/765 (%13,6) | 94/764 (%12,3) | 101/766 (%13,2) | 100/767 (%13,0) | 108/767 (%14,1) | 79/765 (%10,3) | 96/765 (%12,5) |
| Ölüm anında enerji 0 | 20/765 (%2,6) | 42/764 (%5,5) | 56/766 (%7,3) | 35/767 (%4,6) | 21/767 (%2,7) | 41/765 (%5,4) | 29/765 (%3,8) |
| Su içme / bölüm | 7,40 | 7,70 | 6,26 | 7,23 | 6,11 | 7,28 | 6,67 |
| Beslenme / bölüm | 3,44 | 3,54 | 3,22 | 3,46 | 3,06 | 3,52 | 3,38 |
| Can kaybı / bölüm | 16,48 | 16,77 | 15,73 | 16,39 | 15,39 | 16,39 | 16,20 |
| Demir / bölüm | 2,10 | 2,08 | 2,12 | 2,21 | 2,12 | 2,07 | 2,15 |
| Araç / bölüm | 5,32 | 5,38 | 5,39 | 5,40 | 5,37 | 5,42 | 5,44 |
| Uykuda adım payı | %18,1 | %17,9 | %16,8 | %18,2 | %17,4 | %17,9 | %18,1 |
| 4D'nin eski ölçüsü: su ≤ 3'ten süresiz çıkış | 1075/1714 (%62,7) | 1118/1761 (%63,5) | 795/1461 (%54,4) | 990/1651 (%60,0) | 852/1513 (%56,3) | 1120/1755 (%63,8) | 890/1559 (%57,1) |

Kollar: **A** ortak ağ, ek aktarım yok · **B** anlık yol + oyun getirisi · **C** anlık yol + oyun ve ihtiyaç · **D** zamansal yol + oyun getirisi · **E** zamansal yol + oyun ve ihtiyaç (birincil aday) · **F** zamansal yol + karıştırılmış ihtiyaç · **G** zamansal yol + düzeltmesiz öğretmen.

| Gecikmeli panel, 3 tekrar birlikte: 32 adımlık kriz ölçüsü | A | B | C | D | E | F | G | E, geçmiş kapalı |
|---|---|---|---|---|---|---|---|---|
| Su krizi: içerek çıkış / değerlendirilen | 486/1715 (%28,3) | 505/1762 (%28,7) | 322/1465 (%22,0) | 435/1652 (%26,3) | 380/1516 (%25,1) | 520/1756 (%29,6) | 397/1560 (%25,4) | 358/1481 (%24,2) |
| Önce ölüm / süre doldu / sansür | 44 / 1185 / 1 | 60 / 1197 / 1 | 40 / 1103 / 0 | 42 / 1175 / 0 | 48 / 1088 / 0 | 48 / 1188 / 0 | 48 / 1115 / 0 | 49 / 1074 / 0 |
| Kriz yaşamayan / birden çok yaşayan dünya | 37 / 366 | 41 / 375 | 28 / 318 | 33 / 357 | 40 / 333 | 48 / 360 | 37 / 338 | 40 / 333 |
| Başlangıçta su görünür: çıkış | 372/859 (%43,3) | 386/839 (%46,0) | 234/621 (%37,7) | 317/737 (%43,0) | 295/674 (%43,8) | 415/892 (%46,5) | 304/703 (%43,2) | 274/636 (%43,1) |
| Başlangıçta su 1–8 adım önce görüldü: çıkış | 30/162 (%18,5) | 28/166 (%16,9) | 22/146 (%15,1) | 25/158 (%15,8) | 17/122 (%13,9) | 23/142 (%16,2) | 24/143 (%16,8) | 14/115 (%12,2) |
| Başlangıçta su 9–32 adım önce: çıkış | 36/243 (%14,8) | 38/268 (%14,2) | 25/235 (%10,6) | 29/247 (%11,7) | 26/233 (%11,2) | 36/234 (%15,4) | 23/254 (%9,1) | 27/239 (%11,3) |
| Başlangıçta su 33+ adım önce: çıkış | 33/347 (%9,5) | 42/400 (%10,5) | 36/375 (%9,6) | 55/414 (%13,3) | 34/383 (%8,9) | 38/392 (%9,7) | 37/361 (%10,2) | 35/388 (%9,0) |
| Başlangıçta su bu bölümde hiç görülmedi: çıkış | 15/104 (%14,4) | 11/89 (%12,4) | 5/88 (%5,7) | 9/96 (%9,4) | 8/104 (%7,7) | 8/96 (%8,3) | 9/99 (%9,1) | 8/103 (%7,8) |
| Besin krizi: çıkış | 138/550 (%25,1) | 177/586 (%30,2) | 134/531 (%25,2) | 151/577 (%26,2) | 129/538 (%24,0) | 141/536 (%26,3) | 137/536 (%25,6) | 129/544 (%23,7) |
| Enerji krizi: çıkış | 115/684 (%16,8) | 132/777 (%17,0) | 95/700 (%13,6) | 112/693 (%16,2) | 96/671 (%14,3) | 92/707 (%13,0) | 91/706 (%12,9) | 101/677 (%14,9) |
| Can krizi: çıkış | 245/1161 (%21,1) | 285/1204 (%23,7) | 220/1121 (%19,6) | 265/1173 (%22,6) | 209/1119 (%18,7) | 248/1155 (%21,5) | 243/1159 (%21,0) | 221/1131 (%19,5) |

Kollar: **A** ortak ağ, ek aktarım yok · **B** anlık yol + oyun getirisi · **C** anlık yol + oyun ve ihtiyaç · **D** zamansal yol + oyun getirisi · **E** zamansal yol + oyun ve ihtiyaç (birincil aday) · **F** zamansal yol + karıştırılmış ihtiyaç · **G** zamansal yol + düzeltmesiz öğretmen.

| Gecikmeli panel, 3 tekrar birlikte: adım payları | A | B | C | D | E | F | G | E, geçmiş kapalı |
|---|---|---|---|---|---|---|---|---|
| Su görünür | %48,5 | %47,4 | %44,9 | %45,7 | %43,4 | %46,4 | %45,2 | %43,2 |
| Su 1–8 adım önce görüldü | %6,8 | %6,9 | %7,0 | %6,6 | %6,8 | %6,8 | %6,7 | %6,9 |
| Su 9–32 adım önce | %12,0 | %11,7 | %12,4 | %11,8 | %12,3 | %11,9 | %12,0 | %12,4 |
| Su 33+ adım önce | %23,8 | %25,6 | %26,6 | %27,3 | %27,5 | %25,8 | %26,8 | %27,6 |
| Su bu bölümde hiç görülmedi | %8,9 | %8,4 | %9,0 | %8,6 | %10,0 | %9,1 | %9,3 | %9,9 |
| Can ≤ 3 | %9,4 | %9,7 | %10,2 | %10,0 | %10,7 | %9,7 | %10,4 | %10,9 |
| Besin ≤ 3 | %11,7 | %11,4 | %11,8 | %12,2 | %12,3 | %10,5 | %11,4 | %12,5 |
| Su ≤ 3 | %47,1 | %46,1 | %49,4 | %48,8 | %47,5 | %47,0 | %49,9 | %47,6 |
| Enerji ≤ 3 | %13,4 | %15,7 | %16,2 | %14,6 | %14,4 | %15,4 | %15,5 | %14,4 |
| Aynı anda en az iki ihtiyaç ≤ 3 | %22,0 | %22,8 | %24,7 | %24,1 | %24,3 | %22,9 | %24,9 | %24,7 |
| Su ve besin birlikte / su ve enerji birlikte | %8,7 / %10,0 | %8,5 / %11,6 | %9,4 / %12,8 | %9,7 / %11,4 | %9,5 / %11,4 | %8,0 / %11,7 | %9,4 / %12,4 | %9,7 / %11,4 |
| Ortalama kıtlık maliyeti | 0,1979 | 0,2004 | 0,2089 | 0,2054 | 0,2053 | 0,1993 | 0,2082 | 0,2064 |
| Uyanıkken yerinde kalma / bekleme | %55,2 / %3,5 | %53,5 / %1,9 | %54,0 / %2,1 | %54,9 / %1,5 | %55,7 / %2,2 | %53,9 / %1,6 | %53,8 / %2,1 | %55,8 / %2,1 |
| En uzun uyku, ortalama / en büyük | 44,8 / 100 | 46,1 / 100 | 43,3 / 100 | 47,6 / 100 | 44,7 / 100 | 45,9 / 100 | 48,1 / 100 | 44,6 / 100 |

Kollar: **A** ortak ağ, ek aktarım yok · **B** anlık yol + oyun getirisi · **C** anlık yol + oyun ve ihtiyaç · **D** zamansal yol + oyun getirisi · **E** zamansal yol + oyun ve ihtiyaç (birincil aday) · **F** zamansal yol + karıştırılmış ihtiyaç · **G** zamansal yol + düzeltmesiz öğretmen.

Farklı politikalar farklı krizlere girer; kriz oranı tek başına nedensel etki değildir. Ölüm anında su veya besinin 0 olması eşzamanlılıktır, ölüm nedeni değildir. Su etiketleri yalnız ölçümde kullanıldı.

| Ana panel: oran farkı × 100 [%95] | E−A | E−D | E−C |
|---|---|---|---|
| Ölüm / adım | -0,00 [-0,02; +0,01] | +0,00 [-0,01; +0,01] | +0,00 [-0,00; +0,00] |
| Can kaybı / adım | -0,03 [-0,18; +0,11] | -0,03 [-0,12; +0,06] | +0,02 [+0,00; +0,04] |
| Uyku payı | -0,11 [-0,95; +0,73] | +0,04 [-0,45; +0,53] | -0,08 [-0,21; +0,04] |
| Hareketsizlik | -2,36 [-3,38; -1,36] | +0,24 [-0,28; +0,76] | +0,02 [-0,09; +0,11] |
| Can ≤ 3 | +0,33 [-0,81; +1,46] | +0,17 [-0,46; +0,81] | +0,00 [-0,26; +0,23] |
| Besin ≤ 3 | +0,84 [-0,93; +2,62] | +0,57 [-0,60; +1,71] | +0,06 [-0,22; +0,32] |
| Su ≤ 3 | +1,92 [-0,40; +4,21] | -0,26 [-1,59; +1,13] | -0,06 [-0,39; +0,26] |
| Enerji ≤ 3 | -0,40 [-1,95; +1,11] | +0,04 [-0,72; +0,79] | +0,05 [-0,20; +0,30] |
| En az iki ihtiyaç ≤ 3 | +0,66 [-1,10; +2,40] | +0,07 [-0,93; +1,07] | +0,02 [-0,23; +0,25] |
| Kıtlık maliyeti | +0,55 [-0,12; +1,23] | +0,17 [-0,19; +0,52] | +0,02 [-0,10; +0,16] |
| Su krizinden çıkış, 32 adım | +3,18 [-1,02; +7,43] | +0,78 [-1,37; +2,97] | -0,21 [-0,77; +0,27] |
| Su görüşten çıkmışken krizden çıkış | +0,73 [-3,13; +4,49] | +1,76 [-0,11; +3,74] | +0,00 [-0,51; +0,50] |
| 4D'nin eski kriz ölçüsü | -1,88 [-6,85; +3,18] | -0,77 [-3,70; +2,17] | -0,48 [-1,15; +0,10] |

Kollar: **A** ortak ağ, ek aktarım yok · **B** anlık yol + oyun getirisi · **C** anlık yol + oyun ve ihtiyaç · **D** zamansal yol + oyun getirisi · **E** zamansal yol + oyun ve ihtiyaç (birincil aday) · **F** zamansal yol + karıştırılmış ihtiyaç · **G** zamansal yol + düzeltmesiz öğretmen.

| Gecikmeli panel, 3 tekrar birlikte: oran farkı × 100 [%95] | E−A | E−D | E−C |
|---|---|---|---|
| Ölüm / adım | +0,02 [+0,00; +0,03] | +0,02 [+0,01; +0,03] | +0,00 [-0,01; +0,02] |
| Can kaybı / adım | +0,02 [-0,10; +0,13] | +0,08 [-0,03; +0,19] | -0,02 [-0,13; +0,09] |
| Uyku payı | -0,60 [-1,27; +0,07] | -0,73 [-1,40; -0,07] | +0,62 [-0,10; +1,35] |
| Hareketsizlik | +0,44 [-0,37; +1,26] | +0,77 [-0,01; +1,52] | +1,65 [+0,90; +2,42] |
| Can ≤ 3 | +1,32 [+0,43; +2,21] | +0,66 [-0,19; +1,50] | +0,45 [-0,46; +1,35] |
| Besin ≤ 3 | +0,57 [-0,92; +2,09] | +0,17 [-1,27; +1,61] | +0,52 [-0,86; +1,92] |
| Su ≤ 3 | +0,43 [-1,39; +2,29] | -1,32 [-3,14; +0,50] | -1,81 [-3,60; -0,00] |
| Enerji ≤ 3 | +1,01 [-0,22; +2,24] | -0,27 [-1,54; +1,01] | -1,83 [-3,15; -0,54] |
| En az iki ihtiyaç ≤ 3 | +2,27 [+0,82; +3,73] | +0,11 [-1,32; +1,52] | -0,37 [-1,71; +1,00] |
| Kıtlık maliyeti | +0,73 [+0,20; +1,28] | -0,03 [-0,56; +0,51] | -0,35 [-0,86; +0,16] |
| Su krizinden çıkış, 32 adım | -3,01 [-6,41; +0,21] | -1,20 [-4,64; +2,18] | +3,07 [-0,23; +6,21] |
| Su görüşten çıkmışken krizden çıkış | -2,63 [-5,87; +0,55] | -2,94 [-6,07; +0,23] | -0,59 [-3,73; +2,53] |
| 4D'nin eski kriz ölçüsü | -6,08 [-10,21; -2,02] | -3,60 [-7,65; +0,33] | +1,87 [-2,31; +5,86] |

Kollar: **A** ortak ağ, ek aktarım yok · **B** anlık yol + oyun getirisi · **C** anlık yol + oyun ve ihtiyaç · **D** zamansal yol + oyun getirisi · **E** zamansal yol + oyun ve ihtiyaç (birincil aday) · **F** zamansal yol + karıştırılmış ihtiyaç · **G** zamansal yol + düzeltmesiz öğretmen.

E açık − geçmiş kapalı, gecikmeli, oran farkı × 100: Su ≤ 3 -0,16 [-0,67; +0,38] · Su krizinden çıkış, 32 adım +0,90 [-0,09; +1,94] · Su görüşten çıkmışken krizden çıkış +0,21 [-0,57; +1,03]. Bu aralıklar keşifseldir ve çoklu ölçüm düzeltmesi taşımaz.

| E−A · toplam fayda | Gecikmeli | Tekrar 1 / 2 / 3 | Ana |
|---|---|---|---|
| Yaşam (adım) | -32,78 [-57,85; -8,05] | -15,41 / -21,54 / -61,38 | +3,60 [-26,94; +34,56] |
| Ödül | -0,01 [-0,19; +0,18] | -0,13 / +0,10 / +0,00 | +0,20 [+0,00; +0,41] |
| Başarım | -0,01 [-0,19; +0,18] | -0,13 / +0,11 / +0,01 | +0,21 [+0,00; +0,41] |
| Su içme | -1,29 [-2,05; -0,53] | -1,13 / -0,34 / -2,41 | -0,38 [-1,31; +0,54] |
| Beslenme | -0,38 [-0,60; -0,16] | -0,19 / -0,30 / -0,64 | +0,05 [-0,23; +0,32] |
| Can kaybı | -1,09 [-1,72; -0,47] | -1,11 / -0,34 / -1,84 | -0,01 [-0,77; +0,76] |
| Demir | +0,02 [-0,11; +0,16] | +0,02 / -0,14 / +0,20 | +0,11 [-0,05; +0,27] |
| Araç | +0,04 [-0,09; +0,18] | +0,20 / -0,09 / +0,03 | +0,17 [+0,02; +0,31] |
| En uzun uyku | -0,05 [-2,82; +2,78] | +0,70 / +0,04 / -0,89 | -0,38 [-3,85; +3,08] |

Kollar: **A** ortak ağ, ek aktarım yok · **B** anlık yol + oyun getirisi · **C** anlık yol + oyun ve ihtiyaç · **D** zamansal yol + oyun getirisi · **E** zamansal yol + oyun ve ihtiyaç (birincil aday) · **F** zamansal yol + karıştırılmış ihtiyaç · **G** zamansal yol + düzeltmesiz öğretmen.

| E−D · ihtiyaç bilgisi, zamansal ağda | Gecikmeli | Tekrar 1 / 2 / 3 | Ana |
|---|---|---|---|
| Yaşam (adım) | -38,83 [-63,51; -14,87] | -54,63 / -41,23 / -20,62 | -0,88 [-19,74; +18,01] |
| Ödül | -0,11 [-0,29; +0,07] | -0,32 / -0,09 / +0,08 | +0,03 [-0,05; +0,11] |
| Başarım | -0,11 [-0,28; +0,07] | -0,32 / -0,09 / +0,09 | +0,03 [-0,05; +0,10] |
| Su içme | -1,11 [-1,85; -0,40] | -1,73 / -0,88 / -0,73 | -0,16 [-0,70; +0,39] |
| Beslenme | -0,40 [-0,62; -0,18] | -0,52 / -0,36 / -0,32 | -0,00 [-0,17; +0,16] |
| Can kaybı | -1,00 [-1,64; -0,36] | -1,66 / -0,60 / -0,73 | -0,17 [-0,61; +0,28] |
| Demir | -0,09 [-0,23; +0,04] | -0,07 / -0,18 / -0,03 | -0,05 [-0,13; +0,02] |
| Araç | -0,03 [-0,15; +0,10] | +0,08 / -0,12 / -0,04 | +0,02 [-0,06; +0,10] |
| En uzun uyku | -2,86 [-5,64; -0,05] | -3,86 / -3,56 / -1,17 | +0,18 [-1,55; +1,89] |

Kollar: **A** ortak ağ, ek aktarım yok · **B** anlık yol + oyun getirisi · **C** anlık yol + oyun ve ihtiyaç · **D** zamansal yol + oyun getirisi · **E** zamansal yol + oyun ve ihtiyaç (birincil aday) · **F** zamansal yol + karıştırılmış ihtiyaç · **G** zamansal yol + düzeltmesiz öğretmen.

| E−C · geçmişle eğitilme | Gecikmeli | Tekrar 1 / 2 / 3 | Ana |
|---|---|---|---|
| Yaşam (adım) | -7,13 [-30,31; +16,13] | -18,65 / +13,03 / -15,78 | -2,04 [-5,80; +1,44] |
| Ödül | -0,03 [-0,20; +0,14] | -0,28 / +0,18 / +0,01 | -0,01 [-0,05; +0,02] |
| Başarım | -0,03 [-0,19; +0,14] | -0,28 / +0,18 / +0,01 | -0,01 [-0,05; +0,02] |
| Su içme | -0,14 [-0,85; +0,55] | -0,73 / +0,71 / -0,41 | -0,07 [-0,17; +0,02] |
| Beslenme | -0,16 [-0,38; +0,04] | -0,28 / -0,05 / -0,16 | -0,02 [-0,05; +0,01] |
| Can kaybı | -0,34 [-0,93; +0,25] | -0,64 / -0,05 / -0,32 | +0,01 [-0,07; +0,09] |
| Demir | +0,00 [-0,13; +0,13] | -0,07 / +0,10 / -0,03 | +0,01 [-0,02; +0,04] |
| Araç | -0,02 [-0,15; +0,10] | +0,10 / -0,01 / -0,16 | -0,02 [-0,05; +0,00] |
| En uzun uyku | +1,46 [-1,56; +4,47] | +1,20 / +0,14 / +3,04 | -0,34 [-0,87; +0,15] |

Kollar: **A** ortak ağ, ek aktarım yok · **B** anlık yol + oyun getirisi · **C** anlık yol + oyun ve ihtiyaç · **D** zamansal yol + oyun getirisi · **E** zamansal yol + oyun ve ihtiyaç (birincil aday) · **F** zamansal yol + karıştırılmış ihtiyaç · **G** zamansal yol + düzeltmesiz öğretmen.

## 5 · Beceriler ve uyku

| Beceri · Ana panel | A | B | C | D | E | F | G | E − A |
|---|---|---|---|---|---|---|---|---|
| odun toplama | %100,0 | %100,0 | %100,0 | %100,0 | %100,0 | %100,0 | %100,0 | +0,0 [+0,0; +0,0] puan |
| masa kurma | %99,8 | %99,8 | %99,8 | %99,8 | %99,8 | %99,8 | %99,8 | +0,0 [+0,0; +0,0] puan |
| inek yeme | %96,7 | %96,1 | %96,3 | %96,1 | %96,3 | %95,9 | %96,3 | -0,4 [-2,5; +1,8] puan |
| fidan toplama | %98,8 | %99,2 | %99,4 | %99,2 | %99,4 | %99,4 | %99,4 | +0,6 [+0,0; +1,4] puan |
| su içme | %85,4 | %84,6 | %84,6 | %84,6 | %84,4 | %85,0 | %85,7 | -1,0 [-4,5; +2,7] puan |
| tahta kazma | %99,8 | %99,8 | %99,8 | %99,8 | %99,8 | %99,8 | %99,8 | +0,0 [+0,0; +0,0] puan |
| tahta kılıç | %98,0 | %99,2 | %99,2 | %99,2 | %99,2 | %99,2 | %98,8 | +1,2 [+0,2; +2,3] puan |
| fidan dikme | %98,8 | %99,2 | %99,2 | %99,2 | %99,2 | %99,4 | %99,4 | +0,4 [+0,0; +1,0] puan |
| zombi yenme | %96,7 | %96,9 | %96,7 | %96,9 | %96,7 | %96,9 | %97,3 | +0,0 [-2,1; +2,1] puan |
| taş toplama | %99,6 | %99,6 | %99,6 | %99,6 | %99,6 | %99,6 | %99,6 | +0,0 [+0,0; +0,0] puan |
| taş koyma | %98,6 | %98,8 | %98,8 | %98,8 | %98,8 | %98,8 | %99,4 | +0,2 [-0,8; +1,2] puan |
| bitki yeme | %1,6 | %1,6 | %2,0 | %1,4 | %1,8 | %0,6 | %1,4 | +0,2 [-1,4; +1,8] puan |
| iskelet yenme | %77,7 | %79,9 | %79,3 | %80,1 | %79,3 | %80,5 | %78,3 | +1,6 [-2,9; +6,1] puan |
| taş kazma | %95,3 | %97,5 | %97,5 | %97,5 | %97,3 | %97,5 | %96,1 | +2,0 [-0,2; +4,1] puan |
| taş kılıç | %92,8 | %94,3 | %94,5 | %94,3 | %94,3 | %94,5 | %94,1 | +1,6 [-1,2; +4,3] puan |
| uyanma | %92,4 | %91,6 | %92,6 | %91,6 | %92,8 | %91,6 | %93,9 | +0,4 [-2,3; +3,1] puan |
| fırın kurma | %97,9 | %99,0 | %99,0 | %99,0 | %99,0 | %99,0 | %98,8 | +1,2 [+0,0; +2,3] puan |
| kömür toplama | %90,2 | %92,6 | %92,4 | %92,6 | %92,2 | %92,8 | %93,0 | +2,0 [-1,2; +5,1] puan |
| demir toplama | %83,0 | %85,5 | %85,4 | %85,5 | %85,4 | %85,9 | %86,9 | +2,3 [-1,6; +6,2] puan |
| elmas toplama | %0,8 | %0,6 | %0,4 | %0,6 | %0,4 | %0,8 | %0,8 | -0,4 [-1,4; +0,6] puan |
| demir kazma | %53,7 | %52,9 | %55,7 | %53,5 | %55,9 | %55,9 | %55,5 | +2,1 [-3,3; +7,6] puan |
| demir kılıç | %53,9 | %60,0 | %61,1 | %59,8 | %60,5 | %59,8 | %60,7 | +6,6 [+1,2; +12,1] puan |

Kollar: **A** ortak ağ, ek aktarım yok · **B** anlık yol + oyun getirisi · **C** anlık yol + oyun ve ihtiyaç · **D** zamansal yol + oyun getirisi · **E** zamansal yol + oyun ve ihtiyaç (birincil aday) · **F** zamansal yol + karıştırılmış ihtiyaç · **G** zamansal yol + düzeltmesiz öğretmen.

| Beceri · Gecikmeli panel, 3 tekrar birlikte | A | B | C | D | E | F | G | E − A |
|---|---|---|---|---|---|---|---|---|
| odun toplama | %100,0 | %100,0 | %100,0 | %100,0 | %100,0 | %100,0 | %100,0 | +0,0 [+0,0; +0,0] puan |
| masa kurma | %100,0 | %99,9 | %100,0 | %99,3 | %100,0 | %99,9 | %100,0 | +0,0 [+0,0; +0,0] puan |
| inek yeme | %95,7 | %96,0 | %96,2 | %94,8 | %95,6 | %96,5 | %95,8 | -0,1 [-2,1; +1,7] puan |
| fidan toplama | %99,1 | %98,0 | %99,2 | %97,9 | %97,8 | %99,2 | %97,7 | -1,3 [-2,3; -0,3] puan |
| su içme | %85,7 | %86,8 | %82,8 | %85,7 | %85,7 | %84,6 | %86,3 | +0,0 [-3,0; +3,0] puan |
| tahta kazma | %100,0 | %99,9 | %100,0 | %99,3 | %100,0 | %99,9 | %100,0 | +0,0 [+0,0; +0,0] puan |
| tahta kılıç | %98,7 | %98,7 | %98,6 | %98,0 | %98,3 | %98,8 | %99,2 | -0,4 [-1,6; +0,8] puan |
| fidan dikme | %99,1 | %97,8 | %99,0 | %97,9 | %97,8 | %99,2 | %97,7 | -1,3 [-2,3; -0,3] puan |
| zombi yenme | %97,5 | %97,4 | %96,1 | %96,9 | %96,6 | %96,4 | %96,7 | -0,9 [-2,6; +0,8] puan |
| taş toplama | %99,0 | %99,3 | %99,5 | %99,2 | %99,5 | %99,6 | %99,7 | +0,5 [-0,1; +1,3] puan |
| taş koyma | %97,9 | %99,0 | %99,0 | %98,6 | %98,8 | %98,3 | %99,2 | +0,9 [-0,3; +2,1] puan |
| bitki yeme | %1,3 | %1,4 | %1,2 | %0,9 | %1,0 | %1,6 | %0,8 | -0,3 [-1,3; +0,8] puan |
| iskelet yenme | %79,2 | %81,8 | %80,2 | %81,4 | %78,4 | %80,2 | %79,6 | -0,8 [-4,7; +3,1] puan |
| taş kazma | %96,5 | %96,6 | %96,7 | %96,4 | %96,2 | %95,2 | %97,5 | -0,3 [-2,1; +1,6] puan |
| taş kılıç | %92,8 | %93,1 | %94,7 | %94,3 | %93,2 | %93,2 | %94,4 | +0,4 [-2,0; +2,9] puan |
| uyanma | %91,7 | %92,8 | %86,7 | %93,1 | %92,8 | %91,7 | %93,2 | +1,2 [-1,3; +3,6] puan |
| fırın kurma | %97,9 | %98,2 | %98,4 | %97,5 | %98,3 | %97,7 | %98,3 | +0,4 [-0,8; +1,7] puan |
| kömür toplama | %90,5 | %91,5 | %91,0 | %91,3 | %91,7 | %88,5 | %92,2 | +1,2 [-1,4; +3,8] puan |
| demir toplama | %84,6 | %85,8 | %85,9 | %85,9 | %83,5 | %82,6 | %86,1 | -1,2 [-4,6; +2,3] puan |
| elmas toplama | %0,3 | %0,3 | %0,5 | %0,3 | %0,3 | %0,1 | %0,3 | +0,0 [-0,5; +0,5] puan |
| demir kazma | %49,6 | %51,7 | %51,0 | %51,4 | %49,0 | %46,5 | %53,1 | -0,7 [-5,5; +4,2] puan |
| demir kılıç | %56,4 | %58,7 | %59,0 | %63,5 | %58,5 | %63,5 | %63,5 | +2,1 [-2,5; +6,8] puan |

Kollar: **A** ortak ağ, ek aktarım yok · **B** anlık yol + oyun getirisi · **C** anlık yol + oyun ve ihtiyaç · **D** zamansal yol + oyun getirisi · **E** zamansal yol + oyun ve ihtiyaç (birincil aday) · **F** zamansal yol + karıştırılmış ihtiyaç · **G** zamansal yol + düzeltmesiz öğretmen.

Yerleşik becerilerde 5 puana ulaşan kayıp görülmedi. Bu, korunma kanıtı değildir. Tekrar bazında: 1: yok; 2: yok; 3: yok. Aralıklar 22 beceri için düzeltilmemiştir. Craftax Classic zırh sunmaz.

Uyku fırsatı: Bir adımın başında uyanık ve enerji 9'un altında olmak. Craftax Classic'te uyku eylemi yalnız bu durumda etkilidir. Resmî uyanma başarımı sağ uyanmayla aynı değildir: ortam, uyuyan öğrenciye zombi vurunca da başarımı verir.

| Ana panel | A | B | C | D | E | F | G |
|---|---|---|---|---|---|---|---|
| Uykuya giren dünya | 486/512 (%94,9) | 481/512 (%93,9) | 487/512 (%95,1) | 481/512 (%93,9) | 487/512 (%95,1) | 483/512 (%94,3) | 487/512 (%95,1) |
| Resmî uyanma başarımı | 473/512 (%92,4) | 469/512 (%91,6) | 474/512 (%92,6) | 469/512 (%91,6) | 475/512 (%92,8) | 469/512 (%91,6) | 481/512 (%93,9) |
| En az bir kez sağ uyanan, girenlerde | 461/486 (%94,9) | 467/481 (%97,1) | 467/487 (%95,9) | 467/481 (%97,1) | 468/487 (%96,1) | 473/483 (%97,9) | 467/487 (%95,9) |
| Dinç uyanış / uyku | 994/1362 (%73,0) | 1004/1340 (%74,9) | 1050/1369 (%76,7) | 1023/1357 (%75,4) | 1045/1364 (%76,6) | 1046/1384 (%75,6) | 1010/1372 (%73,6) |
| Saldırıyla sağ uyanış / uyku | 189/1362 (%13,9) | 169/1340 (%12,6) | 148/1369 (%10,8) | 168/1357 (%12,4) | 144/1364 (%10,6) | 163/1384 (%11,8) | 171/1372 (%12,5) |
| Uykuda ölüm / uyku | 179/1362 (%13,1) | 167/1340 (%12,5) | 171/1369 (%12,5) | 166/1357 (%12,2) | 175/1364 (%12,8) | 175/1384 (%12,6) | 191/1372 (%13,9) |
| Süre sınırında uykuda | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

Kollar: **A** ortak ağ, ek aktarım yok · **B** anlık yol + oyun getirisi · **C** anlık yol + oyun ve ihtiyaç · **D** zamansal yol + oyun getirisi · **E** zamansal yol + oyun ve ihtiyaç (birincil aday) · **F** zamansal yol + karıştırılmış ihtiyaç · **G** zamansal yol + düzeltmesiz öğretmen.

| Gecikmeli panel, 3 tekrar birlikte | A | B | C | D | E | F | G |
|---|---|---|---|---|---|---|---|
| Uykuya giren dünya | 715/768 (%93,1) | 724/768 (%94,3) | 690/768 (%89,8) | 731/768 (%95,2) | 731/768 (%95,2) | 721/768 (%93,9) | 730/768 (%95,1) |
| Resmî uyanma başarımı | 704/768 (%91,7) | 713/768 (%92,8) | 666/768 (%86,7) | 715/768 (%93,1) | 713/768 (%92,8) | 704/768 (%91,7) | 716/768 (%93,2) |
| En az bir kez sağ uyanan, girenlerde | 691/715 (%96,6) | 689/724 (%95,2) | 638/690 (%92,5) | 698/731 (%95,5) | 698/731 (%95,5) | 676/721 (%93,8) | 696/730 (%95,3) |
| Dinç uyanış / uyku | 1647/2229 (%73,9) | 1556/2098 (%74,2) | 1371/1874 (%73,2) | 1698/2230 (%76,1) | 1453/1932 (%75,2) | 1563/2108 (%74,1) | 1536/2074 (%74,1) |
| Saldırıyla sağ uyanış / uyku | 302/2229 (%13,5) | 270/2098 (%12,9) | 239/1874 (%12,8) | 279/2230 (%12,5) | 223/1932 (%11,5) | 277/2108 (%13,1) | 271/2074 (%13,1) |
| Uykuda ölüm / uyku | 279/2229 (%12,5) | 272/2098 (%13,0) | 263/1874 (%14,0) | 253/2230 (%11,3) | 256/1932 (%13,3) | 268/2108 (%12,7) | 267/2074 (%12,9) |
| Süre sınırında uykuda | 1 | 0 | 1 | 0 | 0 | 0 | 0 |

Kollar: **A** ortak ağ, ek aktarım yok · **B** anlık yol + oyun getirisi · **C** anlık yol + oyun ve ihtiyaç · **D** zamansal yol + oyun getirisi · **E** zamansal yol + oyun ve ihtiyaç (birincil aday) · **F** zamansal yol + karıştırılmış ihtiyaç · **G** zamansal yol + düzeltmesiz öğretmen.

| Kol | Yuvalar açık − silinmiş: yaşam, ana panel | Ödül |
|---|---|---|
| A | -13,1 [-40,6; +14,4] | +0,22 [+0,01; +0,43] |
| E | +20,9 [-10,8; +52,3] | -0,01 [-0,21; +0,19] |

Kollar: **A** ortak ağ, ek aktarım yok · **B** anlık yol + oyun getirisi · **C** anlık yol + oyun ve ihtiyaç · **D** zamansal yol + oyun getirisi · **E** zamansal yol + oyun ve ihtiyaç (birincil aday) · **F** zamansal yol + karıştırılmış ihtiyaç · **G** zamansal yol + düzeltmesiz öğretmen.

## 6 · Bütünlük

| Sınama | Sonuç |
|---|---|
| Geçmiş izini izleyen güncelleme ile 3. dersin güncellemesi, en büyük fark | 1.2e-07 |
| Ham avantaj, bağımsız GAE hesabıyla fark | 3.3e-06 |
| Geçmiş izi, bağımsız hesapla fark | 3.1e-07 |
| PPO'nun ilk politika oranının 1'den sapması, en büyük (sınır 1e-2) | 1.9e-05 |
| Aynı ana dönüş: blok sonu dünya, gözlem, bağlam ve iz | tam sayılar aynı, kayan nokta farkı 0.0e+00 |
| Gerçek eylem, özgün alt anahtarla tek dünyada | tam sayılar aynı, kayan nokta farkı 0.0e+00 |
| Ek yol eklenince başlangıç farkı | 0.0e+00 |
| Resmî iki kümede ödül (ders 3) · yaşam (ders 3) | 17,54 (17,54), 505,3 (505,3) · 17,30 (17,30), 493,6 (493,6) |
| Kapalı yol / kapalı geçmiş sızıntısı (sınır 0) | 0.0e+00 / 0.0e+00 |
| Geçmiş sıfırken açık ile kapalı farkı (sınır 0) | 0.0e+00 |
| Yol kapalıyken geçmişin etkisi (sınır 0) | 0.0e+00 |
| Geniş ve dar ağ log farkı (sınır 1e-4) / olasılık farkı (sınır 1e-5) | 0.0e+00 / 0.0e+00 |
| Maskeyle kapatma ile fiziksel silme farkı | 0.0e+00 |
| Boş yuvalarda okuma ağırlığı | 0.0e+00 |
| Eski ağırlıklar geri alınınca A'dan en büyük fark | 0.0e+00 |
| Temiz CPU sürecinde, iz sıfırdan üretilerek, en büyük fark (aktarım sonrası / gecikmeli) | 1.9e-05 / 2.3e-05 |
| Panel, eğitim ve eski ders dünyaları | 7232 başlangıç, çakışma yok |
| Teknik denetimler | hepsi tam |
| Ana kayıt, ders arşivleri ve 4A–4D klasörleri | başta ve sonda aynı SHA-256 |

## 7 · Maliyet

| Aşama | Süre | Ayrıntı |
|---|---|---|
| Ortak öğrenme, dallar ve hedefler | 101 sn | 32 PPO, 262144 gerçek geçiş; ayrıca 193673 simülasyon adımı (üst sınır 196608), 8 sn |
| Aktarım B | 3.21 sn | 32 yardımcı güncelleme, minibatch KL 0.09732 → 0.05712, genis-99954 |
| Aktarım C | 2.6 sn | 32 yardımcı güncelleme, minibatch KL 0.10180 → 0.06157, genis-99954 |
| Aktarım D | 2.5 sn | 32 yardımcı güncelleme, minibatch KL 0.09732 → 0.05714, genis-99954 |
| Aktarım E | 2.47 sn | 32 yardımcı güncelleme, minibatch KL 0.10180 → 0.06159, genis-99954 |
| Aktarım F | 2.5 sn | 32 yardımcı güncelleme, minibatch KL 0.09652 → 0.06110, genis-99954 |
| Aktarım G | 2.95 sn | 32 yardımcı güncelleme, minibatch KL 0.07911 → 0.04733, genis-99954 |
| Ek olağan eğitim | 177 sn | 3 tekrar × 7 kol × 16 PPO |
| Ölçümler | 1118 sn | en yüksek VRAM 0.26 GB · oturum 1 |

Kollar: **A** ortak ağ, ek aktarım yok · **B** anlık yol + oyun getirisi · **C** anlık yol + oyun ve ihtiyaç · **D** zamansal yol + oyun getirisi · **E** zamansal yol + oyun ve ihtiyaç (birincil aday) · **F** zamansal yol + karıştırılmış ihtiyaç · **G** zamansal yol + düzeltmesiz öğretmen.

## Sınırlar

- Üç tekrar yalnız ek öğrenmenin rastlantısını çeşitlendirir. Ortak öğrenci, dal hedefleri ve aktarım paylaşılır; 768 dünya 768 bağımsız eğitim değildir.
- Ortak 32 güncelleme, 3. ders öğrencisinin önceki derslerdekiyle aynı deterministik devamıdır; yeni bir bağımsız eğitim değildir.
- İhtiyaç ölçüsü N, eşit ağırlıklı ve karesel bir insan tasarımıdır. Ölümden sonra kalan ortak ufukta maliyetin 1 sayılması da bir varsayımdır. Uzun yaşam lehine doğuştan bir içgüdü göstermez.
- Dallar 16 adımla sınırlıdır ve öğrencinin donuk temel politikasıyla sürer; daha geç sonuçları göremez. Üç aday 17 eylemin tamamını temsil etmez.
- Geçmiş izi konum, sıra veya tek tek anı saklamaz; sabit üstel ortalamadır ve gradyanla eğitilmez. Başarısızlığı bütün zamansal mimarileri çürütmez.
- İhtiyaç katsayısı, iz katsayıları, ufuk ve aday sayısı için sonuçlara göre tarama yapılmadı.
- 512 ve tekrar başına 256 dünya küçük yaşam farklarını kesin ayırmayı garanti etmez. Belirsizlik eşdeğerlik değildir.

Kod `006B-Ders4E-1.0` (`ba04ddf064a118d4`) · JAX 0.11.1 · Craftax 1.7.0 · yapılandırma ölçümden önce `yapilandirma.json` dosyasına yazıldı.
