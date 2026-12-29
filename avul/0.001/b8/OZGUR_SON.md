# REV8 • Hangi kayıtlar kaybedildi?

> Tarihsel yöntem notu. Bu sürümün dışında kalan eski deney dosyalarına bağlantılar kaldırıldı. [Güncel deney](../README.md)

**Dört ayrı karşılıkta eski başarı korunmadı. İki karşılık paylaşılınca belirgin bir kazanım oldu.** Her iki değişimin de en büyük kısmı, hangi kayıtların seçildiğiyle ilişkili. Kayıt sayısını serbest bırakmak bu iki koşulda tek başına doğruluğu artırmadı.

Bu inceleme ana sınama sonrasında yapıldı. Ön kayıt ve ağlar değişmedi. Sayım betiği 12 başlangıçta 12 koşulun bütün seçim maskelerini yeniden hesapladı. 13.824 bölümde kayıt sayıları, hedefler ve sekiz yöntemin doğrulukları kaydedilmiş sonuçlarla uyuştu. Aşağıdaki ek çözümlemede gizli kimlikler yalnızca seçimden sonra sayımda kullanıldı.

## Okuyucuyu ve seçimi ayrı değiştirdiğimizde

Her satırda 1.152 bölüm ve 4.608 soru var. Sayılar doğru yanıt adedini gösteriyor. İlk iki sütunda aynı eski kayıtlar okunuyor. Son üçünde aynı yeni okuyucu çalışıyor.

| Dört bağlamlı ipucu | REV7 | Eski seçim, yeni okuyucu | Yeni seçim, sabit dört | Yeni seçim, serbest |
|---|---:|---:|---:|---:|
| 140 • Dört ayrı karşılık | 4.066 | 4.115 | 3.619 | 3.546 |
| 141 • İki ortak karşılık | 2.732 | 2.769 | 3.751 | 3.695 |

Eski kayıtlar korununca yeni okuyucu sırasıyla 49 ve 37 doğru ekledi. Dört kayıt sınırında seçiciyi değiştirmek ilk durumda 496 doğru kaybettirdi, ikinci durumda 982 doğru kazandırdı. Serbest sayı bu iki sonuca göre 73 ve 56 doğru kaybettirdi. Ters denetimde yeni serbest kayıtları eski okuyucuya vermek 3.464 ve 3.668 doğru getirdi. Bu ayrıştırma değişikliklerin uygulama sırasına bağlıdır.

## Hafızada gerçekte ne vardı?

İpucu kapsamı, aynı ipucundan en az bir kayıt bulunan soru sayısıdır. Doğru çift kapsamı için o kaydın karşılığı da doğru olmalıdır. Yanlış kayıt oranı ise tutulan kayıtlar üzerinden hesaplanır.

| Koşul ve seçici | İpucu kapsamı / 4.608 | Doğru çift kapsamı / 4.608 | Yanlış kayıt / seçilen |
|---|---:|---:|---:|
| 140 eski | 4.423 | 4.226 | 327 / 4.608 |
| 140 yeni sabit | 4.269 | 3.753 | 754 / 4.608 |
| 140 yeni serbest | 4.235 | 3.798 | 950 / 5.054 |
| 141 eski | 3.748 | 2.628 | 1.473 / 4.608 |
| 141 yeni sabit | 4.290 | 3.750 | 759 / 4.608 |
| 141 yeni serbest | 4.241 | 3.782 | 960 / 4.963 |

- **140** • Eski doğruyu yeni serbest modelin kaçırdığı 668 sorunun 426’sında doğru çift yeni bellekte yoktu. Ters yönde 148 soru kazanıldı. Net kayıp 520 doğru ve 11,28 yüzde puanı. Daha çok kayıt tutulmasına rağmen doğru çift kapsamı geriledi.
- **141** • Yeni serbest modelin kazandığı 1.187 sorunun 1.003’ünde eski bellekte doğru çift yoktu. Ters yönde 224 soru kaybedildi. Net artış 963 doğru ve 20,90 yüzde puanı. Eski bellekte gereken sonuç tek başına 4.604 soruda zaten vardı. Sorun çoğunlukla sonucun doğru ipucuyla birlikte korunmasıydı.

Doğru çiftin bulunması doğru yanıtı garanti etmiyor. Karışan kayıtlar okuyucuyu yanıltabiliyor. İki koşul farklı bölümlerden oluşuyor. Eski modelin birebir eşleşmelerde uzmanlaşmış olması sonuçlarla uyumlu bir olasılık. Eğitim dağılımı ve seçim mimarisi ayrı ayrı değiştirilmediğinden bu açıklama kanıtlanmış sayılmaz.

## Seçim adedi

| Tutulan kayıt | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Tüm bölümler | 227 | 3.534 | 1.301 | 2.427 | 2.099 | 2.224 | 1.227 | 503 | 206 | 61 | 12 | 3 |
| 140 | 7 | 40 | 147 | 487 | 309 | 113 | 37 | 12 | 0 | 0 | 0 | 0 |
| 141 | 3 | 44 | 151 | 523 | 305 | 93 | 20 | 13 | 0 | 0 | 0 | 0 |

İki, dört ve altı ipucunda bölüm başına ortalama 2,185, 4,503 ve 6,331 kayıt seçildi. 140 ve 141 ortalamaları 4,387 ve 4,308. Adet değişiyor, ancak eski başarıyı koruma koşulu sağlanmadı. Bu ek sayımlar genel maliyet sınavının yerine geçmez.

Proje kökünden yeniden sayım için `python -B b8/sonra/sec_say.py b8/kayit` çalıştırılabilir.
