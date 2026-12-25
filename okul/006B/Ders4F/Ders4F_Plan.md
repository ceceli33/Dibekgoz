# Dibekgoz 006B · Ders 4F planı ve ön kaydı

**Hangi deneyim saklanmalı, gelecek ihtiyaçlar nasıl öğrenilmeli?** · 25 Aralık 2026 · Durum: T4 koşusu bekliyor. Bu belgede 4F sonucu yoktur.

## 1 · Kaynak incelemesi

| Denetlenen | Bulunan |
|---|---|
| `ders_0003.npz` ve `son.npz` | Bayt bayt aynı, SHA-256 `4bd0ab17…70445`. Öğrenci 005R-106-4-0, 97.618 parametre, 34.994 güncelleme, 286.670.848 geçiş, Adam 279.952, ağırlık `24da2606…989d4`. Tohum, eski alarm, iki iz, kapılar, 64 yuva, Adam momentleri, rastgele anahtar ve oyun durumu kayıtta |
| 4E'nin T4'te çalışan kodu | SHA-256 `fffc734a…6fd67`. Teslim edilen `.py` dosyasından yalnız dosya sonundaki satır sonuyla ayrılıyor |
| 4E raporu, JSON, yapılandırma, TAMAM | JSON `6cdba455…8e376`. TAMAM'daki özetler dosyalarla aynı; teknik alanların hepsi doğru; tek oturum; Tesla T4, JAX 0.11.1 |

Önceki derslerin gerçek raporlarındaki hükümler:

| Ders | Deney | Hüküm | Birincil adayın gecikmeli ödül farkı, %95 |
|---|---|---|---|
| 4A | e4f25ce7bf19 | BELİRSİZ | C−A +0,33 [−0,15; +0,81] |
| 4B | 5ab2cf0ca9b1 | BELİRSİZ | E−A −0,23 [−0,51; +0,07] |
| 4C | 8e411d8b82f2 | BELİRSİZ | C−A +0,09 [−0,17; +0,35] |
| 4D 1.1 | 7c4b967fbcbe | BELİRSİZ | E−A −0,01 [−0,20; +0,18] |
| 4E | 7d67623affdf | OLUMSUZ İŞARET | E−A yaşam −32,8 adım, %98,75 [−64,8; −1,4] |

Hiçbiri ana öğrenciye geçiş önermedi. Uyuşmayan kayıt bulunmadı.

### 4E'nin düzeltilmiş okuması

- E−A −32,8, E−D −38,8, E−F −31,9 adım. Olumsuz işaret geçerlidir. Üç tekrar aynı ortak aktarımı paylaştı.
- E−C −7,1 [−36,7; +22,2] ve aynı ağırlıklarda geçmiş açık − kapalı +1,4 [−4,5; +7,8]. Anlık ağda C−B de −37,1. Bu yüzden kayıp tek başına geçmişe yüklenemez.
- Bağımsız kısa dalda ihtiyaç farkı +0,00093. Ağırlıklara geçen olasılık kayması +0,05 ve −0,02 puan; hedefteki kaymanın yaklaşık %4,89 ve %2,26'sı. Bunlar öğrenilen bilginin yüzdesi değildir.
- 4E'nin `E_ihtiyaci_izledi` ölçüsü yön ile hedefe KL yakınlığını birlikte ister. Yönler doğruydu, KL E'de 0,04715, D'de 0,04714 idi. 4F bileşik “izlemedi” demez; yön, büyüklük, hedefe uzaklık, yeni dünyaya genelleme ve gerçek yaşam ayrı yazılır.

## 2 · Bilimsel dayanak

“Özet” yalnız özet veya kısa bölümlerin okunduğu, “metin” açık metnin bir araçla tarandığı anlamına gelir. PubMed sayfaları bu oturumda açılmadı; kayıtlar yayımcı, PMC veya üniversite sayfalarından doğrulandı.

