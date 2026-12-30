# Dibekgoz · AVUL 0.005 REV10

**AkbasCore AI · Bağlarca 0.001 · 30 Aralık 2026**

[![Colab’da aç](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/ceceli33/Dibekgoz/blob/main/avul/0.005/AVUL_0005_REV10.ipynb)

[Deney planı](PLAN.md) · [20 sınav](ALANLAR.csv) · [11 karşılaştırma kolu](ANA_SONUCLAR.csv) · [100 adım](kayit/turlar.json) · [Denetimler](#denetimler) · [Önceki aşama](../0.004/) · [Lisans](../../LICENSE.md)

**Bir ağ hangi bağlantıları kullanacağını kendi deneyimlerinden seçebilir mi?** Öğrenci eğitim sırasında bir gözlemi gizliyor ve farklı yollarla tahmin ediyor. Benzer hata yapan yollar arasından daha az yer kaplayanı seçiyor. Son bir iç kontrolde ek yollar zararlı görünürse onları kapatıyor. Sınav başlayınca seçimler sabit kalıyor.

Ana deneyde **84 ağın tamamı, iki havuzda da 20 alanı geçti**. Ek iki havuzda da aynı 84 ağ geçti. Ana sınavdaki her sorunun doğru yanıtlandığı anlamına gelmez. İkili karşılaştırma aynı sorularda 4.552 daha fazla doğru verdi. Genel üstünlük ölçütü karşılanmadı.

| REV10 ana yöntem | Geçen ağ | Yeni on alanda doğru | Doğruluk |
|---|---:|---:|---:|
| Birincil A ve B | 84/84 | 401.453 / 430.080 | %93,34 |
| Ek C ve D | 84/84 | 402.530 / 430.080 | %93,59 |
| Dört yeni havuz birlikte | 84/84 | 803.983 / 860.160 | %93,47 |
| Önceki 0.005 sorularında geriye dönük denetim | 83/84 | 796.783 / 860.160 | %92,63 |

İlk on alanın ayrı tutulmuş 0.004 REV2 kolu 61.440 kararın tamamını yeniden üretti. Bunların 58.851'i doğru, 2.589'u yanlıştı. Bağlarca'da bir paket 28 bayttır. Görüntü 85, ses 33 paket kullanır.

## Aynı sorunun yanıtı neden değişiyor?

Aşağıdaki örnek yöntemi anlatmak için üretildi. Sınav sonucuna dahil edilmedi. Öğrenci aynı miktarları gösteren resim veya seslerle iki farklı ilişki gözlemler. Sayılar yalnızca okuyucu için yazılmıştır.

| Girdi | Birinci bağlam | İkinci bağlam |
|---|---:|---:|
| 2, 5, 6 | 9 | 1 |
| 4, 2, 7 | 9 | 1 |
| 4, 8, 3 | 7 | 9 |
| **Sorgu 5, 4, 2** | **3** | **7** |

İlk bağlamda ilk iki miktarın mutlak farkına üçüncüsü eklenir. İkincisinde ilk iki miktarın toplamıyla üçüncüsünün mutlak farkı alınır. Sorgu aynı kalır. Öğrenci önceki örnekleri ya da doğru geçmişi çağıran duyusal ipucunu kullanarak bir yön tahmin eder. Dört seçenek ve doğru yanıt yalnızca dış puanlayıcıdadır.

## Nasıl çalıştırılır?

**Colab** düğmesini açın, CPU çalışma zamanı seçin ve tek kod hücresini çalıştırın. Defter kaynak kodunu sabit bir Git sürümünden alır. Kişisel depolama alanına bağlanmaz. İlk indirmeden sonra ağ erişimi gerekmez.

- **Hızlı kontrol** kayıtlı öğrenci sayılarını standart Python ile yeniden sayar. Model eğitimi yapmaz.
- **Tam deney** 0.004 REV2'nin ortak dönüştürücüsünü ve 12 ağını, 84 başlangıcın eğitim geçmişini ve REV10'un yeni bağlantılarını tohumlardan üretir. Önceki sürümlerin aday aramalarını tekrarlamaz. Ardından sınavları üretir, tahminleri hesaplar ve yeni ölçümü kayıtlarla karşılaştırır. CPU hızına göre saatler sürebilir. Aynı anda çalışan süreç sayısını belleğe göre ayarlayın.

Yerel tekrar için deponun kökünde şu komutları çalıştırın. Kayıt ortamı Linux, Python 3.12.16, NumPy 2.3.5 ve süreç başına tek BLAS iş parçacığıdır. Tam koşu için yeni ve boş bir çıktı yolu verin. Yolu atlamak geçici bir çalışma klasörü oluşturur.

```bash
python -B avul/0.005/tekrar.py --hizli
python -m pip install -r avul/0.005/requirements.txt
python -B avul/0.005/src/denetim.py
python -Bu avul/0.005/tekrar.py --tam --islem 4 --cikti avul005_sonuc
```

Tam çalışma **YENİ ÖLÇÜM** tablosunu verir. Son satırdaki **EŞLEŞTİ** mesajı için hem kararlar ve sayımlar hem de 811 model dosyasının grup özetleri eşleşmelidir. CPU, BLAS veya arşiv biçimindeki farklar tam eşitliği bozabilir. Kod uyuşmazlıkta hata verir. Karar uyuşmazlığıyla dosya biçimi farkını ayrı inceleyin. Çalışma klasöründeki `ozet.json`, `sayim.json`, `LOCK.json`, `round/` ve `result/` ayrıntıları içerir. Üretilen dosyaları çalışma klasöründe tutun.

## Yirmi alanda sonuçlar

İlk on satırda havuz başına 3.072 ortak karar, sonraki on satırda 21.504 ağ kararı vardır. Son sütun en düşük tekil doğru sayısını ve gereken sayıyı 256 üzerinden verir. İki yarının her birinde ortalama en az %85 olmalıdır.

| No | Alan | Baraj | A | B | En düşük / gereken |
|---:|---|---:|---:|---:|---:|
| 1 | Görsel miktar | %90 | %98,37 | %98,11 | 248 / 231 |
| 2 | İşitsel miktar | %90 | %97,27 | %97,04 | 242 / 231 |
| 3 | Görüntüden görüntüye | %90 | %96,61 | %97,49 | 241 / 231 |
| 4 | Sesten sese | %90 | %94,14 | %94,17 | 235 / 231 |
| 5 | Görüntüden sese | %80 | %94,08 | %95,05 | 231 / 205 |
| 6 | Sesten görüntüye | %80 | %96,81 | %96,03 | 239 / 205 |
| 7 | Eğitimde saklı çiftler | %85 | %94,47 | %95,64 | 237 / 218 |
| 8 | Tek örnekten aktarım | %80 | %94,73 | %94,79 | 230 / 205 |
| 9 | Kural değişimi | %85 | %95,35 | %94,86 | 235 / 218 |
| 10 | Yanıltıcı ilk örnek | %80 | %95,51 | %95,21 | 233 / 205 |
| 11 | Üç girdiyi değerlendirme | %90 | %98,17 | %98,10 | 247 / 231 |
| 12 | İki farklı işlemi birleştirme | %85 | %96,27 | %96,64 | 237 / 218 |
| 13 | Görülmemiş bileşim, 5 örnek | %80 | %94,70 | %94,68 | 233 / 205 |
| 14 | Görülmemiş bileşim, 3 örnek | %80 | %92,36 | %93,21 | 227 / 205 |
| 15 | Yeni bileşim, görüntüden sese | %80 | %92,65 | %91,74 | 224 / 205 |
| 16 | Yeni bileşim, sesten görüntüye | %80 | %92,89 | %92,71 | 219 / 205 |
| 17 | İki bağlamı ayrı tutma | %85 | %92,92 | %93,05 | 225 / 218 |
| 18 | En az 32 ara görev sonrası | %80 | %92,82 | %92,32 | 225 / 205 |
| 19 | Yanıltıcı örnek sonrası son doğruluk | %80 | %90,71 | %90,58 | 209 / 205 |
| 20 | Birleşik sınav | %75 | %90,25 | %90,09 | 214 / 192 |

**Alan 19 ayrı bir onarım koşulu taşır.** Ana havuzlarda sınıra en yakın örnek V08, B havuzunda 209/256 doğru verdi. İlk 222 hatasının 179'unu düzeltti. Gerekli sayı 178'di. Önceki 0.005 soruları tekrar sorulduğunda U07 ilk tarihsel havuzda son doğruluk barajını 205/256 ile karşıladı. İlk 233 hatasının 184'ünü düzeltti, 187 gerekiyordu. Bu yüzden tarihsel ölçüm 83/84 kaldı.

## Ne kazanıldı, ne kaybedildi?

| Aynı A ve B sorularında | Geçen | Doğru | Etkin dizi baytı |
|---|---:|---:|---:|
| Donmuş başlangıç | 76/84 | 394.692 | 92.412 |
| Önceki seçim | 84/84 | 405.679 | 390.236 |
| Sabit ikili | 84/84 | 406.005 | 260.180 |
| **REV10 ana yöntem** | **84/84** | **401.453** | **203.340** |
| Aynı REV10 seçimi, önceki okuma | 84/84 | 406.169 | 203.340 |

REV10'da 10 ağ hiç ek açmadı, 45 ağ bir, 23 ağ iki, 4 ağ üç, 2 ağ altı ek açtı. Etkin dizilerin toplamı önceki seçime göre %47,89 ve sabit ikiliye göre %21,85 küçüldü. Bu hesap ortak dönüşümü, ilk on alanın kolunu, uyuyan blokları ve çalışma belleğini kapsamaz. Ölçüm hız veya enerji kazancını kanıtlamaz.

Sabit ikiliyle karşılaştırınca 2.365 yanlış düzeldi, 6.917 doğru bozuldu. 8 ağın toplam doğrusu arttı, 76'sının azaldı. Fark −1,058 yüzde puan, sıra bazlı %95 yeniden örnekleme aralığı −1,153 ile −0,967. V grubunun donmuş başlangıca göre aralığı −1,323 ile +14,102. İki alt sınırın pozitif olması koşulu karşılanmadı. Eski okuma karşılaştırmasının yüksek sonucu ana yöntemin yerine geçirilmedi.

## Denetimler

- [Alan üreticisi](src/world.py) ve [ayrı denetim](src/denetim.py) 48 işlem sırasını, 42 tekil işlevi, 6 saklı işlevi, eşikleri ve ikiz soruları sınar. 11 ve 12. alanlar tanıdık kuralların yeni örnekleridir. 13–20 saklı kuralları içerir.
- [Başlangıç eğitimi](src/model_source.py) ve [bağlantı seçimi](src/brain10.py) yalnızca eğitim gözlemlerini kullanır. [Yürütücü](src/pipeline.py) kod ve ağırlık özetlerini alır, sonra sınav paketlerini üretir. 46.080 görsel ve 46.080 işitsel kaydın her biri kendi duyusu içinde bayt düzeyinde ayrıdır.
- [Ham karar denetimi](src/gate.py) ile [tamsayı sayımı](src/counts.py) aynı öğrenci geçişlerini vermelidir. [İstatistikler](src/score.py) aynı sıradaki yedi grubun ortak sorularını birlikte tutar. 430.080 karar bağımsız örnek sayısı olarak alınmaz.
- [Sonradan yapılan tanıda](kayit/ek_tani.json) 17, 18 ve 20. alanlarda geçmişi normal kullanan ağlar 118.585/129.024 doğru verdi. Yalnız son panoyla 44.169, ipucusuz 39.399, örneksiz 37.746 doğruya düştüler. Küçük dikkat ağının 12 başlangıcı 11–20'de 26.524/61.440 doğru verdi. Eğitim bütçeleri farklıdır. Bu kontrol genel bir mimari karşılaştırması sağlamaz.

Tam deney bittikten sonra ek tanı bağımsız çalıştırılabilir.

```bash
python -B avul/0.005/src/ek_tani.py avul005_sonuc
```

## Kayıtların okunması

[A](kayit/A.json), [B](kayit/B.json), [C](kayit/C.json) ve [D](kayit/D.json) dosyalarındaki her satır bir ağın 11–20 doğru sayılarını, ardından 19. alandaki ilk hata ve düzeltilen hata sayısını verir. Satır sırası 00–11'dir. [Ortak kayıt](kayit/ortak.json) 1–10 alanlarını, [e–h](kayit/gecmis.json) önceki sorularda yalnız REV10'u içerir. Her grubun özetinde son on karar dizisine 19. alanın ilk cevapları eklenir ve C düzenindeki int8 dizinin SHA-256 değeri alınır. [Eğitim özetleri](kayit/egitim.json) [grup doğrulayıcısı](src/iz.py) ile karşılaştırılır.

[100 adım](kayit/turlar.json) özgün çalışma günlüğünün ayıklanmış özetidir. Her adımın özgün kaydına ve önceki adıma ait özet değerlerini taşır. Yeni çalıştırma kendi dosyalarından kendi zincirini oluşturur. Bunlar bağımsız bir zaman damgası sağlamaz. Başarısız denemelerin paketleri, eğitilmiş ağırlıklar ve soru başına kararlar yayına dahil edilmedi. Kaynaklar bunları yeniden hesaplamak için gerekli eğitim ve sınav yöntemlerini içerir.

**Kapsam** sentetik miktar, ilişki ve bağlam sorularıyla sınırlıdır. Aşama geçişi genel zekâ, sınırsız öz düzenleme veya bağımsız bir laboratuvar doğrulaması iddiası taşımaz. Çalışmaya atıf verirken Dibekgoz, AVUL 0.005 REV10, kullanılan Git sürümü ve çalıştırma ortamını belirtin.

[Bağlarca](https://github.com/ceceli33/Ba-larca/tree/main/surumler/0.001) · [0.004 REV2 kaynak tabanı](https://github.com/ceceli33/Dibekgoz/tree/21d8cbfa63f157a67206c7a07d70fdfbf30b5321/avul/0.004) · [Lisans hükümleri](../../LICENSE.md)
