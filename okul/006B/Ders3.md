# Dibekgoz 006B · Üçüncü ders

Tesla T4 üzerinde Craftax Classic, aynı öğrenci (005R-106-4-0) ve aynı mimariyle 7200 saniye eğitim. Bu derste 13208 güncelleme ve 108199936 çevre geçişi yapıldı. Ağırlık kimliği `a57f1b4f1dc5918c…` → `24da26067c7eb7b7…`.

## Sonuç

- Ödül, aynı 64 dünyada belirsiz: +0,48 [-0,08; +1,05]. Yeni 64 dünyada belirsiz: +0,23 [-0,48; +0,92].
- Yaşam süresi, aynı dünyalarda belirsiz: +39,5 [-50,9; +130,7]. Yeni dünyalarda belirsiz: +56,9 [-27,7; +149,4].
- Dördüncü ders için öne çıkan gelişim: **Ek karşılaştırma** (ön değerlendirme puanı 2/3). Aynı düzeyde: Seçici ve genişleyebilir bellek, Çalışma belleği ve planlama.

Köşeli ayraçlar, test dünyaları üzerinden eşli %95 aralıktır. Tek eğitim tekrarı olduğundan eğitim şansını kapsamaz.

## İlerleme

| Zaman | Dünyalar | Yaşam | Ödül | Başarım | Ölüm/1000 | Su | Besin | Ölümde su 0 |
|---|---|---|---|---|---|---|---|---|
| Ders başı | eski | 465,8 | 17,05 | 17,95 | 2,15 | 491 | 205 | %51,6 |
| Ders başı | yeni | 436,7 | 17,07 | 17,97 | 2,29 | 410 | 210 | %56,2 |
| 30. dakika | eski | 434,3 | 16,87 | 17,77 | 2,30 | 420 | 212 | %54,7 |
| 30. dakika | yeni | 454,9 | 16,93 | 17,83 | 2,20 | 481 | 207 | %54,7 |
| 60. dakika | eski | 474,4 | 17,08 | 17,98 | 2,11 | 469 | 230 | %57,8 |
| 60. dakika | yeni | 410,3 | 16,91 | 17,81 | 2,44 | 340 | 175 | %59,4 |
| 90. dakika | eski | 458,6 | 17,52 | 18,41 | 2,15 | 421 | 206 | %61,9 |
| 90. dakika | yeni | 447,3 | 17,32 | 18,22 | 2,24 | 474 | 194 | %57,8 |
| Ders sonu | eski | 505,3 | 17,54 | 18,44 | 1,98 | 513 | 242 | %70,3 |
| Ders sonu | yeni | 493,6 | 17,30 | 18,20 | 2,03 | 517 | 225 | %62,5 |

Yeni dünyalarda 1. ders sonu öğrencisi: ödül 13,96, yaşam 349,1.

Ders sonunda yeni dünyalar − eski dünyalar ödül farkı: -0,23 [-0,98; +0,44] (farklı dünyalar olduğundan eşli değil).

Öğrenme hızı, birbirini izleyen ölçümler arasında ödül farkı (128 dünya):

| Aralık | Ödül | Yaşam |
|---|---|---|
| Ders başı → 30. dakika | -0,16 [-0,67; +0,34] | -6,6 [-66,9; +54,1] |
| 30. dakika → 60. dakika | +0,10 [-0,40; +0,60] | -2,3 [-68,6; +62,6] |
| 60. dakika → 90. dakika | +0,42 [-0,05; +0,91] | +10,6 [-52,1; +74,2] |
| 90. dakika → ders sonu | +0,00 [-0,43; +0,42] | +46,5 [-23,1; +116,1] |

## Hayatta kalma ve kaynak yönetimi (128 dünya)

| Ölçü | Ders başı | Ders sonu |
|---|---|---|
| Ölüm anında su / besin / enerji 0 | %53,9 / %15,6 / %6,2 | %66,4 / %10,2 / %9,4 |
| Son darbe: yalnız ihtiyaç / yalnız yaratık | %37,5 / %57,0 | %41,4 / %57,8 |
| Lav ölümü | 4 | 0 |
| Can kaybının kaynağı: ihtiyaç / yaratık | %20,4 / %79,6 | %19,2 / %80,8 |
| 1.000 adımda ihtiyaç / yaratık hasarı | 7,06 / 27,63 | 6,84 / 28,80 |
| Yaratık hasarının uykuda alınan bölümü | %16,2 | %18,5 |
| Uykuda geçen adım | %16,9 | %17,7 |
| Su ≤ 3 iken: su görünür / görülmüş ama görünmüyor / hiç görülmemiş | %47,8 / %46,1 / %6,1 | %48,9 / %47,4 / %3,7 |
| Su ≤ 3'e düşüşlerden içerek çıkış | %58,1 | %61,5 |
| Taş / kömür / demir / elmas | 3042 / 324 / 230 / 0 | 2892 / 406 / 295 / 0 |
| Üretilen araç | 675 | 710 |
| Yenilen zombi / iskelet | 472 / 255 | 606 / 318 |

