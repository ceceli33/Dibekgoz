# Dibekgoz 006B · Ders 4F: Hangi deneyim saklanmalı, gelecek ihtiyaçlar nasıl öğrenilmeli?

**Hüküm: BELİRSİZ.** Ana öğrenciye hiçbir koşulda otomatik aktarım yok. İlerleme önerisi durduruldu: hüküm BELİRSİZ.

- E−A yaşam farkı 8,7 adım; iki aşamalı %95 [-20,4; 38,8], t(3) [-29,4; 46,7]. Akışlar: 2,4 / -19,4 / 13,4 / 38,1. 32. güncelleme ortalaması -16,3.
- Belirsiz sonuç, etki olmadığını veya iki kolun eşdeğer olduğunu göstermez.
- E−A oyun ödülü 0,04 [-0,15; 0,26]; kayıtlı marj −0,20. Ödül bu marj içinde korundu.
- Kayıtlı zarar uyarısı yok; nokta tahmininde artan ölçüler: düşük can payı, hareketsizlik, en az bir kaynağı ≤ 3 geçen süre.
- Aynı E ağırlıklarında geçmişi kapatmak yaşamda belirsiz bir etki yapıyor; karar anında gerekli olduğu söylenemez (-0,3 [-25,0; 24,3]). Aynı gözlemde geçmişi sıfırlayınca en olası eylem %0,54 satırda değişti, ortalama KL 3,45e-04.
- 4E tanısı: kanıt “yeni dünyaya genelleniyor” basamağında azaldı.

Deney `289be4a5378d` · Tesla T4 · **ana öğrenci değişmedi** (SHA-256 başta ve sonda aynı). Bütün kollar 3. ders sonu öğrencisinin araştırma kopyalarıdır. Dört akış aynı öğrenciden gelir; 1.024 dünya 1.024 bağımsız eğitim değildir. Oyun ödülü, fizik ve 17 eylem değişmedi.

## İlk bakış: dört akış


| Akış | A yaşam | E yaşam | E−A yaşam | Bu akış çıkınca ortalama | E−A, 32. güncelleme | E−A ödül |
|---|---|---|---|---|---|---|
| 1 | 470,2 | 472,6 | 2,4 | 10,7 | -41,1 | -0,03 |
| 2 | 434,9 | 415,5 | -19,4 | 18,0 | 2,3 | -0,06 |
| 3 | 436,2 | 449,7 | 13,4 | 7,1 | -38,5 | 0,27 |
| 4 | 437,2 | 475,3 | 38,1 | -1,2 | 12,2 | 0,00 |
| ortalama | 444,6 | 453,3 | **8,7** |  | -16,3 | 0,04 |

Kollar (Aşama II): **A** mevcut ağ, ek yol yok · **B** yalnız şimdiki girdi, tahmin kaybı yok · **C** yalnız şimdiki girdi + tahmin kaybı · **D** kapılı geçmiş, tahmin kaybı yok · **E** kapılı geçmiş + tahmin kaybı (birincil aday).

E−A yaşam için üç ayrı belirsizlik: iki aşamalı bootstrap %95 [-20,4; 38,8] · akışlar sabitken yalnız dünyalar %95 [-13,3; 30,7] · dört akış ortalamasından t(3) %95 [-29,4; 46,7]. Dört akışla belirsizlik tahmini kırılgandır; hiçbir sonuç kesin doğrulama değildir.

**4E'de aktarım kaybının yeri:** “yeni dünyaya genelleniyor” basamağında kanıt azaldı.

**Öneri:** Ezber başarılı, eğitim anlarında kayma var, yeni dünyada gösterilmedi. Temsili, veri çeşitliliğini ve benzer gözlemlerde çelişen hedefleri araştır. En küçük ayırıcı deney: aynı bütçeyi daha çok dünyaya yayılmış anlarla kurmak. Önceki durumdan eski su bilgisi okunuyor, ama geçmişi kapatmanın yaşam etkisi gösterilmedi. Karar yolunu, b → V bağlantısını araştır. En küçük ayırıcı deney: aynı eğitilmiş durum üzerinde yalnız okuma bağlantısını değiştirmek. 4G kendiliğinden başlamaz.

## 1 · Aşama I: 4E'de aktarım nerede kayboluyor?

Salt tanıdır. Aşama II'nin ayarını, kolunu veya başlangıcını değiştirmedi. Aşama I ağırlıkları Aşama II'ye geçmedi.


| Basamak | Sağlandı mı | Ölçü |
|---|---|---|
| hedef değişiyor | evet | KL(ihtiyaçlı, oyun) 2,02e-03 |
| gradyan oluşuyor | evet | gradyan farkı normu 8,17e-02 |
| ağırlık değişiyor | evet | ortak orta katmanda E ile D farkı 1,56e-02, aktarımdaki toplam değişim 1,60e-01 |
| davranış değişiyor | evet | anın üç adayında ihtiyaç yönlü E−D kayması 6,89e-04 [%95 5,08e-04 ; 8,85e-04] |
| yeni dünyaya genelleniyor | gösterilmedi | anın üç adayında ihtiyaç yönlü E−D kayması 1,23e-04 [%95 -1,22e-05 ; 2,84e-04] |
| 16 olağan PPO'dan sonra korunuyor | gösterilmedi | anın üç adayında ihtiyaç yönlü E−D kayması -1,75e-03 [%95 -1,53e-02 ; 1,16e-02] |

Alternatif açıklamalar: dal çekilişinin gürültüsü, 2.048 anın sınırlı çeşitliliği, dallanan öğretmenin yuvalara erişip öğrencinin erişmemesi ve ek PPO'nun rastlantısı ayrı ayrı dışlanmadı.

### Hedefin kendisi: bir çekilişte seç, ötekinde ölç


| Seçim ölçüsü@ufuk | Sonuç ufku | G | N | N, ölüm cezası hariç | Sağ kalma |
|---|---|---|---|---|---|
| G@16 | 4 | 0,05235 [0,04170; 0,06383] | 0,00106 [0,00064; 0,00153] | 0,00048 [0,00029; 0,00069] | 0,00106 [0,00004; 0,00221] |
| G@16 | 8 | 0,05930 [0,04806; 0,07111] | 0,00122 [0,00073; 0,00178] | 0,00047 [0,00026; 0,00069] | 0,00203 [0,00081; 0,00340] |
| G@16 | 16 | 0,06861 [0,05097; 0,08628] | 0,00139 [0,00076; 0,00209] | 0,00048 [0,00019; 0,00076] | 0,00195 [0,00016; 0,00381] |
| N@16 | 4 | 0,01529 [0,00946; 0,02136] | 0,00202 [0,00150; 0,00257] | 0,00141 [0,00107; 0,00176] | 0,00134 [0,00042; 0,00246] |
| N@16 | 8 | 0,00906 [0,00224; 0,01563] | 0,00243 [0,00188; 0,00302] | 0,00163 [0,00128; 0,00199] | 0,00208 [0,00085; 0,00349] |
| N@16 | 16 | 0,00151 [-0,00651; 0,00970] | 0,00289 [0,00224; 0,00360] | 0,00186 [0,00148; 0,00226] | 0,00228 [0,00028; 0,00437] |
| N ölümsüz@16 | 4 | 0,01410 [0,00833; 0,02011] | 0,00118 [0,00063; 0,00166] | 0,00137 [0,00105; 0,00172] | -0,00024 [-0,00113; 0,00041] |
| N ölümsüz@16 | 8 | 0,00715 [0,00062; 0,01333] | 0,00136 [0,00062; 0,00196] | 0,00163 [0,00129; 0,00198] | -0,00065 [-0,00207; 0,00055] |
| N ölümsüz@16 | 16 | 0,00060 [-0,00717; 0,00810] | 0,00194 [0,00120; 0,00263] | 0,00183 [0,00146; 0,00221] | 0,00142 [0,00004; 0,00289] |
| G + N@16 | 4 | 0,05116 [0,04098; 0,06191] | 0,00190 [0,00141; 0,00241] | 0,00128 [0,00095; 0,00162] | 0,00126 [0,00021; 0,00243] |
| G + N@16 | 8 | 0,05634 [0,04550; 0,06763] | 0,00219 [0,00166; 0,00273] | 0,00139 [0,00104; 0,00175] | 0,00224 [0,00093; 0,00370] |
| G + N@16 | 16 | 0,06440 [0,04658; 0,08206] | 0,00255 [0,00188; 0,00323] | 0,00149 [0,00107; 0,00192] | 0,00240 [0,00041; 0,00449] |
| G + N ölümsüz@16 | 4 | 0,04968 [0,03944; 0,06028] | 0,00188 [0,00139; 0,00240] | 0,00127 [0,00095; 0,00161] | 0,00151 [0,00055; 0,00265] |
| G + N ölümsüz@16 | 8 | 0,05450 [0,04360; 0,06576] | 0,00218 [0,00165; 0,00272] | 0,00143 [0,00108; 0,00179] | 0,00163 [0,00021; 0,00303] |
| G + N ölümsüz@16 | 16 | 0,06228 [0,04377; 0,08048] | 0,00263 [0,00198; 0,00329] | 0,00154 [0,00116; 0,00194] | 0,00264 [0,00080; 0,00463] |
| N@4 | 4 | 0,00973 [0,00600; 0,01366] | 0,00224 [0,00174; 0,00278] | 0,00166 [0,00134; 0,00203] | 0,00126 [0,00033; 0,00235] |
| N@4 | 8 | 0,00581 [0,00240; 0,00918] | 0,00239 [0,00182; 0,00301] | 0,00167 [0,00132; 0,00206] | 0,00175 [0,00068; 0,00301] |
| N@4 | 16 | 0,00511 [0,00131; 0,00897] | 0,00238 [0,00174; 0,00302] | 0,00161 [0,00125; 0,00198] | 0,00142 [0,00004; 0,00291] |

Değerler, öbür çekilişte seçilen aday eksi üç adayın ortalamasıdır. 2048 an, 64 dünya akışı; aralıklar akış grupludur. G: iskontolu oyun ödülü. N: iskontolu ihtiyaç ölçüsü. Ölümle biten 391 dal ve onların 109 anı örnekte tutuldu; ölümsüz sütun yalnız duyarlılıktır.


| G + N tercihi eksi yalnız G tercihi | 4 adım | 8 adım | 16 adım |
|---|---|---|---|
| G | -0,00118 [-0,00323; 0,00097] | -0,00297 [-0,00509; -0,00107] | -0,00420 [-0,00757; -0,00100] |
| N toplam | 0,00084 [0,00054; 0,00118] | 0,00097 [0,00067; 0,00132] | 0,00115 [0,00082; 0,00152] |
| N: can | -0,00002 [-0,00007; 0,00001] | -0,00002 [-0,00006; 0,00002] | -0,00002 [-0,00009; 0,00005] |
| N: besin | 0,00020 [0,00006; 0,00039] | 0,00027 [0,00010; 0,00050] | 0,00029 [0,00012; 0,00050] |
| N: su | 0,00062 [0,00040; 0,00086] | 0,00065 [0,00041; 0,00091] | 0,00071 [0,00046; 0,00100] |
| N: enerji | 0,00000 [0,00000; 0,00001] | 0,00002 [0,00000; 0,00004] | 0,00003 [-0,00001; 0,00008] |
| N: ölüm cezası | 0,00004 [-0,00006; 0,00015] | 0,00005 [-0,00002; 0,00016] | 0,00014 [0,00002; 0,00031] |
| sağ kalma | 0,00020 [0,00000; 0,00053] | 0,00020 [0,00000; 0,00053] | 0,00045 [-0,00024; 0,00126] |

