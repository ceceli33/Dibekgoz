# Dibekgoz · AVUL 0.002

**AkbasCore AI · Ba-larca (Bağlarca) 0.001 · Geliştirme aşamasında · 30 Aralık 2026**

[Colab'da çalıştır](https://colab.research.google.com/github/ceceli33/Dibekgoz/blob/main/avul/0.002/AVUL_0002.ipynb) · [Deney planı](kit/PLAN.md) · [Seçilen model](kit/ozgur.py) · [Sınav 1](kayit/rapor/3.json) · [Sınav 2](kayit/rapor/4.json) · [Bağlarca](https://github.com/ceceli33/Ba-larca/tree/main/surumler/0.001)

## Bir üçgen gördüğünde kare gerçekten kayboldu mu?

İki öğrenci kopyası aynı kareyi, ardından aynı beklenmedik üçgeni görüyor. İlkinde kart gerçekten üçgene dönüştü. İkincisinde önlerinde hâlâ kare var, yalnız bir görüntü yanılttı. İkisine de iki bakış daha veriyoruz. Öğrenci her an bir sonraki görüntüyü tahmin ediyor. Dış değerlendirici tahmini, karenin ve üçgenin daha önce gösterilmemiş çizimleriyle karşılaştırıyor.

**İki yeni havuzda da iki ayrı %80 eşiği aşıldı.** Önceki zaman modeli ve son görüntüyü kopyalama da bu eşiği aştı. Yeni bileşenin asıl katkısı, özellikle son görüntünün iki kolda birebir aynı olduğu çiftlerde görüldü.

## Beş koşul

12 farklı öğrenci başlangıcı × 640 ikiz deney × 2 yeni havuz, toplam **15.360 çift, 30.720 akış**. Her havuzda 7.680 gerçek değişim ve 7.680 geçici hata var. Yüzdeler öğrenci ortalamalarıdır. Köşeli ayraçlar 10.000 kez öğrenci düzeyinde yeniden örneklenmiş %95 aralıkları gösterir.

| Önceden belirlenen koşul | Sınav 1 · havuz 3 | Sınav 2 · havuz 4 |
|---|---:|---:|
| Gerçek değişimde en az 6.144 doğru | 7.327 / 7.680 · %95,40 [94,65–96,08] | 7.308 / 7.680 · %95,16 [94,44–95,82] |
| Geçici hatada en az 6.144 doğru | 7.300 / 7.680 · %95,05 [94,53–95,56] | 7.279 / 7.680 · %94,78 [94,15–95,39] |
| En çok iki yeni gözlem | 2 | 2 |
| Korunan 0.001'in ayrı tekrarında eski ölçütler | 6/6 | 6/6 |
| Daha önce kullanılmamış 28 baytlık çizim paketleri | 512 | 512 |

Eski hedef belgesindeki ikiz sıralaması ayrıca %97,10 [96,88–97,33] ve %97,01 [96,77–97,23]. Her iki havuzda 12 başlangıcın tamamı 0,50'nin üzerinde. Aynı 12 başlangıç kullanıldığı için bunlar iki farklı laboratuvarın sonuçları olarak değerlendirilemez.

## Son kareyi kopyalamak ne kadar işe yarıyor?

Tabloda gerçek değişimi tanıma ve geçici hatayı reddetme oranlarının aritmetik ortalaması var. Son iki sütunda, iki akışın son karesinin aynı olduğu alt gruba bakıyoruz. Son görüntü tek başına burada hangi kolda olduğumuzu açıklayamıyor.

| Yöntem | Genel 1 | Genel 2 | Aynı son kare 1 | Aynı son kare 2 |
|---|---:|---:|---:|---:|
| Son görüntüyü kopyala | %89,13 | %88,83 | %50,00 | %50,00 |
| Son üç görüntünün merkezindeki örneği seç | %89,10 | %89,02 | %68,11 | %68,60 |
| Sabit üstel ortalama | %93,46 | %92,97 | %70,08 | %68,93 |
| AVUL 0.001 zaman ağı | %93,82 | %93,42 | %72,04 | %71,45 |
| **AVUL 0.002** | **%95,23** | **%94,97** | **%78,38** | **%77,86** |
| Yeni bileşenin parametrelerini sıfırla | %66,40 | %66,48 | %58,30 | %59,91 |

- Eski zaman ağına göre genel artış **1,41 [1,18–1,66]** ve **1,54 [1,20–1,93]** yüzde puan. Aynı son karedeki artış **6,34 [5,14–7,68]** ve **6,41 [4,97–7,93]** puan. Farklar aynı başlangıçlar ve aynı sorular üzerinden hesaplandı. Bunlar tanı amaçlı karşılaştırmalardır.
- Son görüntüleri aynı 1.663 ve 1.712 çiftte iki genel %80 eşiğinin altında kalabilen bir alt grup görüyoruz. Bu alt grup için ayrı bir geçiş sınırı konmadı.
- Yalnızca son görüntünün aynı, bir öncekinin farklı olduğu 1.217 ve 1.252 çiftte dengeli isabet %88,90 ve %87,97. **Her iki ek görüntü de özdeşse** öğrenciye ayırt edici bilgi ulaşmaz. Böyle 446 ve 460 çiftte dengeli isabet %50 oldu. Bu çiftler tüm ölçümlere dahil.
- Son görüntü farklıysa kopyalama bu üreteçte çok güçlüdür. 0.002 bu grupta %99,89 ve %99,88 aldı. Çoğunluk yöntemi yalnız gerçek değişimi yakalamada %98'i aştı ancak geçici hata reddinde iki kez de %80'in altında kaldı.
- Son kart kopyasına göre yeni yöntem ilk havuzda 1.025 hatayı düzeltti, 88 doğruyu bozdu. İkinci havuzda sayılar 1.022 ve 79. Parametreleri sıfırlamak geçerli gözlemlere eşit pay verir. Görme çekirdeği bu kontrolde de çalışır.

## Ağ ne öğreniyor?

[0.001'in](../0.001/) görme ağı her bir 28 baytlık paketi 32 boyutlu iç etkinliğe çevirir. İlk 12 bayt görüntüyü özetler, sonraki 16 bayt görsel deney boyunca nötr tutulur. Her yeni tahminde son sekiz etkinlik kullanılır. Bu pencere bir tasarım seçimidir. Hangi gözlemin karara ne kadar katılacağını öğrenilmiş ağırlıklar belirler.

1. Eğitimde ardışık duyumların ortak değişim yönleri hesaplanır. Görüntüye ait anlık ayrıntılar ile zaman içinde devam eden özellikler böylece farklı ağırlık kazanır.
2. Her kayıt diğer yedi kayıtla ve kendisiyle hem özgün hem de öğrenilen uzayda karşılaştırılır. Kayıt başına 16 benzerlik, 20 gizli birimli ortak bir ağda işlenir. Ağ her kayda bir pay verir.
3. Özgün etkinliklerin ağırlıklı toplamı bir sonraki duyumu öngörür. Zaman bileşeni, tahmin ile gerçekten görülen sonraki duyum arasındaki kosinüs kaybını azaltarak öğrenir. Öğrenciye doğru şekil, olay anı, ikiz kimliği, değişim etiketi veya doğru cevap verilmez.

Öğrenilen dönüşüm ve okuma ağı birlikte 1.424 Float32 değer, **5.696 bayt** tutar. Görme ağı ve geçici çalışma belleği bu hesaba dahil değildir. [Tek tek paket işleyen örnek](tahmin_et.py) 216 tahminde toplu okumayla karşılaştırıldı. En büyük mutlak fark 5,97 × 10⁻⁷ değerinden küçüktü.

## Sınavın sınırları

Bu çalışma yapay şekil akışlarında **iki referans arasındaki tahmini** ölçer. A ve B referansları yalnızca puanlayıcıya açıktır. İki gözlemden sonra beklenen görüntünün yönünü ölçüyoruz. Kalıcı ağırlık değişimi, açık dünyada nesne tanıma veya yanılgının nedenini sözel olarak açıklama ölçülmedi. Gerçek değişim sınav penceresinde devam eden değişim anlamına gelir. 0.001'deki aynı akış içi hız AUC'si farklı bir sorudur. Buradaki doğruluk onun yerine kullanılamaz.

0.001'in kaynakları ve ağırlıkları korunarak yeni zaman bileşeni ayrı çalıştırıldı. Önceki altı deney de aynı eşiklerle yeniden koşuldu. Bütün becerilerin tek akışta birleştirildiği bir deney yapılmadı. Tarihsel görme eğitiminin ilk aşamalarında bir bitlik doğru/yanlış geri bildirimi vardı. [Girdi ve lisans bilgileri](../0.001/ALT_KAYNAKLAR.md).

## Araştırma süreci

- [İlk geliştirme turunda](kayit/rapor/0.json) 4 başlangıçta beş aday yarıştı. [Serbest keşif](notlar/ozgur.md) ve [üç kanal](notlar/bag.md) ikinci tura kaldı. [Geçici iz](notlar/iz.md), [geri çağırma](notlar/geri.md) ve [güven](notlar/guven.md) ölçümleri de korunuyor.
- [İkinci geliştirme turunda](kayit/rapor/1.json) 12 başlangıçta iki sınıftan düşük olanın ortalaması en yüksek aday seçildi. Seçilen yöntem %95,22 ve %94,88 aldı. Üçüncü geliştirme turuna gerek kalmadı. Ayrılan 2 numaralı çizim havuzu üretildi ancak puanlanmadı.
- [Yerel deney kilidi](kayit/kilit.json) son havuzlar açılmadan önce oluşturuldu. Dış zaman damgalı bir ön kayıt yapılmadı. [İlk planın özeti](onkayit.sha256), [çizim yöntemi](notlar/havuz.md), [zaman denetimi](notlar/denetim.md), [arşiv taraması](notlar/arsiv.md) ve [basit karşılaştırmalar](notlar/tahmin.md) birlikte incelenebilir.
- [Dış puanlayıcı](kit/ikiz.py) iki kolda %3–42 arasındaki akışa özgü bozulma olasılığıyla ortak üçüncü bir kart gösterebilir. Aynı bozulma maskesi yalnızca ortamda kullanılır. Her başlangıçta 4.096 × 26 eğitim gözlemi vardır. Sınav sırasında ağırlıklar sabittir.
- [Bağımsız sayım](sayim.py) ham puanlardan isabetleri, alt grupları, önek eşitliğini ve istatistiksel aralıkları tekrar hesaplar. [Kayıtlı doğrulama çıktısı](kayit/sayim.txt). Sınavdan sonra açılan bu veriler yeni aday seçerken kör değerlendirme olarak kullanılmamalıdır.

## Sıfırdan çalıştırma

CPU, Python 3.12.16 ve NumPy 2.3.5 ile çalıştırıldı. Kişisel veri, uzaktan ağırlık veya GPU gerekmez. [Colab defteri](AVUL_0002.ipynb) açık depodan iki sürüm klasörünü alır. Bilgisayarda tam tekrar için aşağıdaki komutlar kullanılabilir.

```bash
git clone --depth 1 --filter=blob:none --sparse https://github.com/ceceli33/Dibekgoz.git
cd Dibekgoz
git sparse-checkout set avul/0.001 avul/0.002
git rev-parse HEAD
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r avul/0.001/requirements.txt
python -B avul/0.002/tekrar.py --tam --islem 2 --cikti tekrar
```

[İki yerel koşunun karşılaştırması](kayit/tekrar.json) beş adayın 36 ağırlık dosyası, 144 ham puan dosyası ve dört raporda birebir eşleşti. Parametresiz çalıştırma yalnız arşivi ve kayıtlı kararları doğrular. Tam deney önce 0.001'i kurar, beş adayı eğitir, seçimi tekrarlar, iki yeni sınavı ve bağımsız sayımı çalıştırır. `--hazir` ile bu makinede daha önce tam çalışmış 0.001 çıktı klasörü kullanılabilir. Önceki doğrulama ve seçim uyuşmazlığında program durur. `--birebir` yeni rapor ve kilit dosyalarının sayısal farkında da durur. İşlemci, sıkıştırma ve doğrusal cebir kitaplığı farkları özdeş dosya üretimini etkileyebilir.

Çıktı dizini yeni olmalıdır. Deneyden sonra `tekrar/deney/rapor/` içinde öğrenci kayıtlarını, `tekrar/deney/sayilar/` içinde ham isabet puanlarını bulabilirsiniz. Ham sayımı tek başına yeniden yapmak için `python -B avul/0.002/sayim.py tekrar/deney` çalıştırın. [Yazılım lisansı](../../LICENSE.md).
