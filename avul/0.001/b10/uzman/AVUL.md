# AVUL · REV10 · İlk anı ve aynı anda görülen diğer kartlar

[REV8](../../b8/AVUL_SON.md) sabit nesnelerde yeniden bakmayı öğrendi. Değişen sahnelerde ilk görüntüyü korumak zorlaştı. [REV9 geliştirme incelemesinde](../../b9/PAY_SON.md) C okuyucusu sabit sahnede A’nın 29 doğru, değişebilir sahnede B’nin 20 doğru gerisinde kaldı. [Önceki teyitte](../../b9/TURLAR.md) sabit sahnede A’ya göre alt sınır −2,018 puandı. Bu fark, önceden konulan −2,000 puanlık koruma ölçütünün dışında kaldı.

[Önerilen ek ağ](../kod/avul10.py) C'nin verdiği payı her açık çekim için ayrı ayrı güncellemeyi deniyor. C, bir kartın tüm çekimleri için tek bir A/B karışımı seçiyordu. Yeni katman her bir çekimin diğer kartlarla birlikte nasıl bir anı oluşturduğunu da tahmin ediyor. Sahnenin değişip değişmediğini öğrenciye söylemiyoruz.

## Öğrencinin gördüğü bilgiler

- A belirlediği sayıda görüntü açar. Her duyumun boyutu 28 bayttır. Görsel çekirdekten gelen 32 etkinlik ayrı bir iç temsildir. Görülmeyen konumlar hesap başlamadan kapatılır.
- Her açık çekim için B'nin kullandığı 77 sayı, A, B ve C'nin verdiği paylar, zaman içi benzerlikler ve C'nin diğer kartlarda oluşturduğu görüntülerle benzerlikler kullanılır. Kartlar arası benzerlikler sıralanır. Soru rolü veya doğru şık girdi olarak yoktur. Pano üzerinde ortak hesaplanan 35 ortalamayla toplam 124 sayı elde edilir.
- İki gizli katmanda 24 ve 12 birim yer alır. Her açık çekime ayrılan önceki C payı, öğrenilmiş puanın üstel değeriyle çarpılır. Paylar kartın açık çekimleri arasında toplamları bir olacak şekilde yeniden ölçeklenir. Çıkış katsayıları sıfırla başladığından öğrenme öncesinde C payı korunur. Önceki katsayılar dondurulur.

## Öğrenme nereden geliyor?

Öğrenci başına 14 ayrı blokta 1.536’şar eğitim panosu, toplam 21.504 pano üretildiğinde [REV9 C ortamı](../../b9/kod/avul9c.py) kullanılır. Eski eğitim üreticisi her öğrenci için bir ilişkiyi dışarıda bırakır. Ortamın ürettiği doğru seçenek ve ilişki bilgisi kullanılmaz. Her kartta önce iki görüntü gizlenir. Sonraki yedi görüntü içinden kaçını kullanacağını önceki A belirler. Gizlenen iki görüntü de normal bozulma ve geçiş sürecinden geçer.

Her kart için açık görüntülerin güncellenmiş karışımının yönünü buluyoruz. Öğrenme kaybının ilk bileşeni, bu yönün önceki iki bozuk görüntüye ortalama kosinüs uzaklığıdır. İkinci bileşen, aynı anda gördüğü kartlar arasındaki bağı yeniden kurmaya çalışır. Her kart çifti için iki tahmin yönünün iç çarpımıyla iki erken duyum ortalamasının iç çarpımı arasındaki farkın karesi ölçülür. Yirmi bir ayrı kart çiftinin ortalama hatasının dörtte biri ilk bileşene eklenir. Bütün kart çiftleri aynı ağırlıktadır. Öncelik verilen bir ilişki, doğru seçenekten gelen bir hata işareti veya sahne türü yoktur.

Erken anının sorulacağını, kartların bir arada sunumunu, ilişki ölçüsünü, karışım biçimini ve kayıp ölçeğini biz belirledik. Aynı anda görünmek tek başına yararlı bağ anlamına gelmez. Birlikte yeniden oluşturmaya çalışılan kartlar birbiriyle ilgisiz olabilir. Birden çok girdi ve kayıp değiştiğinden toplam farkı yalnız kart çiftlerinin etkisi olarak yorumlamamak gerekir.

## İlk uygulama denetimi

Önceki C'nin 4.691 katsayısına 3.312 Float32 katsayı eklendi. Saklanan yeni bölüm 13.248 bayt. C'nin kopyasıyla toplam 8.003 sayı ve 32.012 bayt, A ile eski görsel çekirdek ayrıca gerekir. Önceki 00 numaralı öğrencinin eğitim havuzunda tek CPU iş parçacığıyla ek eğitim 8,68 saniye sürdü.

Yapay gözlemlerde 1–7 açık çekimde kapalı konumları NaN ile doldurma, kartları ters sıralayıp çıktıyı geri döndürme ve satır grubunu tek başına okuma aynı payları verdi. Pay toplamının birden en büyük farkı yaklaşık 1,19 × 10⁻⁷ oldu. Beş parametre grubunda Float64 ile merkezi sonlu fark türevlerinin en büyük mutlak sapması 8,9 × 10⁻¹² altındaydı. Bu kontrollerde REV10 geliştirme ve sınav havuzları açılmadı. Sonuçlar uygulama doğrulamasıdır.
