# REV9 · Ortak ağırlıklar, ikinci aday

> Tarihsel yöntem notu. Bu sürümün dışında kalan eski deney dosyalarına bağlantılar kaldırıldı. [Güncel deney](../../README.md)

## İlk geliştirme turundan çıkan soru

İlk aday dört aşama sonunda %79,81, seçilmiş izleri doğrudan okuma %80,40 verdi. Hatalı başlangıçları düzeltme %89,32, doğru başlangıçları koruma %92,14 idi. Bunlar geliştirme ölçümleri. Bir sonraki adayın amacı, güncelleme sırasında doğru eski izi silme riskini azaltırken bölümler arası ortaklığı daha az sayıda ağırlıkla korumak.

## Hangi bilgi değişiyor?

[İkinci mekanizma](../kod/ortak9b.py) görülen ipucu ve bağlamdan 608 Fourier bileşeni çıkarıyor. Çıkış yönleri her yeni yazımda önceki ağırlıklar ve yeni gözlemler birlikte kullanılarak tekrar öğreniliyor. Ağ, bütün bölümlerin kullandığı tek dönüşümü iki çarpan halinde saklıyor. Birincisi 608 × 12, ikincisi 32 × 12. Bağlamdan bölüm numarası çıkaran bir tablo ya da sonraki güncellemeyi bekleyen geçmiş kayıt yok.

X açık ipucu ve bağlamın bileşik özelliklerini, Y etkinlik olarak görülen karşılıkları, W mevcut birleşik matrisi gösteriyor. Yeni gözlemin tam artık hatası ile gözlemin kendisi arasındaki karışımın ağırlığını tasarımda 0,62 seçtik.

\[
W'=W+X^T(XX^T+0{,}55I)^{-1}(Y-0{,}62XW)
\]

Sonraki adımda W′ matrisinin en büyük 12 tekil değerini temsil eden çarpanlar saklanıyor. Hesaplama W′ matrisinin sütun iç çarpımlarının özayrışımını kullanıyor. Her çarpanın her sütunu ayrı ölçekte 8 bitlik tam sayıya çevriliyor. Her güncelleme tüm önceki ilişkilere etki edebilir. Yeni destek eski tahminle uyuşunca aynı yönde birikim mümkün. Güçlü ama hatalı bir iz de daha uzun yaşayabilir. 0,62 bir tasarım parametresi, ağın kendi ölçtüğü güven değildir. Düzeltme ve koruma bu yüzden ayrı değerlendirilmeli. Bileşen sayısı, hata karışımı ve nicemleme birlikte değiştiğinden tek başına bir tanesinin etkisi bu karşılaştırmadan çıkmaz.

## Bedeli ve sınırları

7.680 işaretli katsayı ve 24 Float32 ölçek, akış başına toplam 7.776 bayt. İlk adaya göre %52,55, dört REV8 ağına göre %54,66 daha az. Doğrudan seçilmiş ham gözlemler hâlâ daha küçük olabilir. Geçici bellek ve işlem harcaması artar. Sabit tohumdan yeniden üretilen izdüşüm çalışma anında 155.648 bayt, yüksek hassasiyetli geçici ağırlık matrisi akış başına 155.648 bayt tutuyor. Her yazımda ek olarak 32 × 32 özayrışım yapılıyor. Bu yöntem depolama tasarrufunu hedefliyor. İşlem hızı iddiası yok.

## Denetimler

Yapay sınamada kayıtlar ters çevrilince yuvarlama ve boş özuzay yönleri yüzünden başlangıçta farklı baytlar oluştu. Yalnız açık çiftler üzerinden hesap sırası sabitlendi. Sayısal olarak sıfır tekil yönlerin katsayıları sıfırlandı. 130 akışta dört ardışık yazım, 0–12 açık gözlem, kapalı yerlere geçersiz değer yazma, kayıt ve akış sırası, tek sorgu, sıfır ağırlık ve seri kayıttan geri yükleme denetimleri birebir geçti.

Yalnız REV8 eğitim paketlerinden kurulan altı başlangıç, 192’şer akış ve dört ardışık bölümde ilk bölümün gürültülü sonraki duyumuna kosinüs benzerliği ilk yazımda 0,663, son yazımda 0,655, bağlam kaydırılınca 0,033 ölçüldü. Bu sayılar nihai sınav başarısı değildir.
