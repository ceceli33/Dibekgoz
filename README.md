# Dibekgoz · AVUL 0.007 REV2

**Mustafa Akbaş · AkbasCore AI · 30 Aralık 2026 · Araştırma sürüyor**

**Bir ek görüş hakkı varsa ağ kime sorar?** 0.006’da iki görüş de hazırlanıyordu. Şimdi ağ kendi ilk cevabına bakıp gerekirse iki çıkış grubundan birini, sonuçlarını görmeden seçiyor. Görüşü alınca ilk cevabını korumayı da öğreniyor. İkinci bir algı yolu aynı 28 baytlık Bağlarca paketlerini okuyor.

[**Colab'da çalıştır**](https://colab.research.google.com/github/ceceli33/Dibekgoz/blob/main/avul/0.007/AVUL_0007_REV2.ipynb) · [Sabit kaynak ve tekrar](https://github.com/ceceli33/Dibekgoz/tree/2f47739f1ba4b17c62869b84153b10be428ffe28/avul/0.007) · [Bağlarca şeması ve örnek](https://github.com/ceceli33/Ba-larca/tree/main/surumler/0.001/AVUL_0007_REV2) · [Kabul koşulları](avul/0.007/PLAN.md) · [Sonuçlar](avul/0.007/kayit/summary.json) · [Lisans](LICENSE.md)

| İki sınav havuzu | Sonuç |
|---|---:|
| 20 alanı geçen öğrenci | Her havuzda 84/84 |
| 11–20. alanlarda doğru | 410.432 / 430.080 · %95,43 |
| 0.006 REV1'e göre | +5.466 doğru |
| Ek uzman görüşü | 264.482 → 132.241 |
| İlk 10 alanda aynı kalan karar | 61.440 / 61.440 |

**En büyük kazanç nereden geldi?** Aynı açılışlarda sabit ikilinin algısı ve buna bağlı ilk hesabı değişince 9.534 ek doğru geldi. Bu kontrol 417.013 doğruyla ana yöntemi geçti. Tüm sorularda tüm yolları çalıştıran kontrol 423.073 doğru verdi. Görüş sayısındaki %50 düşüşten toplam hız veya enerji tasarrufu sonucu çıkarılamaz.

[Ayrı matematik pilotunda](avul/0.007/MATH.md) ağ üç girdili görevlerden gelen hücreleri dört girdide kullandı. 2.048 soruda 1.937 şık ve 1.841 özgün sayı doğru bulundu. Aynı işlem ailesi kullanıldı. Gerçek BİLSEM sorusu uygulanmadı.

---

# Dibekgoz · AVUL 0.006 REV1

**Mustafa Akbaş · AkbasCore AI · 30 Aralık 2026 · Araştırma sürüyor**

**İlk cevabına güvenmeyen bir ağ ek görüş isteyebilir mi?** REV10’un ilk yanıtına iki ortak sinir ağı ekledik. Biri hangi soruda ek hesap yapılacağını, diğeri ilk yanıt veya iki ek görüşten hangisinin döneceğini öğreniyor. 100 tur tamamlandı. Bağlarca paket başına 28 bayt kaldı.

[**Colab'da çalıştır**](https://colab.research.google.com/github/ceceli33/Dibekgoz/blob/main/avul/0.006/AVUL_0006_REV1.ipynb) · [Sabit deney kodu](https://github.com/ceceli33/Dibekgoz/tree/39968b1b0836e4a1f90f417812be8eab94f9be07/avul/0.006) · [Mimari şema ve K07 örneği](https://github.com/ceceli33/Ba-larca/tree/main/surumler/0.001/AVUL_0006_REV1) · [Plan](avul/0.006/PLAN.md) · [Kontrol sonuçları](avul/0.006/kayit/extra.json) · [Lisans](LICENSE.md)

| A ve B sınavları | Sonuç |
|---|---:|
| 20 alanı geçen ağ | Her havuzda **84/84** |
| Yeni koşullar | **5/5** |
| Korunan eski karar | 61.440 / 61.440 |
| Son on alanda doğru | 397.494 / 430.080 (%92,42) |
| Düzeltilen yanlış / bozulan doğru | 5.906 / 4.146 |
| Ek hesap istenen son karar | %32,54 |

Aynı sorularda REV10'a göre net 1.760 doğru kazanıldı. Sabit ikili yöntem ise REV1'den 3.662 fazla doğru verdi. Hedefleri karıştırılmış çağrı ağıyla eşit sayıda soru açıldığında REV1'in kesin bir doğruluk üstünlüğü görülmedi. [Yöntem, kontroller ve sınırlar](avul/0.006/).

---

# Dibekgoz · AVUL 0.005 REV10

**AkbasCore AI · [Ba-larca (Bağlarca)](https://github.com/ceceli33/Ba-larca/tree/main/surumler/0.001) · 30 Aralık 2026**

**Aynı soruya farklı geçmişlerde farklı yanıt verebilir mi?** AVUL 0.005 üç girdili ilişkileri örneklerden çıkarmayı, yanıltıcı bir gözlemi düzeltmeyi ve araya 32 görev girdikten sonra ilgili bağlamı hatırlamayı sınar. REV10 her ağın eğitim sırasında hangi ek bağlantıları etkin tutacağını kendi gözlemlerinden seçer.

**[Colab’da çalıştır](https://colab.research.google.com/github/ceceli33/Dibekgoz/blob/main/avul/0.005/AVUL_0005_REV10.ipynb)** · [Soru örneği ve tekrar kodu](avul/0.005/) · [Ölçütler](avul/0.005/PLAN.md) · [20 alan](avul/0.005/ALANLAR.csv) · [11 yöntem](avul/0.005/ANA_SONUCLAR.csv) · [100 adım](avul/0.005/kayit/turlar.json) · [Lisans](LICENSE.md)

| Ölçüm | Tüm koşulları geçen | Yeni on alanda doğru |
|---|---:|---:|
| **REV10 ana sınavı A ve B** | **84/84** | **401.453 / 430.080** |
| Ek C ve D | 84/84 | 402.530 / 430.080 |
| Sabit ikili, aynı A ve B | 84/84 | 406.005 / 430.080 |
| REV10, önceki dört havuzdaki sorularda | 83/84 | 796.783 / 860.160 |

**Aşama geçildi.** Ana sınav doğruluğu %93,34. İlk on alanın ayrı kolunda 61.440 kararın tamamı korundu. Bağlarca paketi 28 bayt kaldı. Sabit ikiliye göre etkin diziler %21,85 küçüldü ve 4.552 doğru kaybedildi. Genel üstünlük gösterilmedi. Önceki soruların geriye dönük denetiminde U07'nin onarım oranı barajın altında kaldı.

Tek hücreli defter CPU üzerinde çalışır. Tam deney sentetik görüntüleri, sesleri ve model ağırlıklarını sabit tohumlardan yeniden üretir. Hızlı kontrol yalnız yayımlanmış sayımları denetler. Kişisel depolama alanı veya önceden eğitilmiş ağırlık gerekmez.

---

## Önceki sürüm · AVUL 0.004 REV2

**AkbasCore AI · [Ba-larca (Bağlarca)](https://github.com/ceceli33/Ba-larca/tree/main/surumler/0.001) · Geliştirme aşamasında · 30 Aralık 2026**

**Gördüğü bir ilişkiyi sesli bir soruda kullanabilir mi?** Öğrenci önce görüntü ve ses çiftlerinden ortak bir temsil öğreniyor. İlişki eğitimi sırasında her panoda tek bir duyu kullanılıyor. Sınavda görsel örnekleri izleyip sesli bir soruya, ses örneklerini dinleyip görsel bir soruya karşılık gelen etkinliği tahmin ediyor.

**[Colab’da çalıştır](https://colab.research.google.com/github/ceceli33/Dibekgoz/blob/main/avul/0.004/AVUL_0004_REV2.ipynb)** · [Gerçek soru çifti ve deney](avul/0.004/) · [10 sınavın sonuçları](avul/0.004/ANA_SONUCLAR.csv) · [60 adım](avul/0.004/kayit/turlar.json) · [Lisans](LICENSE.md)

Colab’da CPU yeterli. Tek kod hücresi sentetik görüntüleri, sesleri ve model ağırlıklarını yeniden üretir. Kişisel depolama bağlantısı ya da özel bir dosya gerekmez.

| Aynı 61.440 kararda ortalama | A havuzu | B havuzu |
|---|---:|---:|
| Önceki AVUL 0.004 | %80,87 | %80,86 |
| **AVUL 0.004 REV2** | **%95,73** | **%95,84** |
| Sabit güncelleme oranlı kontrol | %95,67 | %96,12 |

REV2 için her havuzda **10/10 alan ve 12/12 öğrenci** bütün koşulları geçti. Sabit güncelleme oranlı ağ da geçti. Öğrenilen bellek kapısının genel bir üstünlüğü gösterilmedi. Bu sonuçlar sentetik miktar ve ilişki sorularıyla sınırlı. Her Bağlarca paketi 28 bayt. Bir görüntü için 85, bir ses için 33 paket kullanılıyor.

---

## Önceki sürüm · AVUL 0.003 REV2

**AkbasCore AI · [Ba-larca (Bağlarca) 0.001](https://github.com/ceceli33/Ba-larca/tree/main/surumler/0.001) · Geliştirme aşamasında · 30 Aralık 2026**

**Bir kartı ne zaman daha yakından incelemeli?** Dibekgoz önce kartın 28 baytlık görsel ve nötr ses paketini okur. Öğrendiği karar mekanizması, panoyu daha ayrıntılı incelemenin tahmine katkısını kestirir. Ayrıntılı yolda kartın tamamına 20 bölge eklenir. Bu durumda kart başına veri 588 bayta çıkar.

**[Colab'da çalıştır](https://colab.research.google.com/github/ceceli33/Dibekgoz/blob/main/avul/0.003/AVUL_0003.ipynb)** · [İki gerçek soru ve yöntem](avul/0.003/) · [30 tur ve sınav kayıtları](avul/0.003/kayit/turlar.json) · [Öğrenci bazında sayım](avul/0.003/kayit/sayim.json) · [Lisans](LICENSE.md)

| Aynı sorular, 12 eğitim başlangıcı | A | B |
|---|---:|---:|
| İlk 0.003 adayının miktar puanı | %34,73 | %32,39 |
| REV2 miktar puanı | **%85,06** | **%84,67** |
| REV2 sekiz alan ortalaması | **%93,57** | **%93,66** |
| Ek kontrol · eşit alan ve yeni sorgu çiftleri, iki olası sonuç da şıklarda | %62,53 | %60,09 |

İki ana sınavda da sekiz alanın barajı aşıldı. Öğrenci ek örneği daha seyrek istedi. Bu bölümde son doğruluğu yaklaşık iki puan azaldı. Yeni sayı çiftleri ve eşit alan kontrolü, genellemenin sınırını gösteriyor. Deney yapay görsel görevlerden oluşuyor. [Kapsam, sınırlamalar ve tekrar komutları](avul/0.003/README.md)

---

## Önceki sürüm · AVUL 0.002

**Geliştirme aşamasında** · 30 Aralık 2026

| Geliştirici | YZ adı | Model | Mimari |
|---|---|---|---|
| AkbasCore AI | Dibekgoz | AVUL 0.002 | [Ba-larca (Bağlarca) 0.001](https://github.com/ceceli33/Ba-larca) |

**Kareden sonra görünen üçgen gerçekten orada mıydı?** AVUL 0.002 en fazla iki ek görüntüden sonra hangi kartın devam edeceğini tahmin ediyor. Her duyum 28 bayt. Öğrenci, son sekiz gözlemin birbirini nasıl desteklediğini ve bir sonraki görüntüye ne kadar katkı sunduğunu öğreniyor.

**[Colab'da çalıştır](https://colab.research.google.com/github/ceceli33/Dibekgoz/blob/main/avul/0.002/AVUL_0002.ipynb)** · [Yöntem ve tekrarlanabilir deney](avul/0.002/) · [Deney planı](avul/0.002/kit/PLAN.md) · [Bağımsız sayım](avul/0.002/kayit/sayim.txt)

| 15.360 ikiz deney | [Sınav 1](avul/0.002/kayit/rapor/3.json) | [Sınav 2](avul/0.002/kayit/rapor/4.json) |
|---|---:|---:|
| Gerçek değişimi tanıma | %95,40 | %95,16 |
| Geçici algı hatasını reddetme | %95,05 | %94,78 |
| İki kolun son görüntüsü aynıyken dengeli doğruluk | %78,38 | %77,86 |

İlk iki satırın her biri için önceden konulan eşik %80'di. Son görüntüyü kopyalamak ve eski ağ da bu eşiği geçti. Özellikle son görüntü aynı kaldığında fark ortaya çıktı. Bu alt grupta kopyalama %50, eski ağ %72,04 ve %71,45 aldı. İki ek görüntü de aynıysa ayırt edici kanıt kalmadı ve üç yöntem de %50 aldı.

Yeni zaman bileşeninin 5.696 baytlık parametreleri, 0.001'in korunan görme ağıyla birlikte çalışıyor. Önceki altı ölçüt ayrı bir tam tekrarda korundu. Bu kayıt kontrollü şekil deneyini kapsıyor. [Ayrıntılı sonuçlar ve kapsam](avul/0.002/) · [Tamamlanan hedef](avul/HEDEF.md)

---

## Önceki sürüm · AVUL 0.001

**Geliştirme aşamasında** · 01B REV10 · 30 Aralık 2026

| Geliştirici | YZ adı | Geliştirilen model | Mimari |
|---|---|---|---|
| AkbasCore AI | Dibekgoz | AVUL 0.001 | [Ba-larca (Bağlarca) 0.001](https://github.com/ceceli33/Ba-larca) |

**Bir şekil farklı çizildiğinde öğrenci önceki ilişkiyi hatırlayabilir mi?** Bu sürüm bunu renkli kartlarla sınar. Her yeni gözlem 28 baytlık bir Bağlarca paketidir. Öğrenci bir bölümde hangi eşleşmeleri saklayacağına karar verir. Sonraki bölümler aynı belleği günceller.

**[Colab'da çalıştır](https://colab.research.google.com/github/ceceli33/Dibekgoz/blob/main/avul/0.001/AVUL_0001.ipynb)** · [Bilgisayarda sıfırdan kur](avul/0.001/) · [3B örneği incele](https://github.com/ceceli33/Ba-larca/tree/main/surumler/0.001) · [Akademik sonuçlar](https://github.com/ceceli33/Ba-larca/blob/main/surumler/0.001/AKADEMIK.md)

İlk kez çalıştırıyorsanız Colab'da **Tam deney** seçiliyken kod hücresini başlatın. CPU yeterli. Açık girdiler ve eğitim kodu bu depoda. Özel depolama bağlantısı gerekmez. Ağırlıklar kendi ortamınızda yeniden üretilir.

**Sonuç** · 12 öğrenci başlangıcıyla iki sınavın her birinde 6 ölçüt grubundan 6'sı ve 5 araştırma sorusundan 4'ü geçti. Ortak belleğin dört bölümden sonraki isabeti %80,88 ve %80,06 oldu. Aynı dizi içinde gerçek değişim ile geçici hatayı ayırma sorunu açık kaldı. [Sınav](avul/0.001/b10/son/3_karar.json) · [Teyit](avul/0.001/b10/son/4_karar.json)

**[0.002 için tek hedef](avul/HEDEF.md)** · Farklı bir kart göründüğünde, en çok iki ek gözlemle kalıcı değişimi anlık algı hatasından ayırmak. Bu sürümde açık kalan hedefin [0.002 sonuçları](avul/0.002/) ayrı kaydedildi.

---

## Önceki Dibekgoz çalışmaları

Aşağıdaki günlük eski deneylerin kendi kurulumlarını ve sonuçlarını korur. AVUL 0.001 için yalnız [sürüm klasörünü](avul/0.001/) kullanın.

<!-- ARSIV -->

## Temel gelişim ilkesi · İhtiyaç doğdukça mimari gelişir

**Dibekgoz’un hedefi, kendi deneyimlerinden hangi ihtiyacını karşılayamadığını anlayan, bu ihtiyaca uygun yapılar geliştiren ve işe yarayanları kendi mimarisine katan bir sistem yetiştirmektir.**

Mimari seçimi serbesttir. MLP, GRU, Transformer, belirli bir parametre veya birim sayısı ve mevcut öğrenme kuralı gelecekteki adayları bağlamaz. İhtiyaca göre yeni bağlantılar, durum değişkenleri, yerel öğrenme kuralları, hibrit yapılar veya sıfırdan tasarlanmış bir ağ denenebilir. Aynı özgürlük, gereksiz yapıları sadeleştirmeyi de kapsar.

### Bundan sonraki her deneyde

1. **İhtiyacı tanımla.** Öğrencinin hangi koşulda neyi başaramadığını davranış kayıtlarıyla göster. İyileşmeyi hangi ölçüyle tanıyacağını önceden yaz.
2. **Nedeni araştır.** Mevcut yapının sınırlarını sına. Ödül, algı, bellek, öğrenme kuralı ve kapasite gibi olası nedenleri birbirinden ayır.
3. **Çözümü karşılaştır.** Adayı aynı başlangıçtan gelen kopyalarda, mevcut sistem ve daha basit bir seçenekle eş koşullarda sına.
4. **Kazancı ve bedeli ölç.** Yeni beceriyi, eski becerilerin korunmasını, kalıcılığı ve hesaplama maliyetini birlikte değerlendir. Büyüme ve budama kararlarını geri alınabilir tut.
5. **Sonucu kaydet.** Hangi değişikliğin neden korunduğunu, geri alındığını veya belirsiz kaldığını açıkla. Bir sonraki deneyin sorusunu gözlenen ihtiyaçtan çıkar.

Bugün bu adımları araştırmacılar yürütüyor. Uzun vadede öğrencinin kendi yetersizliğini saptamasını, çözüm adayları üretip sınamasını ve mimarisini elde ettiği kanıta göre değiştirmesini hedefliyoruz. Bu özerkliğin hangi adımlarını öğrencinin gerçekten gerçekleştirdiğini her deneyde ayrıca belirteceğiz.

---

AkbasCore’un beşinci deposu · Proje sahibi Mustafa Akbaş · Çalışma dili Türkçe

**Dibekgoz, giderek zorlaşan oyun dünyalarında yaşayarak öğrenen ve öğrendiklerini bir sonraki dünyaya taşıyan tek bir sistem yetiştirme projesidir.** Silikon Hipokampüs araştırması burada devam ediyor. Hangi iç yapıların gerekli olduğunu, sistemin karşılaştığı sorunlar ve deneyimlerinden ne öğrendiği belirleyecek.

## Yeni oturumda önce burayı oku

> **Ana rota · Aynı birey oyunda öğrenir ve öğrendiklerini sonraki oyuna taşır.** Önce oyunda hangi ihtiyacın karşılanamadığını gözle. Sonraki oyunu bu ihtiyacı sınayacak şekilde kur. Yeni bir mekanizmayı, bireyin davranışına ve eski becerilerine etkisiyle değerlendir.

| Alan | Güncel durum |
|---|---|
| Son güncelleme | 27 Aralık 2026 |
| Aşama | 006B · [4L REV1.1](okul/006B/Ders4L_REV1_1/) T4 pilotu tamamlandı. Dokuz iddianın altısı desteklendi. Ana öğrenci üçüncü derste korunuyor. |
| Araştırma öğrencisi | 005R-106-4-0 · [Model ve bellek](okul/006B/son.npz) · [Üçüncü ders kodu](okul/006B/Dibekgoz_006B_Ders3_T4.py) · [Sonuçlar](okul/006B/Ders3.md) |
| Kişisel birey | 001 · 4.096. adımdaki ayrı kayda araştırma sonuçları aktarılmadı. |
| Sıradaki iş | 4M · Hareket dönüşümlerini bağlama göre seçme, kapasite ve geri alınabilir budama, kalıcı aktarım ve öğrenme maliyeti. 4K-D kapalı. |

## 006B · Ders 4 araştırma günlüğü

27 Aralık 2026 · Ana öğrenci 005R-106-4-0 üçüncü ders kaydında duruyor. Aşağıdaki dersler bu öğrencinin kopyalarını kullanır. Yeni bir ağırlık dosyası ana öğrencinin yerini almadı.

| Ders | Araştırma sorusu | Durum | Kayıt |
|---|---|---|---|
| [4A](okul/006B/Ders4A/) | Geçici anı kalıcı öğrenmeye katkı sağlıyor mu? | Belirsiz | [Plan](okul/006B/Ders4A/Ders4A_Plan.md) · [Sonuç](okul/006B/Ders4A/Ders4A.md) |
| [4B](okul/006B/Ders4B/) | Hangi deneyim saklanmalı? | Belirsiz | [Plan](okul/006B/Ders4B/Ders4B_Plan.md) · [Sonuç](okul/006B/Ders4B/Ders4B.md) |
| [4C](okul/006B/Ders4C/) | Sonuçla düzeltilen hedef faydalı mı? | Belirsiz | [Plan](okul/006B/Ders4C/Ders4C_Plan.md) · [Sonuç](okul/006B/Ders4C/Ders4C.md) |
| [4D](okul/006B/Ders4D/) | Aynı andan dallanma ve ek sinir yolu işe yarıyor mu? | Belirsiz | [Plan](okul/006B/Ders4D/Ders4D_Plan.md) · [Sonuç](okul/006B/Ders4D/Ders4D.md) |
| [4E](okul/006B/Ders4E/) | İhtiyaç ve bölüm içi çalışma belleği yaşamı uzatıyor mu? | Olumsuz işaret | [Plan](okul/006B/Ders4E/Ders4E_Plan.md) · [Sonuç](okul/006B/Ders4E/Ders4E.md) |
| [4F](okul/006B/Ders4F/) | Deneyim seçimi ile gelecek ihtiyaçlar öğrenilebiliyor mu? | Belirsiz | [Plan](okul/006B/Ders4F/Ders4F_Plan.md) · [Sonuç](okul/006B/Ders4F/Ders4F.md) |
| [4G](okul/006B/Ders4G/) | Su gözden kaybolunca yön bilgisi kullanılıyor mu? | Hazır, koşu sonucu yok | [Plan](okul/006B/Ders4G/Ders4G_Plan.md) |
| [4H](okul/006B/Ders4H/) | Yeni ihtiyaca uyum sırasında eski beceriler korunuyor mu? | Zarar uyarısı | [Plan](okul/006B/Ders4H/Ders4H_Plan.md) · [Sonuç](okul/006B/Ders4H/Ders4H.md) |
| [4I](okul/006B/Ders4I/) | İhtiyaca bağlı eğitim payı yaşam kaybını azaltıyor mu? | T4 pilotu tamamlandı, doğrulama yapılmadı | [Plan](okul/006B/Ders4I/Ders4I_Plan.md) · [Sonuç](okul/006B/Ders4I/Ders4I.md) |
| [4J](okul/006B/Ders4J/) | İhtiyaç payı ve eski karar tekrarı | İlk tasarım | [Plan](okul/006B/Ders4J/README.md) |
| [4J REV2.1](okul/006B/Ders4J_REV2_1/) | Öğrenci yararlı bir hafıza kanalını kendi seçebiliyor mu? | T4 pilotu olumlu yönde, demir kazma geriledi | [Sonuç](okul/006B/Ders4J_REV2_1/Ders4J_REV2_1.md) |
| [4K-A](okul/006B/Ders4K/A.md) | İhtiyaç payı sürerken eski beceri korunuyor mu? | Su becerisi korundu, demir kazma toparlandı | [Tablo](okul/006B/Ders4K/A_akis.csv) |
| [4K-B](okul/006B/Ders4K/B.md) | Öğrenci yeni temsil üretebiliyor mu? | Dört deneme geri alındı, yarar belirsiz | [Kararlar](okul/006B/Ders4K/B_kararlar.csv) |
| [4K-C](okul/006B/Ders4K/C.md) | Eğitimini yönetebiliyor mu? | İki geri dönüş, sıfır uyanma. İlk 7/7 yorumu düzeltildi. | [Denetim](okul/006B/Ders4K/) |
| [4K REV2.1](okul/006B/Ders4K_REV2_1/) | Öğrenci ne zaman yeniden öğrenmeye başlayacağını seçebiliyor mu? | İki akışta uyanış ve gerçek eğitim görüldü. Beklemeye göre yarar var. Kalıcılık, karar kuralı ve yapı aktarımı belirsiz. | [Ölçümler](okul/006B/Ders4K_REV2_1/donus.csv) · [Denetim](okul/006B/Ders4K_REV2_1/denetle.py) |
| [4L REV1.1](okul/006B/Ders4L_REV1_1/) | Öğrenci ihtiyaç doğduğunda kendi hareket devresini kurup sürdürebiliyor mu? | Kör sınamada yarar görüldü. Uzun akışta öz yönetimin üstünlüğü açık kaldı. | [Sonuçlar](okul/006B/Ders4L_REV1_1/sonuclar.json) · [Denetim](okul/006B/Ders4L_REV1_1/denetle.py) |

**4L REV1.1.** 6.144 eşli yaşamda devre kullanan kopyalar ortalama 500,0 adım, devresiz kopyalar 381,8 adım yaşadı. Yönlerin değiştiği alt grupta ortalama 205,8’den 417,3’e çıktı. Yedi evreli ayrı sınamada basit kural 482,7, öz yönetim 442,9 adım verdi. İkinci akışta dört yuva doldu. [Sonraki CPU pilotunda](okul/006B/Ders4L_REV1_1/#hareket-dönüşümleri) aynı anda çalışan eş dönüşümleri teke indiren araştırmacı kuralı 256 yeni yaşamın 100’ünü uzattı, 45’ini kısalttı. Öğrencinin bu seçimi öğrenip öğrenemediği 4M’nin sorularından biri.

**4K REV2.1.** İki kopya 2.048 eşleştirilmiş dünyada ortalama 582,57 adım yaşadı. Bekleyen kopyalarda ortalama 500,05 adımdı. Fark +%16,5. Aynı güncelleme sayısına sahip takvime karşı üstünlük gösterilemedi. İkinci akışta demir kazma %54,10’dan %40,92’ye geriledi. Sekiz hipotezin beşi pilotta desteklendi. Özerk mimari gelişimi henüz gösterilmedi.

**4J REV2.1.** İki akışta da öğrenci su kanalını seçip korudu. Ortalama yaşam normal oyunda 445,4’ten 643,2 adıma, susuz başlangıçta 386,1’den 605,1 adıma çıktı. Hazır su kanalı daha yüksek ortalama verdi. Normal oyunda demir kazma başarımı %58,3’ten %50,2’ye geriledi. Bu pilot kalıcılığı veya yeni kanal türü icat edildiğini göstermiyor.

**4I pilotu.** Su düzeyi 3 ile başlayan ortamda iki akış ve 128 eşli dünyada ortalama yaşam standart PPO ile 280,6, ihtiyaç payıyla 391,0 ve donmuş öğrenciyle 382,8 adım oldu. Normal oyunda ihtiyaç payı alan kopya donmuş öğrenciden ortalama 40,2 adım kısa yaşadı. İki akıştan kesin üstünlük veya eski becerilerin korunduğu sonucu çıkarılamaz.

**Arşiv kullanımı.** 4K, 4K REV2.1 ve 4L REV1.1 klasörlerinde toplu sonuçlar ile bağımsız çalıştırılabilen tablo denetimleri bulunur. Önceki derslerin uygulama arşivlerinde Python kaynağı, çıktıları temizlenmiş Colab defteri ve test kodu yer alır. Sonucu bulunan derslerde koşuda kaydedilen kaynak sürümü esas alındı. Özellikle 4A, 4B ve 4D için ilk plan ile düzeltilmiş uygulama sürümleri farklı olabilir. Planlar yazıldıkları tarihteki beklentileri gösterir. Sonuçlar için ilgili raporu okuyun. 4G'yi tamamlanmış deney olarak saymayın.

Tam eğitim ve bazı testler önceki derslerin yerel kayıtlarını, uyumlu JAX ve Craftax ortamını gerektirir. 4I’nin kısa başlatıcısı özel teslim klasöründeki kaynak dosyasını gerektirir. Ham dünya kayıtları, özel öğrenci kopyaları ve geçici oturum dosyaları bu yayına eklenmedi. Açık depo tek başına her koşuyu yeniden üretmeye yetmez.


### Gelişim ilkesi ve ders sırası

**Dibekgoz için önceden belirlenmiş bir nihai zekâ sınırı, parametre sayısı, bellek kapasitesi veya değişmez bir mimari yoktur.** Her sürümün donanım ve öğrenme sınırları vardır. Bugünkü 97.618 eğitilebilir parametre ve 64 yeni bellek yuvası, 006B’deki deney düzenini tarif eder. Öğrenilmiş ağırlıklar deneyimle değişebilir. Geçici olarak korunan bileşenlerin de ileride değişmesi mümkündür. Kendiliğinden büyüme henüz gösterilmedi.

- **3. ders — 128 dünyada ölçüm.** Demir kılıç başarımı %39,1’den %66,4’e çıktı. Yaşam süresindeki ortalama 48,2 adımlık artışın %95 güven aralığı sıfırı içeriyor. Görüş dışındaki suya geri dönme ve bellek okumasının seçiciliği ayrı araştırılacak.
- **4. ders — İhtiyaca göre karar ver.** Üçüncü dersin bulguları bellek, algı, planlama veya ağ kapasitesinde belirli bir eksiklik gösterirse ilgili değişikliği eşlenmiş kopyalarda sına. Gerekirse yeni bağlantı, modül veya farklı bir mimari geliştir. Kapasite artışını peşinen şart koşma. Eski becerileri ve deneyim sürekliliğini tekrar doğrula.

### Uzun vadeli hedef · Simülasyonun öğrencisi Dibekgoz

Dibekgoz henüz emekleme döneminde. Mustafa Akbaş’ın uzun vadeli hedefi, aynı bireyin deneyimlerini koruyarak adım adım çok büyük bir modele dönüşmesi. Bugün bu kapasiteye ulaştığımızı veya büyümenin kendiliğinden gerçekleştiğini varsayma.

Her yeni oyunu tasarlarken önce şu soruyu yanıtla. **Dibekgoz’un zihinsel gelişimi için sırada hangi beceriye ihtiyaç var ve bu ihtiyacı hangi deneyim ortaya çıkarabilir?** Dünyadaki kaynaklar, tehlikeler, zaman sınırları ve ileride eklenecek diğer varlıklar bu öğrenmeye hizmet eder. Bir sorunu çözdüğünde eski beceriyi yeni koşullarda tekrar sınayıp sonraki ihtiyacı belirle.

Zaman baskısı altında karar verme, gecikmiş sonuçları kavrama, mücadele, rakiplerle rekabet, iş birliği, ortak işaretler ve dil gelişimi olası oyun konularıdır. Örneğin iki birey ancak birbirlerine gördüklerini aktararak bir tehlikeyi aşabiliyorsa iletişim öğrenmek için somut bir neden doğar. Bu konuların sırasını oyunda gözlenen ihtiyaçlar belirler.

Altyapıyı da adım adım geliştir. Transformer kullanmak zorunlu değil. Mevcut yöntemler ölçülen bir ihtiyacı karşılayamazsa özgün ve daha gelişmiş bir mimari tasarlamayı araştır. Yeni yapıyı önceki becerileri koruma, yeni sorunlara uyum, bellek ve hesaplama maliyeti bakımından mevcut yöntemlerle karşılaştır.

Her deneyde üç başlığı ayrı kaydet.

- **Davranış.** Birey kendi eylemlerinin sonuçlarından ne öğrendi ve hangi kararını değiştirdi?
- **Bellek.** Hangi deneyimleri sakladı, gerektiğinde geri çağırdı veya yanlış kullandı? Oyun değişince neyi korudu?
- **Yapısal gelişim.** Yeni nöron, bağlantı veya modül oluştu mu? Tasarımcının eklediği yapı ile bireyin ihtiyaç üzerine kendi oluşturduğu yapıyı ayır. Sabit bir ağdaki ağırlık güncellemesini yapısal büyüme olarak sayma.

### Her yeni deneyden önce ve sonra

1. **İhtiyacı yaz.** Önceki oyunda birey hangi durumda zorlandı? Yeni oyun bu sorunu nasıl ortaya çıkaracak?
2. **Devamlılığı koru.** Oyun değiştiğinde öğrenilmiş ağırlıklar ve bellek taşınır. Öğrenme açık kalır. Ölümde hangi beden ve çevre değişkenlerinin yenilendiğini belirt. Dünyanın adını veya geçiş anını bireye bildirme.
3. **Öğrenmeyi göster.** Birey kendi eylemlerinin hangi sonucundan ne öğrendi? Davranışı nasıl değişti? Önceki oyuna dönünce hangi beceriyi korudu, hangisini kaybetti? Elle koyduğumuz kuralları ayrıca yaz.
4. **Sonraki adımı bulguya bağla.** MLP, GRU, amigdala benzeri alarm ve Silikon Hipokampüs gibi mekanizmaları gerektiğinde ayrı karşılaştır. Geçici deney sonuçlarını kişisel bireyin ilerlemesinden ayrı kaydet. Bir sonraki oyunu gözlenen eksikliğe göre seç.

### 005I · Birleşik yaşamda gözlenen ihtiyaç

192 geçici başlangıçta su, besin, tehlike ve iki kayıtlı bellek aynı enerji hesabıyla 11.840 adım sürdü. Oyun sırası A → B → C → A → B → D → C. Ölümde enerji ve stok yenilendi. Öğrenme sürdü. 10.351. adımda kayıttan devam eden kopyalar son adımda kesintisiz koşuyla eşleşti.

Ek keşif kapalıyken geri çağırma eski tehlikelerin dönüşünde ölümleri 10.478’den 8.188’e indirdi. Yeni D’ye girişte aynı durumdan ayrılan kopyalarda geri çağırma açıkken 3.692, kapalıyken 3.617 ölüm oldu. Önceki deneyimin her yeni durumda yararlı olacağı varsayılmasın.

Geri çağırma ve ek keşif açıkken besin riskini öğrenmek toplam ölümü 72.288’den 55.671’e düşürdü. Açlık ölümleri 8.314’ten 14.912’ye çıktı. Öğrenenlerin 192’si de her bölüm sonunda güvenli kaynağı doğru sıraladı. Stok ve enerji eşikleri elle belirlendi. Ölümde stok yenilendiğinden açlık ve enerji sonuçlarını birlikte izle.

### 005J · Düzensiz besin fırsatları ve risk alma

005I’nin ek keşif ve geri çağırma açık kolundaki 192 geçici bireyin 11.840. adımından altı eşlenmiş koşulla devam edildi. Besin fırsatlarının beklenen oranı %20 tutuldu. Kısa ve uzun kıtlıklarla, sabit olasılıklı bir bölümle ve kısa kıtlığa dönüşle 8.192 adım oynandı. Su, savunma ve bellek öğrenmesi sürdü.

Stok 1–8 iken riskli kaynakta beklemek veya yaklaşmak için sonraki sekiz adımdaki ölümlerden öğrenen dört durumlu tablo, tek tabloya göre 110 daha az ölüm verdi. 005I kuralı 55.274, dört durumlu tablo 55.717 ölüm verdi. Açlık ölümleri 1.108 azalırken enerji ölümleri 1.551 arttı. Her bölümün sonunda 192/192 birey güvenli kaynağı doğru sıraladı. 19.653. adımdan yeniden başlatma 20.032. adımda kesintisiz koşuyla eşleşti.

### 005K · Kıtlık işaretini öğrenme ve erken stok

005J’nin stok ve enerjiye göre öğrenen kolundaki 192 geçici birey 20.032. adımdan devam etti. Altı eşlenmiş koşulda 8.192 adım oynandı. İşaretle sonraki 24 adımda görülen fırsat azlığı arasındaki ilişki öğrenildi. Tahmini eyleme bağlayan kural ve eşikler tasarlandı. İşaretin anlamı tersine döndüğünde son 16 pencerede doğruluk %89,49 oldu. İlk anlam geri geldiğinde ilk 16 pencerede %51,56, son 16 pencerede %89,39 görüldü. Bu toparlanma tek başına eski anlamın geri çağrıldığını göstermiyor.

Güncel tahminle 55.100, bir pencere gecikmeli tahminle 55.258, 005I kuralıyla 54.765 ölüm gerçekleşti. Güncel tahmin 005I’ye göre 174 daha az enerji ölümü ve 509 daha fazla açlık ölümü getirdi. Her bölümde 192/192 birey güvenli kaynağı doğru sıraladı. 27.845. adımdan devam 28.224. adımda kesintisiz koşuyla eşleşti.

### 005L · Olağan beslenmeyi koruyarak ek hazırlık

005K’nin güncel tahmin kolundaki 192 geçici bireyle 28.224. adımdan devam edildi. Altı koşulda 8.192 adım oynandı. İşaret sırasında stok 19–23, enerji en az 8 ve kaynak riski en fazla %50 iken olağan kuralın pas geçtiği ilk fırsatta ek hazırlık sınandı.

- **Davranış.** Olağan kararda 55.348, güncel kıtlık tahminiyle ek stokta 55.419 ölüm oldu. Açlık ölümleri 198 azaldı, enerji ölümleri 269 arttı. Tahmini kullanarak ve kullanmadan karar öğrenen iki tabloda sırasıyla 55.460 ve 55.461 ölüm görüldü. Öğrenen tabloya tahmin eklemenin yararı gösterilemedi.
- **Bellek.** Her bölüm sonunda her kolda 192/192 birey daha güvenli besin kaynağını doğru sıraladı. İlk işaret anlamına dönüşte tahmin doğruluğu ilk 16 pencerede %52,18, son 16’da %88,87 oldu. Yeniden öğrenme ile eski kaydın geri çağrılması ayrıştırılmadı.
- **Yapısal gelişim.** İki karar tablosunu tasarımcı ekledi. Bireyler kendi sonuçlarıyla tablo değerlerini güncelledi. Kendiliğinden yeni nöron veya bağlantı oluşmadı.

36.037. adımdan devam 36.416. adımda kesintisiz koşuyla eşleşti. Kişisel bireye aktarım yapılmadı.

### 005M · Son fırsat ve stok maliyeti

005L’nin işaretle öğrenen kolundaki 192 geçici bireyin her birinden yedi eşlenmiş kopya oluşturuldu. 36.416. adımdan 8.192 adım devam edildi. İşaretin ilk veya son adımında dünya daha güvenli kaynağı sundu. Olağan davranış korunurken stok 19–23 ve enerji en az 8 olduğunda ek hazırlık sınandı.

- **Davranış.** Olağan oyunda 54.528, yalnız ilk fırsatta 54.664, yalnız son fırsatta 54.556 ölüm oldu. Son fırsat olağana göre 190 daha az açlık ölümü, 218 daha fazla enerji ölümü verdi. Zamanlı ve zamansız öğrenme farkı +19 ölüm, %95 aralık [−16, +54].
- **Bellek.** Her bölüm sonunda her kolda 192/192 birey güvenli kaynağı doğru sıraladı. Tehlike belleği ve su öğrenmesi sürdü.
- **Yapısal gelişim.** İlk ve son adımı ayıran tabloyu tasarımcı ekledi. Bireyler kendi deneyimleriyle değerleri güncelledi. Kendiliğinden yeni nöron veya bağlantı oluşmadı.

44.229. adımda kaydedilen durumdan devam, 44.608. adımda kesintisiz koşuyla eşleşti. Kişisel kayıt ayrı kalır.

### 005N · Eşit öğrenme süresi ve gecikmiş açlık

005M’nin zamanla öğrenen kolundaki 192 geçici bireyden altı eşlenmiş kopya alındı. 44.608. adımdan 8.192 adım devam edildi. Erken ve geç kararların sonuçları önceki 32 ve 25 adım yerine karar dahil 24 adım boyunca izlendi. Ana ölçüt oyunun tamamındaki ölüm sayısıydı.

- **Davranış.** Olağan oyunda 54.392, önceki sürelerle 54.437, eşit süreyle 54.435 ölüm gerçekleşti. Eşitlemenin farkı −2 ölüm, %95 aralık [−25, +22]. Hayatta kalma kazancı gösterilemedi.
- **Bellek.** Her bölüm sonunda her kolda 192/192 birey daha güvenli kaynağı doğru sıraladı. Eski karar tablolarını saklayıp yalnız yeni sonuçlardan öğrenen kontrollerde de eşit süre avantaj göstermedi.
- **Yapısal gelişim.** Süreyi ve kontrol tablolarını tasarımcı belirledi. Bireyler sayaçlarını güncelledi. Kendiliğinden nöron veya bağlantı oluşmadı.

Rastgele kontrolde son fırsatta yaklaşmak ilk 24 adımda 100 karar başına 22,72 daha az ölüme karşılık geldi. Aynı kararlar 25 adım izlenince bu avantaj kayboldu. Yaklaşma sonrası yalnız 25. adımda 846 açlık ölümü vardı. Başarılı beslenme sonrası stok 24’e ulaştığında yeniden yemek veya beden yenilenmesi olmazsa stok tam bu adımda tükenir.

52.421. adımda kaydedilen kopyalar 52.800. adımda kesintisiz koşuyla eşleşti. Kişisel kayıt ayrı kalır.

### 005O · Bir sonraki başarılı beslenme veya ölüm

005N’nin eşit 24 kolundaki 192 başlangıç 52.800. adımdan 8.192 adım sürdü. Ek stok kararıyla aynı anda alınan yemek sonraki yemek sayılmadı. Karar anındaki ölüm dahil edildi.

- **Davranış.** Olağan oyunda 54.356, olay takibinde 54.427 ölüm oldu. Açlık ölümleri 84 azaldı, enerji ölümleri 155 arttı. Eş başlangıçlı 24 ve 25 adım tablolarına göre belirgin avantaj gösterilemedi.
- **Bellek.** Her bölümün sonunda her kolda 192/192 birey güvenli kaynağı doğru sıraladı. Tehlike belleği ve su öğrenmesi sürdü.
- **Yapı.** Olay takibini ve aşağıdaki yardımcı alıcıyı tasarımcı ekledi. Bireyler kendi karar tablolarını güncelledi. Kendiliğinden yeni bağlantı oluşmadı.

**İlk Dost · Ayrı öğretmen denemesi.** 106. grubun olay kopyası kolundaki ilk bireye yerel bir öğretmen programı eşlik etti. Gerçekleşen yemekten sonra ○ ve besin darbesinden sonra △ gösterdi. Ek alıcı 290 gözlemden sonra simgeyi olayla 325/325 eşledi. Simgeler olaydan sonra verildi. Dil edinimi veya geleceği tahmin gösterilmedi. Ana oyun kararlarına girdi verilmedi. Kopyanın oyun sayaçları ve denetlenen öğrenilmiş değerler öğretmensiz eşiyle aynı kaldı. Bu program yalnız simülasyon sırasında çalışır. İleride gerçek iletişim ihtiyacı ortaya çıktığında Türkçe öğretimini araştır. Ana oyunun sırasını bu yan deneme belirlemesin.

60.613. adımda kaydedilen kopyalar 60.992. adımda kesintisiz koşuyla eşleşti. Kişisel kayıt ayrı kalır.

### 005P · Enerji rezervi ve ek darbe maliyeti

005O olay kolunun 192 geçici başlangıcı 60.992. adımdan 8.192 adım sürdü. Ek hazırlıkta enerji 11’in altındayken yaklaşmayı engelleyen kural ve enerjiye göre ayrı deneyim biriktiren tablo sınandı. İki tanı koşulunda yalnız ek darbenin enerji bedeli kaldırıldı.

- **Davranış.** 005O’ya göre rezerv kuralıyla ek darbeler 708’den 422’ye indi. Enerji ölümleri 61 azaldı, açlık ölümleri 40 arttı. Net fark −21, %95 aralık [−55, +13]. Olağan ve rezerv kollarında 54.489’ar ölüm görüldü. Ek darbenin enerji bedelini kaldırınca 005O’da 188, rezerv kuralında 86 daha az ölüm oldu.
- **Bellek.** Her bölüm sonunda her kolda 192/192 birey güvenli kaynağı doğru sıraladı. İlk Dost’un sabit tablosu 633 yeni simgeyi doğru eşledi. Denetlenen oyun durumu öğretmensiz eşle aynı kaldı.
- **Yapı.** Tasarımcı ek stok karar tablosunu dört durumdan sekize çıkardı. Enerjiye göre öğrenme, aynı kapasitedeki rastgele ayrıma karşı üstünlük göstermedi. Birey kendiliğinden yeni bağlantı oluşturmadı.

68.805. adımdan kayıtla devam 69.184. adımda kesintisiz koşuyla eşleşti. **005Q için** DIBEKGOZ_005P.zip içindeki 005P_gecici_106–108 durumlarını koru. 106. grup son kol ilk kopya ve meta içindeki dost kaydını birlikte taşı. Bekleme ve doğrudan yaklaşmaya ek olarak enerji bedeli karşılığında korunaklı bir yol sun. Korunmanın ucuz ve pahalı olduğu koşulları karşılaştır. Kişisel kayıt ayrı kalır.

**Bu dosya oturumlar arasındaki devir kaydıdır.** Yeni bir ajan önce ana rotayı ve tabloyu, ardından son aşama kaydını ve ilgili kodu okusun. Bir oturumun konuşma geçmişine erişim gerekmemeli. Öneri, uygulanmış özellik ve gözlenen sonuç ayrı tutulmalı. Canlı duruma erişilemiyorsa son adım sayısını tahmin etme. Mevcut bireyin yerine yeni bir birey oluşturma.

## Ne yetiştirmek istiyoruz?

Dibekgoz’un ilk ihtiyacı bir tehlikeden kaçmak, enerji bulmak ya da geçmişteki bir işareti hatırlamak olabilir. Dil, ileride iletişim gerektiren bir dünya ortaya çıktığında gündeme gelebilir. Başlangıçta hazır bir dil modeli, sözlük veya metin eğitimi gerekmiyor.

Uzun vadeli hedef, deneyiminden neyin önemli olduğunu seçen, başarısız bir kararın ardından davranışını değiştiren, önceki kazanımlarını koruyan ve yeni sorunlar karşısında kendi öğrenmesini yönlendirebilen bir sistemdir. Bir oyunun kazanılması bu hedeflerin tümüne ulaşıldığı anlamına gelmez.

### Değişmeyecek ilkeler

- **Tek birey devam eder.** Yeni oyun aynı bireyin hayatına eklenir. Deney bittiğinde en iyi eski sürüme dönülmez. Oyun içindeki ölümün hangi çevre değişkenlerini sıfırladığı baştan tanımlanır. Öğrenilmiş durum korunur.
- **Öğrenme açık kalır.** Birey çalışma sırasında ve gerekirse dinlenme sırasında değişebilir. Oturumu durdurmak yalnızca zamanı durdurur. Kalıcı olarak dondurulmuş bir gövde üzerine kurulmayacağız.
- **İhtiyaç yapıyı belirler.** Başlangıç için tek hücre kadar basit bir düzenek de tehlikeye duyarlı bir işlev de düşünülebilir. Katman, nöron, ağırlık, parametre sayısı, matris çarpımı, dikkat, Transformer ve öğrenme kuralı önceden sabitlenmez. Her biri kullanılabilir, değiştirilebilir veya tamamen kaldırılabilir.
- **Biyoloji fikir kaynağıdır.** Amigdala, hipokampüs ve uyku işlevlerini araştırabiliriz. İnsan beyninde adı olmayan bir çözüm de işe yarıyorsa incelenir. Yapının kendiliğinden büyümesi için hangi değişimlerin mümkün olduğu ve maliyetleri ayrıca tasarlanmalıdır.
- **Oyun seçilim baskısı kurar.** Hayatta kalma, kaynak kullanımı ve uyum hangi davranışların işe yaradığını belirler. Tek bireyin deneyimle öğrenmesini ve bir popülasyonda kalıtsal seçilimi ayrı kavramlar olarak kullanıyoruz. Henüz bir popülasyon kararı yok.
- **Her şey Türkçe yürütülür.** Açıklamalar, kararlar, yorumlar, deney adları, kullanıcı iletileri ve sonuçlar Türkçedir. Dış araçların zorunlu adları ve tarihsel kayıtların özgün tanımları korunur.

## Nereden geldik?

Aşağıdaki çalışmalar önceki AkbasCore depolarına aittir. Dibekgoz’un bu yeteneklerle doğduğu varsayılmayacak.

| Önceki aşama | Bugüne taşıdığımız soru veya gözlem |
|---|---|
| [TEST709](https://github.com/ceceli33/titan-cognitive-core-v3/blob/main/709.log)–730 · Fiziksel sayısal bellek | Deneyim sayısal olarak nasıl saklanır ve yeniden açılır? |
| TEST732–736 ve 741–743 · Geri besleme ve hiyerarşi | Önceki deneyimin çıktısı yeni öğrenmeye nasıl katılır? Tekrarın hangi biçimleri yararsız kalır? |
| TEST757 ve 760–763 · Birleştirme | Bağımsız deneyimleri birlikte kullanırken kaynak sınırları nasıl korunur? |
| TEST779, 841 ve 901 · Güncelleme, adresleme ve ilişkiler | Geçmiş ile güncel bilgi nasıl ayrılır? Ayrı izlerden ilişki nasıl kurulur? |
| TEST906 · Seçici bellek | Bağımsız çocuk kartuşun okunması sınandı. Hangi deneyimin değerli olduğunu kendiliğinden seçme sorusu açık kaldı. |
| TEST957–961 · Belleği yeniden kullanma ve değerlendirme | Saklanan bilginin karara etkisini ve sistemin kendi kararını sınamasını ayrı izle. |
| DRA-50 · İkinci nesil MASTER | Doğrudan kararda 1/3, yeni bellek üretiminde 3/3, MASTER üzerinden bağımsız kararda 4/4. Kanıt seçimine insan yön verdi. Özerk konsolidasyon açık bir hedeftir. |
| TEST962–963 · Saklama kararı | Bir kaydı okuyabilmek, gelecekte gerekecek kayıt çiftini seçmeye yetmedi. |

### Önceki serinin kapanışı

[TEST963 REV3 kodu](https://github.com/ceceli33/titan-cognitive-core-v4/blob/main/TEST963_T4_REV3.py) · [Gerçek koşu günlüğü](https://github.com/ceceli33/titan-cognitive-core-v4/blob/main/963.log)

Resmî hüküm `NO_CHAIN`. Beş adayın hiçbiri ilk seçim koşulunu karşılamadı. İkinci nesil aşaması çalışmadı. Fiziksel bellekte tekil adres sorularının resmî puanı 12/24 oldu. Sonradan yapılan incelemede 24 yanıtın tümünde beklenen içerik gövdesi bulundu. Yanlış sayılan 12 yanıtta `RECORD:` öneki eksikti. Ayrı öz sınamada 21 yanıtın tamamı belirsizlik bildirip mevcut seçimi korudu.

Dibekgoz’a kalan soru şudur. **Bir hata, sonraki kararı değiştirecek öğrenme sinyaline nasıl dönüşür?** Bu sonuçlar kullanılan model ve düzenekle sınırlıdır. Transformer’ın bütün biçimleri hakkında genel bir hüküm vermiyoruz. Yeni çalışma 001 ile başlar.

## Bir oyun nasıl seçilir ve ne zaman bırakılır?

Her dünya bir ihtiyaç doğurmalı. Önce o dünyada en ucuz çözümü ara. Hep aynı eylem, sabit bir rota, rastgele seçim, ekranın köşesindeki bir renk veya adım sayısı yeterliyse oyun hedeflediğimiz beceriyi gerektirmiyor olabilir. Önce dünyayı düzelt. Basit ve genellenebilir bir çözüm gerçekten işe yarıyorsa onu koru.

1. Bireyin hangi bilgiyi gördüğünü, hangi eylemleri yapabildiğini ve her eylemin bedelini yaz. Ortamın bildiği gizli doğru cevabı bireye verme.
2. Oyunun zorunlu kılmasını istediğin tek beceriyi seç. Mevcut bireyin nerede zorlandığını gözle.
3. Oyun başlamadan önce başarı ölçüsünü, deneme bütçesini ve daha önce görülmeyen koşulları belirle. Aynı oyunu ezberleyerek geçmeyi yeni duruma uyumdan ayır.
4. Yalnızca gözlenen eksiğe karşılık gelen en küçük değişikliği dene. Sonraki karar, yaşam süresi, enerji ve hesaplama maliyetine bak. Gerektiğinde bireyin kendi iç yapısını değiştirmesine izin veren mekanizmaları araştır.
5. Beceri yeni koşullarda da işe yarıyorsa oyunu etkin eğitimden çıkar. Kazanımı sonraki dünyaya taşı. Eski oyunun görüntülerini veya koşu geçmişini biriktirme. Gerekirse kısa bir yeniden sınama için oyunun kurallarını koddan üret.
6. Sonraki oyunu elde kalan eksik belirlesin. Oyun sayısı, sırası ve bitiş tarihi açık.

Açık kaynak oyunlardan yararlanılabilir. Önce lisansı, işlemci maliyetini, görüntü çizmeden çalışabilmeyi, gözlem sınırlarını ve ortamın durdurulup geri yüklenebilmesini incele. Çok küçük bir dünya ihtiyacı karşılıyorsa oradan başla.

### 001 · İki su kaynağı

**Tamamlandı.** İlk tasarım soruları ve uygulama sonuçları aşağıda.

Birey her turda aynı kavşaktan başlar. İki kaynaktan biri su verir, öteki enerji kaybettirir. Başlangıçta verimli taraf rastgele belirlenir. Birkaç tur boyunca aynı kalır, sonra önceden kestirilemeyen bir anda değişebilir. İki tarafın görünümü aynıdır. Birey ancak seçim yaptıktan sonra sonucu alır. Kaynağın gerçek durumu, değişim sayacı ve rastgelelik bilgisi gizlidir.

İlk soru, bireyin son deneyiminden yararlanıp verimli kaynağa geri dönmesi ve koşullar değişince eski tercihinden vazgeçebilmesidir. İlk denemede doğru tarafı bilmesi beklenmez.

- Önce hep sola gitme, rastgele seçim ve başarıda kalıp kayıpta taraf değiştirme davranışlarını karşılaştır. Sonuncusu belleği olan basit bir karşılaştırma kuralıdır. Bireye hazır çözüm olarak yükleme.
- Aynı gözlem altında farklı geçmişlerin farklı eylemleri avantajlı kıldığını kontrol et. Sürekli bir tarafta kalmanın kazandırdığı bir dünya kurma.
- Ortalama yaşam süresini, beklenmedik değişimden sonra toparlanma süresini ve yeni başlangıçlardaki enerji kazancını izle. Başlangıç enerjisi, bedeller ve geçiş eşiği ilk ortam denemesinde belirlenecek.
- Bu oyun tek bir kısa iz ile çözülürse o iz yeterlidir. Öğrenilmiş bir davranışla tasarımcının yazdığı davranışı ayrı kaydet. Yeni bir bellek birimi için yeni bir ihtiyaç bekle.

### 001 sonuçları ve yorum

Dünya iki yönden birine su verir. Her tur sonunda %10 olasılıkla yön değişir. Su +1, susuzluk −2 enerji getirir. Enerji tavanı ve yenilenme değeri 12’dir. Ölümde yalnız enerji yenilenir. Birey enerjiyi, doğru yönü, zamanı ve değişim bilgisini görmez.

İlk öğrenen yapı beş satırlı bir sayım tablosudur. Başlangıç ve önceki yön × sonuç için ayrı satırlar vardır. Her yönün su ve deneme sayıları deneyimle güncellenir. Birey düzeltilmiş başarı oranı yüksek yönü seçer, eşitlikte veya %5 keşif sırasında rastgele davranır. Hangi durumda kalacağı veya döneceği öğretilmedi. İzin biçimini ve öğrenme işlemini biz tasarladık. Sinir ağı, kendiliğinden yapı büyümesi ve uyku henüz yok.

Her yöntem aynı 64 ortam akışında 512 alışma turu ve 1.024 ölçüm turu geçirdi. Ölçüm başında enerji yenilendi, öğrenme sürdü. Bunlar geçici deneylerdir. Kişisel bireyin yaşamı ayrıdır.

| Yöntem | Su bulma | Tur başına ham enerji | 1.024 turda ortalama ölüm | Bağımsız kaynakta su bulma |
|---|---:|---:|---:|---:|
| Hep sol | %49,89 | −0,503 | 68,72 | %49,76 |
| Rastgele | %50,13 | −0,496 | 47,05 | %49,75 |
| Hazır kal veya değiştir kuralı | %90,02 | +0,700 | 0 | %50,03 |
| İz olmadan öğrenme | %51,78 | −0,447 | 62,08 | %49,80 |
| Yalnız önceki yön | %50,76 | −0,477 | 61,31 | %50,02 |
| Önceki yön ve sonuç | **%87,92** | **+0,637** | **0** | **%50,06** |

Ölçütler en az %80 su bulma, basit ve eksik izli kolların en iyisine en az 20 yüzde puanı fark ve %50 değişim ortamında %47–53 aralığıydı. Üçü de geçti. Arada yeniden değişim olmadığında kaynak değişimini izleyen ikinci seçimde başarı %97,53 oldu. Hazır kural bu oyunda daha yüksek başarı sağladı. İlk kazanım, geçmişin bilgi taşıdığı koşullarda küçük bir izden yararlanarak davranış öğrenmek.

### Çalıştırma ve devam

Dosyayı indirip bulunduğu klasörde şu komutu çalıştır. Geçici karşılaştırma kişisel kayda dokunmaz.

```bash
python DIBEKGOZ_001.py
```

Kendi bireyini başlatmak isteyen dış araştırmacı boş bir yerel klasörde ilk komutu bir kez, sonraki oturumlarda ikinci komutu kullanır.

```bash
python DIBEKGOZ_001.py --kip dogum --adim 4096
python DIBEKGOZ_001.py --kip devam --adim 1024
```

Kişisel birey için Colab’da dosya /content altındayken yalnız devam komutunu kullan. Bu komut canlı durumu ilerletir. 002 hazırlığı için çalıştırma.

```python
%run /content/DIBEKGOZ_001.py --kip devam --drive --adim 1024
```

Kayıt adı `Dibekgoz_guncel.json`. Drive kipinde ana dizinde, yerelde çalışma klasöründedir. Varsayılan deneme Drive istemez. Kişisel kayıt yoksa veya bozuksa devam durur. Tek oturum kullan. Her 512 adımda ve oturum sonunda geçici dosya doğrulanıp güncel kaydın yerini alır. Kesintide kilit kalırsa diğer yazıcının kapandığını doğrulamadan kilidi kaldırma.

CPU’da 2.048 + 2.048 adım iki ayrı süreçte kesintisiz 4.096 adımla bayt düzeyinde eşleşti. Bozuk kayıt ve ikinci doğum reddedildi. İlk durum Drive’a aktarıldı ve geri okundu. Colab üzerinden bağlanma, Drive üzerinde dosya değişimi, hizmetin geçmiş sürüm saklama davranışı ve başka işlemciler henüz sınanmadı.

### 002 · Hangi bildirimi saklamalı?

[Deney kodu](DIBEKGOZ_002.py) · İlk deneme 23 Aralık 2026 · Kişisel kayda yazmaz.

001'de arada yeni bir su kararı yoksa son iz olduğu gibi kalıyor. Boş bir bekleme bu yüzden kontrol olarak kullanıldı. Bu beklemede dünya zamanı ve enerji ilerlemez. Gerçek bir zaman gecikmesi modellenmedi. İkinci koşulda sonucun üzerine bağımsız bir bildirim yazıldı. Bu, deney için eklenmiş bir müdahaledir.

**Yeni ihtiyaç.** Her seçimden sonra aynı yönü bildiren iki kanal var. Bir kanal gerçek sonucu, diğeri yazı tura sonucunu bildiriyor. Sıraları her tur değişiyor. Güvenilir kanal 64 akışın yarısında birinci kimliğe, yarısında ikinci kimliğe ait. Tek akış içinde sabit. Bu kimliğin hangisi olduğu seçiciye verilmiyor.

001'in yön tablosu gerçek su sonucuyla güncellenmeye devam ediyor. Yeni seçici yalnızca sonraki kararda hangi bildirimin iz olarak kalacağını belirliyor. Her kanalı önce sekiz kez dener. Sonraki turda su bulunup bulunmadığını önceki kanal tercihine yazar. İki başarı sayısı ve iki deneme sayısıyla düzeltilmiş oranları karşılaştırır, %5 keşif yapar. Bildirim içeriğini değerlendirmez. Tasarladığımız bu işlem, sabit koşullarda hangi kaynağın daha yararlı olduğunu öğrenir.

Her kolda aynı başlangıç tablosundan 64 geçici koşu yapıldı. Oyun, enerji, son iz ve rastgele sayı akışları ölçüm düzenine göre yeniden başlatıldı. 512 alışma ve 1.024 ölçüm turu boyunca öğrenme sürdü. Ölçüm başında enerji ve ölüm sayısı yenilendi. Kişisel bireyin yaşamı bu sayılarla ilerlemedi.

| Sonraki kararda kullanılan iz | Su bulma | 1.024 turda ortalama ölüm |
|---|---:|---:|
| 001 olağan akış | %88,02 | 0,03 |
| Boş bekleme | %88,02 | 0,03 |
| Rastgele bildirim üzerine yazılıyor | %49,70 | 47,80 |
| İlk gelen | %68,98 | 8,59 |
| Son gelen | %69,00 | 8,84 |
| Hep aynı kanal | %68,71 | 24,11 |
| Deneyimle seçilen kanal | **%87,02** | **0,05** |

Güvenilir kaynağı seçme oranı ilk 16 zorunlu denemede %50, ölçümde %97,49. Su yönü her tur bağımsızken başarı %49,80. Yeni 64 ortamda seçici kapatılıp 001'e dönüldüğünde su bulma oranı hem 001 kontrolünde hem 002 sonrasında %87,95 oldu.

Ölçütler geçti. Su bulma en az %80, güvenilir kanal seçimi en az %90, sıraya veya sabit kimliğe göre en iyi seçimin en az 10 yüzde puanı üzerinde, bağımsız dünyada %47–53. Ek geri dönüş denetiminde izin verilen düşüş 2 yüzde puanıydı. Sonuç, bu oyunda güvenilir kaynağı öğrenmenin faydasını gösterir. Genel bir önem değerlendirmesi veya zamanla değişen güvenilirliğe uyum henüz sınanmadı.

**Yeniden çalıştırma.** İki Python dosyasını aynı klasöre koy. Aşağıdaki komut ilk 4.096 adımı bellekte yeniden üretip karşılaştırmayı çalıştırır. Özel hesap gerekmez.

```bash
python DIBEKGOZ_002.py
```

İsteğe bağlı `--kayit Dibekgoz_guncel.json` seçeneği 001 biçimindeki bir yerel kaydı yalnız okur. İlk özel kayıtla ve sıfırdan çalıştırmada çıktı aynıydı. İlerleyen kayıtlarla farklı sonuç çıkabilir. 002 için canlı devam komutu henüz yok.

### 002B · Bir zamanlar güvenilir olan kanal bozulursa

Önceki üç dosyayı aynı klasöre indir. `python DIBEKGOZ_002B.py` komutu başlangıcı yeniden üretir. `--kayit` ile yerel 001 kaydı yalnız okunur. Ara durumlar geçicidir. 001'den alınan öğrenme tablosu korunur. Her bağımsız akışın başında 002'deki gibi iz ve ortam yeniden kurulur. Kaynak değişirken enerji, öğrenme veya zaman sıfırlanmaz. Birey değişim zamanını ve doğru kanalı görmez.

64 akışta 1.024 bildirimden sonra güvenilir kanal bir kez tersine döner. Her sütun geçişten itibaren birikimli güvenilir kanal seçimidir. Su ve ölüm, ilgili tercihlerin sonraki turdaki sonuçlarıdır.

| Yöntem | İlk 16 | İlk 64 | İlk 256 | İlk 1.024 | Su, 1.024 | Ortalama ölüm |
|---|---:|---:|---:|---:|---:|---:|
| 002 birikimli sayaçlar | %2,3 | %2,6 | %2,5 | %7,1 | %52,7 | 42,83 |
| Kanal sayımı 32’ye ulaşınca yarılama | %3,4 | %25,1 | %67,8 | %89,9 | %84,0 | 3,25 |
| Her kayıpta kanal değiştirme | %75,8 | %78,9 | %79,9 | %80,3 | %80,4 | 1,50 |
| Biriken enerji kaybına göre değiştirme | %37,4 | %81,2 | %93,8 | %97,6 | %86,9 | 0,88 |

Son kolun karar kuralını araştırmacı belirledi. Su yoksa yük 2 artar, su varsa 1 azalır, sıfırın altına inmez. Yük 7'ye ulaşınca diğer kanala geçip yükü sıfırlar. Eski yön öğrenmesi sürer. Bu kuralda kanalın ömür boyu başarı sayıları tercihi belirlemez. Kendiliğinden gelişen unutma gösterilmedi.

Ayrı 64 akışta değişim anını farklılaştırınca ilk 256 tercihte doğru kanal %94,8, su %86,2 oldu. Bağımsız su yönünde başarı %49,8. Yeni ortamlarda 001'e dönüşte tüm yöntemler %87,95 su buldu. Dört yöntemde değişim öncesi geçici dosyadan açılışla 1.024 adım eşleşti. Eski seçici üç akışta 002 ile aynı durumu üretti.

**Açık risk.** İlk ölçütler iki geçiş panelinde 256 seçimde en az %90 doğru kanal ve %80 su, sabit ortamda en az %85 su, bağımsız ortamda %47–53 su ve 001'e dönüşte en az %85,95 su idi. Yalnız kayıp sayacı geçti. Ölüm sayısı bu ölçütlere dahil edilmemişti.

Sabit dünyada kayıp sayacı %87,4 su bulurken toplam 56 ölüm, eski seçici %86,8 su bulurken 3 ölüm görüldü. Kayıp sayacı güvenilir kanalı 64 defa terk etti. Bu anların tamamında enerji 5 veya daha düşüktü. 56 ölümün 54'ünde son karar güvenilmez kanalın izini kullandı. Bu gözlemden hareketle bir sonraki denemede yaşam kaybı ayrı bir geçiş koşulu olacak.

### 002C · Risk ve yanlış kaynağa geçiş

Her iki deneme için 001, 002, 002B, 002C ve 002C_EK dosyalarını aynı klasöre koy. `python DIBEKGOZ_002C.py` ve `python DIBEKGOZ_002C_EK.py` komutlarını çalıştır. İsteğe bağlı `--kayit` yalnız 001 biçimini okur. Her panelde 64 ayrı akışta 1.024 ölçüm kararı vardır. Ölüm sayıları toplamdır ve aynı akışta birden fazla ölüm olabilir.

**İlk deney.** İlk 256 tercihte en az %90 doğru kanal ve %80 su, sabit ortamda en az %85 su, bağımsız ortamda %47–53 su, 001'e dönüşte en az %85,95 su istedik. Akış başına ortalama ölüm sınırı sabit ortamda 0,10 ve iki değişim ortamında ayrı ayrı 0,25 idi. Hiçbir kol hepsini geçmedi.

| Yöntem | Sabit ölüm | Tek geçişte ölüm | Farklı zamanda geçişte ölüm |
|---|---:|---:|---:|
| 002 birikim | 3 | 2727 | 2646 |
| 002B yük | 48 | 58 | 56 |
| Düşük enerjide geçiş eşiğini 7'den 9'a çıkar | 13 | 17 | 22 |
| Yalnız bildirimler ayrışınca kanıt biriktir | 30 | 17 | 24 |
| Ayrışmada düşük enerjide daha erken geç | 24 | 28 | 23 |

002B yükü enerjiyle ters yönde değişiyor. Bu yüzden düşük enerjide geçiş görmek kuralın beklenen bir sonucu. Yükle enerji arasında ilişki görmek, enerjiye dayalı ek bir birimin gerekliliğini göstermez.

**Ek deney.** Ayrı akışlar kullandık. 001 gerçek su sonucunu zaten alıyor. 002 bu izi seçilen dış bildirimle değiştiriyor. Bu müdahaleyi kaldıran iç iz kontrolü ile gerçek sonucu ayrıca seçiciye veren bir tutarlılık kuralını karşılaştırdık. Kural kanalını önceden seçer. Bildirim bireyin aynı turda yaşadığı sonuçla çelişirse yalnızca gelecek tercih değişir. Bu tasarımda bir kanal daima doğrudur. Kuralı biz yazdık. İlk deneyle bilgi erişimi farklıdır.

| Yöntem | Sabit ölüm | Tek geçişte ölüm | Farklı zamanda geçişte ölüm | Tek geçişte su |
|---|---:|---:|---:|---:|
| 002B yük | 47 | 63 | 52 | %87,0 |
| 001 iç iz korunuyor | 1 | 2 | 3 | %88,0 |
| Aynı turla tutarlılık | 1 | 2 | 3 | %87,9 |
| Bir önceki turla hatalı eşleşme | 518 | 495 | 478 | %75,4 |

Tek geçişte tutarlılık kuralı ilk 256 tercihte %99,2 güvenilir kanal seçti. Bağımsız dünyada 1.024 tercihte %99,8 güvenilir kanal seçmesine rağmen su bulma %49,6 idi. Doğru bilgi ancak gelecekle ilgiliyse işe yarıyor. Ek deneyin 001'e dönüşü tüm kollarda %87,92. Geçici dosyadan 1.024 adım devam eşleşti. Mevcut oyunda dışarıdan gelen bilgi iç deneyime ek yarar sağlamadı. Kişisel bireyde 001 korundu.

### 003 · Önceki deneyim ve dış işaret

[003 dosyasını](DIBEKGOZ_003.py) ve [001 dosyasını](DIBEKGOZ_001.py) aynı klasöre koy. `python DIBEKGOZ_003.py` ilk 4.096 adımı yerelde yeniden oluşturur. İsteğe bağlı `--kayit` yalnızca 001 biçimindeki dosyayı okur. Drive'a yazmaz. Özel kayıt ve yerel başlangıç aynı çıktıyı verdi.

Su her adımda %50 olasılıkla taraf değiştiriyor. Karardan önce gelen iki değerli işaret, tarafın değişip değişmeyeceğini %90 doğrulukla bildiriyor. Akışların yarısında işaretin anlamı ters. Anlam aynı akış içinde sabit. Bireye anlamı, değişim bilgisi ve doğru taraf verilmez. 001'in seçim ve sayım yöntemi korundu. Önceki yön ve sonucun dört olasılığını iki işaretle eşleyen sekiz satırı biz ekledik. Bu durumda hangi yöne gidileceği deneyimle öğrenildi.

Her grupta aynı koşullara maruz kalan beş yöntem, 64 ayrı geçici akış, 512 alışma ve 1.024 ölçüm adımı var. Ölçüm başında enerji yenilenmedi. Öğrenme devam etti. Her satırda iki ayrı grubun sonuçları aynı sırayla verildi.

| Yöntem | Su bulma, grup 1 / grup 2 | Ölçümde toplam ölüm, grup 1 / grup 2 |
|---|---:|---:|
| Önceki yön ve sonuç | %50,04 / %49,95 | 3041 / 3051 |
| Yalnız işaret | %50,11 / %50,44 | 3029 / 2984 |
| Önceki yön, sonuç ve güncel işaret | **%88,01 / %88,00** | **1 / 0** |
| Bağımsız rastgele işaret ve önceki deneyim | %49,77 / %50,25 | 3080 / 3006 |
| Bir adım gecikmiş işaret ve önceki deneyim | %50,35 / %50,07 | 2991 / 3033 |

Birleşik yöntem ilk 16 adımda %67,48 ve %67,19 su buldu. Alışma sırasında 3 ve 10 ölüm daha oldu. Aynı yöntemde işaret anlamının iki yönünde de ölçüm başarısı en az %87,93. İşaret kaldırılıp 001'in eski satırlarına yönlendirildiğinde başarı %87,95 ve %88,07 oldu. Bu yönlendirme kodla sağlandı. Geçici kayıttan devam 1.024 adımda eşleşti.

İki grup da şu eşikleri geçti. Her işaret anlamında en az %80 su, en iyi kontrolün en az 20 yüzde puanı üzerinde başarı, akış başına en fazla 0,25 ölçüm ölümü, kontrollerde %47–53 ve 001'e dönüşte en az %85,95 su. Sonuç bu oyunda iki bilgi kaynağını birlikte kullanmanın yararını gösteriyor. Yeni bellek yapısının kendiliğinden geliştiği veya öğrenilen ilişkinin kişisel kayda geçtiği anlamına gelmiyor.

### 003B · İşaretin anlamı değişip geri dönerse

001, 003, 003B ve 003B_EK dosyalarını aynı dizine al. `python DIBEKGOZ_003B.py` ve `python DIBEKGOZ_003B_EK.py` komutlarıyla çalıştır. İsteğe bağlı `--kayit` yalnız 001 biçimini okur. Geçici dosyadan devam ve ana deneyde 003 eşliği geçti. Ana deney özel kayıtla ve sıfırdan aynı çıktıyı üretti.

Her panel 64 akıştır. Sabit ortamda anlam korunur. Dönüş panelinde 1.024 alışma adımından sonra işaretin anlamı tersine döner. 1.024 adım sonra ilk anlam geri gelir. Üçüncü panelde değişim anları farklıdır. Değişim anı bireye bildirilmez. Geçiş sırasında dünya ve enerji sıfırlanmaz. Boş tablo kontrolü kendi kuralıyla üç ardışık hatada işaret satırlarını temizler. Diğer kolların da dünya takvimine erişimi yoktur.

| Ana deney, dönüş paneli | Ters anlamda su | Eski anlama dönüşte su | İki ölçüm döneminde toplam ölüm ayrı ayrı |
|---|---:|---:|---:|
| Birikimli 003 | %42,05 | %59,47 | 4162 / 3039 |
| 16 kullanıma ulaşan sayımları yarıla | %73,30 | %74,77 | 1158 / 1107 |
| Üç hatada boş tablo | %86,36 | %86,03 | 107 / 113 |
| Üç hatada diğer tabloyu aç | %63,52 | %84,90 | 2059 / 339 |
| Üç hatada işaret satırlarını değiştir | %86,13 | %86,76 | 193 / 153 |

**Ek deney ayrı akışlar ve oyuna özgü bir önbilgi kullanır.** Yalnız iki taraf ve tek su olduğu için yapılan seçim ile sonucundan gerçek taraf çıkarılabilir. Önceki ve şimdiki tarafın ilişkisi, işaretin anlamı için bir oy verir. Bu dönüşümü araştırmacı tanımladı. Seçim 003 tablosu yerine bu yorumdan üretilir. Bu nedenle yöntemlerin farkı tek başına unutma etkisi sayılmaz.

−3 ile +3 arasında tutulan sayaçta eşitlik önceki yorumu korudu. Dönüş panelinde ilk 16 kararda %66,21, ilk 64’te %84,11, ilk 256’da %88,57 ve 1.024 kararda %89,71 su bulundu. Eski anlam geri geldiğinde 1.024 kararda %89,57. İki dönemde 13’er ölüm oldu. Aynı çıkarımın sınırsız sayacı ters anlamda %11,09’da kaldı. Rastgele işaret kontrolü %49,80 aldı. 001'e ayrı dönüşte %88,25 elde edildi. Önceki anlama yeniden uyum, doğrudan eski bir kaydın çağrıldığını göstermez.

Ölçüt her dönem için 1.024 adımda en az %85 su, değişimde ilk 256 adımda en az %80 su, 001’e dönüşte en az %85,95 su idi. Dönem başına 64 akışta toplam ölüm sınırı sabit dünyada 6, değişimde 16 idi. ±3 kolunda sabit dünyadaki iki dönemde 10 ve 1 ölüm oldu. Sonradan ayrı akışlarda denenen, eşitlikte son oyu kullanan kolda 9 ve 3 ölüm görüldü. Alışma ölümleri ayrıca yazılır. Hiçbir kol tüm ölçütleri geçmedi.

### 003C · Geçici yanılma ve değişen işaret

[003C](DIBEKGOZ_003C.py) dosyasını 001, 003, 003B ve 003B_EK ile aynı klasöre koy. `python DIBEKGOZ_003C.py` çalıştır. İsteğe bağlı `--kayit` parametresi 001 dosyasını yalnız okur. Her dönemde 64 akış ve akış başına 1.024 ölçüm kararı var.

**Tanı.** 003B ek deneyindeki ±3 sayacının sabit ortamında ilk 10 ölüm ve ikinci dönemdeki 1 ölüm yeniden üretildi. Aynı işaret gürültüsünde karar öncesi doğru anlamı dışarıdan veren tanı kolunda sayılar 1 ve 0 oldu. İlk dönemde 65.536 kararın 28'inde yorum yanlıştı. Bunların 24'ü doğru anlamı kullanan kola göre ek hata, 4'ü gürültüyü tesadüfen telafi eden başarıydı. İlk 10 ölümün hepsinde son karar yanlış yoruma dayanıyordu. Enerji geçmişleri ayrıştığı için iki koldaki ölüm farkı tek tek olayların nedenini vermez. Tanı bilgisi aday yöntemlere verilmedi.

**Kural.** 003B ek deneyinin iki yönlü dünya varsayımı korunur. Üç ardışık başarısızlıkta diğer anlam denenir. İlk deneme su getirirse yeni yorum sürer, getirmezse eski yoruma dönülür. Bu kuralı tasarımcı belirledi. Eşik veya deneme süresi öğrenilmedi.

| Ana grup, toplam ölüm | Sabit ilk / ikinci | Anlam değişti / geri döndü | Değişken zamanlı geçiş / dönüş |
|---|---:|---:|---:|
| 003B ±3 | 7 / 7 | 9 / 9 | 8 / 9 |
| Üç hatada koşulsuz değiştir | 62 / 44 | 58 / 51 | 61 / 54 |
| Tek kararlık deneme | 4 / 4 | 12 / 7 | 14 / 11 |
| Ayrı akışlarda tek kararlık deneme | 3 / 2 | 15 / 10 | 14 / 14 |

Ana grupta işaret değiştiğinde ilk 16, 64, 256 ve 1.024 kararda su bulma sırasıyla %71,09, %84,72, %88,46 ve %89,52. Eski anlama dönünce %89,48. Tek kararlık deneme 003B ölçütlerini iki grupta da karşıladı. Sabit dünyada ±3'e göre ölüm azaldı, değişken zamanda arttı. 001’e ayrı dönüşte iki grubun en düşük sonucu %87,91. Yeni yorumun sonucunu beklerken geçici dosyaya yazıp açınca 1.024 adım eşleşti. Kişisel birey değiştirilmedi.

### 003D · Deneyimden yöntem seçimi

[003D](DIBEKGOZ_003D.py) ve 001 aynı klasördeyken `python DIBEKGOZ_003D.py` çalıştır. [Geri dönüş denetimi](DIBEKGOZ_003D_GERI.py) ayrıca 003, 003B, 003B_EK ve 003C dosyalarını kullanır. Komutu `python DIBEKGOZ_003D_GERI.py`. İkisi de isteğe bağlı `--kayit` ile 001 dosyasını yalnız okur. 003D ana deneyinde özel başlangıç ile sıfırdan çalıştırma çıktıları aynıydı.

**İşlem.** Hata eşiği 1–5 ve deneme süresi 1–2 olmak üzere on ayar var. Önerilen yorum ilk başarısız denemede geri alınır. Her karar öncesi sadece geçmiş sonuçlardan en düşük maliyetli ayar seçilir. İki yönden tam biri su verdiği için öbür eylemin sonucu da çıkarılabilir. Tüm adayların kendi enerji ve deneyim sayımları bu yolla güncellenir. Eski maliyetin yaklaşık 127/128'i korunur. Başarısızlık bir, ölüm ek 12 birimdir. Eşitlikte mevcut tercih korunur. Aday kuralları, maliyet ve indirim elle belirlendi. Seçiciye hangi dünyada olduğu verilmedi. On aday ek hesaplama gerektirir. Karşıt eylem sonucunu tam çıkarma varsayımı başka oyunlara otomatik taşınamaz.

İki ayrı grupta 64 akış, her akışta 1.024'er kararlık dört dünya var. İşaret hatası ve anlam değişimi olasılıkları sırasıyla sabitte %14 ve %0, hızlıda %2 ve %12, seyrek ortamda %10 ve %0,3, orta ortamda %5 ve %6. Dünyalar arasında sıfırlama yok. Her grup 262.144 karar içeriyor. Ölümler oyun içi yenilenmeler dahil toplamdır.

| Yöntem | İlk grup su / ölüm | İkinci grup su / ölüm |
|---|---|---|
| 003C ayarı (3,1) | %82,048 / 1212 | %82,125 / 1091 |
| En iyi sabit (2,2) | %84,085 / 330 | %84,129 / 351 |
| Deneyimden seçici | **%85,616 / 199** | **%85,610 / 178** |

Hızlı dünyada (1,1) tercihi her iki grupta %88,9. Aynı kararları veren (1,2) ile eşitlikte sıra etkilidir. Sabit dünyada seçici 45 ve 33 ölüm, 003C ise 30 ve 20 ölüm gördü. Karma ortalama her dünyada üstünlük anlamına gelmez.

**Eski ölçütler.** 003C ana akışları tekrarlandığında sabit iki dönemde 003C 4/4, 003D 3/4 ölüm gördü. Tek geçiş ve dönüşte 12/7 ile 13/8, zamanı değişen geçiş ve dönüşte 14/11 ile 17/15 oldu. İzin verilen 16 ölüm bir dönemde aşıldı. Burada eğik çizgi iki ayrı dönem sayısını ayırır.

001 kopyasının aktarım anındaki tam durumu korundu. Geçici dosyadan açılınca sonraki 2.048 adım eşleşti. 003D sırasında eski sayım tablosu güncellenmedi. 001'e aynı iz ve rastgelelik başlangıcıyla dönünce 1.024 adım eşleşti. Bu, ayrı saklanan eski tablonun korunmasıdır. Kişisel bireyin 003D'yi öğrendiği anlamına gelmez.

### 003E · Enerji farkı yöntemi değiştirmek için yeterli mi?

[003E](DIBEKGOZ_003E.py), 001 ve 003D dosyalarını aynı klasöre koy. `python DIBEKGOZ_003E.py` dört karma grup ve 003C dünyalarını, `python DIBEKGOZ_003E.py --ek` iki ek karma grubu çalıştırır. `--kayit` yalnız okunan 001 dosyasını seçer.

Her karma grupta 64 akış, her akışta 1.024'er adımlık dört dünya var. Dokuz yöntemin her biri aynı 1.572.864 karar anında değerlendirildi. Tek doğru taraf varsayımıyla 003D'nin aday puanları ortak yürütüldü. Her müdahale kendi enerjisini ve ölümünü ayrı izledi. Karar öncesi enerji 5 veya altındaysa müdahale edildi. Hızlı yöntem (1,1), sabırlı yöntem (3,1). Sanal kollarda tetikleyici 003D'nin o an seçtiği adayın enerjisi.

003D'de 9.944 yöntem değişiminin 9.841'inde gerçek ve sanal enerji farklıydı. 1.073 ölümün 568'inde seçilen adayın sanal enerjisi karar öncesinde 2'den büyüktü. Bu gözlem tek başına neden göstermiyor.

| Müdahale | Sabit | Hızlı | Seyrek | Orta | Toplam ölüm |
|---|---:|---:|---:|---:|---:|
| 003D | 196 | 293 | 201 | 383 | 1073 |
| Enerjisi en yakın aday | 208 | 366 | 242 | 508 | 1324 |
| Gerçek enerjiyle hızlı | 470 | 144 | 281 | 240 | 1135 |
| Gerçek enerjiyle sabırlı | 158 | 918 | 210 | 1084 | 2370 |
| Sanal enerjiyle hızlı | 378 | 174 | 220 | 278 | 1050 |
| Sanal enerjiyle sabırlı | 180 | 720 | 178 | 790 | 1868 |
| Gerçek enerji düşük ve seçilen hata eşiği en fazla 2 ise hızlı | 257 | 229 | 282 | 304 | 1072 |
| Gerçek enerji düşükken hızlı ve sabırlıdan maliyeti düşük olan | 250 | 276 | 240 | 379 | 1145 |
| Sabit 003C | 156 | 4493 | 195 | 1994 | 6838 |

İlk dört karma grubun her birinde ölüm sayısını azaltıp su kaybını en fazla 0,25 yüzde puanında tutma ölçütünü geçen olmadı. En düşük toplamı veren sanal hızlı kol son iki ek grupta 003D'nin 193 ve 159 ölümüne karşı 179 ve 178 ölüm gördü. Koşullu ve maliyet temelli kollar ilk sonuçlardan sonra eklendi.

003C tekrarında önce yanlış başlangıç dizisi yakalandı. Düzeltme sonrası 003D'nin dönem sayıları 3, 4, 13, 8, 17, 15 olarak yeniden üretildi. Gerçek enerjiyle sabırlı kol 4, 4, 10, 7, 12, 10 ile eski sınırları geçti, karma gruplarda geriledi. 003E kişisel kayıt biçimine geçiş içermez.

### 003F · Geçici gürültü ve işaret anlamının değişmesi

001, 003D, [003F](DIBEKGOZ_003F.py) ve [003F ek](DIBEKGOZ_003F_EK.py) dosyalarını aynı klasöre koy. `python DIBEKGOZ_003F.py` ve `python DIBEKGOZ_003F_EK.py` komutlarını çalıştır. Kısa karşılaştırma için ilkine `--grup es` ekle. İsteğe bağlı `--kayit` yalnızca 001 kaydını okur.

**Mekanizma.** İki yön ve tek su varsayımıyla her sonuç işaretin olası anlamına bir oy verir. Son 69 oy bir tam sayıda saklanır. Son 64 oy bir ve beş adım önceki karşılıklarıyla karşılaştırılır. En az 32 karşılaştırmada uzun aralıktaki uyuşmazlık oranı kısa aralığı en az 10 yüzde puanı aşarsa ikinci sınıf kullanılır. Aralıklar ve eşik tasarım kararıdır. Öğrenen kol her sınıfta sabırlı (3,1) ve hızlı (1,1) yöntemin son hatalarına göre tercih yapar. Dünya kimliği ve gizli değişim olasılıkları seçiciye verilmez.

| 64 akış × 1.024 ölçüm | Bir adımlık fark | Beş adımlık fark | Öğrenen kolun hızlı tercihi |
|---|---:|---:|---:|
| Sabit anlam, %10 işaret hatası | %18,02 | %18,17 | %0,04 |
| Her tur %15,3 anlam değişimi, %2 işaret hatası | %18,18 | %42,76 | %99,96 |

İlk 512 alışma turu bu tablonun dışındadır. İki dünya kısa aralıkta özellikle birbirine yakın olacak şekilde kuruldu. Yöntem her değişimi tek olayda kesin olarak teşhis etmez.

**Ana deney.** 21.000–24.000, 31.000 ve 33.000 başlangıçlı altı karma grupta toplam 1.572.864 karar. 003D 1.077, tek aralık 5.236, sabit iki aralık kuralı 1.546, iki sınıfta öğrenen kol 1.327 ölüm gördü. Öğrenen kol eski dünya sınırlarını geçti ama 003D'nin karma gruplardaki kaybını azaltamadı. Ana deneyde geçici dosyadan 2.048 adım devam ve eski 001 tablosuna dönüş eşleşti.

**Ek deney.** İki seçeneğe 003D eklendi. Aynı üç yöntemin maliyeti tek tabloda veya çevre sınıfına göre iki tabloda izlendi. Her hata bir, her ölüm ilave 12 birim maliyet getirir. Güncel kararın sonucu yalnız sonraki tercihleri etkiler. Dört ayrı karma grupta 1.048.576 karar ölçüldü.

| Yöntem | 34000 | 35000 | 36000 | 37000 | Toplam ölüm | Su |
|---|---:|---:|---:|---:|---:|---:|
| 003D | 161 | 175 | 149 | 155 | 640 | %85,68 |
| Tek tablo | 193 | 194 | 166 | 172 | 725 | %85,62 |
| İki tablo | 144 | 161 | 163 | 155 | 623 | %85,76 |

İki tablo, aynı seçeneklerle tek tabloyu dört grupta da geçti. 003D'ye göre iki galibiyet, bir eşitlik, bir kayıp var. İki tabloda eski altı dönemin ölüm sayıları 4, 6, 13, 10, 17, 11 oldu. Beşinci dönemde sınır 16. Ek karar tabloları için kalıcı kayıt biçimi henüz yok.

### 004 · Öğrenilebilir tehlike algısı

Biyolojik amigdaladan esinlenen işlevsel soru, bir olay zarar vermeden önce korunmayı öğrenmek ve gereksiz korunmayı bırakmaktır. Biyolojik bir organın benzetimi yapılmadı.

001, 003D, [004](DIBEKGOZ_004.py) ve [004 ek](DIBEKGOZ_004_EK.py) aynı klasörde olmalı. NumPy dışında ek paket yok. Her komut kişisel kayda yazmadan çalışır. İsteğe bağlı `--kayit` ile yalnızca 001 biçimi okunur. İkinci grup ayrı rastgele akışlar kullanır.

```bash
python -m pip install numpy==2.3.5
python DIBEKGOZ_004.py
python DIBEKGOZ_004.py --grup 2
python DIBEKGOZ_004_EK.py
python DIBEKGOZ_004_EK.py --grup 2
```

**Dünya.** Her yaşamda sekiz ikili algının sırası ve kutupları farklı. Su kararları 003D akışından gelir. Yeni tehlike eylemi su politikasını etkilemez. Her kolun kendi enerjisi ve ölüm sayısı var. Korunmak 1, korunmasız tehlike 6 enerji harcatır. Risk tahmini 1/6'yı aşınca korunma seçilir. Öğrenen kollarda yaklaşık her 16 turun birinde zorunlu keşif vardır. Korunulan turda gizli tehlike tahminciye bildirilmez. Hasar sonrası ve korunmasız güvenli turdan sonra çevrim içi güncelleme yapılır. Bu nedenle kollar farklı sayılarda geri bildirim görebilir.

Her grupta 64 ayrı yaşam var. Ağırlıklar paylaşılmıyor. Önce 192 birleşim 16 kez sunulur. Sonra 64 ayrılmış birleşim ilk kez gösterilir. Öğrenme bu sırada da açıktır. Ardından karma 512 tur ve tehlikesiz 1.024 tur gelir. Kural aileleri iki koşulun birlikte oluşması, iki algının farklı olup üçüncü koşulun sağlanması ve rastgele sabit eşlemedir. Tehlikeli birleşim oranı her ailede dörtte birdir.

**İlk görüş.** İki grubun toplamında aile başına 8.192 karar. Tablo yalnız korunma ile hasarın toplam enerji maliyetini gösterir. Düşük değer iyidir. Su ve başlangıç enerjisi bu hesaba girmez.

| Yöntem | İki koşul | Çelişki ve koşul | Rastgele |
|---|---:|---:|---:|
| 003D, koruma yok | 11958 | 12354 | 12522 |
| Sürekli korunma | 8192 | 8192 | 8192 |
| Tam birleşim tablosu | 11958 | 12354 | 12522 |
| Doğrusal, 9 parametre | 2573 | 4604 | 9244 |
| İşaret çiftleri, 37 parametre | 2573 | 2744 | 10441 |
| 8 girdi, 24 gizli birim, 1 çıkışlı ağ, 241 parametre | 2573 | 4068 | 9408 |

Karmaşık kuralda çift modeli 136 hasar, 5 gereksiz korunma ve 111 ölüm gördü. Ağda bunlar 151, 1254 ve 157 oldu. Çift modeline ikili çarpımlar tasarımcı tarafından verildi. Tek ağ yapısı ve sabit öğrenme hızları sınandı. Bütün sinir ağlarına genellenemez. Rastgele eşlemede yeni birleşimler için sürekli korunma en düşük maliyeti verdi.

**Tehlike geri geldiğinde.** Ek deney son 1.024 turu iki kopyada yürüttü. Birinde tehlike ortadan kalktı, diğerinde devam etti. Ardından aynı olaylar ve aynı tehlike kuralı 512 adım uygulandı. Enerji ve öğrenme sıfırlanmadı. İki grubun karmaşık kural toplamları aşağıdadır.

| Ölçüm | İşaret çiftleri | Sinir ağı |
|---|---:|---:|
| Güvenli dönemin ilk 128 adımında gereksiz korunma | 3843 | 5452 |
| Güvenli dönemin son 128 adımında gereksiz korunma | 3225 | 0 |
| Tehlike kesintisizken eşlenen ilk 64 adımda hasar | 113 | 115 |
| Tehlike geri geldiğinde ilk 64 adımda hasar | 363 | 1326 |
| Tehlike geri geldiğinde ilk 64 adımda ölüm | 80 | 388 |
| Geri dönüşün son 64 adımında hasar | 125 | 132 |

Ağın korunmayı bırakması tek başına kalıcı uyum sayılmadı. İlişkinin silinmesi ile korunma eşiğinin altına düşmesi ayrıştırılmadı. Geçici dosyadan yalnız risk durumunun 1.024 adımlık devamı aynı olay dizisinde eşleşti. Canlı durum biçimine aktarım yapılmadı.

### 004B · Tehlikeyi hatırlamak ve şimdi korunmak

[Deney kodu](DIBEKGOZ_004B.py) · Depo kökünde NumPy ile `python DIBEKGOZ_004B.py --grup 1` çalıştır. Diğer gruplar için 2 ve 3 kullan. Kayıt verilmezse 001 sıfırdan 4.096 adıma gelir. Bu başlangıç kişisel kayıtla aynı çıktı. İsteğe bağlı `--kayit` yalnız okur.

Ağırlıklar işaretlerle zarar arasındaki ilişkiyi öğrenir. İç durumlu kollarda bu puan, bir önceki adımdan taşınan geçerlilik değeriyle çarpılır. Korunmadan hasar almak değeri hızla yükseltir. Tehlikeli sanılan bir karşılaşmayı korunmadan sağ salim atlatmak düşürür. Korununca sonuç bilinmediği için öğrenme yoktur. Oyun evresi ve eski tehlike etiketleri karar sistemine verilmez. Hız katsayılarını (0,8 ve 0,3) biz seçtik. Tüm kolların ağırlıkları deneyimle güncellenir.

İlk iki grubun toplamı, karmaşık oyun, 128 başlangıç. Her koşu 5.184 adım. Ölümde enerji yenilenir ve öğrenme sürer. Güvenli dönem 1.024 adım, aynı kuralın geri dönüşü 512 adım sürer.

| Yöntem | Son 128 güvenli adımda gereksiz korunma | Dönüşte ilk 64 adımda hasar sayısı | Aynı aralıkta ölüm | Tüm koşuda ölüm |
|---|---:|---:|---:|---:|
| 004 ağı | 0 | 1.326 | 388 | 6.379 |
| İşaret çiftleri | 3.225 | 363 | 80 | 3.974 |
| Ağ + iç durum | 0 | 895 | 265 | 6.227 |
| Ağ + çiftler | 184 | 1.142 | 322 | 4.469 |
| Ağ + çiftler + iç durum | 22 | 547 | 138 | 4.252 |
| Çiftler + iç durum | 34 | 300 | 66 | 3.796 |

004 ağında eski tehlikeli ve güvenli girdilerin ikili sıralama başarısı güvenli dönem boyunca %92,87’den %83,81’e indi. Dönem sonunda eski tehlikelerin hiçbiri korunma eşiğini geçmedi. Çiftler + iç durum kolunda sıralama yaklaşık %100 kaldı. Ortalama geçerlilik 0,994’ten 0,016’ya indi. Böylece korunma azaldığında öğrenilen ayrım hâlâ ölçülebiliyordu.

Yeni 64 başlangıçta (43000–43063) aynı oyunda çiftler + iç durum, yalnız çiftlere göre gereksiz korunmayı 1.697’den 10’a, ilk dönüş hasarını 176’dan 149’a, toplam ölümü 2.033’ten 1.942’ye indirdi. Bu sonuç her oyuna taşınmadı. Basit oyunda ağ + çiftler + iç durum 1.660, çiftler + iç durum 1.748 ölüm verdi. Rastgele eşlemede ikisi de 7.848 ölüm verdi.

Her grubun ilk koşusunda geçici risk kaydı yeniden açıldı. Aynı olay dizisinde sonraki 1.024 adımın sonuçları ve son ağırlıklar birebir eşleşti. Tam dünya kaydı bu deneyin kapsamı dışında kaldı.

**004C için** aynı öğrenilmiş durumdan iki oyun başlat. Birinde eski kuralı geri getir, diğerinde tehlikeli işaretleri değiştir. İlk 64 adımdaki hasarı, eski işaretlere gereksiz tepkiyi ve toplam ölümü karşılaştır. Tek bir hızlı değer eski ilişkiyi yanlış zamanda canlandırıyor mu?

### 004C · Eski deneyim ne zaman zarar veriyor?

[Deney kodu](DIBEKGOZ_004C.py) · Depo kökünde NumPy ile `python DIBEKGOZ_004C.py --grup 1` çalıştır. Diğer gruplar 2 ve 3. Kayıt gerekmiyor. İsteğe bağlı `--kayit` yalnız okur.

004B karmaşık oyununda 4.672. adımın sonunda aynı durumu üç geçici dünyaya kopyaladık. Her dünyada 256 girdinin 64'ü tehlikeli. Eski tehlikelerle kesişim sırasıyla 64, 0 ve 16. İkinci dünyada üçüncü işaretin kutbu ters, üçüncü dünyada kural başka üç işarete bağlı. Her yöntemin kontrolünde risk sistemi başlangıç ayarlarına döner. Enerji, su, olaylar ve keşif zamanları eşleşir. Aynı kuralda altı yöntemin ilk 64 ve toplam 512 adımlık sonuçları üç grupta da 004B ile eşleşti.

**37 ağırlık ve hızlı iç durum** · 192 başlangıcın toplamı. Her hücrede önce deneyimli kol, sonra sıfırdan başlayan kontrol var. Ölümde enerji yenilenir.

| Kural | İlk 64 adımda hasar | 512 adımda eski ve artık güvenli işaretlere gereksiz tepki | 512 adımda ölüm |
|---|---:|---:|---:|
| Aynı | 449 / 2.065 | 0 / 0 | 583 / 1.568 |
| Üçüncü işaret ters | 2.863 / 2.007 | 22.508 / 1.939 | 3.170 / 1.611 |
| Bağımsız işaretler | 2.442 / 2.091 | 11.427 / 1.081 | 3.226 / 1.605 |

**İlk hasarın etkisi.** Kutupları değişen oyunda ilk hasarın hemen ardından ağırlıkları aynı tutup eski 64 tehlikenin her birini yeniden puanladık. Hasar öncesi iç değerle 12.288 karşılaştırmanın 42'si (%0,34), güncellenmiş değerle 11.399'u (%92,77) korunma eşiğini geçti. Bu ölçüm keşif zorlaması kapalıyken yapılan ayrı bir taramadır. Oyundaki gerçek eylem sayısı üstteki tabloda. Son 64 adımda hâlâ 2.841 kez eski işaretlere gereksiz tepki verildi.

| Deneyimli yöntem | Aynı kuralda ölüm | Ters işarette ölüm | Bağımsız işaretlerde ölüm |
|---|---:|---:|---:|
| 004 ağı | 1.312 | 1.944 | 2.219 |
| Çiftler | 683 | 3.281 | 3.156 |
| Ağ + iç durum | 1.119 | 1.981 | 2.152 |
| Ağ + çiftler | 1.054 | 1.359 | 2.174 |
| Ağ + çiftler + iç durum | 705 | 1.557 | 2.198 |
| Çiftler + iç durum | 583 | 3.170 | 3.226 |

Ağ + çiftler ters işarette en az ölüm verdi. Bağımsız işaretlerde altı yöntem de kendi sıfır kontrolünden daha fazla ölüm verdi. İç durum olmadan da eski deneyim zarar verebiliyor. İlk hasar taraması iç değerin anlık etkisini ayırıyor, toplam kaybın ne kadarını açıkladığı henüz bilinmiyor.

**004D için** hasar öncesi ilişki puanını kullanarak eski bilgiyi ne zaman yeniden etkinleştireceğini deneyimden öğrenen küçük bir bağlantı dene. Kural bilgisi verme. Sabit güncelleme, iç durumsuz ve sıfır kontrollerini koru. Aynı kuraldaki kazanımı, değişen dünyalardaki ilk hasarları, eski işaretlere tepkileri ve ölümleri ayrı izle. Yeni başlangıçlarda sınamayı tekrarla.

### 004D · İlk hasarın eski ilişkiyle uyumu

[Deney kodu](DIBEKGOZ_004D.py) · Depo kökünde NumPy ile `python DIBEKGOZ_004D.py --grup 4` çalıştır. 1–3 önceki, 4–6 yeni başlangıçlardır. Her grupta 64 başlangıç vardır. Kayıt gerekmiyor. İsteğe bağlı `--kayit` yalnız okur. İlk üç grupta iç durumsuz, sabit ve sıfır kollarının ilk 64, son 64 ve toplam 512 adımlık ölçümleri 004C ile aynı çıktı.

37 ağırlığa eklenen tek ağırlık sıfırdan başlar. Korunmadan yaşanan sonuçlardan, ilişki puanının korunma eşiğine uzaklığıyla hasar arasındaki bağı öğrenir. Hasarda iç değerin ne kadar artacağını bu bağlantının güncelleme öncesi çıktısı belirler. Oyunun evresi ve kuralı verilmez. Ayrı bir deney kolunda geçerlilik ve ilişki puanı düşükken alınan hasar, 37 ağırlığı doğum değerlerine yaklaştırır. Bu zayıflatmanın biçimi ve katsayıları elle seçildi. Sıfır kolu yalnız karşılaştırma amacıyla dönüş anında risk sistemini yeniden başlatır.

**Yeni 192 başlangıçta dönüşün 512 adımındaki ölüm sayısı** · Ölümde enerji yenilenir. Ana deneyde her kol kendi geçmişini yaşar.

| Yöntem | Aynı | Ters | Bağımsız |
|---|---:|---:|---:|
| İç durumsuz çiftler | 737 | 3.317 | 3.182 |
| Sabit artış (004C) | 615 | 3.190 | 3.232 |
| Öğrenen bağlantı | 610 | 3.180 | 3.253 |
| Sabit artış ve zayıflatma | 635 | 2.654 | 2.531 |
| Öğrenen bağlantı ve zayıflatma | 652 | 2.134 | 2.213 |
| Sıfır | 1.621 | 1.580 | 1.572 |

İlk hasardan sonraki ortalama iç değer sabit kolda üç dünyada da yaklaşık 0,804 oldu. Tek başına öğrenen bağlantıda sırasıyla 0,878, 0,223 ve 0,375 ölçüldü. Bu değerler korunma oranı değildir. Tek bağlantı toplam ölümleri belirgin biçimde azaltmadı.

Birleşik yöntemde sabit kola göre eski ve artık güvenli işaretlere tepkiler ters dünyada 22.551’den 10.634’e, bağımsız dünyada 11.479’dan 4.265’e indi. İlk 64 adımdaki hasar sayısı aynı dünyada 481’den 552’ye, ters dünyada 2.944’ten 2.644’e, bağımsız dünyada 2.370’ten 2.460’a gitti. Bağımsız dünyadaki yarar daha geç ortaya çıktı. Değişen iki dünyada da sıfır kontrolü daha az ölüm verdi.

**Ortak geçmiş denetimi** · 4–6 gruplarını `--ortak` ile tekrar çalıştırdık. Öğrenen bağlantı sabit kolun deneyimlerini izledi. 4.672. adımda sabit, öğrenen, zayıflatan ve birleşik kollar aynı 37 ağırlık, iç değer ve enerjiyle dönüşe başladı. Birleşik yöntemde ölüm sayıları 622, 2.179 ve 2.259 oldu. Yalnız zayıflatmaya göre ters dünyada 180 başlangıçta daha az, 10’unda eşit, 2’sinde daha çok ölüm görüldü. Bağımsız dünyada bu sayılar 137, 40 ve 15 oldu.

**004E için** A kuralından B’ye geçtikten sonra A’yı yeniden getir. B’ye uyumun önceki bilgiyi ne kadar zayıflattığını, A geri geldiğinde ilk 64 adımda yeniden öğrenme maliyetini ve toplam ölümü izle. Öğrenen bağlantı, sabit artış, zayıflatma ve sıfır kontrollerini koru. A’nın geri döndüğü bilgisi bireye verilmesin.

### 004E · Değişen tehlikeden sonra ilk kurala dönüş

[Deney kodu](DIBEKGOZ_004E.py) · Python 3.12, NumPy 2.3.5, CPU. Depo kökünde her paneli ayrı çalıştır.

```bash
python DIBEKGOZ_004E.py --grup 1 2 3
python DIBEKGOZ_004E.py --grup 4 5 6
python DIBEKGOZ_004E.py --grup 7 8 9
```

Her grupta 64 başlangıç var. İlk iki panel 004D ile ortak. 4–6 gruplarında B için altı kolun üç dünyadaki 18 ölüm toplamı da 004D tablosuyla eşleşti. Aşağıdaki ana panel 7–9 gruplarındaki **192 yeni başlangıç**. 001 yeniden 4.096 adıma getirildi. Drive kullanılmadı.

3.648 adım A ve 1.024 güvenli adımdan sonra 512 adım B, ardından 512 adım A oynandı. Su, olay ve keşif akışları devam etti. Ana kolda dönüşte enerjiye veya risk durumuna müdahale edilmedi. 004D karar ve öğrenme kodu aynen kullanıldı. Kural ve geçiş zamanı karar girdisi değil. Ölümde enerji yenilenir, öğrenme sürer.

**Ölüm olayları** her hücrede B / dönüş A / toplam sırasındadır. Son satırdaki sıfırlama yalnız B başındadır ve sabit artış kullanır.

| Kol | Aynı | Ters | Bağımsız |
|---|---:|---:|---:|
| Çift | 689 / 546 / 1235 | 3253 / 1185 / 4438 | 3088 / 2028 / 5116 |
| Sabit | 583 / 545 / 1128 | 3125 / 1115 / 4240 | 3188 / 1916 / 5104 |
| Öğrenen | 592 / 544 / 1136 | 3113 / 1117 / 4230 | 3186 / 1894 / 5080 |
| Zayıflat | 605 / 548 / 1153 | 2608 / 1271 / 3879 | 2479 / 1974 / 4453 |
| Birlikte | 611 / 544 / 1155 | 2104 / 1876 / 3980 | 2225 / 2032 / 4257 |
| B başında sıfır | 1531 / 580 / 2111 | 1532 / 2195 / 3727 | 1571 / 2227 / 3798 |

**Öğrenen bağlantı ve zayıflatma birlikte.** Değerlendirici 256 işaretin tamamını taradı. AUC, rastgele bir tehlikelinin güvenliden yüksek puan alma olasılığıdır. Eşitlik yarım sayılır. B öncesinde A için ortalama AUC 1,000 iken güvenli dönem sonunda g ile çarpılmış doğru alarm oranı yalnız %0,99 idi. B sonundaki taramada keşif kapalı. Gerçek ilk kararda keşif açık ve 192 olayın 59'u tehlikeli.

| B | A için AUC | B için AUC | A doğru / yanlış alarm | İlk kararda önlenen / gereksiz korunma |
|---|---:|---:|---:|---:|
| Aynı | 1,000 | 1,000 | %99,98 / %0,00 | 53 / 0 |
| Ters | 0,655 | 0,986 | %29,88 / %32,95 | 11 / 37 |
| Bağımsız | 0,605 | 0,996 | %33,81 / %25,55 | 23 / 32 |

**Dönüşte eşlenmiş kontroller.** Her yöntemin kendi B sonu enerjisi ve aynı dış akış korundu. Sıfır kopyasında yalnız risk sistemi doğum değerlerine döndü. Geri yükleme kopyasında değerlendirici B öncesi u, g ve w değerlerini verdi. Bu kopya geçiş anını dışarıdan kullanır ve kendiliğinden hatırlama göstermez.

| B | İlk 64 hasar / gereksiz | Son 64 hasar / gereksiz | A ölümü | A başında sıfır | Geri yükleme |
|---|---:|---:|---:|---:|---:|
| Aynı | 181 / 0 | 184 / 0 | 544 | 1646 | 676 |
| Ters | 1516 / 2762 | 217 / 2766 | 1876 | 1651 | 676 |
| Bağımsız | 1807 / 2198 | 225 / 1096 | 2032 | 1643 | 672 |

Ters ve bağımsız koşullarda sıfır kopyasına göre sırasıyla 126 ve 150 başlangıçta daha çok, 36 ve 10 başlangıçta daha az ölüm oldu. Ters koşulda 512 adımda hasar 4.986'dan 3.780'e inerken gereksiz korunma 3.210'dan 22.649'a çıktı. Her korunma bir enerji harcıyor. Eski iki panelde de birleşik kolun dönüş ölümü ters ve bağımsız koşullarda sıfır kopyasından yüksekti (1–3 için 1918/1688 ve 2074/1687, 4–6 için 1862/1631 ve 2020/1634).

**Karar.** A sıralaması zayıfladı, bir miktar ayrım kaldı. Tek bir pozitif g çarpanı sıralamayı düzeltemez. B öncesi durumun geri verilmesi değişen iki dünyada yararlı, aynı dünyada maliyetli. Bellek eklemenin zorunlu olduğu veya hangi bileşenin geri verilmesi gerektiği henüz gösterilmedi.

**004F için** yalnız yaşanan sonuçlarla bir eski ağırlık kümesini saklayan ve güncel kümeyle karşılaştıran küçük bir aday dene. Saklama ve seçim için evre saati veya etiket kullanma. Yalnız saklama, seçim olmadan güncel kol ve dışarıdan geri yükleme kontrollerini ayır. A → B → B ile yanlış geri çağırmayı, A → B → A ile kazancı ve iki bölümün toplam ölümünü ölç. Kişisel bireye aktarma.

### 004F · Tek kayıtla seçici geri çağırma

[Deney kodu](DIBEKGOZ_004F.py) · CPU, Python 3.12, NumPy 2.3.5. Depo kökünde önce 004E ile ortak paneli, ardından yeni paneli ayrı çalıştır.

```bash
python DIBEKGOZ_004F.py --grup 7 8 9
python DIBEKGOZ_004F.py --grup 10 11 12
```

004E'nin ortamı ve 004D'nin birleşik kolu kullanıldı. A ve güvenli dönemden sonra 512 adımlık B oynandı. Aynı B sonu durumundan iki ayrı 512 adımlık gelecek sınandı. Birinde A geri geldi, diğerinde B devam etti. Akışlar eşlendi. Ana aday saat, geçiş işareti veya gizli kural almadı. Dış kontrol ikinci bölüm başında B öncesi u, g ve w değerlerini geri aldı. Enerji korundu. Drive kullanılmadı.

**Mekanizma.** Korunmadan yaşanmış, tahmini 0,5'i aşan en az sekiz hasardan sonra açık bir deneyimde g 0,45'in altındaysa 37 ilişki ağırlığı tek seferlik saklanır. Kayıt değişmez. Yalnız açık deneyimlerde kayıtlı ham tahmin ve güncel g ile çarpılmış tahmin, gözlenen sonuca verdikleri olasılıkla karşılaştırılır. Olasılıklar 0,02–0,98 arasına kırpılır. Önceki kanıtın %95'ine eski ve güncel log olasılık farkı eklenir, alt sınır sıfırdır. Kanıt 5'e ulaşınca kayıt güncel ağırlıkların üzerine yazılır, g bir olur ve kanıt sıfırlanır. Etki sonraki kararda başlar. w korunur. Bu eşikler ve seçim kuralı elle tasarlandı. Ağırlıklar deneyimden öğrenildi.

**Yeni 192 başlangıç, gruplar 10–12.** Sayılar 512 adımlık son bölümde biriken ölüm olaylarıdır. Yalnız saklayan kol güncel kolla her adımda aynı sonucu verdi. Yalnız g kolu aynı seçim kuralını kullanıp ağırlık aktarmadan g'yi bir yapar.

| B ve son bölüm | Güncel | Yalnız g | Seçici | Dış geri | Seçici çağrı yapan | İlk çağrı medyan adımı |
|---|---:|---:|---:|---:|---:|---:|
| Aynı → aynı | 532 | 532 | 532 | 640 | 0 | — |
| Ters → A | 1836 | 1832 | 1031 | 649 | 150 | 21 |
| Ters → ters | 699 | 699 | 699 | 2157 | 0 | — |
| Bağımsız → A | 2024 | 2046 | 796 | 652 | 185 | 16 |
| Bağımsız → bağımsız | 608 | 608 | 608 | 2315 | 0 | — |

Medyan yalnız çağıranlar içindir. İlk B bölümünde seçici çağrı yoktu. Aynı, ters ve bağımsız B ölümleri sırasıyla 617, 2068 ve 2191 oldu. B ve dönüş A toplamında güncel → seçici sonuçları 1149 → 1149, 3904 → 3099 ve 4215 → 2987. B devamında toplamlar aynı kaldı (1149, 2767 ve 2799). Yanlış çağrı bu koşullarda gözlenmedi. B devam ederken zorunlu geri yükleme ciddi kayıp getirdi.

**Zamanlama.** Dönüşün ilk kararında güncel ve seçici aynıydı. İlk 64 adımda ölüm ters dönüşte 659 → 442, bağımsız dönüşte 725 → 356 oldu. 512 adımda gereksiz korunma sırasıyla 22674 → 5927 ve 12942 → 1029 oldu. Ters dönüşte 150 başlangıçta ölüm azaldı, 42'sinde eşit kaldı. Bağımsız dönüşte 185 azaldı, 7 eşit kaldı. İkisinde de artan yoktu.

**Denetimler.** 185 başlangıçta kayıt oluştu, hepsi güvenli dönemde (3730–4583). Ters dönüşte kayıtlı 35 başlangıç eşiği aşmadı. Bağımsız dönüşte kaydı olanların tamamı çağırdı. 7–9 panelinde 004E güncel ve dış kontrol sonuçları başlangıç ve pencere bazında eşleşti. Bu panelde B+A ölümleri ters için 3980 → 3141, bağımsız için 4257 → 3028 oldu. B devamında yine çağrı yoktu. Grup 10 komut satırından tekrar çalıştırıldı ve çıktısı birebir eşleşti.

**Sınır ve 004G.** Tek kaydın faydası bu düzende gösterildi. Güvenli dönem saklamayı kolaylaştırmış olabilir. A → B → A ve A → B → B dizilerini güvenli ara olmadan ve kısa arayla sına. İlk olarak aynı eşikleri koru. Kayıt oluşmadığında ve kayıt oluşup seçilemediğinde kaybı ayrı ölç. Sadece tanı amacıyla geçiş öncesi ağırlıkları saklayan, çağrıyı yine adayın yaptığı bir kontrol ekle. Kişisel bireye aktarım yapılmadı.

### 004G · Güvenli dönem kısaldığında bellek

[Deney kodu](DIBEKGOZ_004G.py) · CPU, Python 3.12, NumPy 2.3.5. Aynı 192 başlangıç üç ara uzunluğunda tekrar kullanılır. İki paneli ayrı çalıştır.

```bash
python DIBEKGOZ_004G.py --grup 10 11 12
python DIBEKGOZ_004G.py --grup 13 14 15
python DIBEKGOZ_004G.py --grup 13 --ara 0
```

3.648 adım A sonrasında 0, 64 veya 1.024 güvenli adım verildi. Her dalda 512 adım B oynandı. Ardından aynı durumun kopyalarından 512 adım A veya 512 adım daha B oynandı. B ve son bölümde olay ve keşif dizileri 004F ile aynı. Su kesintisiz ilerlediği için farklı ara uzunluklarında su ve başlangıç enerjisi farklı olabilir. Etkiyi her satırın kendi eşlenmiş kontrolüne göre değerlendir.

**Kollar.** Güncel kol bellek kullanmaz. 004F aynen çalışır. Dış kayıt kolunda değerlendirici yalnız B öncesinde o andaki 37 ağırlığı kopyalar ve seçim kanıtını sıfırlar. Bu kolda da geri çağırma tümüyle 004F kuralına bağlıdır. A dönüşünde müdahale yoktur. Dış kayıt zamanı tanı amaçlıdır. 004F geçiş anını bilmez.

**Yeni panel, 13–15.** 004F'nin B öncesi kayıt sayıları 0, 64 ve 1.024 adımlık aralarda sırasıyla 0, 0 ve 189 oldu. Aşağıdaki çağrı sayıları son 512 adımda en az bir kere çağıran başlangıçları, ölüm sayıları bu bölümdeki olayları gösterir.

| Ara | B → A | 004F çağrı | Dış kayıtla çağrı | Güncel ölüm | 004F ölüm | Dış kayıtla ölüm |
|---:|---|---:|---:|---:|---:|---:|
| 0 | Ters → A | 0 | 0 | 1137 | 1137 | 1137 |
| 0 | Bağımsız → A | 0 | 192 | 1806 | 1806 | 747 |
| 64 | Ters → A | 0 | 0 | 1077 | 1077 | 1077 |
| 64 | Bağımsız → A | 0 | 192 | 1777 | 1777 | 660 |
| 1024 | Ters → A | 171 | 152 | 1896 | 981 | 1120 |
| 1024 | Bağımsız → A | 189 | 192 | 2066 | 765 | 802 |

**Kayıt ve seçim.** Arasız ters koşulda bir başlangıç B sırasında kayıt oluşturdu ve çağırmadı. Üçü ilk kaydını ancak dönüş bölümünde yazdı. 64 adımlık arada iki değişen kuralda da dönüş başında kayıt yoktu. Uzun arada ters dönüşte 3 başlangıç kayıtsız kaldı, 18'i kayıtlı olduğu hâlde çağırmadı. Bu iki grupta güncel ve 004F ölüm toplamları sırasıyla 33 ve 157 ile eşitti. Çağıran 171 başlangıçta 1.706 ölüm 791'e indi. Bağımsız dönüşte kayıtlı 189 başlangıcın tamamı çağırdı.

**B ve son bölüm toplamı.** Güncel / 004F / dış kayıt sırasıyla verildi. B devamında üç kol eşit kaldı. İlk B'de ve B devamında hiçbir çağrı gözlenmedi. Kayıt oluşmayan koşullarda bu tek başına seçicilik kanıtı değildir.

| Ara | Ters → A | Bağımsız → A | Ters → ters | Bağımsız → bağımsız | Aynı → aynı |
|---:|---:|---:|---:|---:|---:|
| 0 | 4051 / 4051 / 4051 | 4801 / 4801 / 3742 | 4075 | 3691 | 1067 |
| 64 | 3951 / 3951 / 3951 | 4567 / 4567 / 3450 | 3967 | 3379 | 1027 |
| 1024 | 3992 / 3077 / 3216 | 4240 / 2939 / 2976 | 2803 | 2763 | 1164 |

**Denetim.** 10–12 panelinin uzun arada kayıt, güncel ve seçici sonuçları ile ilk çağrı zamanları 004F ile başlangıç bazında eşleşti. Kısa ve sıfır arada bu panelde de B öncesi kayıt 0/192 idi. Ters dönüşte dış kayıtla 0 ve 64 adım için sırasıyla 0 ve 1 çağıran vardı. Grup 13 arasız komutu tekrar çalıştırıldı ve çıktı eşleşti. Drive kullanılmadı.

**004H için.** Adayın güvenli dönem beklemeden isabetli ve kararlı ilişkiyi saklamasını sına. Önce seçim kuralını sabit tut. Ters dönüşte kaydı hazır vermek bile yetmedi. Arasız ters dönüşte 22.330 gereksiz korunma görüldü. Korunma sırasında sonuç gözlenemediği için hangi işaretlerde kanıt eksik kaldığını ölç. Açık gözlem sıklığı, iki tahminin ayrışması ve seçim kanıtının tepe değerini izle. Yanlış çağrı ve toplam ölüm için B devamını koru. Kişisel bireye aktarım yapılmadı.

### 004H · Erken kayıt ve korunma sırasında eksik kalan kanıt

[Deney kodu](DIBEKGOZ_004H.py) · CPU, Python 3.12, NumPy 2.3.5. 004G'nin olay, keşif, su ve enerji düzeni sürdürüldü. 13–15 tekrar, 16–18 ana paneldir. İlk sonuçlardan sonra ayrılan 19–21 panelinde sadece arasız geçişte iki yazma eşiği eşlendi. Her panel 192 başlangıçtır.

```bash
python DIBEKGOZ_004H.py --grup 13 14 15
python DIBEKGOZ_004H.py --grup 16 17 18
python DIBEKGOZ_004H.py --grup 19 20 21 --ara 0 --isabet 32
python DIBEKGOZ_004H.py --grup 19 20 21 --ara 0 --isabet 16
```

**Aday.** 004F'nin yazma koşulu yerine yalnız açık deneyimlerde üç koşul arandı. Tahmin 0,5 üzerindeyken en az 32 hasar gözlenmiş olmalı, karesel tahmin hatasının üstel ortalaması 0,012 altında olmalı ve güncelleme sonrası g 0,8'i aşmalı. Ortalama 1'den başlar, her açık sonuçta 1/128 oranında güncellenir. İlk uygun anda tek bir 37 ağırlık kaydı oluşturulur. Seçim 004F ile aynıdır. Eşikler tasarım kararıdır. Saat, dünya veya geçiş işareti verilmez.

**Ana panel.** İlk A sırasında 26/192 kayıt oluştu. Kayıt yapanların ortanca yazım adımı 3.368 oldu. 13–15 tekrarında 25/192 kayıt oluştu. Aşağıdaki değerler 16–18 panelinde B ve dönüş A boyunca toplam ölümlerdir. Dış kayıtta yalnız yazma zamanı deneyci tarafından belirlenir.

| Ara | B | Güncel | 004F | Dış kayıt | Erken 32 |
|---:|---|---:|---:|---:|---:|
| 0 | Ters | 4141 | 4141 | 4141 | 4141 |
| 0 | Bağımsız | 4816 | 4816 | 3761 | 4680 |
| 64 | Ters | 4044 | 4044 | 4044 | 4044 |
| 64 | Bağımsız | 4589 | 4589 | 3531 | 4444 |
| 1024 | Ters | 3979 | 3143 | 3256 | 3914 |
| 1024 | Bağımsız | 4190 | 2944 | 2968 | 4011 |

Uzun arada 004F daha başarılı. 13–18 gruplarında ilk B ve B devamında hiçbir kolda çağrı gözlenmedi. 13–15 panelinde eski üç kolun ölçümleri 004G ile başlangıç ve pencere bazında eşleşti.

**Ters dönüş tanısı.** Kayıt eksikliğini ayırmak için dış kayıt kolunun aynı karar dizisinde iki kanıt hesabı tutuldu. Birincisi yalnız açık sonuçları alır ve gerçek çağrı ile eşleşmesi kodda denetlenir. İkincisi korunmayla gizlenen sonuçları da alır. İki hesap aynı başlangıç kanıtıyla başlar. İlk gerçek çağrıda veya bölüm sonunda ölçüm durur. İkinci hesap bireyin kararına, öğrenmesine ve enerjisine geri verilmez.

| Ara | Son bölüm | Gerçek çağrı | Tam bilgiyle eşik aşan | Ortanca tepe puanı açık / tam |
|---:|---|---:|---:|---:|
| 0 | A | 0 | 170 | 1,70 / 6,07 |
| 0 | B devam | 0 | 0 | 0,29 / 0,81 |
| 64 | A | 0 | 177 | 1,80 / 6,47 |
| 64 | B devam | 0 | 0 | 0,19 / 0,66 |

Arasız ters dönüşte 98.304 olayın 53.187'sinde sonuç görüldü. Kayıtlı ve güncel alarm kararlarının ayrıldığı 23.847 olayın yalnız 1.613'ünde (%6,76) sonuç görüldü. 22.234 gereksiz korunma vardı. Geri bildirim eksikliği seçim kanıtını sınırlıyor. Gizli sonuçları açan hesap uygulanabilir bir politika veya hayatta kalma sonucu değildir.

**Ek panel, 19–21.** Ana panelde az kayıt oluştuğu için yalnız isabet eşiğini 16'ya indirerek 32 ile yeni başlangıçlarda karşılaştırdık. Güvenli ara yoktu. Bağımsız B sonrasında sonuçlar şöyleydi.

| Kol | A öğrenilirken kayıt | A dönüşünde çağıran | Dönüş ölümü | B + A ölümü |
|---|---:|---:|---:|---:|
| Güncel | 0 | 0 | 1780 | 4725 |
| 004F | 0 | 0 | 1780 | 4725 |
| Erken 32 | 26 | 26 | 1640 | 4585 |
| Erken 16 | 150 | 150 | 962 | 3907 |
| Dış kayıt | B girişinde 192 | 192 | 737 | 3682 |

Erken 16 ile güncele göre 150 başlangıçta daha az, 42'sinde eşit ölüm oldu. Çağıranlarda medyan gecikme 26 adım. Dönüş ölümü %46,0 ve iki bölüm toplamı %17,3 azaldı. Arasız ters dönüşte hiçbir kol çağırmadı, dönüşte 1.122 ve toplamda 4.027 ölüm oldu. B devamında çağrı yoktu. İki bölüm toplamı tüm kollarda ters için 4.055, bağımsız için 3.670, aynı için 1.066 idi. 16 isabetlik ayarın uzun güvenli aradaki davranışı henüz ölçülmedi.

**004I için.** Erken 16'yı koru. Eski ve güncel kararların ayrıldığı olaylarda sınırlı keşfi, eşit keşif bütçeli rastgele kontrol ve mevcut yöntemle karşılaştır. Gizli etiketi seçimde kullanma. Ters dönüşte çağrı artışının fazladan hasara değip değmediğini B ve son bölüm toplamında ölç. B devamını, aynı kuralı, bağımsız dönüşü ve uzun arayı koru. Drive kullanılmadı. Kişisel bireye aktarım yapılmadı.

### 004I · Eski ve güncel alarm ayrıştığında sınırlı keşif

[Deney kodu](DIBEKGOZ_004I.py) · CPU, Python 3.12, NumPy 2.3.5. 19–21 paneli 004H ile ortak, 22–24 paneli yeni. Her panelde aynı 192 başlangıç hem arasız hem 1.024 güvenli adımla oynar.

```bash
python DIBEKGOZ_004I.py --grup 19 20 21
python DIBEKGOZ_004I.py --grup 22 23 24
```

**Üç yöntem.** Hepsinde erken 16, 004F çağrı eşiği 5 ve olağan 1/16 keşif sürer. Mevcut kol ek risk almaz. Seçici kol şu koşullarda bir kez korunmadan dener. Kayıt vardır, eski tahmin güvenli der, güncel karar korunmadır ve eski kayıt lehine en az 0,5 kanıt birikmiştir. Ardından yedi adım ek keşif yapmaz. Bu koşullar elle tasarlandı. Karar verilirken gizli sonuç ve geçiş bilgisi yoktur. Saldırma ve kaçma eylemleri modellenmedi.

**Rastgele kontrol.** Seçici kol her ek keşifte rastgele kola bir hak kazandırır. Kontrol sonraki olağan korunma fırsatlarında bağımsız yazı turayla bir hak harcar. Kullanılmayan haklar sonraki bölüme geçer. Bütçe eşit, zamanlama ve kullanılan sayı farklı olabilir. Seçici kol kontrolden bilgi almaz. Rastgele kol eşlenmiş deney kontrolüdür. Kod her başlangıçta hak bakiyesini, iki gelecekte ilk karar eşitliğini ve bölüm başına 128 tehlikeyi denetler. Sonuçta eşit kullanım alt kümesini ayrıca verir. Bu alt küme seçim yanlılığı taşıyabilir.

**Yeni panel, 22–24.** 153/192 başlangıçta B öncesi kayıt oluştu. Tabloda 512 adımlık B ve onu izleyen 512 adımın toplam ölüm olayları var. Son iki sütun ek keşif sayılarıdır.

| Güvenli ara | B → son bölüm | Mevcut | Rastgele | Seçici | Rastgele keşif | Seçici keşif |
|---:|---|---:|---:|---:|---:|---:|
| 0 | Aynı → aynı | 1063 | 1063 | 1063 | 0 | 0 |
| 0 | Ters → A | 4060 | 4728 | 3877 | 4731 | 4754 |
| 0 | Ters → ters | 4105 | 4153 | 4179 | 262 | 262 |
| 0 | Bağımsız → A | 3916 | 3940 | 3891 | 267 | 267 |
| 0 | Bağımsız → bağımsız | 3746 | 3748 | 3753 | 42 | 42 |
| 1024 | Aynı → aynı | 1184 | 1184 | 1184 | 0 | 0 |
| 1024 | Ters → A | 3207 | 3204 | 3126 | 323 | 324 |
| 1024 | Ters → ters | 2808 | 2810 | 2808 | 1 | 1 |
| 1024 | Bağımsız → A | 3190 | 3231 | 3206 | 272 | 272 |
| 1024 | Bağımsız → bağımsız | 2832 | 2857 | 2884 | 176 | 177 |

**Arasız ters dönüş.** İlk B'de seçici kolun 177 ek denemesinin tamamı hasarla sonuçlandı. Ölümler 2.933'ten 2.979'a çıktı. A dönüşünde ise 4.577 ek denemenin yalnız ikisi hasarla sonuçlandı. Tüm hasarlar 1.584'ten 1.770'e çıktı, gereksiz korunmalar 22.283'ten 12.599'a indi. Dönüş ölümleri 1.127'den 898'e (%20,3), iki bölüm toplamı 4.060'tan 3.877'ye (%4,5) düştü. 103 başlangıçta daha az, 69'unda eşit, 20'sinde daha fazla ölüm görüldü. Eşit sayıda ek keşif yapan 169 başlangıçta toplamlar sırasıyla 3.574, 4.147 ve 3.419 oldu.

Bu koşulda üç kolda da **sıfır geri çağrı** vardı. Kayıt keşif kararına katıldı, güncel ağırlıklara geri yüklenmedi. Ters kural devam edince 262 ek denemenin tamamı hasar verdi. Mevcut kola göre 74 ek ölüm görüldü. Uzun aralı ters dönüşte ise çağıran başlangıç sayısı mevcutta 143, rastgelede 148, seçicide 151 oldu. B devamında hiçbir koşulda çağrı gözlenmedi.

**Tekrar kontrolü.** 19–21 arasız panelde mevcut kol 004H erken 16 ile dört pencere ve ilk çağrı zamanında birebir eşleşti. Bu panelde arasız ters dönüşte seçici kolda 1/192 çağrı vardı. İki bölüm ölümleri mevcut 4.027, rastgele 4.655, seçici 3.875 oldu. Ters kural devamında mevcut 4.055 ve seçici 4.103 oldu. Grup 22 arasız komutu ayrıca tekrarlandı, çıktı eşleşti.

**Karar ve 004J.** Seçici keşif, güvenilir geri çağırma hedefini karşılamadı. Ek riski varsayılan yapma. Bir sonraki deneyde eski ve güncel alarmın ayrıldığı açık deneyimlerden gelen kanıtı ayrı izle. Diğer açık olayların bu kanıtı ne ölçüde söndürdüğünü ölç. Seçim eşiğini sabit tutup yalnız ayrışan gözlemlerle güncellenen birikimi 004I ile karşılaştır. Fazladan hasarı, yanlış çağrıyı ve iki bölümün toplam ölümlerini özellikle B devamında koruma ölçütü olarak kullan. Drive kullanılmadı, kişisel birey değişmedi.

### 004J · Geri çağırma kanıtını yalnız farklı alarm kararlarında güncelleme

[Deney kodu](DIBEKGOZ_004J.py) · CPU, Python 3.12, NumPy 2.3.5. 22–24 paneli 004I ile ortak, 25–27 paneli yeni. Her panelde aynı 192 başlangıç hem arasız hem 1.024 güvenli adımla sınanır.

```bash
python DIBEKGOZ_004J.py --grup 22 23 24
python DIBEKGOZ_004J.py --grup 25 26 27
```

**Dört kol.** Tümünde erken 16 kaydı ve 5 geri çağırma eşiği var. İlk iki kol önceki yöntemleri tekrarlar. Son iki kolda, kayıt ve güncel tahmin 1/6 eşiğinin aynı tarafındaysa geri çağırma kanıtı sabit kalır. İki karar ayrışırsa ve sonuç korunmadan gözlenirse kanıt 0,95 ile çarpılıp eski kaydın log olasılık avantajı eklenir. Alt sınır sıfırdır. Diğer öğrenme adımları sürer. Ek keşif için ayrı bir puan 004I'deki gibi tüm açık sonuçları izler. Çağrıda iki puan da sıfırlanır. Birey geçişi veya gizli sonucu görmez.

| Kol | Çağrı kanıtı | Ek keşif |
|---|---|---|
| Erken 16 | Tüm açık sonuçlar | Yok |
| 004I | Tüm açık sonuçlar | Seçici |
| Ayrık | Yalnız farklı alarm kararlarında açık sonuçlar | Yok |
| Ayrık + keşif | Yalnız farklı alarm kararlarında açık sonuçlar | Seçici |

**Tanı.** 004I'nin kendi deneyimleri üzerinde üç puan izlenir. İlkinde olağan güncelleme sürer. İkincisinde aynı alarm kararında yalnız 0,95 sönümü uygulanır. Üçüncüsünde aynı alarm kararında puan korunur. Bu hesaplar kararı değiştirmez. Tümü gerçek 004I çağrısında sıfırlanır. Eşik geçen başlangıç sayısı, farklı davranışlarla oluşabilecek başarıyı tek başına göstermez.

**Yeni 192 başlangıç.** Her sayı 512 adım B ile sonraki 512 adımın toplam ölüm olayıdır.

| Güvenli ara | B → son bölüm | Erken 16 | 004I | Ayrık | Ayrık + keşif |
|---:|---|---:|---:|---:|---:|
| 0 | Aynı → aynı | 1056 | 1056 | 1056 | 1056 |
| 0 | Ters → A | 4129 | 3955 | 4113 | 3865 |
| 0 | Ters → ters | 4157 | 4215 | 4157 | 4215 |
| 0 | Bağımsız → A | 3973 | 3941 | 3949 | 3919 |
| 0 | Bağımsız → bağımsız | 3731 | 3734 | 3731 | 3734 |
| 1024 | Aynı → aynı | 1143 | 1143 | 1134 | 1134 |
| 1024 | Ters → A | 3274 | 3198 | 3190 | 3156 |
| 1024 | Ters → ters | 2805 | 2805 | 2805 | 2805 |
| 1024 | Bağımsız → A | 3226 | 3244 | 3211 | 3234 |
| 1024 | Bağımsız → bağımsız | 2803 | 2860 | 2803 | 2860 |

Arasız ters dönüşte çağıran sayısı kol sırasıyla 0, 0, 28, 136. Ayrık + keşif ile B öncesi kayıtlı 149 başlangıcın 136'sı çağırdı. Çağıranlarda medyan 183. adımdı. 004I'ye göre yalnız dönüşte ölüm 959 → 869, ek keşif 4281 → 1770, hasar 1769 → 1656 oldu. İki bölümde 64 başlangıçta daha az, 128'inde eşit, hiçbirinde daha fazla ölüm yoktu. Ters kural sürünce iki keşif kolunda da 210 ek denemenin tamamı hasar verdi. Keşifsiz kola göre 58 fazla ölüm görüldü.

**Mekanizma ve sınır.** Aynı 004I karar dizisinde arasız ters dönüş için tam, yalnız sönüm ve dondurma ile eşik geçenler 0, 0 ve 136 oldu. Ortanca tepe 2,65, 2,37 ve 6,11. Dondurma ile eşik geçenler gerçek ayrık + keşif çağrılarıyla başlangıç bazında eşleşti. 22–24 tekrarında sayılar 0, 0 ve 147 idi. İki eski kol 004I kayıtlarıyla iki ara ve dört pencerede eşleşti. Grup 25 arasız komutu tekrarlandı. Her iki panelde de B devamı bölümünde çağrı olmadı. Ancak 22–24 uzun aralı bağımsız ilk B'de iki ayrık kolda da birer yanlış çağrı görüldü. Yöntem bütün dünyalarda üstün değil.

**004K için.** Besin aramaya bağlı açlığı ayrı bir ihtiyaç olarak sına. Mevcut su ve risk düzenini koru. Gereksinimin davranışı değiştirmesini, deneyimden öğrenmenin katkısından ayır. Kişisel bireye aktarım yapılmadı.

### 004K · Besin arama, açlık ve risk öğrenme

[Deney kodu](DIBEKGOZ_004K.py) · CPU, Python 3.12, NumPy 2.3.5. İlk panel 004J ile ortak, ikinci panel yeni. Her biri aynı üç arka planı paylaşan 192 başlangıçtan oluşur.

```bash
python DIBEKGOZ_004K.py --grup 25 26 27
python DIBEKGOZ_004K.py --grup 28 29 30
```

**Oyun.** 004J'nin arasız ayrık + keşif kolunda su ve korunma akışı önceden hesaplanır. 004J'ye isteğe bağlı akis=True çıktısı eklendi. 25–27'de önceki ölçümler eşleşti. Eski savunma enerjiye veya besine bakmadığından her kola aynı arka plan uygulanabilir. Yeni besin kararı ayrı işler. B boyunca 512 adım öğrenme, A dönüşünde 512 adım sınama vardır. Her bölüm 12 enerji ve 24 stokla başlar. Sınamada besin öğrenmesi durur. Ölümde enerji ve stok yenilenir. Öğrenilmiş sayılar korunur. Bu düzen kişisel bireyin kesintisiz gelişiminden ayrı bir aktarım sınamasıdır.

Her adım stok bir azalır. 1/3 olasılıkla iki işaretten biri görünür. Saldırı olasılıkları %15 ve %75, hangi işaretin daha güvenli olduğu başlangıca göre rastgele ve iki bölümde sabittir. Yaklaşınca saldırı altı enerji götürür veya yemek 12 stok verir. Beklemek besin kazandırmaz. Enerji ve stok aynı adımda tükenirse yalnız enerji ölümü sayılır. Su, korunma ve arka plan hasarı enerji hesabında kalır.

**Karar ve öğrenme.** Her işaret için risk tahmini (1 + yaşanan saldırı)/(2 + yaklaşma) olarak hesaplanır. Yalnız yaklaşılan fırsatlar gözlenir. Birlikte kolu stok 12 veya altındayken tahmini risk en çok 0,5 ise yaklaşır. Stok 4 veya altındayken riske bakmaz. Bekle ve her fırsat dışında 1/16 keşif vardır. Bu kurallar ve sayılar tasarımdır. Öğrenilen özellik iki işaretin riskidir. Yeni sinir ağı eğitilmedi.

**Yeni panel.** Sayılar eşit başlangıç koşullarındaki 512 adımlık sınama ölümleridir. Sütunlar önceki B tehlikesini gösterir. Besin işaretleri üç koşulda aynıdır.

| Yöntem | Aynı | Ters | Bağımsız |
|---|---:|---:|---:|
| Sürekli bekle | 4136 | 4209 | 4289 |
| Her fırsatta yaklaş | 5951 | 6501 | 6415 |
| Yalnız açlık | 2331 | 2643 | 2657 |
| Yalnız öğrenilmiş risk | 1851 | 2226 | 2244 |
| Açlık ve öğrenilmiş risk | 1733 | 2029 | 2067 |
| Deneyimsiz, başlangıç riski 0,5 | 2331 | 2643 | 2657 |
| Öğrenilen işaretler ters çevrildi | 3200 | 3445 | 3466 |
| Öğrenirken dışarıdan beslenen | 1819 | 2119 | 2162 |

Yalnız açlık ve deneyimsiz kol bu eşikte aynı kararı verir. İki bağımsız kanıt sayılmaz. İşaret ters kontrolü, birlikte kolunun iki sayım çiftini yer değiştirerek sınar. Tok kontrolde öğrenme sırasında stok her adım 24'e tamamlanır. Keşif sürer. Sınamada aynı açlık kuralı ve aynı stok geçerlidir.

**Aynı arka planda.** Öğrenirken ihtiyacı olan kol 8.515, dışarıdan beslenen kol 2.131 kez yaklaştı. Düşük riskli kaynağı doğru sıralayanlar 192 ve 190 oldu. Sınamada birlikte kolu tok geçmişe göre 25 başlangıçta daha az, 166'sında eşit, birinde daha çok ölüm yaşadı. Üç arka planda toplam ölüm tok geçmişten %4,2–4,7 daha düşük. 25–27 panelinde de birlikte kolu 1722, 2040 ve 2075, tok geçmiş kolu 1823, 2131 ve 2169 ölüm verdi. Grup 28 komut satırı tekrarı eşleşti.

**Bedel.** Yeni panelde aynı arka planda yalnız açlığa göre saldırılar 4682 → 2370, enerji ölümleri 2140 → 1167, açlık ölümleri ise 191 → 566 oldu. Toplam ölüm azaldı fakat düşük stokta beklemek hâlâ pahalı. Tok geçmiş karşılaştırmasında gözlem sayıları farklıdır. Açlığın doğrudan öğrenme yeteneğini geliştirdiği veya daha büyük bir sinir ağı gerektirdiği gösterilmedi.

**004L için.** Eşit deneyim sayısında açlık ve besin riskini ayır. Yaklaşma kararında stok ve enerjiyi birlikte kullanmayı sına. Sabit stok eşikleriyle, seçim sonuçlarından öğrenen küçük bir karar mekanizmasını karşılaştır. Açlık ve enerji ölümleriyle toplamı ayrı izle. Drive kullanılmadı. Asıl bireye aktarım yapılmadı.

### 004L · Açlık, eşit sayıda deneyim ve öğrenilen yaklaşma kararı

[Deney kodu](DIBEKGOZ_004L.py) · Python 3.12, NumPy 2.3.5, CPU. 28–30 grupları 004K ile ortak, 31–33 yeni. Her panel 192 başlangıçtır. Üç arka plan aynı başlangıçları ve besin fırsatlarını kullanır.

```bash
python DIBEKGOZ_004L.py --grup 28 29 30
python DIBEKGOZ_004L.py --grup 31 32 33
```

**Deneyim sayısı.** 004K'daki aç ve dışarıdan beslenen kolların 512 adımlık B geçmişlerini yeniden üret. Her başlangıcın iki kolundan daha az yaklaşma sayısını bul. İki kolda da yalnız ilk bu kadar yaklaşmanın işaret ve saldırı sayılarını A sınamasına aktar. Beklemeler gözlem sayılmaz. A'da herkes 24 stok, 12 enerji ve aynı sabit kuralla başlar. İstatistikler güncellenmez. Sayı eşittir, işaret dağılımı ve zamanlama değişebilir. Kıyas, deneyim başına doğrudan bir öğrenme etkisini kanıtlamaz.

| Yeni panelde B arka planı | Aç geçmiş, tam | Tok geçmiş, tam | Aç geçmiş, eşit | Tok geçmiş, eşit |
|---|---:|---:|---:|---:|
| Aynı | 1716 | 1824 | 1860 | 1824 |
| Ters | 2006 | 2103 | 2129 | 2103 |
| Bağımsız | 2025 | 2104 | 2111 | 2104 |

Sayılar 512 adımlık A sınamasında biriken ölüm olaylarıdır. Aynı koşulda tam geçmişte 8526 ve 2095 yaklaşma vardı. Eşitlemede her iki kola toplam 2095 gözlem aktarıldı. Eski panelde eşitlemeden sonra aç/tok ölüm sayıları 1801/1819, 2119/2119 ve 2170/2162 oldu. Aç geçmişin tutarlı üstünlüğü kalmadı. 28–30'un tam geçmişleri ve sınama sayıları 004K ile başlangıç bazında eşleşti.

**Sinir ağları.** Her başlangıçta bireye ait 3 giriş, 8 tanh birimi, 2 doğrusal çıkış ve toplam 50 öğrenilen parametre var. Ağ stok, enerji ve o ana dek gözlenen saldırılardan hesaplanan risk tahminini alır. İki çıktı bekleme ve yaklaşma puanlarıdır. Fırsatta yüksek puan seçilir ve 004K'nın 1/16 keşfi korunur. Ağlar arasında veri paylaşımı yoktur.

Ağlar ve ortak sabit kontrol aynı rastgele B geçmişini kullanır. Fırsatların %35'inde rastgele yaklaşılır. Sadece seçilen eylemin puanı, yalnız fırsat anları üzerinden 48 Adam güncellemesiyle eğitilir. Son 11 adımda tam izlem penceresi olmadığından bunlar karar eğitimi dışında kalır. B sonunda risk tahmini ve ağırlıklar dondurulur. A sonuçları eğitime girmez.

- **Ölüm hedefi** kararla başlayan 12 adımda ölüm varsa −1, yoksa 0 verir. Sonraki rastgele kararlar da bu sonucu etkiler.
- **Karışık hedef** aynı bireyin ölüm hedeflerini fırsatlar arasında karıştırır.
- **Kaynak hedefi** kazanılabilir besin miktarının 12'ye oranından o adımdaki saldırı ve ölüm için birer puan düşer. Bu değer biçme kuralı elle tasarlandı.
- **Ters işaret** kaynak ağını aynı ağırlıklarla diğer besin işaretine ait risk tahminiyle sınar.

| Yeni panelde B arka planı | Ortak sabit | Ölüm hedefi | Karışık hedef | Kaynak hedefi | Ters işaret |
|---|---:|---:|---:|---:|---:|
| Aynı | 1713 | 1985 | 3861 | 1739 | 4989 |
| Ters | 1984 | 2535 | 4235 | 2100 | 5367 |
| Bağımsız | 2004 | 2711 | 4342 | 2061 | 5313 |

**Bedel.** Aynı koşulda sabit → kaynak ağı için yaklaşma 8190 → 15463, saldırı 2225 → 3008, açlık ölümü 553 → 313, enerji ölümü 1160 → 1426. Toplamda 26 ek ölüm oluştu. Eşlenmiş 72 başlangıçta ölüm azaldı, 39'unda eşit kaldı, 81'inde arttı. Eski panelde sabit/kaynak 1727/1685, 2021/2085, 2055/2095 çıktı. Rastgele deneyim toplamanın kendisi de maliyetliydi. Yeni aynı koşulda B'de 3169 ölüm vardı, 004K'nın aç kolunda 1748 idi. Sınama tablosu bu öğrenme maliyetini içermez.

**Karar taraması.** Stok 3/18, enerji 3/11, risk 0,2/0,8 değerlerinden kurulan sekiz durumda tek girdiyi değiştir. Yeni aynı koşulda kaynak ağında en az bir kararı değişenler stok için 86, enerji için 93, risk için 192 idi. Bu tarama duyarlılığı gösterir. Etkinin yararını ölçmez. Gerçek ölüm hedefi karışık hedeften iyi, sabit kuraldan kötü çıktı.

**004M için.** Sabit kuralı koru. Ağın tüm kararları üstlenmesi yerine yalnız stok ve enerjinin çeliştiği fırsatlarda karar düzeltmesini sına. Eylemin gecikmeli enerji ve açlık bedelini, ek veri toplamanın maliyetini ve toplam ölümü birlikte izle. Drive'a erişilmedi, kişisel bireye aktarım yapılmadı.

### 004M · Açlık ve enerji kayıplarından sonra karar düzeltme

[Deney kodu](DIBEKGOZ_004M.py) · CPU, Python 3.12, NumPy 2.3.5. Her panelde 192 başlangıç var. Üç arka plan aynı başlangıçları ve besin dizilerini paylaşır. 31–33 ortak, 34–36 ana paneldir. İlk sonuçları gördükten sonra iki ayrı ağı sınamak üzere 37–39 paneli ayrıldı.

```bash
python DIBEKGOZ_004M.py --grup 31 32 33
python DIBEKGOZ_004M.py --grup 34 35 36
python DIBEKGOZ_004M.py --grup 37 38 39
```

**Oyun.** İlk 512 adımda tüm kollar aynı 004K besin kararlarının sonuçlarından öğrenir. 004L'deki ek rastgele deneyim toplama kaldırıldı. Sınama 512 adım sürer, stok 24 ve enerji 12 ile başlar. Besin riskleri ve ağlar sınamada dondurulur. Öğrenme devam eden davranışı değiştirmeden, bir sonraki bölümde ölçülür. Ölüm bir simülasyon olayıdır. Beden yenilenirken önceki sonuçlardan güncellenen ağırlıklar kalır.

**Gecikmeli sonuç.** Ağ üç girdi (stok, enerji, gözlenen besin riski), tanh gizli birimleri ve tek düzeltme puanı kullanır. Açlıktan ölümde son 24 adımda beklenen besin fırsatları için +1, enerji tükenmesinde besin saldırısı yaşanan yaklaşmalar için −1 hedefi verilir. Önceki ölümün gerisine geçilmez. Yakın adımların ağırlığı daha yüksektir (0,93 katsayısı). Uygun olay yoksa güncelleme yoktur. Bunlar tasarım varsayımlarıdır. Ölümden önceki bir kararın ölüme yol açtığı kanıtlanmış sayılmaz.

**Müdahale sınırı.** Stok 13–18, enerji en az 8 ve tahmini risk en çok 0,5 ise ağ +0,15 üzerinde erken yaklaşabilir. Stok 2–4, enerji en çok 6 ve risk 0,5'in üzerindeyse −0,15 altında vazgeçebilir. Olağan 1/16 keşif korunur. Kural kolu iki düzeltmeyi uygun her durumda uygular. Bu kontrol, elle seçilen koşulların kendi katkısını gösterir.

**Kapasite.** Sekiz aktif birim 40, on altı aktif birim 80 parametredir. Büyüyen kolda ilk açlık ölümünde önceden ayrılmış sekiz ek birim etkinleşir. Yeni çıkış bağlantıları sıfırdan başlar. Geçişi deneyci tanımladı. Birey kendi mimarisini seçmedi. Genişliğe göre güncelleme adımı ölçeklenir. Ayrı 8+8 kolu açlık ağıyla yalnız erken yaklaşmayı, enerji ağıyla yalnız vazgeçmeyi değerlendirir. İki ağ ayrı güncellenir, aynı başlangıç ağırlıklarını kullanır.

**Ana panel, gruplar 34–36.** 512 adımlık sınamada toplam ölüm olayları. İlk açlık ölümünde genişleyen kol sırasıyla 177, 158 ve 151 başlangıçta ek birimleri etkinleştirdi.

| Yöntem | Aynı | Ters | Bağımsız |
|---|---:|---:|---:|
| 004K | 1672 | 1963 | 2032 |
| İki düzeltmeyi her uygun durumda uygula | 1464 | 1785 | 1846 |
| Yalnız açlık 8 | 1522 | 1877 | 1942 |
| Yalnız enerji 8 | 1656 | 1957 | 2014 |
| İki kayıp tek ağ 8 | 1648 | 1949 | 2019 |
| İki kayıp tek ağ 16 | 1642 | 1952 | 2017 |
| İlk açlık ölümünde 8 → 16 | 1643 | 1948 | 2014 |

Aynı ortamda yalnız açlık sinyaliyle açlık ölümleri 493 → 344, enerji ölümleri 1179 → 1178 oldu. İki kayıp aynı sekizli ağa verildiğinde açlık ölümleri 521'e çıktı. Koşullu genişlemenin sekizli ağa göre ölüm farkı −5, −1 ve −5 idi. 31–33 panelinde aynı farklar +8, −4 ve −2 çıktı. Bu büyüme kuralı tutarlı ve büyük bir avantaj sağlamadı.

**Ek sınama, gruplar 37–39.** Her hücre toplam / enerji / açlık ölüm sayısıdır. İki ayrı ağ önerisi bu panelin sonuçları görülmeden oluşturuldu.

| Yöntem | Aynı | Ters | Bağımsız |
|---|---:|---:|---:|
| 004K | 1670 / 1145 / 525 | 1985 / 1498 / 487 | 2004 / 1516 / 488 |
| Koşullar uygunsa doğrudan düzelt | 1492 / 1115 / 377 | 1834 / 1489 / 345 | 1867 / 1517 / 350 |
| Yalnız açlık 8 | 1527 / 1169 / 358 | 1893 / 1516 / 377 | 1918 / 1527 / 391 |
| İki kayıp tek ağ 16 | 1629 / 1092 / 537 | 1959 / 1429 / 530 | 1989 / 1444 / 545 |
| İlk açlık ölümünde 8 → 16 | 1632 / 1092 / 540 | 1965 / 1436 / 529 | 1988 / 1449 / 539 |
| Ayrı 8+8 | 1526 / 1121 / 405 | 1889 / 1461 / 428 | 1916 / 1470 / 446 |

Ayrı ağlar tek 16'ya göre aynı arka planda 80 başlangıçta daha az, 77'sinde eşit, 35'inde daha çok ölüm verdi. Yalnız açlık koluna göre toplam kazanım ise sadece 1, 4 ve 2 ölümdür. Enerji kaybı azalırken açlık kaybı arttı. Doğrudan düzeltme üç koşulda da daha düşük toplam ölüm verdi. Ortak öğrenme bölümünü ekleyince doğrudan düzeltme için 3292, 5897 ve 5824, ayrı ağlar için 3326, 5952 ve 5873 ölüm elde edildi.

**Doğrulama.** 31–33 gruplarında 004K davranışı 004L'deki öğrenme ve sınama kayıtlarıyla birebir eşleşti. Ayrı kol eklendiğinde 31–36 gruplarındaki ilk yedi kol değişmedi. Grup 37 komut satırı çıktısı toplu çalışmayla eşleşti. Sınamada ağ ve risk tahminleri sabit kaldı. Drive kullanılmadı, kişisel bireye aktarım yapılmadı.

**004N için.** Aynı iki düzeltmeyi tek tek ve birlikte sına. Özellikle güvenli besine erken yaklaşmanın katkısını düşük enerjide vazgeçmenin katkısından ayır. İki kaynağın risklerini ve besin sıklığını değiştirerek sabit kuralların hangi koşullarda zorlandığını ölç. En güçlü basit kontrolü koru. Yeni büyüme kararı için bu bulguları bekle.

### 004N · Besin kıtlığı, bolluk ve saldırı olasılığı

[Deney kodu](DIBEKGOZ_004N.py) · CPU, NumPy. Her panel 192 başlangıcı aynı 27 koşulda sınar. Başlangıç sayısını 27 ile çarpmayın. 37–39 paneli 004M tekrarı, 40–42 ana panel, 43–45 sıklık kuralı için ayrılan ek paneldir.

```bash
python DIBEKGOZ_004N.py --grup 37 38 39
python DIBEKGOZ_004N.py --grup 40 41 42
python DIBEKGOZ_004N.py --grup 43 44 45
```

**Düzen.** İlk 512 adımda 004M geçmişi kullanıldı. Sonraki 512 adımda besin fırsatı olasılığı 1/6, 1/3 veya 2/3 olarak değiştirildi. İki besin işaretinin saldırı olasılıkları düşük koşulda %5 ve %35, orta koşulda %15 ve %75, yüksek koşulda %40 ve %90 oldu. Bunlar deney için seçilmiş değerlerdir. Aynı, ters ve bağımsız arka planlar 004J'deki önceki tehlike geçmişini gösterir. Her geçmişte su ve savunma akışı eşlendi. Aynı rastgele sayılardan iç içe fırsat ve saldırı kümeleri üretildi. Birey gerçek olasılıkları görmez.

**Karşılaştırmalar.** 004K temel kararına 004M'nin erken yaklaşma ve düşük enerjide vazgeçme düzeltmeleri tek tek ve birlikte eklendi. Uzman kolu aynı iki düzeltmeyi 004M'nin ayrı 8+8 ağıyla seçer. Güncel kollarda yalnızca yaklaşılan işaretin saldırı sayımı güncellenir. Diğer kollarda B sonunda öğrenilen saldırı tahmini sabit kalır. Ağ ağırlıkları bütün sınama kollarında sabittir. Kod her koşul için toplam, enerji ve açlık ölümlerini, yaklaşma, yemek, saldırı ve iki düzeltme sayılarını verir.

**Ana sonuç.** 37–39 ve 40–42 panellerinin her birinde tek başına erken yaklaşma 004K'ya göre kıt ve normal düzeyde 18/18 koşulda daha az, bollukta 9/9 koşulda daha fazla ölüm verdi. Tek başına vazgeçme ana panelde 12 koşulda yararlı, 15'inde zararlıydı. İki sabit düzeltmeye karşı uzmanlar 7 koşulda daha az, 20'sinde daha fazla ölüm verdi. Uzmanların saldırı tahminini güncellemek 20 koşulda yararlı, 7'sinde zararlıydı.

**Ek sınama.** İlk iki panelden sonra iki yeni kol tanımlandı. Her adımda görülen fırsat için 1, yoksa 0 alınır. Tahmin 0,5 ile başlar, gözlemle arasındaki farkın 1/32'si eklenir. Önceki adımın tahmini 0,5'in altındaysa erken yaklaşma düzeltmesine izin verilir. Diğer davranışlar sürer. Bu koşul hem iki sabit düzeltmeye hem uzmanlara uygulandı. Sıklık tahmini B'den A'ya kesintisiz taşınır. Eşik ve güncelleme hızı elle seçildi. 43–45 paneli bu seçimden sonra ölçüldü.

| 43–45, aynı arka plan | Risk | 004K | Erken | Vazgeç | İkisi | Uzman | Sıklık + kural | Sıklık + uzman |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Kıt | Düşük | 2077 | 1787 | 2100 | 1801 | 1834 | 1801 | 1834 |
| Kıt | Orta | 2571 | 2270 | 2581 | 2268 | 2304 | 2268 | 2304 |
| Kıt | Yüksek | 3171 | 3014 | 3162 | 3008 | 3036 | 3008 | 3036 |
| Normal | Düşük | 1102 | 948 | 1118 | 958 | 974 | 960 | 975 |
| Normal | Orta | 1746 | 1473 | 1730 | 1478 | 1506 | 1480 | 1508 |
| Normal | Yüksek | 2681 | 2561 | 2664 | 2539 | 2563 | 2540 | 2563 |
| Bol | Düşük | 847 | 856 | 848 | 856 | 854 | 844 | 844 |
| Bol | Orta | 1465 | 1488 | 1456 | 1480 | 1486 | 1463 | 1463 |
| Bol | Yüksek | 2590 | 2741 | 2578 | 2733 | 2712 | 2585 | 2573 |

Tablo 512 adımlık A bölümünde biriken ölüm olaylarını verir. Kıt ve orta riskte 004K → yalnız erken geçişinde açlık ölümü 1708 → 1420, enerji ölümü 863 → 850 oldu. Bol ve yüksek riskte aynı karşılaştırmada açlık 31 → 13 düşerken enerji 2559 → 2728 yükseldi. Daha az açlık ölümü her zaman daha iyi hayatta kalma sağlamadı.

**Üç arka plan birlikte.** Ek panelde erken yaklaşma etkisinin yönü yine 18/18 kıt ve normal koşulda yararlı, 9/9 bol koşulda zararlıydı. Sıklık + kural, iki sabit düzeltmeye kıyasla bollukta 9/9 kazandı, kıtlıkta 9/9 eşit kaldı, normal sıklıkta 9/9 koşulda 1–3 ek ölüme yol açtı. Bollukta dokuz koşulun toplamı 17544 → 16906 oldu. Tüm koşullara eşit ağırlık verilirse 57277 → 56656. Gerçek ortamların dağılımı bilinmiyor. Uzmanlara da sıklık eklenince toplam 58186 → 57723 oldu. Sıklık + uzman, sıklık + kurala göre 4 koşulda iyi, 3'ünde eşit, 20'sinde kötüydü. 004K'ya karşı sıklık + kural 26 koşulda daha az, birinde dört fazla ölüm verdi.

**Doğrulama.** 37–39 panelinde standart besin ve riskte 004K, iki düzeltme ve uzman kolları 004M ile başlangıç bazında eşleşti. İki yeni kol eklenince 37–42'de ilk sekiz kolun sonuçları değişmedi. Grup 43 komutu ayrıca tekrarlandı. Kişisel birey kullanılmadı.

**004O için.** Sabit sıklık eşiğini güçlü kontrol olarak koru. Besin sıklığını giriş olarak alan bir karar bağlantısının erken yaklaşmayı hangi koşulda durduracağını kendi deneyiminden öğrenmesini sına. Kıt → bol ve bol → kıt geçişlerinde ilk 64 adımı, uyum gecikmesini, açlık ile enerji kaybını ve toplam ölümü ölç. Sıklık bilgisi olan ve olmayan eş büyüklükteki ağları karşılaştır.
### 004O · Besin sıklığına göre erken yaklaşmayı öğrenme

[Deney kodu](DIBEKGOZ_004O.py) · CPU, Python 3.12, NumPy. 43–45 önceki başlangıçlar, 46–48 yeni başlangıçlar. Her panel 192 başlangıcı aynı üç arka planda ve dört besin dizisinde kullanır.

```bash
python DIBEKGOZ_004O.py --grup 43 44 45
python DIBEKGOZ_004O.py --grup 46 47 48
```

**Düzen.** B'nin 512 adımında kıtlık (1/6) ve bolluk (2/3) 128 adımda bir dönüşür. İlk yön dengelidir. Erken yaklaşmaya uygun ve olağan keşif olmayan fırsatlarda rastgele yarı yarıya beklenir veya yaklaşılır. Her birey kendi geçmişiyle öğrenir. A sınaması 24 stok ve 12 enerjiyle başlar. Ağırlıklar ve besin saldırı tahminleri sabittir. Görülen sıklığın 1/32 ağırlıklı ortalaması güncellenir. İlk 256 adımdan sonra ortam aynı kalır veya değişir. Bu noktada hiçbir durum sıfırlanmaz. Birey geçiş zamanını ve gerçek olasılığı görmez. Saldırı riskleri %15 ve %75'tir. Tüm kollarda 004N'nin düşük enerjide vazgeçme kuralı ve olağan keşif korunur.

**Ağlar.** Her aday 4 giriş, 8 gizli birim, 2 çıkış ve 58 parametre kullanır. Stok, enerji, tahmini risk ortaktır. Dördüncü giriş sıklık tahminidir. Eş kontrolünde bu giriş sıfırlanır. Her çift aynı başlangıç ağırlıklarını ve aynı deneyimleri kullanır.

- Fırsat ağı sonraki dört adımda hiç fırsat çıkmamasını tahmin eder. İki çıkışın ortalaması 1/16'yı aşarsa erken yaklaşmaya izin verir. Bu kararı tahmine bağlayan eşik elle seçildi.
- Ölüm ağı, ilgili eylemle başlayan 12 adımda ölüm riskini tahmin eder. Erken gitmenin tahmini riski beklemekten düşükse erken gider. Sadece rastgele seçilmiş ve uygulanmış eylemlerden öğrenir. Yeni panelde arka plana göre birey başına ortalama 19–26 etiketli karar vardır. Fırsat ağında 508 pencere vardır. Hedefler farklı miktarda veri sağladığından karşılaştırma öncelikle her ağın kendi sıklıksız eşiyledir.
- 004N kontrolünde sıklık 0,5 altında ise erken yaklaşmaya izin verilir. Diğer iki kontrol erken yaklaşma iznini sürekli açık veya kapalı tutar.

**Yeni panel.** Tabloda üç arka planın toplam ölüm olayları var. İlk 64 adım, geçiş sonrası 256 adımın içindedir. Son iki sütun 512 adımın tamamını kapsar. Tekrarlanan başlangıçlar bağımsız yeni bireyler sayılmamalı.

| Yöntem | İki yönde ilk 64 | Kıt → bol 256 | Bol → kıt 256 | İki geçiş dizisi 512 | İki sabit dizi 512 |
|---|---:|---:|---:|---:|---:|
| Erken kapalı | 1426 | 2190 | 3838 | 12932 | 12981 |
| Erken açık | 1292 | 2187 | 3344 | 12177 | 12250 |
| 004N | 1390 | 2171 | 3443 | 12168 | 12169 |
| Fırsat, sıklıksız | 1292 | 2187 | 3344 | 12177 | 12250 |
| Fırsat, sıklıklı | 1314 | 2176 | 3364 | 12143 | 12205 |
| Ölüm, sıklıksız | 1366 | 2201 | 3623 | 12674 | 12718 |
| Ölüm, sıklıklı | 1359 | 2185 | 3622 | 12641 | 12703 |

**Uyum.** Değerlendirici stok 15, enerji 10 ve risk 0,2 ile erken yaklaşma iznini tarar. Değişimden hemen önce eski koşula uygun davrananlar arasından yeni koşula uygun 16 ardışık karar verenler sayılır. Gecikme bu dizinin ilk adımıdır. Ölçüm gerçek besin toplama zamanı değildir.

Yeni panelin aynı tehlike arka planında 004N iki yönde de 192/192 geçiş yaptı. Ortanca başlangıç kıt → bol için 38, bol → kıt için 14 adımdı. Fırsat ağı kıt → bol yönünde 92/192 geçiş yaptı, medyan 114 adımdı. Ters yönde değişimden önce yalnız 56/192 bolluğa uygun biçimde erken yaklaşmayı kapatmıştı. Bu 56 başlangıç da geçiş yaptı, medyan 4,5 adımdı. Öteki 136 başlangıç zaten erken yaklaşmaya izin veriyordu. Bu yüzden kısa medyan tek başına hızlı uyum kanıtı değildir.

**Karar.** Sıklık girdisiyle fırsat ağının toplam ölümleri yeni panelde 24427’den 24348’e, önceki panelde 25049’dan 24921’e indi. Aynı toplamlar 004N'de 24337 ve 24957 idi. İki panelde üstünlük yön değiştirdi. Erken yaklaşmayı sürekli açık tutmak yeni panelde geçiş sonrası ilk 64 adımda en düşük toplamı sıklıksız fırsat ağıyla paylaştı. Ölüm ağı veri kısıtıyla birlikte değerlendirilmelidir. İlk 256 adımda eşlenmiş gelecekler, geçişin ilk kararında sabit taramalar ve sınama sonu ağırlıkları doğrulandı. Grup 46 komutu tekrarlandı. Drive kullanılmadı, kişisel bireye aktarım yapılmadı.

**004P için.** Fırsat tahmininin doğruluğunu ve bu tahminden erken yaklaşma kararına geçişi ayrı ölç. Bollukta gereksiz izinleri, kıtlıkta kaçırılan fırsatları ve geçişsiz kontrolleri izle. Eşik seçimini ön panelle sınırla, yeni başlangıçlarda değiştirme. 004N ve sürekli erken yaklaşma kontrollerini koru.
### 004P · Fırsat tahminini karar eşiğinden ayırma

[Deney kodu](DIBEKGOZ_004P.py) · CPU, Python 3.12, NumPy. 004O ile aynı B eğitimi, sabit test ağırlıkları ve dört A dizisi. Ön panel ve yeni panel ayrı çalıştırılır.

```bash
python DIBEKGOZ_004P.py --grup 46 47 48
python DIBEKGOZ_004P.py --grup 49 50 51
```

**Ön seçim.** 46–48 gruplarında 11 eşik üç arka plan ve dört dizinin eşit ağırlıklı 512 adımlık A ölüm toplamına göre karşılaştırıldı. 0,10 eşiği 24.330 ölümle seçildi. Eski 0,0625 eşiği 24.348, 004N 24.337 verdi. 49–51 gruplarında yalnız önceden sabitlenen 0,10 ile eski eşik ve kontroller çalıştırıldı. Her panel 192 başlangıçtır. Her başlangıcın 12 sonucu bağımlıdır.

**Tahmin.** Her yöntem aynı 004N kolunun stok, enerji ve risk değerleriyle puanlandı. Hedef bir sonraki dört adımda hiç fırsat çıkmamasıdır. Brier, olasılıkla 0/1 sonuç arasındaki farkın karesinin ortalamasıdır. Düşük değer iyidir. Her 512 adımın ilk 508'inde tam izlem vardır. Kıtlık ve bolluk ortalamalarında geçiş sınırını aşan dört pencere ayrıca çıkarıldı. Basit formül, son fırsat sıklığının üstel ortalaması p için (1−p)⁴ değeridir. Yalnız tanı hesabında kullanıldı.

| Yeni panel | Tüm adımlarda Brier | Erken karara uygun olaylarda Brier | Bollukta ortalama | Kıtlıkta ortalama |
|---|---:|---:|---:|---:|
| Sıklıksız ağ | 0,18777 | 0,11421 | %23,68 | %27,60 |
| Sıklıklı ağ | 0,14925 | 0,06608 | %9,88 | %44,54 |
| Basit formül | 0,14469 | 0,06033 | %2,99 | %44,24 |
| Gerçekleşen | — | — | %1,17 | %48,06 |

**Karar.** Ortak 004N durumunda 55.699 uygun bolluk fırsatında erken yaklaşma izni 42.127'den 17.787'ye indi. Kıtlıkta 11.939 uygun olayda izin vermeme 43'ten 166'ya çıktı. Bunlar 004N'nin erken yaklaşma tercihiyle uyuşmazlıklardır. Her birinin yanlış olduğu varsayılmadı. Gerçek ölüm sonuçları her kolun kendi kararlarıyla aşağıda verildi.

| Yeni panelde ölüm olayları | İlk 64, iki geçiş | Kıt → bol son 256 | Bol → kıt son 256 | Geçişli 512 | Sabit 512 | Toplam |
|---|---:|---:|---:|---:|---:|---:|
| Erken kapalı | 1426 | 2190 | 3838 | 13197 | 13213 | 26410 |
| Erken açık | 1294 | 2187 | 3344 | 12602 | 12646 | 25248 |
| 004N | 1344 | 2171 | 3443 | 12469 | 12467 | 24936 |
| Sıklıksız ağ | 1294 | 2187 | 3344 | 12602 | 12646 | 25248 |
| 004O, 0,0625 | 1298 | 2176 | 3364 | 12536 | 12576 | 25112 |
| 004P, 0,10 | 1317 | 2171 | 3393 | 12467 | 12520 | 24987 |

İlk 64 ve son 256 sayıları geçiş anından başlar, 512 toplamlarına dahildir. B maliyeti tüm kollarda ortak. Yeni eksi eski eşik farkı −125, başlangıç bazında eşlenmiş 10.000 yeniden örneklemede yaklaşık %95 aralık −263 ile +10. Yeni eksi 004N farkı +51, aralık −51 ile +152. İki aralık da sıfırı içeriyor.

**Uyum.** 004O'daki sabit stok 15, enerji 10, risk 0,2 taramasında 16 adım aralıksız uygun izin arandı. Aynı tehlike arka planında kıt → bol geçişinde 192 başlangıcın tamamı önce erken yaklaşmaya izin veriyordu. 004N'de 192, eski eşikte 77, yeni eşikte 175 başlangıç izni kapattı. Uyum gösterenlerde medyan başlangıç sırasıyla 38,5, 101 ve 63 adımdı. Ters ve bağımsız arka planlarda eski → yeni sonuçlar 82 → 173 ve 87 → 164 oldu. Bol → kıt yönünde aynı arka planda yeni eşik için önceden kapalı 154 başlangıcın tamamı yeniden açtı, medyan 9 adımdı.

**Denetim ve karar.** 46–48 panelinde 004O'dan korunan beş kolun dört penceresi ve 004N ile eski eşiğin geçiş zamanları eşleşti. Tahminler sonuç görülmeden üretilir. Ölçüm etiketleri karara verilmez. Sıklık bilgisi yararlı, bollukta tahmin yüksek kalıyor. Yeni eşik tek başına güvenilir üstünlük göstermedi. Drive kullanılmadı, kişisel bireye aktarım yapılmadı.

**004Q için.** Basit formülü karar veren kol olarak ekle. 004N ve iki ağ eşiğini koru. Aynı ortalama sıklıkta düzenli, bağımsız ve kümelenmiş besin dizilerini karşılaştır. Son fırsattan beri geçen süreyi gören eş büyüklükte bir ağı sına. Böylece sıklığın tek başına açıklayamadığı zaman örüntülerinde öğrenmenin değerini ölç.

### 004Q · Besin fırsatlarının zamanlaması

[Deney kodu](DIBEKGOZ_004Q.py) · Depo kökünde Python 3.12 ve NumPy ile `python DIBEKGOZ_004Q.py --grup 52 53 54`.

192 yeni başlangıcın her birinde üç tehlike arka planı, iki fırsat sayısı ve üç zaman düzeni var. Her 512 adımda tam 64 veya 128 fırsat sunuldu. Düzenli dizide her 8 veya 4 adımda bir, kümeli dizide her 32 veya 16 adımda art arda dört fırsat var. Başlangıç fazı rastgele. Rastgele dizide zamanlar yerine koymadan seçildi. Fırsat sayısı eşit, elde edilen besin değişebilir.

Her koşulda kendi B geçmişinde 512 adım eğitim, aynı düzende 512 adım sabit ağırlıklarla A testi yapıldı. A başında beden yenilendi, risk, sıklık ve süre bilgisi korundu. Düzen değişimine aktarım ölçülmedi. İki ağ da 5–8–2 ve 66 parametreli. Başlangıç ağırlıkları ve eğitim deneyimleri aynı. Stok, enerji, risk ve sıklığa ek beşinci girdi birinde sıfır, diğerinde önceki fırsattan sonra tamamlanmış boş adım sayısı (16'da sınırlı ve ölçekli). Sayaç dışarıdan verildi. Ağ kendi saatini geliştirmedi. 004N kuralı ve son sıklık p ile (1−p)⁴ > 0,10 kararı ayrıca çalıştı.

**Tahmin.** Sonraki dört adımda hiç fırsat çıkmaması için Brier hatası. Düşük değer daha iyi. 004N'nin ortak durumlarında ilk 508 adım ve bu adımlardaki 39.779 uygun erken karar anı ayrı puanlandı.

| Zamanlama | Sıklık | Süre ekli | Karar anında sıklık | Karar anında süre ekli |
|---|---:|---:|---:|---:|
| Düzenli | 0,12472 | 0,08933 | 0,08467 | 0,20322 |
| Rastgele | 0,23355 | 0,23566 | 0,22948 | 0,23123 |
| Kümeli | 0,18108 | 0,15539 | 0,39969 | 0,46855 |
| Birlikte | 0,17978 | 0,16013 | 0,20616 | 0,27525 |

Formülün genel hatası 0,24160 ve karar anındaki hatası 0,20594.

**Hayatta kalma.** Her kol kendi bedeniyle ilerledi. Ölüm sonrası beden yenilenir. Enerji tükenmesi saldırı ve çevresel maliyetleri kapsar, stok da aynı anda biterse enerjiye yazılır.

| Kol | Enerji | Açlık | Toplam ölüm |
|---|---:|---:|---:|
| 004N | 19.876 | 22.626 | 42.502 |
| Formül | 19.876 | 22.626 | 42.502 |
| Sıklık 0,0625 | 19.676 | 23.494 | 43.170 |
| Sıklık 0,10 | 19.676 | 23.494 | 43.170 |
| Süre ekli 0,0625 | 19.673 | 23.504 | 43.177 |
| Süre ekli 0,10 | 19.655 | 23.539 | 43.194 |

0,10 eşiğinde süre eklemek 45 ek açlık ölümü ve 21 daha az enerji ölümüyle sonuçlandı. Net +24 ölüm için başlangıç düzeyinde 18 koşulu birlikte tutan 10.000 eşlenmiş yeniden örneklemenin yaklaşık %95 aralığı +4 ile +45. 0,0625 eşiğinde net +7 için aralık −3 ile +20. Çoklu karşılaştırma düzeltmesi yapılmadı.

**Sınır.** Düzenli 128 fırsatta sonraki dört adımda mutlaka fırsat var. Hedef her zaman sıfır. Buna rağmen her iki ağda 0,10 eşiğinde 1.875, 004N'de 1.007 açlık ölümü görüldü. Yeni fırsatın çıkması güvenle yemek alınacağını garanti etmiyor. Bu gözlem tek başına ölüm farkının nedenini kanıtlamaz. 004N karşılaştırma için korunuyor. Drive kullanılmadı.

**004R için.** Aynı B geçmişiyle yalnız fırsat anlarında öğrenmeyi ve sonraki dört adımda başarılı beslenme olmamasını ayrı ayrı sına. Başarılı beslenme davranışa bağlı olduğu için yalnız gözlenen eylemlerin sonuçlarını kullan ve her kolu kendi hayatta kalma sonuçlarıyla değerlendir.


### 004R · Karar anı eğitimi ve başarılı beslenme

[Deney kodu](DIBEKGOZ_004R.py) · Depo kökünde Python 3.12 ve NumPy ile `python DIBEKGOZ_004R.py --grup 55 56 57`.

192 yeni başlangıç × 3 tehlike arka planı × 2 fırsat sayısı × 3 zaman düzeni. Her kolda 3.456 koşu, koşu başına 512 adım ortak B geçmişi ve 512 adım bağımsız A testi. Ölüm sonrası beden yenilenir. 004Q'nun süre girdili 66 parametreli ağı, ilk ağırlıklar, 40 eğitim güncellemesi ve 0,10 eşiği sabit. A'da eğitim yok. 004N ayrı kontrol.

Tüm adımlar ilk 508 zamanı kapsar. Karar alt kümesinde fırsat var, erken yaklaşma mümkün ve merak kararı zorlamıyor. Ortanca 10 örnek kaldı. Örneksiz 13 koşuda iki karar kolu 004N'ye döndü. Fırsat ağı gelecek dört adımda hiç fırsat çıkmamasını, yemek ağı aynı sürede mevcut bedenin başarılı beslenememesini tahmin eder. Şimdiki öğün sayılmaz. Ölümden sonraki öğünler ve ölüm adımındaki öğün sayılmaz. Hedef, gözlenen davranışa bağlıdır. Denenmeyen eylemin sonucu hakkında bilgi verilmez.

| Eğitim hedefi ve örnekler | Enerji tükenmesi | Açlık | Toplam ölüm |
|---|---:|---:|---:|
| 004N kuralı | 20.173 | 22.607 | 42.780 |
| Fırsat, tüm adımlar (004Q) | 20.058 | 23.448 | 43.506 |
| Fırsat, karar anları | 19.994 | 23.870 | 43.864 |
| Yemek, tüm adımlar | 20.173 | 22.607 | 42.780 |
| Yemek, karar anları | 20.163 | 22.633 | 42.796 |

Yemek ve fırsat hedeflerini tüm adımlarda karşılaştırınca toplam fark −726. Başlangıcın 18 koşulunu birlikte tutan 10.000 eşlenmiş yeniden örneklemede yaklaşık %95 aralık −844 ile −606. Açlık −841, enerji tükenmesi +115. Enerji kaybı çevreyi ve saldırıyı içerir. İki neden çakışırsa enerjiye yazılır. Kazancın 709'u düzenli 128 fırsattan, 17'si kümeli 128 fırsattan geldi. Diğer dört zamanlama ve sıklık birleşiminde net fark sıfır.

004N'nin 40.280 uygun kararında tüm adımlardan karar alt kümesine geçince fırsat Brier hatası 0,27618'den 0,14171'e düştü, toplam ölüm 358 arttı. Yemek hedefinde hata 0,07015'ten 0,08091'e, ölüm 16 arttı. Hedefler farklı olduğundan hata yalnız aynı hedef içinde karşılaştırılmalı.

**Denetim ve karar.** 52. grupta 004N ve 004Q süreli 0,10 kolunun altı sayacı tekrarlandı. Yeni panelde yemek-tümü ile 004N'nin altı sayacı 3.456 koşunun her birinde eşit. Bu, her adımda aynı kararı verdiklerini veya ağın farklı koşullara genelleme yaptığını kanıtlamaz. 004N korundu. Asıl bireye aktarım ve Drive erişimi yok.

**004S için.** Erken yaklaşmayı sürekli açık ve sürekli kapalı tutan kontroller ekle. Bolluk ve yüksek saldırı riski dahil farklı koşullarda uygun her fırsatta ağın iznini kaydet. Ağın ne zaman vazgeçtiğini ve bunun yaşam süresine katkısını ölç.


### 004S · Erken yaklaşma kararını sınama

[Deney kodu](DIBEKGOZ_004S.py) · Python 3.12 ve NumPy ile depo kökünde `python DIBEKGOZ_004S.py --grup 58 59 60 --kaydet`. İsteğe bağlı kayıt her grup için NPZ oluşturur. log dizisinde her satır bir başlangıç, her sütun bir test adımıdır. −1 uygun olmayan anı, diğer değerler ağın tahminini gösterir.

Her panelde 192 yeni başlangıç × üç tehlike arka planı × dört dünya var. Paneller aynı başlangıçları kullanır. Her kolda 512 adım eğitim ve 512 adım test. Yerel panelde eğitim ve test aynı dağılımdan. Ortak panelde her başlangıç ve arka plan için tek bir eğitim geçmişi dört teste kopyalandı. Eğitimde fırsat olasılığı 1/3, iki kaynağın saldırı oranları %15 ve %75. Testte ağ ağırlıkları ve öğrenilmiş kaynak riskleri sabit, beden ve fırsat geçmişi güncel. Paneller arasındaki fark yalnızca ağ ağırlıklarına bağlanamaz.

004N ortamında kıtlıkta fırsat olasılığı 1/6, bollukta 2/3. Düşük riskte iki kaynağın saldırı olasılıkları %5 ve %35, yüksek riskte %40 ve %90. Erken yaklaşma yalnız fırsat varsa, stok 13–18, enerji en az 8, tahmini risk en çok %50 iken ve merak seçimi zorlamıyorsa ölçüldü. Kontroller bu izni sürekli kapatır veya açar. Temel yaklaşma ve merak korunur. 004N sıklık tahmini 0,5 altındayken izin verir. 004R'nin 66 parametreli yemek-tümü ağı gelecek dört adımda beslenememe tahmini 0,10 üstündeyse izin verir.

| Yerel eğitim | Erken kapalı ölüm | Erken açık ölüm | 004N ölüm | Ağ ölüm | Ağ izin / uygun |
|---|---:|---:|---:|---:|---:|
| Kıt, düşük | 6.153 | 5.517 | 5.517 | 5.517 | 10.367 / 10.367 |
| Kıt, yüksek | 10.472 | 10.193 | 10.193 | 10.193 | 3.504 / 3.504 |
| Bol, düşük | 4.237 | 4.642 | 4.235 | 4.642 | 24.391 / 24.391 |
| Bol, yüksek | 8.770 | 9.137 | 8.765 | 9.137 | 14.088 / 14.088 |
| Toplam | 29.632 | 29.489 | 28.710 | 29.489 | 52.350 / 52.350 |
| Ortak eğitim toplamı | 28.699 | 27.992 | 27.461 | 27.992 | 48.104 / 48.104 |

Beden ölümden sonra yenilenir. Yerel panelde ağın ilk ölüme kadar ortalama adımı tablodaki sırayla 39,90, 23,86, 46,40 ve 25,18. Ölümsüz koşular 512 ile sınırlı. Ağın 004N'ye göre açlık ölümleri 9.098'den 8.993'e indi, enerji tükenmesi 19.612'den 20.496'ya çıktı. Enerji kaybı çevreyi ve saldırıları kapsar. Ağın fazla ölüm sayısı yerel eğitimde 779, ortak eğitimde 531. Başlangıcın 12 koşulunu birlikte tutan 10.000 eşlenmiş yeniden örneklemede yaklaşık %95 aralıklar sırasıyla 587–972 ve 369–697.

Her iki panelde uygun adımların tamamında izin verildi. Sürekli açık kolla adım adım eşitlik doğrulandı. En düşük uygun tahmin yerelde %11,90 ve ortakta %14,39. Kayıtlar üzerinde sonradan 0,75 eşiği denenince yerel panelde düşük riskli kıt ve bol dünyalarda tahminlerin %79,45 ve %0,52'si eşiği aştı. Ortak eğitimde bu oranlar %63,32 ve %71,67 oldu. Bu taramada değişen eylemlerle beden yeniden yürütülmedi. Yeni bir eşik seçilmedi.

**004T için.** 004S kayıtlarıyla belirlenen aday eşikleri ayrı başlangıçlarda gerçek eylemlerle karşılaştır. Ortak eğitimde aktarımı, sürekli açık ve kapalı kontrolleri ve 004N'yi koru. 004S ağ kapasitesinin yetersizliğini göstermiyor. Drive kullanılmadı.


### 004T · Karar eşiklerini gerçek eylemlerle karşılaştırma

[Deney kodu](DIBEKGOZ_004T.py) · Depo kökünde Python 3.12 ve NumPy ile `python DIBEKGOZ_004T.py --grup 61 62 63 --kaydet`. Kayıt isteğe bağlı. log dizisinin son boyutu 0,10, 0,50, 0,75 ve 0,90 eşiklerini sırasıyla gösterir. Uygun olmayan anlarda değer −1.

004S düzeninde 192 yeni başlangıç × üç tehlike arka planı × dört dünya. Her panel ve yöntem için 2.304 koşu var. Paneller aynı başlangıçları kullanır. Eğitim ve test 512'şer adım. Yerel eğitimde dünya dağılımı değişmez. Ortak eğitimde aynı geçmişten dört dünyaya geçilir. Ağın ağırlıkları ve kaynak riskleri testte sabittir. Beslenememe tahmini eşiği aşarsa uygun fırsatta erken yaklaşılır. Her yöntemde stok, enerji ve ölüm sonrası yenilenme kendi eylemlerine bağlıdır.

| Yöntem | Yerel toplam ölüm | Yerel açlık | Ortak toplam ölüm | Ortak açlık |
|---|---:|---:|---:|---:|
| Erken kapalı | 29.408 | 10.423 | 28.604 | 10.633 |
| Erken açık | 29.364 | 8.788 | 27.977 | 8.777 |
| 004N | 28.419 | 8.875 | 27.373 | 8.897 |
| Ağ 0,10 | 29.364 | 8.788 | 27.977 | 8.777 |
| Ağ 0,50 | 29.141 | 8.799 | 27.988 | 8.808 |
| Ağ 0,75 | 29.047 | 9.045 | 28.317 | 9.436 |
| Ağ 0,90 | 29.181 | 9.947 | 28.620 | 10.625 |

| Dünya | 0,75 izin oranı yerel | 0,75 izin oranı ortak | Yerelde 0,75 eksi 0,10 ölüm | Ortakta 0,75 eksi 0,10 ölüm |
|---|---:|---:|---:|---:|
| Kıt, düşük risk | %75,04 | %64,46 | +187 | +272 |
| Kıt, yüksek risk | %99,52 | %63,57 | +2 | +177 |
| Bol, düşük risk | %0,20 | %62,42 | −447 | +11 |
| Bol, yüksek risk | %65,43 | %63,06 | −59 | −120 |

İzin oranının paydası ilgili kolun uygun erken yaklaşma anlarıdır. Yerelde 0,75 eşiği eski 0,10'a göre enerji ölümlerini 574 azalttı, açlık ölümlerini 257 artırdı. Ortak eğitimde enerji ölümleri 319 azaldı, açlık ölümleri 659 arttı. Başlangıç başına 12 koşulu birlikte tutan 10.000 eşlenmiş yeniden örneklemede toplam farkın yaklaşık %95 aralığı yerelde −477 ile −157, ortak eğitimde +215 ile +461. Çoklu karşılaştırma düzeltmesi yapılmadı. 0,75 yerel sonuçlara göre öne çıkan adaydır. Yeni bir standart seçilmedi.

**Denetim ve karar.** 58. grup ayrıca çalıştırıldı. 004S'nin dört kolundaki dokuz sayaç birebir, uygun adım kayıtları 1e−12 mutlak toleransla eşleşti. 58. grup yeni sonuçlara katılmadı. 004N iki panelde de en az toplam ölümü verdi. Ağın hiç reddetmemesi 0,10 eşiğine bağlıydı. Eşiği değiştirmek aktarım sorununu çözmedi. Drive kullanılmadı.

**004U için.** Test sırasında yalnız gerçekleşmiş deneyimlerden güncellenen bir eşik dene. Ağırlıkları ve kaynak riski tahminini ilk karşılaştırmada sabit tut. Değişen eşik ile sabit eşikleri aynı akışlarda karşılaştır. Ölüm ve açlık yanında ilk uyum süresini de ölç.


### 004U · Ölüm nedenine göre değişen erken yaklaşma eşiği

[Deney kodu](DIBEKGOZ_004U.py) · Depo kökünde Python 3.12 ve NumPy ile `python DIBEKGOZ_004U.py --grup 64 65 66 --kaydet`. İsteğe bağlı NPZ dosyasında esik, karar öncesi yüzde puanlarını, ayrim ise 0,75 kolundan ilk eylem farkını gösterir. Sıfır, fark oluşmadığı anlamına gelir.

004T düzeninde 192 yeni başlangıç, üç arka plan ve dört dünya. Her panel ve yöntem için 2.304 koşu var. Her koşu 512 adım eğitim ve 512 adım test içerir. Yerelde eğitim ve test dağılımı aynı. Ortak panelde aynı geçmişten dört dünyaya geçilir. İki panel aynı başlangıçları kullanır. Testte 66 ağ parametresi ve kaynak riski tahmini sabit kalır.

Eşik %75 ile başlar. Açlık ölümünde 10 puan düşer, enerji tükenmesinde 10 puan yükselir ve %10–95 aralığında kalır. Güncelleme yalnız olaydan sonraki kararları etkiler. Beden yenilendiğinde eşik korunur. Enerji çevre veya saldırı nedeniyle bitebilir. Stok da aynı anda biterse enerjiye yazılır. Güncelleme yönünü ve adımını araştırmacı belirledi. Yalnız bir nedeni kullanan iki kontrol ve yönü ters çevrilmiş bir kontrol kendi deneyimleriyle güncellenir.

| Yöntem | Yerel ölüm | Yerel açlık | Ortak ölüm | Ortak açlık |
|---|---:|---:|---:|---:|
| Erken kapalı | 28.745 | 10.319 | 27.943 | 10.432 |
| Erken açık | 28.734 | 8.775 | 27.303 | 8.625 |
| 004N | 27.840 | 8.859 | 26.786 | 8.765 |
| 0,10 | 28.734 | 8.775 | 27.303 | 8.625 |
| 0,50 | 28.565 | 8.788 | 27.325 | 8.660 |
| 0,75 | 28.386 | 9.045 | 27.683 | 9.386 |
| 0,90 | 28.533 | 9.942 | 27.983 | 10.430 |
| İki neden | 28.189 | 9.412 | 27.152 | 9.363 |
| Yalnız açlık | 28.269 | 8.885 | 27.299 | 8.797 |
| Yalnız enerji | 28.564 | 9.987 | 27.874 | 10.272 |
| Ters yön | 28.860 | 9.143 | 27.980 | 9.500 |

Sabit 0,75'e göre yerelde 564 daha az enerji ölümü ve 367 daha çok açlık ölümü görüldü. Ortak eğitimde azalmalar sırasıyla 508 ve 23. Toplam farkın yaklaşık %95 aralığı yerelde −344 ile −51, ortak panelde −709 ile −355. Ortak panelde 0,10'a göre fark −151 ve aralık −350 ile +46. İki nedeni kullanmanın yalnız açlığa üstünlüğü de belirsiz. Başlangıç bazında 12 koşulu birlikte tutan 10.000 eşlenmiş yeniden örnekleme kullanıldı. Çoklu karşılaştırma düzeltmesi yok.

**Ortak geçmişten sonra davranış.** Son 128 adımda uygun erken yaklaşma anları üzerinden izin oranı hesaplandı. İlk uyum göstergesi kıtlıkta üç uygun fırsatta art arda izin, bollukta üç uygun fırsatta art arda rettir. Dünya bilgisi yalnız puanlayıcıya verilir. Süre, bu diziyi tamamlayan koşuların üçüncü karar adımının medyanıdır. Bu gösterge kalıcılığı veya en iyi kararı kanıtlamaz.

| Dünya | 0,75 izin | İki neden izin | Üç karar, iki neden | Medyan adım |
|---|---:|---:|---:|---:|
| Kıt, düşük risk | %64,5 | %82,2 | 459/576 | 239 |
| Kıt, yüksek risk | %61,4 | %77,3 | 427/576 | 269 |
| Bol, düşük risk | %62,0 | %0,7 | 574/576 | 72 |
| Bol, yüksek risk | %64,5 | %0,3 | 576/576 | 58 |

**Denetim ve karar.** 61. grup ayrıca tekrarlandı. 004T'nin yedi kolundaki sayaçlar birebir, tahmin kayıtları 1e−12 mutlak toleransla eşleşti. İki panelde de 004N en az toplam ölümü verdi. İlk ölüm öncesinde eşik değişemediği için ilk yaşam süresi sabit 0,75 ile aynı. Drive kullanılmadı.

**004V için.** Ölümden önce gözlenebilen stok kaybı ve doğrudan yaklaşma kaynaklı darbeyle güncellemeyi ayrı ayrı sına. Çevresel enerji kaybını saldırıdan ayır. İlk yaşam süresini ve kıtlıkta açlık ölümlerini 004U ve 004N ile karşılaştır.


### 004V · İlk ölümden önce stok ve darbe geri bildirimi

[Deney kodu](DIBEKGOZ_004V.py) · Depo kökünde Python 3.12 ve NumPy ile `python DIBEKGOZ_004V.py --grup 67 68 69 --kaydet`. Kayıt isteğe bağlı. 004U'nun 11 koluna dört yöntem eklendi. Her panelde 192 yeni başlangıç × üç arka plan × dört dünya, yöntem başına 2.304 koşu. Kıtlık alt kümesi 1.152 koşu. Aynı başlangıçlar yerel ve ortak eğitimde tekrar kullanıldı. 512 adım eğitimden sonra 512 adım test yapıldı. Her ölümden sonra beden yenilendi, eşik korundu.

Yeni kollar %75 ile başlar. Stok aşağı yönde 14 veya 6'ya geldiğinde eşik 10 puan düşer. Besine yaklaşırken alınan doğrudan darbede 10 puan yükselir. İki olay aynı anda gerçekleşirse etkileri birbirini götürür. Sinyaller yalnız hayatta kalınan adımlardan sonra uygulanır. Çevresel enerji kaybı doğrudan darbe sayılmaz. Dördüncü kol ölüm adımında ayrıca 004U kuralını kullanır. Eşik sınırları %10–95. Kuralları ve uyarı seviyelerini araştırmacı seçti. Testte 66 parametre ve kaynak riskleri sabittir.

İlk yaşam ölçümü ilk ölüm adımıdır, ölüm yoksa 512 yazılır. Karar değişikliği için yeni yöntem ile sabit %75'in eylemlerinin iki bedenin de ilk ölümünden kesin önce ayrılması aranır. Ölüm anındaki eylem ayrışması bu sayıya girmez. 004U ilk ölümden önce sabit %75 ile aynı davranır.

| Yöntem | Yerel ilk yaşam | Yerel kıtlıkta açlık ölümü | Yerel toplam ölüm | Ortak ilk yaşam | Ortak kıtlıkta açlık ölümü | Ortak toplam ölüm |
|---|---:|---:|---:|---:|---:|---:|
| 004N | 37,03 | 8.367 | 28.475 | 38,26 | 8.669 | 27.276 |
| 004U | 36,29 | 8.947 | 28.925 | 37,77 | 9.282 | 27.713 |
| Stok | 36,02 | 8.372 | 29.201 | 37,63 | 8.683 | 27.768 |
| Darbe | 35,86 | 9.599 | 29.358 | 37,77 | 10.233 | 28.388 |
| Stok ve darbe | 36,01 | 8.373 | 29.160 | 37,72 | 8.688 | 27.730 |
| Stok, darbe ve 004U | 36,01 | 8.395 | 28.940 | 37,72 | 8.709 | 27.543 |

Stok ve darbe birlikte yerelde 317/2.304, ortak geçmişte 369/2.304 koşuda ilk ölümden önce eylemi değiştirdi. 004U'ya göre ilk yaşam farkı yerelde −0,29 adım (yaklaşık %95 aralık −1,21 ile +0,57), ortak eğitimde −0,05 (−0,75 ile +0,63). Kıtlıkta açlık ölümleri sırasıyla 574 ve 594 azaldı. Tek başına stok uyarısıyla da benzer azalma görüldü.

| Stok ve darbe eksi 004U | Yerel ölüm farkı | Ortak ölüm farkı |
|---|---:|---:|
| Kıt, düşük risk | −359 | −266 |
| Kıt, yüksek risk | −26 | −191 |
| Bol, düşük risk | +326 | +45 |
| Bol, yüksek risk | +294 | +429 |
| Tümü | +235 | +17 |

Ölüm sonrası güncelleme de eklenince 004U'ya göre yerel fark +15 (−129 ile +162), ortak fark −170 (−329 ile −10). Aralıklar başlangıç başına 12 koşulu bir arada tutan 10.000 eşlenmiş yeniden örneklemeden geldi. Çoklu karşılaştırma düzeltmesi yapılmadı. Ortak eğitimdeki kazanım yerelde doğrulanmadı.

**Denetim ve karar.** 64. grup ayrıca tekrarlandı. Önceki 11 kolun sonuçları ve kayıtları 004U ile 1e−12 mutlak toleransla eşleşti. 64. grup yeni panele katılmadı. 004N her iki panelde en az toplam ölümü verdi. Drive kullanılmadı.

**004W için.** Stok 14 ve 6 uyarılarını ayır. Aynı stok düzeyinde son besin fırsatlarının seyrek veya sık olmasına göre uyarının etkisini karşılaştır. Bollukta gereksiz erken yaklaşma artmadan kıtlıktaki kazanım korunuyor mu? Ortam etiketini ağa verme.


### 004W · Stok uyarısı hangi koşullarda işe yarıyor?

[Deney kodu](DIBEKGOZ_004W.py) · Depo kökünde Python 3.12 ve NumPy ile `python DIBEKGOZ_004W.py --grup 70 71 72 --kaydet`. NPZ kaydı isteğe bağlıdır.

192 yeni başlangıç × üç arka plan × dört dünya, yöntem ve panel başına 2.304 koşu. Yerel eğitimde her ağ kendi dünyasına benzer koşullarda, ortak eğitimde aynı geçmişten gelen ağ dört farklı dünyada sınandı. Paneller aynı başlangıçları kullanır. 512 eğitim adımından sonra 512 test adımı yürütüldü. Beden ölümden sonra yenilenir. Ağın 66 parametresi testte sabittir.

004V'nin stok ve darbe kolu temel alındı. Eşik %75'ten başlar. Yaşanan doğrudan darbede 10 puan artar, stok seçilen düzeye düştüğünde 10 puan azalır. Eşzamanlı etkiler birbirini götürür. Ölüm adımlarında güncelleme yapılmaz. 14 ve 6 ayrı ayrı ve birlikte sınandı. Koşullu sürümde stok uyarısı yalnız önceki adımların üstel fırsat sıklığı 0,5'in altındaysa etkilidir. Her adım sonunda sıklık gözleme doğru farkın 1/32'si kadar güncellenir. Bu koşulu araştırmacı tanımladı. Dünya etiketi karara verilmez.

| Stok uyarısı | Yerel toplam ölüm | Yerel kıtlıkta açlık | Ortak toplam ölüm | Ortak kıtlıkta açlık |
|---|---:|---:|---:|---:|
| 004N | 28.325 | 8.405 | 27.162 | 8.598 |
| 14 | 29.166 | 8.417 | 27.760 | 8.633 |
| 6 | 28.478 | 8.596 | 27.394 | 8.831 |
| 14 ve 6 (004V stok ve darbe) | 29.208 | 8.414 | 27.771 | 8.610 |
| Seyrekse 14 | 28.352 | 8.417 | 27.285 | 8.633 |
| Seyrekse 6 | 28.479 | 8.596 | 27.360 | 8.831 |
| Seyrekse 14 ve 6 | 28.353 | 8.414 | 27.271 | 8.610 |

İki seviyeyi sıklığa bağlamak bollukta erken yaklaşma izinlerini yerelde 32.015'ten 589'a, ortak eğitimde 33.619'dan 7.849'a düşürdü. Toplam ölümlerdeki farkın tamamı bollukta oluştu. Yerelde −855 (yaklaşık %95 aralık −991 ile −721), ortak eğitimde −500 (−624 ile −380). Kıtlıktaki açlık ölümleri aynı kaldı. Kazancın çoğu 14 uyarısını koşula bağlayınca da görüldü. İlk yaşam ortalaması yerelde 34,24'ten 34,03'e, ortak eğitimde 37,36'dan 36,81'e indi. 004N'ye göre toplam fark +28 (−5 ile +61) ve +109 (+47 ile +171). 004N karşılaştırma için korunuyor.

**Sabit stok kontrolü.** Aynı 2.304 çevre akışında stok her adım 24'e tamamlandı. Bu düzeyde temel ve erken yaklaşma kapalı olduğundan ağın kararı etkisizdir. Fırsat anındaki 1/16 olasılıklı dış keşif açıkken 30.330 yaklaşma, 13.443 darbe ve 12.943 enerji ölümü görüldü. Keşif kapalıyken 9.032 enerji ölümü vardı. İki durumda da açlık ölümü sıfır. Fark +3.911 (yaklaşık %95 aralık +3.672 ile +4.155). Beden her ölümde yenilenir. Bu kontrol, bilgi edinmenin yarar sağlamadığı sabit stok ortamında dış kuralın maliyetini gösterir. Öğrenilmiş bir bağımlılık veya genel keşif maliyeti ölçülmedi.

**Denetim.** 67. gruptaki 15 eski kolun sayaçları ve kayıtları 004V ile 1e−12 mutlak toleransla eşleşti. Bu grup yeni sonuçlara katılmadı. Aralıklar başlangıç başına 12 koşulu bir arada tutan 10.000 eşlenmiş yeniden örneklemeden geldi. Çoklu karşılaştırma düzeltmesi yok. Drive kullanılmadı.

**004X için.** Besinsiz bir görevde sınırlı hesaplama bütçesini sınamaya başla. Aşağıdaki araştırma yönü, bu deneyin sonucundan ayrı bir öneridir.

### 004W sırasında önerilen geçiş planı

Besin oyunu karşılaştırma için korunacak. Amaç, bir kaynağın ne zaman harcanacağına ve hangi fırsat için risk alınacağına ilişkin deneyimin başka görevlere aktarılıp aktarılamadığını ölçmek. Stok değişkeninin adını değiştirmek aktarım kanıtı sayılmaz.

İlk aday, besin ve açlık bulunmayan bir karar görevi. Her turda sabit bir hesaplama bütçesi olsun. Birey hemen yanıt verebilir veya birim maliyet ödeyerek ek bir gözlem isteyebilir. Bazı durumlarda ek bilgi hatayı azaltırken bazılarında gereksizdir. Başarıyı aynı bütçedeki doğru kararlar, gereksiz harcama ve zamanında tamamlanan görevlerle ölç. Bu bütçe simülasyondur. Donanımın gerçek elektrik tüketimini temsil ettiği iddia edilmez.

Aynı gözlemler ve bütçeyle önceki deneyimi taşıyan, baştan öğrenen ve sabit kural kullanan kolları karşılaştır. Eski becerinin korunup korunmadığını ayrıca besin oyununa dönerek ölç. Daha sonra sınırlı bellekle hangi deneyimi saklayacağını seçme ve bilgi paylaşma gibi ayrı ihtiyaçlar denenebilir. İlk bütçe deneyi 004X bölümünde yer alıyor. Bellek seçimi ve bilgi paylaşımı henüz sınanmadı.


### 004X · Besinsiz görevde sınırlı doğrulama bütçesi

[Deney kodu](DIBEKGOZ_004X.py) · Depo kökünde Python 3.12 ve NumPy ile `python DIBEKGOZ_004X.py --grup 73 74 75 --kaydet`. NPZ kayıtları isteğe bağlı.

**Soru.** Besin deneyiminde edinilmiş ağırlıklar hangi kararın ek bilgiye ihtiyaç duyduğunu öğrenmeyi kolaylaştırır mı? 192 yeni başlangıç için 004W'nin ortak eğitimindeki 004R yemek-tümü ağı yeniden üretildi. Tek tehlike arka planı (aynı), normal sıklık ve orta risk kullanıldı. Her bireyin 512 adımlık besin geçmişi ayrı. Drive'daki kişisel kayıt kullanılmadı. Aktarılan unsur ağ ağırlıklarıdır. 004W'deki elle tanımlanan eşik güncellemesi, risk tablosu ve stok durumu aktarılmadı.

**Besinsiz görev.** Tur başına 16 ikili aday yanıt var. Sinyal gücü, kararlılık, gürültü, kaynak uyumu ve ölçüm yaşı adayın hata olasılığını etkiliyor. Ağ bu beş sayısal ipucunu eski beş girişin yerinde kullanıyor. İki çıkışın ortalaması hatayı tahmin ediyor. Ayrılan bütçe kadar en yüksek puanlı aday kesin olarak doğrulanıyor. Diğer yanıtlar olduğu gibi kalıyor. Tüm yöntemler tüm yanıtları tur içinde teslim eder. Hemen yanıt kontrolü bütçe harcamaz. Diğerleri ana testte dört, ek testlerde iki ve sekiz doğrulama kullanır. Bütçeyi bitirmek zorunlu olduğundan yalnızca öncelik sıralaması sınandı. Gerçek işlemci tüketimi ve ne zaman durulacağı ölçülmedi.

İlk 32 turda her karar grubu kapandıktan sonra tüm adayların gerçek hata etiketleri verildi ve tur başına bir Adam güncellemesi yapıldı. Sıfır ve gizli aktarım aynı ilk çıkış değerlerini kullandı. Tam aktarım tüm 66 parametreyle, gizli aktarım ilk 48 parametreyle başladı. Öğrenen kollarda 66 parametrenin tamamı güncellendi. Diğer 32 turda yeni sorular üzerinde ağırlıklar sabit kaldı. Bütçeler aynı tahmin sıralamasını paylaşır. Gerçek hata olasılığı yalnız ayrıcalıklı referansın sıralamasında kullanılır.

| Yöntem | İlk 8 tur, 4 hak | Test 2 hak | Test 4 hak | Test 8 hak | Test 4 hak, doğru |
|---|---:|---:|---:|---:|---:|
| Hemen yanıt | %79,88 | %80,25 | %80,25 | %80,25 | 78.886 |
| Rastgele doğrulama | %84,94 | %82,77 | %85,24 | %90,24 | 83.794 |
| En zayıf sinyal | %87,53 | %84,32 | %87,89 | %93,54 | 86.396 |
| Besin ağı sabit | %82,81 | %81,50 | %83,08 | %87,25 | 81.675 |
| Tam aktarım | %82,97 | %84,20 | %87,55 | %92,95 | 86.061 |
| Gizli aktarım | %86,22 | %85,01 | %88,78 | %94,49 | 87.275 |
| Sıfırdan öğrenme | %86,35 | %85,01 | %88,79 | %94,55 | 87.288 |
| Gerçek olasılık referansı | %88,94 | %85,24 | %89,21 | %95,10 | 87.701 |

Ana testte yöntem başına 98.304 yanıt var. Sıfırdan öğrenme 24.576 doğrulamanın 8.402'sinde bir hatayı düzeltti, 16.174'ünde aday zaten doğruydu. Sıfırdan öğrenmeye göre tam aktarım −1.227 doğru (yaklaşık %95 aralık −1.398 ile −1.058), gizli aktarım −13 (−100 ile +74). Sıfırdan öğrenme sabit zayıf sinyal kuralından 892 fazla doğru verdi (+755 ile +1.025). Eşlenmiş 10.000 yeniden örneklemede birim başlangıçtır. Çoklu karşılaştırma düzeltmesi yapılmadı.

**Eski göreve dönüş.** Aynı 512 adımlık besin testinde kaynak riskleri ve 0,75 eşiği sabit. Her ölümden sonra beden yenilendi. Eski çıkışı geri takma kontrolü ilk sonuçlar görüldükten sonra eklendi. Yeniden koşuda ana test ve ilk dört dönüş kolu birebir eşleşti.

| Dönüşte kullanılan ağ | Ölüm | Açlık ölümü | Erken izin |
|---|---:|---:|---:|
| İlk besin ağı | 1.519 | 448 | 2.400 |
| Tam aktarım, yeni çıkış | 1.655 | 576 | 0 |
| Gizli aktarım, yeni çıkış | 1.655 | 576 | 0 |
| Sıfırdan, yeni çıkış | 1.655 | 576 | 0 |
| Tam aktarım, eski çıkış geri takıldı | 1.651 | 575 | 69 |
| Gizli aktarım, eski çıkış geri takıldı | 1.492 | 423 | 3.026 |

Gizli aktarımda eski çıkış geri takıldığında ilk ağa göre fark −27 ölüm (−55 ile +1). İyileşme veya eşdeğerlik kanıtlanmadı. Tam aktarımda aynı müdahaleyle +132 ölüm (+92 ile +171) kaldı. İki görevde çıkışların anlamı farklı. Yeni çıkışla dönüşteki kayıp tek başına gizli belleğin silindiğini göstermez.

**004Y için.** Aynı gizli katmanla iki ayrı görev çıkışını baştan tanımla. Yeni başlangıçlarda besin → doğrulama → besin → doğrulama sırasını sına. Gizli katmanı koruma ve güncelleme seçeneklerini karşılaştır. Deneyci tarafından seçilen çıkış ile kendiliğinden görev tanımayı ayrı değerlendir.


### 004Y · İki görev, ayrı çıkışlar ve geri dönüş

[Deney kodu](DIBEKGOZ_004Y.py) · Depo kökünde Python 3.12 ve NumPy ile `python DIBEKGOZ_004Y.py --grup 76 77 78 --kaydet`. NPZ kaydı isteğe bağlı.

**Düzen.** 192 yeni başlangıçta 004X'in normal besin sıklığı, orta riski ve aynı tehlike arka planı kullanıldı. A besin, B doğrulama görevi. Önce A'da 512 adım deneyimle eğitim yapıldı. B'de 32 tur öğrenildi, 32 ayrı turda ölçüm yapıldı. Tur başına 16 adayın dördü doğrulandı. A'ya dönüşte 512 adımlık test akışında önce doğrudan ölçüm alındı. Ardından yalnız ilk A eğitim deneyiminin dört adımlık hedefi tamamlanmış 508 örneği yeniden üretildi ve sekiz tam veri güncellemesi yapıldı. Aynı A testi yeniden çalıştırıldı. Son olarak B test soruları yeniden puanlandı. Test sonuçları eğitime verilmedi. Çıkışı deneyci seçti.

Tek çıkışlı ağda 66, ayrı çıkışlı ağda 48 ortak ve görev başına 18 olmak üzere 84, iki bağımsız ağda 132 ağırlık ve yanlılık parametresi var. Bunlar kalıcı model boyutlarıdır. Geçici kopyalar ve optimizasyon durumu dahil değildir. Tek çıkış önceki A çıkışıyla B'ye başlar. Ayrı B çıkışları ve bağımsız B ağı aynı ilk çıkış değerleriyle başlar. Tek çıkış ile ayrı çıkış farkında bu başlangıç farkının da payı olabilir.

| Yöntem | A dönüşü ölüm | A tekrar sonrası ölüm | B ilk doğru | B son doğru | B son doğruluk |
|---|---:|---:|---:|---:|---:|
| Tek çıkış | 1.713 | 1.713 | 85.773 | 84.283 | %85,74 |
| Ayrı, ortak katman ilk A eğitiminden sonra sabit | 1.591 | 1.594 | 86.190 | 86.190 | %87,68 |
| Ayrı, ortak katman iki görevde de güncel | 1.549 | 1.599 | 87.209 | 87.048 | %88,55 |
| Ayrı, ortak katman B'de güncel, A tekrarında sabit | 1.549 | 1.592 | 87.209 | 87.209 | %88,71 |
| İki bağımsız ağ | 1.591 | 1.605 | 87.264 | 87.264 | %88,77 |

**Yorum.** B öğreniminden etkilenmeyen ilk A ağı 1.591 ölüm verdi. Dönüşte ortak katmanı sabitleyen kolda A tekrarı öncesinde 42 daha az ölüm görüldü (yaklaşık %95 aralık −75 ile −9). Tekrar sonrasında fark +1 oldu (−25 ile +26). A tekrarı bu kolda ölüm sayısını 43 artırdı. B'de iki bağımsız ağa göre 98.304 yanıtta 55 daha az doğru çıktı (−146 ile +33). Bu sonuç eşdeğerlik kanıtı değildir. B'nin bütün etkin parametreleri A tekrarında sabit olduğu için B'nin değişmemesi tasarım gereğidir. Aynı başlangıçtan ortak katmanı da güncellemek B'de 161 doğru kaybettirdi (−237 ile −87).

**Denetim.** İlk sonuçlardan sonra aynı 192 başlangıçta farklı rastgele akıştan 98.304 yeni soru eklendi. Tek çıkış 1.303, iki görevde de güncellenen ortak katman 123 doğru kaybetti. Diğer üç kol değişmedi. Bu ek soru testi yeni bireylerden oluşmaz. İlk ölçümler yeniden çalıştırıldığında birebir eşleşti. 73. grupta 004X'in karşılık gelen ilk doğrulama sayıları ve besine dönüş sayaçları doğrulandı. Bu grup ana sonuçlara katılmadı. Aralıklar başlangıç bazında 10.000 eşlenmiş yeniden örneklemeden gelir. Çoklu karşılaştırma düzeltmesi yapılmadı. Drive kullanılmadı.

**004Z için.** Görev adı verilmeden iki çıkış arasında seçim yapmayı sına. Deneycinin doğru çıkışı seçtiği koşulu, rastgele ve daima aynı çıkışı seçen kontrolleri koru. Görev değişimini ele veren sabit sıra ve veri biçimi ipuçlarını denetle. İki görevin başarısını ve geçişten sonraki hata sayısını ayrı raporla.


### 004Z · Görev adı verilmeden çıkış seçimi

[Deney kodu](DIBEKGOZ_004Z.py) · Depo kökünde Python 3.12 ve NumPy ile `python DIBEKGOZ_004Z.py --grup 79 80 81 --kaydet`. NPZ kaydı isteğe bağlı.

**Düzen.** 192 yeni başlangıçta 004Y'nin dönüşte ortak katmanı sabit tutulan ağını yeniden eğittik. A besin, B doğrulama görevi. Test boyunca 84 ağ parametresi sabit. Her başlangıç için 512 A ve 512 B girdisi rastgele karıştırıldı. Her görevin kendi iç sırası korundu. B'de 16 adayın dördü doğrulandı. Seçiciye yalnız tek gözlem verildi. Blok boyutu, zaman, önceki seçim ve görev adı verilmedi. İki görevin eylem kurallarını, bedenini ve bütçesini simülatör yönetiyor. Seçici yalnız hangi çıkış puanının kullanılacağını belirliyor.

**Seçici.** Her birey için eşit öncüllü Gauss saf Bayes sınıflandırıcısı kullanıldı. Görev başına 508 etiketli eğitim gözlemiyle her girdinin ortalama ve varyansı hesaplandı. Varyans alt sınırı 0,01. Bu 20 ek sayı ağın dışında saklanır. A girdileri eğitim geçmişinden, B girdileri aynı dağılımdan ayrı bir eğitim çekilişinden gelir. Görev ayrımı gözetimli öğrenildi.

| Yöntem | Doğru çıkış | Geçişte doğru çıkış | A ölüm | B doğru / 98.304 |
|---|---:|---:|---:|---:|
| Görev adı verilen kontrol | %100 | %100 | 1.588 | 87.300 |
| Hep A | %50 | %50,00 | 1.588 | 81.449 |
| Hep B | %50 | %50,00 | 1.698 | 87.300 |
| Rastgele | %50,05 | %50,19 | 1.636 | 82.239 |
| Öğrenen, ham | %91,58 | %91,61 | 1.591 | 86.058 |
| Öğrenen, yuvarlanmış | %90,87 | %90,93 | 1.592 | 85.876 |
| İlk sayının 1/12 katı olması, ham | %100 | %100 | 1.588 | 87.300 |
| Aynı kontrol, yuvarlanmış | %50 | %50,00 | 1.588 | 81.449 |
| Öğrenen, yuvarlanmış, ilk sayı yok | %90,87 | %90,89 | 1.591 | 86.006 |

**Biçim kontrolü.** Stok 1/12 aralıklarla kodlandığı için ilk girdinin 12 katının tam sayıya uzaklığı ham görevleri ayırmaya yetti. Ana yorum için yalnız seçicinin eğitim ve test girdileri en yakın 0,25'e yuvarlandı. Asıl çıkışlar her kolda ham girdileri aldı. İlk girdiyi seçiciden çıkarma kontrolü sonuçlar görüldükten sonra eklendi. Diğer girdilerin dağılımları hâlâ farklıdır. Bu sonuç görevin amacını kavradığını veya başka ortamlara genelleyeceğini kanıtlamaz.

**Hata maliyeti.** Yuvarlanmış seçici 98.085 görev değişiminin ilk gözleminde 8.893 hata yaptı. Tüm adımlarda A'da 9.314, B'de 8.628 yanlış çıkış seçti. Rastgele seçime göre 44 daha az ölüm (yaklaşık %95 fark aralığı −75 ile −13) ve 3.637 daha fazla doğru yanıt (+3.459 ile +3.814) elde edildi. Görev adı verilen kontrole göre 4 fazla ölüm (−2 ile +10) ve 1.424 daha az doğru yanıt (−1.535 ile −1.316) görüldü. 10.000 eşlenmiş yeniden örneklemede birim başlangıçtır. Çoklu karşılaştırma düzeltmesi yok.

**Denetim.** 76. grupta görev adı verilen kolun besin sayaçları ve doğrulama sonuçları 004Y ile birebir eşleşti. Bu grup ana sonuçlara dahil edilmedi. İlk sayıyı çıkarma kontrolü eklenince önceki sekiz kolun kayıtları değişmedi. Drive kullanılmadı.

**005A için öneri.** İki görevin gözlem dağılımlarını birbirine yaklaştır. Görevlerin birkaç adım sürdüğü ve beklenmedik anlarda değiştiği bir ortamda tek gözlem ile geçmiş sonuçları kullanan seçiciyi karşılaştır. Geçişten sonraki toparlanmayı ve iki görevdeki kaybı ayrı ölç.


### 005A · Benzer gözlemler ve kısa süreli bellek

[Deney kodu](DIBEKGOZ_005A.py) · Depo kökünde Python 3.12 ve NumPy ile `python DIBEKGOZ_005A.py --grup 82 83 84 --kaydet`. NPZ kaydı isteğe bağlı.

**Düzen.** 192 yeni başlangıçta 004Z'nin iki çıkışlı ağı ve eğitimde görev adı gören seçicisi kullanıldı. Her birey için 512 besin adımı (A) ve 512 doğrulama adımı (B) var. Sadece seçicinin beş girdisine standart sapması 0,8 olan bağımsız Gauss gürültüsü eklendi. Seçici eğitim varyansına bu bilinen gürültünün varyansını ekledi. Çıkışlar temiz girdileri aldı. Testte ağırlıklar sabit kaldı. Bu, gözlemleri ayırt etmeyi zorlaştırır. Görevlerin dağılımları tamamen eşitlenmedi.

Her tur 16 adım. Uzun düzende her görev rastgele uzunluklu 10 parçaya bölündü ve parçalar sırayla değişti. Birey başına 19 geçiş var. Karışık düzende 64 tur rastgele sıralandı. Aynı başlangıçlar ve görev içi akışlar iki panelde de kullanıldı. B'de her tur dört doğrulama hakkı var.

**Mekanizma.** Anlık kanıt B ile A arasındaki log olabilirlik oranıdır ve ±3 ile sınırlıdır. Gözlem belleği her adım sonunda eski iz ile yeni kanıt toplamının %80'ini saklar. Sonuç belleği önceki turun olumsuz olay sayısını kullanır. A'da ölüm, B'de yanlış nihai yanıt sayılır. Seçiciye yalnız sayı gider. Araştırmacının seçtiği %2 ve %12 olay olasılıklarıyla hesaplanan log olabilirlik oranı ±2 ile sınırlanır, sonraki turda her adım %20 zayıflar. Bu sinyal görevle ilişkili bir ipucudur. Öğrenilmiş bir değer işlevi değildir. Ters kontrol bu sinyalin işaretini çevirir.

| Uzun düzen | Çıkış seçimi | Geçişte ilk adım | 16. adım | A ölüm | B doğru / 98.304 |
|---|---:|---:|---:|---:|---:|
| Görev adı verilen kontrol | %100 | %100 | %100 | 1.533 | 87.267 |
| Rastgele | %50,05 | %50,69 | %48,74 | 1.581 | 82.300 |
| Anlık | %72,09 | %72,67 | %72,12 | 1.543 | 82.903 |
| Anlık ve geçmiş gözlemler | %88,35 | %17,82 | %93,89 | 1.534 | 86.019 |
| Anlık ve önceki tur sonucu | %73,75 | %33,36 | %71,03 | 1.548 | 83.426 |
| Her iki bellek | %87,91 | %10,03 | %93,50 | 1.536 | 85.946 |
| Gözlem ve ters sonuç | %87,89 | %36,35 | %94,02 | 1.537 | 86.013 |

3.648 geçişte ilk tur içinde art arda üç doğru seçimi anlık kol 3.513 kez (başaranlarda medyan 4. adım), gözlem belleği 3.564 kez (6. adım), iki bellek birlikte 3.536 kez (7. adım) tamamladı. Bu ölçü kalıcı uyum kanıtı değildir. Gözlem belleği 4. adımda %63,10, 8. adımda %85,50 doğruluk verdi.

Anlık kola göre gözlem belleği 31.973 ek doğru çıkış ve 3.116 ek doğru B yanıtı verdi (B için yaklaşık %95 aralık +2.972 ile +3.260). A ölüm farkı −9 (−27 ile +9). Sonuç bilgisini gözlem belleğine eklemek B'de 73 doğru kaybettirdi (−131 ile −16). Aralıklar 10.000 başlangıç düzeyinde eşlenmiş yeniden örneklemeye dayanır. Çoklu karşılaştırma düzeltmesi yok.

**Sıra kontrolü.** Karışık tur panelinde 6.098 geçiş görüldü. Anlık seçim %72,09, gözlem belleği %84,78, iki bellek %83,03 ve ters kontrol %85,93 verdi. Bu düzende bile görev en az 16 adım sürer. Sonradan eklenen kontrolde anlık kolun kanıt ve görev çiftleri tek tek karıştırıldı. Bedenler yeniden yürütülmeden gözlem belleği uygulandığında seçim uzun panel kayıtlarında %62,50, karışık panel kayıtlarında %62,32 oldu. Anlık seçim değişmedi.

**Denetim ve karar.** 79. grubun doğru kontrolü 004Z ile besin sayaçları ve doğrulama sayılarında birebir eşleşti. Bu grup ana panele dahil edilmedi. Sıra kontrolünün eklenmesi ana sonuçları değiştirmedi. Drive kullanılmadı. Kısa gözlem izi görev devamlılığında yararlı, geçişte eski görevi sürdürmek maliyetli. Ayrı bir hipokampüs gereksinimi gösterilmedi.

**005B için.** Yeni gözlem birikmiş kanıta ters düştüğünde geçmiş ağırlığını azaltmayı sına. Görev geçiş işaretini verme. Sabit %80, daha kısa sabit iz ve belleksiz kontrollerle ilk dört adım, genel doğruluk ve iki görevdeki maliyeti karşılaştır.


### 005B · Çelişen gözlemde geçmişin etkisini azaltma

[Deney kodu](DIBEKGOZ_005B.py) · Depo kökünde Python 3.12 ve NumPy ile `python DIBEKGOZ_005B.py --grup 85 86 87 --kaydet`. NPZ kaydı isteğe bağlı.

**Düzen.** 005A'nın gürültülü seçici girdileri ve iki zaman düzeni korundu. 192 yeni başlangıçta her panel için 196.608 seçim, 98.304 besin adımı ve 98.304 doğrulama yanıtı var. Aynı başlangıçlarda uzun düzende 3.648, karışık tur düzeninde 6.102 geçiş ölçüldü. Geçiş bilgisi yalnız puanlama ve doğru çıkış kontrolü için kullanıldı. Testte ağ ağırlıkları sabit.

**Kurallar.** Anlık kanıt ile geçmişin işareti zıtsa çelişki var. Tek çelişki kolu o kararda eski izin dörtte birini kullanır. Çift çelişki kolunda önceki adımda da o anki izle çelişki olması gerekir. Her iki kolda yeni puanın %80'i sonraki adıma taşınır. Sabit kontroller puanın %80'ini veya %50'sini taşır. Sınırlı kol %80'i taşıdıktan sonra izi −2 ile +2 arasına sıkıştırır. Bunlar araştırmacının seçtiği kurallardır.

| Uzun düzen | İlk dört adım | Genel seçim | Üç doğru için medyan adım | Besin ölümü | Doğrulamada doğru |
|---|---:|---:|---:|---:|---:|
| Anlık | %72,46 | %72,14 | 4 | 1.593 | 82.914 |
| Sabit %80 | %41,85 | %88,36 | 6 | 1.589 | 86.115 |
| Sabit %50 | %69,72 | %82,23 | 4 | 1.589 | 84.739 |
| Tek çelişki | %70,95 | %79,10 | 4 | 1.585 | 84.026 |
| Çift çelişki | %56,46 | %85,85 | 5 | 1.584 | 85.391 |
| Sınırlı %80 | %59,67 | %86,74 | 4 | 1.585 | 85.580 |

İlk dört adım yüzdesi geçişleri izleyen dört seçimin ortalamasıdır. İlk 16 adımda art arda üç doğru seçimi sabit %80 kolu 3.566, tek çelişki 3.588, çift çelişki 3.593 ve sınırlı kol 3.602 geçişte tamamladı. Medyan yalnız tamamlayanlar içindir. Tek çelişki kolunda 69.860 zayıflatmanın 46.936'sı önceki turla aynı görevin sürdüğü turlarda gerçekleşti. Bu sayı tek başına her zayıflatmanın zararlı olduğunu göstermez.

**Karışık turlar.** Sabit %80 ile sınırlı %80 karşılaştırıldığında ilk dört adımda doğruluk %40,82'den %59,15'e, genel seçim %84,64'ten %84,95'e çıktı. Buna rağmen doğrulamada doğru yanıt sayısı 85.703'ten 85.358'e indi. Sınırlı kolda besin çıkışı seçim hatası 1.828 azaldı, doğrulama çıkışı seçim hatası 1.224 arttı. Besin ölümü farkı +1 (yaklaşık %95 aralık −9 ile +11).

**Karar.** Sabit %80'e göre tek çelişki uzun düzende ilk dört adımda 4.246 ek doğru seçim sağladı, tüm akışta 18.196 doğru seçim ve doğrulamada 2.089 doğru yanıt kaybetti. Sınırlı kolda doğrulama kaybı uzun düzende 535 (fark aralığı −614 ile −453), karışıkta 345 (−423 ile −264). 10.000 eşlenmiş yeniden örneklemede birim başlangıçtır. Çoklu karşılaştırma düzeltmesi yapılmadı. 82. grupta 005A'nın ilk dört kontrolünün sayaçları ve geçiş ölçümleri eşleşti. Bu grup yeni panele dahil edilmedi. Sonradan eklenen görev ayrımı ve zayıflatma sayaçları önceki sonuçları değiştirmedi. Drive kullanılmadı.

**005C için.** Uzun izi silmeden hızlı bir ikinci iz tut. İki iz ayrıştığında son gözlemlerin gücüne göre hangisini kullanacağını sına. İlk dört adım, genel seçim, besin ölümü ve doğrulama doğruluğunu ayrı değerlendir. Sabit %80 karşılaştırma için korunsun.


### 005C · Hızlı ve yavaş gözlem belleğini birlikte kullanma

[Deney kodu](DIBEKGOZ_005C.py) · Depo kökünde Python 3.12 ve NumPy ile `python DIBEKGOZ_005C.py --grup 88 89 90 --kaydet`. NPZ kaydı isteğe bağlı.

**Düzen.** 005B'nin sekiz kontrolü 192 yeni başlangıçta tekrarlandı. Aynı bireylerin her biri iki zaman düzeninde 512 besin ve 512 doğrulama adımı gördü. Panel başına 196.608 seçim var. Uzun düzende 3.648, karışık düzende 6.012 geçiş ölçüldü. Geçiş işareti seçiciye verilmedi. İlk dört adım yüzdesi her geçişten sonraki ilk dört seçimin ortalamasıdır.

**Mekanizma.** Anlık kanıt her iki ize eklenir. Hızlı iz puanın %50'sini, yavaş iz %80'ini sonraki adıma taşır. Seçim iki izi de silmez. Eşit karışımda sabit kanıt altındaki ölçekler eşitlenir. Karar hızlı puanın 0,5 katıyla yavaş puanın 0,2 katı toplamının işaretidir. Diğer iki kolda izler uyuşmadığında hızlı puanın mutlak değeri 1 veya 2 eşiğine ulaşırsa hızlı karar kullanılır. Eşikleri araştırmacı belirledi. Sabit %70 ara hız kontrolüdür. Ağ ağırlıkları testte sabit kaldı.

| Yöntem | Uzun ilk dört | Uzun genel | Karışık ilk dört | Karışık genel |
|---|---:|---:|---:|---:|
| Belleksiz | %72,20 | %72,09 | %72,82 | %72,09 |
| Sabit %80 | %40,80 | %88,30 | %41,23 | %84,90 |
| Sabit %50 | %69,17 | %82,19 | %69,72 | %81,48 |
| Sabit %70 | %56,37 | %86,84 | %56,58 | %84,94 |
| Eşit karışım | %59,18 | %86,08 | %59,65 | %84,20 |
| Hızlı eşik 1 | %50,73 | %87,87 | %50,95 | %85,20 |
| Hızlı eşik 2 | %41,91 | %88,34 | %42,17 | %84,98 |

| Son gözlem eşik 2 | %44,07 | %88,15 | %44,48 | %84,97 |

**Görev maliyeti.** Sabit %80 ile hızlı eşik 2 karşılaştırıldığında uzun düzende ilk dört adımda 163 ek doğru seçim, toplamda 66 ek doğru seçim (yaklaşık %95 aralık +31 ile +101) görüldü. Besin ölümü 1.565'ten 1.563'e, doğrulamada doğru sayısı 85.898'den 85.908'e gitti (doğru farkı −2 ile +22). Karışık düzende ilk dört adımda 226, toplamda 154 ek doğru seçim (+118 ile +192) görüldü. Ölümler 1.561'de kaldı. Doğrulamada doğru sayısı 85.392'den 85.399'a gitti (fark −5 ile +19). Üç ardışık doğru seçime ulaşanlarda medyan her iki yöntem ve düzende 6. adımdı. Eşik 1 ile bu süre 5. adıma indi, doğrulama sonuçları ise sırasıyla 222 ve 97 doğru azaldı.

**Tanı.** Hızlı eşik 2, uzun düzende yavaş kararın 278'ini değiştirdi. Aynı andaki gözlemde 177 değişiklik doğru, 101 yanlış yöndeydi. Karışıkta 318 değişikliğin 236'sı doğruydu. Bu yerel sayılar, değişen eylemlerin sonraki beden durumuna etkisi nedeniyle ayrı koşuların toplam farkına eşit olmak zorunda değildir.

Sonradan eklenen kontrol aynı eşiği hızlı iz yerine son gözlemin mutlak kanıtına uyguladı. Hızlı eşik 2 bu kontrole göre ilk dört adımda sırasıyla 315 ve 557 daha az doğru seçim yaptı. Tüm akışta uzun düzende 371, karışıkta 21 daha fazla doğru seçim yaptı. Karışık düzende farkın aralığı −56 ile +98. Dolayısıyla hızlı iz geçişte en iyi yöntem değil.

**Denetim.** Başlangıç düzeyinde 10.000 eşlenmiş yeniden örnekleme yapıldı. Çoklu karşılaştırma düzeltmesi yok. 85. grupta 005B'nin sekiz kolu tüm kayıtlarıyla eşleşti. Bu grup yeni sonuçlara dahil edilmedi. Ek kontrol ilk 12 kolun verilerini değiştirmedi. Drive kullanılmadı.

**005D için.** Hızlı ve yavaş iz ayrıştığında seçim kuralını deneyimden öğrenmeyi sına. Eğitim ve test başlangıçlarını ayır. Yalnız eğitimde doğru görev etiketini kullanan seçiciyi sabit %80, hızlı eşik 2 ve son gözlem kontrolüyle karşılaştır. Görev başarısı ile çıkış seçimini ayrı raporla.


### 005D · İki bellek arasında seçim yapmayı öğrenme

[Deney kodu](DIBEKGOZ_005D.py) · Depo kökünde Python 3.12 ve NumPy ile `python DIBEKGOZ_005D.py --kaydet`. NPZ kaydı isteğe bağlı.

**Eğitim.** 88–90 gruplarından 192 başlangıcın iki zaman düzeninde, yavaş belleği izleyen bedenlerden 52.005 uyuşmazlık örneği toplandı. Bunların %32,03'ünde hızlı belleğin seçimi doğruydu. Hızlı ve yavaş puanlar, güncel ve önceki gözlemin kanıtı 4–8–1 yapısındaki 49 parametreli ortak seçiciye verildi. Hedef, hızlı seçimin gerçek görevle eşleşmesiydi. İkinci ağ aynı ilk ağırlıklar ve karıştırılmış hedeflerle eğitildi. Her ikisi de 16 tur eğitimden sonra sabitlendi.

**Test.** 91–93 gruplarında 192 başka başlangıç kullanıldı. Her bireyin temel görev ağları 004Z düzeninde kendi geçmişinden hazırlandı. Yeni seçicinin eğitimi test bireylerini içermedi. Görev adı ve değişim anı testte öğrenen seçiciye verilmedi. İki iz uyuştuğunda ortak karar, ayrıştığında seçici çıktısı 0,5'i aşarsa hızlı karar kullanıldı. 005C'nin 13 kontrolü ve iki yeni ağ aynı akışlarda karşılaştırıldı. Her panelde 196.608 seçim var. Paneller aynı başlangıçları kullanıyor.

| Düzen ve yöntem | Geçişten sonraki ilk dört | Genel seçim | Besin ölümü | Doğrulamada doğru / 98.304 |
|---|---:|---:|---:|---:|
| Uzun · Sabit %80 | %41,70 | %88,49 | 1.640 | 85.755 |
| Uzun · Hızlı eşik 2 | %42,80 | %88,54 | 1.639 | 85.757 |
| Uzun · Son gözlem eşik 2 | %45,13 | %88,37 | 1.641 | 85.712 |
| Uzun · Öğrenen | %47,80 | %88,52 | 1.643 | 85.748 |
| Karışık · Sabit %80 | %41,63 | %84,94 | 1.650 | 85.400 |
| Karışık · Hızlı eşik 2 | %42,64 | %85,04 | 1.650 | 85.406 |
| Karışık · Son gözlem eşik 2 | %44,96 | %85,03 | 1.651 | 85.390 |
| Karışık · Öğrenen | %47,15 | %85,34 | 1.652 | 85.403 |

**Bellek kullanımı.** Uzun düzende 25.452 uyuşmazlıkta hızlı iz 2.170 kez seçildi, 1.113'ü doğruydu. Karışıkta 26.737 uyuşmazlıkta 2.530 hızlı seçimden 1.652'si doğruydu. Karışık etiket kontrolü hiçbir uyuşmazlıkta hızlı izi seçmedi. Bunlar aynı andaki seçim sayılarıdır. Eyleme göre sonraki beden durumu değişebilir.

**Uyum ve maliyet.** Sabit %80'e göre ilk dört adımda uzun düzende 890, karışıkta 1.344 ek doğru seçim elde edildi. Diğer adımlarda doğruluk sırasıyla %92,24'ten %91,78'e ve %91,06'dan %90,74'e indi. Genel doğru seçim farkı uzun düzende +49 (yaklaşık %95 aralık −57 ile +152), karışıkta +787 (+676 ile +895). İlk 16 adımda art arda üç doğru seçimi uzun düzende 3.583/3.648, karışıkta 5.970/6.089 geçişte tamamladı. Tamamlayanlarda medyan her iki düzende de 6'dan 5. adıma indi. Doğrulamada doğru yanıt farkları −7 (−41 ile +27) ve +3 (−36 ile +43). Ölüm farkları +3 (−2 ile +9) ve +2 (0 ile +5). Aralıklar başlangıç düzeyinde 10.000 eşlenmiş yeniden örneklemeden gelir. Çoklu karşılaştırma düzeltmesi yok.

**Denetim ve karar.** 91. grupta 005C koduyla yeniden üretilen 13 kontrolün tüm kayıtları eşleşti. Öğrenen seçici geçişi hızlandırdı. Görev başarısında belirgin kazanç görülmedi. Bu deney gözetimli ve bireyler arası ortak eğitim kullandı. Asıl bireyin kendi belleğini yönettiği sonucuna varılamaz. Drive kullanılmadı.

**005E için.** Uyuşmazlıkların kaçında seçilen çıkışın gerçekten besine yaklaşmayı veya doğrulanacak dört adayı değiştirdiğini ölç. Çıkış seçimiyle eylem farkını ayır. Görev başarısındaki sınırlı değişimin kaynağını yeni parametre eklemeden incele.


### 005E · Bellek seçimi hangi eylemleri değiştiriyor?

[Deney kodu](DIBEKGOZ_005E.py) · Depo kökünde Python 3.12 ve NumPy ile `python DIBEKGOZ_005E.py --kaydet`. NPZ kaydı isteğe bağlı. 005D'nin 88–90 eğitim grupları ve 49 parametreli seçicisi korundu. Yeni test grupları 94–96. Aynı 192 başlangıç iki zaman düzeninde kullanıldı. Panel başına 98.304 besin adımı ve 6.144 turda 98.304 doğrulama adayı var.

**Ölçüm.** Hızlı ve yavaş iz anlaşmazlığında seçici hızlı izi kullandıysa aynı girdide diğer görev çıkışı hesaplandı. Bu alternatif eylem gerçek simülasyona geri verilmedi. Yerel farklar tüm akışı yavaş izle yürüten ayrı kontrolle birlikte raporlandı. Görev adı, doğru yanıtlar ve alternatif sonuçlar test seçicisine verilmedi.

| Besin | Uzun | Karışık |
|---|---:|---:|
| İki iz farklı çıkış önerdi | 12.019 | 13.092 |
| Seçici hızlı izi kullandı | 1.089 | 1.321 |
| Hızlı seçimin 0,75 eşiği kararını değiştirdiği an | 518 | 638 |
| Hızlı seçimde erken yaklaşmaya uygun an | 37 | 58 |
| Hem uygun hem eşik kararı farklı, eylem değişti | 17 | 35 |
| Aynı adımda net yemek farkı | −2 | +15 |
| Aynı adımda net darbe farkı | +1 | +4 |
| Bağımsız yavaş kontrolün toplam ölümü | 1.582 | 1.592 |
| Öğrenen seçicinin toplam ölümü | 1.582 | 1.589 |

Uygunluk fırsat, stok, enerji, kaynak riski ve zorunlu keşfe bağlıdır. Hızlı seçimin doğrudan değiştirdiği adımlarda anlık ölüm farkı sıfırdı. Önceki adımların etkilerini içeren toplam ölüm farkı uzun düzende 0 (yaklaşık %95 aralık −3 ile +3), karışıkta −3 (−9 ile +2).

| Doğrulama | Uzun | Karışık |
|---|---:|---:|
| Hızlı seçim yapılan aday | 1.088 | 1.320 |
| Tek adayı geri alınca doğrulanacak dörtlü değişti | 857 | 993 |
| Dörtlü değişti, doğru sayısı aynı | 550 | 612 |
| Hızlı seçim bir doğru kazandırdı | 127 | 183 |
| Hızlı seçim bir doğru kaybettirdi | 180 | 198 |
| Tüm hızlı seçimler birlikte geri alındığında farklı dörtlü çıkan tur | 766 | 869 |
| Hızlı seçimlerle iyileşen / kötüleşen tur | 117 / 170 | 172 / 182 |
| Aynı geçmişte hızlı seçimlerin net doğru farkı | −56 | −11 |
| Bağımsız yavaş kontrol doğru sayısı | 85.786 | 85.345 |
| Öğrenen seçici doğru sayısı | 85.730 | 85.335 |

Her tur 16 aday için dört doğrulama hakkı kullanılır. Adaylar birbirinin sırasını değiştirebilir. Bu yüzden tek tek değişimlerin toplamı tur sonucuna eşit olmak zorunda değildir. Önceki besin eylemleri sonraki doğrulama turuna taşınan bellek izini de değiştirebilir. Aynı geçmişteki yavaş sıralama ile bağımsız yavaş kontrol 5 ve 16 turda farklı kümeler üretti. Bunun net etkisi sırasıyla 0 ve +1 doğru oldu.

**Sonuç.** Karışık düzende çıkış seçimi hatası 30.257'den 29.477'ye indi. Buna rağmen doğrulamada net fark −10 (−46 ile +25). Uzun düzende seçim hatası 23.009'dan 23.093'e çıktı, doğrulama farkı −56 (−94 ile −20). Aralıklar başlangıç düzeyinde 10.000 eşlenmiş yeniden örneklemeden gelir. İki görevde de doğru çıkışın seçilmesi tek başına daha iyi sonuç garantisi vermiyor.

**Denetim.** Eğitim ağırlıkları yeniden üretildi ve 005D ile birebir eşleşti. Ölçümsüz 005D aynı yeni gruplarda tekrar çalıştırıldı. Her iki panelde 15 kolun beden sayaçları, seçim hataları ve doğrulama sayıları eşleşti. Yeni parametre eklenmedi. Drive kullanılmadı.

**005F için.** Doğrulamada görev etiketine göre eğitilen seçiciyle, yalnız eğitim turlarındaki dört adayın sıralamasına ve doğru sayısına göre eğitilen seçiciyi karşılaştır. Testte cevapları karar öncesinde verme. Besin görevini koruma kontrolü olarak tut. Eylem değişmeyen örneklerle sonuç değişmeyen örnekleri ayrı say.


### 005F · Görev etiketi ve eylem sonucu ile eğitim

[Deney kodu](DIBEKGOZ_005F.py) · Depo kökünde Python 3.12 ve NumPy ile `python DIBEKGOZ_005F.py --kaydet`. NPZ kaydı isteğe bağlı. 88–90 gruplarında 192 eğitim, 97–99 gruplarında 192 farklı test başlangıcı. İki zaman düzeninde aynı başlangıçlar kullanıldı. Her panelde 98.304 besin adımı ve 98.304 doğrulama adayı var.

**Eğitim.** Yavaş belleğin izlediği akışta 52.005 ayrışmanın 27.391'i doğrulama görevindeydi. Bu görevde eğitim turu bittikten sonra tek bir adayın çıkışını değiştirip 16 aday içinden dört doğrulama hakkını yeniden dağıttık. 21.983 örnekte doğrulanacak küme, 7.957 örnekte doğru sayısı değişti. Son grupta 2.666 kez hızlı, 5.291 kez yavaş bellek daha iyi sonuç verdi. Bu hesap eğitimde tüm doğru yanıtları kullanır. Seçilmeyen eylemin sonucu da simülatörde hesaplanır. Testte yanıtlar seçimden önce ağa verilmez.

**Kontroller.** Bütün öğrenen seçiciler aynı dört girdi, sekiz gizli birim ve bir çıkışla 49 parametre kullanır. 005D tüm ayrışmalarda doğru görevi öğrenir. Sonuç kolu yalnız doğrulamada puanı değiştiren 7.957 örnekten öğrenir. Eş örnek kolu aynı örneklerde doğru görev etiketine göre eğitilir. Diğer kontroller karıştırılmış sonuçlar, tek başına yavaş iz, ayrışmada daima doğrulama çıkışı ve görev adını bilen seçimdir. Her kolda iki görevin kendi eylem kuralları korunur.

| Yöntem | Uzun doğru | Karışık doğru | Uzun besin ölümü | Karışık besin ölümü |
|---|---:|---:|---:|---:|
| Görev adı verilen | 87.051 | 87.051 | 1.610 | 1.610 |
| Yavaş bellek | 85.890 | 85.317 | 1.612 | 1.626 |
| 005D görev etiketi | 85.841 | 85.302 | 1.614 | 1.625 |
| Sonuç | 86.129 | 85.760 | 1.618 | 1.625 |
| Karıştırılmış sonuç | 85.890 | 85.317 | 1.612 | 1.626 |
| Eş örnek görev etiketi | 86.131 | 85.759 | 1.618 | 1.625 |
| Ayrışmada daima doğrulama | 86.130 | 85.765 | 1.618 | 1.625 |

**Yorum.** 005D'ye göre sonuç kolu uzun düzende 288 (yaklaşık %95 aralık +238 ile +339), karışık düzende 458 (+394 ile +523) ek doğru yanıt verdi. Besin ölümü farkları +4 (−6 ile +15) ve 0 (−11 ile +13). Eş örnek görev eğitimine göre doğru yanıt farkları −2 (−8 ile +3) ve +1 (−6 ile +8). Ayrışmada daima doğrulamaya göre −1 (−8 ile +6) ve −5 (−13 ile +3). Aralıklar başlangıç düzeyinde 10.000 eşlenmiş yeniden örneklemeden gelir. Çoklu karşılaştırma düzeltmesi yok.

Sonuç seçicisi ayrışmalarda uzun düzende 25.415/25.538, karışıkta 26.886/27.039 kez doğrulama çıkışını seçti. Genel görev seçimi 005D'ye göre %88,35'ten %85,75'e ve %84,96'dan %83,25'e düştü. Yalnız doğrulama örnekleriyle eğitim, doğrulama çıkışına güçlü bir eğilim doğurdu. Bu deney sonuç etiketinin kendine özgü üstünlüğünü göstermedi. Besin ölümü farkının belirsiz olması da koruma garantisi vermez.

**Denetim.** 005D'nin eğitim girdileri, etiketleri ve ana seçici ağırlıkları yeniden doğrulandı. 94. grupta 005E'nin doğru kontrolü, yavaş iz ve görev seçicisi iki paneldeki beden sayaçları, doğrulama puanı ve görev hatalarıyla eşleşti. Bu grup ana teste katılmadı. Sonradan eklenen tercih sayaçları önceki sonuçları değiştirmedi. Drive kullanılmadı.

**005G için.** Planlanan MLP ve GRU karşılaştırmasında iki görevi de içeren ortak eğitim örnekleri, benzer parametre sayısı ve eşit test akışları kullan. Sabit çıkış tercihini kontrol et. Geçişten sonraki ilk dört adımı, doğrulama başarısını ve besin ölümlerini ayrı değerlendir. Mimari ile öğrenme hedefini aynı anda değiştirme.

## Hesaplama donanımdan nasıl ayrılacak?

İlk günden itibaren hedef CPU, farklı GPU’lar ve gelecekte geliştirilecek işlemciler için taşınabilir bir işlem tanımıdır. Henüz denenmemiş bir çipte uyumluluk garantisi vermiyoruz.

| Sorumluluk | Kural |
|---|---|
| Dünya | Gözlemi üretir, eylemi uygular, sonucu ve maliyeti döndürür. |
| Birey | Yalnızca izin verilen gözlem, kendi durumu ve deneyim sonucuyla değişir. Kendi ihtiyaçlarına göre gelişebilir. |
| Hesaplama | Gereken işlemin anlamı, girdisi, çıktısı, sayı hassasiyeti ve kabul edilen hata açıkça tanımlanır. |
| Donanım uyarlaması | Önce küçük bir CPU karşılığı kurulur. GPU ve yeni işlemciler aynı işlemi kendi yöntemleriyle gerçekleştirir. Desteklenmeyen işlem açıkça bildirilir. |
| Kalıcı durum | Veriler cihaz adreslerinden, sürücüden ve geçici çalışma belleğinden bağımsız saklanır. |

İlk taşınabilirlik denemesinde küçük bir durumdan aynı gözlem dizisini yürüt. Kararları ve durum değişimini karşılaştır. Sayısal fark için kabul sınırını kullanılan işlem belirlesin. Donanım değiştirmek bireyi baştan eğitmeyi gerektirmemeli.

## Tek birey, tek güncel kayıt

**006B için tam devam kaydı özel Drive alanındaki Dibekgoz/006B/son.npz dosyasıdır.** Önceki kopya ve tamamlanan ders arşivleri korunur. GitHub’daki okul/006B/son.npz model ağırlıklarını, bellekleri ve başlangıç öğrencisini içerir. Optimizasyon durumu, dünya ve rastgelelik akışları özel kayıtta kalır. İki dosyanın adları aynı olsa da kullanım amaçları farklıdır.

- **Açılış.** Kişisel devam kipinde mevcut kaydı bul, bütünlüğünü ve sürüm uyumunu doğrula. Drive kapalıysa, kayıt bozuksa veya beklenen kayıt bulunamazsa dur. Sessizce sıfırdan başlama. İlk doğum açık bir işlemdir.
- **Devam.** Bireyin değişebilen yapısını, öğrenilmiş değerlerini, etkin belleklerini, varsa öğrenme güncellemesinin iç durumunu, oyun durumunu, adım sayısını ve rastgelelik üreteçlerini birlikte geri yükle. Oyunun gizli bilgileri bireyin gözlemine karışmasın.
- **Duraklatma.** Tamamlanan bir adımın sınırında dünyayı ve bireyi birlikte durdur. Kapalıyken zaman, açlık, enerji tüketimi ve öğrenme ilerlemez. Uyku gerekiyorsa bu, çalışan sistemin yaptığı ayrı bir öğrenme etkinliğidir.
- **Yazma.** Tek yazıcı kullan. Yeni durumun güvenli biçimde yazılıp geri okunabildiğini doğrulamadan geçerli kaydı bozma. Geçici alan ihtiyacını önceden ölç. Alan yetmezse yazmayı durdur. Başarılı değişimden sonra geçici kopyayı temizle. Drive’ın sürüm ve çöp kutusu davranışını kota hesabında ayrıca denetle.
- **Kesinti.** Düzenli olarak aynı güncel kaydı yenile. Ani bağlantı veya Colab kesintisinde son doğrulanmış adımdan sonrası kaybolabilir. Kayıt sıklığı ölçülen maliyete göre seçilecek. Güncel kayıt kaybolursa önceki kopyayı ve son ders arşivini doğrula. Kurtarma sırasında hangi noktaya dönüldüğünü bildir.
- **Bağımsız çalıştırma.** GitHub’dan kodu alan biri kendi yerel bireyini sıfırdan başlatabilmeli. Mustafa’nın Drive hesabı, dosyaları veya erişim bilgileri gerekmez. Yerel deneme kişisel devam kaydının üzerine yazamaz. Özel durum, erişim anahtarları ve bağlantı bilgileri depoya girmez.

Her yeni durum biçiminde durdurup açmayı sına. Küçük bir denemeyi kesintisiz yürütüp aynı başlangıçtan bir kez de durdurup yükleyerek yürüt. Sonraki gözlem, eylem ve öğrenme güncellemesi uyuşmalı. Bu karşılaştırma geçici deneme verisiyle yapılır.

## Kaba yön ve devir kuralı

İlk hedef basit bir dünyada deneyimin davranışı değiştirmesi. Ardından kazanımların yeni dünyalara taşınması, sınırlı bellekte seçim, dinlenme sırasında kalıcı öğrenme ve giderek daha bağımsız gelişim araştırılacak. Bunlar araştırma yönleridir. Hangi işlevin ne zaman gerektiğini oyun belirler. Bir sonraki oyun yıllar öncesinden tasarlanmaz.

### İleride sınanabilecek bir fikir · Grup ve ilk işaretler

Mustafa Akbaş’ın önerisiyle, bireysel kararlar yeterince sınandığında aynı altyapıyla çalışan ve ayrı deneyimler biriktiren başka bireylerin bulunduğu bir dünya düşünülebilir. Asıl bireyin sürekliliği korunur. 004T’de başka birey eklenmedi.

İlk sorumuz, sınırlı besin için rekabet eden bireylerin bazı durumlarda tekrar aynı ortakları seçip seçmediği olabilir. Örneğin biri besini, diğeri tehlikeyi görür. Grup üyeliğini önceden belirlemeden, karşılaşma sıklığını hesaba katarak kalıcı ortaklık ve karşılıklı fayda ölçülebilir.

İletişim ihtiyacı doğarsa sessizlik ve birkaç anlamsız işaret denenebilir. İşaretlerin anlamı öğretilmez. Gönderenin gördüğü durum, alıcının seçimi ve ikisinin hayatta kalması birlikte izlenir. İşaretler susturulduğunda veya karıştırıldığında kazanım kayboluyor mu? Yeni durumlarda aynı işaret benzer anlamda kullanılıyor mu? Bu kontroller geçilmeden eşzamanlı davranışa sembolik iletişim denmez.

### Aşama kaydı

| Aşama | Durum | Ne öğrendik veya neye karar verdik? | Sıradaki iş |
|---|---|---|---|
| 000 | Tamamlandı | Proje adı Dibekgoz. Tek birey, ihtiyaçtan doğan yapı, taşınabilir hesaplama ve tek güncel durum ilkeleri benimsendi. | 001 için ilk ihtiyacı ve oyunu seç. |
| 001 | Tamamlandı | Yön ve sonuç iziyle %87,92 su bulma. Bağımsız dünyada %50,06. Durdurma ve devam eşit. | Tek adımlık izin gecikme sınırını incele. |
| 002 | Geçici deney geçti | Boş bekleme iz kaybettirmedi. İki kanalda seçim öğrenildi, %87,02 su bulundu. 001'e dönüş korundu. | Güvenilir kanal değişince uyumu ölç. Canlı biçime henüz geçme. |
| 002B | Geçici deney tamamlandı | Kayıp sayacı değişime uydu. Sabit ortamda daha çok ölüm görüldü. | 002C için güvenli yön değiştirmeyi araştır. |
| 002C | Tamamlandı | Enerji kuralları bütün koşulları geçmedi. 001 iç izi ek deneyde yeterliydi. | 003 için dış bilginin işe yaradığı dünyayı tasarla. |
| 003 | Geçici deney geçti | Zamanında gelen işaret ve geçmiş deneyim birlikte %88 su buldu. | Aynı yaşam içinde işaretin anlamını değiştir. |
| 003B | Kısmi kazanım | Sınırlı kanıt değişime uydu. Sabit dünyada ölüm sınırı aşıldı. | 003C için hatalı yorum ile doğal gürültüyü ayır. |
| 003C | Geçici pilot geçti | Tek kararlık deneme sabit dünyada kaybı azalttı. Gerçek değişimde her zaman üstün değildi. | 003D için değişken gürültü ve deneyimle yöntem seçimi. |
| 003D | Kısmi kazanım | Karma gruplarda en iyi sabit ayar aşıldı. 003C panelinde 17 ölüm sınırı aştı. | Gerçek ve sanal enerji farkını araştır. |
| 003E | Geçici deney tamamlandı | Enerji farkı yaygın. Müdahalenin etkisi dünyaya bağlı. | Değişim ile gürültüyü ayıran davranışları sına. |
| 003F | Kısmi kazanım | Çevre ayrımı tek tabloya göre faydalı, 003D karşısında her grupta üstün değil. | Değişimden sonraki kararları zamanına göre incele. |
| 004 | Geçici deney tamamlandı | Küçük sinir ağı denendi. Tehlikenin geri dönüşünde ilk hasar yüksek. | 004B için ilişki belleği ve güncel korunma ihtiyacını ayır. |
| 004B | Geçici deney tamamlandı | Karmaşık oyunda işaret çiftleri ve hızlı iç durum birlikte en az ölüm verdi. | 004C ile kural değişimini sına. |
| 004C | Geçici deney tamamlandı | İlk hasar eski tehlikelerin çoğunu yeniden etkinleştirdi. | 004D ile seçici etkinleşmeyi dene. |
| 004D | Geçici deney tamamlandı | İlk tepki farklılaştı. Zayıflatmayla birlikte değişen dünyalarda ölüm azaldı. | 004E ile A → B → A dönüşünü ölç. |
| 004E | Geçici deney tamamlandı | A ayrımı zayıfladı. Geri yükleme yalnız değişen dünyalarda yarar sağladı. | 004F ile seçici saklama ve geri çağırmayı sına. |
| 004F | Geçici deney tamamlandı | Tek kaydın seçici kullanımı iki dönüşte de ölüm sayısını düşürdü. | 004G ile güvenli ara bağımlılığını ölç. |
| 004G | Geçici deney tamamlandı | Kısa ve sıfır arada saklama aksadı. Ters dönüşte hazır kayıt da yetmedi. | 004H ile erken saklama ve seçim kanıtını incele. |
| 004H | Geçici deney tamamlandı | Erken kayıt bağımsız dönüşte yarar sağladı. Ters dönüşte geri bildirim sınırlı kaldı. | 004I ile seçici keşfi ölç. |
| 004I | Geçici deney tamamlandı | Arasız ters dönüşte kayıp azaldı, güvenilir geri çağrı oluşmadı. | 004J ile ayrışan gözlemlerin kanıtını ölç. |
| 004J | Geçici deney tamamlandı | Ayrışmayan kararlarda kanıtı korumak ters dönüşte çağrıyı artırdı. | 004K · Besin arama ve açlığa bağlı risk seçimini sına. |
| 004K | Geçici deney tamamlandı | Besin işaretlerinin riski deneyimle öğrenildi. | 004L · Eşit deneyimle sınama ve stok ile enerjiye bağlı risk kararı. |
| 004L | Geçici deney tamamlandı | Öğrenen ağ açlıktan ölümü azalttı, enerji kaybı yükseldi. | 004M · Stok ve enerji çatıştığında sınırlı karar düzeltmesini sına. |
| 004M | Geçici deney tamamlandı | Açlık sinyali yararlı. İki ayrı ağ tek geniş ağdan daha az ölüm verdi. | 004N · İki düzeltmenin etkilerini ve farklı besin koşullarını ayrı sına. |
| 004N | Geçici deney tamamlandı | Besin bolluğunda erken yaklaşmanın maliyeti yükseldi. | 004O · Sıklık bilgisinden erken yaklaşmayı öğrenmeyi ve ani değişimi sına. |
| 004O | Geçici deney tamamlandı | Sıklık girdisi yararlı, geçiş başarısı yönlere göre değişiyor. | 004P · Fırsat tahmini ile karar eşiğinin etkisini ayır. |
| 004P | Geçici deney tamamlandı | Yeni eşik bolluktaki erken izinleri azalttı. | 004Q · Eşit sıklıkta farklı zaman örüntülerini sına. |
| 004Q | Geçici deney tamamlandı | Süre eklenince 0,10 eşiğinde açlık ölümü 45, toplam ölüm 24 arttı. | 004R · Fırsat anında eğitim ve başarılı beslenme hedefini ayrı sına. |
| 004R | Geçici deney tamamlandı | Yemek hedefiyle 841 daha az açlık ölümü, 115 daha fazla enerji ölümü. | 004S · Erken yaklaşmanın sürekli açık ve kapalı olduğu kontrolleri karşılaştır. |
| 004S | Geçici deney tamamlandı | İki panelde de ağ sürekli açık kontrolle adım adım eşleşti. | 004T · Yeni eşikleri bağımsız başlangıçlarda gerçek eylemlerle sına. |
| 004T | Geçici deney tamamlandı | Sabit eşik değişikliği yeni dünyalara aktarım sorununu çözmedi. | 004U · Deneyimle değişen karar eşiğini sına. |
| 004U | Geçici deney tamamlandı | Ölümden sonra güncelleme bollukta erken yaklaşmayı azalttı. Kıtlıkta uyum daha yavaş. | 004V · Ölüm öncesi stok ve darbe sinyallerini ayrı sına. |
| 004V | Geçici deney tamamlandı | İlk ölümden önce karar değişti. Bolluktaki kayıplar kıtlıktaki kazanımı götürdü. | 004W · Stok uyarılarını gözlenen besin sıklığıyla birlikte sına. |
| 004W | Geçici deney tamamlandı | Sabit stokta dış keşif ek maliyet getirdi. Sıklık koşulu bolluktaki kaybı azalttı. | 004X · Besinsiz bir görevde sınırlı hesaplama bütçesini sına. |
| 004X | Geçici deney tamamlandı | Tam aktarım geride kaldı. Gizli aktarım ve eski çıkışla dönüş yeni panelde sınanacak. | 004Y · Ayrı görev çıkışlarını iki yönlü geçişte sına. |
| 004Y | Geçici deney tamamlandı | İki çıkışlı 84 parametreli ağda dönüşte ortak katmanı sabitlemek doğrulama becerisini korudu. | 004Z · Görev adı verilmeden çıkış seçimini sına. |
| 004Z | Geçici deney tamamlandı | Görev geçişinde yuvarlanmış seçici %90,93 doğruluk verdi. | 005A önerisi · Benzer gözlemlerde geçmiş sonuçların katkısını sına. |
| 005A | Geçici deney tamamlandı | Geçmiş gözlemler görev sürerken yardımcı oldu, geçişte gecikme doğurdu. | 005B · Çelişen gözlemde eski izin etkisini azaltmayı sına. |
| 005B | Geçici deney tamamlandı | Tek çelişki geçişte ilk dört adımı iyileştirdi, genel başarıyı düşürdü. | 005C · Hızlı ve yavaş iki gözlem izini birlikte sına. |
| 005C | Geçici deney tamamlandı | Hızlı eşik 2 ile geçiş ve genel seçimde küçük artış görüldü. | 005D · İki iz arasındaki seçimi deneyimden öğrenmeyi sına. |
| 005D | Geçici deney tamamlandı | 49 parametreli seçici geçişi hızlandırdı. İlk dört adım dışında doğruluk azaldı. | 005E · Bellek seçiminin hangi eylemleri değiştirdiğini ölç. |
| 005E | Geçici deney tamamlandı | Eylem değişimi besinde seyrek kaldı. Doğrulamada farklı adaylar çoğunlukla aynı puanı verdi. | 005F · Doğrulama başarısına göre seçici eğitimi dene. |
| 005F | Geçici deney tamamlandı | Yalnız doğrulama örnekleriyle eğitimde ayrışmaların %99’undan fazlasında doğrulama çıkışı seçildi. | 005G · Aynı eğitim hedefiyle MLP ve GRU karşılaştırması. |
| 005G | Geçici deney tamamlandı | GRU, görev geçişlerinde eş eğitimli MLP’nin gerisinde kaldı. | 005H · Tehlike belleğinde kayıt seçimini sına. |
| 005H | Geçici deney tamamlandı | Risk tahminiyle kayıt seçimi bazı dönüşlerde yararlı oldu. Öğrenme dönemi dahil edildiğinde tek kayda karşı genel üstünlük belirsiz kaldı. | 005I · Birleşik yaşamda eski becerilerin korunmasını ve yeni tehlikeye uyumu sına. |
| 005I | Geçici deney tamamlandı | Birleşik yaşam ve kayıttan devam doğrulandı. Güvenli kaynağı öğrenenlerde kıtlıkta açlık maliyeti arttı. | 005J · Stok ile tehlike arasındaki kararı deneyimle değiştir. |
| 005J | Geçici deney tamamlandı | Dört durumlu öğrenme 005I’ye göre 443 ek ölüm verdi. | 005K · Daha güvenli fırsatlarla erken stok yapmayı sına. |
| 005K | Geçici deney tamamlandı | Güncel işaret gecikmiş tahmine göre 158 daha az, 005I’ye göre 335 daha fazla ölüm verdi. | 005L · Olağan stok davranışını koruyarak ek hazırlığı sına. |
| 005L | Geçici deney tamamlandı | Güncel tahminle ek stok, olağan karara göre 71 ek ölüm verdi. | 005M · Zaman baskısında son fırsatı ve ek stok maliyetini sına. |
| 005M | Geçici deney tamamlandı | Yalnız son adımda yaklaşma, ilk adıma göre 108 daha az ölüm verdi. Olağanı geçemedi. | 005N · Karar sonrası öğrenme sürelerini eşitle. |
| 005N | Geçici deney tamamlandı | Süreyi eşitlemek üstünlük getirmedi. 25. adımdaki açlık kaybı öğrenme dışında kaldı. | 005O · Olaylara göre sonuç takibini sına. |
| 005O | Geçici deney tamamlandı | Olay takibi olağan oyuna göre 71 fazla ölüm verdi. İlk Dost ayrı bir kopyada sınandı. | 005P · Ek hazırlığın enerji maliyetini sına. |
| 005P | Geçici deney tamamlandı | Rezerv kuralı ek darbeleri azalttı, toplam ölüm üstünlüğü görülmedi. | 005Q · Korunaklı bir yol seçeneğini sına. |

**Her çalışma sonunda bu dosyayı güncelle.** Üst tabloya gerçek son durumu yaz. Aşama kaydına kısa bir satır ekle veya açık satırı güncelle. Oyun, ihtiyaç, denenen değişiklik, gözlenen sonuç, korunan ya da kaybolan beceri, kalan sorun ve sonraki tek iş anlaşılır olsun. Çalışan kod oluştuğunda dosya yolunu, Türkçe başlatma ve devam komutlarını, uyumlu durum biçimini ve son doğrulanmış çalışma ortamını ekle. Başarısız denemeleri kısa gerekçesiyle kaydet. Özel model dosyalarını ve geçmiş durum kopyalarını ekleme.

Bir sonraki ajan yeni bir oturumda şu soruyu yanıtlayabilmeli. **Dibekgoz bugün ne yapabiliyor, hangi ihtiyaç karşısında zorlanıyor ve sıradaki küçük deneme bu konuda bize ne öğretecek?**

## Ortak çalışma kitabı · Bölüm 1 tamamlandı

**Dibekgöz, [Qwen-H3-Memory](https://github.com/ceceli33/Qwen-H3-Memory-) ve [AVUL](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-) aynı araştırmanın üç parçası.** Dibekgöz’de öğrencinin hangi ihtiyacını karşılayamadığına bakıyoruz. QHM’de küçük sinir gruplarının ne zaman yardım isteyeceğini ve eski bilgiyi ne zaman kullanacağını araştırıyoruz. AVUL’da bu kararların davranışı değiştirip değiştirmediğini ölçüyoruz.

İlk bölümde QHM’nin iki grubu, ne soracaklarını ve hangi bilgiyi göndereceklerini birlikte öğrendi. Sabit ilişkide doğruluk %75,01’den %79,08’e çıktı. Ayrı bir deneyde, üç beceriye dönüşün ilk 64 turunda iki yedek bağlantı ile %99,21, yedeksiz %82,84 doğruluk ölçüldü.

[AVUL T40 sınamasında](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/effcac465f4471be2ae4c99c35ffe1689d971c8d/deneyler/5A/SONUC.md) T28’in geçici kopyalarına beş girişli QHM nöronunu ekledik. Karma görevde aynı sekiz öğrencinin tamamı iki ayrı dünya kümesinde de daha sık su buldu. Ortalama artış 3,75 ve 3,70 yüzde puandı. Oylamasız yardımcı benzer sonuç verdi. Bu bulgu AVUL’un iki kaynaklı ortamına ait. Dibekgöz’ün kendi öğrencisine yeni ağırlık aktarılmadı.

[Çalışma kitabı · Bölüm 1](https://github.com/ceceli33/Qwen-H3-Memory-/blob/ee27e6b202656534ce92cb0937e4c4335ab0528e/BOLUM_1.md) · [01–110 sabit arşivi](https://github.com/ceceli33/Qwen-H3-Memory-/tree/53fcd47f9bee5c6f096d0bea3c8cfd983c3e594b/arastirma) · [AVUL pilotunun ölçümleri](https://github.com/ceceli33/Qwen-H3-Memory-/blob/53fcd47f9bee5c6f096d0bea3c8cfd983c3e594b/arastirma/dusuk-maliyet-101-110/QHM_110_SONUC.md)

## Lisans

Telif hakkı © 2026 Mustafa Akbaş · [AkbasCore Araştırma Yazılımı Lisansı — Dibekgoz](LICENSE.md)

Araştırma, eğitim ve bağımsız deneylere izin verilir. Son tamamlanmış mali yılda bağlı kuruluşlarla birlikte konsolide yıllık brüt geliri **50.000.000 ABD dolarının altında** olanlar ayrıca ticari lisans almadan ticari kullanım yapabilir. Gelir **50.000.000 ABD dolarına eşit veya daha yüksekse** ticari kullanım için Mustafa Akbaş’tan ayrı ticari lisans alınmalıdır. Kapsam ve diğer koşullar için [tam metni](LICENSE.md) okuyun.