Tercih anların %20,9 kadarında değişti. Ham ödülün içindeki can payı ile N'nin can parçası: aday içi korelasyon 0,63, RMS 4,80e-02 ve 5,34e-03 (G 3,59e-01, N 2,12e-02). Bu, can kaybının iki kanalda da sayıldığını gösterir; ağırlık buna göre ayarlanmadı.

Aday çiftlerinin yönü kısa ufukta ve 16 adımda aynı mı: G: 4 ile 16 %76,1 (1526 çift) · G: 8 ile 16 %81,6 (2525 çift) · N: 4 ile 16 %85,5 (1278 çift) · N: 8 ile 16 %90,0 (2314 çift).

### Aynı anlarda kolların izi

Kollar (Aşama I, yeniden kurulan 4E): **B** anlık yol + oyun hedefi · **C** anlık yol + ihtiyaçlı hedef · **D** sabit geçmiş izi + oyun hedefi · **E** sabit geçmiş izi + ihtiyaçlı hedef · **F** sabit geçmiş izi + karıştırılmış ihtiyaç.

**Eğitim anları** (2048 an)


| Çift | An | N +: olasılık farkı (puan) | N −: (puan) | Hedefte N + / − | Hedefe izdüşüm | Yön uyumu | KL | Ortalama logit farkı |
|---|---|---|---|---|---|---|---|---|
| E−D | yardımcı 1 | 0,001 | -0,000 | 0,901 / -0,720 | 1,82e-04 | %51,0 | 7,85e-07 | 1,03e-03 |
| E−D | yardımcı 8 | 0,015 | -0,001 | 0,901 / -0,720 | 8,15e-03 | %54,7 | 1,03e-05 | 3,53e-03 |
| E−D | yardımcı 32 | 0,049 | -0,017 | 0,901 / -0,720 | 3,90e-02 | %56,6 | 3,88e-05 | 8,07e-03 |
| E−D | PPO 1 | 0,041 | -0,011 | 0,901 / -0,720 | 2,58e-02 | %54,5 | 3,29e-04 | 2,73e-02 |
| E−D | PPO 16 | 0,813 | -0,408 | 0,901 / -0,720 | 3,41e-01 | %53,4 | 6,95e-02 | 4,52e-01 |
| C−B | yardımcı 1 | 0,001 | -0,000 | 0,901 / -0,720 | 1,98e-04 | %50,9 | 7,61e-07 | 1,01e-03 |
| C−B | yardımcı 8 | 0,015 | -0,001 | 0,901 / -0,720 | 8,14e-03 | %54,6 | 1,02e-05 | 3,52e-03 |
| C−B | yardımcı 32 | 0,049 | -0,017 | 0,901 / -0,720 | 3,90e-02 | %56,6 | 3,87e-05 | 8,06e-03 |
| C−B | PPO 1 | 0,037 | -0,009 | 0,901 / -0,720 | 2,15e-02 | %54,0 | 3,76e-04 | 2,91e-02 |
| C−B | PPO 16 | 0,022 | 0,170 | 0,901 / -0,720 | 3,37e-03 | %49,4 | 7,88e-02 | 4,84e-01 |
| E−F | yardımcı 1 | 0,002 | -0,000 | 1,322 / -1,080 | 4,62e-04 | %49,8 | 7,45e-06 | 3,33e-03 |
| E−F | yardımcı 8 | 0,027 | -0,001 | 1,322 / -1,080 | 9,38e-03 | %53,9 | 2,50e-05 | 6,00e-03 |
| E−F | yardımcı 32 | 0,081 | -0,022 | 1,322 / -1,080 | 3,83e-02 | %56,3 | 1,07e-04 | 1,32e-02 |
| E−F | PPO 1 | 0,076 | -0,002 | 1,322 / -1,080 | 2,93e-02 | %54,4 | 3,84e-04 | 2,84e-02 |
| E−F | PPO 16 | -0,017 | -0,362 | 1,322 / -1,080 | 2,56e-02 | %52,6 | 8,04e-02 | 4,64e-01 |
| E−C | yardımcı 1 | 0,000 | 0,000 | 0,000 / 0,000 | hedef aynı | %49,5 | 1,85e-09 | 7,64e-05 |
| E−C | yardımcı 8 | 0,000 | 0,000 | 0,000 / 0,000 | hedef aynı | %48,4 | 3,09e-08 | 3,28e-04 |
| E−C | yardımcı 32 | -0,000 | -0,000 | 0,000 / 0,000 | hedef aynı | %48,7 | 7,65e-08 | 6,44e-04 |
| E−C | PPO 1 | 0,003 | -0,002 | 0,000 / 0,000 | hedef aynı | %49,5 | 7,89e-06 | 4,65e-03 |
| E−C | PPO 16 | -0,159 | -0,437 | 0,000 / 0,000 | hedef aynı | %51,1 | 7,22e-02 | 4,94e-01 |


| Kol | An | Kendi hedefine KL | Oyun hedefine KL | İhtiyaçlı hedefe KL | Yön uyumu | Ham logit değişimi | Geçmiş kapanınca KL |
|---|---|---|---|---|---|---|---|
| B | yardımcı 0 | 6,66e-02 | 6,66e-02 | 6,93e-02 | ölçülmedi | 0 | yok |
| B | yardımcı 32 | 4,35e-02 | 4,35e-02 | 4,61e-02 | %49,7 | 2,03e-01 | yok |
| B | PPO 1 | 4,90e-02 | 4,90e-02 | 5,14e-02 | %49,1 | 2,28e-01 | yok |
| B | PPO 16 | 8,96e-02 | 8,96e-02 | 9,09e-02 | %49,9 | 3,85e-01 | yok |
| C | yardımcı 0 | 6,93e-02 | 6,66e-02 | 6,93e-02 | ölçülmedi | 0 | yok |
| C | yardımcı 32 | 4,62e-02 | 4,37e-02 | 4,62e-02 | %48,4 | 2,03e-01 | yok |
| C | PPO 1 | 5,10e-02 | 4,87e-02 | 5,10e-02 | %48,4 | 2,21e-01 | yok |
| C | PPO 16 | 9,43e-02 | 9,32e-02 | 9,43e-02 | %50,5 | 4,35e-01 | yok |
| D | yardımcı 0 | 6,66e-02 | 6,66e-02 | 6,93e-02 | ölçülmedi | 0 | 0 |
| D | yardımcı 32 | 4,35e-02 | 4,35e-02 | 4,61e-02 | %49,7 | 2,02e-01 | 4,04e-08 |
| D | PPO 1 | 4,90e-02 | 4,90e-02 | 5,14e-02 | %49,0 | 2,28e-01 | 9,88e-08 |
| D | PPO 16 | 9,22e-02 | 9,22e-02 | 9,53e-02 | %48,7 | 4,10e-01 | 1,15e-06 |
| E | yardımcı 0 | 6,93e-02 | 6,66e-02 | 6,93e-02 | ölçülmedi | 0 | 0 |
| E | yardımcı 32 | 4,62e-02 | 4,38e-02 | 4,62e-02 | %48,4 | 2,03e-01 | 3,91e-08 |
| E | PPO 1 | 5,10e-02 | 4,87e-02 | 5,10e-02 | %48,4 | 2,22e-01 | 1,08e-07 |
| E | PPO 16 | 9,25e-02 | 9,09e-02 | 9,25e-02 | %49,6 | 4,80e-01 | 1,07e-06 |
| F | yardımcı 0 | 6,80e-02 | 6,66e-02 | 6,93e-02 | ölçülmedi | 0 | 0 |
| F | yardımcı 32 | 4,47e-02 | 4,36e-02 | 4,62e-02 | %50,6 | 2,04e-01 | 4,33e-08 |
| F | PPO 1 | 5,01e-02 | 4,90e-02 | 5,15e-02 | %50,1 | 2,27e-01 | 1,29e-07 |
| F | PPO 16 | 8,99e-02 | 8,89e-02 | 9,12e-02 | %49,4 | 4,31e-01 | 6,92e-07 |

**Ayrılmış anlar** (512 an)


| Çift | An | N +: olasılık farkı (puan) | N −: (puan) | Hedefte N + / − | Hedefe izdüşüm | Yön uyumu | KL | Ortalama logit farkı |
|---|---|---|---|---|---|---|---|---|
| E−D | yardımcı 1 | -0,001 | 0,001 | 0,193 / -0,176 | -1,49e-03 | %52,2 | 1,56e-07 | 6,00e-04 |
| E−D | yardımcı 8 | 0,002 | 0,001 | 0,193 / -0,176 | -4,40e-04 | %51,9 | 1,20e-06 | 2,01e-03 |
| E−D | yardımcı 32 | 0,008 | -0,004 | 0,193 / -0,176 | 2,84e-02 | %56,7 | 6,41e-06 | 4,76e-03 |
| E−D | PPO 1 | 0,022 | 0,007 | 0,193 / -0,176 | 8,47e-02 | %52,2 | 8,09e-04 | 4,09e-02 |
| E−D | PPO 16 | -0,105 | 0,071 | 0,193 / -0,176 | 3,95e-01 | %53,2 | 5,80e-02 | 4,70e-01 |
| C−B | yardımcı 1 | -0,001 | 0,001 | 0,193 / -0,176 | -1,57e-03 | %52,1 | 1,54e-07 | 5,97e-04 |
| C−B | yardımcı 8 | 0,002 | 0,001 | 0,193 / -0,176 | -5,62e-04 | %51,3 | 1,21e-06 | 2,02e-03 |
| C−B | yardımcı 32 | 0,008 | -0,005 | 0,193 / -0,176 | 2,85e-02 | %56,8 | 6,44e-06 | 4,78e-03 |
| C−B | PPO 1 | 0,020 | 0,009 | 0,193 / -0,176 | 1,02e-01 | %52,1 | 8,82e-04 | 4,32e-02 |
| C−B | PPO 16 | -0,213 | 0,294 | 0,193 / -0,176 | -5,63e-01 | %48,8 | 6,77e-02 | 5,89e-01 |
| E−F | yardımcı 1 | 0,000 | -0,001 | 0,326 / -0,289 | 4,03e-03 | %53,2 | 2,42e-06 | 2,12e-03 |
| E−F | yardımcı 8 | 0,003 | 0,001 | 0,326 / -0,289 | 2,45e-03 | %55,2 | 4,40e-06 | 3,58e-03 |
| E−F | yardımcı 32 | 0,012 | -0,004 | 0,326 / -0,289 | 1,30e-02 | %58,2 | 2,13e-05 | 8,24e-03 |
| E−F | PPO 1 | 0,017 | 0,023 | 0,326 / -0,289 | 1,57e-02 | %52,3 | 8,40e-04 | 3,44e-02 |
| E−F | PPO 16 | -0,593 | 0,487 | 0,326 / -0,289 | -6,71e-01 | %50,7 | 8,42e-02 | 5,17e-01 |
| E−C | yardımcı 1 | -0,000 | 0,000 | 0,000 / 0,000 | hedef aynı | %47,9 | 9,48e-10 | 7,22e-05 |
| E−C | yardımcı 8 | -0,000 | 0,000 | 0,000 / 0,000 | hedef aynı | %48,1 | 1,24e-08 | 3,00e-04 |
| E−C | yardımcı 32 | -0,000 | 0,000 | 0,000 / 0,000 | hedef aynı | %51,2 | 5,74e-08 | 7,22e-04 |
| E−C | PPO 1 | 0,001 | -0,003 | 0,000 / 0,000 | hedef aynı | %46,5 | 8,54e-06 | 5,70e-03 |
| E−C | PPO 16 | -0,215 | 0,094 | 0,000 / 0,000 | hedef aynı | %51,6 | 6,15e-02 | 5,43e-01 |


