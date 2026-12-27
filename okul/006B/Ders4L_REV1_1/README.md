# Dibekgoz · 006B · Ders 4L REV1.1

**Öğrencinin kurduğu hareket devreleri, komutların anlamı değiştiğinde yaşamı uzattı.** Kör sınamanın değişen yönlü 3.432 yaşamında ortalama süre 205,8 adımdan 417,3 adıma çıktı. Uzun akışta ise basit karar kuralı, geçmişini kullanan öğrenciden ortalama 39,7 adım daha uzun yaşadı. Öğrencinin kendi gelişimini ne zaman ve nasıl yöneteceği açık kalıyor.

[Önceki ders](../Ders4K_REV2_1/) · [Toplu ölçümler](sonuclar.json) · [Eşli karşılaştırmalar](acik_ozet.csv) · [Yerel doğrulama](#yerel-doğrulama)

27 Aralık 2026 · Tesla T4 · 8.981,1 saniye · 523 iş · Her biri 512 yaşamlık 371 ölçüm paneli. İki akış aynı öğrenciden türedi. Bu sonuçlar tek soyda pilot düzeyindedir. Ana öğrenci ve kişisel birey değişmedi.

## Öğrenci hangi kararı verdi?

Öğrenci, verdiği komut ile gözlediği sonucu ilişkilendirdi. Kayıtlarından hareket eşlemeleri ve bu eşlemeleri açıp kapatacak koşullar önerdi. Örneğin sol ile sağ her yaşamda tersse sürekli bir düzeltme, yalnız bazı yaşamlarda tersse gözlenen hareketlere bağlı bir düzeltme seçebildi. Araştırmacı olası işlem ailesini ve dört devre yuvasını baştan tanımladı. Öğrencinin yeni bir mimari ailesi icat ettiği veya fiziksel bellek ayırdığı gösterilmedi.

### Kör sınama

| Yön düzeni | Eşli yaşam | Devresiz adım | Devreli adım | Devresiz ödül | Devreli ödül |
|---|---:|---:|---:|---:|---:|
| Düz | 2.712 | 604,61 | 604,68 | 17,06 | 17,03 |
| Değişen | 3.432 | 205,78 | 417,34 | 5,43 | 13,24 |
| Tümü | 6.144 | 381,83 | 500,03 | 10,56 | 14,91 |

Genel aritmetik artış %30,96. Devrenin oluşmadığı deney de sayıma katıldı. Öğrenci yeni yaşamın gizli yön düzenini görmedi. Değerlendirici bu bilgiyi yalnızca sonuçları ayırmak için kullandı. Bu bölümdeki kontrol ile uzun akıştaki DEVRESİZ farklı müdahalelerdir.

## Dokuz iddianın sonuçları

| İddia | 4L hükmü | Gözlem ve sınır |
|---|---|---|
| L1 · İhtiyaca uygun devre | Desteklendi | 12 kör denemenin 11’inde devre oluştu. Devre eksi devresiz eşli log yaşam farkı +0,2984. Düzeltilmiş aralık [+0,2759, +0,3209]. Karıştırma ve rastgele eşleme kontrolleri de geçildi. |
| L2 · Gereksiz büyümeyi önleme | Desteklendi | Yeni yön devresi gerektirmeyen 24 denemede sıfır öneri gözlendi. |
| L3 · Sürekli veya koşullu kullanım | Desteklendi | Üretilen 23 önerinin 8’i sürekli, 15’i önceki işaretlere bağlıydı. Tür seçimi 23/23 uygun bulundu. Bu payda öneri çıkmayan durumları içermez. |
| L4 · Aktarımdan sonra kalıcılık | Desteklendi | Normal yönlerde 96 blok ara eğitim sonrasında eski görevde ortalama 431,0 adım. Aktarımsız silme 161,6, karıştırılmış aktarım 186,1, takılı devre 432,2. Aktarım ve takılı devre arasında eşdeğerlik gösterilmedi. |
| L5 · Geçmişe göre öğrenme kararı | Yetersiz kanıt | 28 bağlamda maliyet düşüldükten sonra boş deftere göre fark +0,0069. Tek satırlık kurala göre fark −0,0112 ve alt sınır −0,0274. İzin verilen kayıp 0,02 idi. |
| L6 · Sınavı erken bitirme | Yetersiz kanıt | Sabit 512 çifte göre 15.833.073 yerine 8.138.347 geçiş harcandı. Tasarruf %48,60 ile %50 eşiğinin altında kaldı. İki yöntem de 3 zararı yakaladı, 21 yararlı adaydan birini reddetti. |
| L7 · Eski becerileri koruma | Desteklendi | Ayrı koruma deneyinde 11 becerinin her birinde kayıp 5 yüzde puanın altında kaldı. En düşük ortalama fark demir kazmada −0,49 puandı. Bu koruma uzun akışta kapalıydı. |
| L8 · Normal yönde eski davranış | Desteklendi | Kör panelin düz alt grubunda log yaşam farkı −0,0012, demir kazma farkı −0,073 yüzde puandı. İki alt sınır da koruma ölçütünü karşıladı. |
| L9 · Yedi koşulda öz yönetim | Yetersiz kanıt | ÖZ eksi BEKLE +0,1253 [−0,0019, +0,2524]. ÖZ eksi BASİT −0,0721 [−0,1985, +0,0542]. Her iki aralık da sıfırı içerdi. |

**Aktarımın sınırı.** Sürekli çalışan eşleme, eylem ağırlıklarına, önceki komut girdisine ve Adam momentlerine cebirsel olarak taşındı. Komut sözlüğü de güncellendi. Bu işlemi araştırmacı tasarladı. Ayrı bir geri çağırma sınamasında saklanan devreyle 585,14, yeniden kurmayla 589,91, hiç müdahale etmeden 411,59 adım ölçüldü. Saklanan devreyi çağırmak ek eğitim geçişi gerektirmedi. Yeniden kurma akış başına 65.536 geçiş harcadı.

## Uzun akış

İki akışın her birinde yedi evre sonunda donmuş kopyalar, normal, susuz, aç ve hem aç hem susuz başlangıçlarda ölçüldü. Her kolun 7.168 yaşamı bu yeni başlangıçlardan oluşur. Eğitim sırasında geçirilen kesintisiz süreyi göstermez.

| Yönetim | Adım | Ödül | Demir kazma | İki akışta iç geçiş |
|---|---:|---:|---:|---:|
| Basit eşik ve sabit kısa sınav | 482,65 | 15,39 | %35,73 | 4.143.951 |
| ÖZ | 442,90 | 15,17 | %31,72 | 3.552.785 |
| Takvim | 427,86 | 12,43 | %27,16 | 1.572.864 |
| Bekle | 418,01 | 12,47 | %27,02 | 0 |
| Sürekli eğitim | 415,05 | 12,73 | %24,18 | 3.670.016 |
| Devresiz yönetim | 413,49 | 12,43 | %22,03 | 2.772.137 |
| Sınavsız yönetim | 411,43 | 14,33 | %26,33 | 2.179.072 |

ÖZ’ün ortalama yaşamı, gizli yön kipi düz olan 4.512 yaşamda 438,3, yönleri değişmiş 2.656 yaşamda 450,7 adımdı. Bekleyen kopyada karşılıkları 551,7 ve 190,8. Düz kipli küme kayma ve kıtlık gibi koşulları da içerir. Bu alt grup karşılaştırması betimseldir. ÖZ’ün BASİT’e göre daha az geçiş kullanması eş kalitede tasarrufu kanıtlamıyor. [On bir becerinin sayımları](akis_becerileri.csv) ve [maliyet dökümü](maliyet.csv) ayrıdır. Geri alınan eğitim maliyeti öğrenme içinde sayılır. Öğretici, geliştirme, ölçüm ve iç geçişlerin toplamı 148.595.096’dır. Enerji tüketimi ölçülmedi.

### İkinci akışta ne oldu?

| Blok sonu | Öğrenme koşulu | ÖZ | Bekle | Basit | Dolu yuva |
|---:|---|---:|---:|---:|---:|
| 24 | Kıtlık | 592 | 619 | 592 | 0 |
| 56 | Dört yön dönük | 630 | 162 | 631 | 0 |
| 88 | Sağ ve sol ters, ihtiyaç payı kapalı | 449 | 186 | 592 | 2 |
| 104 | Normal yönlere dönüş | 318 | 622 | 421 | 4 |
| 152 | Yaşamların bir kısmında dört yön dönük | 276 | 403 | 315 | 4 |
| 176 | Kayma | 234 | 464 | 296 | 4 |
| 224 | Yaşamların bir kısmında sağ ve sol ters | 386 | 404 | 348 | 4 |

40. blokta takılan sürekli devre 56’da aktarıldı. Dört yuva 72, 80, 96 ve 104’te doldu. 104, 152 ve 176’da aynı değerlendirme ağı ve devre yapısı kaydedildi. 136, 168 ve 176’da öneriler çıktı ancak boş yuva koşulu devre seçeneğini dışarıda bıraktı. Bu zaman sırası, düşüşün tek nedeninin doluluk olduğunu göstermiyor.

ÖZ 176’da eğitime uyandı, ilk güncelleme 177’de gerçekleşti. Plan 224’te kapandığında son 64 blokluk öğrenme döneminin 48 bloğu geçmişti. Son değerlendirme, bu dönemin kabul edildiği anlamına gelmiyor. [Evre tablosunda](sonuclar.json) eğitim koşulu ve ölçüm ortamı ayrı tutuldu. İhtiyaç payı kapalı evreler ölçülürken aynı bedenin standart ölçüm paneli kullanıldı.

## Hareket dönüşümleri

**Ayrı CPU pilotu, 4L kararlarından sonra.** İkinci ÖZ akışının 192. ve 224. bloklarında dörder yuva vardı. Birinci çiftteki A dönüşümü sol ile yukarıyı ve sağ ile aşağıyı karşılıklı değiştirir. İkinci çiftteki B yukarı ile aşağıyı değiştirir. Her çiftin iki üyesi farklı işaretlerle açılıp kapanır.

- **Eşdeğer gösterim** için aynı dönüşümün kaç defa etkinleştiğinin tek veya çift olması yeterlidir. Her iki dönüşüm de iki kez uygulanınca ilk yönü geri verir. Sıra 4 → 3 → 2 → 1 korunur. Dört yuvanın 16 maskesi ve 17 komutu için 272 karşılaştırmada ara ve son komutlar eşleşti.
- **Davranışa müdahale** için iki üye açıksa eski üyenin o adımda komuta etkisi atlandı. İki ayrı açma ve kapama durumu korunup güncellendi. Bu kural 272 olası girişin 22’sinde son komutu değiştiriyor. Kalıcı silme denenmedi.

128 ara durumun 12’sinde çakışma vardı. Dört olası yön ayrı puanlandığında doğru eşleme sayısı 8/48’den 40/48’e çıktı. A çiftinde 10 durum iyileşti, B çiftinde 2 durum bozuldu. Yalnız A değiştirildiğinde sonuç 44/48 oldu. Hedef, aktarımdan sonra güncellenmiş komut sözlüğüdür. Bu 48 olasılık, 48 gerçekleşmiş oyun adımı değildir.

**Kaydedilen durumlardan devam.** İlk kararda bir kez müdahale 12 örneğin dördünde gönderilen komutu değiştirdi. Ortalama kalan süre 350,25’ten 330,50 adıma düştü. Aynı kural her çakışmada uygulandığında bu 12 örnekte 392,67 adıma ulaştı. 128 durumun tümünde ortalama kalan süre 345,88’den 359,84 adıma çıktı. Burada her kaydın o anki çalışan ağı kullanıldı.

**Yeni yaşamlar.** 224. bloğun yavaş değerlendirme ağıyla, aynı rastgele sayı dizileri altında dört grup × 64 yeni başlangıç sınandı. 122 yaşamda yönler düz, 134’ünde sağ ve sol tersti. Yarısı normal, yarısı susuz başladı.

| Kural | Adım | Ödül | Yön uyumu | Uzadı / aynı / kısaldı |
|---|---:|---:|---:|---:|
| Özgün | 402,09 | 14,74 | %74,8 | 0 / 256 / 0 |
| Yalnız A tekrarını teke indir | 443,54 | 15,80 | %85,1 | 64 / 161 / 31 |
| A ve B tekrarlarını teke indir | 458,19 | 16,10 | %85,3 | 100 / 111 / 45 |
| Gözlenen yöne göre seç | 453,36 | 15,92 | %85,4 | 72 / 150 / 34 |

Yön kuralı A’yı teke indirdi. B’yi yalnız son yatay komut gözlenen yönle uyuştuğunda teke indirdi. Yön uyumu hareket komutları üzerinden hesaplandı, engel yüzünden ilerlenmeyen adımlar da sayıldı. 2.048 adım sınırına ulaşan yaşam sayıları tablo sırasıyla 0, 4, 0, 4 oldu. Müdahalesiz ilk 64 yaşam özgün motorla süre, ödül ve becerilerde eşleşti.

İki çifte de müdahale, ortalamayı 56,09 adım artırdı (%13,95). Eşli değişimin ortancası sıfırdı. 20.000 eşli yeniden örneklemeyle elde edilen keşif amaçlı %95 aralık +14,94 ile +96,68 adım arasında. Tek donmuş öğrenciye ait bu aralık yeni eğitimlerin belirsizliğini veya çoklu denemeleri kapsamıyor. Kuralları araştırmacı tanımladı. Bu sonuç öğrenciye yeni bir kararın öğretildiğini veya 104–176 arasındaki gerilemenin açıklandığını göstermiyor.

## Yerel doğrulama

Ana koşuda Python 3.13.18, JAX ve jaxlib 0.11.1, Flax 0.11.2 ve Craftax 1.7.0 kullanıldı. Koşu kapanış kaydı mevcut. Altı rapor dosyası kayıtlardan birebir yeniden üretildi. İki denetçi dokuz kararda uzlaştı. Önceki 4K REV2.1 koşusunun eksik kapanışı kendi tarihsel kaydında kaldı.

Aşağıdaki komutlar bu klasörde Python 3.9 veya üstü ile çalışır. Ek paket, hesap veya GPU gerekmez.

```bash
python3 denetle.py
python3 dogrula.py
```

- [denetle.py](denetle.py) [dosya özetlerini](SHA256SUMS.txt), 35 toplu karşılaştırmayı, 11 becerinin paydalarını ve geçişleri kontrol eder. [Akış başına örnek varyanslarından](esli_istatistik.csv) 18 eşli log yaşam aralığını yeniden hesaplar. Dört yuvanın komut bileşimini sınar.
- [dogrula.py](dogrula.py) dokuz kararın destek koşullarını, 14 evrenin ortalamalarını, tek ve çift uygulama sayılarını ve CPU pilotunun toplu hesaplarını denetler.
- Log farkı aynı başlangıçta iki kolun **log(1 + yaşam)** değerlerinin farkıdır. İki akışın ortalamaları eşit ağırlık alır. Tarihsel 4L hesabında dokuz iddia için Bonferroni düzeltmesi uygulanır. İlgili eğitimli karşılaştırmalarda varyansa 0,063² / 2 eklenir. Bu varsayım bağımsız soy tekrarlarının yerini tutmaz. L5’in maliyet düşülmüş karar puanı ve CPU aralıkları ayrı yöntemler kullanır.
- Yayımlanan tablolar toplu sonuçları denetlemeye yeter. Tekil yaşamlar, ağırlıklar ve oturum kayıtları yayımlanmadığı için bu klasör tam eğitimi veya oyunları yeniden çalıştırmaz.

**4M için soru** — Öğrenci eski kurallarını korurken deneyiminden hangi tekrarı atlayacağını, ne zaman yer açacağını, neyi kalıcılaştıracağını ve ne zaman öğrenmeyi durduracağını seçebilir mi?
