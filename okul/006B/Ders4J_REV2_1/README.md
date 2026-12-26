# Dibekgoz 006B · 4J REV2.1

**T4 pilotu tamamlandı.** İki eğitim akışında da öğrenci 11 hazır kanal arasından suyu seçip tuttu. İlk akışta çimeni de denedi ve geri aldı. Kanal türleri, seçme kuralı ve eşikleri araştırmacı belirledi. Öğrenci aday seçimini ve tutma kararını kendi deneyiminden çıkan sayılarla yaptı.

| Ortalama yaşam (adım) | Normal | Su 3 ile başlangıç |
|---|---:|---:|
| F · Donmuş öğrenci | 445,4 | 386,1 |
| U · İhtiyaç payı ve karma eğitim | 567,9 | 517,1 |
| S · Baştan açık su kanalı | 666,5 | 615,6 |
| O · Kendi seçtiği kanal | 643,2 | 605,1 |
| E · Aynı takvimde başka kanal | 584,8 | 526,1 |

384, 448 ve 512. güncellemelerde aynı dünyaların ölçümleri ortalandı. Her ortam ve akışta 1.024 dünya vardı. Akışlar aynı öğrenciden başladı. O, U ve E'yi iki ortamın iki akışında da geçti. Sabit S'nin ortalaması O'dan yüksek kaldı. O ayrıca 17.399.543 sınav geçişi kullandı. Bu ek maliyet eğitim geçişlerine dahil değil.

Normal oyunda demir kazma başarımı F'de %58,3 iken O'da %50,2 oldu. Yaşam kazancı bütün becerilerin korunduğunu göstermiyor. Ana öğrenciye aktarım yapılmadı. Kalıcılık henüz sınanmadı.

## Dosyalar

[Koşu raporu](Ders4J_REV2_1.md) · [Akış tablosu](akis_tablosu.csv) · [Kanal kararları](karar_gunlugu.csv) · [Çalışan kod](Dibekgoz_006B_Ders4J_REV2_1_T4.py) · [Çıktısız defter](Dibekgoz_006B_Ders4J_REV2_1_T4.ipynb)

İlk 4J tasarımı [ayrı tutuldu](../Ders4J/). REV2 konum uyuşmazlığında durdu. REV2.1 iki gözlem arasındaki görüntü kaymasını kullanır ve bağımsız konum kontrolünü sürdürür. Sekiz eğitim kaydında toplam iki görsel düzeltme, sıfır konum hatası var. İlk kesintinin kesin nedeni saptanmadı.

Bu klasörde `python3 test_arsiv.py` ile kaynak eşliği, pilot kimliği, tablodaki farkların yönü ve karar dizisi denetlenebilir. Test eğitim yapmaz. Tam koşu özel üçüncü ders kaydını ve önceki derslerin kaynak düzenini gerektirir. Kaynak dosyadaki ortak Colab yolu yalnız yerel dizin tarifidir. Hesap bağlantıları, özel ağırlıklar, ham dünya dosyaları, oturumlar ve devam kayıtları yayımlanmadı.
