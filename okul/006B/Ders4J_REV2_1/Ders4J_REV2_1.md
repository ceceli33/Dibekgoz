# Dibekgoz 006B · Ders 4J_REV2_1 · Neye ihtiyacı olduğunu öğrenci bulabilir mi?

Kip: pilot · kod 006B-Ders4J_REV2_1-1.1 (19f6ec0b0e8c0466) · 2 akış · akış ve ortam başına 1024 eşli dünya · ölçüm noktaları [384, 448, 512] ortalaması

## 1 · Karar

**ÖZ BÜYÜME: OLUMLU · F'ye göre sınırlar içinde · düşen beceri var** (yön (pilot))

| İddia | Kıyas | Sonuç | A yaşam farkı, akış akış | A dünya %95 | B yaşam farkı, akış akış | B dünya %95 |
|---|---|---|---|---|---|---|
| ihtiyaç payı ve iki tür yaşamla öğrenmek, donmuş öğrenciden uzun yaşatır | U−F | OLUMLU YÖN | 117,4 / 127,7 | 108,4 … 136,7 | 131,8 / 130,2 | 117,8 … 144,2 |
| hatırlanan su yeri, aynı eğitimde yaşamı uzatır | S−U | OLUMLU YÖN | 88,6 / 108,5 | 84,2 … 112,9 | 74,7 / 122,3 | 84,3 … 112,7 |
| öğrencinin kendi büyüme kararı, yapısı değişmeyen eşinden iyidir | O−U | OLUMLU YÖN | 50,8 / 99,9 | 61,2 … 89,4 | 59,6 / 116,5 | 74,1 … 102,0 |
| kazanç kararın içeriğinden gelir; aynı takvimde yanlış kanal aynı işi görmez | O−E | OLUMLU YÖN | 19,2 / 97,8 | 44,3 … 72,6 | 38,2 / 120,0 | 64,8 … 93,3 |

| F'ye göre zarar | odul_A | yasam_A | yasam_B | toparlanma_B |
|---|---|---|---|---|
| U | sınır içinde | sınır içinde | sınır içinde | sınır içinde |
| S | sınır içinde | sınır içinde | sınır içinde | sınır içinde |
| O | sınır içinde | sınır içinde | sınır içinde | sınır içinde |

