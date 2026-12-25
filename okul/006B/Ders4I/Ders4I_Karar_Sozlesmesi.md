# Dibekgoz 006B · Ders 4I · Karar sözleşmesi

Sonuç görülmeden yazıldı. Kurallar kodun içindedir ve deney kimliğine girer. Koşu, ilk eğitimden önce `yapilandirma.json` dosyasını yazar.

| Kip | Deney kimliği |
|---|---|
| pilot | 7391fc71a7e8 |
| doğrulama | aef8701f6707 |

## Pilot

**Pilot hüküm vermez.** Doğrulama yalnız şu iki koşul birlikte sağlanırsa önerilir:

- 64. güncellemede B yaşamı iki akışta da H > P,
- A ödülünde H − F ortalaması en az −0,5.

Aday H'dir ve pilot sonucuna göre değiştirilmez. Kısa koşuda sinyal çıkmaması imkânsızlık demek değildir.

## Doğrulamanın dört iddiası

Her iddia iki taraflı %98,75 aralıkla sınanır (dört iddiaya Bonferroni). Bootstrap alt sınırı, t alt sınırı ve her akış çıkarıldığında kalan ortalama birlikte marjın üstünde olmalıdır.

| İddia | Koşul |
|---|---|
| UYUM | B'de 128 geçişte toparlanma: H − F alt sınırı > 0 ve ortalama ≥ +3 puan |
| KORUMA | A ödülü H − F > −0,20; A yaşamı > −20 adım; B yaşamı > −20 adım |
| AZ KAYIP | B yaşamı H − P > 0 |
| İÇERİK | B yaşamı H − Y > 0 |

**Zarar:** A veya B'de H − F yaşam farkının %95 üst sınırı (bootstrap veya t) −20'nin altındaysa. Uyarı çıkmaması koruma kanıtı değildir.

## Hükümler

| Hüküm | Koşul |
|---|---|
| ZARAR UYARISI | zarar koşulu; diğerlerinden önce gelir |
| İHTİYACINI DAHA İYİ YÖNETMEYİ ÖĞRENDİ | UYUM ve KORUMA |
| YENİ UYUM VAR, KORUMA GÖSTERİLEMEDİ | yalnız UYUM |
| YALNIZ DAHA AZ KAYBETTİ | AZ KAYIP var, UYUM yok |
| KORUDU, YENİ UYUM GÖSTERİLEMEDİ | KORUMA var, UYUM ve AZ KAYIP yok |
| BELİRSİZ | diğer hepsi |

Son denetim sorusunun yanıtı buradadır. "Öğrendi" demek için donmuş F'yi, "daha az kaybetti" demek için P'yi geçmek gerekir. İkisi ayrı satırdır. İÇERİK sağlanmazsa kazanç ihtiyaca bağlı paya yazılamaz; sabit yaşam payı kadar basit bir açıklama yeterlidir.

Talimattaki eşikleri değiştirmedim. Eklediklerim: B yaşamı için ayrı AZ KAYIP iddiası, Y'ye karşı İÇERİK iddiası ve tek akış çıkarma koşulu.

## Tanı kuralı (4H kopyaları, eğitim yok)

- **Güçlenir:** P kopyaları B'de F'den kısa yaşarken indirimli oyun getirisi F'den düşük değilse.
- **Çürür:** P'nin indirimli getirisi dört akışın dördünde ve dünya %95 aralığında F'den düşükse.
- **Belirsiz:** diğer durumlar.

## Deneyi geçersiz kılan sonuçlar

- H, B'de P'den uzun yaşamazsa: ihtiyaç payı açıklaması desteklenmez.
- H, Y'den ayrılmazsa: ihtiyaç içeriği değil, genel yaşama teşviki yeterlidir.
- N de P kadar kısalırsa: sorun B koşulu değil, eğitimin sürmesidir.

## Ölçüm kuralları

- Değerlendirmede yalnız oyunun kendi ödülü vardır.
- D = 1 ≤ icme_oyun ≤ 128. R = 1 ≤ top_ilk ≤ 128. Geç = top_ilk > 128. Hiç = −1.
- Paydada bütün dünyalar vardır; ilk içişi olmayanlar çıkarılmaz.
- A'da hem oyunun içme kaydı hem fiziki su artışı yazılır.
- F'de en az %80 olup kolda en az 5 puan düşen beceriler ayrıca işaretlenir.
- Aralıklar önce akışları, sonra içlerindeki eşli dünyaları örnekler. Akış akış farklar ayrıca verilir.
- Bütün akışlar aynı öğrenciden başlar; bağımsız kökenler değildir.
- Doğrulama dünyaları ve anahtarları pilottan ayrıdır. Doğrulama bir kez açılır.

Hiçbir sonuçta ana öğrenciye aktarım yoktur. 4H'nin kararı değişmez.
