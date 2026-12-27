# Dibekgoz · 006B · Ders 4K REV2.1

**İhtiyaç geri gelince iki kopya da yeniden eğitime başladı.** 2.048 eşleştirilmiş dünyada öz yönetimli kopya ortalama 582,57 adım, bekleyen kopya 500,05 adım yaşadı. Fark +82,51 adım (%16,50). Ortalama oyun ödülü sırasıyla 16,92 ve 16,93 oldu. Bu pilotta daha uzun yaşam bütün becerilere yansımadı.

[Önceki 4K deneyleri](../Ders4K/) · [Sayısal denetim](denetle.py) · [Maliyet](maliyet.csv)

## Deneyin durumu

27 Aralık 2026 · Tesla T4 · Yaklaşık 119 dakika · 23.168 harita, çakışma yok. Ana öğrenciye veya kişisel bireye aktarım yapılmadı.

281 iş kaydedildi. Rapor üretilirken bir dosya adındaki Türkçe harflerin iki eşdeğer Unicode yazımı farklı iş sayıldı. Özgün kayıtlar korundu. Dosya adı ile iç kimliğin eşdeğerliği, deney, deneme, ortam ve 281 işin dosya özetleri doğrulandı. Kayıtlardan eğitim tekrarlanmadan rapor çıkarıldı. İki ayrı denetleyici H0–H8 kararlarında uzlaştı. **Özgün koşuda son kapanış işareti yok.** Ağırlık ve devam dosyalarının kapanış kontrolü tekrarlanmadı. Bu arşiv toplu ölçüm ve kararları belgeliyor.

H0 tarihsel düzeltmedir. [4K-C](../Ders4K/C.md) için yedi sayısal karşılaştırma tekrar elde edildi. İki akışta da geri dönüşten sonra uyanış ve eğitim sayısı sıfırdı. REV2.1 ayrı bir pilot ve farklı bir sınama düzeni kullandı.

## Sekiz soru

| Soru | Karar | Dayanak |
|---|---|---|
| H1 · Zamanında uyanma | Desteklendi | İlk evre 64. ve 96. blokta bitti. 96. ve 160. bloklarda uyanış, öncesinde sıfır yanlış alarm görüldü. |
| H2 · Gerçek eğitim | Desteklendi | 97. ve 161. bloklarda ham ortak ağırlık değişti, norm pozitifti, öğrenme sayacı 1 ve Adam sayacı 8 arttı. |
| H3 · Beklemeye göre uyum | Desteklendi | Eşli log yaşam farkı +0,1153. Düzeltilmiş aralık [+0,0633, +0,1674]. |
| H4 · Başka eğitim sonrası kalıcılık | Yetersiz kanıt | +0,0942 [+0,0421, +0,1463]. Aralık pozitif, nokta tahmini önceden belirlenen +0,100 sınırının altında. |
| H5 · Kıtlıkta korunma | Desteklendi | Bir akışta 64 blok sonrası geri yükleme, ötekinde sıfır eğitim. Her iki son kopya da başlangıçla aynı ağırlıkta. |
| H6 · Ne zaman öğrenileceğini öğrenme | Yetersiz kanıt | Defter, boş ve eş sayıda rastgele seçimleri geçti. Yalnız anlık ihtiyacı kullanan rakibe karşı üstünlük doğrulanmadı. |
| H7 · Düşük maliyetli öz sınav | Desteklendi | Dört koşuda ayrı bütçe sınırı sağlandı. Kısa sınavla defter 5 zararın tümünü yakaladı ve 3 yararı korudu. |
| H8 · Geçici yapıdan ortak ağa aktarım | Yetersiz kanıt | Su konumu parçası çıkarılınca üç karşılaştırmanın da aralığı sıfırı içerdi. |

Akışlar aynı öğrenciden türedi. Her birinde eşli dünya farkı **log(1 + yaşam)** üzerinden alındı. H3, H4 ve H8 için iki akışta da pozitif yön, ortalamada en az +0,100 ve alt sınırın sıfırdan büyük olması gerekiyordu. Normal yaklaşımda %95 aralık sekiz iddia için Bonferroni ile düzeltildi. Aralıklar eğitim tekrarları arasındaki değişkenliği kapsamıyor. Aynı tarifle yinelenen dört eğitimde mutlak fark 0,003–0,088 oldu. Aritmetik ortalama ve yüzde değişimleri ayrıca gösteriyoruz.

## Yeniden öğrenmenin getirisi