| Kol | An | Kendi hedefine KL | Oyun hedefine KL | İhtiyaçlı hedefe KL | Yön uyumu | Ham logit değişimi | Geçmiş kapanınca KL |
|---|---|---|---|---|---|---|---|
| B | yardımcı 0 | 8,45e-02 | 8,45e-02 | 8,52e-02 | ölçülmedi | 0 | yok |
| B | yardımcı 32 | 6,86e-02 | 6,86e-02 | 6,94e-02 | %47,5 | 1,59e-01 | yok |
| B | PPO 1 | 7,06e-02 | 7,06e-02 | 7,14e-02 | %48,5 | 2,02e-01 | yok |
| B | PPO 16 | 8,70e-02 | 8,70e-02 | 8,77e-02 | %49,1 | 4,11e-01 | yok |
| C | yardımcı 0 | 8,52e-02 | 8,45e-02 | 8,52e-02 | ölçülmedi | 0 | yok |
| C | yardımcı 32 | 6,94e-02 | 6,86e-02 | 6,94e-02 | %47,0 | 1,59e-01 | yok |
| C | PPO 1 | 7,12e-02 | 7,05e-02 | 7,12e-02 | %48,7 | 1,91e-01 | yok |
| C | PPO 16 | 1,03e-01 | 1,02e-01 | 1,03e-01 | %47,3 | 5,44e-01 | yok |
| D | yardımcı 0 | 8,45e-02 | 8,45e-02 | 8,52e-02 | ölçülmedi | 0 | 0 |
| D | yardımcı 32 | 6,87e-02 | 6,87e-02 | 6,95e-02 | %47,4 | 1,59e-01 | 8,90e-09 |
| D | PPO 1 | 7,06e-02 | 7,06e-02 | 7,14e-02 | %48,5 | 2,02e-01 | 1,91e-08 |
| D | PPO 16 | 8,62e-02 | 8,62e-02 | 8,71e-02 | %48,6 | 4,07e-01 | 2,21e-07 |
| E | yardımcı 0 | 8,52e-02 | 8,45e-02 | 8,52e-02 | ölçülmedi | 0 | 0 |
| E | yardımcı 32 | 6,94e-02 | 6,86e-02 | 6,94e-02 | %47,0 | 1,58e-01 | 9,40e-09 |
| E | PPO 1 | 7,14e-02 | 7,06e-02 | 7,14e-02 | %48,6 | 1,92e-01 | 1,81e-08 |
| E | PPO 16 | 1,05e-01 | 1,04e-01 | 1,05e-01 | %49,1 | 4,84e-01 | 2,01e-07 |
| F | yardımcı 0 | 8,35e-02 | 8,45e-02 | 8,52e-02 | ölçülmedi | 0 | 0 |
| F | yardımcı 32 | 6,77e-02 | 6,87e-02 | 6,95e-02 | %48,1 | 1,59e-01 | 9,24e-09 |
| F | PPO 1 | 7,05e-02 | 7,15e-02 | 7,23e-02 | %49,1 | 2,01e-01 | 1,99e-08 |
| F | PPO 16 | 7,85e-02 | 7,90e-02 | 7,96e-02 | %49,0 | 4,69e-01 | 1,53e-07 |

Yön, büyüklük, hedefe uzaklık ve genelleme ayrı sütunlardır. 'Hedefe izdüşüm' öğrenilen bilginin yüzdesi değildir. En olası hareket aynı kalırken olasılıklar değişebilir.

İlk ve son olağan PPO:


| Kol | PPO | İlk oran sapması | Kırpılan | Gradyan normu | Adam ana / yol | Güncelleme normu | Yol ağırlığına oranı | Ortak orta katmana oranı |
|---|---|---|---|---|---|---|---|---|
| B | 1 | 1,00e-05 | %2,1 | 1,286 | 280216 / 8 | 1,85e-01 | 4,74e-03 | 1,89e-03 |
| B | 16 | 8,82e-06 | %0,9 | 0,782 | 280336 / 128 | 1,86e-01 | 3,98e-03 | 2,07e-03 |
| C | 1 | 1,12e-05 | %1,7 | 1,129 | 280216 / 8 | 1,84e-01 | 4,72e-03 | 1,91e-03 |
| C | 16 | 1,05e-05 | %0,9 | 1,132 | 280336 / 128 | 1,54e-01 | 2,60e-03 | 1,72e-03 |
| D | 1 | 1,19e-05 | %2,1 | 1,285 | 280216 / 8 | 1,85e-01 | 4,78e-03 | 1,89e-03 |
| D | 16 | 8,34e-06 | %0,6 | 0,830 | 280336 / 128 | 1,86e-01 | 5,49e-03 | 1,98e-03 |
| E | 1 | 9,06e-06 | %1,7 | 1,137 | 280216 / 8 | 1,84e-01 | 4,64e-03 | 1,92e-03 |
| E | 16 | 1,24e-05 | %1,7 | 0,774 | 280336 / 128 | 1,82e-01 | 5,18e-03 | 1,76e-03 |
| F | 1 | 9,54e-06 | %2,0 | 1,354 | 280216 / 8 | 1,85e-01 | 5,51e-03 | 1,88e-03 |
| F | 16 | 9,78e-06 | %1,1 | 0,991 | 280336 / 128 | 1,77e-01 | 6,54e-03 | 1,60e-03 |

### Oyun hedefi ile ihtiyaçlı hedefin gradyanları


| Yardımcı adım | Parça | Oyun normu | İhtiyaçlı normu | Fark normu | Kosinüs | Güncelleme / ağırlık (oyun; ihtiyaçlı) |
|---|---|---|---|---|---|---|
| 1 | yol_u | 0 | 0 | 0 | tanımsız | 0; 0 |
| 1 | yol_b | 0 | 0 | 0 | tanımsız | tanımsız; tanımsız |
| 1 | yol_v | 6,54e-02 | 6,58e-02 | 6,94e-03 | 0,9944 | tanımsız; tanımsız |
| 1 | yol | 6,54e-02 | 6,58e-02 | 6,94e-03 | 0,9944 | 3,97e-04; 3,98e-04 |
| 1 | ortak_orta | 4,12e-01 | 4,19e-01 | 3,71e-02 | 0,9962 | 2,41e-04; 2,40e-04 |
| 1 | ortak_eylem | 2,74e-01 | 2,75e-01 | 2,86e-02 | 0,9946 | 2,22e-04; 2,23e-04 |
| 2 | yol_u | 1,14e-04 | 1,17e-04 | 7,29e-06 | 0,9984 | 1,11e-04; 1,11e-04 |
| 2 | yol_b | 1,37e-05 | 1,40e-05 | 7,09e-07 | 0,9990 | tanımsız; tanımsız |
| 2 | yol_v | 7,18e-02 | 7,42e-02 | 7,55e-03 | 0,9952 | 8,33e-01; 8,47e-01 |
| 2 | yol | 7,18e-02 | 7,42e-02 | 7,55e-03 | 0,9952 | 3,50e-04; 3,55e-04 |
| 2 | ortak_orta | 4,42e-01 | 4,53e-01 | 3,92e-02 | 0,9965 | 1,96e-04; 1,96e-04 |
| 2 | ortak_eylem | 2,99e-01 | 3,08e-01 | 3,14e-02 | 0,9952 | 1,91e-04; 1,94e-04 |
| 8 | yol_u | 4,13e-04 | 4,03e-04 | 2,81e-05 | 0,9980 | 3,99e-04; 3,97e-04 |
| 8 | yol_b | 4,52e-05 | 4,42e-05 | 2,47e-06 | 0,9987 | 2,56e-01; 2,55e-01 |
| 8 | yol_v | 3,88e-02 | 3,75e-02 | 8,12e-03 | 0,9779 | 1,34e-01; 1,34e-01 |
| 8 | yol | 3,88e-02 | 3,75e-02 | 8,12e-03 | 0,9779 | 4,89e-04; 4,88e-04 |
| 8 | ortak_orta | 3,14e-01 | 3,03e-01 | 4,20e-02 | 0,9913 | 1,41e-04; 1,41e-04 |
| 8 | ortak_eylem | 1,59e-01 | 1,55e-01 | 3,15e-02 | 0,9801 | 1,61e-04; 1,61e-04 |

Son çıkış sıfırdan başladığı için ilk adımda yolun önceki katmanlarında gradyan sıfırdır; bu kopuk yol demek değildir.

**Ezberleme kapasitesi** (128 sabit an, 128 güncelleme; genelleme ölçüsü değil): ihtiyaçlı hedefte kalan KL oranı 0,061; ihtiyaç bileşeni adaylar arasında döndürülmüş kontrolde 0,061.

## 2 · Aşama II: seçici geçmiş ve öngörü

Kollar (Aşama II): **A** mevcut ağ, ek yol yok · **B** yalnız şimdiki girdi, tahmin kaybı yok · **C** yalnız şimdiki girdi + tahmin kaybı · **D** kapılı geçmiş, tahmin kaybı yok · **E** kapılı geçmiş + tahmin kaybı (birincil aday).


| Durum (48. güncelleme) | Yaşam | Akışlar | Ödül | Başarım | Bin adımda ölüm | Su krizi toparlanma |
|---|---|---|---|---|---|---|
| mevcut ağ, ek yol yok | 444,6 | 470,2 / 434,9 / 436,2 / 437,2 | 17,37 | 18,27 | 2,25 | 449/1943 |
| yalnız şimdiki girdi, tahmin kaybı yok | 433,9 | 432,1 / 399,7 / 455,4 / 448,5 | 17,40 | 18,30 | 2,30 | 398/1959 |
| yalnız şimdiki girdi + tahmin kaybı | 441,8 | 451,2 / 435,7 / 433,9 / 446,3 | 17,38 | 18,27 | 2,25 | 401/1916 |
| kapılı geçmiş, tahmin kaybı yok | 445,7 | 426,6 / 460,6 / 425,8 / 469,7 | 17,34 | 18,23 | 2,24 | 545/2101 |
| kapılı geçmiş + tahmin kaybı (birincil aday) | 453,3 | 472,6 / 415,5 / 449,7 / 475,3 | 17,41 | 18,31 | 2,20 | 440/1994 |
| E, çalışma belleği kapalı (her adım p = 0) | 453,6 | 463,8 / 437,6 / 430,1 / 482,8 | 17,36 | 18,26 | 2,20 | 454/1978 |
| E, 64 yuva fiziksel olarak boş | 461,4 | 453,1 / 444,6 / 470,3 / 477,8 | 17,39 | 18,29 | 2,16 | 547/2156 |
| E, ikisi de kapalı | 455,6 | 465,2 / 439,0 / 456,1 / 462,2 | 17,34 | 18,24 | 2,19 | 568/2149 |
| E, ek yolun V katkısı kapalı | 440,8 | 426,1 / 411,2 / 449,4 / 476,3 | 17,31 | 18,21 | 2,26 | 438/1961 |
| A, 64 yuva fiziksel olarak boş | 445,2 | 487,8 / 417,1 / 440,8 / 435,3 | 17,27 | 18,17 | 2,24 | 546/2065 |

### Önceden kayıtlı ikincil aile (ayrı %99 aralıklar)


