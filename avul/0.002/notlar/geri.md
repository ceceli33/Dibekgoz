# Hipokampüs 2 · Önceki gözlemi geri çağırma

Bu aday, algıdaki değişim sonrasında hangi eski etkinliklerin bir sonraki duyumu tahmin etmeye yardım ettiğini öğrenir. Eğitim ve kullanımda yalnızca Bağlarca paketlerinden donmuş algı ağıyla çıkarılan 32 boyutlu etkinlikleri alır.

Her konumda güncel gözlemle birlikte en son sekiz etkinliği birim uzunluğa getirir. Geçmişin başındaki eksik konumları maskeleyerek geçerli etkinliklerin ikili kosinüs benzerliklerini hesaplar. Ağın girdisi 28 benzerlik ve sekiz geçerlilik göstergesidir. Buradaki 28 sayısı sekiz etkinliğin ikili kombinasyon sayısıdır. Ham duyusal paketin 28 baytıyla karıştırılmamalıdır.

36 → 32 → 16 → 8 katmanlı küçük bir ağ, iki tanh katmanı ardından geçerli konumlara softmax ile ağırlık verir. Çıkış geçmiş etkinliklerin ağırlıklı toplamıdır. Eğitim hedefi, bu toplam ile bir sonraki gerçek ve olası bozuk etkinliğin birim vektörü arasındaki karesel uzaklığı azaltmaktır. Adam ile altı geçişte öğrenilir. Sabit zaman eşiği, değişim etiketi, olay konumu, gizli doğrular ya da sınav çift bilgisi girdiye eklenmez.

Toplam 1.848 öğrenilebilir katsayı ve 72 eğitim normalleştirme değeri Float32 biçiminde 7.680 bayt tutar. Sekiz gözlemin ham etkinlik belleği akış başına en fazla 1.024 bayttır. Çalışma sırasında geçici hesap alanı ayrıca gerekir. Geri çağırma, bir önceki anıya daha çok ağırlık verebilme anlamına gelir. Geçmiş kalıcı bağlantıları fiziksel olarak sökmez.

## Yerel denetim

Tohum 42 ile üretilen 40 × 26 × 32 rastgele dizide, eğitim tohumu 501 ile her bir 1–26 uzunluklu öneğin tam akıştaki aynı konumlarla karşılaştırılmasında en büyük mutlak fark sıfırdı. Akış sırasını ters çevirme, sıfır girişte sonlu sonuç ve eğitim tekrarı denetimleri de geçti. Bunlar yazılım kontrolleridir. Şekil sınavı başarısını ölçmez.