DÖNÜŞ akışında başlangıç Z, 4K-A’da ihtiyaç payı kesilince gerileyen kopyadır. Ortam ilk evreden sonra ihtiyaç sinyalini geri verdi. Dört saklı başlangıç türü A normal, B susuz, C aç, D hem aç hem susuz doğumdur. Her akışta 1.024 dünya kullanıldı.

| Kol | Eğitim blokları, akış 1 / 2 | Ortalama yaşam | Ortalama ödül | İki akışta iç geçiş |
|---|---:|---:|---:|---:|
| Bekleyen başlangıç | 0 / 0 | 500,05 | 16,93 | — |
| Eski denetçi | 0 / 0 | 500,05 | 16,93 | 720.896 |
| Öz yönetim | 160 / 96 | 582,57 | 16,92 | 3.856.175 |
| Boş defterle başlayan | 192 / 160 | 606,85 | 17,07 | 4.835.909 |
| Eş güncellemeli takvim | 160 / 96 | 609,09 | 17,08 | 2.097.152 |
| Sürekli eğitim | 256 / 256 | 611,80 | 17,18 | 4.194.304 |

ÖZ, bekleyen kopyayı iki akışta +96,95 ve +68,08 adım geçti. TAKVİM, ÖZ bittikten sonra onun güncelleme sayısına göre eşlendi. Her iki akışta da 48. blokta başladı. Toplam maliyet ve yaşanan deneyimler farklıydı. ÖZ eksi TAKVİM farkı ilk akışta −72,13, ikincide +19,08 adım. Birleşik log fark −0,0394 [−0,0924, +0,0137]. SÜREKLİ ve SIFIR karşılaştırmalarının aralığı da sıfırı içeriyor. En iyi zamanlama yöntemi henüz belirlenmedi.

İkinci akışta öğrenci 96 güncelleme yaptı ve son 32’sini geri aldı. Harcanan bütçe hesapta kaldı. Demir kazma başarısı bekleyen kopyada %54,10 iken ÖZ’de %40,92 oldu. Araya **her iki kola** 32 blok normal doğum eğitimi girip ağırlıklar yeniden yüklenince ortalama yaşam ÖZ’de 592,51, bekleyende 524,06 oldu. Fark +68,44 adım. H4 için eşik sonradan değiştirilmedi.

KITLIK akışında başlangıç M, 4K-C’de geri dönülen kopyadır. Kıtlıkta hiç uyanmama zorunluluğu yoktu. Her akışta en çok 64 eğitim bloğu ve 1.536 dünyalık son ölçümde birleştirilmiş alt sınırın −0,05 üzerinde kalması istendi. ÖZ eksi bekleyen farkı sıfırdı.

## Defter hangi kararı etkiledi?

**Eğitimden önce.** İki akış × üç başlangıç × dört ortamda aynı durumdan bir kopya bekledi, öteki 64 blok öğrendi. O, 4J çıkışındaki kopyadır. Öteki akışın deneyimleriyle dolu defter 24 bağlamda 7, boş defter 24, anlık ihtiyaç kuralı 0 kez öğrenmeyi seçti. Öğrenen seçimin net değeri, saklı log farkından 0,02 çıkarılarak hesaplandı. Beklemek sıfır sayıldı. Defterin avantajı boş deftere karşı +0,0581, eş sayıda rastgele seçime karşı +0,0211, anlık ihtiyaca karşı +0,0054 [−0,0088, +0,0217]. H6 için üç rakibi de geçmek gerekiyordu. Aralıklar akış içinde bağlamları 4.000 kez yeniden örnekleyerek, üç kıyasa göre düzeltilerek hesaplandı.

**Eğitimden sonra.** Saklı fark −0,05’in altında ve %95 aralık bütünüyle negatifse zarar, +0,03’ün üstünde ve aralık bütünüyle pozitifse yarar sayıldı. Eski sınav 5 zararın 3’ünü kaçırdı. Yeni birleşik yöntem 0/5 zarar kaçırdı ve 0/3 yararı yanlışlıkla geri aldı. 16 bağlam sınıflandırma eşiklerini geçmedi. Beş zararın tamamı ihtiyaç sinyalinin kapalı olduğu ortamdaydı.

**Sonradan yapılan ek inceleme.** Kısa ölçüm pozitifse doğrudan benimseme ile ayrıca defter tahmininin de pozitif olmasını isteme, aynı kayıtlarda 22/24 kararda eşleşti. Ayrışan iki örnek de belirgin zarar veya yarar sınıfında değildi. Bu karşılaştırma defterin uyanışı ya da gelecek deneyimleri nasıl değiştireceğini ölçmüyor.

