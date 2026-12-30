# AVUL 0.007 REV2 · Hesaplamadan önce hangi yol seçilmeli?

**Mustafa Akbaş · AkbasCore AI · 30 Aralık 2026 · Araştırma sürüyor**

[Bağlarca şeması ve dört girdili örnek](https://github.com/ceceli33/Ba-larca/tree/main/surumler/0.001/AVUL_0007_REV2) · [Önceki mimari](../0.006/) · [Geçiş koşulları](PLAN.md) · [Yöntem](METHOD.md) · [Colab](https://colab.research.google.com/github/ceceli33/Dibekgoz/blob/main/avul/0.007/AVUL_0007_REV2.ipynb) · [Lisans](../../LICENSE.md)

İki ek görüşü hesapladıktan sonra seçim yapan 0.006 REV1'den, önce bir çıkış grubunu seçen ve yalnız o grubu çalıştıran REV2'ye geçtik. **A ve B'nin her birinde 84/84 öğrenci ve 7/7 grup 20 alanı geçti.** Önceki beş koşul ve yeni beş hedef sağlandı. Bu deneyde en büyük ek kazanımın kaynağı, aynı duyusal kaydın ikinci bir temsille okunmasıydı.

## Ana sınav ve sınırları

| Aynı sorular | A | B | Birleşik |
|---|---:|---:|---:|
| İlk yanıt · 0.005 REV10 | 202.108 | 201.570 | 403.678 |
| Önceki 0.006 REV1 | 202.654 | 202.312 | 404.966 |
| Sabit ikili · eski algı, tüm sorular | 204.020 | 203.637 | 407.657 |
| **0.007 REV2** | **205.353** | **205.079** | **410.432** |
| Soru sayısı | 215.040 | 215.040 | 430.080 |

%95,43 doğruluk 11–20. alanları kapsar. 0.006'ya göre 8.552 hata düzelip 3.086 doğru bozuldu. Net +5.466 doğru ve +1,271 yüzde puan (%95 aralık +1,173 ile +1,365). Her öğrencinin iki havuzda da toplamı arttı. Alan bazında düşüşler var. İlk 10 alanın dondurulmuş ayrı kolunda 61.440 kararın tümü korundu, 58.851'i doğru. 19. alanın ilk hatalarından 34.958/38.134’ü düzeldi.

### Beş yeni hedef

| Sınama | Sonuç |
|---|---|
| Seçim önce, tek görüş sonra. İki yol da her havuzda açılışların en az %5'ini alır | 82.370 ve 49.871 seçim. Kapalı 297.839 son soruda hiçbir ek uzman çalışmadı |
| En az %45 az ek görüş, 0.006 ve eski sabit ikiliye üstünlük | 264.482 → 132.241 (%50 azalma). Eski sabit ikiliye +2.775 doğru |
| Aynı açılışlarda her bir grubu zorunlu tutma | Yalnız ilk grup 407.999, yalnız ikinci grup 408.186. İki farkın alt uçları +0,495 ve +0,423 puan |
| Eş sayıda rastgele grup seçimi ve hedef karıştırma | Beklenti 408.086,68, karıştırılmış seçici 408.005. Alt uçlar +0,483 ve +0,466 puan |
| En az 76 öğrencide artış ve saklı görevlerde +1 puan | 84/84, 13–20. alanlarda +1,482 puan |

[Özet ve aralıklar](kayit/summary.json) · [168 satır](kayit/scores.json) · [Fiilî sayaçlar](kayit/live.json) · [Ek kontrol](kayit/extra.json)

0.006’da öğrenilen G aynı kaldı. İlk hata AUROC değeri 0,7367. Açılanlarda ilk hata oranı %12,66, kapananlarda %3,24. Toplam açılış %30,75. İlk cevaba göre 7.736 hata düzelip 982 doğru bozuldu. Çağrıları ağ ve havuz içinde rastgele dağıtma beklentisine göre +0,802 puan. Sürekli açık seçici 414.182 doğru verdi. Kayıp 0,872 puan, izin verilen en yüksek kayıp 1 puan. %50 azalma son sorulardaki uzman değerlendirmelerini ölçüyor. İkinci temsili hazırlama, bellek, ara görevler ve toplam deney süresi bu yüzdeye dahil değildir.

### Daha güçlü kontrol neyi değiştirdi?

Ana yöntemi ve sınavı sabitledikten sonra eski ikiliye de ikinci algıyı verdik. Açılan soruları sabit tuttuk. Bunlar ek karşılaştırmalardır.

| G'nin açtığı aynı sorularda kullanılan yöntem | Doğru / 430.080 |
|---|---:|
| Sabit ikili, eski temsil | 407.479 |
| REV2, öğrenilmiş grup ve kabul | 410.432 |
| İki çıkış grubu birlikte, aynı kabul ağı | 413.330 |
| Sabit ikili, yeni temsil ve yeni öncül | 417.013 |
| İki çıkış grubu birlikte, doğrudan tam görüş | 417.139 |

Sabit ikili yalnız algı ve buna dayalı öncül değişince **9.534** doğru kazandı ve REV2’yi **6.581** doğru geçti. Yeni ağın öğrenilmiş seçimi kendi iki sabit grubunu geçti. En yüksek doğruluk iddiası desteklenmiyor. Ek olarak durma kapısı kaldırılıp bütün sorularda tüm grubun yönü kullanıldığında 423.073 doğru (%98,37) elde edildi. Bu hesap tam yol kontrolüdür. Resmî sonuçta hiçbir cevabı değiştirmedi.

## Öğrenme ve denetim

Her paket 28 bayt. Görüntü 85, ses 33 paket kullanır. İzlenen ilk karar yolu ve seçenek puanlayıcısı değişmedi. İkinci temsil aynı duyusal örneklerden önceden hazırlanır. Öğretmen yalnızca eğitim bankasındaki 4.608 görüntü ve ses çiftinin iki eski koordinatının ortalamasını öğrenilmiş merkeze eşler. Doğrusal izdüşümlerin düzenlemesi ve işitsel evrişim ağının payı 922 ayrılmış eğitim çiftiyle belirlendi. İlk araştırma sırasında geliştirme bankalarının sayı gruplarıyla algı hassasiyeti incelendi. Pilot katsayıları bırakıldı. Nihai eğitim ve seçimde yalnız 0 numaralı bankanın vekil hedefleri kullanıldı.

84 öğrencinin 461 hücresinden, en az %90'ında benzer tepki verenler sıkıştırıldı. Dört ortak yanıt, sekiz gizli yön ve tepki yakınlığından öğrenilen iki çıkış grubu oluştu. Seçici 62–48–2, kabul ağı 33–20–2 boyutlarında. Ortak ilk katman seçilen iki çıktıyı üreten son katmana bağlanır. Seçilmeyen grubun son katmanı ve oyları hesaplanmaz. Seçici, sonraki duyusal gözlemi iki gruptan yalnız birinin tutturduğu eğitim örneklerinde öğrenir. Kabul ağı ilk cevap ve seçilen görüş arasında karar verir. 100 tur × 84 öğrenci × 64 gözlem, her iki ortak ağ için 800’er güncelleme. En son tur kullanılır.

Yollar, katman boyutları ve öğrenme hedefleri önceden tasarlandı. Öğrenilmiş kararlar sınırlı bir menüde geçerlidir. Sınavda seçenekler, doğru cevap, alan, kimlik, tohum ve ikiz sırası ağın girdisi olamaz. Yeni banka üretilmeden önce yerel dosya özetleri alındı. Bağımsız zaman damgası yoktur. Farklar aynı 12 başlangıç sırasını iki havuz ve yedi soyda birlikte tutup 20.000 kez örnekleyerek ölçüldü. Aralıklar çoklu karşılaştırma veya birden fazla revizyon için düzeltilmedi.

## Dört girdili ayrı matematik pilotu

[Protokol](MATH.md) · [İki havuz](kayit/results.json) · [Özgün sayı denetimi](kayit/integer.json) · [Önceki miktar çalışması](../0.003/)

Üç girdili eğitimden aktarılan ortak hücreler, yeniden eğitilmeden altı örnek ve dört girdili bir sorguya uygulandı. Araştırmacıların tanımladığı 15 ağaçta 960 yol değerlendirildi. Bu pilotta REV2'nin tek uzman seçimi kullanılmadı. Aynı işlem ailesi kullanıldı. Resmî BİLSEM testi, sıfır eğitimle matematik öğrenimi veya yeni işlem keşfi iddiası yoktur.

| Puan | A | B | Birleşik |
|---|---:|---:|---:|
| Doğru şık | 968 | 969 | 1.937 / 2.048 |
| Doğru şıkkın ölçülen merkezi | 878 | 884 | 1.762 / 2.048 |
| Soru üretecinin asıl sayısı, sonradan denetim | 920 | 921 | 1.841 / 2.048 |
| Başka sorunun örnekleri, şık | 279 | 260 | 539 / 2.048 |
| Çıkış ağırlıkları karıştırılmış, şık | 421 | 473 | 894 / 2.048 |

102 soruda doğru şıkkın duyusal merkezi ile üretecin sayısı ayrıştı. İlk çalışma sırasında dosya özeti değiştiği için sonuçları kullanılmadı. Burada yeni tohum ve 3801–3804 bankalarıyla yapılan doğrulanmış koşu veriliyor.

## CPU'da tekrar

Linux, Python 3.11+, tam deney için NumPy 2.3.5. Depo kökünde aşağıdaki ilk komutla kayıtlı sonuçları kontrol edebilirsiniz. Hızlı kontrol ham ağ çalıştırmaz. Tam tekrar önceki sürümleri kaynaklarından üretir ve saatler sürebilir. Çıktı dizini yeni olmalıdır.

```bash
python -B avul/0.007/tekrar.py --hizli
python -m pip install -r avul/0.007/requirements.txt
python -Bu avul/0.007/tekrar.py --tam --cikti deney007
```

Aynı depodan tam 0.006 çıktısı varsa son komutun yerine aşağıdaki kısayol çalışır. Bu kip önceki dizine yerel sembolik bağlantılar oluşturur. Eski dizin yerinde kalmalıdır.

```bash
python -Bu avul/0.007/tekrar.py --tam --rev6 deney006 --cikti deney007
python -B deney007/seven/cross7.py 2
python -B deney007/seven/integer7.py
```

Son iki komut ek algı kontrolünü ve tamsayı değerlendirmesini ayrıca üretir. Ana sınav tohumu 7043442019874 ve bankalar 2721–2724. Matematik tohumu 8432674509012. [301 dosyanın SHA-256 listesi](kayit/tekrar.json) kontrol edilir. Donanım ve sayısal kitaplık farkları bayt eşitliğini bozabilir. Çalışma süresi dosya özetlerine dahil değildir. Yeni hipotezlere yeni sorular gerekir.

[Algı](src/read7.py) · [Hücreler](src/compress7.py) · [Eğitim](src/develop2.py) · [Yol seçimi](src/route2.py) · [Sınav](src/trial2.py) · [Sayaçlar](src/compare2.py) · [Bağımsız sayım](src/recount.py) · [Dört girdi](src/fournet.py)
