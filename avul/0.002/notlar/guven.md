# AVUL 0.002 · Tahmin geçmişine göre güven

Beş kaynak son 1, 2, 4, 8 veya 16 gözlemin ortalama yönünü hesaplar. Yeni duyum geldiğinde önceki beş tahminin yönsel hatası (1 − kosinüs) ölçülür. Ağ her kaynak için son iki hatayı, iki üstel hata ortalamasını (0,5 ve 0,1 güncelleme hızları) ve güncel ortalama vektörün uzunluğunu alır. İlk duyumda hata geçmişi sıfırdır.

25 girdili, 24 gizli birimli ağ beş kaynağa ayrılan payları hesaplar. Eğitim hedefi bir sonraki duyumun yönüdür. Hata türevi, adayların ağırlıklı toplamı ile gerçekleşen duyum arasındaki kosinüsten hesaplanır. Adam ile sekiz geçiş yapılır. Pencere boyutları ve iz hızları tasarım seçimidir. Olay türü, değişim zamanı, çift, etiket ve doğru seçenek kullanılmaz.

Saklanan 749 ağ katsayısı ile 50 normalleştirme sayısı toplam 799 Float32, yani 3.196 bayt tutar. Geçici hesap alanı ve donmuş görsel temsil ayrıca yer tutar.

Sentetik denetimde eğitim verisi 4.096 × 26 × 32 bağımsız standart normal sayıdan oluştu. Tek çekirdekte yaklaşık 1,82 saniye sürdü. 37 örnek üzerinde 26 önek, geleceği değiştirme, sıra değişimi ve tekil çalıştırma karşılaştırmalarında en büyük mutlak fark sıfır çıktı. Bu denetim yalnız nedensellik ve arayüz içindir. Başarı, ayrı veri havuzlarında ölçülür.
