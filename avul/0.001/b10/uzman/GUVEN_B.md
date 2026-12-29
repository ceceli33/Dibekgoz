# REV10 · Taşıma önerisini de değerlendiren ikinci birleştirici

İlk iki geliştirme ölçümünde dört ayrı karşılığı koruma başarısı tutarlı değildi. [Geometrik taşıma](../kod/serbest10.py) birden fazla ipucu aynı yanıta bağlandığında zorlanabiliyor. Bu nedenle taşıma her durumda devreye giren bir karar kuralına dönüştürülmedi. [B adayı](../kod/guven10b.py) onu beşinci kaynak olarak değerlendirir. Hangi kaynağın etkili olacağını sonraki duyumlarla öğrenir.

[İlk adayın](GUVEN.md) old, free, full ve content yönleriyle 324 ölçüsü korunur. Eklenen tasima yönü, aynı 12 geçmiş kaydı ve tek bir açık sorgu üstünde serbest10.predict çıktısının birim vektörüdür. Sıfırdan başlayan birleştiriciye bu beşinci önerinin uzunluğu, diğer dört öneriyle uyumu, önceki adayların da kullandığı iki sabit ölçekte ve yerel ölçekte geçmişteki desteği verilir. Toplam 29 yeni sayı vardır. Hiçbir özellik, görevi tanıyan bir etiketi veya hangi yöntemin doğru cevap verdiğini içermez.

- Önceki adayla aynı tohum verilirse aynı 18.432 gürültülü eğitim bölümü gelir. Her birinde 12 açık çift ve sonraki dört sorgu vardır. Gizli görev türleri, hatanın yeri, seçenekler ve gerçek yanıtlar öğrenciye verilmez. Birleştirici ilk tahmini yaptıktan sonra gelen gözlem de bozulabilir.
- Önceki adayla aynı kosinüs kaybı, beş eğitim geçişi, 256’lık gruplar, öğrenme hızı ve 32 ile 16 birimlik iki ara katman kullanılır. Yeni ağın girişi 353, çıkışı beştir. Boyutlar değiştiği için öğrenilen katsayılar ve başlangıçları birebir ortak değildir.
- Kaydedilen 13.608 Float32 sayı 54.432 bayt tutar. Bunların 961’i önceki içerik ağının kopyasıdır. Eski okuyucular, duyusal kayıtlar ve geçici hesaplar ayrıca yer tutar. Bir duyum 28 bayttır. Beşinci yöntemin ek işlem süresi de vardır.

Yalnız eski eğitim havuzunda öğrenci 00 için ek eğitim yaklaşık 8,31 saniye sürdü. 1.024 örnekte ilk dört yön REV9 B ile, beşinci yön doğrudan geometrik tahminin birim yönüyle birebir eşleşti. Kayıtların sırası ters çevrildiğinde veya ilk sorgu tek başına verildiğinde birleşik çıkıştaki en büyük fark 0,000002’den küçük kaldı. Bu kontroller başarı sınaması değildir.