Dört ÖZ koşusunun her birinde öz sınav bütçesi 779.211,25 geçişti. En yüksek değer 586.029, toplam 1.349.015. H7 ayrıca kaçan zarar oranının eski sınavı en çok 10 yüzde puan aşmasına ve yanlış geri almanın en çok %20 olmasına izin verdi. Öğretici çatal üretimi, günler ve okul sınavları 29.303.451 geçiş tuttu. Bu bedel yukarıdaki canlı kol maliyetlerinden ayrı. Deneyin bütün kalemleri 114.179.508 çevre geçişi. Enerji tüketimi ölçülmedi.

## Yapı ve gelişim ilkesi

H8, araştırmacının su haritasını kapattığı kopyada hazır su konumu parçasını sınadı. Parça çıkarıldıktan sonra gerçek eksi parçasız +0,0275, gerçek eksi karışık +0,0112 ve aday kaynaklı ek fark +0,0557 oldu. Sonuncu ölçü, gerçek eksi parçasız farkından kesik eksi yarım farkını çıkarır. Boş ölçüm yuvaları sıfırla dolduruldu. Bellek tasarrufu gösterilmedi.

Ayrı bir kolda, sağlam ağdaki zaman izlerinden üretilen aday iki akışta da enerjiyi seçti. Doğrulama tahmin hatası %7,3 ve %7,4 azaldı. A–D ortalama yaşamı kod açıkken 634,3, kodsuz 653,1 adımdı. Davranış üstünlüğü doğrulanmadı. Yapının doğumunu ve silinmesini deney düzeni belirledi. Özerk büyüme ve 4K-B’deki yiyecek belleğine aktarım açık sorular olarak kaldı.

**4L için araştırma kararı.** Sağlam bir ağ kendi yetersizliğini bulup geçici bir yapı üretebilir mi? Yapı kapandığında öğrendiklerini koruyabilir mi? Maliyeti eşit rakiplere karşı yarar sağlarken önceki becerilerini sürdürebilir mi? Ana öğrenciye otomatik aktarım yok.

## Veriyi okuma ve denetim

CSV ayıracı noktalı virgül, ondalık işareti nokta, metin kodlaması UTF-8. Boş hücre o koşulda uygulanmayan ölçüyü, 0 ölçülmüş sıfırı gösterir. Bayraklar 1 veya 0, yüzde sütunları 0–100, yaşam adım, maliyet çevre geçişi cinsindendir.

| Dosya | İçerik |
|---|---|
| [donus.csv](donus.csv) | Kol ve akış ortalamaları. ara satırlarının maliyeti yalnız ek 32 bloktur. İç geçiş, öğrenme + nöbet + öz sınavdır. |
| [ozyonetim.csv](ozyonetim.csv) | ÖZ için dört koşunun uyanış, ilk eğitim, geri alma ve bütçe göstergeleri. |
| [esli_farklar.csv](esli_farklar.csv) | DÖNÜŞ ve KITLIK için ÖZ eksi rakip eşli log farkı ve standart hata. |
| [catallar.csv](catallar.csv) | 24 bağlamda öğrenme seçimi, sonradan benimseme kararı ve saklı ölçüm. karma olağan, hissiz sinyal kapalı, kit hızlı tüketim, kitlik aç ve susuz başlangıç karışımıdır. |
| [kural.csv](kural.csv) | H6 için akış bazında farklar ve düzeltilmiş aralıklar. |
| [yeniden_oynatma.csv](yeniden_oynatma.csv) | 4K-C uyanış sorunu için referans ve gözlem sıklığı karşılaştırmaları. |
| [yapi.csv](yapi.csv) | YER ve KOD için A+B ve A–D ortalamaları. Log farklar A–D üzerinden. sil çıkarma sonrası ölçüm, ara ek eğitim, sakli parçayı doğrudan takma, yeni ise 32 ek güncellemeyle kurmadır. |
| [zaman_kodu.csv](zaman_kodu.csv) | Aday seçimi, doğrulama ve karıştırılmış zaman kontrolü. |
| [maliyet.csv](maliyet.csv) | Canlı kollar, öğretici deneyimler, denetim ve değerlendirme giderleri. |

Bu dizinde Python 3.9 veya daha yeni sürümle `python denetle.py` çalıştırın. Betik [dosya özetlerini](SHA256SUMS.txt), tablo tutarlılığını, temel farkları ve karar koşullarını kontrol eder. H6 aralığını tablodan okur. Özel kaynak verilerdeki iki bağımsız denetleyicinin yerine geçmez. Eğitim, tekil dünya kayıtları, ağırlıklar ve oturumlar bu toplu sonuç yayınının dışındadır.
