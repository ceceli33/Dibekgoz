# REV9 · Hangi bellek daha yararlı?

> Tarihsel yöntem notu. Bu sürümün dışında kalan eski deney dosyalarına bağlantılar kaldırıldı. [Güncel deney](../../README.md)

[REV8’in ayrıştırma deneyi](../../b8/OZGUR_SON.md) dört ayrı yanıt gerektiğinde eski seçimin 4.066, yeni seçimin 3.546 doğru verdiğini gösterdi. İki ortak yanıtta sıra tersine döndü ve doğru sayıları 2.732 ile 3.695 oldu. Hangi yanıt düzeninin bulunduğunu söylemeden, yalnız gözlemlerden farklı kaynaklara güvenmeyi öğrenip öğrenemeyeceğini sınamak istiyoruz.

## Öğrencinin gördükleri

[Öğrenci](../kod/guven9.py) her bölümde açık 12 ipucu ve gözlem çiftini, sonra tek bir sorguyu alır. Başka sorular, cevap adayları, bölüm tipi, doğru eşleşme ve hata bilgisi verilmez. Ağ yeni kimlikler kullanmaz. 28 baytlık Bağlarca duyumlarından önceki donmuş ağın çıkardığı 32 bileşenli etkinliklerle çalışır. İki bileşenli ipucunun birleştirilmesi önceki deneydeki biçimdedir.

Sırasıyla dört kaynak karşılaştırılır.

1. **old** REV7’nin seçtiği dört çift ve kendi okuyucusu.
2. **free** REV8’in seçtiği değişken sayıda çift ve kendi okuyucusu.
3. **full** Aynı REV8 okuyucusunda 12 çiftin tümü.
4. **content** Her kaydın sorguya ve açık geçmişteki diğer kayıtlara benzerliğinden o kayda verilecek payı öğrenen yeni okuyucu.

Son iki kaynak tüm kayıtlara eriştiği için birleştiriciye de 12 kayıt gerekir. Daha az hafızayla çalıştığı iddia edilmez. Okuyucu, her sorgu için dört yönün ağırlıklı ortalamasını döndürür. Paylar hangi kaynağın etkili olduğunu gösterir. Bunlar doğru olma olasılığı değildir. Aynı yöne yakın yanıt veren iki yöntemin payları farklı olsa da sonuç değişmeyebilir.

## Öğrenme kuralı

İlk aşamada 9.216 bölüm, ikinci aşamada ayrıca 6.144 bölüm üretilir. Her aşama [önceki eğitim ortamında](../../b8/kod/deneyim8.py) birden altıya kadar ipucu ve her iki ipucu biçimini eşit sayıda ele alır. Bölüm başına dört rastgele ve tekrarlı sorgu vardır. Sonraki karşılıklar geçmişle aynı %10–35 bozulma sürecine tabidir. Eğitimin kaynağı tek bir sonraki duyumdur. Ortamdaki gizli doğru, güven puanı, yöntem tercihi veya örneğin bozuk olup olmadığı öğretim hedefi olarak kullanılmaz. Her iki katman da gelecek duyumun birim yönüne ortalama kare uzaklığı azaltır. Eski seçici ve okuyucular güncellenmez.

- Yeni okuyucu, sorgu ve kayıtların benzerliğiyle birlikte aynı bölüm içindeki ipucu ve sonuç benzerliklerinin dağılımını alır. Kayıtların eski ve yeni seçimlere dahil olup olmadığı da açıktır. Her kayıtta aynı küçük ağ çalışır. Girdi 24 sayı, ara katmanlar 24 ve 12, çıktı bir sayıdır. 12 çıktı normalleştirilir, bu ağırlıklarla karşılıkların ortalaması alınır. Üç eğitim geçişi yapılır.
- Birleştirici, kayıtlardaki dağılımları, dört yönün izlerle ve birbirleriyle ne kadar uyuştuğunu ve çağrılan ortalamaların uzunluklarını alır. Girdi 84 sayı, ara katmanlar 24 ve 12, çıktı yöntem başına bir puandır. Dört eğitim geçişinde yeni okuyucu da sabittir. Bellek kaynakları için ağırlıklar ayrı sorgular arasında aktarılmaz.
- Benzerliği iki ölçekte incelemek, görünür ipucu ve karşılıkları ayrı ele almak, sırasız özetler, yöntem havuzu, ağ boyutları ve kayıp türü tasarım tercihleridir. İki ölçekte de ortak formül exp(t × (kosinüs − 1)), t değerleri 4 ve 16. Katı eşleştirme sınırı yoktur. Parametre dosyasındaki sıralama önce yeni okuyucu sonra birleştirici şeklindedir. Her birinin sekiz dizisi ortalama, ölçek ve üç katmanın ağırlık ile sabit terim çiftleridir. Toplam 3.521 Float32 sayı 14.084 baytlık ek durum tutar. Eski modeller, ham gözlemler ve geçici hesaplar hariçtir.

## Yanlış anıyı geri çekmenin sınırı

Sonradan düzeltilen görüş, açık kanıtlar değişince bir yanıtın etkisinin artıp azalmasıdır. Bu öneride kayıtlar fiziksel olarak silinmez. Ağırlıklar sınavda dondurulur. Bir yöntemin yanlış ilk kararı düzeltmesi için aynı sorunun iki farklı geçmişinde düzeltilen ve bozulan yanıt sayıları ayrıca karşılaştırılmalıdır. Tam yöntemi, tek tek dört kaynakla ve aynı soru yerine başka soruların paylarını kullanan okumayla karşılaştırmak yararlı olacaktır. Yeni okuyucu tek başına iyiyse tüm kazancı güven seçimine bağlamamak gerekir.

Duman testinde yalnız önceki eğitim havuzunda yeni rastgele öykülerle öğrenci 00 denendi. Tek iş parçacığında eğitim yaklaşık dört saniyeydi. Testte kullanılan dört ipucu tipli 1.024’er yeni eğitim bölümünde sıra tersine çevrildiğinde paylardaki en büyük sayısal fark 0,000001’den, her soruyu tek başına sorunca 0,000003’ten küçüktü. Bunlar sınav sonucu sayılmadı.
