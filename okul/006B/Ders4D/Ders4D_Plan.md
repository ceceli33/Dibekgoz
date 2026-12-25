# Dibekgoz 006B · Ders 4D planı: Aynı andan karşılaştırmalı öğrenme ve ek sinir yolu

Durum: kod ve testler hazır, **T4 koşusu yapılmadı**. Deney kimliği `1f8a0b08c628`, kod etiketi `6b3833bbebeb1837`. Kod, kaynak, kollar, hedef kuralı, anahtarlar, bütçe veya eşikler değişirse kimlik de değişir.

## Koşudan önce bilinmesi gereken

Gerçek 3. ders kaydıyla, NumPy taklidinde küçük bir inceleme yaptım: 2 ortak blok, 512 an, 48.331 dal adımı. 28 ısınma güncellemesi atlandı, oyun paneli ölçülmedi, deneyin kendi anahtarları kullanılmadı. **Bunlar deney sonucu değildir.**

**1. Karşılaştırma sinyali zayıf görünüyor.**

| Ölçü | İnceleme | Kayıtlı eşik |
|---|---|---|
| Üç adayın getirisi eşit | %28,7 | > %50 ise zayıf |
| İki bağımsız tekrarda en iyi aday aynı (tek en iyi bulunan 204 an) | %56,4 (rastgele %33,3) | < %50 ise zayıf |
| Çapraz doğrulanmış kazanç | +0,005 [−0,022; +0,031] | alt sınır ≤ 0 ise zayıf |
| Aynı tekrarın kendi en iyisi (yanıltıcı ölçü) | +0,156 | kullanılmaz |
| GAE ile işaret uyumu | %54,4 | – |
| Değer tahmini eklenince en iyi adayı değişen an | %49,4 | – |
| Ödül eşit, ama can veya ihtiyaç farklı | %14,3 | – |

Bir tekrarda en iyi görünen eylem, öbür tekrarda ortalama kazanç getirmedi. 2.048 anlık gerçek deneyde aralık yaklaşık yarıya iner, bu yüzden sonuç değişebilir.

**2. Ek yol aktarımda çok az öğreniyor.** Hedef, seçilen adayın olasılığını yaklaşık ±2,8 puan kaydırdı.

| Ölçü (512 eğitim örneği) | Değer |
|---|---|
| C − B, karşılaştırma + / − iken | +0,21 / −0,14 puan |
| E − C politika uzaklığı (KL) | 0,000003 |
| E'de yol açık / kapalı uzaklığı (KL) | 0,000014 |
| Yolun logit katkısı / eski logit yayılımı | 0,006 / 4,27 |

4B'de KL'si 0,000124 olan iki kopya, 16 ek güncelleme sonra 0,51 ödül ayrılmıştı. E−C bundan da yakın başlıyor. Yol ek PPO sırasında öğrenmeyi sürdürür, ama gecikmeli E−C farkı ek eğitimin rastlantısını yansıtabilir. Üç tekrar bunu azaltır, ortadan kaldırmaz.

**3. Küçük farklar görünmeyebilir.** 4C'nin gerçek aralıklarına göre, üç tekrarın ortalamasında düzeltilmiş aralığın yarı genişliği yaklaşık 0,23 ödül olur. E'nin dört karşılaştırmada da kabaca bu kadar önde olması gerekir.

**Beklenti:** en olası hüküm BELİRSİZ. Hedefi, ufku, öğrenme hızını veya yol genişliğini değiştirmedim, çünkü talimat bunları sabitliyor.

## Sorular ve kollar

1. Aynı oyun anından alternatif eylemleri denemek, GAE avantajından daha yararlı bir öğrenme hedefi veriyor mu?
2. Aynı hedef mevcut ağda mı, küçük bir ek sinir yolunda mı daha iyi öğreniliyor?

