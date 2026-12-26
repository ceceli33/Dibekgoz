# Dibekgoz · 006B · Ders 4K · T4 pilot sonuçları

Üç ayrı pilot aynı [4J REV2.1](../Ders4J_REV2_1/) öğrencisinin O kolundan 512. güncellemedeki iki kopyayla başladı. 4K-A kazananı 4K-B veya C'ye aktarılmadı. Her deneyin dünyaları farklı. Yalnız deney içindeki eşleştirmelerle karar verin. İki akış aynı kökten geldiği için bağımsız eğitim kökenlerine genelleme yapılamaz. Ana öğrenci değişmedi.

| Deney | Karar ve kanıt | Ölçümler |
|---|---|---|
| [4K-A](A.md) | İhtiyaç payı korununca yalnız normal başlangıçta eğitilen P, susuz dünyada 601 adımdan 716'ya çıktı. Pay kesilince Z 500'de kaldı. Normal oyunda D ile demir kazma %51,0 → %56,5. P %60,4 ile izlemeye değer. | [Akışlar](A_akis.csv) |
| [4K-B](B.md) | Y dört yiyecek konumu temsili denedi ve hepsini geri aldı. Aç başlangıçta ortalamalar Y 729, parçasız DA 680, karışık YK 693, geniş G 742. Üç üstünlük aralığı da sıfırı içeriyor. Demir kazma korundu. | [Akışlar](B_akis.csv) · [Kararlar](B_kararlar.csv) |
| [4K-C](C.md) | Öz yönetim (OZ) bozulmayı fark edip 256 → 128 ve 352 → 224 geri dönüşlerini yaptı. Sonrasında iki akış da bekledi. Aç ve susuz dünyada OZ 634, kısa eğitim 552, uzun eğitim 571 adım. | [Akışlar](C_akis.csv) · [Kararlar](C_kararlar.csv) |

## 4K-C değerlendirme düzeltmesi

İlk rapor 7/7 verdi. Yedi sayısal karşılaştırma eşiği geçti. Altısı performans ve korumaya ilişkin bulgular. Öğrenmeye dönüş sayacı **0/2**. Son performans farkı gerçek olsa da dördüncü satırın neden yorumu desteklenmiyor. Karar günlüğünde geri dönüşten sonra uyanma veya öğrenme yok. İki akışta da ortam değişimi öncesindeki son ölçüm (t2) ile bitişteki yaşam ortalamaları aynı. Yeni koşulda kalıcı öğrenme gösterilmedi. Gelecek sınama uyanma, gerçek güncelleme ve aynı durumdan bekleyen eşe göre yararı ayrı ayrı doğrulamalı.

OZ'nin öğrenme geçişi uzun eğitime göre %47,2 azaldı. İki akış toplamında 4.980.736 öğrenme, 557.056 bekleme ve 3.116.845 öz sınav geçişiyle 8.654.637 geçiş harcandı. Uzun eğitim 9.437.184 geçiş kullandı. Bu kalemlerde tasarruf %8,3. Dış ölçümler hariçtir. Enerji tüketimi ölçülmedi. TUR öğrenme sayısını eşler, öz sınav maliyetini eşlemez. Aç başlangıçta OZ'nin fidan dikme oranı %95,1'den %90,0'a indi.

**4K-D kapalı.** B'de temsilin ve içeriğin katkısı gösterilemedi. C'nin otomatik birleşme işareti yeniden öğrenme kanıtı olarak kullanılamaz. REV2'de geçici temsilin ortak ağırlıklara etkisi de ayrıştırılacak.

## Veriyi denetleme

A, B, C, D ortamları sırasıyla normal, susuz, aç, hem aç hem susuz doğumu belirtir. F üçüncü ders referansı, O512 pilot başlangıcıdır. CSV dosyaları noktalı virgülle ayrılır. Başarı oranları 0–1, yaşam adım cinsindendir. Raporlardaki yuvarlama nedeniyle farkları CSV üzerinden hesaplayın. B ve C kararlarında gerekçeler korunmuştur. A'da özerk karar yoktur.

Bu klasör toplu sonuç arşividir. Özel ağırlıklar, tekil dünyalar, oturumlar ve devam dosyaları yayımlanmadı. Python 3 ile bu klasörde `python denetle.py` komutu dosya bütünlüğünü, akış ortalamalarını ve karar dizilerini denetler. Ham dünyalardan güven aralığı üretmez ve eğitimi yeniden çalıştırmaz.
