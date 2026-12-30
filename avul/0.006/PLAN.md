# AVUL 0.006 REV1 · Uyanma ve karar değiştirme

30 Aralık 2026. Ana değerlendirme öncesinde, eğitim ve geliştirme ölçümlerinden sonra yazıldı. Bu protokolü ve öğrenilmiş ağırlıkları kaydettikten sonra tek seferde yeni tohum üretilecek. Yerel dosya kilidi bağımsız zaman damgası değildir.

## Yöntem
İlk cevap AVUL 0.005 REV10'un dondurulmuş ana tahminidir. Altı saklı işlev ve altı geliştirme işlevi eğitim dışında. Öğrenciler yalnız eğitim bankası 0 kullanır. Önceki 0.006'nın öğrenilmiş damıtılmış ağı ve 0.005'in eski ikili okuması iki farklı ek görüş üretir. Aynı köken ve bağlamı paylaşırlar. Görüş çeşitliliği tasarımın parçasıdır. İkili okumanın doğru olduğu veya seçilmesi gerektiği öğretilmez. Önceki C havuzundaki çoğunluk veya destek kuralı kullanılmaz.

Birinci ağ 27 girdi, 24 tanh birimi ve iki çıkış taşır. İlk yolun kendi kanıtları, oylarının yayılımı, duyusal merkeze uzaklık ve ağırlıklar girer. Ağ eğitimde ilk tahminin sonraki gözlemle aynı duyusal merkeze düşüp düşmeyeceğini sınıf sıklıklarıyla dengelenmiş kayıpla öğrenir. En yüksek çıkış durmak veya ek görüş çağırmaktır. İki çıkışın farkı risk sıralamasıdır. Kalibre olasılık değildir. Elle belirlenmiş risk eşiği, sınav kotası ve alana göre karar yoktur.

Uyanma olduğunda iki ek görüş birlikte hesaplanır. İkinci ağ 66 iç ölçü, 40 tanh birimi ve üç çıkışla ilk tahmin, ikili okuma veya damıtılmış ağın yönünü seçer. Yalnızca bir kısım adayın eğitim gözlemiyle aynı duyusal merkeze düştüğü panolar ayırt edici hedef taşır. Birden fazla uygun adayda hedef paylaştırılır. İkinci ağ ilk yanıtı koruyabilir. Öğrenciye kurallar, işlem adları, puanlama seçenekleri, etiketi, sıra, soy, tohum, cevap anahtarı ya da gizli sorgunun sonucu girmez. Eğitimde sonraki gözlemin sonuç yönü gözetim sağlar. Sistem tam olarak yönlendirmesiz genel zekâ iddiasında bulunmaz. Uyanma ve kabul kararları öğrenilmiştir. Çağrılacak kaynakların listesi, iki aşamalı sınır, tanımlayıcılar, merkez okuması ve sınıf dengeleme tasarım kararlarıdır.

84 sabit ağın her biri aynı sıradaki diğerlerinden ayrı eğitim panoları sağlar. 100 tur, tur başına 84 × 64 yeni pano ve her ortak ağ için sekiz küçük parti güncellemesi. Tur sonu ağırlık özeti ve önceki tur özeti kaydedilir. İki ortak ağın her biri 800 güncelleme alır. Bunlar 84 bağımsız yöneticiden farklıdır. Aynı tohum ve veriyle her tur hedefleri birlikte karıştırılan bir negatif kontrol de eğitildi. Geliştirme bankası 1'de ön kontrol yapıldı. Son sınavlar açılmadı.

## Sabit ana ölçütler
0.005 PLAN ve 0.006 ilk denemesindeki 20 alan ve beş koşul aynıdır. İlk on alanın eski A ve B kararları ham Bağlarca paketlerinden yeniden hesaplanır, 61.440 eşitlik gerekir. Diğer on alan yeni A ve B havuzlarında her ağ ve alanda 256 soru, 7 soy × 12 başlangıç, 430.080 son karar. 28 baytlık paket biçimi ve dolgusu doğrulanır. İki havuzda da 84/84 ve 7/7 grup, her iki yarı için en az %85, alana özgü değişmeyen barajlar ve 19. alanda ilk hataların en az %80'inin üç yeni örnekten sonra düzeltilmesi gerekir. 0.005/PLAN.md tüm sayıları ve gözlem sınırlarını verir. A bankaları 1701–1702, B 1703–1704. İlk karar, ara karar ve her sorunun işlem çağrıları ayrı kaydedilir. İkizler ortak soru ve seçenekler taşır. Puanlamada en iyi seçenekte eşitlik yanlıştır.

1. Birleşik ilk hata AUROC ≥ 0,70.
2. Açılanlarda ilk hata oranı kapalıların en az iki katı, her havuzda daha yüksek.
3. Her ağ her havuzda hem durmalı hem çalışmalı. Toplam açılma %5–60. Kapandıysa ek hesap yok.
4. Her havuzda düzeltilen yanlış sayısı bozulan doğru sayısından fazla. REV10'a göre farkın %95 alt ucu pozitif.
5. Aynı öğrenci ve aynı havuzda aynı sayıda genişlemeyi rastgele yapan kontrolün üstünde olmalı ve %95 alt uç pozitif olmalı. Daima genişleten ağın doğruluğundan en fazla bir yüzde puan düşük, en az %40 daha az genişleme.

Daima açık yöntemde de son seçim ikinci sinir ağına bırakılır. Eş bütçeli rastgele açmanın tam beklentisi ilk doğru + açılan pay × (daima açıldığındaki doğru − ilk doğru). Bu karşılaştırmada her açılmada aynı iki kaynak ve aynı seçici vardır. Aralıklar 12 başlangıç sırasını 20.000 kez 606308817 tohumu ile eşleyerek oluşturulur. Ortak eğitim ve soru bağımlılıkları nedeniyle sonuçlar bu aileyle sınırlıdır. Ek olarak iki görüşün ayrı puanları, karıştırma kontrolü, ipucu kaldırma ve seçenek sırası denetlenir. Kontrollerin hiçbiri ana yanıtı güncellemez. Değerlendirme sonrası yöntemi değiştirirsek aynı sınavı yeni birincil sınama olarak kullanmayız.
