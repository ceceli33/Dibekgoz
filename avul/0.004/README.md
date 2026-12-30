# Dibekgoz · AVUL 0.004 REV2

**AkbasCore AI · Ba-larca (Bağlarca) · 30 Aralık 2026 · Deneysel sürüm**

[![Colab’da aç](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/ceceli33/Dibekgoz/blob/main/avul/0.004/AVUL_0004_REV2.ipynb)

[Defter](AVUL_0004_REV2.ipynb) · [Deney planı](PLAN.md) · [Sayısal sonuçlar](ANA_SONUCLAR.csv) · [Öğrenci sayımları](kayit/sayim.json) · [60 araştırma adımı](kayit/turlar.json) · [Önceki sekiz alan](../0.003/) · [Mimari](https://github.com/ceceli33/Ba-larca/tree/main/surumler/0.001) · [Lisans](../../LICENSE.md)

## İlk kez çalıştıranlar için

1. Yukarıdaki Colab düğmesini açın. CPU çalışma zamanı yeterlidir.
2. **Tam deney** seçiliyken tek kod hücresini çalıştırın. Kod, GitHub'dan belirli bir sürümü geçici bir dizine indirir. Gerekirse NumPy 2.3.5’i ayrı bir Python ortamına kurar. Model ağırlıkları ve duyu kayıtları sıfırdan üretilir.
3. Çıktıda **YENİ ÖLÇÜM** tablosunu ve en alttaki eşleşme durumunu okuyun. Çalışma dizini ilk satırlarda yazılır. Oturum kapandığında geçici sonuçlar kaybolabilir.

**Hızlı kontrol** yalnızca dosya bütünlüğünü ve kayıtlı öğrenci sayımlarını denetler. Yeni bir eğitim sonucu üretmez. **Tüm sürümler** seçeneği önce 0.001–0.003 eğitim zincirini de çalıştırır. Bu daha uzun sürer. Normal tam deney, önceki sekiz becerinin açık kayıtlarını denetler ve 0.004 karşılaştırmasını baştan eğitir.

## Bir gerçek soru çifti

Aynı öğrenci, görüntüdeki örneklerin ardından bir ses ve beş ses içeren iki kayıt alıyor. İlk panoda her satırın sonucu iki miktarın farkına, ikiz panoda toplamına karşılık geliyor. Ses kaydı ve seçenekler değişmiyor. Öğrenci ilkinde dört, ikincisinde altı ses olayına karşılık gelen etkinliği tahmin etti.

![A havuzundan görsel örnekler, aynı sesli sorgu ve iki farklı yanıt](ikiz.svg)

A havuzu, öğrenci 0, alan 5, ilk iki karar. Üç satırın girişleri 6 ve 5, 4 ve 6, 9 ve 3. Dış puanlayıcının seçenek sırası 4, 7, 6, 11. Görseller aynı tohumlardan yeniden çizildi. Sesler eşit zaman aralıklarındaki en büyük mutlak genlikle görselleştirildi. Başlıklar ve açıklamalar okuyucu içindir. Öğrenci sayı adı, işlem etiketi veya seçenek almaz.

## İki havuzun sonuçları

| Sınav | Baraj | A | B |
|---|---:|---:|---:|
| Görsel miktar, eşit toplam alan | %90 | %98,37 | %98,11 |
| İşitsel miktar, eşit toplam süre | %90 | %97,27 | %97,04 |
| Görüntüden görüntüye | %90 | %96,61 | %97,49 |
| Sesten sese | %90 | %94,14 | %94,17 |
| Görüntüden sese | %80 | %94,08 | %95,05 |
| Sesten görüntüye | %80 | %96,81 | %96,03 |
| Saklı giriş çiftleri | %85 | %94,47 | %95,64 |
| Tek gösterimle aktarım | %80 | %94,73 | %94,79 |
| Kural değişimi | %85 | %95,35 | %94,86 |
| Yanıltıcı ilk örneğin ardından | %80 | %95,51 | %95,21 |
| **Ortalama** | **%85** | **%95,73** | **%95,84** |

Her havuzda 12 öğrenci ve her öğrenci için alan başına 256 karar var. Geçiş için iki havuzda da her alanın barajı ve %85 ortalama zorunlu. Kararlar yuvarlamadan veriliyor. REV2 toplam 61.440 karardan 58.851’inde doğru sonucu aldı. Aynı yeni sorularda ilk 0.004 ortalaması %80,87, REV2 ortalaması %95,79. Eski 0.004’ün kendi ilk sorularındaki %80,19 başka bir ölçümdür.

Öğrenciler üzerinden 10.000 eşlenmiş yeniden örneklemede sürüm farkı +14,92 yüzde puan, %95 aralığı +14,51 ile +15,42 puan. Ortak duyu dönüşümü ve aynı üretici aileleri kullanıldı. Bu aralık gerçek dünyadaki tüm belirsizliği kapsamaz.

## Nasıl çalışıyor?

- **Duyu kodu.** Her 28 baytlık paket 12 görsel ve 16 ses baytı taşır. Kullanılmayan kanal nötr kalır. Bir RGB kare için 85 paket (2.380 bayt), bir saniyelik 8 kHz ses için 33 paket (924 bayt) hazırlanır. Paket sayısı olay sayısına bağlı değildir. İç hesaplar, geçici etkinlikler ve ağırlıklar ayrıca bellek kullanır.
- **Ortak gösterim.** Ortam miktarca eşlenmiş 4.608 görüntü ve ses çifti üretir. Bu eşzamanlılık bir eğitim sinyalidir. 1.576 görsel ve 1.652 işitsel özellikten düzenlileştirilmiş kanonik korelasyonla tek ortak eksen öğrenilir. Sabit bir koordinat eklenerek iki bileşenli etkinlik birim uzunluğa getirilir.
- **İlişki öğrenimi.** Her panoda en çok beş örnek üçlüsü ile iki sorgu gözlemi vardır. Her öğrenci tek duyulu 40.960 eğitim panosundan 128’li gruplar çekerek 4.200 adım eğitilir. Gelecek gözlemin temsilini tahmin eder. Ağ her üçlüyü aynı 32 birimli katmandan geçirir. 16 kanallı geçici bellek, eski durumla yeni öneri arasında öğrenilen bir güncelleme uygular. Sorgu ve geçici durum birlikte işlenir. İlişki ağında 4.882 öğrenilebilir değer bulunur. Duyu dönüşümleri bu sayının dışındadır.
- **Puanlama.** Dört seçenek dış puanlayıcıdadır. Tahminle en yüksek kosinüs benzerliğine sahip tek seçenek seçilir. Eşitlik yanlış sayılır. 3–10. alanlarda aynı sorgu ve seçeneklerle karşıt kuralı gösteren ikizler var. Sınavda ağırlıklar değişmez. Geçici bellek her pano başında yeniden başlatılır.

## Ne gösterildi, hangi soru açık kaldı?

Sabit 0,5 güncelleme kullanan kontrolün ortalaması %95,90. O da bütün sınavları geçti. Duyu özellikleri, eğitim miktarı ve ağ aynı araştırmada birlikte değiştiği için artış tek bir mekanizmaya bağlanamaz. 3–10. alanlarda tam geçmişle %95,31, araştırmacı yalnız son iki örneği bıraktığında %95,33 bulundu. Uzun geçmişin zorunluluğu gösterilmedi.

Tek gösterim ve eğitimden saklanan altı çiftin birlikte sınandığı ek koşulda başarı %94,65. Aynı geçmişten sonra beliren tek aykırı gözlem, geçici sapma ve kalıcı değişimi ayırmaya yetmiyor. Bir sonraki gözlemle her iki durumda da başarı %94’ü aşıyor. Bu sonuç hata farkındalığını kanıtlamıyor. Ritim ve görüntü dokusu gibi dolaylı ipuçları mümkün. Doğal konuşma, gerçek dünya görüntüleri veya genel zekâ bu deneyde ölçülmedi.

## Bilgisayarda çalıştırma

Python 3.12 ve NumPy 2.3.5 ile sınandı. Depo ve bağımlılık indirildikten sonra deney yerel olarak yürütülebilir. Her komutu depo kökünden ayrı çalıştırın.

```bash
python -m pip install -r avul/0.004/requirements.txt
python avul/0.004/tekrar.py --hizli
python avul/0.004/tekrar.py --tam
```

Önceki üç sürümü de eğitmek için `--tam` yerine `--zincir` kullanın. Yeni bir çalışma dizini belirlemek için `--cikti deney004` ekleyin. `--birebir` seçeneği, arşiv kararlarından sapma varsa hata koduyla çıkar. Sayısal kütüphane veya CPU farkı sonuçları etkileyebilir. Çalıştırmada farklı sonuç çıkarsa yeni ölçümü ayrıca raporlayın. Denetimler için Python'un `-O` seçeneğini kapalı tutun.

## Tekrar üretim dosyaları

- [taban](taban/) ilk 0.004’ün seçilmiş 37. adayını yeniden eğitir. [src](src/) REV2 için on ortak gösterim ve on beş ağ düzeninin geliştirme karşılaştırmasını, model seçimini, eğitimi ve yeni sınavları içerir.
- [Deney yürütücüsü](kos.py) her çalıştırma için yeni bir klasör oluşturur. 50. adımda kod ve ağırlıklar sabitlenir. Ardından iki sınav havuzu üretilir. [60 adımın sayısal kaydı](kayit/turlar.json) başlangıçtaki deneyin sonuçlarını içerir. Yerel günlük ve ağırlık dosyalarının özetleri yayımlanmadı. [Karar özetleri](kayit/kararlar.json) her havuz için 70 tamsayı dizisinin SHA-256 değerleridir. Her dizi anahtar ve tahmini birlikte içerir. Sürekli kapı değerleri bu karşılaştırmaya katılmaz.
- Tam koşu sonunda `rev2/sonuc/A.npz` ve `B.npz` oluşur. `ana` dizisinin eksenleri öğrenci, alan, karar, anahtar ve yanıt çiftidir. Boyutlar 12 × 10 × 256 × 2. Toplam 706.560 ana ve kontrol kararı karşılaştırılır. Bunların yalnızca 61.440’ı ana sınavdır.
- Önceki sekiz beceri [0.003 REV2](../0.003/) modülünde korunur. Yeni dalın eski sekiz alanı kendiliğinden üstlendiği gösterilmedi. Bu bir geliştirme sürümüdür.
