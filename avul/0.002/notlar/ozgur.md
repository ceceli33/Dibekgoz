# Serbest keşif · Ardışık gözlemlerin ortak yönleri

Bir görüntüde çok değişen bir özellik, sonraki görüntüyü öngörmede az işe yarayabilir. Bu aday, tek tek gözlemlerin yanı sıra ardışık gözlemler arasındaki ilişkileri öğrenir.

İlk aşama eğitim akışında birim uzunluğa getirilmiş iki komşu duyumu kullanır. Önceki duyumların ortalamasını çıkarır, kovaryans matrisine 0,00001 köşegen düzenlemesi uygular. Beyazlatılmış uzayda ardışık iki duyumun çapraz kovaryansını simetrikleştirip özvektörlerini çıkarır. Her yönü ilgili özdeğerin mutlak değeriyle ölçekler. Böylece art arda gelen gözlemlerde güçlü ortak yapı taşıyan yönler büyür. Ortalama ve dönüşüm yalnız eğitimde hesaplanır.

İkinci aşamada son sekiz gözlemin her biri diğerleriyle hem ilk uzayda hem de öğrenilen uzayda karşılaştırılır. Her kayıt için elde edilen 16 benzerlik ortak 20 gizli birimli bir ağdan geçer. Ağın verdiği değer ve öğrenilen konum terimi birlikte kaydın payını belirler. Daha oluşmamış geçmiş kayıtlar hesaba katılmaz. Ağırlıklı ortalama özgün 32 boyutlu uzayda sonraki tahmini üretir. Öğrenme hedefi bu tahminle gerçekleşen sonraki duyum arasındaki kosinüs kaybıdır. Gözlem sınıfı, doğru şekil ve değişim olayı kullanılmaz.

Parametreler 1.424 Float32 sayı, toplam 5.696 bayt tutar. Bu hesap geçici çalışma alanını ve 0.001 görsel kodlayıcısını içermez. Eğitimde Adam güncellemesi, 512 satırlık gruplar ve sekiz geçiş kullanılır. Dosya adı ozgur.py.

## Sentetik denetim

NumPy üreteci 23, model tohumu 77 ile 4.096 × 26 × 32 standart normal örneğin tek iş parçacığında eğitimi 7,22 saniye sürdü. Aynı modelin ilk 13 akışı için 26 farklı önek ve tam akış tahminleri karşılaştırıldı. Önek, akış sırası ters çevirme, tek başına okuma ve sıfır giriş denetimlerinde azami fark sıfırdı. Bu denetimlerde gerçek sınav verisi açılmadı. Yöntemin %80 hedefini karşıladığına dair bir çıkarım içermez.
