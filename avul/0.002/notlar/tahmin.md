# AVUL 0.002 · Basit tahmin karşılaştırmaları

Üç yöntem de yalnızca t anına kadar donmuş görme ağının ürettiği 32 boyutlu gözlemleri kullanarak t+1 duyumunu tahmin eder. [Karşılaştırma kodu](../kit/tahmin.py) öğrenciye bilgi sağlamaz. Başarıyı yorumlamak için ayrı puanlanır.

- **Son gözlem** en son gördüğünü kopyalar.
- **Çoğunluk** son üç gözlemden diğer ikisiyle toplam kosinüs benzerliği en yüksek olanı seçer. Eşitlikte en yenisi kazanır. İlk iki adımda son gözlemi alır. Sıfır vektörle benzerlik sıfır kabul edilir.
- **Üstel ortalama** ilk gözlemden başlar. Sonraki her adımda eski tahminin yarısı ile yeni gözlemin yarısını toplar.

Yöntemler sentetik 15 akışta 26'şar adımla denetlendi. Her önekte alınan sonuç tam akışın aynı kısmıyla birebir eşleşti. Akış sırasını değiştirme, tek başına yeniden çalıştırma, eşit puan ve sıfır vektör denetimleri geçti. 390 adımda medoid sonucu bağımsız hesapla aynı bulundu. Üstel ortalama doğrudan ağırlıklı toplamla mutlak 3 × 10⁻⁷ tolerans içinde eşleşti. Bu denetimler kodun doğruluğuyla ilgilidir.
