# AVUL 0.005 REV10 · Araştırma sorusu ve geçiş protokolü

**30 Aralık 2026 • Dibekgoz • AkbasCore AI • Bağlarca 0.001**

## Hedef

Öğrenci ilk on becerisini koruyarak üç girdili bir ilişkiyi örneklerden çıkarabilir mi? Bir bağlam değiştiğinde, araya 32 görev girdiğinde, duyu değiştiğinde veya ilk örnek yanıltıcı olduğunda aynı yeteneği sürdürebilir mi? REV10, etkin bağlantı sayısını her öğrenci için kendi eğitim gözlemlerinden seçmeyi sınar.

Bu belge, ilk 0.005 planıyla REV10 öncesinde sabitlenen yöntemin yayın için düzenlenmiş açıklamasıdır. İlk 0.005 tasarımında 12 başlangıç vardı. Deney genişledikçe gruplar eklendi. Bu sürümde V, U, T, N, E, F ve K soylarının her biri 12 başlangıç taşır. Ağların tamamı değerlendirilir. İlk on alanın ortak kolu her soy için aynı sıra numarasını kullanır. Yedi kez çoğaltılmış eski doğruluk sunulmaz.

## Değişmeyen yirmi ölçüt

Her satır öğrenci başına, her havuzda ayrı ayrı 256 karara dayanır. Yüzde koşulu tam sayı çarpımıyla sınanır. Yuvarlama yalnızca gösterim içindir.

| Alan | Gözlem veya görev | Baraj | En az doğru |
|---:|---|---:|---:|
| 1 | Görsel miktar | %90 | 231 |
| 2 | İşitsel miktar | %90 | 231 |
| 3 | Görüntüden görüntüye ilişki | %90 | 231 |
| 4 | Sesten sese ilişki | %90 | 231 |
| 5 | Görüntüden sese aktarım | %80 | 205 |
| 6 | Sesten görüntüye aktarım | %80 | 205 |
| 7 | Eğitimde saklı çiftler | %85 | 218 |
| 8 | Tek örnekten aktarım | %80 | 205 |
| 9 | Kural değişimi | %85 | 218 |
| 10 | İlk gözlemin yanıltıcı olması | %80 | 205 |
| 11 | Üç girdiyi değerlendirme, beş örnek | %90 | 231 |
| 12 | Farklı iki işlemin bileşimi, beş örnek | %85 | 218 |
| 13 | Saklı bileşim, beş örnek | %80 | 205 |
| 14 | Saklı bileşim, üç örnek | %80 | 205 |
| 15 | Saklı bileşim, görüntüden sese | %80 | 205 |
| 16 | Saklı bileşim, sesten görüntüye | %80 | 205 |
| 17 | Aynı soruyu iki bağlamda ayırt etme | %85 | 218 |
| 18 | En az 32 ara görevden sonra hatırlama | %80 | 205 |
| 19 | Yanıltıcı ilk gözlemden üç temiz örnek sonra son karar | %80 | 205 |
| 20 | İki bağlam, yanıltıcı örnek, gecikme ve duyu değişimi | %75 | 192 |

Her yarıda en az 2.176/2.560 doğru gerekir. Önceki ortalamada izin verilen kayıp en fazla bir yüzde puandır. REV10 ayrıca 0.004 REV2 ile birebir eşitlik ister. Alan 19'da ilk hata sayısı pozitif olmalı ve bu hataların en az %80'i son kararda düzelmelidir. İlk karar ölçülürken son üç gözlem maskelenir. Düzeltilen ilk hata sayısı son doğru sayısından farklıdır. Her grup da tüm alanlar, iki ortalama ve onarım koşulundan geçmelidir.

**Birincil karar** yeni A ve B havuzlarının her ikisinde 84/84 ve bütün grupların geçmesidir. Ek C ve D aynı seçimi yeni girdilerle denetler. Önceki 0.005 sorularında geriye dönük ölçüm ayrıca verilir. İlk on becerinin eski sınavları bu tarihsel 0.005 ölçümüyle karıştırılmamalıdır.

## Gözlemin sınırları

- Her Bağlarca paketi 12 görsel ve 16 işitsel bayttan oluşur. Kullanılmayan bölge 136 ile doldurulur. Bir görüntü 85, bir ses 33 paket içerir. Ortak dönüşüm 0.004 REV2'deki eşlenmiş görüntü ve seslerden öğrenilen tek eksenli kanonik korelasyon dönüşümüdür.
- Üreteç 1–12 arasındaki üç miktara toplama, mutlak fark, en küçüğü ve en büyüğü alma işlemlerinden ikisini uygular. 48 işlem sırası 1.728 olası üçlüde 42 farklı işleve indirgenir. Eğitimde 30, geliştirmede 6 işlev vardır. Kalan 6 işlev, mutlak farkın ardından toplama ve toplamanın ardından mutlak fark ailelerinin tüm sıralarıdır. Eşdeğerleri de eğitimden çıkarılır. Alan 11–12 bilinen ailelerin yeni örneklerini, 13–20 saklı aileleri ölçer.
- İkizlerin sorgusu ve dört dış seçeneği aynı sıradadır. Örneklerin sonucu ya da aynı geçmişe yönelen duyusal ipucu değişir. İkizlerin doğru yanıtları farklıdır. Örneklerde sorgu üçlüsünün hiçbir permütasyonu yer alamaz. Benzersiz çözüm ve miktar sınırları soru üreticisinin yapısal koşullarıdır. Modelin başarısına göre soru seçilmez.
- Öğrenci yalnızca gözlem yönlerini, geçmişi, görünür ipucunu ve sorguyu alır. Bağlam hatırlama en yüksek kosinüslü ipucunu kullanır. Puanlayıcı tahmin sonrasında dört adaydan tek en yakın yönü arar. En yüksek değerde eşitlik yanlıştır. Sınavda cevap geri bildirimi veya kalıcı ağırlık güncellemesi yoktur.
- Eski ve yeni beceriler farklı biçimdeki girdileri işleyen ayrı kollardır. İlk on becerinin korunması yeni öğrenmenin eski becerilere aktarıldığını göstermez. Altı saklı işlev yalnız bu sonlu görev ailesi içinde saklıdır.

