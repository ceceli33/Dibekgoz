# Ders 4H planı · Eski beceriyi koruyarak yeni ihtiyaca uyum

25 Aralık 2026 · Ölçümden önce sabitlendi. **Bu belgede 4H sonucu yoktur.** Deney kimliği `fdb34532aa44`, kod özeti `a8ae6a8e4b405908`.

## Soru

Dibekgoz önce normal oyunu biliyor (A). Sonra her bölüme su 3 ile başlayan dünyalarda öğreniyor (B). Ardından hiçbir ek güncelleme almadan yeniden normal oyunda ölçülüyor (A). Kendi eski kararlarını sınırlı sayıda yeniden çalışması, B'yi öğrenmesine izin verirken A'daki becerisini koruyor mu?

Yalnız beceri koruması sınanır. Mimari, ödül, fizik ve 17 eylem değişmez.

## Doğrulanan kaynaklar

| Kaynak | Sonuç |
|---|---|
| son.npz ve ders_0003.npz | talimattaki SHA-256 ile aynı (`4bd0ab17…0445`) |
| Ağırlık, 34.994 güncelleme, 286.670.848 geçiş, Adam 279.952, 97.618 parametre | kayıtla aynı |
| 4F koşusu `289be4a5378d`, TAMAM.json ve iç zarfı | aynı |
| 4F'nin T4'te çalışan kodu ile teslim edilen kodu | bayt bayt aynı (`e0b671ee…a80`) |
| 3. dersin resmî 64 + 64 dünyası | kayıtta dünya başına 46 alan var; T4 ön kontrolü yeniden üretir |

QHM TEST003–006 raporları yalnız yöntem gerekçesi olarak okundu. Kod, veri, ağırlık veya dosya taşınmadı; hücre QHM'ye erişmez.

## Akış

1. **Ön kontrol** (geçici klasör): resmî dünyalar, özgün PPO ile sıfır katsayılı P'nin eşliği, çekirdek sınamaları, temiz süreç, hız ve bellek.
2. **F ölçümü:** akış başına 256 A ve 256 B dünyası.
3. **Her akışta:** donmuş öğrenci 96 ayrı normal dünyada birer bölüm oynar, dünya başına bir karar RAM'e alınır; P, K, S, T aynı başlangıçtan 64'er PPO güncellemesi öğrenir; 96 kayıt ve hedefler silinir.
4. **Temiz süreç:** dört kol, dört akış, aynı A ve B dünyaları. Süreçte yalnız ağırlıklar, 64 yuva ve 006A tohumu vardır.
5. **Karar ve rapor.**

| Kol | Eski karara uygulanan hedef |
|---|---|
| F | donmuş kaynak, öğrenme yok |
| P | aynı hesap, katsayı 0 |
| K | kendi eski olasılık dağılımı (birincil) |
| S | aynı dağılım; yalnız yapılan eylemin logitine 0,5 × standart avantaj eklenir |
| T | başka bir eski kaydın dağılımı; sabit, kendine eşleşmesiz |

Kayıp: özgün PPO + 0,05 × KL(hedef ‖ güncel dağılım). Tek gradyan, tek kırpma, tek Adam adımı. Güncelleme başına 8 ayrı eski karar, toplam 512 sunum.

## Deneyim

| | Geçiş |
|---|---|
| Kol başına yeni öğrenme | 524.288 |
| Toplam yeni öğrenme | 8.388.608 |
| Eski karar yeniden sunumu | 8.192 |
| Eski kayıt toplama ve değerlendirme | öğrenmesiz, ayrı sayılır |

## Kod kararları

- PPO çekirdeği, ağ, oyun ve ölçüm 4F'den bayt bayt alındı. Yeni güncelleme işlevi yalnız üç şey ekler: B başlangıcı, yuva yazma maskesi, eski karar terimi.
- **B başlangıcı** tek işlevdedir; ilk doğum ve otomatik yeniden doğum onu kullanır. Yalnız su değişir, ilk gözlem değişen durumdan üretilir.
- **Ölçümdeki dört ek:** başlangıç suyu, ilk kez ölmeden su > 3, oyunun kendi su içme başarımı, B anahtarı. A'da 4F ölçümüyle aynı sonucu verdiği ön kontrolde denetlenir.
- **İlk içme** başarım kaydından okunur. Gözlemdeki su artışı, aynı adımda susama düşüşüyle silinebildiği veya su 9 iken görünmediği için tek başına yeterli değildir.
- **64 yuva** bütün kollarda okunur ama yazılmaz. 3. dersin olağan eğitiminde yazılırdı; bu bir deney kısıtıdır.
- **Uyanık aday** koşulunda oyuncu her bölüme uyanık başladığından yedek dünyaya gerçekte ihtiyaç beklenmez; yol yine de sınandı.
- **Devam kaydı** her sekiz güncellemede, iki dönüşümlü dosyaya yazılır. 96 kaydın yalnız özeti ve toplu istatistiği yazılır. Kesintide kayıtlar yeniden üretilir; ayrık alanlar birebir, ondalık özetler 1e-3 içinde aynı değilse deney durur.
- **Aynı programın tekrarı:** T4 aynı eğitim çağrısını birebir yinelemezse o denetimlerde tam sayılar birebir, ondalıklar 1e-4 içinde istenir. Kural ölçümden önce konuldu ve sonuç raporda yazılır.

## Çözünürlük: önceden bilinen sınır

4F'nin gerçek dört akışında kollar arası A ödül farkının akış standart sapması ortalama 0,19'du (4F'de 48 güncelleme, 256 dünya). Bu saçılım sürerse t(3) %99 aralığının yarı genişliği yaklaşık 0,54 ödüldür. Yani:

- 2. kıyas (K−F > −0,20), gerçek kayıp sıfır olsa bile büyük olasılıkla **belirsiz** kalır; geçmesi için K'nın A'da F'den yaklaşık 0,35 veya daha yüksek ödül alması gerekir.
- 4. ve 5. kıyas için fark yaklaşık 0,54'ü aşmalıdır.
- Yaşam için aynı yarı genişlik yaklaşık 82 adımdır.

Bu bir ön hesaptır, 4H sonucu değildir. Marjlar ve akış sayısı talimattaki gibi bırakıldı.

## Süre

4F'nin gerçek T4 ölçülerinden tahmin: güncelleme 0,48 sn, 64 dünyalık parti 5,8 sn. Eğitim ≈ 10 dk, değerlendirme ≈ 17 dk, ön kontrol, derleme, eski kayıt ve rapor ≈ 15–25 dk. Toplam **yaklaşık 45–60 dakika**. Kesin tahmini ön kontrol yazar.

## Kesinti

Aynı hücre yeniden çalıştırılır. Biten işler doğrulanır, yalnız eksikler yapılır. Biten deney yalnız raporu açar. Başka makinede yarım kalan oturumun kilidi 15 dakikada düşer.
