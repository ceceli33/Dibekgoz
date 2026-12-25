# Dibekgoz 006B · Ders 4B planı: Hangi deneyim kalıcı öğrenmeye değer?

Durum: kod ve testler hazır, **T4 koşusu yapılmadı**. Deney kimliği `797e8f98a3a6`. Bu kimlik kod, kollar, seçim kuralı, anahtarlar, bütçe ve eşiklerin özetidir; biri değişirse kimlik de değişir.

## Koşudan önce bilinmesi gereken: seçim kuralı zayıf bir müdahale

Gerçek 3. ders kaydıyla, NumPy taklidinde dört güncellemelik akış üretildi ve talimattaki kural aynen uygulandı. 28 ısınma güncellemesi atlandı, ödül ölçülmedi, deneyin kendi örnekleme anahtarı kullanılmadı.

| Ölçü | Sonuç |
|---|---|
| E ile F'nin ortak örnek payı | %85 |
| Tehlikeli pencere payı, F → E | %13,0 → %19,3 |
| Kazançlı pencere payı, F → E | %14,3 → %22,9 |
| E ile F politikaları arasındaki KL | 0,0001 |
| İki bağımsız rastgele seçim arasındaki KL | 0,0004 |
| Aktarımın kendi etkisi, A ile F arasındaki KL | 0,030 |

Nedeni iki parçalı. Ağırlık 0,1 + puan olduğundan ve olaysız adımlar ortalama sıra aldığından ağırlıklar birbirine yakın kalıyor; ortak rastgele sayılar da kolları aynı örneklere götürüyor. Ayrıca aktarım küçük: seçim çok sertleştirildiğinde bile (en yüksek puanlı 512 örnek, %7 ortak) E ile F politikaları arasındaki KL 0,0005'te, yani rastgele çekiliş farkı düzeyinde kalıyor.

**Beklenti:** E−F büyük olasılıkla belirsiz çıkar. Bu, seçimin önemsiz olduğunu göstermez. Kuralı kendiliğimden değiştirmedim, çünkü talimat onu sabitliyor. Rapor bu ölçüyü (E−F ile B−F politika uzaklığı) kendisi hesaplar ve müdahale zayıfsa açıkça yazar.

**Seçenek:** Asıl amaç seçimi sınamaksa yalnız örnekleri değil aktarımın gücünü de artırmak gerekir (daha çok örnek ve güncelleme, daha sert kural). Bu, yeni deney kimliği ve önceden yazılmış gerekçe ister. Koşudan önce karar verilmesi en temizi olur.

## Soru ve kollar

Aynı miktarda deneyim yeniden işlenirken hangi örneklerin seçildiği, geçici bellek silindikten sonraki ödülü ve eski becerileri etkiliyor mu?

| Kol | Örnekler |
|---|---|
| A | Ek güncelleme yok; aynı iş atıl kopyada yapılıp atılır |
| B | Bütün 8.192 adımdan eşit olasılıkla, ayrı anahtar (4A yöntemi) |
| C | Sonuç önemi S |
| D | Eylem öncesi risk tahmininin hatası H |
| E | S ve H birlikte · **birincil aday** |
| F | C/D/E ile aynı geçerli havuzdan rastgele · **birincil kontrol** |

- Kaynak: 3. ders sonundaki 005R-106-4-0. `ders_0003.npz` ile `son.npz` aynı değilse yazmadan durur.
- Ortak 32 PPO güncellemesi. Son dördünün her birinde kol başına 512 örnek, toplam 2.048.
- Öğretmen her güncellemede bir kez, o andaki ağırlık ve bellekle hesaplanır. Aynı örnek her kolda aynı hedefi taşır.
- Aktarım: KL, 32 yardımcı güncelleme, hız 1e−4. Yalnız `orta` ve `eylem` katmanları değişir; son 21 satır donuk.
- Pencere 8 adım. Ölüm pencereyi tamamlar. Blok sonu ve erken süre sınırı havuzdan çıkar. 512 aday yoksa deney durur.
- Kural insan tasarımıdır; öğrenilmiş önem değildir. Puanlar ödüle eklenmez.

## Ölçüm ve hüküm

- Ana panel 512, gecikmeli panel ayrı 256 yeni dünya. Gecikmeli panelden önce kol başına 16 olağan PPO; yeni bellek her güncellemeden sonra yeniden boşaltılır.
- Birincil ölçü: silme sonrası bölüm başına ödül. Kıyaslar E−F, E−A, E−B; 20.000 bootstrap, %95 ve düzeltilmiş %98,33 aralık.
- **Olumlu pilot:** üç düzeltilmiş alt sınır da > 0, gecikmeli üç ortalama > 0, teknik denetimler tam. Karar yuvarlanmamış değerlerle verilir.
- **Olumsuz işaret:** üç kıyastan birinin düzeltilmiş üst sınırı < 0. Kalanı belirsizdir.
- **Zarar uyarısı:** E−A yaşamı bir panelde düşerse veya A'da ≥ %80 olan bir beceri bir panelde ≥ 5 puan kaybederse.
- E−C, E−D, C−F, D−F keşifseldir. Hiçbir sonuç ana öğrenciyi değiştirmez.
- Duyarlık: 512 dünyada düzeltilmiş yarı genişlik yaklaşık 0,25 ödül beklenir. 4A'da belleğin toplam katkısı 0,19'du.

## Uyanma

Uyku fırsatı, bir adıma uyanık ve enerji 9'un altında başlamaktır. Uykuya girme, uykuda ölüm, dinç uyanma, bölünerek uyanma, hiç girmeme ve süre sınırında kesilme ayrı sayılır.

Kaynak incelemesinde önemli bir ayrıntı çıktı: Craftax, uyuyan öğrenciye zombi vurduğunda da resmî “uyanma” başarımını verir, vuruş öldürücü olsa bile. 4A'daki %96,88 → %85,94 değişimi bu yüzden tek başına “uyanma becerisi kaybı” sayılamaz. Yeni rapor resmî başarımı ve sağ uyanmayı pay ve paydalarıyla ayrı verir.

## Bellek mimarisi ve güvenlik

- Kapalı döngü korunur: 97.618 parametre, 64 yuva, dış öğretmen veya arşiv yok. Bunlar karşılaştırma içindir, tavan değildir.
- Örnekler ve öğretmen hedefleri yalnız RAM'dedir. Diske sayısal özetler, ağırlıklar, araştırma kopyalarının durumu ve SHA-256 değerleri yazılır. Ortak kopyanın 64 yuvası, sürdürme ve bellekli ölçüm için bu durumun içindedir.
- Yazma yalnız `Dibekgoz/006B/Ders4B/797e8f98a3a6/` altındadır. Ana kayıt ve ders arşivleri başta, aşama aralarında ve sonda SHA-256 ile denetlenir.
- Kesintide örnekler yeniden üretilir ve özetleri karşılaştırılır. Tutarsa kaldığı minibatch'ten sürer; tutmazsa bütün kollar yeni denemede birlikte kurulur.

## Süre

122 ölçüm partisi ve 128 PPO güncellemesi. 4A'nın T4 sürelerine göre ön kontrolle birlikte yaklaşık 20 dakika. Ön kontrol gerçek tahmini ekrana yazar.

## Ders 4C'ye bırakılanlar

Öğretmenin kendi hatasını düzeltmesi, bağlama duyarlı geri çağırma, seçici budama ve özerk seçim bu derste sınanmaz.