## REV10'a özgü yöntem

İlk tasarımdaki aday seçimi geliştirme barajı farkına, sonra ortalamaya ve eşitlikte aday sırasına dayanıyordu. REV10 için sınavdan önce eğitim gözlemlerini maskeleyen seçim yöntemi tanımlandı. Sınav eşikleri sabit kaldı. Ağ bağlantıları belirlenirken aşağıdaki kurallar tüm öğrencilere aynen uygulanır.

1. Her ağın donmuş geçmişi yalnızca 0 numaralı eğitim bankasından, kaynakta verilen tohumlarla yeniden kurulur. Başlangıçların eğitim geçmişleri farklıdır. Grup harfi ve sıra veri akışını belirler. Tahminciye kimlik girilmez.
2. 1020261230 kökünden 84 × 8 tohum çekilir. Ağ başına 16.384 yeni panonun 8.192'si öğrenme, 4.096'sı iç seçim ve 4.096'sı son iç kontrol için ayrılır. Gürültü olasılığı 0,12'dir.
3. Kök ile 4, 5 ve 6 numaralı blokların tümünün yön hatası en az 0,15 ve aralarındaki en büyük uzaklık 0,15'ten küçükse ortak hata adayı bulunur. İkinci, farklı gizli satırda da aynı durum oluşursa en fazla 1.024 pano seçilir. Bunlar dörder kez eklenir. Odaklı 8 ve aynı miktarda rastgele tekrar gören 9 numaralı bloklar eş başlangıç ve 1.600'er güncellemeyle öğrenir.
4. Ek yok, tek ek, iki ek, önceki ikilinin tek ekle genişletilmesi ve önceki seçim değerlendirilir. Kayıp log(1 + karesel yön hatası / 0,09²) değeridir. Kökten ortalama 0,015 veya herhangi bir gözlem sayısı diliminde 0,06'dan fazla gerileyen adaylar elenir. En iyi adaydan farkı 0,65 eşleştirilmiş standart hata + 0,001 sınırında kalanlar arasında etkin dizi boyutu en küçük olan seçilir. Eşitlikte düşük kayıp tercih edilir.
5. İç kontrol aynı kayıp sınırlarını uygulayarak seçimi koruyabilir veya ekleri kapatabilir. Yeni bir aday seçemez. Önceden korunan yollar çalışır. Diğer bloklar arşivde kalır. Bunlar araştırmacının belirlediği mimari ve öğrenme kurallarıdır. Ağ sınırsız bir mimari aramaz.

## Kilit, sayım ve belirsizlik

Ana koşunun 100 adımı sırasıyla kaynaklar ve tohumlar (1–6), ikişer öğrencinin öğrenmesi (7–48), yedi grup için iç denetimler (49–69), eski kararlar, kilit ve ayrıklık (70–76), yeni duyular (77–80), iki havuzda yedi grubun sınavları (81–94), sayım, etkin yük, belirsizlik ve karardır (95–100). Bunlar yüz ayrı deney tekrarı değildir. Özgün çalışmada 73. adımın kilidi 422 dosyayı kapsar. Açık tekrar kendi kaynaklarını ve yeniden ürettiği dosyaları kilitler. Düzen farklı olduğu için kilit dosyasının kendi özeti değişir.

| Ölçüm | Bankalar | Soru tohumu kökü |
|---|---|---:|
| Ana A ve B | 531–534 | 320619727 |
| Ek C ve D | 535–538 | 762819643 |
| Tarihsel e ve f | 3–6 | 125337719 |
| Tarihsel g ve h | 431–434 | 739138919 |

Her çiftte köke 100000 × havuz sırası + 1000 × öğrenci sırası + alan eklenir. Havuz sırası 0 veya 1'dir. Aynı sıradaki yedi grup aynı soruları görür. Ana sınavda ara görevler de tahmin edilir. Ek ve tarihsel ölçümde aynı görünür geçmiş üzerinden son tahminler ve 19. alanın ilk tahmini ölçülür. Ek denetim ana kararı değiştiremez.

Birincil üstünlük karşılaştırması, REV10 ile sabit ikili arasındaki doğruluk farkıdır. İki havuz ve yedi grup her sıra içinde birlikte tutulur. 12 sıra 9117471 tohumuyla 20.000 kez yerine koyarak örneklenir. Yüzde 2,5 ve 97,5 dilimleri raporlanır. Genel üstünlük için hem bu farkın hem V grubunun donmuş başlangıçtan farkının alt sınırı pozitif olmalı ve geçiş eksiksiz olmalıdır. Bu koşul geçişten ayrı raporlanır. Diğer karşılaştırmalar keşif amaçlıdır.

Özgün kayıtlardaki özet zinciri bağımsız zaman damgası sağlamaz. Sonuçlar görüldükten sonra küçük dikkat ağı ve yalnız son pano karşılaştırmaları ek olarak yeniden incelendi. Bu karşılaştırmalar seçimi ya da geçişi etkilemedi. Aynı üreteç üzerinde çok sayıda araştırma denemesi yapılmış olması, başka görevlerde genelleme iddiasını sınırlar.