| Kıyas | Yaşam farkı | %99 | %95 | Akışlar | İşaret (%99) |
|---|---|---|---|---|---|
| E−C | 11,5 | [-26,4; 48,4] | [-18,0; 39,6] | 21,4 / -20,2 / 15,8 / 29,0 | belirsiz |
| E−D | 7,6 | [-45,8; 54,3] | [-33,5; 45,2] | 46,0 / -45,0 / 23,8 / 5,6 | belirsiz |
| (E−D)−(C−B) | -0,3 | [-80,8; 65,3] | [-60,8; 52,1] | 26,8 / -81,1 / 45,4 / 7,8 | belirsiz |
| E açık−geçmiş kapalı | -0,3 | [-32,6; 31,1] | [-25,0; 24,3] | 8,9 / -22,1 / 19,6 / -7,5 | belirsiz |
| E açık−yuvalar boş | -8,2 | [-44,2; 29,6] | [-35,9; 21,0] | 19,6 / -29,0 / -20,7 / -2,5 | belirsiz |

(E−D)−(C−B): öngörünün katkısı geçmiş varken farklı mı. Pozitif olması tek başına E'nin daha iyi olduğunu göstermez. Parametre sayısı eşitliği, B ve C'nin geçmiş kullanamadığı gerçeğini değiştirmez.

### Keşifsel yaşam farkları


| Kıyas | 48. güncelleme [%95] | Akışlar | Ödül [%95] |
|---|---|---|---|
| C−B | 7,9 [-22,1; 37,3] | 19,2 / 36,0 / -21,5 / -2,2 | -0,03 [-0,22; 0,17] |
| D−B | 11,8 [-26,0; 52,0] | -5,4 / 60,9 / -29,6 / 21,3 | -0,07 [-0,31; 0,14] |
| B−A | -10,7 [-43,2; 22,2] | -38,1 / -35,2 / 19,2 / 11,3 | 0,04 [-0,27; 0,34] |
| C−A | -2,8 [-26,3; 20,2] | -19,0 / 0,8 / -2,4 / 9,1 | 0,01 [-0,21; 0,23] |
| D−A | 1,1 [-36,2; 37,3] | -43,6 / 25,7 / -10,4 / 32,6 | -0,03 [-0,24; 0,16] |
| E açık−ikisi kapalı | -2,4 [-27,2; 22,7] | 7,4 / -23,5 / -6,5 / 13,1 | 0,08 [-0,08; 0,23] |
| E açık−ek yol kapalı | 12,5 [-14,0; 41,4] | 46,5 / 4,3 / 0,3 / -0,9 | 0,10 [-0,05; 0,24] |
| yuvalar boşken: E geçmiş açık−kapalı | 5,8 [-16,0; 26,5] | -12,1 / 5,6 / 14,2 / 15,6 | 0,06 [-0,09; 0,20] |
| yuvalar boşken: E−A | 16,2 [-22,8; 49,4] | -34,7 / 27,5 / 29,5 / 42,5 | 0,12 [-0,17; 0,36] |
| A açık−yuvalar boş | -0,6 [-25,3; 24,1] | -17,6 / 17,9 / -4,6 / 1,8 | 0,10 [-0,11; 0,32] |


| Kıyas | 32. güncelleme [%95] | Akışlar | Ödül [%95] |
|---|---|---|---|
| E−A | -16,3 [-53,0; 20,2] | -41,1 / 2,3 / -38,5 / 12,2 | -0,08 [-0,29; 0,14] |
| E−C | -17,8 [-54,1; 19,2] | -39,8 / 16,5 / -40,1 / -7,8 | -0,12 [-0,47; 0,22] |
| E−D | 12,9 [-23,7; 49,2] | -18,2 / 2,0 / 43,1 / 24,6 | -0,06 [-0,33; 0,20] |
| C−B | 22,1 [-9,3; 55,2] | 10,8 / 1,4 / 52,8 / 23,5 | 0,01 [-0,31; 0,34] |
| D−B | -8,5 [-39,0; 22,7] | -10,8 / 16,0 / -30,4 / -8,9 | -0,04 [-0,31; 0,24] |
| B−A | -20,6 [-55,7; 10,8] | -12,1 / -15,6 / -51,3 / -3,5 | 0,02 [-0,18; 0,23] |
| C−A | 1,5 [-30,7; 33,7] | -1,3 / -14,2 / 1,5 / 20,0 | 0,04 [-0,28; 0,38] |
| D−A | -29,1 [-72,9; 9,6] | -22,8 / 0,3 / -81,7 / -12,4 | -0,02 [-0,31; 0,30] |

### Koruma ve zarar (E−A, 48. güncelleme)


| Ölçü | E | A | Fark (puan) [%95] |
|---|---|---|---|
| düşük can payı | 47099/464163 | 46128/455292 | 0,005 [-0,788; 0,764] |
| adım başına ölüm | 1021/464163 | 1022/455292 | -0,004 [-0,019; 0,011] |
| hareketsizlik | 204951/383452 | 198835/375608 | 0,541 [-0,306; 1,397] |
| uyku payı | 80711/464163 | 79684/455292 | -0,105 [-1,184; 1,034] |
| en az bir kaynağı ≤ 3 geçen süre | 264204/464163 | 251693/455292 | 1,588 [-0,573; 3,860] |
| adım başına can kaybı | 16107/464163 | 16211/455292 | -0,091 [-0,194; 0,012] |
| düşük su payı | 238450/464163 | 226980/455292 | 1,462 [-1,964; 4,927] |
| düşük besin payı | 56798/464163 | 51875/455292 | 0,877 [-0,737; 2,605] |
| düşük enerji payı | 73623/464163 | 69794/455292 | 0,496 [-1,999; 2,836] |
| su krizinden toparlanma | 440/1994 | 449/1943 | -1,292 [-5,754; 3,201] |
| su görüşten çıktıktan sonraki krizlerde toparlanma | 90/963 | 102/981 | -1,162 [-5,238; 3,239] |

Yerleşik beceride en az 5 puan kayıp: yok. Akış akış: yok / yok / yok / yok.


| Başarım | E | A | Fark (puan) [%95] |
|---|---|---|---|
| odun toplama | 1024/1024 | 1024/1024 | 0,0 [0,0; 0,0] |
| masa kurma | 1021/1024 | 1024/1024 | -0,3 [-0,7; 0,0] |
| inek yeme | 979/1024 | 989/1024 | -1,0 [-2,7; 0,9] |
| fidan toplama | 1014/1024 | 992/1024 | 2,1 [0,1; 4,8] |
| su içme | 906/1024 | 901/1024 | 0,5 [-2,1; 3,2] |
| tahta kazma | 1021/1024 | 1023/1024 | -0,2 [-0,7; 0,2] |
| tahta kılıç | 1009/1024 | 1015/1024 | -0,6 [-1,7; 0,5] |
| fidan dikme | 1013/1024 | 992/1024 | 2,1 [0,1; 4,5] |
| zombi yenme | 996/1024 | 994/1024 | 0,2 [-1,5; 2,0] |
| taş toplama | 1018/1024 | 1020/1024 | -0,2 [-0,9; 0,5] |
| taş koyma | 1012/1024 | 1017/1024 | -0,5 [-1,6; 0,5] |
| bitki yeme | 8/1024 | 5/1024 | 0,3 [-0,5; 1,2] |
| iskelet yenme | 811/1024 | 821/1024 | -1,0 [-4,9; 2,8] |
| taş kazma | 995/1024 | 996/1024 | -0,1 [-1,6; 1,5] |
| taş kılıç | 972/1024 | 963/1024 | 0,9 [-2,1; 3,9] |
| uyanma | 939/1024 | 942/1024 | -0,3 [-2,7; 2,2] |
| fırın kurma | 1000/1024 | 999/1024 | 0,1 [-1,6; 1,9] |
| kömür toplama | 945/1024 | 942/1024 | 0,3 [-2,5; 3,2] |
| demir toplama | 881/1024 | 874/1024 | 0,7 [-2,8; 4,3] |
| elmas toplama | 4/1024 | 2/1024 | 0,2 [-0,3; 0,8] |
| demir kazma | 550/1024 | 532/1024 | 1,8 [-4,2; 7,7] |
| demir kılıç | 633/1024 | 639/1024 | -0,6 [-6,0; 4,9] |


| Bölüm başına, E−A | Fark [%95] |
|---|---|
| başarım | 0,04 [-0,15; 0,26] |
| yeme | -0,02 [-0,28; 0,25] |
| içme | 0,16 [-0,90; 1,39] |
| can kaybı | -0,10 [-0,87; 0,71] |
| demir | 0,09 [-0,07; 0,24] |
| araç | 0,05 [-0,11; 0,23] |
| yenilen zombi | -0,01 [-0,37; 0,42] |
| yenilen iskelet | -0,09 [-0,28; 0,10] |
| en uzun uyku | 1,22 [-1,77; 4,34] |
| dinlenip uyanma | -0,02 [-0,31; 0,28] |
| uykudan bölünerek uyanma | -0,03 [-0,14; 0,07] |

Kaynak sıfırken ölmek, ölüm nedeninin o kaynak olduğunu göstermez.


| Durum | Uykuya giren dünya | Dinlenip uyanan | Sağ uyanan | Uykuda ölüm | Süre sınırı | Ölümde su 0 / besin 0 / enerji 0 |
|---|---|---|---|---|---|---|
| mevcut ağ, ek yol yok | 968/1024 | 882 | 920 | 355 | 0 | %61,7 / %12,4 / %5,4 |
| yalnız şimdiki girdi, tahmin kaybı yok | 960/1024 | 864 | 901 | 392 | 0 | %60,3 / %12,8 / %5,3 |
| yalnız şimdiki girdi + tahmin kaybı | 954/1024 | 878 | 906 | 338 | 0 | %64,3 / %14,5 / %7,5 |
| kapılı geçmiş, tahmin kaybı yok | 942/1024 | 850 | 886 | 344 | 0 | %59,3 / %13,6 / %6,8 |
| kapılı geçmiş + tahmin kaybı (birincil aday) | 957/1024 | 881 | 920 | 340 | 0 | %61,9 / %14,5 / %6,6 |
| E, çalışma belleği kapalı (her adım p = 0) | 968/1024 | 866 | 911 | 369 | 0 | %59,7 / %14,5 / %5,2 |
| E, 64 yuva fiziksel olarak boş | 970/1024 | 889 | 927 | 335 | 0 | %61,4 / %13,9 / %6,4 |
| E, ikisi de kapalı | 969/1024 | 891 | 927 | 349 | 0 | %58,7 / %15,0 / %5,0 |
| E, ek yolun V katkısı kapalı | 960/1024 | 867 | 915 | 346 | 0 | %58,0 / %13,6 / %6,3 |
| A, 64 yuva fiziksel olarak boş | 944/1024 | 873 | 907 | 350 | 0 | %61,3 / %14,2 / %6,8 |

## 3 · Hangi bilgi gerçekten kullanılıyor?

### Aynı gözlemde önceki durumu değiştirmek

Donuk A'nın 64 yeni dünyadaki 128 adımlık ortak dizisi; yalnız uyanık ve bölümünün ilk adımında olmayan satırlar.


