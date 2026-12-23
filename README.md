# Dibekgoz

AkbasCore’un beşinci deposu · Proje sahibi Mustafa Akbaş · Çalışma dili Türkçe

**Dibekgoz, giderek zorlaşan oyun dünyalarında yaşayarak öğrenen ve öğrendiklerini bir sonraki dünyaya taşıyan tek bir sistem yetiştirme projesidir.** Silikon Hipokampüs araştırması burada devam ediyor. Hangi iç yapıların gerekli olduğunu, sistemin karşılaştığı sorunlar ve deneyimlerinden ne öğrendiği belirleyecek.

## Yeni oturumda önce burayı oku

| Alan | Güncel durum |
|---|---|
| Son güncelleme | 23 Aralık 2026 |
| Aşama | 001 · İki su kaynağı, ilk CPU denemesi tamamlandı |
| Son tamamlanan deney | Yön ve sonuç izinin faydası. Ölçüt geçti. |
| Çalışan sürüm | [DIBEKGOZ_001.py](DIBEKGOZ_001.py) · Python 3.12.16, CPU, standart kütüphane |
| Canlı durum | Kişisel Drive’da tek güncel kayıt oluşturuldu ve geri okunarak doğrulandı. Biçim `Dibekgoz-001/1`. Güncel adımı her zaman dosyadan oku. Yeniden doğum yapma. |
| Etkin oyun | 001 tamamlandı. 002 henüz tasarım önerisi. |
| Sıradaki iş | 002 · Suya ulaşmadan önce bir nötr adım ekle. Önce aynı bireyin tek adımlık izinin nerede yetmediğini geçici ortamda ölç. |
| Açık karar | Yeni gözlemin ve gecikmenin tanımı, geçiş ölçütü ve gerekirse izin nasıl korunacağı |
| Bir sonraki ajanın ilk çıktısı | Kaydı değiştirmeyen gecikme denemesi. 001 kazanımını koru. Kişisel duruma geçmeden önce biçim uyumunu sına. |

**Bu dosya oturumlar arasındaki devir kaydıdır.** Yeni bir ajan önce tabloyu, ardından son aşama kaydını ve ilgili kodu okusun. Bir oturumun konuşma geçmişine erişim gerekmemeli. Öneri, uygulanmış özellik ve gözlenen sonuç ayrı tutulmalı. Canlı duruma erişilemiyorsa son adım sayısını tahmin etme. Mevcut bireyin yerine yeni bir birey oluşturma.

## Ne yetiştirmek istiyoruz?

Dibekgoz’un ilk ihtiyacı bir tehlikeden kaçmak, enerji bulmak ya da geçmişteki bir işareti hatırlamak olabilir. Dil, ileride iletişim gerektiren bir dünya ortaya çıktığında gündeme gelebilir. Başlangıçta hazır bir dil modeli, sözlük veya metin eğitimi gerekmiyor.

Uzun vadeli hedef, deneyiminden neyin önemli olduğunu seçen, başarısız bir kararın ardından davranışını değiştiren, önceki kazanımlarını koruyan ve yeni sorunlar karşısında kendi öğrenmesini yönlendirebilen bir sistemdir. Bir oyunun kazanılması bu hedeflerin tümüne ulaşıldığı anlamına gelmez.

### Değişmeyecek ilkeler

