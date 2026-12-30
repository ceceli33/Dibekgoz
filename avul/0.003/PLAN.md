# AVUL 0.003 aday araştırması · 30 tur, 15 uzman

Burada tanımlanan sınavlar proje içinde üretilen görsel ilişki problemleridir. Bir kurumun resmi sınavı ya da çocuklara göre normlanmış bir zekâ testi değildir. Bu araştırma 0.001 ve 0.002'yi değiştirmeden bağımsız adayları karşılaştırır. Önceki eğitimlerde bir bitlik geri bildirim kullanıldı. Bu adaylar yalnız gözlem vektörlerini ve hemen ardından gerçekleşen veya ortamın gizlediği görselin temsilini alır. Bu, hedef görüntüyle denetlenen tahmindir. Testte doğru şık, kural, soru kimliği ve hedef hiçbir öğreniciye verilmez.

## Ölçme

Aynı model, aynı 12 konumlu pano ve aynı 28 baytlık resim kodları. Görsel çekirdek her resmi 32 sayıya çevirir. Boş yerler ağın iç etkinliğinde sıfırdır. Her resmin girdisi tek bir paket, ses bölümü nötrdür. Pano yerleşimi görünür, gizli kural etiketi yoktur. Dağılım ve yerleşim ipucu verebilir. Dış puanlayıcı, hedefin eğitim çiziminden farklı çizilmiş dört seçenekle tahmin arasındaki kosinüsleri karşılaştırır. Seçenekler karıştırılır. Tam eşitlik isabetsiz sayılır. Öğrenci seçenekleri bile görmez.

1. Örüntü devamı · 2–5 farklı karttan oluşan tekrarın sonraki terimi en az %90.
2. Eksik parça · dizinin içinde rastgele gizlenen kart en az %85. Bir görselin piksel düzeyinde onarımı ölçülmüyor.
3. Renk ve şekil dönüşümü · dört görsel örnekten bir yeni çifte aktarım en az %85.
4. Miktar ilişkisi · 1–8 noktayla gösterilen toplam veya mutlak farkın yeni bir çiftte tahmini en az %80. Noktaların alanı değiştiğinden soyut sayma iddiası yoktur.
5. Görsel matris · satır ve sütunda ayrı özellik değişen 3×3 panonun son kartı en az %80.
6. Saklı kural bileşimi · ayrı örneklerle gözlenen renk ve biçim işlemlerinin eğitimde birlikte görülmeyen eşlemesi en az %75.
7. Az örnekli aktarım · üç örnekle yeni renk ve biçim eşlemesi en az %75. 0, 1, 2, 3 ve 5 örnekteki eğri tanı amacıyla ayrıca verilir. Örnek sayısına göre önerilen ara hedefler %25, %50, %65, %75, %85.
8. Yeniden değerlendirme · bir örnekten sonra hatalı olan tahminlerin en az %80'ini düzeltebilme. Ağ ilk tahmininden sonra iki örneği birlikte istemeyi veya mevcut tahmini korumayı öğrenir. İstemediği halde yanlış kalanlar da paydadadır. Hiç ilk hata yoksa bu test sonuçsuzdur. Doğru cevap veya hata bildirimi yok. İlk doğruların bozulması, net değişim, eşit maliyetli rastgele isteme ve tümünü açma ayrıca gösterilir. Tek ek okumanın bedeli 0,05 kosinüs puanı. Gözlem kararı için ayrı eğitim akışları.

Her iki son sınavda ayrı ayrı sekiz alt sınır ve %80 eşit ağırlıklı ortalama, önceki sürümlerin temiz tekrarı, sızıntı kontrolleri ve dosya tekrarları birlikte aranır. Bir koşul bile karşılanmazsa 0.003 yayımlanmaz. Boşlukların sunumu ve soru üretimi ortam kodundadır. Öğrencide önceden yazılmış problem çözümü, elle seçilmiş işlem, gizli etiket veya kura cevabı olamaz. Sembol sayımı, şıklar ve kural tanımları yalnızca üretim/ölçüm içindir.

## Sıra

01–05 · Koruma, veri ayrılığı, görme okuması, soru denetimleri ve basit karşılaştırmalar.
06–10 · İlk modeller, Transformer, anı ve hata analizi.
11–15 · Alternatif mekanizmalar ve gelişim tekrarı.
16–20 · Zayıf alanlar, örnek isteği, az örnekle aktarım, geliştirme önerilerini tekrar sınama.
21–25 · Aday seçimi ve karşılaştırma, ipucu kontrolleri, sayısal ön denetim ve kilit.
26–30 · İki ayrı yeni sınav, karşılaştırma, bağımsız tekrar ve karar.

İlk tasarımda sorgu konumu yanıtı ele verebildiği için örnekler kullanılmadan değiştirildi. 0 eğitim, 1–3 geliştirme havuzu. Son iki havuz 4 ve 5 yalnız kilit sonrasında üretilecek. Her yeni havuz 24 sınıf × 32 ayrı resim. Son sınavda her alanda ve havuzda 12 öğrenci × 256 soru. Aynı sorularla karşılaştırma. %95 aralıklar öğrenci düzeyinde 10.000 tekrarla. Aynı öğrenciler ve ortam ailesi kullanıldığından bağımsız laboratuvar tekrarı sayılmaz.

Öğrenme adaylarında aynı veri sırası, birim vektör hedefi, Adam ve ortak işlem tavanı kullanılacak. Transformer ile esas karşılaştırma 118.272 baskın matris çarpımı birimi/örnek tavanıyla, aynı sunum sayısında. Tam işlemci süresi, parametre sayısı ve bütün işlemler eşit sayılmaz. Öğrenicinin başarısı proje içindeki görsel görevlerle sınırlıdır. Nihai aday geliştirme 3'te en düşük eşik farkı en yüksek modeldir. Sonra ortalama, sonra küçük parametre boyutu. Birincil kıyas Transformer ve yalın yöntemler aday seçimine girmez. Her iki finalde aynı aday ve eğitim ayarları kullanılır. Son test sonucundan yeni kural veya model çıkarılıp tekrar sınanmaz.