| Akış | Kol | Önceki durum | Ortalama logit farkı | KL | Toplam değişim | En olası eylem değişen | Karar payı (ortanca) | Eşleşmeyen satır |
|---|---|---|---|---|---|---|---|---|
| 1 | B | sıfır | 0 | 0 | 0 | %0,00 | 4,194 | — |
| 1 | B | aynı andaki başka dünya | 0 | 0 | 0 | %0,00 | 4,194 | 0 |
| 1 | C | sıfır | 0 | 0 | 0 | %0,00 | 4,198 | — |
| 1 | C | aynı andaki başka dünya | 0 | 0 | 0 | %0,00 | 4,198 | 0 |
| 1 | D | sıfır | 5,30e-03 | 4,71e-06 | 6,73e-04 | %0,11 | 4,244 | — |
| 1 | D | aynı andaki başka dünya | 3,68e-03 | 2,81e-06 | 4,82e-04 | %0,08 | 4,244 | 0 |
| 1 | E | sıfır | 5,23e-02 | 1,99e-04 | 4,14e-03 | %0,39 | 4,208 | — |
| 1 | E | aynı andaki başka dünya | 1,21e-03 | 1,61e-07 | 7,93e-05 | %0,00 | 4,208 | 0 |
| 1 | E, kendi oyunu | sıfır | 5,43e-02 | 3,63e-04 | 6,11e-03 | %0,79 | 3,221 | — |
| 1 | E, kendi oyunu | aynı andaki başka dünya | 7,79e-04 | 2,54e-07 | 6,48e-05 | %0,01 | 3,221 | 0 |
| 2 | B | sıfır | 0 | 0 | 0 | %0,00 | 4,024 | — |
| 2 | B | aynı andaki başka dünya | 0 | 0 | 0 | %0,00 | 4,024 | 0 |
| 2 | C | sıfır | 0 | 0 | 0 | %0,00 | 4,316 | — |
| 2 | C | aynı andaki başka dünya | 0 | 0 | 0 | %0,00 | 4,316 | 0 |
| 2 | D | sıfır | 7,11e-03 | 5,34e-06 | 6,91e-04 | %0,07 | 4,035 | — |
| 2 | D | aynı andaki başka dünya | 4,61e-03 | 2,91e-06 | 4,92e-04 | %0,05 | 4,035 | 0 |
| 2 | E | sıfır | 7,51e-02 | 6,08e-04 | 7,38e-03 | %0,66 | 4,183 | — |
| 2 | E | aynı andaki başka dünya | 1,97e-03 | 7,60e-07 | 1,56e-04 | %0,01 | 4,183 | 0 |
| 2 | E, kendi oyunu | sıfır | 8,01e-02 | 1,27e-03 | 1,28e-02 | %1,64 | 2,824 | — |
| 2 | E, kendi oyunu | aynı andaki başka dünya | 1,51e-03 | 2,27e-06 | 1,89e-04 | %0,01 | 2,824 | 0 |
| 3 | B | sıfır | 0 | 0 | 0 | %0,00 | 4,046 | — |
| 3 | B | aynı andaki başka dünya | 0 | 0 | 0 | %0,00 | 4,046 | 0 |
| 3 | C | sıfır | 0 | 0 | 0 | %0,00 | 4,025 | — |
| 3 | C | aynı andaki başka dünya | 0 | 0 | 0 | %0,00 | 4,025 | 0 |
| 3 | D | sıfır | 6,39e-03 | 2,96e-06 | 5,03e-04 | %0,06 | 3,942 | — |
| 3 | D | aynı andaki başka dünya | 3,82e-03 | 1,99e-06 | 4,07e-04 | %0,10 | 3,942 | 0 |
| 3 | E | sıfır | 4,72e-02 | 1,15e-04 | 2,83e-03 | %0,25 | 4,190 | — |
| 3 | E | aynı andaki başka dünya | 1,11e-03 | 7,47e-08 | 5,24e-05 | %0,00 | 4,190 | 0 |
| 3 | E, kendi oyunu | sıfır | 5,03e-02 | 2,20e-04 | 4,57e-03 | %0,46 | 3,066 | — |
| 3 | E, kendi oyunu | aynı andaki başka dünya | 8,69e-04 | 2,11e-07 | 5,93e-05 | %0,01 | 3,066 | 0 |
| 4 | B | sıfır | 0 | 0 | 0 | %0,00 | 4,053 | — |
| 4 | B | aynı andaki başka dünya | 0 | 0 | 0 | %0,00 | 4,053 | 0 |
| 4 | C | sıfır | 0 | 0 | 0 | %0,00 | 4,168 | — |
| 4 | C | aynı andaki başka dünya | 0 | 0 | 0 | %0,00 | 4,168 | 0 |
| 4 | D | sıfır | 1,26e-02 | 7,05e-06 | 7,74e-04 | %0,03 | 4,181 | — |
| 4 | D | aynı andaki başka dünya | 3,72e-03 | 2,08e-06 | 4,04e-04 | %0,04 | 4,181 | 0 |
| 4 | E | sıfır | 5,32e-02 | 4,57e-04 | 7,08e-03 | %0,86 | 3,828 | — |
| 4 | E | aynı andaki başka dünya | 1,07e-03 | 3,03e-07 | 1,15e-04 | %0,03 | 3,828 | 0 |
| 4 | E, kendi oyunu | sıfır | 5,46e-02 | 6,25e-04 | 9,15e-03 | %1,07 | 3,022 | — |
| 4 | E, kendi oyunu | aynı andaki başka dünya | 1,05e-03 | 8,38e-07 | 1,31e-04 | %0,01 | 3,022 | 0 |

Eylemin aynı kalması 'hiç etki yok' demek değildir. B ve C'de sıfır fark beklenir ve denetlenir.

### Önceki durum eski su bilgisini taşıyor mu?

Su görünmezken doğrusal sonda. Dengeli doğruluk (parantezde 20 etiket karıştırmasının ortalaması). Bilginin okunabilmesi, ajanın onu kararda kullandığını göstermez.


| Akış | Kol | Soru | x + kısa bağlam | yalnız m | x + kısa + m | Sınıf sayıları (eğitim/sınama) | Uyarı |
|---|---|---|---|---|---|---|---|
| 1 | D | son 32 adımda görüldü mü | %64,4 (%50,6) | %64,2 (%51,0) | %64,9 (%50,2) | hayır 1536/1321, evet 1010/1069 |  |
| 1 | D | en son hangi yönde | %29,3 (%26,2) | %34,5 (%27,3) | %32,2 (%26,3) | üst 120/164, alt 239/187, sol 367/400, sağ 284/318 |  |
| 1 | E | son 32 adımda görüldü mü | %63,3 (%50,5) | %60,0 (%51,2) | %61,6 (%50,9) | hayır 1536/1321, evet 1010/1069 |  |
| 1 | E | en son hangi yönde | %29,2 (%25,8) | %32,9 (%25,9) | %30,9 (%26,2) | üst 120/164, alt 239/187, sol 367/400, sağ 284/318 |  |
| 2 | D | son 32 adımda görüldü mü | %59,4 (%50,9) | %60,7 (%50,0) | %61,3 (%51,0) | hayır 1472/1881, evet 1132/835 |  |
| 2 | D | en son hangi yönde | %27,4 (%23,4) | %44,1 (%24,5) | %33,7 (%23,2) | üst 160/134, alt 234/77, sol 394/278, sağ 344/346 |  |
| 2 | E | son 32 adımda görüldü mü | %59,5 (%51,2) | %61,3 (%50,8) | %59,7 (%50,7) | hayır 1472/1881, evet 1132/835 |  |
| 2 | E | en son hangi yönde | %29,1 (%23,0) | %31,3 (%25,9) | %29,0 (%23,9) | üst 160/134, alt 234/77, sol 394/278, sağ 344/346 |  |
| 3 | D | son 32 adımda görüldü mü | %58,6 (%50,6) | %69,1 (%51,3) | %63,6 (%50,4) | hayır 1777/1280, evet 1003/1113 |  |
| 3 | D | en son hangi yönde | %27,7 (%24,4) | %28,2 (%25,5) | %29,4 (%24,7) | üst 89/118, alt 188/235, sol 450/440, sağ 276/320 |  |
| 3 | E | son 32 adımda görüldü mü | %59,5 (%50,8) | %63,0 (%50,0) | %61,5 (%50,6) | hayır 1777/1280, evet 1003/1113 |  |
| 3 | E | en son hangi yönde | %28,6 (%24,3) | %36,1 (%23,8) | %31,8 (%25,4) | üst 89/118, alt 188/235, sol 450/440, sağ 276/320 |  |
| 4 | D | son 32 adımda görüldü mü | %67,5 (%49,8) | %69,9 (%49,5) | %67,9 (%49,5) | hayır 1864/1338, evet 964/1212 |  |
| 4 | D | en son hangi yönde | %28,0 (%25,5) | %27,4 (%25,1) | %26,5 (%25,1) | üst 159/166, alt 196/82, sol 404/551, sağ 205/413 |  |
| 4 | E | son 32 adımda görüldü mü | %68,0 (%50,0) | %60,5 (%50,5) | %68,6 (%50,2) | hayır 1864/1338, evet 964/1212 |  |
| 4 | E | en son hangi yönde | %29,6 (%25,3) | %27,9 (%25,0) | %28,0 (%25,2) | üst 159/166, alt 196/82, sol 404/551, sağ 205/413 |  |

### Beden öngörüsü

Kare hata: normalize kaynak değişiminde. 'Değişmez': değişim yok varsayımı. Sabit Brier: o kolun ilk 32 güncellemesindeki ölüm sıklığı.


