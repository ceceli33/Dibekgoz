# AVUL 0.001 · Görsel çekirdeği yeniden kurmak

01B REV10, önceki deneylerde öğrenilmiş bir görme yolunu kullanır. Bu dağıtım bu yolun eğitimini tekrarlar. Ağırlıkları çalışma sırasında kendi bilgisayarınızda üretir. Ağ bağlantısı, ham konuşma kaydı ya da daha önce kaydedilmiş bir model dosyası gerekmez.

## Hangi katmanlar hangi bilgiyi aldı?

1. **01A REV2, B400** · Öğrenci, renkli rakam kartları, sesin sayısal özeti ve bir simgeyle dört karttan birini seçti. Eğitim 1.200 × 64 seçimden oluşur. Altı konuşmacının ikisi her başlangıçta dışarıda tutulur. Kullanılabilen 4 konuşmacı × 4 rakam × 25 kayıt, 400 ses özeti eder.
2. **01B REV2, B** · Rakamların yanına şekiller eklendi. Eski görme yolunun ağırlıkları donduruldu. Yeni görme katmanı, eğitim adımı başına 48 şekil ve geçmişten seçilmiş 16 rakam panosuyla 960 adımda eğitildi.
3. **01B REV3, W** · Bir pano, üç örnek kartı ve dört yanıt seçeneğini içerir. Yedi kartın çiftler halinde ilişkilerini öğrenen ağ 960 × 64 seçim yaptı. İlk üç aşamanın tarihsel eğitiminde öğrenci yaptığı seçimin doğru olup olmadığına dair **bir bit** geri bildirim aldı. Doğru seçeneğin konumu öğrenciye verilmedi.
4. **01B REV5** · Ne zaman yeniden bakacağını ve hangi gözlemleri birleştireceğini öğrenen öğrenci, 400 × 128 eğitim panosunda sonraki duyumları tahmin etti.

Bunlar REV10'un ihtiyaç duyduğu eski kollardır. Eski deneylerin karşılaştırma kolları ile kullanılmayan sınav kopyaları çıkarıldı. Tarihsel deneylerin tamamını tekrarlamak bu alt paketin kapsamı dışındadır. REV10'un şekil sınavında her 28 baytlık duyumun son 16 baytı nötr kalır. REV10'un sonuçları ses anlama başarısı olarak yorumlanamaz.

Yalnız bu alt aşamaları çalıştırmak için deney paketinin kökünde, temiz bir kopyada `python -B kur_alt.py` komutunu kullanın. `--adet 1` yalnız tek bir başlangıcı üretir ve tam ölçüm yerine geçmez. Çalışma dizininde önceki çıktı varsa üzerine yazılmaz. Tam tekrarı başlatırken temiz bir kopya kullanın. Girdi dosyalarının ve alt modüllerin içerik özetleri [b5/DOSYALAR.sha256](b5/DOSYALAR.sha256) içindedir.

## Kaynak ve değişiklik bildirimi

- **E. Alpaydin ve C. Kaynak (1998)**, [Optical Recognition of Handwritten Digits](https://doi.org/10.24432/C50P49), UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). `bilsem/veri/etiket_tra.npy` ve `etiket_tes.npy` özgün bölümlerin son sütunundan türetilmiştir. Etiketler pano üretiminde kullanılır. `rev2/veri/goz.npy` ve `b2/girdi/rakam.npy` içindeki girişler, 1, 2, 4 ve 7 rakamlarının renkli sürümlerinden elde edilen 12 baytlık görsel özetlerdir. Piksel değerleri renkli kartlara çevrildi. Birincide bölgesel parlaklık ve renk, ikincide bölgesel parlaklık, renk karşıtlığı ve altı açısal ölçü nicemlendi. Bu türevler de CC BY 4.0 ile sunulur.
- **Jakobovski ve katkıda bulunanlar**, [Free Spoken Digit Dataset 1.0.10](https://github.com/Jakobovski/free-spoken-digit-dataset/tree/d6938f9bf1545aa66d8489fc9f1385a7abd64282), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). `rev2/veri/egit.npz` içindeki B dizisi bu kaynaktan türetilmiştir ve **CC BY-SA 4.0** ile sunulur. Dört rakamın 20–44 numaralı kayıtlarından toplam 600 adet 16 baytlık özet içerir. Diğer yuvalar sıfırdır. 8 kHz mono sinyalin etkin bölgesi 25 ms pencere, 10 ms adım ve −27 dB bağıl eşikle seçildi. Ön vurgu sonrası sekiz bantta ölçülen enerji dört zaman aralığında özetlendi. Her ölçü 4 bite nicemlendi. Ham ses ve konuşmacı adları dağıtıma dahil edilmedi.

Bu veri türevlerine ilgili kaynak lisansları uygulanır. Bağlarca kodu [deponun yazılım lisansına](../../LICENSE.md) tabidir. Sentetik şekillerde kare, daire, üçgen ve artı biçimleri kullanılır. [Görsel kodlayıcı](b2/kod/duyu2.py) yalnız RGB değerlerini alır. [Paketleme](bilsem/kod/bellek.py) her iki 4 bitlik ölçüyü bir bayta yazar.
