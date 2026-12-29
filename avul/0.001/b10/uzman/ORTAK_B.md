# REV10 B · Tek bir ilişki değiştiğinde ne kadar güncellemeli?

[Birinci aday](ORTAK.md) başka ipuçlarının tutarlılığından yazılacak ilişki için güven kestiriyordu. İlk geliştirmede doğru başlayanların %96,51’i korundu. Yanlışı düzeltme %77,26’da kaldı. REV9 B karşılaştırması sırasıyla %93,72 ve %84,72 verdi. Bir ipucu değişirken diğerlerinin aynı kalması, güncellemeyi gereğinden fazla bastırabilir. Bu olası açıklamayı araştırmak için [ikinci adayda](../kod/ortak10b.py) iki gözlenebilir bilgi kullanılıyor.

1. Eski tahmin, **aynı ipucuyla** gelen yeni duyumla uyuşuyor mu?
2. **Yakın ipuçlarının** şu anki karşılıkları birbirini destekliyor mu?

## Yazımın hesabı

X seçilmiş ipuçlarının bağlamla birleşen gizli etkinlikleri, Y birlikte görülen karşılıklar, W önceki ortak matris. Her i kaydında eski tahmin pᵢ = XᵢW. Güncel karşılık yᵢ, ağın gördüğü birim etkinlik. Bu gözlem bozuk da olabilir.

Önceki tahminin enerjisi aᵢ = ‖pᵢ‖². Yeni gözlemin eski tahminle aynı yönü destekleyen katkısı bᵢ = 2 max(0, ⟨pᵢ, yᵢ⟩). Eski tahminden çıkarılacak oran

\[
r_i=\frac{1+a_i}{1+2a_i+b_i}.
\]

Bir gözlem kendi eski tahminiyle uyumluysa eski katkının daha büyük payı korunur. Diğer ipuçlarının ne kadar doğru tahmin edildiği bu orana girmez. Eski tahmin güçlendikçe yeni gözlemin tek başına etkisi sınırlanır. Katsayı gerçek güven olasılığı değildir.

Aynı anda görülen diğer karşılıkların etkisinde G = XXᵀ ve kᵢⱼ = max(0, Gᵢⱼ)⁴ kullanılır. Her gözlemin kendi karşılığı da hesapta yer alır. Yerel saçılım dᵢ, 1 − ⟨yᵢ, yⱼ⟩ değerlerinin kᵢⱼ ile ağırlıklı ortalamasıdır. Komşu ipuçlarının karşılıkları uyuşmadığında yazmanın bedeli artar. Tek başına kalan bir gözlemde tutarsızlık ölçülemez. Bu durumda temel düzenleme kullanılır.

\[
E_i=y_i-r_ip_i,\qquad
W'=W+X^T\left[G+\operatorname{diag}(0{,}55(1+d_i))\right]^{-1}E.
\]

Sonuç REV9 B’deki aynı iki düşük dereceli çarpanla, tek 7.776 baytlık durumda tutulur. Her duyum 28 bayt olarak kalır. Sabit görme çekirdeği, kod ve çalışma belleği bu sayının dışındadır. Eski örnekler, bölüm kimlikleri, gizli cevap, düzeltilecek ipucu işareti, özel durum listesi veya zaman sayacı bulunmaz. Formülün yapısı ve yakınlık kuvveti tasarım seçimidir. Her yazımda katsayılar görülen veriden hesaplanır. Ayrı bir güven ağının eğitildiği ileri sürülmez.

## Geliştirme sınırı

İlk taslak daha geniş komşuluk ve daha yavaş zayıflayan eski bilgi kullanıyordu. Eski eğitim paketlerindeki değişken koşulda sonraki gürültülü duyuma ortalama kosinüs benzerliği 0,6874 verdi. Son biçimde komşuluk daraltıldı ve eski etki daha sınırlı tutuldu. Her ikisi birlikte değişti. Etkiyi bir tanesine bağlayamayız.

[İlk adayın eğitim kontrolüyle](ORTAK.md) aynı altı başlangıç, 120 akış ve beş karşılaşmanın 2–5. adımlarında ortalama benzerlik aşağıdaki gibiydi.

| Eski eğitim verisi | REV9 B | REV10 ilk aday | REV10 B |
|---|---:|---:|---:|
| Sabit | 0,7311 | 0,7304 | 0,7307 |
| Değişken | 0,6947 | 0,6863 | 0,6937 |

Bu veride ikinci aday önceki farkı küçülttü. REV9 B’yi aşmadı. Tasarımda kullanılmış eğitim değerleri yeni sınavın sonucunu göstermez. 130 yapay akışta dört ardışık yazım, kayıt ve akış sırasını değiştirme, kapalı yerlere geçersiz değer koyma, 0–12 maske, tek sorgu, sıfırlama ve yeniden yükleme testleri geçti. Ek 60 yapay grupta aynı ipucunun üç aynı karşılığından sadece birini tersine çevirince onun yazım bedeli arttı. Diğer kayıtların kendi eski tahminlerinden çıkarılan oranlar sabit kaldı. Birden çok tutarlı ama yanlış gözlem bu mekanizmayı hâlâ yanıltabilir.