| Akış | Kol | Nerede | Ufuk | Kare hata | Değişmez | Brier | Sabit Brier | Ölüm / payda | Bilinmeyen |
|---|---|---|---|---|---|---|---|---|---|
| 1 | C | kendi oyunu | 8 | 5,52e-03 | 5,80e-03 | 1,83e-02 | 3,71e-03 | 56/15949 | 435 |
| 1 | C | kendi oyunu | 32 | 1,77e-02 | 2,20e-02 | 3,60e-02 | 1,97e-02 | 224/14484 | 1900 |
| 1 | E | kendi oyunu | 8 | 5,39e-03 | 5,64e-03 | 1,19e-02 | 2,25e-03 | 32/15936 | 448 |
| 1 | E | kendi oyunu | 32 | 1,75e-02 | 2,19e-02 | 2,44e-02 | 1,38e-02 | 128/14400 | 1984 |
| 1 | C | ortak A dizisi | 8 | 4,08e-03 | 4,31e-03 | 2,77e-02 | 1,32e-03 | 8/7744 | 448 |
| 1 | C | ortak A dizisi | 32 | 1,35e-02 | 1,63e-02 | 4,63e-02 | 1,10e-02 | 32/6208 | 1984 |
| 1 | E | ortak A dizisi | 8 | 4,14e-03 | 4,31e-03 | 1,33e-02 | 1,31e-03 | 8/7744 | 448 |
| 1 | E | ortak A dizisi | 32 | 1,30e-02 | 1,63e-02 | 2,55e-02 | 1,06e-02 | 32/6208 | 1984 |
| 2 | C | kendi oyunu | 8 | 5,51e-03 | 5,83e-03 | 2,12e-02 | 6,61e-03 | 104/15954 | 430 |
| 2 | C | kendi oyunu | 32 | 1,73e-02 | 2,25e-02 | 4,39e-02 | 3,04e-02 | 416/14543 | 1841 |
| 2 | E | kendi oyunu | 8 | 5,42e-03 | 5,68e-03 | 1,68e-02 | 6,13e-03 | 96/15942 | 442 |
| 2 | E | kendi oyunu | 32 | 1,79e-02 | 2,17e-02 | 3,70e-02 | 2,88e-02 | 384/14469 | 1915 |
| 2 | C | ortak A dizisi | 8 | 3,88e-03 | 4,07e-03 | 2,67e-02 | 3,32e-04 | 0/7744 | 448 |
| 2 | C | ortak A dizisi | 32 | 1,22e-02 | 1,64e-02 | 3,76e-02 | 6,43e-03 | 0/6208 | 1984 |
| 2 | E | ortak A dizisi | 8 | 3,86e-03 | 4,07e-03 | 1,51e-02 | 3,32e-04 | 0/7744 | 448 |
| 2 | E | ortak A dizisi | 32 | 1,31e-02 | 1,64e-02 | 2,17e-02 | 6,61e-03 | 0/6208 | 1984 |
| 3 | C | kendi oyunu | 8 | 5,78e-03 | 6,00e-03 | 2,34e-02 | 5,65e-03 | 88/15942 | 442 |
| 3 | C | kendi oyunu | 32 | 1,91e-02 | 2,36e-02 | 4,37e-02 | 2,70e-02 | 352/14486 | 1898 |
| 3 | E | kendi oyunu | 8 | 5,59e-03 | 5,81e-03 | 1,70e-02 | 4,69e-03 | 72/15956 | 428 |
| 3 | E | kendi oyunu | 32 | 1,87e-02 | 2,30e-02 | 3,33e-02 | 2,35e-02 | 288/14594 | 1790 |
| 3 | C | ortak A dizisi | 8 | 4,04e-03 | 4,30e-03 | 2,86e-02 | 3,35e-04 | 0/7744 | 448 |
| 3 | C | ortak A dizisi | 32 | 1,27e-02 | 1,67e-02 | 4,03e-02 | 6,72e-03 | 0/6208 | 1984 |
| 3 | E | ortak A dizisi | 8 | 4,12e-03 | 4,30e-03 | 1,64e-02 | 3,48e-04 | 0/7744 | 448 |
| 3 | E | ortak A dizisi | 32 | 1,28e-02 | 1,67e-02 | 2,30e-02 | 7,06e-03 | 0/6208 | 1984 |
| 4 | C | kendi oyunu | 8 | 5,42e-03 | 5,69e-03 | 2,13e-02 | 3,70e-03 | 56/15936 | 448 |
| 4 | C | kendi oyunu | 32 | 1,81e-02 | 2,16e-02 | 3,54e-02 | 1,88e-02 | 219/14428 | 1956 |
| 4 | E | kendi oyunu | 8 | 5,80e-03 | 6,08e-03 | 1,70e-02 | 5,15e-03 | 80/15939 | 445 |
| 4 | E | kendi oyunu | 32 | 1,98e-02 | 2,38e-02 | 3,43e-02 | 2,46e-02 | 315/14478 | 1906 |
| 4 | C | ortak A dizisi | 8 | 4,41e-03 | 4,65e-03 | 2,90e-02 | 3,05e-04 | 0/7744 | 448 |
| 4 | C | ortak A dizisi | 32 | 1,39e-02 | 1,71e-02 | 4,01e-02 | 5,92e-03 | 0/6208 | 1984 |
| 4 | E | ortak A dizisi | 8 | 4,45e-03 | 4,65e-03 | 1,58e-02 | 3,13e-04 | 0/7744 | 448 |
| 4 | E | ortak A dizisi | 32 | 1,40e-02 | 1,71e-02 | 2,25e-02 | 6,30e-03 | 0/6208 | 1984 |

Ortak dizide C ve E, A'nın politikası altındaki geleceği tahmin eder; dağılım farklıdır. Yanlış politika altında iyi tahmin oyun becerisi kanıtı değildir.

### Davranış ve tahmin kaybının gradyanları (32. güncelleme, aynı salt okunur minibatch)


| Akış | Kol | Parça | Davranış normu | Tahmin normu | Kosinüs |
|---|---|---|---|---|---|
| 1 | B | kapilar | 6,02e-04 | 2,38e-02 | -0,107 |
| 1 | B | V | 5,13e-03 | 0 | tanımsız |
| 1 | B | P | 0 | 1,73e-01 | tanımsız |
| 1 | B | ana_ag | 1,74e+00 | 0 | tanımsız |
| 1 | C | kapilar | 3,56e-04 | 1,24e-02 | 0,085 |
| 1 | C | V | 4,49e-02 | 0 | tanımsız |
| 1 | C | P | 0 | 1,01e-01 | tanımsız |
| 1 | C | ana_ag | 6,11e-01 | 0 | tanımsız |
| 1 | D | kapilar | 1,56e-03 | 6,05e-02 | 0,031 |
| 1 | D | V | 1,21e-02 | 0 | tanımsız |
| 1 | D | P | 0 | 2,43e-01 | tanımsız |
| 1 | D | ana_ag | 7,08e-01 | 0 | tanımsız |
| 1 | E | kapilar | 1,74e-04 | 4,83e-03 | -0,448 |
| 1 | E | V | 5,97e-02 | 0 | tanımsız |
| 1 | E | P | 0 | 9,25e-02 | tanımsız |
| 1 | E | ana_ag | 1,38e+00 | 0 | tanımsız |
| 2 | B | kapilar | 3,91e-04 | 2,08e-02 | 0,046 |
| 2 | B | V | 3,94e-03 | 0 | tanımsız |
| 2 | B | P | 0 | 1,70e-01 | tanımsız |
| 2 | B | ana_ag | 8,87e-01 | 0 | tanımsız |
| 2 | C | kapilar | 7,08e-04 | 1,30e-02 | -0,597 |
| 2 | C | V | 4,37e-02 | 0 | tanımsız |
| 2 | C | P | 0 | 8,11e-02 | tanımsız |
| 2 | C | ana_ag | 2,13e+00 | 0 | tanımsız |
| 2 | D | kapilar | 8,39e-04 | 5,28e-02 | -0,342 |
| 2 | D | V | 1,17e-02 | 0 | tanımsız |
| 2 | D | P | 0 | 2,24e-01 | tanımsız |
| 2 | D | ana_ag | 1,09e+00 | 0 | tanımsız |
| 2 | E | kapilar | 1,35e-04 | 5,17e-03 | 0,230 |
| 2 | E | V | 5,58e-02 | 0 | tanımsız |
| 2 | E | P | 0 | 1,09e-01 | tanımsız |
| 2 | E | ana_ag | 1,28e+00 | 0 | tanımsız |
| 3 | B | kapilar | 4,35e-04 | 1,94e-02 | -0,046 |
| 3 | B | V | 5,65e-03 | 0 | tanımsız |
| 3 | B | P | 0 | 1,73e-01 | tanımsız |
| 3 | B | ana_ag | 7,46e-01 | 0 | tanımsız |
| 3 | C | kapilar | 2,33e-04 | 1,28e-02 | -0,279 |
| 3 | C | V | 3,87e-02 | 0 | tanımsız |
| 3 | C | P | 0 | 8,83e-02 | tanımsız |
| 3 | C | ana_ag | 1,09e+00 | 0 | tanımsız |
| 3 | D | kapilar | 9,10e-04 | 5,27e-02 | -0,198 |
| 3 | D | V | 1,16e-02 | 0 | tanımsız |
| 3 | D | P | 0 | 2,11e-01 | tanımsız |
| 3 | D | ana_ag | 1,73e+00 | 0 | tanımsız |
| 3 | E | kapilar | 1,59e-04 | 8,72e-03 | 0,121 |
| 3 | E | V | 4,61e-02 | 0 | tanımsız |
| 3 | E | P | 0 | 1,28e-01 | tanımsız |
| 3 | E | ana_ag | 8,16e-01 | 0 | tanımsız |
| 4 | B | kapilar | 3,06e-04 | 1,82e-02 | -0,246 |
| 4 | B | V | 4,24e-03 | 0 | tanımsız |
| 4 | B | P | 0 | 1,80e-01 | tanımsız |
| 4 | B | ana_ag | 7,65e-01 | 0 | tanımsız |
| 4 | C | kapilar | 2,42e-04 | 1,34e-02 | -0,422 |
| 4 | C | V | 4,25e-02 | 0 | tanımsız |
| 4 | C | P | 0 | 1,18e-01 | tanımsız |
| 4 | C | ana_ag | 8,91e-01 | 0 | tanımsız |
| 4 | D | kapilar | 1,80e-03 | 5,07e-02 | -0,152 |
| 4 | D | V | 1,77e-02 | 0 | tanımsız |
| 4 | D | P | 0 | 2,39e-01 | tanımsız |
| 4 | D | ana_ag | 5,68e-01 | 0 | tanımsız |
| 4 | E | kapilar | 3,10e-04 | 6,54e-03 | -0,609 |
| 4 | E | V | 5,77e-02 | 0 | tanımsız |
| 4 | E | P | 0 | 1,37e-01 | tanımsız |
| 4 | E | ana_ag | 7,57e-01 | 0 | tanımsız |

### Su krizleri


| Durum | Kriz türü | Kriz | Toparlanma / değerlendirilen | İçilen kriz | Ölüm | Pencere doldu | Sansür | Krizsiz dünya |
|---|---|---|---|---|---|---|---|---|
| mevcut ağ, ek yol yok | bütün krizler | 1943 | 449/1943 (%23,1) | 578 | 60 | 1434 | 0 | 46 |
| mevcut ağ, ek yol yok | ilk kriz | 978 | 177/978 (%18,1) | — | 16 | 785 | 0 | 46 |
| yalnız şimdiki girdi + tahmin kaybı | bütün krizler | 1916 | 401/1916 (%20,9) | 539 | 55 | 1460 | 0 | 41 |
| yalnız şimdiki girdi + tahmin kaybı | ilk kriz | 983 | 172/983 (%17,5) | — | 15 | 796 | 0 | 41 |
| kapılı geçmiş, tahmin kaybı yok | bütün krizler | 2101 | 545/2101 (%25,9) | 664 | 70 | 1486 | 0 | 43 |
| kapılı geçmiş, tahmin kaybı yok | ilk kriz | 981 | 184/981 (%18,8) | — | 17 | 780 | 0 | 43 |
| kapılı geçmiş + tahmin kaybı (birincil aday) | bütün krizler | 1994 | 440/1994 (%22,1) | 584 | 60 | 1494 | 0 | 42 |
| kapılı geçmiş + tahmin kaybı (birincil aday) | ilk kriz | 982 | 169/982 (%17,2) | — | 12 | 801 | 0 | 42 |
| E, çalışma belleği kapalı (her adım p = 0) | bütün krizler | 1978 | 454/1978 (%22,9) | 578 | 53 | 1471 | 0 | 49 |
| E, çalışma belleği kapalı (her adım p = 0) | ilk kriz | 975 | 174/975 (%17,8) | — | 15 | 786 | 0 | 49 |
| E, 64 yuva fiziksel olarak boş | bütün krizler | 2157 | 547/2156 (%25,4) | 655 | 66 | 1543 | 1 | 45 |
| E, 64 yuva fiziksel olarak boş | ilk kriz | 979 | 206/979 (%21,0) | — | 10 | 763 | 0 | 45 |


| Kriz başlarken su | mevcut ağ | kapılı geçmiş + tahmin kaybı (birincil aday) | E, çalışma belleği kapalı (her adım p = 0) |
|---|---|---|---|
| su görünür | 334/849 · ilk 99/228 | 337/905 · ilk 97/237 | 351/888 · ilk 105/227 |
| 1–8 adım önce | 32/214 · ilk 8/86 | 31/195 · ilk 15/74 | 32/205 · ilk 13/66 |
| 9–32 adım önce | 23/277 · ilk 15/123 | 20/297 · ilk 12/138 | 26/297 · ilk 13/150 |
| 33+ adım önce | 47/490 · ilk 42/428 | 39/471 · ilk 32/407 | 35/467 · ilk 33/411 |
| hiç görülmedi | 13/113 · ilk 13/113 | 13/126 · ilk 13/126 | 10/121 · ilk 10/121 |


