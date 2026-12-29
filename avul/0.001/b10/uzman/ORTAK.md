# REV10 · Yenilenecek bilginin ne kadarı korunmalı?

[REV9 ek kontrolünde](../../b9/ONAR_SON.md) aynı bağlama iki yeni gözlem grubu vermek 9.215 eski yanlıştan 7.900’ünü düzeltti. Doğru başlayan kontrol kopyalarında da 535 kayıp vardı. Yenileme yapılmadığında 30 doğru kayboluyordu. Bu yüzden güncellemeyi hızlandırmak tek başına yeterli bir ölçüt değil.

## Önerilen değişiklik

[REV9 B](../../b9/uzman/ORTAK_B.md) eski tahminin sabit bir bölümünü her güncellemede çıkardı. [Yeni aday](../kod/ortak10.py) her kayıt için aynı gruptaki **diğer seçilmiş gözlemleri** eski ağırlıklarla tahmin ediyor. Önceki tahminler bunlarla uyuşuyorsa eski tahminin daha büyük bölümünü tutabiliyor. Kayıtlar kullanılmadan önce görünmeyen yerlere sıfır konuyor. Bir görüntünün kapalı kısmı, doğru şık, bozulma bilgisi, evre veya bölüm numarası yazıma katılmıyor.

Açık j kaydında tahmin pⱼ, onunla birlikte gerçekten görülen karşılık yⱼ olsun. İkincisi de gürültülü olabilir. Her i için diğer açık kayıtlarda eski tahminin ortalama kare hata büyüklüğü dᵢ hesaplanıyor. Aşağıdaki tek değişkenli düzenlemeli regresyon çözülüyor.

\[
t_i=\operatorname{clip}_{[0,1]}\frac{\sum_{j\ne i}p_j^\mathsf{T}y_j}
{\sum_{j\ne i}\lVert p_j\rVert^2+d_i}.
\]

Kanıt yoksa sıfır katsayılı başlangıç kullanılır. i kaydının kendi karşılığı bu katsayıyı doğrudan etkilemez. Eski seçici 12 çiftin tümünü birlikte gözden geçirdiğinden bu hesap, seçim düzeninden bağımsız bir sınav değildir. Bu yalnızca model içindeki güncelleme katsayısıdır. Kayıt başına gerçek doğru olasılığı sayılmaz.

Ağın gördüğü birleşik özellikler X, gözlenen yönler Y, ortak matris W. Yalnızca açık satırlarda pᵢ = XᵢW ve Eᵢ = yᵢ − (1 − tᵢ)pᵢ alınır. Güncelleme W + Xᵀ(XXᵀ + 0,55I)⁻¹E olur. Eğitim girdisi olarak sonraki soru gerekmez. Katsayılar her yeni yazımda gözlemlerden öğrenilir. Bu katsayıların hesaplanma biçimi, düzenleme ve öznitelik dönüşümü tasarım kararlarıdır.

## Alan ve çalışma sınırı

- Tek dönüşüm iki düşük dereceli çarpanla saklanır. 608 × 12 ve 32 × 12 adet işaretli 8 bit değer ile 24 Float32 ölçek, toplam **7.776 bayt**. Önceki bölümden örnek listesi, cevap tablosu, işlem sayacı veya ayrı bir güven belleği tutulmaz.
- Her duyum 28 bayt olarak kalır. Önceden kullanılan görsel kodlayıcı değişmez. Sabit tohumdan üretilen izdüşüm ve geçici tam matrisin her biri 155.648 bayt tutar. Hesaplama belleği kalıcı alan hesabına dahil değildir.
- Görsel bağlam ipucu olarak verilir. İlişkilerin farklı bağlamlarda da kendiliğinden ayrışması veya kalıcı alanın ham veriden küçük olması garanti edilmez.

## Ön denetim

Yapay veride 130 akış, dört ardışık yazım, 0–12 açık kayıt, kapalı verilere geçersiz değer koyma, akış ve kayıt sırası, tek başına sorgu, sıfırlama ve bayttan yükleme geçti. Ayrı olarak 64 yapay grupta her bir gözlemin karşılığını değiştirince o gözlemin kendi katsayısı sabit kaldı.

Eski eğitim paketleriyle 6 başlangıç, 120’şer akış, 5 ipucu ve 5 karşılaşma kuruldu. Her grupta 12 ipucu rastgele çekildi. Bozulma olasılığı akışa göre 0 ile 0,40 arasındaydı. Bir düzende eşleşme sabitti. Diğerinde her karşılaşmada ipucu başına değişim olasılığı 0 ile 0,25 arasında çekildi. Tahminleri daha sonra gelen gürültülü gözlemle karşılaştırdık.

| Sonraki gözleme ortalama kosinüs benzerliği | REV9 B | REV10 adayı |
|---|---:|---:|
| Sabit, 2–5. karşılaşmalar | 0,7311 | 0,7304 |
| Sabit, yalnız son karşılaşma | 0,7471 | 0,7491 |
| Değişken, 2–5. karşılaşmalar | 0,6947 | 0,6863 |
| Değişken, yalnız son karşılaşma | 0,6952 | 0,6858 |

Değişken akışta altı başlangıçta da ortalama benzerlik düştü. Bir grup diğer ilişkilerde tutarlıyken tek ilişki gerçekten değiştiğinde, grup üzerinden kestirilen güven o değişikliği geciktirebilir. İlk denetim genel üstünlük göstermedi. Bunlar kapalı sınavdaki düzeltme ve koruma oranlarından ayrı geliştirme gözlemleridir.
