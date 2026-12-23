# Dibekgoz

AkbasCore’un beşinci deposu · Proje sahibi Mustafa Akbaş · Çalışma dili Türkçe

**Dibekgoz, giderek zorlaşan oyun dünyalarında yaşayarak öğrenen ve öğrendiklerini bir sonraki dünyaya taşıyan tek bir sistem yetiştirme projesidir.** Silikon Hipokampüs araştırması burada devam ediyor. Hangi iç yapıların gerekli olduğunu, sistemin karşılaştığı sorunlar ve deneyimlerinden ne öğrendiği belirleyecek.

## Yeni oturumda önce burayı oku

| Alan | Güncel durum |
|---|---|
| Son güncelleme | 23 Aralık 2026 |
| Aşama | 000 · Kuruluş ilkeleri yazıldı |
| Son tamamlanan deney | Önceki depoda TEST963 REV3. Donmuş modelle yürütülen seri burada kapandı. |
| Dibekgoz’un çalışan sürümü | Henüz yok. İlk eğitim başlamadı. |
| Canlı durum | Henüz oluşturulmadı. Drive bağlantısı ve kayıt biçimi uygulanmadı. |
| Etkin oyun | Henüz seçilmedi. Aşağıda ilk aday var. |
| Sıradaki iş | 001 · İlk oyunda hangi yeteneğin yaşam süresini artıracağını belirle. Basit bir davranışla oyunun geçilip geçilemediğini dene. |
| Açık kararlar | İlk ihtiyaç, gözlemler, eylemler, başarı eşiği, hesaplama yöntemi ve kayıt için ayrılabilecek alan |
| Bir sonraki ajanın ilk çıktısı | Tek oyunluk kısa tasarım ve en ucuz çalıştırılabilir deneme. Sonuç alınmadan sonraki oyunları ayrıntılandırma. |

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

### 001 için aday oyun · İki su kaynağı

**Durum öneri.** Henüz oyun veya eğitim kodu yok.

Birey her turda aynı kavşaktan başlar. İki kaynaktan biri su verir, öteki enerji kaybettirir. Başlangıçta verimli taraf rastgele belirlenir. Birkaç tur boyunca aynı kalır, sonra önceden kestirilemeyen bir anda değişebilir. İki tarafın görünümü aynıdır. Birey ancak seçim yaptıktan sonra sonucu alır. Kaynağın gerçek durumu, değişim sayacı ve rastgelelik bilgisi gizlidir.

İlk soru, bireyin son deneyiminden yararlanıp verimli kaynağa geri dönmesi ve koşullar değişince eski tercihinden vazgeçebilmesidir. İlk denemede doğru tarafı bilmesi beklenmez.

- Önce hep sola gitme, rastgele seçim ve başarıda kalıp kayıpta taraf değiştirme davranışlarını karşılaştır. Sonuncusu belleği olan basit bir karşılaştırma kuralıdır. Bireye hazır çözüm olarak yükleme.
- Aynı gözlem altında farklı geçmişlerin farklı eylemleri avantajlı kıldığını kontrol et. Sürekli bir tarafta kalmanın kazandırdığı bir dünya kurma.
- Ortalama yaşam süresini, beklenmedik değişimden sonra toparlanma süresini ve yeni başlangıçlardaki enerji kazancını izle. Başlangıç enerjisi, bedeller ve geçiş eşiği ilk ortam denemesinde belirlenecek.
- Bu oyun tek bir kısa iz ile çözülürse o iz yeterlidir. Öğrenilmiş bir davranışla tasarımcının yazdığı davranışı ayrı kaydet. Yeni bir bellek birimi için yeni bir ihtiyaç bekle.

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

İlk uzun eğitimden önce durdurup açmayı sınayacağız. Küçük bir denemeyi kesintisiz yürütüp aynı başlangıçtan bir kez de durdurup yükleyerek yürüteceğiz. Sonraki gözlem, eylem ve öğrenme güncellemesi uyuşmalı. Bu karşılaştırma geçici deneme verisiyle yapılır.

## Kaba yön ve devir kuralı

İlk hedef basit bir dünyada deneyimin davranışı değiştirmesi. Ardından kazanımların yeni dünyalara taşınması, sınırlı bellekte seçim, dinlenme sırasında kalıcı öğrenme ve giderek daha bağımsız gelişim araştırılacak. Bunlar araştırma yönleridir. Hangi işlevin ne zaman gerektiğini oyun belirler. Bir sonraki oyun yıllar öncesinden tasarlanmaz.

### Aşama kaydı

| Aşama | Durum | Ne öğrendik veya neye karar verdik? | Sıradaki iş |
|---|---|---|---|
| 000 | Tamamlandı | Proje adı Dibekgoz. Tek birey, ihtiyaçtan doğan yapı, taşınabilir hesaplama ve tek güncel durum ilkeleri benimsendi. | 001 için ilk ihtiyacı ve oyunu seç. |
| 001 | Öneri | İki su kaynağı fikri var. Ölçülmüş sonuç yok. | Ortamı ucuz davranışlarla sına, sonra ilk bireyin gereksinimini yaz. |

**Her çalışma sonunda bu dosyayı güncelle.** Üst tabloya gerçek son durumu yaz. Aşama kaydına kısa bir satır ekle veya açık satırı güncelle. Oyun, ihtiyaç, denenen değişiklik, gözlenen sonuç, korunan ya da kaybolan beceri, kalan sorun ve sonraki tek iş anlaşılır olsun. Çalışan kod oluştuğunda dosya yolunu, Türkçe başlatma ve devam komutlarını, uyumlu durum biçimini ve son doğrulanmış çalışma ortamını ekle. Başarısız denemeleri kısa gerekçesiyle kaydet. Özel model dosyalarını ve geçmiş durum kopyalarını ekleme.

Bir sonraki ajan yeni bir oturumda şu soruyu yanıtlayabilmeli. **Dibekgoz bugün ne yapabiliyor, hangi ihtiyaç karşısında zorlanıyor ve sıradaki küçük deneme bu konuda bize ne öğretecek?**
