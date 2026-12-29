# Bağlarca 0.001 · Bir sorunun dört bölümdeki izi

Bu örnek geliştirme aşamasındaki AVUL 0.001 modelinin 01B REV10 sınavından gelir. Örneği seçim sırası belirledi. 3 numaralı sınav havuzunda 00 numaralı öğrencinin 256 bağımsız akışından ilkini, ilk bölümünü ve o bölümün ilk sorusunu seçtik. Dört bölüm aynı belleği sırayla güncelledi.

## Aynı şeklin iki farklı çizimi

İlk bölümde sarı zemindeki siyah daire ortamı temsil ediyor. On iki gözlemin altıncısında yeşil zemindeki siyah kareyi, kırmızı zemindeki siyah üçgen izliyor. Öğrenci bu çifti belleğe yazılacak gözlemler arasına alıyor. Sınavda daire ve kare tekrar görünüyor. Bu kez çizgileri, konumları ve dolayısıyla 28 baytlık kodları farklı. Öğrenci ilk eşleşmenin karşılığını doğru hatırlıyor.

| Öğe | Yazımda paket | Soruda paket |
|---|---:|---:|
| Ortamı gösteren daire | 409 | 385 |
| İpucu olan kare | 311 | 293 |
| Karşılık olan üçgen | 82 | 88 |

Bu sayılar, örneği sayısal kayıtta bulmak için satır numaralarıdır. Öğrenciye kimlik veya şekil adı verilmez. Her satır bir 28 baytlık pakete karşılık gelir. İlk 12 bayt görsel özet, kalan 16 bayt bu deneyde kullanılmayan ses alanıdır. Her nötr ses baytı onaltılık 88 değerindedir. Soru ipucunun tam paket kodu [ornek.json](ornek.json) içindeki 293 numaralı satırda yer alır.

## İlk sorunun yanıtı her yazımdan sonra

| Yazım | Belleğe seçilen gözlem | İlk soruda doğru adaya benzerlik | En yakın aday |
|---|---:|---:|---|
| 1 | 6 / 12 | 0,9472 | Kırmızı zeminli üçgen |
| 2 | 5 / 12 | 0,9252 | Kırmızı zeminli üçgen |
| 3 | 5 / 12 | 0,9339 | Kırmızı zeminli üçgen |
| 4 | 7 / 12 | 0,9562 | Kırmızı zeminli üçgen |

Model, soruya karşılık bir etkinlik vektörü üretir. Dış değerlendirici bu vektörle dört olası karşılığın vektörleri arasındaki açıların kosinüsünü hesaplar. En yüksek benzersiz puanı alan aday birinci gelir. Beraberlik başarısız sayılır. Kosinüs benzerliği bir doğruluk yüzdesi veya olasılık değildir.

Bu örnekte dört okumada da üçüncü aday kazandı. İkinci ve üçüncü okuma, belleğin nasıl değiştiğini göstermek için sonradan eklendi. Okumalar modelin ağırlıklarını değiştirmedi. Tek sorunun sonucu bütün sınavı temsil etmez. Aynı öğrencinin 256 akışındaki ilk bölümün 1.024 sorusu için doğruluk birinci yazımdan sonra %81,15, dördüncü yazımdan sonra %80,96 oldu.

## Noktalar nasıl hesaplandı?

1. Dört renk, dört şekil ve 32 çizim stili toplam 512 farklı paket verir. Her paketi aynı donmuş görme ağıyla işleyerek 32 boyutlu iç etkinliğini çıkardık.
2. 512 etkinliğin ortalamasını çıkardık. Verilerin en fazla değiştiği birbirine dik üç yönü temel bileşen analiziyle (PCA) bulduk. Her yönde mutlak değerce en büyük katsayıyı pozitif seçtik. Bütün bölümler aynı eksenleri kullanır.
3. İlk üç eksen sırasıyla varyansın %27,71, %21,82 ve %20,24’ünü, toplamda yaklaşık %69,78’ini açıklar. Bu değer görüntülerde saklanan ayrıntının yüzdesi değildir. Bazı noktaların yakınlığı üç boyuta indirgenince yanıltıcı olabilir. Puanlama asıl 32 boyutlu etkinliklerle yapıldı.
4. Gözlemlerdeki çizgiler seçilen ipucu ve karşılık çiftlerini temsil eder. İki bileşenli ipucu, iki etkinliğin ayrı ayrı birim uzunluğa getirilip toplanmasıyla oluşur. Bölümlerin paylaştığı 7.776 baytlık durum her yazımda güncellenir. Birikimli gösterimde eski çizgilerin görünmesi, ayrı bağ kayıtlarının fiziksel olarak uzadığı veya girişlerin birebir saklandığı anlamına gelmez.

## Yeniden üretme

Ana deneyin hazırlık adımları tamamlandığında proje kökünde aşağıdaki komutla kayıtlı örneği değiştirmeden yeni bir kopya oluşturabilirsiniz.

```sh
python -B ornek_3b.py yeniden_ornek.json
```

Betik 63.300.600 başlangıç değeriyle özgün bölüm üretecini kullanır. Aynı öğrencinin ilk bölümündeki başlangıç ve son isabetleri ile belleğin boyutunu asıl sınav işlevi üzerinden de denetler. Küçük sayısal farklar ortamın doğrusal cebir kütüphanesine bağlı olabilir.

[Örnek üreticisi](ornek_3b.py) · [Üretilen veri](ornek.json)
