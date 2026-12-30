# Dibekgoz · AVUL 0.003 REV2

**AkbasCore AI · Ba-larca (Bağlarca) 0.001 · Geliştirme aşamasında · 30 Aralık 2026**

[Colab'da çalıştır](https://colab.research.google.com/github/ceceli33/Dibekgoz/blob/main/avul/0.003/AVUL_0003.ipynb) · [Mimari](https://github.com/ceceli33/Ba-larca/tree/main/surumler/0.001) · [Önceki sürüm](../0.002/) · [Deney verileri](kayit/turlar.json) · [Lisans](../../LICENSE.md)

**Bir görüntünün ayrıntılarına ne zaman ihtiyaç var?** Bir öğrenciye iki kartın ardından gelen üçüncü kartı üç kez gösteriyoruz. Dördüncü çiftin sonucunu kendisi tahmin ediyor. Gördüğü noktalar bazen bir araya geliyor, bazen iki grubun arasındaki fark kadar nokta kalıyor. Öğrenci hangi işlemin geçerli olduğunu gösterimlerden çıkarmak zorunda.

İlk 0.003 adayı, iki yeni sınavda miktar sorularının %34,73 ve %32,39'unu doğru yanıtladı. Aynı sorularda REV2, %85,06 ve %84,67'ye ulaştı. Sekiz alanın her biri iki ana sınavda da kendi barajını geçti. **Genelleme sınırı** eşit toplam alanla yeni sorgu çiftleri birlikte sınandığında ortaya çıktı. İki olası sonuç da şıklardayken başarı %62,53 ve %60,09'a indi.

## İlk iki gerçek soru

A havuzunda 00 numaralı öğrencinin karşılaştığı ilk iki miktar sorusu aşağıda. Her sütunda üç örneğin ardından bir soru geliyor. Seçenekler yalnızca dış puanlayıcıya gösteriliyor. Kartlar kayıtlı tohumlardan yeniden çizildi.

![Birinci soruda model A ile doğru, ikinci soruda D ile yanlış yanıt verdi. İkinci sorunun doğru seçeneği A.](sorular.svg)

İlk soruda A seçeneğinin benzerliği 0,834. İkinci soruda doğru A kartı 0,919, yanlış D kartı ise 0,923 aldı. Bunlar olasılık değil, tahmin ile her seçeneğin görsel temsili arasındaki kosinüs benzerliğidir. En yüksek puan eşitse yanıt yanlış sayılır.

## Tekrar çalıştırma

Colab'da CPU yeterli. Üstteki bağlantıyla defteri açıp tek kod hücresini çalıştırın. Varsayılan **Tam deney** temel ağları ve seçilen modelleri yeniden eğitir. **Hızlı kontrol** arşivdeki puanların hesabını doğrular. Kod, tohumlar, önceki sürümler ve ölçüm kayıtları bu depoda. Özel depolama hesabı, erişim anahtarı veya hazır ağırlık gerekmez.

Yerelde en yakın tekrar ortamı Linux, Python 3.12.16 ve NumPy 2.3.5. Komutlar depo kökünde çalıştırılır.

```bash
git clone --depth 1 https://github.com/ceceli33/Dibekgoz.git
cd Dibekgoz
python -m venv .venv
source .venv/bin/activate
python -m pip install -r avul/0.003/requirements.txt
python -B avul/0.003/tekrar.py --hizli
python -B avul/0.003/tekrar.py --tam --islem 2 --cikti tekrar003
```

| Kip | Üretilen sonuç |
|---|---|
| `--hizli` | Dosya bütünlüğü ve 12 öğrenci için kayıtlı isabet sayılarından puan hesabı. Eğitim yapmaz. |
| `--tam` | 0.001 ve 0.002 eğitimleri, ilk 0.003 ağları, seçilmiş REV2 modelleri, iki sınav, ek kontroller ve bağımsız sayım. Aday seçimini 22. tur kaydından alır. |
| `--arama` | Aynı temel sürümlerden başlayarak REV2'nin geliştirme ve aday seçimi dahil 30 aşaması. Daha uzun sürer. |

İlk çalıştırmada yeni bir çıktı klasörü adı seçin. `--cikti` verilmezse geçici bir klasör açılır. Daha önce 0.002'yi `--tam --birebir` ile ürettiyseniz `--temel` ile içinde `temel/` ve `deney/` bulunan kök dizini gösterebilirsiniz. Her çalışmada yeni sayım `sonuc/30.json` dosyasındadır. Ağırlıklar ve soru bazında isabetler kullanıcının kendi çalışma dizininde üretilir. Dosyalar indirildikten ve NumPy kurulduktan sonra deney çevrimdışı çalışır.

Denetimler katıdır. Farklı donanım, BLAS veya sayısal sürüm dosya farkı yaratabilir. Betik ilk uyuşmazlıkta durur. Arşivdeki puanı yeni koşunun sonucu olarak kullanmayın. Aynı tohum ve kodla tekrar, bağımsız bir laboratuvar çalışmasının yerini tutmaz.

## Öğrenci ne görüyor?

1. **İlk bakış.** Bir kart 80 × 80 RGB pikseldir. [Bağlarca kodlayıcısı](kit/duyu.py), 12 görsel bayt ile 16 nötr ses baytını birleştirir. Bu sürümde ses ve metin sınanmadı. Panoda 12 konum var. Boş konumların iç etkinliği sıfır.
2. **Ayrıntı kararı.** İlk modelin etkinliklerinden, ikinci yolun hedef görüntüyü ayırmada ne kadar katkı sağlayacağı öğrenilir. [Yönlendirici](src/birles.py), tahmini katkı 0,10'u geçince panodaki kartların ayrıntılı temsillerini kullanır. Geliştirmede 1, 5 ve 21 paketli yollar incelendi. Son model 1 veya 21 paket seçiyor. Bu iki seçenek ve ızgaralar deney tasarımında sabittir.
3. **Görsel ilişki.** [Ayrıntılı yolda](src/bakis.py) kartın kendisi, 2 × 2 ve 4 × 4 bölümleri kodlanır. Toplam 21 × 28 = **588 bayt/kart**. Işık farkları [16 × 16 haritaya](src/piramit.py) taşınır. Sabit rastgele evrişimlerden gelen 512 özellik eğitim görüntüleri üzerinde hesaplanan 96 bileşene iner. [Ağ](src/yordam.py) kartları 16 boyutlu ortak bir uzaya taşır. İki adet 128 birimli SiLU katmanı bir sonraki ya da gizlenen kartın temsilini tahmin eder.
4. **Öğrenme.** Seçilen yeni yol, 6.200 adımda her adım için 128 pano görür. Eğitim sinyali, gözlenen hedef görüntüyü aynı eğitim grubundaki diğer görüntülerden ayırma başarısıdır. Öğrenciye sayı, işlem adı, görev kodu veya doğru şık verilmez. Üretici kuralları ve kart kimlikleri dış ortamda bulunur. Pano düzeni ve görsel dağılım görev hakkında ipucu taşıyabilir.
5. **Yeniden değerlendirme.** Yalnız sekizinci alanda ilk örneğin ardından iki örnek daha istenebilir. [İstek modeli](src/akis.py), eski ağın ilk tahminindeki özelliklerle beklenen kosinüs kazancını kestirir. [Karar eşiği](src/olc.py) 0,11'dir. İlk planda geçen 0,05 maliyet, [önceki modelin](kit/istek.py) hesabında yer alır. REV2'nin istek kararında ayrıca 0,05 düşülmez.

İlk okumada kart başına ortalama 4,69 paket, yaklaşık 131 bayt seçildi. Miktar sorularında ayrıntı kullanım oranı %99,77 ve %99,84. Ek gösterimler ve puanlama kartları bu ortalamaya girmez. Ortam hesapları hızlandırmak için etkinlikleri önceden tablolaştırır. Bu değerler modelin kullandığı bilgi miktarını gösterir. Kamera bant genişliği veya enerji tasarrufu ölçülmedi. Yeni model durumu öğrenci başına 452.424 bayt tutar. Önceki ağlar ve geçici bellek ayrıca gerekir.

## Sekiz alanın sonuçları

| Alan | Baraj | A | B |
|---|---:|---:|---:|
| Örüntü devamı | %90 | %97,17 | %96,94 |
| Eksik kart | %85 | %97,07 | %97,62 |
| Renk ve biçim dönüşümü | %85 | %94,60 | %94,95 |
| Miktar ilişkisi | %80 | %85,06 | %84,67 |
| Görsel matris | %80 | %97,72 | %97,56 |
| İki kuralı birleştirme | %75 | %96,94 | %97,20 |
| Üç örnekten aktarım | %75 | %94,56 | %93,52 |
| İlk yanlışları düzeltme | %80 | %85,48 | %86,83 |
| **Eşit ağırlıklı ortalama** | **%80** | **%93,57** | **%93,66** |

12 başlangıç × 256 soru × 8 alan × 2 havuz = **49.152 soru uygulaması**. Her öğrencinin ağırlığı aynı. İlk yedi alan isabet oranı, sekizinci alan ilk yanlışların düzeltilen payı. Ortalama bu sekiz ölçütün ortalamasıdır. Aynı görev ailesinin farklı çizimleri kullanılır. Bunlar resmî BİLSEM soruları veya insan zekâsına göre normlanmış bir ölçek değildir.

Miktar sonucunun öğrenci düzeyinde 10.000 yeniden örneklemeyle %95 aralığı A'da %83,20–86,88 ve B'de %83,95–85,35. A'da bir öğrencinin puanı %78,91. Karar, önceden tanımlanmış öğrenci ortalamasına dayanıyor.

## Kestirme yolları nasıl kontrol ettik?

| Miktar kontrolü | A | B |
|---|---:|---:|
| Örnek gösterimleri başka sorudan alınırsa | %46,19 | %47,69 |
| Aynı iki sayının toplamı ve farkı birlikte seçeneklerde | %87,96 | %87,14 |
| Zıt işlemlerin ikisi de doğru | %77,08 | %75,65 |
| Yeni sorgu çiftleri, iki sonuç da seçeneklerde | %74,77 | %72,92 |
| Toplam siyah alan sabit, 840 piksel | %70,48 | %67,55 |
| Sabit alan ve yeni sorgu çiftleri, iki sonuç da seçeneklerde | %62,53 | %60,09 |

Dört seçenek rastgele oluşturulunca iki olası sonuçtan biri şıklarda bulunmayabilir. İki olası sonucu en üstte sıralayabilen bir tahmin bu dağılımda %78,57 beklenen isabete erişebilir. [İkiz denetimi](src/ikiz.py) bu kolaylığı kaldırır. Aynı sorgu ve dört seçenek korunur, örneklerin gösterdiği işlem değiştirilir. Yeni çiftler daha önce sorgu konumunda bulunmamıştır, gösterimlerde görülebilir. Eşit alan deneyinde yerleşim ve yarıçap da değişir. Sonuçlar genel aritmetik yeteneği kanıtlamaz.

## Ek örnek istemenin bedeli

| Ölçüt | A | B |
|---|---:|---:|
| Eski öğrenci → REV2 ek örnek isteği | %96,68 → %82,36 | %97,49 → %82,45 |
| Eski öğrenci → REV2 ilk doğruluk | %61,82 → %58,59 | %61,56 → %57,65 |
| Eski öğrenci → REV2 son doğruluk | %94,04 → %92,12 | %94,21 → %92,09 |
| REV2 ile aynı sayıda rastgele istekte beklenen son doğruluk | %88,22 | %88,16 |
| Düzelen yanlış / bozulan doğru | 1.087 / 57 | 1.130 / 72 |

REV2 toplam 893 kez daha az ek örnek istedi. Aynı sayıda rastgele talebi 3,91 ve 3,93 yüzde puan geçti. Eski öğrencinin son doğruluğuna göre yaklaşık iki puan kaybetti. Barajı korumak bütün eski kararların korunduğu anlamına gelmiyor.

## Kayıtlar ve sürüm geçmişi

- [İlk ölçüm planı](PLAN.md) ve [REV2 ön planı](PLAN_REV2.md) deneyde kullanılan metinlerdir. İkinci planın başındaki “özel” ifadesi geliştirme dönemine aittir. Yerel içerik özetleri dış zaman damgası değildir.
- [İlk aday](kayit/once.json) miktar barajını geçemedi. [REV2 turları](kayit/turlar.json) içinde 22 seçim, 25 kilit, 26 ve 27 ana sınavlar, 28 ek kontroller, 29 tekrar, 30 karardır. [Öğrenci sayaçları](kayit/sayim.json) ayrı doğrulanabilir.
- 14–17. turların ilk uygulamasında akış numarası bir eğitim kolunu yalnızca ikiz sorulara yönlendirdi. Bu uygulama iptal edildi. Sekiz alanın dengeli üretimi kontrol edilip dört tur tekrarlandı. Yayımlanan sonuçlar düzeltilen koşulara aittir.
- [Önceki sürümün kaydı](https://github.com/ceceli33/Dibekgoz/tree/2210e91cdc4c6c0f4116ce69f903dfac55eab9da/avul/0.002) ve [Bağlarca lisansı](https://github.com/ceceli33/Ba-larca/blob/main/LICENSE.md).