| Kaynak | Tür ve erişim | Deney | Sonuç | 4F'ye çevrilen hipotez | Benzetmenin sınırı |
|---|---|---|---|---|---|
| [Zimmerman ve ark. 2016](https://pmc.ncbi.nlm.nih.gov/articles/PMC5161740) | Nature, hakemli · özet | Farede susama nöronlarının derin beyin kalsiyum kaydı | Nöronlar kandaki değişim oluşmadan önce ağızdan gelen bilgiyi hesaba katıyor | Öğrenci gelecekteki beden değişimini tahmin etsin; ödül elle bükülmesin | Oyundaki su sayısı fizyolojik susuzluk değildir |
| [O'Reilly ve Frank 2006](https://pubmed.ncbi.nlm.nih.gov/16378516/) | Neural Computation, hakemli · özet | Prefrontal korteks ve bazal gangliyon hesaplamalı modeli | Bellek güncellemesini öğrenilen, dinamik bir kapı denetliyor | Yazma ve okumayı öğrenilebilir kapılara bırak | Biyolojik devre kopyalanmadı; 4F'de yazma ile tutma tek kapıdadır |
| [Gong ve ark. 2025](https://doi.org/10.1038/s41467-025-59359-0) | Nature Communications, hakemli · özet | Genç yetişkinlerde üç geriye dönük ipucu deneyi | Dikkat çalışma belleğinde ve uzun süreli bellekte geri çağırmayı iyileştiriyor; süreçler kısmen ayrışıyor | Çalışma belleği ile 64 yuvayı ayrı ayrı kapatıp ölç | İnsan dikkatinden ajan mimarisi türetilemez |
| [Working memory demands… 2026](https://pmc.ncbi.nlm.nih.gov/articles/PMC13543892/) | iScience, hakemli; önce [bioRxiv](https://www.biorxiv.org/content/10.64898/2026.04.14.718495v1) · özet ve öne çıkanlar | İnsanda EEG örüntü sınıflandırması, algı ve bellek görevi | Geri çağırma durumu bekleme sırasında ve yükle birlikte artıyor | Bilginin okunabilmesi ile kararda kullanılması ayrı sınansın | Sınıflandırılabilirlik kullanım kanıtı değildir |
| [Yang ve ark. 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC11068097) | Science, hakemli; [önbaskı](https://pmc.ncbi.nlm.nih.gov/articles/PMC10659301) · özet ve kısa bölümler | Fare hipokampüsünde uyanıklık ve uyku kaydı | Uyanıkken işaretlenen deneyimler uykuda daha çok yeniden etkinleşiyor | Mevcut hipokampüsün katkısını açıp kapatarak ölç | Uyku tekrarı bu pilotta yok |
| [Mou ve Ji 2026](https://pmc.ncbi.nlm.nih.gov/articles/PMC13671831) | Neuron, hakemli · özet | Sıçanda gözlemsel gezinme görevi | Birden çok yol temsili aynı anda yeniden etkinleşiyor ve görev başarısıyla ilişkili | Ortalama iz, ayrı alternatifleri silebilir; ortalama yerine kapılı durum sına | İlişkiseldir; yapay ağ üstünlüğü kanıtı değildir |
| [Ni ve ark. 2022](https://proceedings.mlr.press/v162/ni22a.html) | ICML, hakemli · özet | 6 özel yöntemin 21 ortamı | Dikkatli kurulan yinelemeli ağ 18 ortamda özel yöntemleri geçiyor | Bütün dizilerle eğit, uygulama denkliğini sına | Başka ortamlar; bütçe çok farklı |
| [Morad ve ark. 2023, POPGym](https://arxiv.org/abs/2303.01859) | ICLR, hakemli · bu oturumda yalnız künyesi doğrulandı | Kısmi gözlemli ortamlar için kıyas takımı | Bu oturumda sonuçları okunmadı | Geçmişi kapatan ve eşit bütçeli kontrol koy | Craftax bu takımda değildir |
| [Dohare ve ark. 2024](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11338828/) | Nature, hakemli · özet | Uzun süreli ardışık öğrenme, görüntü ve pekiştirmeli öğrenme | Standart yöntemler zamanla öğrenme yeteneğini yitiriyor | Doygunluk, gradyan ve güncelleme oranını ölç | 4E'deki küçük değişim bu tanıyı koydurmaz |
| [Ni ve ark. 2024](https://arxiv.org/abs/2401.08898) | ICLR, hakemli · özet | Durum ve geçmiş temsillerinin kuramı, tek yardımcı kayıplı ajan | Kendini öngören temsil birçok yöntemin ortak temeli | Tek, basit bir öngörü kaybı ekle | Gizli durumu öngörür; 4F bedeni öngörür |
| [Future prediction in POMDPs, 2402.07102](https://arxiv.org/html/2402.07102v2) | Önbaskı (“ön çalışma”) · metin | GridWorld ve POPGym, dönüşümlü öngörü ve PPO | Öngörü doğruluğu ile başarı ilişkili; ayrık eğitim uçtan uca eğitime denk ve daha hızlı | C−B ve E−D ile öngörünün katkısını ayır | Yazarlar kendi sonuçlarının önceki çalışmalarla doğrudan kıyaslanamayacağını söylüyor |
| [POPGym Arcade, 2503.01450](https://arxiv.org/pdf/2503.01450) · **olumsuz ve sınır bulgusu** | ICML 2026 künyeli · metnin ilk 100.000 karakteri | Aynı oyunun tam ve kısmi gözlemli sürümleri | Bellek eklemek tam gözlemde bedel getiriyor; modeller değeri ilgisiz geçmişe de yayıyor; eski bir kareyi bozmak kararı uzun süre değiştirebiliyor | E ve D, geçmişten zarar da görebilir; B ve C kontrolü zorunlu | Piksel tabanlı küçük oyunlar |
| [Does learning recurrent networks matter?, 2610.13197](https://arxiv.org/pdf/2610.13197) · **karşı bulgu** | Önbaskı · metin | Donuk ve eğitilen GRU/LRU, dört ortam ailesi | Donuk yinelemeli ağ çoğu yerde eğitilene yakın veya eşit | Kapıların öğrenilmiş olması, yararın kaynağı olmayabilir | Yazarlar kapsamlı bir ayrıştırma yapmadıklarını yazıyor |
| [Memory retention is not enough, 2601.15086](https://rlj.cs.umass.edu/2026/papers/Paper31.pdf) | Reinforcement Learning Journal 2026 · özet | Bilgiyi yenisiyle değiştirmeyi gerektiren kıyas | Klasik yinelemeli ağlar yeniden yazmada yapılandırılmış belleklerden ve dönüştürücülerden daha sağlam | 32 boyutlu küçük kapılı hücreyle başla | Kesin mimari sırası değildir |

**Karşı hipotez.** Ek geçmiş yolu ve öngörü kaybı, öğrenmiş bir öğrenciyi bozabilir: ilgisiz geçmişe tepki, kapıların davranış yerine tahmine göre şekillenmesi, sınırlı bütçe. Bu yüzden zarar yönü de önceden kaydedildi.

## 3 · Deney

**Aşama I, salt tanı.** 4E'nin 32 ortak PPO'su aynı koddan yeniden kurulur. Son dört bloktan yeni anahtarlarla 512'şer an, üç aday, iki bağımsız çekiliş, en çok 16 adım. B–F kolları aynı hedef kuralı ve minibatch sırasıyla yeniden eğitilir; 0, 1, 8, 16, 32 yardımcı adımda ve 1, 4, 16 olağan PPO'dan sonra izlenir. Ayrılmış 64 yeni dünyadan 512 an aynı ölçülerle, eğitim bloklarının ölçeğiyle okunur. Gradyan karşılaştırması, 128 anlık ezber ve döndürülmüş kontrol eklenir. Hiçbir ağırlık veya ayar Aşama II'ye geçmez.

**Aşama II.** Dört bağımsız akış × beş eşli kol × 64 dünya × 128 adım × (32 + 16) PPO: kol ve akış başına 393.216, toplam 7.864.320 öğrenci geçişi.

| Kol | Ek yol | Tahmin kaybı |
|---|---|---|
| A | yok | yok |
| B | kapılı hücre, önceki durum her kararda 0 | 0 |
| C | B ile aynı | 0,1 |
| D | kapılı hücre, önceki durum taşınır | 0 |
| E | D ile aynı, birincil aday | 0,1 |

B–E: 121.788 parametre (97.618 + 24.170, programla doğrulandı), aynı ilk tensörler ve aynı işlemler. Etkin zamansal serbestlik eşit değildir. Hücre, başlangıç, etiket, kayıp, dizi eğitimi ve kriz kuralları kodda `KURAL` ve `HIPOTEZLER` altında mühürlüdür.

İkinci dönemde 16 PPO boyunca tahmin kaybı kapalı, tahmin başlığı ve momentleri donuktur; kapılı yol öğrenmeyi sürdürür. 4E'den farklı olarak 64 yuva boşaltılmaz; silme etkisi ayrı kopyada ölçülür.

**Paneller.** Akış başına 32. güncellemede 128, 48. güncellemede 256 yeni dünya, bölüm sınırı 2.048. 48'de E dört durumda, ayrıca V kapalı; A yuvaları boş.

### Talimatta açık bırakılan, burada sabitlenen seçimler

- Sonda ve karıştırma testinde `m`, karardan önceki durumdur; şu anki gözlem içinde değildir.
- Son görünen en yakın su Manhattan uzaklığıyla seçilir. Eşitlikte satır, sonra sütun; eksen eşitse düşey.
- Doğrusal sınıflandırıcı dengeli ağırlıklı ridge'dir. Karıştırılmış etiket kontrolü 20 karıştırmanın ortalamasıdır; tek karıştırma şansla uçlara gidebiliyor.
- Karıştırılan geçmiş, aynı zaman noktasında, aynı uyku durumunda ve bölümünün ilk adımında olmayan başka dünyadan gelir. Bulunamayan satır sayılır.
- Kendi oyununda beden tahmini 256 adımlık yeni diziden, 32. ve 48. güncelleme arasında başlık donukken, 48. güncellemede ölçülür.
- “Krizde geçen süre”, dört kaynaktan en az birinin 3 veya altında olduğu adımların payıdır.
- Gözlem 16 bit kayan noktadır; kaynak değerleri 9'a bölünmeden önce tam sayıya döndürülür.
- Mimari kural eşikleri: sonda üstünlüğü 0,05, ezberde kalan KL payı 0,5, kısa ufuk ile 16 adımın yön uyumu 0,8. Araştırma tercihidir.

### Önceden kayıtlı karar

Tek birincil sonuç 48. güncellemede E−A ortalama yaşamıdır. 20.000 iki aşamalı bootstrap, akışlar sabitken dünya aralığı ve t(3) aralığı ayrı verilir.

- **Olumlu pilot:** bootstrap ve t alt sınırları > 0, en az üç akış pozitif, 32. güncelleme ortalaması pozitif.
- **Olumsuz işaret:** iki üst sınır < 0 ve en az üç akış negatif.
- **Belirsiz:** diğer geçerli durumlar. **Geçersiz:** teknik kusur.
- **Koruma:** ödülün %95 alt sınırı −0,20'nin üstünde olmalı. Koruma belirsizse veya zarar uyarısı varsa ilerleme önerilmez.
- **İkincil aile, %99:** E−C, E−D, (E−D)−(C−B), E geçmiş açık−kapalı, E yuvalar açık−boş.

Ana öğrenciye hiçbir koşulda otomatik aktarım yoktur.

## 4 · Koşudan önce görülen ölçek ve sinyal riskleri

Gerçek 3. ders kaydıyla, NumPy taklidinde, yalnız prova anahtarlarıyla dört E güncellemesi yürütüldü. Bilimsel sonuç değildir; hiçbir ayar buna göre değiştirilmedi.

| Ölçü | Değer | Anlamı |
|---|---|---|
| Dizi ile oyun arasında en büyük log olasılık farkı, 128 adım | 1,2 × 10⁻⁵ | Dizi eğitimi oyunu doğru yeniden kuruyor |
| Ek yolun logit katkısı / temel logit yayılımı, 4. güncelleme | 0,011 / 4,5 | Yol çok yavaş söz sahibi oluyor. 48 güncellemede yaşam farkı küçük kalabilir |
| Kapılarda tahmin gradyanı / davranış gradyanı | 0,056 / 0,00043 | 0,1 katsayıdan sonra bile yaklaşık 13 kat. E'de kapıları davranıştan çok tahmin şekillendirebilir |
| Ortak gradyan kırpma ölçeği, gerçek / yalnız eski ağ | 0,534 / 0,534 | Yeni tensörler eski ağın adımını pratikte küçültmüyor |
| Ölüm Brier skoru, 8 adım: model / sabit sıklık | 0,213 / 0,010 | Ölüm başlığı 0,5 olasılıktan başlıyor. 0,0003 hızla 32 güncellemede kalibre olmayabilir |
| 32 adım durum tahmini: kare hata / “değişmez” | 0,0285 / 0,0308 | Erken dönemde küçük bir üstünlük |

Talimattaki öğrenme hızı, başlangıç ve katsayı korunmuştur. Bu riskler raporda ayrı sütunlarla izlenir.

## 5 · Temel kod farkları ve korunan denetimler

Kod, T4'te çalışan 4E dosyasından sayılan yamalarla türetildi. 4E güncellemesi, dallanma, aktarım, kaynak denetimi, atomik yazma, oturum kilidi, deneme mantığı ve rapor onarımı korunur.

| Kaldırılan 4E parçası | 4F'deki karşılığı |
|---|---|
| Yedi kol, üç tekrar ve ana/gecikmeli panel | Beş kol, dört akış, 32. ve 48. güncelleme panelleri |
| `mekanizma` içindeki bileşik “izledi” ölçüsü | Yön, büyüklük, izdüşüm, KL ve akış aralığı ayrı; altı basamak |
| Ortak gözlem paneli, `davranis`, `gecmis_davranisi` | Donuk A dizisinde karar testi, sonda, beden öngörüsü |
| Her PPO'da yuva boşaltma | Yuvalar açık eğitim; silme ayrı kopyada |
| Tek yönlü yardımcı ara kayıt | Tamamlanmış PPO bloğunda iki dönüşümlü tam devam kaydı. Aşama I aynı başlangıçtan yeniden kurulur, özetle doğrulanır |
| Silme sınamaları | Aşama I kollarında aynen; Aşama II'de silme = maske, kapalı geçmişte tam sıfır sızıntı |

### Toleranslar

| Sınır | Tensör |
|---|---|
| Tam eşitlik | Dosyalar, tam sayılar, donuk tahmin başlığı, kapalı geçmişte logit |
| 10⁻⁴ (log) ve 10⁻⁵ (olasılık) | Ayrı derlenen geniş ve dar ağın başlangıç kararı |
| 10⁻⁴ | 3. ders güncellemesiyle ağırlık, dal getirisi, bağımsız hücre hesabı |
| 10⁻³ | Yeniden hesaplanan log olasılık, GAE, taşınan durum |
| 10⁻² | PPO'nun ilk olasılık oranı |
| 2 × 10⁻³ | GPU ile temiz CPU sürecinin log olasılığı |

4E'nin sınırları büyütülmedi. Yeni sınırlar ölçümden önce yazıldı.

## 6 · Çalıştırma

T4 seç, tek hücreyi bir kez çalıştır, Drive iznini ver. Ön kontrol geçerse pilot aynı çalıştırmada başlar; aşamalara bölünmüş süre, VRAM, ana bellek ve Drive gecikmesini kendisi yazar. T4 süresi burada ölçülmedi. Kesilirse aynı hücre yalnız eksik işleri yapar.
