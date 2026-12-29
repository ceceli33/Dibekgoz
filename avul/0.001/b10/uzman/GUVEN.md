# REV10 · Benzer anıları karıştırmadan belleklere güvenme

[REV8’de](../../b8/OZGUR_SON.md) eski ve yeni belleklerin yer değiştirmesi aynı sorularda karşılıklar ayrı olduğunda kayıp, ortak olduğunda kazanım getirdi. [REV9'un iki son ölçümünde](../../b9/TURLAR.md) dört ayrı karşılıkta 9.216 sorunun 180’i kadar ek kayıp görüldü. Birleştirici her iki ölçümde de karıştırılmış paylardan daha iyiydi. Ancak eski okuyucunun özellikle başarılı olduğu bu koşuldaki beceriyi koruyamadı. Yeni hipotez, açık ipuçları ile gözlenen karşılıkların yapısal benzerliğinin yöntem paylarını seçerken yararlı olabileceğidir.

## Yöntem

[REV10 önerisi](../kod/guven10.py) önceki dört yöntemi aynı sırada kullanır. İsimler ve girdiler [REV9'un ilk önerisinde](../../b9/uzman/GUVEN.md) tanımlıdır. Önceki eğitilmiş içerik okuyucusu aynen kopyalanır. Eski paylar yeni modelin öğretmeni değildir. Yeni birleştirici başlangıçtan eğitilir. Kaynaklara verilen güven puanları belleklerin toplamı bir olan paylarıdır. Doğru cevap olasılıkları değildir.

1. Her bölümde yalnızca 12 açık ipucu ile 12 açık karşılık vardır. İpucu ve karşılık alanlarında ayrı ayrı bütün kayıt çiftlerinin yakınlıkları hesaplanır. Ölçek, [serbest keşif yönteminin](../../b9/kod/serbest9.py) geçmiş içi uzaklık dağılımından gelir. Dışarıdan gelen sorgular ölçeği değiştirmez.
2. İki benzerlik matrisinin kendisi, eleman eleman çarpımı ve ortalaması ayrı ayrı incelenir. Her matrisin satır toplamları ve satır toplamlarıyla simetrik biçimde normalleştirilmiş özdeğerleri sıralanır. Bunlar, aynı görüntünün birçok kez tekrarıyla birkaç farklı görüntü arasındaki benzerliğin farkını ortaya çıkarabilecek sürekli ölçülerdir. Eşikle özdeğer sayılmaz. Öğrenciye bir sınıf sayısı, kimlik veya dünya etiketi verilmez.
3. Önceki seçicilerde tutulan kayıtların açık geçmişi ne kadar temsil ettiği ayrıca hesaplanır. Her sorgunun dört önerisi yalnız o sorgu ve geçmiş kayıtlarla karşılaştırılır. Diğer dış sorgulara ilişkin paylar, öneriler veya şıklar paylaşılmaz. Koddaki f dizisinin 10 ve 11 numaralı sütunları sorgular arasında aynı olan, yalnız geçmişten hesaplanan iki seçim maskesidir.
4. [REV9 B'nin](../../b9/uzman/GUVEN_B.md) 136 ölçüsüne 96 dizi özeti, 40 temsil ölçüsü, 4 sorgu yakınlığı ve 48 aday uyumu ölçüsü eklenir. 324 → 32 → 16 → 4 boyutlu ağ payları üretir. Tasarımda benzerlik ailesi, hangi alanların ayrı olacağı, normalleştirme ve rakip yöntemler önceden seçildi. Bu ölçülerden herhangi birinin yüksek olması belirli bir yöntemi zorla seçtirmez.

## Eğitim, maliyet ve sınırlamalar

Öğrenci başına 18.432 yeni eğitim bölümü, bölüm başına 12 geçmiş çifti ve dört gürültülenebilen sonraki duyum kullanılır. Her bölümde eski eğitim havuzunda birden altıya kadar rastgele eşleştirilmiş ipuçları bulunur. Tek veya iki bileşenli biçimler ile birebir veya serbest eşlemeler [önceki üreticiyle](../../b9/kod/guven9b.py) oluşturulur. Bu bilgileri yalnız üretici kullanır. Öğrencinin kaybı, önerilerin ağırlıklı toplamının yönü ile gerçekten gelen, hatalı olabilen duyumun yönü arasındaki kosinüs kaybıdır. Gizli doğru yanıta, hata bayrağına veya hangi rakibin başarılı olduğuna dair bir işaret yoktur.

Kaydedilen 12.605 Float32 sayı toplam 50.420 bayttır. Bunun 961 sayısı eski içerik ağının kopyasıdır. Eski görme çekirdeği, diğer okuyucular, 12 açık kayıt ve hesaplama alanı ayrıca gerekir. 28 bayt bir duyumun boyutudur. İkinci aşamanın eğitim bölümü sayısı REV9 B’ye göre iki katına çıktığından, olası iyileşmeyi yalnız yeni özelliklere bağlamak için eşit eğitim bütçeli başka bir karşılaştırma gereklidir.

Öğrenci 00 için tek iş parçacığında ek eğitim yaklaşık 6,24 saniye sürdü. Önceki eğitim görüntülerinden üretilen 1.024 ayrı örnekte dört temel yöntemin yönleri REV9 B ile birebir aynıydı. Kayıt sırasını ters çevirmenin ve ilk sorguyu tek başına sormanın birleşik tahmine etkisi 0,000001'den küçüktü. Bunlar işleyiş denetimleridir. Yeni geliştirme ve sınav sonuçları değildir.
