# REV10 · Açık eşleşmeleri dengeleme

REV9 incelemesinde, aynı sonuç birçok kayıtta belirdiğinde yerel desteği toplam görülme sıklığına bölmek bazen yararlıydı. Bu turda iki tarafta da tekrarların etkisini azaltmayı sınadım. Yöntemi değerlendirmeden önce sabitledim.

## Yöntem

Her 28 baytlık paketin mevcut görme katmanından çıkan 32 sayılık etkinliği kullanılıyor. On iki açık ipucunun kendi aralarındaki benzerlikleri A, aynı kayıtların sonuçları arasındakiler B olsun. REV9 ile aynı ölçek ve benzerlik hesabı kullanılıyor.

1. A ve B'nin satır toplamlarının terslerini ayrı ayrı birim toplama getirerek a ve b kütlelerini bul. Birbirine benzer kayıtlar aynı bölgenin ağırlığını paylaşır.
2. E matrisini A ile B'nin matris çarpımındaki her sayının küpü olarak hesapla. Sayısal kararlılık için önce her satırı kendi en büyük değerine böl.
3. t = b ile başla. Sekiz kez u = a / (E t) ve t = b / √(Eᵀ u) işlemlerini uygula. Bölmeler bileşen bazında. İpucu tarafındaki toplamları sabit tutarken sonuç tarafındaki toplamların b dağılımına yaklaşmasını teşvik et. Bu, hedef dağılımı gevşek kısıtlı entropik taşıma hesabı.
4. Tek bir sorgu için A'nın yerine sorguyla ipuçları arasındaki benzerlikleri koyarak yeni bir kanıt satırı oluştur. Elemanlarını t ile ağırlıklandırıp birim toplama getir. Birim uzunluktaki sonuçların ağırlıklı ortalamasını döndür.

Sekiz güncelleme ve karekök sabit tasarım seçimleri. Ağırlıklar yalnızca açık eşleşmelerden hesaplanıyor. Sorgular birbirini göremiyor. Katman eğitilmiyor, depolanmış paket ve hiçbir ağ ağırlığı değişmiyor. Dışarıdan görev, kimlik, cevap seçenekleri, soru türü veya doğru cevap almıyor.

## Yerel kontroller

- 2.048 yapay geçmişe ait 10.240 sorguda geçmiş sırasını değiştirmek, her sorguyu ayrı çağırmak ve toplu işlem sırasını ters çevirmek aynı Float32 sonucunu verdi. Sıfır ve sabit dizilerin çıktıları sonluydu.
- Önceki eğitim bankasında 1.152 geçmiş ve 4.608 gürültülü hedefle ortalama kosinüs benzerliği REV9 için 0,6910 ve bu aday için 0,6659. Yeniden üretim için eski eğitim bankası 0, rastgelelik tohumu 172001, deneyim8.episode(r,h,1024,96,g,t,False,True) çağrısında g sırasıyla 1–6 ve her g için t sırasıyla 0 ve 1. Hedefler yalnızca sonradan puanlamada kullanıldı.
- Açık sonuç dağılımının b'ye ortalama toplam değişim uzaklığı sekiz güncellemeyle 0,3340'dan 0,2623'e indi. Dengeleme amacına yaklaşmak bu eğitim ölçümünde öngörüyü iyileştirmedi. Birden fazla ipucu gerçekten aynı sonuca gidiyorsa sık görülen doğru cevabı da gereğinden fazla azaltma riski var.

Bu kontroller sınav doğruluğu veya ders geçişi hakkında karar vermiyor. REV10 havuzlarını açmadım, sonuçlara göre ayar yapmadım.
