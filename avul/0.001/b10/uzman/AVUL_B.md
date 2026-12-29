# AVUL · REV10 B · Aynı kartın çekimleri birbirini ne ölçüde destekliyor?

Ekibin ilettiği [ilk adayın](AVUL.md) geliştirme pilotunda sabit pano başarısı %89,32, A'nın başarısı %90,56 idi. Değişebilir panoda ise ilk aday %60,94, A %57,03, aynı çekimleri kullanan V %59,83 aldı. Sabit sahnede biriken hata, birkaç farklı görüntünün aynı kartı ne kadar iyi temsil ettiğini incelememize yol açtı. Pilotun özet puanları bu araştırma yönünü etkiledi. İkinci adayın eğitimi yalnız önceki eğitim bankasını kullandı.

## Yaklaşım

[İkinci aday](../kod/avul10b.py) donmuş REV8 A ve [REV9 C](../../b9/kod/avul9c.py) ile başlar. Bir kartın her çekimi ayrı bir olası duyumdur. İlk adayda olduğu gibi tek bir ortalama yön üretip bunu diğer kartların yönleriyle karşılaştırmak yerine her açık çekimin ayrı ayrı gizli duyumla ne kadar örtüştüğünü ölçüyoruz. İki farklı görünümü ortalarken her ikisine de benzemeyen bir temsil oluşturma riskini azaltmayı amaçlıyoruz.

A, kaç bakış açılacağını belirler. Her Bağlarca paketi 28 bayttır. Kartın açık bakışlarından gelen 32 boyutlu iç etkinlikler birim uzunluğa çevrilir. Kapalı yerler sıfırlanır. Yeni katman 70 sayı alır.

- Yedi bakış konumu arasında 21 kosinüs benzerliği ve aynı 21 çift için K(s) = ((1+s)/2)⁸ yakınlığı.
- Her konumun diğer açık konumlarla toplam yakınlığının açık bakış sayısına bölümü ve açık konum işaretleri. Bu iki grup toplam 14 sayıdır.
- Donmuş A ve C'nin yedişer payı. C'nin kendi geçmiş hesabında diğer kartlarla ilgili bilgi de bulunur. Yeni katman doğrudan kart çiftlerini karşılaştırmaz.

16 gizli birim iki sayı öğrenir. Biri A ve C'nin karışım payını, diğeri bu karışıma uygulanacak üssü belirler. Başlangıçta paylar eşittir ve üs birdir. Üs 0 ile 2 arasındadır. Öğrenci böylece çekimlere daha eşit pay verebilir veya ağırlıkları az sayıda çekimde toplayabilir. Kapalı yerler sıfır kalır. Açık payların toplamı birdir.

## Eğitim ve sınırlar

Her öğrenci için 12 blokta 1.536'şar eski eğitim panosu üretilir. Her kartın dokuz duyumundan ilk ikisi kayıp hesabı için gizlenir. Ardından gelen yedi çekimin açılacak kısmını A seçer. Aynı pano içindeki gürültü olasılığı 0 ile 0,5 arasında örneklenir. Panoların yarısında beklenen değişim olasılığı sıfırdır. Diğer yarısında adım başına 0 ile 0,2 arasında örneklenir. Kart başına en çok bir kalıcı değişim olabilir. Gizli gözlemler de bozulabilir ve birbirinden farklılaşabilir. Öğrenciye bu oranlar, değişim anı, soru rolü veya doğru yanıt verilmez.

Her gizli duyumun açık çekimlerle K yakınlıklarının öğrenci paylarıyla ağırlıklı toplamı alınır. Ayrı eğitim panolarındaki gizli çekimlerin ortalama yakınlığı bu toplama eklenir. İki hedef için ayrı hesaplanan negatif logaritmaların ortalaması küçültülür. Yakınlık ölçüsü, geçmişin ilk kısmını hatırlama hedefi ve eğitimdeki bozulma modeli tasarım seçimlerimizdir. Bu kayıp, doğru seçeneği bulmayı garanti etmez. Özellikle tek bakışta ağırlık değiştirme olanağı yoktur.

## Uygulama denetimi

00 numaralı öğrencinin önceki eğitim bankasında tek CPU iş parçacığıyla 4,63 saniye ölçüldü. C'nin 4.691 katsayısına 1.170 Float32 katsayı eklenir. Ek bölüm 4.680 bayttır. C ile toplam 5.861 sayı ve 23.444 bayt olur. A ve önceki görsel çekirdek ayrıca gerekir.

Yapay girdilerde birden yediye kadar açık çekim denendi. Kapalı gözlemleri NaN yapmak, kart sırasını ters çevirip çıktıyı geri döndürmek ve gruptan dört örneği ayırıp yeniden hesaplamak sonucu değiştirmedi. Pay toplamının birden en büyük sapması 1,2 × 10⁻⁷ idi. Dört parametre grubunun her birinde birer rastgele yönde Float64 merkezi sonlu fark kontrolünün en büyük türev sapması 3,7 × 10⁻¹² altında kaldı. Bu kontroller REV10 geliştirme ya da sınav havuzuna erişmeden yapıldı. Yeni adayın sınav başarısı ayrıca ölçülmelidir.
