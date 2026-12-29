# AVUL 0.002 · Arşivden üç denetim

Bu not önceki deneylerdeki sonuçları uygulama önerilerinden ayırır. Buradaki sayılar 0.002 sınavının puanlarına katılmaz.

## 1. Doğru sıralama, iki durumda da isabetli karar vermeyi garantilemiyor

AVUL 01B REV6'da bağlı bellek H ikizlerin %85,15'ini doğru sıraladı. Gerçek değişimlerin yalnız %48,31'ini yakaladı ve geçici hataların %96,08'ini reddetti. İki kola özdeş gözlemler verilince kararları eşleşti. REV7'de sonucun gizli nedeni farklı ama tüm paketleri özdeş iki kontrolde de doğruluk %50 oldu. Bağlarca paketlerinin aynı kaldığı yerde ayrım için duyusal kanıt yoktur.

**Uygulama.** İki ayrı %80 eşiğini koru. Son görüntüsü aynı çiftleri ve iki ek görüntüsü de aynı çiftleri ayrı göster. Tüm görünen geçmiş aynıysa tahminlerin aynı kaldığını denetle, hiçbir çifti dışarıda bırakma. Akışa özgü bozulma olasılığı p, 0,03 ile 0,42 arasında düzgün dağılır ve iki bozulma p verildiğinde bağımsızsa, iki ek bakışın da özdeş olduğu beklenen pay E[p²] = 0,0633 olur. Bu grupta dengeli doğruluk en çok %50 olduğundan tüm çiftlerde beklenen dengeli doğruluk tavanı %96,835'tir. Bu hesap belirli bir örneklem için kesin sınır koymaz.

Kaynaklar · 01B REV6 AVUL_SON.md, “Sıralama ile tek başına karar arasındaki fark” ve 01B REV7 AVUL_SON.md ile KESIF.md.

## 2. Yeniden bakmanın kazancı, bakışları tartmanın kaybını örtebilir

01B REV8'de değişebilir sahnede yeni bakış seçimi eski okuyucuyla 2,85 yüzde puan kazandırdı. Aynı 9.216 soruda ve birebir aynı 28 baytlık paketlerde yeni okuyucu 626 yanlışı düzeltti, 1.108 doğruyu bozdu. Net kayıp 482 soru oldu. Eski görev ilk anı hatırlamaktı.

**Uygulama.** 0.002'de tek ve iki ek gözlem sonrasındaki kararları dışarıdan aynı sorguda eşleştir. Son kartı kopyalamaya ve önceki tahmine karşı kaç yanlışı düzelttiğini, kaç doğruyu kaybettiğini iki olay türünde ayrı ayrı say. Öğrenciye hata işareti geri verme.

Kaynak · 01B REV8 AVUL_SON.md, “Yedi kartlı şekil panoları”.

## 3. Geçmiş güvenin değişime uyum maliyeti

QHM 119 tur 03'te iki kaynağın yalnız 16 olaydan birinde ayrıştığı koşulda, sadece ayırıcı kanıtla güncelleme sabit kaynakta 3.072 sorgunun 2.950'sini doğru yanıtladı. Karşılaştırma kolu 2.700 doğru verdi. Güvenilir kaynak değişince sıralama tersine döndü. Aynı sayılar 2.443 ve 2.624 oldu.

**Uygulama.** Son duyumu görmeden önce üretilen tahmini kaydet. Duyum geldikten sonra hesaplanan geçmiş tahmin hatalarının katkısını anlamak için geliştirmede hata geçmişini devre dışı bırakan eş bütçeli bir kontrol kullan. Aynı görüntünün tekrar hesaplanmasını yeni bağımsız kanıt sayma. Bu karşılaştırmayı sürüm eşiğine sonradan ekleme.

Kaynaklar · QHM 119 tur 03, 03.json, 1/16 koşulu ve QHM 120 GECMIS.md.
