# REV9 · Tur sonu kararları

> Tarihsel yöntem notu. Bu sürümün dışında kalan eski deney dosyalarına bağlantılar kaldırıldı. [Güncel deney](../README.md)

Dört uzmanla çalıştım. AVUL görsel okuma, ilk hipokampüs uzmanı belleğe güven, ikinci hipokampüs uzmanı ortak ağırlık ve düzeltme, serbest keşif uzmanı geometrik okuma ve denetim üstlendi. İlişki aktarımı, deney üretimi, karşılaştırmalar, model seçimi ve arşivi ben yönettim. Bütün uzmanlar sırayla çalıştı. Aynı anda en çok üç uzman ve yönetici vardı. İlk iki oturumun 1–6. tur kayıtları arşivde.

Bir oturum üç araştırma turundan oluşuyor. Tasarım ve geçmiş denetimi, geliştirme, ilk çift sınav için dokuz tur ayırdım. Açık kaldığında yeniden tasarım ve yeni bir çift sınav için altı ek tur kullandım. Bu dağılım altı soruyu birbirinden ayırmaya, başarısızlığı yeni veriyle tekrar sınamaya ve aynı ölçümü baştan kurmaya yetti. Bilinmeyen çözümün kaç turda bulunacağını bu verilerden hesaplayamayız.

## Oturum 3 · İlk sınav çifti

| Tur | Ne gördük? | İş dağılımı ve karar |
|---|---|---|
| 7 | 12 eğitim çıktısı ve ilk dosya listesi sabitlendi. Önceki ağın dosya özetleri korundu. | Ben eğitim ve dosya denetimini aldım. Açık gözlemlerin sınırları ve puanlamayı denetledik. Yeni model eklemeden sınava geçtik. |
| 8 | İlk sınav 4/6. Sabit sahnede REV8'e ve dört ayrı yanıtta REV7'ye göre kayıp sınırı aşıldı. | Geliştirmeyi beklettim. Aynı 12 öğrenciyi ve kararları koruyarak teyidi ve kayıtların başka bir işlemde okunmasını başlattım. |
| 9 | Teyit aynı 4/6. İki açığın aynı yönde kaldığı görüldü. | Önceki paketi açıp eğitim ve ölçümleri yineledim. Ek iki oturumu devreye aldım. Çalışan dört bileşenin yöntemlerini korudum. |

## Oturum 4 · Hedefli geliştirme

| Tur | Ne gördük? | İş dağılımı ve karar |
|---|---|---|
| 10 | İlk görsel yöntem değişebilir sahnede iyileşirken sabitte geriledi. Öğrenilmiş güven genelde yararlı olsa da dört ayrı karşılıkta eski seçiciyi koruyamadı. | Ek seçim kuralı belirlendi. AVUL iki zaman okumasını karıştırmayı, ilk hipokampüs uzmanı açık bellekteki desteği tekrar incelemeyi aldı. İkinci hipokampüs uzmanı kör unutmayı, serbest keşif uzmanı sıklık etkisini denetledi. |
| 11 | Dört öğrenci, havuz 4. En zayıf ortalama farka göre görme ve güven için C öndeydi. | İkinci pilotta yöntemi değiştirmedim. AVUL ayrıca karışım paylarını sorular arasında kaydırdı. Sonradan yapılan bu inceleme seçime girmedi. |
| 12 | Sonraki dört öğrenci, havuz 5. Görme için C, güven için B öne geçti. Birleşik karar aynı iki adayı seçti. | En zayıf ortalama payı yüksek kalan adaylar her soru için sabitlendi. Güven adayı C reddedildi. 12 son modelin [dosya özetlerini](tur/12_egit.json) ve ikinci kilidi sınavdan önce kaydettim. |

## Oturum 5 · Yeni sınav ve geri yükleme

| Tur | Ne gördük? | İş dağılımı ve karar |
|---|---|---|
| 13 | Son sınav 5/6. Görme tüm koşulları karşıladı. Güven kolunda dört ayrı yanıta ait farkın alt sınırı −2,843 puan kaldı. | İlk hipokampüs uzmanına son ölçümlerde öğrenci bazında farkların sayımını verdim. Teyit için kod, model ve eşikleri dondurulmuş halde tuttum. |
| 14 | Son teyit 4/6. Sınır −2,000 iken sabit sahnede alt uç −2,018, dört ayrı yanıtta −2,734 puan. | Yuvarlama, havuz birleştirme veya soruya göre model değişikliği yapmadan iki açığı kaydettim. Aynı programın ikinci arşivden tekrarı ve tek durumdan okuma denetimine geçtim. |
| 15 | İki nihai sınavda ortak geçen maddeler 3, 4, 5 ve 6. Dört ayrı yanıtta toplam 180 ek yanlış, 12 öğrencinin tümünde toplam kayıp. | Tekrarlanan sonuçları ve arşivi doğruladım. 15 tur doldu. REV5 korundu. REV9 araştırma kopyasında kaldı. Ders değişmedi. |

## Sınav dışı denetimler

- [İlk anı okurken öğrenilen pay](PAY_SON.md) değişebilir sahnede yararlı görünüyor. Etkinin bir bölümü payların ortalamasından geliyor.
- [Yanlış belleğin düzelmesi](ONAR_SON.md) için yeni gözlemleri doğru bağlama yazmak önemli. Yazımın doğru bilgiyi bozabildiği de ölçüldü.
- Geometrik okuma yalnız aynı yanıtın çok tekrarlandığı sorularda üstünlük sağlamadı. Bazı alt gruplarda önceki yöntem hâlâ iyi.

Bunlar aynı verinin ayrıntılı incelemeleridir. Yeni bir bağımsız doğrulama iddiası taşımaz.

## Açık kalan araştırma sorusu

Dört farklı yanıtta öğrencinin tek bir ipucu için en sık gördüğü karşılık, diğer ipuçlarının doğrularına baskın gelebiliyor mu? Bunu anlamak için sonraki bir deneyde ipuçlarının benzerliği ve karşılık sıklığı ayrı ayrı değiştirilebilir. Öğrencinin soru gelmeden gelecekteki gözlem için yaptığı tahmini kaydetmek, kendiliğinden değişen güven ile sabit bir ortalama arasındaki farkı ölçmeyi sağlar. Bu hipotez henüz sınanmadı. Yeni deneyde bu sınavların verileri seçim için kullanılırsa yeni doğrulama grupları gerekir.
