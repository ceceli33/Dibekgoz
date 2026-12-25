# Dibekgoz 006B · Ders 4E planı: İhtiyaca duyarlı öğrenme ve bölüm içi çalışma belleği

Durum: kod ve testler hazır, **T4 koşusu yapılmadı**. Deney kimliği `7d67623affdf`, kod etiketi `ba04ddf064a118d4`. Kod, kaynak, kollar, formüller, anahtarlar, bütçe veya eşikler değişirse kimlik de değişir.

## 1. Koşudan önce ölçülenler

Gerçek 3. ders kaydıyla, NumPy taklidinde bir ön inceleme yaptım: 2 ortak blok, 1.024 an, 96.543 dal adımı, 32 yardımcı güncelleme. 28 ısınma güncellemesi atlandı, geçmiş izi sıfırdan başladı, oyun paneli ölçülmedi, deneyin kendi örnekleme ve dal anahtarları kullanılmadı. **Bunlar deney sonucu değildir** ve hiçbir ayarı değiştirmedi. Aralıklar 64 paralel akışı grup olarak yeniden örnekler (%95).

### İhtiyaç sinyali: küçük, ama öbür tekrarda da görünüyor

| Öbür tekrardaki sonuç | G + ihtiyaç tercihi − yalnız G tercihi | G eşitken N ile seçilen − üç aday ortalaması |
|---|---|---|
| Ham ihtiyaç N | +0,0010 [+0,0006; +0,0016] | +0,0022 [+0,0012; +0,0033] |
| Son su (0–9) | +0,031 [+0,016; +0,048] | +0,038 [+0,013; +0,067] |
| Sağ kalma | +0,0016 [+0,0004; +0,0030] | +0,0034 [+0,0007; +0,0073] |
| Ham ödül G | −0,0010 [−0,0043; +0,0024] | +0,0005 [−0,0061; +0,0068] |

- Etki çok küçük: 16 adım sonunda ortalama 0,03 su birimi.
- N farkının en büyük parçası ölümden geliyor. Bileşen RMS'i: ölüm 0,0216, su 0,0055, besin 0,0054, can 0,0039, enerji 0,0009. 6.144 dalın 225'i ölümle bitti. Ölümden sonra maliyeti 1 sayan varsayım bu yüzden belirleyicidir.
- İhtiyaç ölçeği (RMS) 0,018–0,027, oyun getirisininki 0,22–0,30. Ham ihtiyaç farkının medyanı 0,001. RMS'e bölmek küçük farkları büyütür; rapor ham farkları ayrıca verir.
- Ödül eşitken ihtiyaç farklı: bütün anların %15,2'si (4D'de %15,5), ödülü eşit anların %49,2'si.
- G ile N kısmen örtüşüyor: ikisi de sıfır değilken işaret %66,5 aynı. Ortam ödülü can değişimini zaten içerir.

### Aktarım: doğru yönde, ama zayıf

- Hedefteki ihtiyaç kaymasının öğrenciye yalnız **%6–7**'si geçti (E−D: +0,05 / −0,05 puan).
- C−B aynı büyüklükte: +0,05 / −0,05 puan.

### Geçmiş izinin ölçeği

| Ölçü | Değer |
|---|---|
| RMS: gövde h / orta temsil x / iz m / eklenen 0,5·m | 0,537 / 0,877 / 0,465 / 0,232 |
| ‖0,5·m‖ / ‖x‖, medyan (%10–%90) | 0,27 (0,16–0,32) |
| Yön benzerliği, eklenen ile x | −0,06 |
| Anlar arasında değişen kısım (std): x / eklenen | 0,504 / 0,136 |
| Yol girişi RMS'i: x / geçmiş | 0,946 / 0,195 |

İz ne kaybolacak kadar küçük ne de x'i bastıracak kadar büyük. Sorun ölçekte değil, yolun çok az öğrenmesinde:

| Aktarım sonunda | Değer |
|---|---|
| Yolun logit katkısı / eski logit yayılımı | 0,008 / 4,31 |
| Bunun geçmişten gelen değişimi | 0,0005 |
| **E − C politika uzaklığı (KL)** | **0,00000008** |
| E − D politika uzaklığı (KL) | 0,000066 |

E ile C aktarım sonunda neredeyse aynı politika. 4B'de KL'si 0,000124 olan iki kopya 16 güncelleme sonra 0,51 ödül ayrılmıştı. Yol ek PPO sırasında öğrenmeyi sürdürür, ama gecikmeli E−C ve E−D farkı büyük ölçüde ek eğitimin rastlantısını yansıtabilir. Rapor bu uyarıyı kendisi yazar.

### Küçük yaşam farkları görünmeyebilir

4D'nin gerçek verisinde üç tekrarlı yaşam farkının düzeltilmiş aralığı yaklaşık **±30 adım**. OLUMLU PİLOT için E'nin A, D, C ve F'nin dördünden de kabaca bu kadar uzun yaşaması gerekir (A yaklaşık 440 adım yaşıyor).

