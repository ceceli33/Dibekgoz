# AVUL 0.002 · Bağımsız deney denetimi

Denetim, ilk beş adayın kaynak kodunu ve yalnızca denetim için üretilmiş rastgele veriyi kapsıyor. Son sınavların verileri açılmadı. Adayların girdi sınırında gizli kart kimliğine, bozulma etiketine, ikiz koluna, cevaba veya sonraki duyuma erişim görülmedi. Tarihsel görme eğitiminin bir bitlik geri bildirim içerdiği plan belgesinde belirtildi. Deneyci, A ve B kartlarının yeni çizimlerini yalnızca iki seçenekli dış okumada kullanıyor.

## Tekrar koşulları ve sonuçlar

Denetim betiği denetim_test.py, 317218 tohumuyla 4.096 yapay ikiz çift üretti. Bütün ikizlerde geçmiş ve ilk şaşırtıcı gözlem eşleşti. İki ek gözlemde bozulma yoksa doğru kol kartı kaldı. Bozulma varsa ikisi de A ve B'den farklı, aynı kartı gördü. Görünen akış ve iki değerlendirme referansı içinde çizim biçimi tekrarlanmadı. Son görüntü 899 çiftte, iki ek görüntü birlikte 243 çiftte aynıydı. Ortogonal yapay temsil ve son gözlem kopyasıyla bütün kol puanları el hesabıyla birebir eşleşti.

Üç kanal, kısa iz, geri çağırma, güven ve serbest keşif adayları ayrı rastgele dizilerde eğitildi. Ayrıca son kart, son üç kartın medoidi ve üstel ortalama sınandı. Her yöntemde 24 olası önekte gelecekten bağımsızlık, 15 akışın sıradan bağımsızlığı, tek tek çalışma, aynı başlangıçtan tekrar ve öğrenilmiş parametrelerin korunması denetlendi. En büyük mutlak fark 8,94 × 10⁻⁸ oldu. Bu testler yöntemlerin sınav başarısını ölçmez.

## Sonucun yorumu

- İki ek görüntü de aynıysa girdiler iki kol için özdeştir. Bu çiftlerde dengeli isabetin üst sınırı %50'dir. Sıralamada eşit sonuç yarım puandır. Bu örnekler çıkarılmamalıdır.
- Yeni ağın ayırt etme becerisi, görme çekirdeğinin iki alternatif arasındaki dış okumasıyla ölçülür. Birinci ve ikinci hedefe ulaşılsa bile son kart ve yüksek başarı sağlayan basit yöntemlerle olan fark ayrı verilmelidir.
- Eşik eşitliğinde her kol için 7.680 olayın 6.144'ü yeterlidir. Ondalık yuvarlama sınırda karar vermemelidir.
- Önceki altı geçiş koşulunun kontrolü, korunan ağın ayrı tekrarına aittir. Yeni kolu aynı sinir ağına entegre etmenin etkisini tek başına göstermez.