| Durum | Düşük kaynakla geçen adım: can / besin / su / enerji | En az biri düşük | Toplam adım |
|---|---|---|---|
| mevcut ağ, ek yol yok | 46128 / 51875 / 226980 / 69794 | 251693 | 455292 |
| yalnız şimdiki girdi, tahmin kaybı yok | 44717 / 49091 / 226563 / 69544 | 247385 | 444308 |
| yalnız şimdiki girdi + tahmin kaybı | 46244 / 52945 / 229692 / 77188 | 255186 | 452376 |
| kapılı geçmiş, tahmin kaybı yok | 44540 / 54803 / 220307 / 78322 | 249937 | 456376 |
| kapılı geçmiş + tahmin kaybı (birincil aday) | 47099 / 56798 / 238450 / 73623 | 264204 | 464163 |
| E, çalışma belleği kapalı (her adım p = 0) | 46897 / 57756 / 236809 / 74564 | 264399 | 464464 |
| E, 64 yuva fiziksel olarak boş | 47920 / 57308 / 228581 / 76916 | 263362 | 472516 |
| E, ikisi de kapalı | 46984 / 56852 / 219160 / 72342 | 254113 | 466582 |
| E, ek yolun V katkısı kapalı | 46955 / 54153 / 226345 / 75037 | 253948 | 451328 |
| A, 64 yuva fiziksel olarak boş | 47514 / 51924 / 211415 / 75211 | 244900 | 455934 |

Kolların yarattığı kriz örnekleri farklıdır; koşullu toparlanma oranı tek başına nedensel yarar göstermez.

## 4 · Öğrenmenin iç ölçüleri


| Akış/kol/dönem | Gradyan | Eski ağ | Yol | Tahmin başlığı | Kırpma ölçeği (gerçek; yalnız eski ağ olsaydı) | Kapı z | Okuma o | Doygun z / o | Yol / temel logit RMS | Dolu yuva | Yazma | Silme | Tazeleme | Etkin yuva |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1/A/1 | 1,05e+00 | 1,05e+00 | — | — | 5,54e-01; 5,54e-01 | — | — | — / — | — / — | 64 | 230 | 230 | 0 | 1,94e+01 |
| 1/A/2 | 1,17e+00 | 1,17e+00 | — | — | 5,19e-01; 5,19e-01 | — | — | — / — | — / — | 64 | 118 | 118 | 0 | 1,95e+01 |
| 1/B/1 | 1,08e+00 | 1,08e+00 | 5,34e-03 | 0 | 5,37e-01; 5,37e-01 | 2,99e-01 | 4,83e-01 | 5,71e-03 / 2,74e-06 | 2,79e-03 / 4,25e+00 | 64 | 230 | 230 | 0 | 1,87e+01 |
| 1/B/2 | 1,01e+00 | 1,01e+00 | 5,37e-03 | 0 | 5,64e-01; 5,64e-01 | 2,96e-01 | 4,81e-01 | 6,64e-03 / 5,48e-06 | 4,64e-03 / 4,17e+00 | 64 | 109 | 109 | 0 | 1,72e+01 |
| 1/C/1 | 1,06e+00 | 1,06e+00 | 3,01e-02 | 2,05e-02 | 5,49e-01; 5,50e-01 | 5,72e-01 | 7,05e-01 | 1,36e-01 / 2,29e-01 | 5,59e-02 / 4,29e+00 | 64 | 222 | 222 | 0 | 1,89e+01 |
| 1/C/2 | 1,01e+00 | 1,01e+00 | 4,82e-02 | 0 | 5,65e-01; 5,67e-01 | 8,25e-01 | 8,97e-01 | 4,42e-01 / 6,74e-01 | 1,38e-01 / 4,15e+00 | 64 | 114 | 114 | 0 | 1,75e+01 |
| 1/D/1 | 1,09e+00 | 1,09e+00 | 1,30e-02 | 0 | 5,35e-01; 5,36e-01 | 3,03e-01 | 4,77e-01 | 3,70e-03 / 2,98e-06 | 9,73e-03 / 4,31e+00 | 64 | 220 | 220 | 0 | 1,95e+01 |
| 1/D/2 | 9,96e-01 | 9,96e-01 | 1,36e-02 | 0 | 5,70e-01; 5,70e-01 | 3,05e-01 | 4,75e-01 | 4,51e-03 / 2,38e-06 | 2,33e-02 / 4,24e+00 | 64 | 121 | 121 | 0 | 1,87e+01 |
| 1/E/1 | 1,03e+00 | 1,03e+00 | 4,07e-02 | 2,62e-02 | 5,58e-01; 5,59e-01 | 3,48e-01 | 7,51e-01 | 1,62e-03 / 3,06e-01 | 5,58e-02 / 4,34e+00 | 64 | 221 | 221 | 0 | 1,87e+01 |
| 1/E/2 | 1,05e+00 | 1,04e+00 | 5,43e-02 | 0 | 5,41e-01; 5,42e-01 | 3,88e-01 | 9,21e-01 | 2,63e-04 / 7,59e-01 | 1,03e-01 / 4,25e+00 | 64 | 113 | 113 | 0 | 1,91e+01 |
| 2/A/1 | 1,07e+00 | 1,07e+00 | — | — | 5,55e-01; 5,55e-01 | — | — | — / — | — / — | 64 | 230 | 230 | 0 | 1,86e+01 |
| 2/A/2 | 1,05e+00 | 1,05e+00 | — | — | 5,65e-01; 5,65e-01 | — | — | — / — | — / — | 64 | 116 | 116 | 0 | 1,81e+01 |
| 2/B/1 | 1,04e+00 | 1,04e+00 | 5,09e-03 | 0 | 5,52e-01; 5,52e-01 | 2,92e-01 | 5,21e-01 | 1,47e-04 / 5,13e-06 | 3,59e-03 / 4,27e+00 | 64 | 235 | 235 | 0 | 1,89e+01 |
| 2/B/2 | 1,06e+00 | 1,06e+00 | 4,88e-03 | 0 | 5,36e-01; 5,36e-01 | 2,90e-01 | 5,21e-01 | 1,92e-04 / 4,29e-06 | 6,24e-03 / 4,09e+00 | 64 | 115 | 115 | 0 | 1,93e+01 |
| 2/C/1 | 1,11e+00 | 1,11e+00 | 3,00e-02 | 1,96e-02 | 5,27e-01; 5,27e-01 | 6,17e-01 | 7,58e-01 | 7,61e-02 / 2,59e-01 | 5,62e-02 / 4,31e+00 | 64 | 233 | 233 | 0 | 1,85e+01 |
| 2/C/2 | 1,16e+00 | 1,16e+00 | 4,97e-02 | 0 | 5,24e-01; 5,25e-01 | 8,80e-01 | 9,45e-01 | 3,56e-01 / 7,21e-01 | 1,56e-01 / 4,21e+00 | 64 | 115 | 115 | 1 | 1,82e+01 |
| 2/D/1 | 1,11e+00 | 1,11e+00 | 1,48e-02 | 0 | 5,33e-01; 5,33e-01 | 2,91e-01 | 5,14e-01 | 1,28e-03 / 2,98e-06 | 9,40e-03 / 4,34e+00 | 64 | 229 | 229 | 0 | 1,87e+01 |
| 2/D/2 | 9,51e-01 | 9,51e-01 | 1,46e-02 | 0 | 5,91e-01; 5,91e-01 | 2,90e-01 | 5,03e-01 | 1,36e-03 / 8,11e-06 | 1,63e-02 / 4,31e+00 | 64 | 119 | 119 | 0 | 1,83e+01 |
| 2/E/1 | 1,07e+00 | 1,07e+00 | 4,44e-02 | 2,68e-02 | 5,39e-01; 5,41e-01 | 3,28e-01 | 8,13e-01 | 1,30e-03 / 3,49e-01 | 6,81e-02 / 4,35e+00 | 64 | 228 | 228 | 0 | 1,87e+01 |
| 2/E/2 | 1,13e+00 | 1,12e+00 | 5,63e-02 | 0 | 5,19e-01; 5,21e-01 | 3,66e-01 | 9,62e-01 | 2,31e-04 / 8,27e-01 | 1,53e-01 / 4,36e+00 | 64 | 116 | 116 | 0 | 1,88e+01 |
| 3/A/1 | 1,20e+00 | 1,20e+00 | — | — | 4,98e-01; 4,98e-01 | — | — | — / — | — / — | 64 | 226 | 226 | 0 | 1,94e+01 |
| 3/A/2 | 1,14e+00 | 1,14e+00 | — | — | 5,22e-01; 5,22e-01 | — | — | — / — | — / — | 64 | 101 | 101 | 0 | 1,97e+01 |
| 3/B/1 | 1,02e+00 | 1,02e+00 | 5,29e-03 | 0 | 5,56e-01; 5,56e-01 | 2,78e-01 | 5,01e-01 | 2,13e-03 / 3,54e-05 | 3,45e-03 / 4,34e+00 | 64 | 230 | 230 | 0 | 1,81e+01 |
| 3/B/2 | 9,37e-01 | 9,37e-01 | 4,83e-03 | 0 | 5,98e-01; 5,98e-01 | 2,68e-01 | 4,95e-01 | 2,25e-03 / 4,94e-05 | 4,14e-03 / 4,20e+00 | 64 | 110 | 110 | 0 | 1,71e+01 |
| 3/C/1 | 1,16e+00 | 1,16e+00 | 3,01e-02 | 2,01e-02 | 5,14e-01; 5,14e-01 | 5,75e-01 | 7,18e-01 | 1,01e-01 / 2,41e-01 | 4,95e-02 / 4,31e+00 | 64 | 224 | 224 | 0 | 1,83e+01 |
| 3/C/2 | 1,21e+00 | 1,20e+00 | 4,72e-02 | 0 | 4,96e-01; 4,97e-01 | 8,29e-01 | 8,86e-01 | 4,20e-01 / 6,97e-01 | 1,17e-01 / 4,27e+00 | 64 | 107 | 107 | 0 | 1,69e+01 |
| 3/D/1 | 1,08e+00 | 1,08e+00 | 1,66e-02 | 0 | 5,44e-01; 5,44e-01 | 2,87e-01 | 4,94e-01 | 1,94e-03 / 3,83e-05 | 1,94e-02 / 4,30e+00 | 64 | 236 | 236 | 0 | 1,84e+01 |
| 3/D/2 | 1,07e+00 | 1,07e+00 | 1,43e-02 | 0 | 5,32e-01; 5,32e-01 | 2,84e-01 | 4,74e-01 | 1,55e-03 / 6,91e-05 | 1,61e-02 / 4,29e+00 | 64 | 115 | 115 | 0 | 1,75e+01 |
| 3/E/1 | 1,07e+00 | 1,07e+00 | 4,42e-02 | 2,71e-02 | 5,46e-01; 5,48e-01 | 3,32e-01 | 7,80e-01 | 5,90e-04 / 3,47e-01 | 7,86e-02 / 4,28e+00 | 64 | 227 | 227 | 0 | 1,89e+01 |
| 3/E/2 | 1,12e+00 | 1,12e+00 | 5,19e-02 | 0 | 5,24e-01; 5,25e-01 | 3,73e-01 | 9,18e-01 | 4,39e-05 / 7,80e-01 | 8,95e-02 / 4,26e+00 | 64 | 109 | 109 | 0 | 1,86e+01 |
| 4/A/1 | 1,09e+00 | 1,09e+00 | — | — | 5,45e-01; 5,45e-01 | — | — | — / — | — / — | 64 | 220 | 220 | 0 | 1,90e+01 |
| 4/A/2 | 1,12e+00 | 1,12e+00 | — | — | 5,21e-01; 5,21e-01 | — | — | — / — | — / — | 64 | 117 | 117 | 0 | 1,82e+01 |
| 4/B/1 | 1,07e+00 | 1,07e+00 | 5,91e-03 | 0 | 5,43e-01; 5,43e-01 | 3,28e-01 | 4,69e-01 | 1,32e-04 / 3,58e-07 | 3,22e-03 / 4,31e+00 | 64 | 232 | 232 | 0 | 1,83e+01 |
| 4/B/2 | 1,09e+00 | 1,09e+00 | 5,56e-03 | 0 | 5,36e-01; 5,36e-01 | 3,22e-01 | 4,59e-01 | 1,41e-04 / 9,54e-07 | 4,24e-03 / 4,15e+00 | 64 | 108 | 108 | 0 | 1,78e+01 |
| 4/C/1 | 1,12e+00 | 1,12e+00 | 3,01e-02 | 2,03e-02 | 5,38e-01; 5,39e-01 | 6,26e-01 | 7,29e-01 | 1,08e-01 / 2,17e-01 | 4,69e-02 / 4,33e+00 | 64 | 226 | 226 | 0 | 1,92e+01 |
| 4/C/2 | 1,05e+00 | 1,05e+00 | 5,00e-02 | 0 | 5,62e-01; 5,64e-01 | 8,97e-01 | 9,46e-01 | 4,52e-01 / 7,18e-01 | 1,28e-01 / 4,12e+00 | 64 | 114 | 114 | 0 | 1,91e+01 |
| 4/D/1 | 1,04e+00 | 1,04e+00 | 1,52e-02 | 0 | 5,55e-01; 5,55e-01 | 3,12e-01 | 4,63e-01 | 7,33e-04 / 9,54e-07 | 1,19e-02 / 4,38e+00 | 64 | 233 | 233 | 0 | 1,92e+01 |
| 4/D/2 | 9,98e-01 | 9,98e-01 | 1,44e-02 | 0 | 5,70e-01; 5,70e-01 | 3,16e-01 | 4,52e-01 | 5,71e-04 / 0 | 1,88e-02 / 4,29e+00 | 64 | 106 | 106 | 0 | 1,84e+01 |
| 4/E/1 | 1,12e+00 | 1,12e+00 | 4,22e-02 | 2,77e-02 | 5,17e-01; 5,18e-01 | 3,32e-01 | 7,68e-01 | 1,27e-03 / 2,98e-01 | 8,95e-02 / 4,26e+00 | 64 | 231 | 231 | 0 | 1,86e+01 |
| 4/E/2 | 1,09e+00 | 1,09e+00 | 5,73e-02 | 0 | 5,27e-01; 5,28e-01 | 3,67e-01 | 9,51e-01 | 5,97e-04 / 7,85e-01 | 1,32e-01 / 4,09e+00 | 64 | 107 | 107 | 0 | 1,82e+01 |


