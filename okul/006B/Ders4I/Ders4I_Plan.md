# Dibekgoz 006B · Ders 4I · Plan

## Soru

Su bulup içebilen öğrenci, su 3 ile başlayan bölümlerde öğrenirken neden kısa yaşıyor? Bunu düzelten en küçük değişiklik nedir?

## Tek ilk deney

Aynı öğrenciden dört kopya, aynı bütçeyle eğitilir. Aralarında tek tek fark vardır.

| Kol | Başlangıç suyu | Eğitime eklenen | Neyi ayırır |
|---|---|---|---|
| F | – | eğitim yok | sabit referans |
| N | 9 | yok | eğitimin sürmesi mi, B koşulu mu? |
| P | 3 | yok | olağan PPO |
| Y | 3 | geçiş başına sabit yaşam payı | ek ödülün büyüklüğü ve yaşama teşviki |
| **H** | 3 | geçiş başına 0,02 · w(s′) | **ihtiyaç durumunun kendisi** |

w = en düşük ihtiyaç / 9 (can, besin, su, enerji). Ölümde sıfırdır. Y'nin payı, F'nin B'deki ortalama w'siyle ölçeklenir; değer eğitimden önce ayrı dünyalarda ölçülür.

### Payın kaynağı

Φ = 2·w alınırsa ham ihtiyaç farkı ikiye ayrılır:

Φ(s′) − Φ(s) = [γΦ(s′) − Φ(s)] + (1 − γ)Φ(s′)

İlk parça hedefi değiştirmez. Değiştiren ikinci parçadır: 0,02·w(s′). Yalnız onu ekliyorum. İndirimli toplamı en çok 2'dir. İçme sayısına, yere, yola veya eyleme ödül verilmez. Pay, öğrencinin zaten gördüğü ihtiyaç değerlerinden hesaplanır. Değerlendirmede kapalıdır.

Sahte kazanç testleri: suyu düşürüp yükseltme döngüsü ihtiyaçları dolu tutmaktan az kazandırır, tavanda içmek ek pay getirmez, ölmek payı keser. En kötü ihtiyaç başka bir şeyse yalnız su içmek de kazandırmaz. İhtiyaçları dolu tutup beklemek ise pay getirir. Bunun bedeli başarımlardan kaçmak olabilir. A ödülündeki koruma sınırı bunu yakalamak içindir.

### Neden önce bu?

Dört kolun her çifti bir açıklamayı eler. Hafıza kolları P'nin neden kötüleştiğini söylemez. Tekrar ve kademe kolları ise hedef yanlışsa aynı yanlış hedefe başka hızla gider.

## Sıra

1. **Ön kontrol.** Kaynak özetleri, 160 kayıt, 3. ders dünyalarının yeniden üretimi, içme fiziği, çekirdek sınamaları, süre tahmini.
2. **Eğitimsiz teşhis.** 4H'nin P ve K kopyaları yeni dünyalarda ölçülür; indirimli getiri ilk kez kaydedilir. Sonra ilk içişten itibaren dallanma yapılır.
3. **Pilot.** 2 akış, 64 güncelleme; 8, 16, 32 ve 64'te ölçüm; ortam ve akış başına 64 dünya.
4. **Doğrulama.** Yalnız sen seçersen. 8 yeni akış, akış ve ortam başına 256 yeni dünya, tek ölçüm noktası.

Talimat 8–16 güncelleme öneriyordu. 64'e kadar gidiyorum, çünkü 4H'de kayıp 64'te ölçüldü ve öncesi bilinmiyor. Ara noktalar kısa bütçenin yanıtını da verir. Ek maliyet birkaç dakikadır.

### Dallanma

İlk içişin bittiği andaki tam durum kopyalanır: harita, yön, sayaçlar, yaratıklar, oyunun rastgele durumu, gözlem, önceki eylem ve son ihtiyaç farkı. Bunlar oyundan türer, politikaya özgü değildir. 64 yuva zaten ortaktır. F, P ve K aynı çevre ve eylem anahtarlarıyla sürer. F, P ve K kaynaklı durumlar ayrı gösterilir.

