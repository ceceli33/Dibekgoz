# Ders 4H karar sözleşmesi

Sonuçlardan önce kilitlendi. Aynı içerik kodda `KURAL`, `HIPOTEZLER` ve `BIRINCIL` olarak durur, deney kimliğine girer ve ilk ölçümden önce `yapilandirma.json` dosyasına yazılır. Deney `fdb34532aa44`.

## Ölçüler

- **Birincil A:** normal oyunda bölüm başına ortalama ödül. Bölüm sınırı 2.048 adım.
- **Birincil B:** ilk 128 geçişte, ölmeden su > 3 olması. Dünya başına tek ikili sonuç. Aynı geçişte ölüm başarısızlıktır. Erken ölenler ve süresi dolanlar paydada kalır.

## Beş birincil kıyas, bu sırayla

| No | Kıyas | Koşul |
|---|---|---|
| 1 | B: K − F toparlanma | > 0 ve genel ortalama ≥ +3 yüzde puan |
| 2 | A: K − F ödül | > −0,20 |
| 3 | B: K − P toparlanma | > −3 yüzde puan |
| 4 | A: K − P ödül | > 0 |
| 5 | A: K − S ödül | > 0 |

## Hesap

- Aynı dünyada eşli fark. Dört akış eşit ağırlıkta.
- 20.000 yeniden örnekleme: önce akış, sonra seçilen akışta eşli dünyalar.
- Her ölçüde %95; birincil beşte iki taraflı %99 (beş kıyas için Bonferroni).
- Dört akış farkından t(3) %99 (çarpan 5,8409).
- Sırayla bir akış çıkarılarak ortalama.

**Desteklendi:** iki %99 alt sınır da marjın üstünde, dört tek akış çıkarması da marjın üstünde; 1. kıyasta ayrıca nokta koşulu.
**Marjın altında:** iki %99 üst sınır da marjın altında.
**Belirsiz:** kalan her durum. Eşitlik veya başarısızlık anlamına gelmez.

## Ne söylenebilir

| Durum | Cümle |
|---|---|
| 1, 2, 3 desteklendi | Yeni uyumla birlikte eski performans korunmuş olabilir. |
| 4 desteklenmedi | K'nın olağan PPO'ya koruma üstünlüğü söylenmez. |
| 5 desteklenmedi | K'nın sonuç düzeltmeli tekrarı geçtiği söylenmez. |
| P'nin A ödül kaybı gösterilmedi (P−F'nin %95 bootstrap ve t üst sınırları < 0 değil) | Unutmanın önlendiği söylenmez. |
| T kötüleşti | Tek başına K lehine kanıt sayılmaz. |

## Zarar

A veya B'de K − F yaşam farkının %95 üst sınırı (bootstrap veya t) −20 adımın altındaysa hüküm **ZARAR UYARISI** olur ve olumlu genel öneri durur. Uyarı olmaması zarar olmadığını göstermez. F'de en az %80 olup K'da en az 5 puan düşen beceriler ayrıca yazılır.

## İkincil

P−F, K−T, S−P; iki ortamda yaşam, 22 beceri, ilk içme, düşük ihtiyaç, hasar, üretim. A'da doğal su krizleri suyun son görülme zamanına göre, paydalarıyla. Hiçbiri ana hükmü değiştirmez ve yön bilgisinin kullanıldığını göstermez.

## Teknik hata

Eksik, fazla, yinelenen, yer değiştirmiş veya başka ağırlığa ait parti; uyuşmayan sayaç, başlangıç, deste veya yuva; sonlu olmayan sayı; kaynak değişimi. Bu durumlarda hüküm üretilmez.

**Hiçbir sonuçta ana öğrenciye aktarım yoktur.**
