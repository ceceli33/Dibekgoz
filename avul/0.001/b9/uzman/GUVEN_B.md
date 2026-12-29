# REV9 · Güven seçimi için ikinci aday

> Tarihsel yöntem notu. Bu sürümün dışında kalan eski deney dosyalarına bağlantılar kaldırıldı. [Güncel deney](../../README.md)

İlk geliştirme turundaki karışımın isabeti %84,40, içerik okuyucusunun tek başına isabeti %84,51 idi. Dört ayrı bağlam yanıtında %81,77 ile önceki dörtlü okuyucunun %89,58 sonucunu koruyamadı. Bu değerler geliştirme pilotuna aittir. [B adayı](../kod/guven9b.py) yalnızca bu eksikleri araştırmak için tasarlandı. Başarı koşullarını değiştirmez.

## Ne değişti?

1. [İlk adayın](GUVEN.md) old, free, full ve content yöntemleri aynı sırada korunur. İlk 9.216 bölüm, içerik eğiticisi, başlatma ve kayıp hesabı da aynıdır. Aynı tohum kullanıldığında içerik eğiticisi aynı sayıları üretir.
2. İkinci eğitim aşaması bağımsız 9.216 bölüm kullanır. 1–6 arasında her ipucu sayısına ve iki biçime eşit yer verilir. Ortam tasarımında her bölümün yarı olasılıkla birebir eşlenmesini, yarı olasılıkla önceki serbest düzeni kullanmasını seçtik. Serbest düzen de birebir eşleme üretebilir. Eski serbest düzende ipucu sayısı arttıkça birebir bir dünyayla karşılaşma azalıyordu. Bu dağılım değişikliği bir tasarım tercihi. Hangi olasılığın seçildiği, ipucu sayısı, gizli eşleme, kimlik ve hata bilgisi öğrenciye iletilmez. Geçmişteki gözlemler ve tahmin edilecek gelecek aynı %10–35 bozulma sürecinden geçer.
3. Sorgular birbirini görmez. Gözlenen ipuçlarını ve sonuçları karşılaştıran yeni 20 özet, iki ölçekte benzerliklerden yumuşak yoğunluklar hesaplar. Her bir kaydın çevresindeki toplam benzerlik arttıkça yoğunluğun tersindeki payı azalır. Tamamen aynı kayıtlar aynı kümeye, birbirine uzak kayıtlar ayrı kümelere yakın davranır. Gerçek sınıf sayısı ve gruplaşma biçimi verilmez. Ayrıca dört bellek önerisinin hem ipucu hem karşılık yönünden gözlenen çiftlerle ne kadar uyumlu olduğu 32 sürekli sayı ile incelenir.
4. Eski 84 özetle 52 yeni ölçü, 136 → 32 → 16 → 4 boyutlu bir ağa girer. Çıktılar dört yöntemin toplamı bir olan ağırlıklarıdır. Öğrenme hedefi, karışımın yönüyle bir sonraki bozulabilen duyumun yönü arasındaki kosinüs kaybıdır. Önceki karesel kayıpta tahminin uzunluğu da etkiliydi. Beş geçişle yalnızca ağırlık birleştirici eğitilir. Önerilerin hiçbirine hazır öncelik tanınmaz.

Veri dağılımı, gözlem sayısı, özellikler ve ikinci aşama kaybı birlikte değişti. Pilottaki iyileşme bunlardan herhangi birine tek başına mal edilemez. Birleşim ağı içerik okuyucusunun başarısını ancak diğer kaynaklardan ek bilgi elde edebiliyorsa aşabilir. Yeni durum 6.213 adet Float32, toplam 24.852 bayttır. Önceden öğrenilmiş modeller ve kullanılan 12 duyusal kayıt ayrıca yer kaplar. Birinci adayın 3.521 değerine göre daha pahalıdır.

## Ön denetim

Öğrenci 00 için yalnız önceki eğitim havuzunda denendi. Bir çekirdekli eğitim yaklaşık 4,1 saniye sürdü. Dört ipucuyla 1.024 tekli ve 1.024 bağlamlı eğitim örneğinde kayıt sırasını ters çevirmenin paylara etkisi 0,000002’den, sorguları tek başına hesaplamanın etkisi 0,000003’ten küçüktü. Sonuçlar geliştirme veya ana sınavla birleştirilmez.