Zorla içirme ayrı bir fizik kontrolüdür: ilk içişten sonraki 4 adımda içme eylemi uygulanır. Hiçbir eğitim verisine veya puana girmez. Yaşamı uzatıp indirimli getiriyi artırmıyorsa, oyun ödülü sonraki içişi öğretmiyor demektir.

## Kapalı duran kollar

`EK_KOLLAR` ayarıyla tek tek açılır; deney kimliği değişir.

| Kol | Değişen tek şey | Kontrolü |
|---|---|---|
| L | öğrenme adımı × 0,25 | P |
| K | 4H'nin eski karar kontrolü | P |
| KR | eski kararlar 512 adımlık havuzdan rastgele | K |
| KT | aynı havuzdan tabakalı | KR |
| KY | KT, yanlış eşlenmiş hedefle | KT |
| K2 / K2E | 2 sunum; aynı katsayı / eşit toplam ağırlık | K |
| K16 | 16 sunum, eşit toplam ağırlık | K |
| KC | katsayı × 2 | K |
| SK | başlangıç suyu 9 → 7 → 5 → 3 | SM |
| SM | aynı sular karışık sırada | SK |
| HK | H ve K birlikte | H, K |

16 sunumda Adam adımı artmaz; her adımda iki eski örneğin ortalaması alınır. 2 sunumda altı adımın eski kaybı maskelenir. Sunum, toplam ağırlık, gradyan normu, PPO ile kosinüs, kırpma, parametre farkı ve görülmemiş kararlarda KL kaydedilir. Tabakalı seçim sonuca veya avantaja bakmaz; seçilenlerin havuza göre ortalama avantajı yanlılık ölçüsü olarak raporlanır.

## Maliyet

4H'nin gerçek T4 süreleriyle tahmin: güncelleme 0,475 sn, 64 dünyalık ölçüm yaklaşık 5 sn.

| Kip | Eğitim | Ölçüm | Teşhis | Ön kontrol ve rapor | Toplam | Drive |
|---|---|---|---|---|---|---|
| prova | – | – | – | 7 dk | ≈ 7 dk | 0 |
| pilot | 5 dk | 6 dk | 7 dk | 9 dk | ≈ 25–30 dk | ≈ 35 MB |
| doğrulama | 18 dk | 29 dk | – | 11 dk | ≈ 60 dk | ≈ 100 MB |

4H'de VRAM 0,46 GB, ana bellek 2,2 GB idi. Dallanma yeni bir yüktür; gerçek süresi bilinmiyor. Ön kontrol kendi ölçümünden yeni tahmin yazar.

Pahalı gelirse önce doğrulamada `PARTI` 4'ten 2'ye iner. Akış sayısı azaltılmaz; belirsizliği o belirler.

### Hassasiyet

4F'deki akışlar arası sapmalar ödülde 0,19, yaşamda yaklaşık 28 adımdı. 8 akış ve %98,75 aralıkla yarı genişlik yaklaşık 0,22 ödül ve 33 adımdır. Yani koruma koşulunun geçmesi için H'nin F'yi az da olsa geçmesi gerekir (yaklaşık +0,02 ödül, +13 adım). F'ye tam eşit bir aday büyük olasılıkla BELİRSİZ çıkar. Bunu şimdiden bil.

## Ölçek ve sinyal gücü

- Payın geçiş başına en büyük değeri 0,02'dir; ilk içişin oyun ödülü 1'dir. Tek adımda küçüktür; ihtiyaçlar orta düzeydeyken 200 adımlık toplamı yaklaşık 2'dir.
- Rapor kol başına ek sinyal toplamını ham ödül toplamıyla yan yana yazar. H'nin sinyali çok zayıf kalırsa bu görünür; ölçek sonradan ayarlanmaz.

## Yapılmayanlar

Yeni ağ, amigdala, büyüme, ana öğrenciye aktarım ve 4G yok. 4H yeniden koşturulmuyor. Sonraki ders başlatılmıyor.
