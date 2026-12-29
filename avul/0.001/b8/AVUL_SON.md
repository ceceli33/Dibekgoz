# REV8 · Hangi bakış işe yaradı?

> Tarihsel yöntem notu. Bu sürümün dışında kalan eski deney dosyalarına bağlantılar kaldırıldı. [Güncel deney](../README.md)

**Öğrenci sabit bir nesneyi yeniden incelemeyi öğrendi. Nesne gerçekten değişebildiğinde ilk hâli koruma sınavını geçemedi.** Kayıtlı sonuçlar 12 öğrencinin ortalamasıdır. Puanlama ve önceden belirlenen koşullar korundu. Bu incelemede yeniden eğitim veya sınavla ayar yapılmadı.

## Tek nesne

55.296 yapay bölümde 16 olası kimliği ayıran dış puanlayıcının doğruluğu ilk görüntüde %76,36, öğrencinin seçtiği ortalama 3,16 görüntüde %96,34 oldu. Aynı sayıları farklı bölümlere kaydırınca toplam bütçe değişmeden doğruluk %80,20’ye düştü. Demek ki hangi bölüme ek bakış ayrıldığı önemli. Öğrenci ilk bakışta hiç durmadı, %52,79 oranında ikinci bakışta durdu ve %6,20 oranında yedi bakış sınırına ulaştı.

Yedi sabit bakış %97,11 ile daha yüksek doğruluğa ulaştı. Gelecekteki iki görüntüyü tahmin etme kaybına her ek bakış için 0,015 eklediğimizde öğrenci 0,31879 maliyetle en iyi sabit süreden 0,03361 ve kaydırılmış sürelerden 0,05881 daha düşük maliyet elde etti. Bu üstünlük seçtiğimiz maliyet tarifesine bağlıdır.

## Risk puanını nasıl okumalı?

Üçüncü bakışta tüm bölümleri aynı noktada ölçtük. Yanlış ve doğru tanınan iki örneği karşılaştırınca yanlış olanın daha yüksek risk aldığı çiftlerin oranı, eşitliklere yarım puanla, %95,90 oldu (AUC 0,959). Bu sonuç riskin sıralama gücünü ölçüyor. Puanın birimi beklenen kosinüs kaybıdır. 0,35 puan, %35 yanılma olasılığı anlamına gelmez.

| Çekim başına bozulma | Ortalama bakış | AUC | Tahmin edilen kayıp | Sonraki altı çekimde ölçülen kayıp |
|---|---:|---:|---:|---:|
| %0 | 2,17 | Tanımsız | 0,205 | 0,026 |
| %25 | 3,13 | 0,956 | 0,351 | 0,349 |
| %45 | 4,19 | 0,904 | 0,481 | 0,627 |

Temiz grupta üçüncü bakışta yanlış yoktu. Kayıttaki 0,5 yalnızca boş değer için ayrılmıştır. Ortalama karesel hata, herkese aynı ortalamayı vermenin 0,11387 değerinden 0,06370’e indi. Buna rağmen temiz grupta kayıp fazla, zor grupta eksik tahmin edildi. Genel ortalamaların yakınlığı bu iki sapmayı gizliyor.

## Yedi kartlı şekil panoları

Her sahnede aynı 9.216 soru soruldu. Öğrenci ilk anda gördüğünü hatırlamalıydı. Değişebilir sahnede her kart ikinci çekimden itibaren her ek bakışta %10 olasılıkla bir kez kalıcı değişebilir. Bu grubun içinde hiç değişmeyen kartlar da var.

| Sahne | Bakış sayısını seçen | Paket / soru | Eski okuyucu V | Yeni okuyucu A |
|---|---|---:|---:|---:|
| Sabit | Eski V | 20,36 | %72,96 | %73,39 |
| Sabit | Yeni A | 22,02 | %82,00 | %88,27 |
| Değişebilir | Eski V | 20,69 | %58,17 | %54,55 |
| Değişebilir | Yeni A | 23,46 | %61,02 | %55,79 |

Aynı satırdaki iki okuyucu birebir aynı 28 baytlık gözlemleri ve aynı donmuş görsel ağı kullanır. Fark gözlemleri nasıl ağırlıklandırdıklarıdır. Satırlar arasında hem bakış dağılımı hem toplam bütçe değişir. Eski seçicinin üst sınırı 21, yenisininki 49 pakettir.

- **Sabit sahnede** eski okuyucuyu tutup yeni bakış seçimine geçince +9,04 yüzde puan, aynı paketlerde yeni okuyucuya geçince ilave +6,27 puan geldi.
- **Değişebilir sahnede** ilk adım +2,85 puan kazandırdı. Aynı paketlerde yeni okuyucu 626 yanlışı düzeltirken 1.108 doğruyu bozdu. Net fark −5,23 puan oldu. Eski bakış sayılarında da yeni okuyucu −3,62 puan geride kaldı.

Yeni sistemin eski sisteme göre toplam farkı sabitte +15,31, değişebilir sahnede −2,38 puandı. İkinci fark için 12 öğrenci üzerinden 10.000 kez yeniden örnekleme ile hesaplanan %95 aralık −3,27 ile −1,28 puan arasındaydı. Alt uç, koruma için belirlenen −2 puanın altında kaldı. Sonraki görüntüler birbirini desteklediğinde ilk hâli bastırmaları olası bir açıklama. Bu tablo tek tek hangi kartın değiştiğini saptama oranını ölçmüyor. Değişim anı ile geçici algı hatasını ayırma becerisi için ayrıca doğrudan ölçüm gerekir.
