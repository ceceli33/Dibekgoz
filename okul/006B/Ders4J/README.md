# Dibekgoz 006B · Ders 4J

**Keşif pilotu, henüz T4 sonucu yok.** Amaç eski kararları tekrar çalışmanın, ihtiyaç payı alan öğrencinin normal oyundaki yaşam kaybını azaltıp azaltmadığını ölçmek. 4I'nin doğrulama koşusu açılmadı. Kaynak üçüncü ders öğrencisidir. Her kol bağımsız kopyada başlar. 4I'nin en iyi kopyasını seçerek devam etmiyoruz.

## Neden iki eğitim süresini izliyoruz?

4I'nin eşli pilot kayıtlarından H eksi donmuş F ortalamaları. Her ortamda 128 dünya ve iki akış var. Bunlar 4J için geçmiş gözlemlerdir.

| Güncelleme | Normal yaşam, adım | Normal ödül | Susuzlukta yaşam, adım | Toparlanma, yüzde puan |
|---:|---:|---:|---:|---:|
| 8 | −17,8 | −0,243 | +34,2 | +5,47 |
| 16 | −60,6 | −0,430 | +18,0 | +1,56 |
| 32 | −10,8 | +0,076 | +41,1 | +3,91 |
| 64 | −40,2 | −0,207 | +8,3 | −0,78 |

32. güncelleme ilginç bir ara nokta. Sonuçları gördükten sonra seçildiği için onu bağımsız kanıt olarak kullanma. 4J'de esas karşılaştırma 64. güncellemede yapılır. 8, 16 ve 32 keşif içindir. 32 ve 64'te H ile HK'yi aynı süre içinde karşılaştır. H tek başına daha erken aynı düzeye ulaşıyorsa tekrarın ek maliyetini ayrıca değerlendir.

## Kollar ve karar

F donmuş kaynak, N normal oyunda PPO, P su 3 ile başlayan oyunda PPO, Y sabit yaşam payı. H yalnız ihtiyaç payı, K yalnız eski karar tekrarı, HK her ikisi. K ve HK aynı akışta aynı 96 eski kararı kullanır. Önceki dağılımı koruyan kaybın katsayısı 0,05. H ve HK'de geçiş başına en düşük ihtiyaç düzeyinin 9'a oranının 0,02 katı eğitime eklenir. Ölçümde yalnız oyun ödülü kullanılır.

- Birincil soru normal yaşamda HK−H farkının iki akışta da pozitif olmasıdır. Susuzlukta HK−H ortalaması yaşamda en az −20 adım ve toparlanmada en az −3 puan olmalıdır.
- HK−F ortalaması normal ödülde en az −0,20, iki ortamda yaşamda en az −20 adım olmalıdır. Bu koşulların tümünün karşılanması yalnızca takip için olumlu yön sayılır.
- (HK−H)−(K−P) eski karar tekrarının ihtiyaç sinyali varken ve yokken etkilerini karşılaştırır. Toparlanma oranında ham farkı yüzde puana çevirmek için 100 ile çarp. İki akışla üstünlük, sinerji veya kalıcı öğrenme ilan etme. Ana öğrenciye otomatik geçiş yok.

## Çalıştırma

[Colab'da aç](https://colab.research.google.com/github/ceceli33/Dibekgoz/blob/main/okul/006B/Ders4J/Dibekgoz_006B_Ders4J_T4.ipynb) · T4 GPU, tek hücre. Aynı Drive hesabında önceki derslere ait kaynak ve 4H kayıtları gerekir. E ile yeni sonuçlar MyDrive/Dibekgoz/006B/Ders4J/ altında tutulur. H Drive'a yazmadan yerel ZIP oluşturur. 4I klasörüne yazılmaz. Aynı koşuyu eşzamanlı açma.

Bu dizinde `python3 test_4J.py` komutu NumPy ile planı, karar eşiklerini, defter eşliğini ve E/H seçimini denetler. Eğitim, JAX ve GPU çalışması bu testin kapsamı dışındadır.
