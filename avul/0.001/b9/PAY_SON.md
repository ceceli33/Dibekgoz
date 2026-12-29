# C okuyucusunun öğrendiği pay işe yaradı mı?

> Tarihsel yöntem notu. Bu sürümün dışında kalan eski deney dosyalarına bağlantılar kaldırıldı. [Güncel deney](../README.md)

Bu ek incelemede yalnız dördüncü geliştirme havuzu ve 00–03 numaralı dört donmuş öğrenci kullanıldı. Her sütunda aynı 1.536 sorunun bir sürümü var. Öğrenci başına 96 aile ve aile başına dört soru. A, B ve C'nin yeniden hesaplanan isabetleri kayıtlı pilotla aynı çıktı.

| Okuyucu | Sabit | Değişebilir |
|---|---:|---:|
| A | 1.381 · %89,91 | 848 · %55,21 |
| B | 1.324 · %86,20 | 962 · %62,63 |
| A ve B eşit pay | 1.360 · %88,54 | 897 · %58,40 |
| C’nin payları başka aileye kaydırılınca | %88,35 | %60,56 |
| C kendi payıyla | 1.352 · %88,02 | 942 · %61,33 |

A ve B'nin aynı açık çekimlere verdiği ağırlıklar karıştırıldı. İlk kontrolde her karta yarı yarıya pay verildi. İkinci kontrolde C’nin her panoya verdiği yedi payı bir arada tuttuk. Aynı öğrenci ve aynı sahne içinde dört soruluk aileleri döndürerek bir ailenin payını sırayla diğer 95 aileye uyguladık. Tabloda 95 döndürmenin ortalaması var. Bunlar ayrı sınav sayılmaz.

- Sabit sahnede C eşit paya göre 5 yanlışı düzeltti ve 13 doğruyu bozdu. Kaydırılan paylardan 0,33 puan geride kaldı.
- Değişebilir sahnede C eşit paya göre 63 yanlışı düzeltti ve 18 doğruyu bozdu. Kaydırılan paylardan 0,76 puan öndeydi. Her dört öğrencide de iki kontrolün önündeydi.
- C’nin A’ya verdiği ortalama pay sabitte %34,24, değişebilirde %32,86 idi. Değişebilir sahnede eşit paya göre farkın önemli bir kısmı, paylar başka sorulara dağıtılınca da korundu. Bu yüzden kazancın tamamını anlık seçime bağlayamayız. A tek başına sabitte, B tek başına değişebilir sahnede C’yi geçti.

Bu teşhis, önceki geliştirme bölümlerinin sonradan yeniden sayımıdır. Yeni eğitim yapılmadı. Son sınavlar kullanılmadı. Dört başlangıçla genel üstünlük veya doğru sahne türünü kendiliğinden bulma sonucuna varılamaz.

## Yeniden sayım

Arşivdeki tekrar komutuna hedef olarak `kontrol` verildiğinde, arşiv kökünde `python -B b9/sonra/pay_incele.py kontrol/c` çalıştırılır. Bu dizinde 00.npz ile 03.npz arasındaki C adayları ve pil4.json gerekir. Denetim kodu yalnız dördüncü havuzu açar.