- **Tek birey devam eder.** Yeni oyun aynı bireyin hayatına eklenir. Deney bittiğinde en iyi eski sürüme dönülmez. Oyun içindeki ölümün hangi çevre değişkenlerini sıfırladığı baştan tanımlanır. Öğrenilmiş durum korunur.
- **Öğrenme açık kalır.** Birey çalışma sırasında ve gerekirse dinlenme sırasında değişebilir. Oturumu durdurmak yalnızca zamanı durdurur. Kalıcı olarak dondurulmuş bir gövde üzerine kurulmayacağız.
- **İhtiyaç yapıyı belirler.** Başlangıç için tek hücre kadar basit bir düzenek de tehlikeye duyarlı bir işlev de düşünülebilir. Katman, nöron, ağırlık, parametre sayısı, matris çarpımı, dikkat, Transformer ve öğrenme kuralı önceden sabitlenmez. Her biri kullanılabilir, değiştirilebilir veya tamamen kaldırılabilir.
- **Biyoloji fikir kaynağıdır.** Amigdala, hipokampüs ve uyku işlevlerini araştırabiliriz. İnsan beyninde adı olmayan bir çözüm de işe yarıyorsa incelenir. Yapının kendiliğinden büyümesi için hangi değişimlerin mümkün olduğu ve maliyetleri ayrıca tasarlanmalıdır.
- **Oyun seçilim baskısı kurar.** Hayatta kalma, kaynak kullanımı ve uyum hangi davranışların işe yaradığını belirler. Tek bireyin deneyimle öğrenmesini ve bir popülasyonda kalıtsal seçilimi ayrı kavramlar olarak kullanıyoruz. Henüz bir popülasyon kararı yok.
- **Her şey Türkçe yürütülür.** Açıklamalar, kararlar, yorumlar, deney adları, kullanıcı iletileri ve sonuçlar Türkçedir. Dış araçların zorunlu adları ve tarihsel kayıtların özgün tanımları korunur.

## Nereden geldik?

Aşağıdaki çalışmalar önceki AkbasCore depolarına aittir. Dibekgoz’un bu yeteneklerle doğduğu varsayılmayacak.