**Beklenti:** en olası hüküm BELİRSİZ. En bilgili kısımlar bağımsız dal ölçümü, aktarım payı ve aynı ağırlıkta geçmiş açık/kapalı kıyası olacak. İhtiyaç katsayısını, iz katsayılarını, öğrenme hızını veya yol genişliğini değiştirmedim, çünkü talimat bunları sabitliyor.

## 2. Kollar

| Kol | Ek yol | Yardımcı hedef |
|---|---|---|
| A | yok, 97.618 parametre | aktarım yok |
| B | anlık, 99.954 parametre | oyun getirisi |
| C | anlık | oyun getirisi + ihtiyaç |
| D | zamansal | oyun getirisi (B ile bire bir aynı hedef) |
| E | zamansal · **birincil aday** | oyun getirisi + ihtiyaç (C ile bire bir aynı hedef) |
| F | zamansal | oyun getirisi + adaylar arasında karıştırılmış ihtiyaç |
| G | zamansal | düzeltmesiz öğretmen |

- **İhtiyaç:** maliyet(q) = ortalama((1 − q)²). Kurulu Craftax Classic 1.7.0 kaynağında dört kaynağın üst sınırı 9'dur; gözlem 10'a bölünür. Kod 9'a böler ve bunu ön kontrolde gerçek durumla doğrular.
- **Hedef:** z = kırp(zG + 0,5·zN, ±2); hedef = log_softmax(L + 0,5·z).
- **Geçmiş izi:** m[t+1] = 0,9375·m[t] + 0,0625·h[t]; yol girişi x + 0,5·m[t]. Dünya başına 512 bayt, öğrenilen parametre değil. Bölüm sonunda sıfırlanır, blok sınırında sıfırlanmaz.
- **Ek yol:** B–G'nin U başlangıcı 4D ile aynı tohumdan gelir; b ve V sıfırdır.

## 3. Ölçüm ve hüküm

- **Birincil ölçüt değişti:** 4D'de ödül, 4E'de yaşam süresi. Ölçümden önce kaydedildi.
- 512 ana dünya, 3 ek öğrenme tekrarı × 256 dünya. E ayrıca geçmiş kapalı ve yol kapalı ölçülür.
- **Olumlu pilot:** E−A, E−D, E−C, E−F yaşam farklarının düzeltilmiş %98,75 alt sınırı > 0; her kıyasta en az 2 tekrar pozitif; dört ana panel ortalaması > 0; teknik denetimler tam.
- **Ödül koruması:** E−A ödülünün %95 alt sınırı −0,20'nin üstünde değilse "korunduğu gösterilemedi" yazılır.
- **Su krizi:** 32 adımlık yeni ölçü, suyun son görülme süresine göre ayrılır. 4D'nin süresiz ölçüsü de korunur.
- Hiçbir sonuç ana öğrenciyi değiştirmez.

## 4. 4D 1.1'den kod farkları

1. PPO çekirdeği isteğe bağlı geçmiş izini taşır. İz yokken çizge 4D ile aynıdır; gerçek kayıtla taklitte bir güncelleme bire bir aynı çıktı.
2. Beş bağımsız maske: eski alarm, eski izler, yeni yuvalar, ek yol, geçmiş izi.
3. Dallarda ihtiyaç getirisi N, dört kaynak bileşeni ve ölüm payı.
4. Bağımsız çapraz seçim: ölçek ve tercih bir tekrardan, sonuç öbüründen.
5. PPO'nun ilk politika oranı her kolda ve tekrarda denetlenir (sınır 0,01).
6. Temiz süreç, pakette bulunmayan izi 64 adım × 8 dünyalık bir gözlem dizisinden sıfırdan üretir.
7. 4A–4D klasörleri, yarım kalan 4D 1.0 dahil, yalnız okunur ve SHA-256 ile izlenir.

4D 1.1'in iki ayrı derleme sınırlarını (log ≤ 1e−4 ve olasılık ≤ 1e−5) ön kontroldeki geniş/dar ağ kıyasına da uyguladım. Bu seçim hiçbir 4E T4 koşusundan önce yapıldı.

## 5. Süre ve güvenlik

- 198 ölçüm partisi, 368 PPO güncellemesi, en çok 196.608 dal adımı. 4D'nin gerçek sürelerine bakarak kaba tahminim **35–50 dakika**; ön kontrol kendi ölçümünü yazar.
- Dünya anlık görüntüleri, dallar, hedefler ve örnekler yalnız RAM'dedir. Geçmiş izi yalnız ortak eğitim durumunda saklanır, temiz paketlerde yoktur.
- Kesintide aynı hücre yeniden çalıştırılır; yalnız eksik işler yapılır.