| Akış/kol | Ufuk | Durum hedefi | Ölüm hedefi | Ölüm | Bilinmeyen | Boş terim | Kare hata ilk → son | BCE ilk → son |
|---|---|---|---|---|---|---|---|---|
| 1/B/1 | 8 | 243716 | 247951 | 4235 | 14193 | 0 | 4,29e-03 → 7,34e-03 | 6,87e-01 → 6,90e-01 |
| 1/B/1 | 32 | 185577 | 200904 | 15327 | 61240 | 0 | 1,66e-02 → 2,88e-02 | 6,97e-01 → 6,98e-01 |
| 1/C/1 | 8 | 243435 | 247925 | 4490 | 14219 | 0 | 4,22e-03 → 6,95e-03 | 6,85e-01 → 1,54e-01 |
| 1/C/1 | 32 | 184578 | 201069 | 16491 | 61075 | 0 | 1,63e-02 → 2,59e-02 | 6,96e-01 → 3,18e-01 |
| 1/D/1 | 8 | 243363 | 247907 | 4544 | 14237 | 0 | 5,03e-03 → 6,97e-03 | 6,81e-01 → 6,86e-01 |
| 1/D/1 | 32 | 184401 | 200831 | 16430 | 61313 | 0 | 1,80e-02 → 2,64e-02 | 7,06e-01 → 7,05e-01 |
| 1/E/1 | 8 | 243519 | 247933 | 4414 | 14211 | 0 | 4,82e-03 → 7,12e-03 | 6,75e-01 → 1,33e-01 |
| 1/E/1 | 32 | 184668 | 200609 | 15941 | 61535 | 0 | 1,72e-02 → 2,57e-02 | 7,00e-01 → 2,59e-01 |
| 2/B/1 | 8 | 243684 | 247952 | 4268 | 14192 | 0 | 4,49e-03 → 7,02e-03 | 6,95e-01 → 6,94e-01 |
| 2/B/1 | 32 | 185743 | 200940 | 15197 | 61204 | 0 | 1,74e-02 → 2,88e-02 | 6,89e-01 → 6,90e-01 |
| 2/C/1 | 8 | 243379 | 247893 | 4514 | 14251 | 0 | 4,46e-03 → 6,46e-03 | 6,93e-01 → 1,40e-01 |
| 2/C/1 | 32 | 184606 | 200702 | 16096 | 61442 | 0 | 1,71e-02 → 2,49e-02 | 6,87e-01 → 2,84e-01 |
| 2/D/1 | 8 | 243453 | 247934 | 4481 | 14210 | 0 | 4,82e-03 → 6,81e-03 | 6,93e-01 → 6,91e-01 |
| 2/D/1 | 32 | 184712 | 200827 | 16115 | 61317 | 0 | 1,83e-02 → 3,04e-02 | 6,79e-01 → 6,84e-01 |
| 2/E/1 | 8 | 243448 | 247966 | 4518 | 14178 | 0 | 4,69e-03 → 6,67e-03 | 6,87e-01 → 1,45e-01 |
| 2/E/1 | 32 | 184770 | 201126 | 16356 | 61018 | 0 | 1,76e-02 → 2,56e-02 | 6,73e-01 → 2,81e-01 |
| 3/B/1 | 8 | 243376 | 247943 | 4567 | 14201 | 0 | 4,79e-03 → 7,79e-03 | 6,95e-01 → 6,94e-01 |
| 3/B/1 | 32 | 184435 | 201222 | 16787 | 60922 | 0 | 1,75e-02 → 3,06e-02 | 6,93e-01 → 6,94e-01 |
| 3/C/1 | 8 | 243387 | 247925 | 4538 | 14219 | 0 | 4,73e-03 → 5,94e-03 | 6,93e-01 → 1,43e-01 |
| 3/C/1 | 32 | 184430 | 200902 | 16472 | 61242 | 0 | 1,73e-02 → 2,34e-02 | 6,92e-01 → 2,36e-01 |
| 3/D/1 | 8 | 243261 | 247942 | 4681 | 14202 | 0 | 6,24e-03 → 8,62e-03 | 6,97e-01 → 7,02e-01 |
| 3/D/1 | 32 | 184002 | 200874 | 16872 | 61270 | 0 | 1,66e-02 → 2,71e-02 | 6,95e-01 → 6,94e-01 |
| 3/E/1 | 8 | 243284 | 247911 | 4627 | 14233 | 0 | 5,92e-03 → 6,70e-03 | 6,91e-01 → 1,62e-01 |
| 3/E/1 | 32 | 184212 | 201111 | 16899 | 61033 | 0 | 1,62e-02 → 2,96e-02 | 6,90e-01 → 3,44e-01 |
| 4/B/1 | 8 | 243566 | 247943 | 4377 | 14201 | 0 | 5,12e-03 → 7,53e-03 | 6,97e-01 → 6,97e-01 |
| 4/B/1 | 32 | 185056 | 200913 | 15857 | 61231 | 0 | 1,99e-02 → 2,97e-02 | 6,91e-01 → 6,89e-01 |
| 4/C/1 | 8 | 243563 | 247889 | 4326 | 14255 | 0 | 5,06e-03 → 6,19e-03 | 6,95e-01 → 1,65e-01 |
| 4/C/1 | 32 | 185015 | 200439 | 15424 | 61705 | 0 | 1,97e-02 → 2,27e-02 | 6,89e-01 → 3,27e-01 |
| 4/D/1 | 8 | 243353 | 247933 | 4580 | 14211 | 0 | 6,07e-03 → 7,41e-03 | 7,02e-01 → 6,98e-01 |
| 4/D/1 | 32 | 184461 | 201171 | 16710 | 60973 | 0 | 2,00e-02 → 2,68e-02 | 6,85e-01 → 6,83e-01 |
| 4/E/1 | 8 | 243499 | 247886 | 4387 | 14258 | 0 | 5,78e-03 → 7,17e-03 | 6,96e-01 → 1,56e-01 |
| 4/E/1 | 32 | 184612 | 200532 | 15920 | 61612 | 0 | 1,94e-02 → 2,75e-02 | 6,80e-01 → 3,12e-01 |

A'nın dizi minibatch'i ile 3. dersin satır karıştıran PPO'su, aynı başlangıçtan bir güncelleme sonra: güncelleme normları 1,59e-01 ve 1,74e-01, farkları 3,34e-02, kosinüs 0,984, karar KL 2,40e-04.

## 5 · Bütçe, denetim ve sınırlar

Öğrenci geçişi 7.864.320 · Aşama I PPO geçişi 925.696 · dal simülasyonu 242.640 · test adımı 5.697.400. Dal ve test adımları öğrenci geçişi değildir.

Teknik denetimler: kaynak_tekrari ✓ · dunya_cakismasi_yok ✓ · dunya_sayisi ✓ · akis_ici_ortak_baslangic ✓ · akislar_ayri ✓ · donemler_bagli ✓ · guncelleme_ve_gecis ✓ · adam_sayaclari ✓ · dizi_denkligi ✓ · mimari ✓ · gecmissiz_kollar_yalitik ✓ · temiz_surec ✓ · tani_ornek ✓ · tani_ayni_hedefler ✓ · tani_ana_donus ✓.

Ortam: aygit Tesla T4, craftax 1.7.0, flax 0.11.2, jax 0.11.1, jaxlib 0.11.1, numpy 2.4.6, python 3.13.18. VRAM en çok 0.52 GB, ana bellek en çok 4.0 GB, oturum 1. Süre (sn): dunyalar 11, egitim 658, ic 0, p1 217, p2 919, tani 115, tekrar 13, temiz 30.

Resmî kümelerde 3. ders: eski: ödül 17,54 (kayıt 17,54), yaşam 505,3 (505,3), birebir aynı dünya 64 · yeni: ödül 17,30 (kayıt 17,30), yaşam 493,6 (493,6), birebir aynı dünya 64.

- 4F ile 4E arasında birden çok fark var; 4F−4E tarihsel farkına nedensellik yüklenmez.
- Tahmin, izlenen politikanın geleceğidir; seçilmemiş eylemlerin geleceği değildir.
- Kapılı yol, tahmin hedefleri ve ihtiyaç ölçüsü araştırmacı tasarımıdır. Bilinç, içgüdü veya beyin eşdeğerliği iddiası yoktur.
- Bağımsız bir unutma kapısı yoktur: yazma ile tutma tek kapıya bağlıdır.
- Pilot bütçesi kalıcı bir kapasite sınırı değildir.