| Kol | Ağ | Hedef |
|---|---|---|
| A | mevcut, 97.618 parametre | aktarım yok |
| B | mevcut | 4C'nin GAE düzeltmesi |
| C | mevcut | karşılaştırmalı |
| D | genişletilmiş, 99.954 parametre | B ile bire bir aynı |
| E | genişletilmiş · **birincil aday** | C ile bire bir aynı |
| F | genişletilmiş | E'nin z değerleri adaylar arasında döndürülmüş |
| G | genişletilmiş | düzeltmesiz öğretmen |

- **Örnekler:** 32 ortak PPO güncellemesinin son dördünden 512'şer, toplam 2.048 an. Bütün kollar aynı anları aynı sırayla işler.
- **Dallar:** gerçek eylem + politikadan 2 farklı eylem, 2 bağımsız tekrar, en çok 16 adım. Üç dal aynı rastgele sayıları kullanır. Üst sınır 196.608 simülasyon adımı; öğrencinin geçiş sayısına eklenmez.
- **Hedef:** z = kırp(delta / s, ±2); hedef = log_softmax(L + 0,5 · z).
- **Ek yol:** `logit += tanh(x·U + b)·V`, genişlik 16. V sıfır başladığından ilk davranış değişmez.
- **Aktarım:** 32 yardımcı güncelleme, hız 1e−4.

## Ölçüm ve hüküm

- **Birincil sonuç:** 3 ayrı tekrarda 16 ek PPO güncellemesinden sonra, yeni bellek silinmişken bölüm ödülü. Tekrar başına 256 dünya. Kıyaslar: E−A, E−C, E−D, E−F.
- **Olumlu pilot:** dört düzeltilmiş (%98,75) alt sınır > 0, her kıyasta en az 2 tekrar pozitif, ana paneldeki (512 dünya) dört ortalama > 0, teknik denetimler tam.
- **Olumsuz işaret:** bir düzeltilmiş üst sınır < 0. **Ayrışmadı:** sinyal tümüyle sıfır veya E ile F hedefleri aynı. Teknik ihlal geçersizdir, kalanı belirsizdir.
- **İhtiyat uyarısı:** E−A veya E−C yaşamı düşerse ya da A'da ≥ %80 olan bir beceri ≥ 5 puan kaybederse.
- Hiçbir sonuç ana öğrenciyi değiştirmez.

## 4C'den değişenler

1. Seçilen anlar, aynı bloğun salt okunur ikinci geçişiyle bire bir yeniden kurulur. Uyuşmazsa deney durur.
2. Karşılaştırmalı dallar ve bilgi değeri raporu.
3. Ek sinir yolu, kendi Adam sayacı ve yol kapatma kontrolü.
4. Beş kol yerine yedi, bir ek eğitim yerine üç tekrar.
5. 4C klasörü de SHA-256 ile izlenir; 4A, 4B ve 4C dünyalarıyla çakışma denetlenir.
6. Kol başına yalnız temiz ağırlık paketi saklanır.

Ortak PPO değişmedi: gerçek kayıtla bir güncelleme, T4'te çalışmış 4C koduyla taklitte bire bir aynı.

Kendi eklediğim iki rapor kuralı hükmü etkilemez: çok yakın politika uyarısı (KL < 0,000124) ve "E daha iyi uydu" demek için en az %5 fark şartı.

## Güvenlik ve süre

- Yazma yalnız `Dibekgoz/006B/Ders4D/1f8a0b08c628/` altındadır. Dünya anlık görüntüleri, dallar, hedefler ve z değerleri yalnız RAM'dedir.
- Kesintide aynı hücre yeniden çalıştırılır. Son dört blok ve dallar yeniden üretilip özetle karşılaştırılır.
- 186 ölçüm partisi, 368 PPO güncellemesi. 4C'nin T4 sürelerinden tahminim **25–35 dakika**. Dal hızı ve VRAM T4'te hiç ölçülmedi; ön kontrol kendi tahminini yazar.
