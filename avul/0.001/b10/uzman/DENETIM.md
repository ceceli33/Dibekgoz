# REV10 · Bağımsız akış denetimi

Yalnızca kod ve yapay diziler kullanıldı. Çizim havuzları ve deney sonuçları açılmadı. Denetim, akışın zaman sırasına ve karar hesabına odaklanıyor.

## Zaman sırası ve puanlama

- İlk duyum başlangıç belleğini kuruyor. Sonrasında t anında yalnızca o ana kadar görülen duyumlar kullanılıyor. Eğitimde hedef t+1 anındaki gözlem. Sınavda gizli değişim ve bozulma işaretleri, dış değerlendirmedeki grupları oluşturuyor.
- Gelecek duyumları 24 ayrı noktadan itibaren değiştirmek, önceki bellekleri ve üç ağırlık modelinin önceki kararlarını değiştirmedi. Akışların sırasını ters çevirmek de öğrenci çıktısını etkilemedi.
- Rastgele tablo ve eğitilmemiş ağırlıklarla 640 akışın 20 karar anını, her defasında sadece o ana kadarki gözlemleri vererek yeniden puanladım. Dört ortalama kosinüs sonucunda en büyük mutlak fark 2,61 × 10⁻¹⁰ altındaydı. Değişim ve bozulma sayıları eşleşti. Eşit skorlara yarım puan veren AUC hesabı ikililerin doğrudan sayımıyla doğrulandı.
- Ana seçimin kodunda eski adayın eşitlik önceliği aday listesinde ilk sıradan geliyor. Nihai karşılaştırmalar başlangıç bazında eşleştiriliyor. Yeni adayın yorumu, önceki altı geçiş koşulundan ayrı tutuluyor. Bu kapsamda doğrudan yönlendirme, gelecek sızıntısı veya puanlama hatası saptamadım.

## Yorum sınırları

Dört hız önceden seçilmiş. Model bunları hangi oranlarda karıştıracağını öğreniyor. Kollar karıştırılmadan önce ayrı ayrı normalize edildiği için ağırlıklı ortalama hız, son duyumun son tahmine katkısını doğrudan ölçmüyor. Havuzlanmış AUC, değişim oranları farklı dizilerin arasındaki ayrımdan da yararlanabilir. Hata izlerinin kaldırıldığı modelde anlık benzerlikler ve geçmiş belleği hâlâ bulunuyor. Böyle bir karşılaştırma, geçmiş hata özetlerini ayrıca sağlamanın katkısını ölçüyor.

Denetimi yeniden çalıştırmak için proje kökünde `OPENBLAS_NUM_THREADS=1 python -B b10/uzman/akis_denetim.py` komutu yeterli.