Son darbe, can sıfırlandığı adımdaki hasarın kaynağıdır. Önceki kayıpları tek başına açıklamaz. Su, besin veya enerjinin 0 olması ölümle eş zamanlılıktır.

## Beceriler

| Beceri | Ders başı | Ders sonu | Fark [%99 aralık] | Durum |
|---|---|---|---|---|
| odun toplama | %100,0 | %100,0 | +0,00 [+0,00; +0,00] | yerleşik |
| masa kurma | %100,0 | %100,0 | +0,00 [+0,00; +0,00] | yerleşik |
| inek yeme | %95,3 | %97,7 | +0,02 [-0,03; +0,09] | yerleşik |
| fidan toplama | %100,0 | %100,0 | +0,00 [+0,00; +0,00] | yerleşik |
| su içme | %90,6 | %87,5 | -0,03 [-0,12; +0,06] | belirgin değişim yok |
| tahta kazma | %100,0 | %100,0 | +0,00 [+0,00; +0,00] | yerleşik |
| tahta kılıç | %96,9 | %99,2 | +0,02 [-0,02; +0,07] | yerleşik |
| fidan dikme | %100,0 | %100,0 | +0,00 [+0,00; +0,00] | yerleşik |
| zombi yenme | %92,2 | %97,7 | +0,06 [-0,01; +0,13] | yerleşik |
| taş toplama | %100,0 | %97,7 | -0,02 [-0,06; +0,00] | yerleşik |
| taş koyma | %99,2 | %97,7 | -0,02 [-0,05; +0,00] | yerleşik |
| bitki yeme | %0,0 | %0,8 | +0,01 [+0,00; +0,03] | henüz yok |
| iskelet yenme | %82,8 | %83,6 | +0,01 [-0,11; +0,13] | belirgin değişim yok |
| taş kazma | %97,7 | %95,3 | -0,02 [-0,09; +0,03] | yerleşik |
| taş kılıç | %93,8 | %95,3 | +0,02 [-0,06; +0,09] | yerleşik |
| uyanma | %89,1 | %89,1 | +0,00 [-0,09; +0,09] | belirgin değişim yok |
| fırın kurma | %98,4 | %96,9 | -0,02 [-0,06; +0,02] | yerleşik |
| kömür toplama | %88,3 | %89,8 | +0,02 [-0,06; +0,10] | belirgin değişim yok |
| demir toplama | %84,4 | %85,2 | +0,01 [-0,10; +0,11] | belirgin değişim yok |
| elmas toplama | %0,0 | %0,0 | +0,00 [+0,00; +0,00] | henüz yok |
| demir kazma | %48,4 | %52,3 | +0,04 [-0,11; +0,20] | belirgin değişim yok |
| demir kılıç | %39,1 | %66,4 | +0,27 [+0,12; +0,42] | gelişti |

## Bellek ve amigdala: kapatma koşulları

Hepsi ders sonu öğrencisinin kopyasında ölçüldü. Fark, tümü açık − koşul (128 dünya).

| Koşul | Yaşam eski/yeni | Ödül eski/yeni | Ödül farkı | Yaşam farkı |
|---|---|---|---|---|
| tümü açık | 505,3 / 493,6 | 17,54 / 17,30 | — | — |
| eski alarm kapalı | 503,0 / 491,8 | 17,83 / 17,68 | -0,33 [-0,74; +0,07] | +2,0 [-71,0; +74,5] |
| eski izler kapalı | 228,5 / 208,9 | 7,27 / 6,68 | +10,45 [+9,48; +11,41] | +280,8 [+227,1; +339,7] |
| alarm + izler kapalı | 222,6 / 214,0 | 6,68 / 7,24 | +10,46 [+9,50; +11,40] | +281,2 [+226,4; +339,9] |
| yeni bellek kapalı | 461,2 / 411,8 | 17,24 / 17,07 | +0,27 [-0,24; +0,77] | +63,0 [-1,2; +131,5] |
| alarm + izler ortalamada sabit | 208,9 / 218,2 | 6,37 / 7,26 | +10,61 [+9,62; +11,59] | +285,9 [+233,8; +342,1] |
| yeni bellek ortalamada sabit | 431,5 / 403,8 | 16,94 / 17,52 | +0,19 [-0,27; +0,63] | +81,8 [+21,3; +145,5] |

“Ortalamada sabit” koşulunda okuma, içeriği silinip kendi ortalamasıyla değiştirilir. Kapatmak çok, sabitlemek az zarar veriyorsa ağ okumanın bilgisine değil, sabit bir girdiye alışmıştır.

| Yeni bellek | Değer |
|---|---|
| Bu derste yazma / silme / tazeleme | 86651 / 86651 / 53 |
| Silinen kaydın ortalama ömrü (güncelleme) | 7,09 |
| Ortanca ömür en çok | 5 |
| Okunan kayıtların ortalama yaşı (güncelleme) | 2051,11 |
| Ders başından hâlâ duran kayıt | 6 |
| “Hiçbir şey hatırlama” ağırlığı | 0,0000 |
| Bir okumada etkin yuva sayısı | 19,20 |
| Belleği kapatınca en olası eylemin değişmesi | %10,0 |