| Önceki aşama | Bugüne taşıdığımız soru veya gözlem |
|---|---|
| [TEST709](https://github.com/ceceli33/titan-cognitive-core-v3/blob/main/709.log)–730 · Fiziksel sayısal bellek | Deneyim sayısal olarak nasıl saklanır ve yeniden açılır? |
| TEST732–736 ve 741–743 · Geri besleme ve hiyerarşi | Önceki deneyimin çıktısı yeni öğrenmeye nasıl katılır? Tekrarın hangi biçimleri yararsız kalır? |
| TEST757 ve 760–763 · Birleştirme | Bağımsız deneyimleri birlikte kullanırken kaynak sınırları nasıl korunur? |
| TEST779, 841 ve 901 · Güncelleme, adresleme ve ilişkiler | Geçmiş ile güncel bilgi nasıl ayrılır? Ayrı izlerden ilişki nasıl kurulur? |
| TEST906 · Seçici bellek | Bağımsız çocuk kartuşun okunması sınandı. Hangi deneyimin değerli olduğunu kendiliğinden seçme sorusu açık kaldı. |
| TEST957–961 · Belleği yeniden kullanma ve değerlendirme | Saklanan bilginin karara etkisini ve sistemin kendi kararını sınamasını ayrı izle. |
| DRA-50 · İkinci nesil MASTER | Doğrudan kararda 1/3, yeni bellek üretiminde 3/3, MASTER üzerinden bağımsız kararda 4/4. Kanıt seçimine insan yön verdi. Özerk konsolidasyon açık bir hedeftir. |
| TEST962–963 · Saklama kararı | Bir kaydı okuyabilmek, gelecekte gerekecek kayıt çiftini seçmeye yetmedi. |

### Önceki serinin kapanışı

[TEST963 REV3 kodu](https://github.com/ceceli33/titan-cognitive-core-v4/blob/main/TEST963_T4_REV3.py) · [Gerçek koşu günlüğü](https://github.com/ceceli33/titan-cognitive-core-v4/blob/main/963.log)

Resmî hüküm `NO_CHAIN`. Beş adayın hiçbiri ilk seçim koşulunu karşılamadı. İkinci nesil aşaması çalışmadı. Fiziksel bellekte tekil adres sorularının resmî puanı 12/24 oldu. Sonradan yapılan incelemede 24 yanıtın tümünde beklenen içerik gövdesi bulundu. Yanlış sayılan 12 yanıtta `RECORD:` öneki eksikti. Ayrı öz sınamada 21 yanıtın tamamı belirsizlik bildirip mevcut seçimi korudu.

Dibekgoz’a kalan soru şudur. **Bir hata, sonraki kararı değiştirecek öğrenme sinyaline nasıl dönüşür?** Bu sonuçlar kullanılan model ve düzenekle sınırlıdır. Transformer’ın bütün biçimleri hakkında genel bir hüküm vermiyoruz. Yeni çalışma 001 ile başlar.

## Bir oyun nasıl seçilir ve ne zaman bırakılır?

Her dünya bir ihtiyaç doğurmalı. Önce o dünyada en ucuz çözümü ara. Hep aynı eylem, sabit bir rota, rastgele seçim, ekranın köşesindeki bir renk veya adım sayısı yeterliyse oyun hedeflediğimiz beceriyi gerektirmiyor olabilir. Önce dünyayı düzelt. Basit ve genellenebilir bir çözüm gerçekten işe yarıyorsa onu koru.

1. Bireyin hangi bilgiyi gördüğünü, hangi eylemleri yapabildiğini ve her eylemin bedelini yaz. Ortamın bildiği gizli doğru cevabı bireye verme.
2. Oyunun zorunlu kılmasını istediğin tek beceriyi seç. Mevcut bireyin nerede zorlandığını gözle.
3. Oyun başlamadan önce başarı ölçüsünü, deneme bütçesini ve daha önce görülmeyen koşulları belirle. Aynı oyunu ezberleyerek geçmeyi yeni duruma uyumdan ayır.
4. Yalnızca gözlenen eksiğe karşılık gelen en küçük değişikliği dene. Sonraki karar, yaşam süresi, enerji ve hesaplama maliyetine bak. Gerektiğinde bireyin kendi iç yapısını değiştirmesine izin veren mekanizmaları araştır.
5. Beceri yeni koşullarda da işe yarıyorsa oyunu etkin eğitimden çıkar. Kazanımı sonraki dünyaya taşı. Eski oyunun görüntülerini veya koşu geçmişini biriktirme. Gerekirse kısa bir yeniden sınama için oyunun kurallarını koddan üret.
6. Sonraki oyunu elde kalan eksik belirlesin. Oyun sayısı, sırası ve bitiş tarihi açık.

Açık kaynak oyunlardan yararlanılabilir. Önce lisansı, işlemci maliyetini, görüntü çizmeden çalışabilmeyi, gözlem sınırlarını ve ortamın durdurulup geri yüklenebilmesini incele. Çok küçük bir dünya ihtiyacı karşılıyorsa oradan başla.

### 001 · İki su kaynağı

**Tamamlandı.** İlk tasarım soruları ve uygulama sonuçları aşağıda.

Birey her turda aynı kavşaktan başlar. İki kaynaktan biri su verir, öteki enerji kaybettirir. Başlangıçta verimli taraf rastgele belirlenir. Birkaç tur boyunca aynı kalır, sonra önceden kestirilemeyen bir anda değişebilir. İki tarafın görünümü aynıdır. Birey ancak seçim yaptıktan sonra sonucu alır. Kaynağın gerçek durumu, değişim sayacı ve rastgelelik bilgisi gizlidir.

İlk soru, bireyin son deneyiminden yararlanıp verimli kaynağa geri dönmesi ve koşullar değişince eski tercihinden vazgeçebilmesidir. İlk denemede doğru tarafı bilmesi beklenmez.

- Önce hep sola gitme, rastgele seçim ve başarıda kalıp kayıpta taraf değiştirme davranışlarını karşılaştır. Sonuncusu belleği olan basit bir karşılaştırma kuralıdır. Bireye hazır çözüm olarak yükleme.
- Aynı gözlem altında farklı geçmişlerin farklı eylemleri avantajlı kıldığını kontrol et. Sürekli bir tarafta kalmanın kazandırdığı bir dünya kurma.
- Ortalama yaşam süresini, beklenmedik değişimden sonra toparlanma süresini ve yeni başlangıçlardaki enerji kazancını izle. Başlangıç enerjisi, bedeller ve geçiş eşiği ilk ortam denemesinde belirlenecek.
- Bu oyun tek bir kısa iz ile çözülürse o iz yeterlidir. Öğrenilmiş bir davranışla tasarımcının yazdığı davranışı ayrı kaydet. Yeni bir bellek birimi için yeni bir ihtiyaç bekle.

### 001 sonuçları ve yorum

Dünya iki yönden birine su verir. Her tur sonunda %10 olasılıkla yön değişir. Su +1, susuzluk −2 enerji getirir. Enerji tavanı ve yenilenme değeri 12’dir. Ölümde yalnız enerji yenilenir. Birey enerjiyi, doğru yönü, zamanı ve değişim bilgisini görmez.

İlk öğrenen yapı beş satırlı bir sayım tablosudur. Başlangıç ve önceki yön × sonuç için ayrı satırlar vardır. Her yönün su ve deneme sayıları deneyimle güncellenir. Birey düzeltilmiş başarı oranı yüksek yönü seçer, eşitlikte veya %5 keşif sırasında rastgele davranır. Hangi durumda kalacağı veya döneceği öğretilmedi. İzin biçimini ve öğrenme işlemini biz tasarladık. Sinir ağı, kendiliğinden yapı büyümesi ve uyku henüz yok.

Her yöntem aynı 64 ortam akışında 512 alışma turu ve 1.024 ölçüm turu geçirdi. Ölçüm başında enerji yenilendi, öğrenme sürdü. Bunlar geçici deneylerdir. Kişisel bireyin yaşamı ayrıdır.

| Yöntem | Su bulma | Tur başına ham enerji | 1.024 turda ortalama ölüm | Bağımsız kaynakta su bulma |
|---|---:|---:|---:|---:|
| Hep sol | %49,89 | −0,503 | 68,72 | %49,76 |
| Rastgele | %50,13 | −0,496 | 47,05 | %49,75 |
| Hazır kal veya değiştir kuralı | %90,02 | +0,700 | 0 | %50,03 |
| İz olmadan öğrenme | %51,78 | −0,447 | 62,08 | %49,80 |
| Yalnız önceki yön | %50,76 | −0,477 | 61,31 | %50,02 |
| Önceki yön ve sonuç | **%87,92** | **+0,637** | **0** | **%50,06** |

Ölçütler en az %80 su bulma, basit ve eksik izli kolların en iyisine en az 20 yüzde puanı fark ve %50 değişim ortamında %47–53 aralığıydı. Üçü de geçti. Arada yeniden değişim olmadığında kaynak değişimini izleyen ikinci seçimde başarı %97,53 oldu. Hazır kural bu oyunda daha yüksek başarı sağladı. İlk kazanım, geçmişin bilgi taşıdığı koşullarda küçük bir izden yararlanarak davranış öğrenmek.

### Çalıştırma ve devam

Dosyayı indirip bulunduğu klasörde şu komutu çalıştır. Geçici karşılaştırma kişisel kayda dokunmaz.

```bash
python DIBEKGOZ_001.py
```

Kendi bireyini başlatmak isteyen dış araştırmacı boş bir yerel klasörde ilk komutu bir kez, sonraki oturumlarda ikinci komutu kullanır.

```bash
python DIBEKGOZ_001.py --kip dogum --adim 4096
python DIBEKGOZ_001.py --kip devam --adim 1024
```

Kişisel birey için Colab’da dosya /content altındayken yalnız devam komutunu kullan. Bu komut canlı durumu ilerletir. 002 hazırlığı için çalıştırma.

```python
%run /content/DIBEKGOZ_001.py --kip devam --drive --adim 1024
```

Kayıt adı `Dibekgoz_guncel.json`. Drive kipinde ana dizinde, yerelde çalışma klasöründedir. Varsayılan deneme Drive istemez. Kişisel kayıt yoksa veya bozuksa devam durur. Tek oturum kullan. Her 512 adımda ve oturum sonunda geçici dosya doğrulanıp güncel kaydın yerini alır. Kesintide kilit kalırsa diğer yazıcının kapandığını doğrulamadan kilidi kaldırma.

CPU’da 2.048 + 2.048 adım iki ayrı süreçte kesintisiz 4.096 adımla bayt düzeyinde eşleşti. Bozuk kayıt ve ikinci doğum reddedildi. İlk durum Drive’a aktarıldı ve geri okundu. Colab üzerinden bağlanma, Drive üzerinde dosya değişimi, hizmetin geçmiş sürüm saklama davranışı ve başka işlemciler henüz sınanmadı.

## Hesaplama donanımdan nasıl ayrılacak?

İlk günden itibaren hedef CPU, farklı GPU’lar ve gelecekte geliştirilecek işlemciler için taşınabilir bir işlem tanımıdır. Henüz denenmemiş bir çipte uyumluluk garantisi vermiyoruz.

| Sorumluluk | Kural |
|---|---|
| Dünya | Gözlemi üretir, eylemi uygular, sonucu ve maliyeti döndürür. |
| Birey | Yalnızca izin verilen gözlem, kendi durumu ve deneyim sonucuyla değişir. Kendi ihtiyaçlarına göre gelişebilir. |
| Hesaplama | Gereken işlemin anlamı, girdisi, çıktısı, sayı hassasiyeti ve kabul edilen hata açıkça tanımlanır. |
| Donanım uyarlaması | Önce küçük bir CPU karşılığı kurulur. GPU ve yeni işlemciler aynı işlemi kendi yöntemleriyle gerçekleştirir. Desteklenmeyen işlem açıkça bildirilir. |
| Kalıcı durum | Veriler cihaz adreslerinden, sürücüden ve geçici çalışma belleğinden bağımsız saklanır. |

İlk taşınabilirlik denemesinde küçük bir durumdan aynı gözlem dizisini yürüt. Kararları ve durum değişimini karşılaştır. Sayısal fark için kabul sınırını kullanılan işlem belirlesin. Donanım değiştirmek bireyi baştan eğitmeyi gerektirmemeli.

## Tek birey, tek güncel kayıt

**GitHub’da projenin geçmişi, Mustafa Akbaş’ın Google Drive alanında bireyin yalnızca güncel hâli tutulur.** README'deki aşama özetleri kodla birlikte kalır. Modelin eski hâlleri, bölüm kayıtları, uzun günlükler, video ve eğitim arşivleri birikmez. Bireyin öğrendiği iç bellek güncel durumun parçasıdır.

- **Açılış.** Kişisel devam kipinde mevcut kaydı bul, bütünlüğünü ve sürüm uyumunu doğrula. Drive kapalıysa, kayıt bozuksa veya beklenen kayıt bulunamazsa dur. Sessizce sıfırdan başlama. İlk doğum açık bir işlemdir.
- **Devam.** Bireyin değişebilen yapısını, öğrenilmiş değerlerini, etkin belleklerini, varsa öğrenme güncellemesinin iç durumunu, oyun durumunu, adım sayısını ve rastgelelik üreteçlerini birlikte geri yükle. Oyunun gizli bilgileri bireyin gözlemine karışmasın.
- **Duraklatma.** Tamamlanan bir adımın sınırında dünyayı ve bireyi birlikte durdur. Kapalıyken zaman, açlık, enerji tüketimi ve öğrenme ilerlemez. Uyku gerekiyorsa bu, çalışan sistemin yaptığı ayrı bir öğrenme etkinliğidir.
- **Yazma.** Tek yazıcı kullan. Yeni durumun güvenli biçimde yazılıp geri okunabildiğini doğrulamadan geçerli kaydı bozma. Geçici alan ihtiyacını önceden ölç. Alan yetmezse yazmayı durdur. Başarılı değişimden sonra geçici kopyayı temizle. Drive’ın sürüm ve çöp kutusu davranışını kota hesabında ayrıca denetle.
- **Kesinti.** Düzenli olarak aynı güncel kaydı yenile. Ani bağlantı veya Colab kesintisinde son doğrulanmış adımdan sonrası kaybolabilir. Kayıt sıklığı ölçülen maliyete göre seçilecek. Güncel kaydın kendisi kaybolursa tarihsel yedekten dönüş imkânı yoktur.
- **Bağımsız çalıştırma.** GitHub’dan kodu alan biri kendi yerel bireyini sıfırdan başlatabilmeli. Mustafa’nın Drive hesabı, dosyaları veya erişim bilgileri gerekmez. Yerel deneme kişisel devam kaydının üzerine yazamaz. Özel durum, erişim anahtarları ve bağlantı bilgileri depoya girmez.

Her yeni durum biçiminde durdurup açmayı sına. Küçük bir denemeyi kesintisiz yürütüp aynı başlangıçtan bir kez de durdurup yükleyerek yürüt. Sonraki gözlem, eylem ve öğrenme güncellemesi uyuşmalı. Bu karşılaştırma geçici deneme verisiyle yapılır.

## Kaba yön ve devir kuralı

İlk hedef basit bir dünyada deneyimin davranışı değiştirmesi. Ardından kazanımların yeni dünyalara taşınması, sınırlı bellekte seçim, dinlenme sırasında kalıcı öğrenme ve giderek daha bağımsız gelişim araştırılacak. Bunlar araştırma yönleridir. Hangi işlevin ne zaman gerektiğini oyun belirler. Bir sonraki oyun yıllar öncesinden tasarlanmaz.

### Aşama kaydı

| Aşama | Durum | Ne öğrendik veya neye karar verdik? | Sıradaki iş |
|---|---|---|---|
| 000 | Tamamlandı | Proje adı Dibekgoz. Tek birey, ihtiyaçtan doğan yapı, taşınabilir hesaplama ve tek güncel durum ilkeleri benimsendi. | 001 için ilk ihtiyacı ve oyunu seç. |
| 001 | Tamamlandı | Yön ve sonuç iziyle %87,92 su bulma. Bağımsız dünyada %50,06. Durdurma ve devam eşit. | Tek adımlık izin gecikme sınırını incele. |
| 002 | Öneri | Araya ilgisiz gözlem girdiğinde yararlı deneyim korunabiliyor mu? | Önce küçük bir geçici dünya kur. |

**Her çalışma sonunda bu dosyayı güncelle.** Üst tabloya gerçek son durumu yaz. Aşama kaydına kısa bir satır ekle veya açık satırı güncelle. Oyun, ihtiyaç, denenen değişiklik, gözlenen sonuç, korunan ya da kaybolan beceri, kalan sorun ve sonraki tek iş anlaşılır olsun. Çalışan kod oluştuğunda dosya yolunu, Türkçe başlatma ve devam komutlarını, uyumlu durum biçimini ve son doğrulanmış çalışma ortamını ekle. Başarısız denemeleri kısa gerekçesiyle kaydet. Özel model dosyalarını ve geçmiş durum kopyalarını ekleme.

Bir sonraki ajan yeni bir oturumda şu soruyu yanıtlayabilmeli. **Dibekgoz bugün ne yapabiliyor, hangi ihtiyaç karşısında zorlanıyor ve sıradaki küçük deneme bu konuda bize ne öğretecek?**
