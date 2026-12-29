# REV9 · Eski yanıtı unutmak, yeni yanıtı öğrenmek için yeterli mi?

> Tarihsel yöntem notu. Bu sürümün dışında kalan eski deney dosyalarına bağlantılar kaldırıldı. [Güncel deney](../README.md)

Bu ek denetim ilk iki sınav bittikten sonra yalnız havuz 2 ve havuz 3 üzerinde yapıldı. [Öğrenci](kod/ortak9b.py) ve [asıl sınav](kod/olc9.py) değiştirilmedi. Yeni bir geçiş ölçütü eklenmedi.

## Denetim düzeni

Her bölümün ilk 12 gösteriminde dört ipucu var. Birinin üç karşılığı da yanlış. Doğru başlayan kontrol kopyasında aynı ipucunun üç karşılığı da doğru. Ardından gelen iki grupta yine 12’şer gösterim var. Her karşılık %20 olasılıkla bozulabiliyor. Sorulan ipucunun bu altı yeni gösterimi de hata taşıyabilir. Hiçbir aşamada öğrenciye önceki hatası işaretlenmiyor. Sorular yeni çizimlerle soruluyor.

İki grubu ilk bağlamda yazmaya, aynı ipuçlarını ve görüntüleri beşinci bir bağlamda yazmaya veya iki güncellemeyi tümüyle atlamaya göre üç kopyayı karşılaştırdık. Sonra hepsinde aynı üç ilgisiz bölümü aynı sırada yazdık. Sınavın asıl bağlamını kullanarak son kez sorduk. Ayrı bağlam kontrolü, ilk bağlamdaki çizim stilini koruyup bağlamı belirleyen görüntünün türünü değiştirdi. İlgisiz bölümlerin bağlamlarıyla çakışma yoktu.

## İlk yanlışlar ne oldu?

9.216 akışta yanlış eşleşmeyle başlayan kopyaların ilk sorgusunda 9.215 yanlış, bir doğru çıktı. İlk doğruyu düzeltme hesabına almadık. Doğru başlayan kontrol kopyalarından 9.183’ü başlangıçta doğru yanıt verdi.

| İki yeni gösterim grubu | Hemen düzelen | Üç bölüm sonra düzelen | İlk yanlış karşılığı yine veren | Kontrolde korunan doğru |
|---|---:|---:|---:|---:|
| Aynı bağlama yazıldı | 7.904 | 7.900 (%85,73) | 663 | 8.648 (%94,17) |
| Farklı bağlama yazıldı | 13 | 22 (%0,24) | 9.140 | 9.139 (%99,52) |
| Yazım atlandı | 0 | 7 (%0,08) | 9.178 | 9.153 (%99,67) |

Asıl kolda havuz 2’de 4.608 yanlıştan 3.911’i, havuz 3’te 4.607 yanlıştan 3.989’u düzeldi. Aynı toplamları ilkinde ayrı bağlam 12, yazımsız kontrol 2 kez, ikincisinde ayrı bağlam 10, yazımsız kontrol 5 kez yakaladı. Her iki havuzun 12 başlangıcının tamamında düzeltme bakımından aynı bağlam üstün oldu. Aynı başlangıçlar tekrar kullanıldığı için toplamları ayrı 24 bağımsız öğrenci gibi yorumlamıyoruz.

**Eski yanıtın kendiliğinden unutulması sonucu açıklamıyor.** Aynı ipucunun yeni karşılıklarını özgün bağlamında görmek belirleyici oldu. İki grubu atladığımızda yazılan diğer üç bölüm çoğunlukla eski yanlışı olduğu gibi bıraktı. Düzeltmenin de bedeli var. Başta doğru olan kontrol kopyalarında aynı bağlam güncellenince 535 doğru, güncelleme atlanınca 30 doğru kayboldu. Öğrencinin bilinçli olarak hatasını teşhis ettiğini veya hangi anıyı gözden geçireceğine kendisinin karar verdiğini bu deney göstermiyor. Yeni kanıtı ve yazım zamanını ortam sağlıyor.

## Denetim

Betik özgün sınavı üç kez çağırır. Dış denetçi, yalnız karşılaştırma kollarında iki gösterim grubunun yazımını değiştirir. Özgün koldaki sekizer ölçümün 12 başlangıç ve iki havuzdaki toplam 192 değeri dosyalardaki sonuçlarla birebir eşleşti. Her kolda ilk cevap ve soru etkinliklerinin aynı kaldığı doğrulandı. Son düzeltme kararlarında üst puan eşitliği yoktu. Bu tablodaki toplamlar soru sayısına göre ağırlıklıdır. Ana raporun oranları başlangıçlara eşit ağırlık verir.

Arşiv kökünden tekrar için `python -B b9/sonra/onar_incele.py` çalıştırın.