Okunan kayıtların yaşı, ders başından kalan kayıtlar için alt sınırdır.

| Tehlikeyi ayırt etme (AUC, 0,5 = ayırt etmiyor) | Ders başı | Ders sonu |
|---|---|---|
| Öğrenilmiş risk tahmini | 0,846 | 0,872 |
| Öğrenilmiş kazanç tahmini | 0,845 | 0,861 |
| Eski alarm | 0,511 | 0,508 |
| Eski iz 1 | 0,502 | 0,530 |
| Eski iz 2 | 0,518 | 0,543 |

## Ağın kullanımı

| Katman | Ders başı: %99 varyans boyutu / doymuş | Ders sonu |
|---|---|---|
| Gövde | 89/128 · %4,7 | 87/128 · %6,0 |
| Orta | 89/128 · %55,7 | 92/128 · %62,3 |

Eğitilebilir parametre 97618. Bu derste yapı değişmedi, kendiliğinden büyüme olmadı.

## Dördüncü ders kararı

| İhtiyaç | Gelişim | Kanıt | Dayanak |
|---|---|---|---|
| Yararlı kayıtların kaybolması | Seçici ve genişleyebilir bellek | 2/3 | Yeni belleğin ödüle katkısı +0.27 [-0.24, +0.77]; 'hiçbir şey hatırlama' ağırlığı 0.000; ortalama kayıt ömrü 7.09 güncelleme. Bu ölçümler tek başına seçicilik veya kapasite sorununu kanıtlamaz |
| Önceden görülen suya dönüşü araştırma | Çalışma belleği ve planlama | 2/3 | Su ≤ 3 iken adımların %47'ında su bu yaşamda görülmüş ama artık görüş dışında; ölümlerin %66'ında su 0 |
| Mevcut ağın yetersizliği | Kontrollü sinir ağı genişlemesi | 1/3 | Son yarıda ödül farkı +0.42 [-0.06, +0.91]; orta katmanda varyansın %99'u 92/128 boyutta |
| Tehlikeyi yanlış değerlendirme | Öğrenebilir amigdala | 1/3 | Can kaybının %81'ı yaratıklardan; risk tahmini AUC 0.8719; eski alarm AUC 0.5077 |
| Eski deneyimleri unutma | Silikon Hipokampüs | 0/3 | Gerileyen beceriler: yok |
| Yeni durumlara uyum sağlayamama | Yeni temsil ve öğrenme mekanizmaları | 0/3 | Ödül artışı eski dünyalarda +0.48, yenilerde +0.23; ders sonunda yeni − eski -0.23 [-0.98, +0.44] |
| İletişim ihtiyacı | İlk Dost ve Türkçe semboller | 0/3 | Ana derste ölçülmedi; bu ortamda iletişim yok |

**Öneri: Ek karşılaştırma.** Tek aday seçilmedi. Eşit puanlı hipotezleri aynı öğrencinin kopyalarında, eşit geçiş bütçesi ve yeni ortak başlangıçlarla ayrı ayrı sınayın. Sonuç ayrışana kadar mimariyi değiştirmeyin.

- **Seçici ve genişleyebilir bellek** — Dört kopya: (a) değişmeden, (b) yalnız seçici okuma ve 'hatırlama' seçeneği düzeltilmiş 64 yuva, (c) yalnız 256 yuva, (d) ikisi birlikte. Birincil ölçü: belleği kapatınca oluşan ödül kaybı ve kayıt ömrü.
- **Çalışma belleği ve planlama** — Aynı 3. ders sonu öğrencisinden üç kopya: (a) değişmeden, (b) bölüm içi tekrarlayan bellek eklenmiş, çıkışı sıfırdan başlayan, (c) aynı sayıda parametre eklenmiş ama belleksiz. Üçü eşit geçiş sayısı ve aynı tohumlarla eğitilir. Kaynak konumunu değerlendirme sırasında izleyin. Aynı suya dönüşü yeni su bulmaktan ayırın ve başlangıç mesafesi ile yol engellerini eşleştirin. Birincil ölçü: su ≤ 3 iken görülmüş suya dönüş ve susuz ölüm oranı.
Suyun görüşten çıkması unutmayı, ölüm sırasında suyun sıfır olması da ölüm nedenini kanıtlamaz.
Eşikler ders başlamadan sabitlendi ve sezgiseldir. Karar gözlemseldir; ihtiyacı ancak dördüncü dersteki kontrollü karşılaştırma doğrular.

## Süre

| Eğitim | Ölçüm | Kayıt | Hazırlık ve derleme | Oturum |
|---|---|---|---|---|
| 7200 sn | 190 sn | 23 sn | 73 sn | 1 |

Kod `006B-Ders3-1.2` (`e115f83b8233c29b`) · JAX 0.11.1 · Craftax 1.7.0