Düşen beceriler (F'de ≥ %20, en az 5 puan): A/U: yok · A/S: yok · A/O: demir kazma · A/E: demir kazma · B/U: yok · B/S: yok · B/O: yok · B/E: yok.

Öz büyümede ilk kopan halka: yok.

## 2 · Öğrencinin kendi kararları (O)

| Akış | Güncelleme | Karar | Kanal | z | Sonuç |
|---|---|---|---|---|---|
| 1 | 16 | teşhis | su | 5,0 | dene |
| 1 | 144 | sınav | su | 5,4 | tut (504 / 471 adım) |
| 1 | 175 | teşhis | ağaç | -0,3 | bekle |
| 1 | 206 | teşhis | çimen | 0,6 | bekle |
| 1 | 237 | teşhis | çimen | 3,0 | dene |
| 1 | 365 | sınav | çimen | -0,7 | geri al (600 / 600 adım) |
| 2 | 16 | teşhis | su | 4,5 | dene |
| 2 | 144 | sınav | su | 2,7 | uzat (509 / 488 adım) |
| 2 | 208 | sınav | su | 4,5 | tut (555 / 521 adım) |
| 2 | 239 | teşhis | çimen | -0,3 | bekle |
| 2 | 270 | teşhis | taş | 0,2 | bekle |
| 2 | 301 | teşhis | çimen | 0,6 | bekle |
| 2 | 332 | teşhis | çimen | 0,1 | bekle |
| 2 | 363 | teşhis | elmas | -0,3 | bekle |

| Kol | Yapısal işlemler | Son yapı | Öğrenen sayı |
|---|---|---|---|
| U | yok · yok | kanalsız · kanalsız | 97618 · 97618 |
| S | 0: aç su · 0: aç su | su · su | 106194 · 106194 |
| O | 16: aç su, 144: tut su, 237: aç çimen, 365: geri al çimen · 16: aç su, 208: tut su | su · su | 106194 · 106194 |
| E | 16: aç masa, 144: tut masa, 237: aç taş, 365: geri al taş · 16: aç olgun bitki, 208: tut olgun bitki | masa · olgun bitki | 106194 · 106194 |

Teşhis biçimi, kanal listesi ve eşikler elle yazıldı. Öğrencinin verdiği karar: hangi kanal, hangi güncellemede, tut ya da geri al. İhtiyaç payını, ufku ve doğum karmasını araştırmacı seçti.

## 3 · Ölçüler

| A · normal Craftax Classic | F | U | S | O | E | Okapali | Okarisik |
|---|---|---|---|---|---|---|---|
| yaşam (adım) | 445,4 | 567,9 | 666,5 | 643,2 | 584,8 | 554,9 | 560,2 |
| oyun ödülü | 17,42 | 17,37 | 17,51 | 17,41 | 17,40 | 17,37 | 17,38 |
| indirimli ödül (0,99) | 9,77 | 9,57 | 9,56 | 9,53 | 9,59 | 9,57 | 9,54 |
| ortalama en düşük ihtiyaç | 0,41 | 0,45 | 0,48 | 0,48 | 0,46 | 0,45 | 0,45 |
| su içme | 6,61 | 12,47 | 16,82 | 15,84 | 13,05 | 11,69 | 11,91 |
| 128 adımda toparlanma (%) | 100,0 | 100,0 | 100,0 | 100,0 | 100,0 | 100,0 | 100,0 |
| 128 adımda ilk içiş (%) | 64,5 | 66,3 | 67,9 | 69,2 | 67,0 | 61,4 | 61,9 |
| susuz geçen adım (%) | 16,2 | 10,8 | 7,3 | 7,5 | 10,6 | 12,2 | 11,8 |
| susuzken ölüm (%) | 59,9 | 42,6 | 26,7 | 29,0 | 41,1 | 46,2 | 45,7 |

| A · fark | Yaşam | akış akış | akış + dünya %95 | t (akış) | Ödül | Ödül akış + dünya %95 |
|---|---|---|---|---|---|---|
| U−F | 122,5 | 117,4 / 127,7 | 106,4 … 137,8 | — | -0,04 | -0,15 … 0,07 |
| S−U | 98,6 | 88,6 / 108,5 | 78,9 … 118,2 | — | 0,14 | -0,01 … 0,28 |
| O−U | 75,3 | 50,8 / 99,9 | 41,7 … 108,8 | — | 0,04 | -0,08 … 0,17 |
| O−E | 58,5 | 19,2 / 97,8 | 10,2 … 107,3 | — | 0,01 | -0,16 … 0,19 |
| S−F | 221,1 | 206,0 / 236,2 | 195,8 … 246,0 | — | 0,09 | -0,02 … 0,20 |
| O−F | 197,9 | 168,1 / 227,6 | 157,8 … 236,8 | — | -0,00 | -0,10 … 0,10 |
| E−F | 139,4 | 148,9 / 129,8 | 120,2 … 159,3 | — | -0,02 | -0,17 … 0,14 |
| O−S | -23,2 | -37,9 / -8,6 | -47,9 … 1,5 | — | -0,09 | -0,17 … -0,02 |
| E−U | 16,8 | 31,5 / 2,1 | -6,3 … 40,6 | — | 0,03 | -0,07 … 0,13 |
| O−Okapali | 88,4 | 77,1 / 99,7 | 68,5 … 108,6 | — | 0,05 | -0,02 … 0,11 |
| O−Okarisik | 83,0 | 67,7 / 98,3 | 59,4 … 107,5 | — | 0,03 | -0,04 … 0,10 |

| B · her bölüm su 3 ile başlar | F | U | S | O | E | Okapali | Okarisik |
|---|---|---|---|---|---|---|---|
| yaşam (adım) | 386,1 | 517,1 | 615,6 | 605,1 | 526,1 | 520,1 | 512,4 |
| oyun ödülü | 16,23 | 16,76 | 16,89 | 16,87 | 16,73 | 16,75 | 16,70 |
| indirimli ödül (0,99) | 8,35 | 9,06 | 9,03 | 8,97 | 9,04 | 9,06 | 9,00 |
| ortalama en düşük ihtiyaç | 0,26 | 0,34 | 0,38 | 0,37 | 0,34 | 0,33 | 0,33 |
| su içme | 9,42 | 15,54 | 19,81 | 19,28 | 15,78 | 15,24 | 15,02 |
| 128 adımda toparlanma (%) | 76,6 | 82,5 | 84,4 | 84,2 | 81,2 | 80,6 | 80,8 |
| 128 adımda ilk içiş (%) | 79,9 | 83,6 | 85,4 | 85,4 | 82,2 | 81,9 | 82,0 |
| susuz geçen adım (%) | 25,3 | 18,0 | 13,9 | 13,9 | 18,4 | 19,6 | 19,7 |
| susuzken ölüm (%) | 63,2 | 45,8 | 31,0 | 32,2 | 45,2 | 48,0 | 48,5 |

| B · fark | Yaşam | akış akış | akış + dünya %95 | t (akış) | Ödül | Ödül akış + dünya %95 | Toparlanma | Toparlanma %95 |
|---|---|---|---|---|---|---|---|---|
| U−F | 131,0 | 131,8 / 130,2 | 117,7 … 144,2 | — | 0,53 | 0,33 … 0,74 | 5,9 | 4,3 … 7,6 |
| S−U | 98,5 | 74,7 / 122,3 | 66,2 … 132,0 | — | 0,13 | -0,01 … 0,27 | 1,9 | 0,8 … 3,0 |
| O−U | 88,0 | 59,6 / 116,5 | 50,9 … 125,5 | — | 0,11 | 0,01 … 0,21 | 1,7 | 0,5 … 2,9 |
| O−E | 79,1 | 38,2 / 120,0 | 29,0 … 129,1 | — | 0,14 | -0,04 … 0,33 | 2,9 | 0,1 … 5,8 |
| S−F | 229,5 | 206,5 / 252,5 | 196,9 … 262,6 | — | 0,66 | 0,53 … 0,80 | 7,9 | 6,2 … 9,6 |
| O−F | 219,1 | 191,4 / 246,7 | 181,8 … 256,9 | — | 0,64 | 0,47 … 0,81 | 7,6 | 5,9 … 9,3 |
| E−F | 140,0 | 153,3 / 126,7 | 118,2 … 162,3 | — | 0,50 | 0,21 … 0,80 | 4,7 | 1,7 … 7,6 |
| O−S | -10,4 | -15,1 / -5,8 | -26,8 … 6,5 | — | -0,02 | -0,12 … 0,08 | -0,3 | -1,3 … 0,7 |
| E−U | 9,0 | 21,5 / -3,5 | -11,4 … 29,8 | — | -0,03 | -0,17 … 0,11 | -1,3 | -3,8 … 1,2 |
| O−Okapali | 85,0 | 67,8 / 102,3 | 58,7 … 111,9 | — | 0,12 | 0,03 … 0,21 | 3,6 | 2,3 … 4,9 |
| O−Okarisik | 92,7 | 77,3 / 108,1 | 68,3 … 117,4 | — | 0,17 | 0,08 … 0,26 | 3,4 | 2,0 … 4,9 |

2 akışla akışlar arası belirsizlik güvenle hesaplanamaz. Aynı öğrenciden türeyen dünyalar bağımsız eğitim kökeni değildir.

Okapali: O'nun son ağı, açık kanalları kapatılarak. Okarisik: aynı ağ, başka dünyanın hatırasıyla. İkisi de yeniden eğitilmedi; ağın kanala ne kadar yaslandığını gösterir, kanalın eğitim boyunca sağladığı faydayı O−U gösterir.

## 4 · Öğrenme eğrisi (F'den fark, akış ortalaması)

| A · yaşam (adım) | 256 | 384 | 448 | 512 |
|---|---|---|---|---|
| U | 109,2 | 129,8 | 103,2 | 134,6 |
| S | 153,3 | 210,5 | 211,4 | 241,4 |
| O | 145,1 | 170,1 | 208,3 | 215,2 |
| E | 97,3 | 135,8 | 130,4 | 151,9 |

| A · oyun ödülü | 256 | 384 | 448 | 512 |
|---|---|---|---|---|
| U | -0,01 | -0,11 | -0,03 | 0,02 |
| S | -0,08 | 0,06 | 0,19 | 0,02 |
| O | -0,07 | -0,05 | -0,09 | 0,14 |
| E | -0,05 | 0,03 | -0,11 | 0,04 |

| B · yaşam (adım) | 256 | 384 | 448 | 512 |
|---|---|---|---|---|
| U | 123,1 | 116,9 | 134,2 | 141,9 |
| S | 158,2 | 223,0 | 225,3 | 240,2 |
| O | 152,4 | 200,9 | 241,6 | 214,7 |
| E | 116,3 | 145,3 | 129,6 | 145,1 |

| B · 128 adımda toparlanma (%) | 256 | 384 | 448 | 512 |
|---|---|---|---|---|
| U | 6,4 | 7,8 | 6,1 | 4,0 |
| S | 6,0 | 8,2 | 7,0 | 8,5 |
| O | 7,4 | 7,0 | 9,0 | 6,8 |
| E | 5,3 | 4,7 | 3,9 | 5,5 |

| A · beceri (%) | F | U | S | O | E |
|---|---|---|---|---|---|
| odun toplama | 100,0 | 100,0 | 100,0 | 100,0 | 100,0 |
| masa kurma | 99,9 | 99,7 | 99,7 | 99,8 | 99,7 |
| inek yeme | 95,8 | 96,9 | 97,8 | 97,6 | 97,2 |
| fidan toplama | 99,5 | 98,4 | 97,9 | 98,0 | 98,7 |
| su içme | 87,5 | 90,6 | 92,0 | 91,6 | 90,1 |
| tahta kazma | 99,8 | 99,6 | 99,7 | 99,7 | 99,7 |
| tahta kılıç | 98,9 | 97,9 | 98,4 | 98,7 | 98,1 |
| fidan dikme | 99,5 | 98,4 | 97,7 | 98,0 | 98,6 |
| zombi yenme | 97,7 | 97,6 | 97,5 | 97,7 | 97,3 |
| taş toplama | 99,3 | 99,1 | 99,3 | 99,2 | 99,2 |
| taş koyma | 98,7 | 98,6 | 98,9 | 98,7 | 98,7 |
| bitki yeme | 1,2 | 2,4 | 4,9 | 4,5 | 2,6 |
| iskelet yenme | 81,5 | 81,1 | 82,8 | 82,8 | 82,1 |
| taş kazma | 97,4 | 96,0 | 96,2 | 95,6 | 96,7 |
| taş kılıç | 94,8 | 93,0 | 93,1 | 92,8 | 92,8 |
| uyanma | 88,8 | 94,9 | 96,1 | 96,4 | 94,9 |
| fırın kurma | 98,4 | 97,8 | 97,3 | 97,6 | 97,9 |
| kömür toplama | 92,0 | 89,7 | 90,1 | 89,1 | 90,3 |
| demir toplama | 86,0 | 83,4 | 85,0 | 83,3 | 84,2 |
| elmas toplama | 0,3 | 0,8 | 0,7 | 0,8 | 0,9 |
| demir kazma | 58,3 | 53,6 | 55,3 | 50,2 | 52,4 |
| demir kılıç | 56,2 | 56,9 | 58,7 | 57,9 | 56,8 |

## 5 · B'de aynı dünyada kim toparlandı? (512. güncelleme, akış akış)

| Kol | İkisi de | Yalnız F | Yalnız kol | Hiçbiri |
|---|---|---|---|---|
| U | 675 / 719 | 100 / 74 | 128 / 127 | 121 / 104 |
| S | 717 / 736 | 58 / 57 | 147 / 142 | 102 / 89 |
| O | 683 / 749 | 92 / 44 | 136 / 139 | 113 / 92 |
| E | 709 / 721 | 66 / 72 | 130 / 120 | 119 / 111 |

| B · bölüm sayıları | F | U | S | O | E |
|---|---|---|---|---|---|
| bölüm | 2048 | 2048 | 2048 | 2048 | 2048 |
| içen | 1749 | 1794 | 1844 | 1846 | 1821 |
| hiç içmeyen | 299 | 254 | 204 | 202 | 227 |
| içip toparlanan | 1682 | 1786 | 1834 | 1834 | 1813 |
| içip toparlanamayan | 67 | 8 | 10 | 12 | 8 |
| yeniden krize giren | 1595 | 1506 | 1549 | 1610 | 1562 |
| 64 adımda yeniden krize giren | 303 | 89 | 82 | 127 | 127 |
| ölüm | 2041 | 2021 | 1996 | 2001 | 2019 |
| oyun süresi doldu | 0 | 0 | 0 | 0 | 0 |
| ölçüm sınırında yaşıyor | 7 | 27 | 52 | 47 | 29 |
| susuzken ölüm | 1294 | 899 | 622 | 658 | 895 |
| lavda ölüm | 50 | 56 | 66 | 37 | 54 |

| A · bölüm sayıları | F | U | S | O | E |
|---|---|---|---|---|---|
| bölüm | 2048 | 2048 | 2048 | 2048 | 2048 |
| içen | 1768 | 1839 | 1864 | 1851 | 1830 |
| hiç içmeyen | 280 | 209 | 184 | 197 | 218 |
| içip toparlanan | 1768 | 1839 | 1864 | 1851 | 1830 |
| içip toparlanamayan | 0 | 0 | 0 | 0 | 0 |
| yeniden krize giren | 1969 | 1857 | 1800 | 1870 | 1862 |
| 64 adımda yeniden krize giren | 0 | 0 | 0 | 0 | 0 |
| ölüm | 2043 | 2022 | 1990 | 2003 | 2015 |
| oyun süresi doldu | 0 | 0 | 0 | 0 | 0 |
| ölçüm sınırında yaşıyor | 5 | 26 | 58 | 45 | 33 |
| susuzken ölüm | 1226 | 841 | 556 | 587 | 838 |
| lavda ölüm | 46 | 42 | 60 | 44 | 59 |

## 6 · Bütçe ve denetim

| Kol | Eğitim geçişi | Sınav geçişi | Eğitim dk | Teşhis sn | Denemede kanalsız başlayan yaşam (güncelleme sonu sayımı) | Ortalama KL | Son entropi |
|---|---|---|---|---|---|---|---|
| U | 8388608 | 0 | 9.3 | 0.0 | 0 | 1,38e-03 | 1,20 / 1,20 |
| S | 8388608 | 0 | 9.4 | 0.0 | 0 | 1,53e-03 | 1,29 / 1,26 |
| O | 8388608 | 17399543 | 9.5 | 41.2 | 14619 | 1,49e-03 | 1,19 / 1,18 |
| E | 8388608 | 0 | 9.3 | 0.0 | 14078 | 1,42e-03 | 1,20 / 1,23 |

- Eğitim 33554432, öğrencinin öz sınavları 17399543, ölçüm 52906772 geçiş. Sınav geçişleri eğitime girmez; O'nun çevre bütçesi bu kadar fazladır.
- 12544 başlangıç haritasında çakışma yok. Ön kontrolde 10 çekirdek sınaması geçti.
- 3. ders resmî dünyaları: eski 64/64 aynı · yeni 64/64 aynı. Ekleri kapalı güncelleme özgün çekirdekle aynı (en büyük fark 1,79e-07).
- Akışlar aynı öğrenciden türedi. B yapay bir başlangıçtır. Ana öğrenci değişmedi; aktarım yoktur.

Ortam: arka_uc gpu, aygit Tesla T4, craftax 1.7.0, cuda PJRT C API cuda 13000, flax 0.11.2, jax 0.11.1, jaxlib 0.11.1, numpy 2.4.6, python 3.13.18.
