# Dibekgoz • AVUL 0.004 REV2 • 30 Aralık 2026

AkbasCore AI. İç araştırma. Eski arşiv salt okunur, ayrı dal. 0.003 REV2'nin sekiz kazanımı eski kayıtların yürütülmesi ile korunacak. Yeni dala sekiz becerinin aktarıldığı iddia edilmeyecek. Önceki 0.004’ün giriş biçimi, üreticileri ve soru / puanlayıcı kodu aynen kullanılır. Her pakette 12 + 16 = 28 bayt. Sabit görsel 85, işitsel 33 paket. 0.004 src/ortam.py ve PLAN.md içindeki son altı saklı çift korunur.
## On ana ölçüm ve karar
1. Sabit toplam alanda nesne miktarını eşleme %90.
2. Sabit toplam sürede ses miktarını eşleme %90.
3. Görüntü örneklerinden görüntüye ilişki %90.
4. Ses örneklerinden sese ilişki %90.
5. Görüntü örneklerinden sese ilişki %80.
6. Ses örneklerinden görüntüye ilişki %80.
7. Altı saklı girdi çiftine çapraz aktarım %85.
8. Tek gösterimden çapraz aktarım %80.
9. Üç eskiden sonra iki yeni gözlemle kural değişimi %85.
10. Bir aykırı gözlem ve iki tutarlı gözlemle yeniden karar %80.
Her yeni havuzda 12 ayrı öğrenci, alan başına her öğrencide 256 karar. Her alan barajı ve %85 ortalama iki havuzda da sağlanmalıdır. Yuvarlama, soru eleme ve en iyi öğrenciyi seçme yok. 3–10 işlem ikizleri, eşitlikte yanlış, dört seçenek dış puanlayıcıda, 1–2 benzerlik. Ana kararı yalnız bu on sınav belirler. Sayma, olayları ayırma, elle işlem seçme, örneği sıraya göre elle atma ve kuralı söyleme yok. Öğrenciye yalnız duyusal etkinlikler sunulur. İlişki eğitiminde tek duyu ve sonraki gözlem hedefi, ortak gösterim eğitiminde eşzamanlı duyular var. Duyuların miktarca eşleşmesi ve panonun sırası bilgilendiricidir.
## Veri ve seçim
Yeni bankalar 31 kaydırmalı tohum ailesinden, 0 eğitimde 4.608 eş, 1 ve 2 geliştirmede 768'er eş. 3,4 A ve 5,6 B her biri 768 yeni eş. 3–6 kilit sonrasına kalır. Önceki 0.004'ün tüm bankalarıyla ve kendi aralarında tam paket dizileri çakışmayacak. Test soruları yeni tohumlarla üretilecek. Eski 0.004'ün dondurulmuş 12 öğrencisi aynı yeni sorularda ayrı kontrol. Eski kararlara bakarak sınavda ayar değiştirme yok.
Geliştirmede önce ortak temsil alternatiflerini her iki duyuda serbest ve sabit eşlemenin en düşük doğruluğuna, sonra ortalamaya göre sırala. İlişki ve bellek adayları için on alanda en düşük baraj farkı, sonra ortalama, sonra erken sıra. Geliştirmede belirlenen düzenle tüm 12 öğrenciyi sıfırdan eğit. Son sınavda herhangi bir dış geçmiş kesme veya güven ayarı uygulanmayacak. Araştırma tanıları geçiş hesabına eklenmeyecek. Aynı duyusal eğitim kümesi üzerinde deterministik eşleme ağı bir kez eğitilebilir. Her tohumda yeni ilişki ağı ve eğitim panoları.
## Ek araştırmalar
1. Geçmişin katkısı için tam örnek dizisi ile dışarıdan son bir ve iki gözleme kısaltılmış aynı sorular.
2. Aynı uzunlukta ve başlangıcı aynı üç düzen. Kararlı, geçici aykırılık ve kalıcı değişim. İlk ayrışma anında geçici ve kalıcı akışlar özdeşse birbirinden ayrılamaz. İkinci gözlemden sonra ve sonraki adımda ayrı sonuç.
3. Eşlenmiş ve karıştırılmış duyu çiftleri, yalnız sabit koşul, örnek ve soru kaldırma.
4. Tek örnek ve saklı çifti aynı anda içeren ek sınama.
5. Geri bildirim almadan yeni kanıtla hata düzeltme, doğru kararı bozma ve örneksiz yeniden düşünme kontrolü. İçsel hata farkındalığı için tek başına düzeltme yetmez.
01–05 koruma, giriş ve ayrım. 06–15 ortak gösterim. 16–30 ilişki, geçmiş seçimi ve yeni kanıt. 31–40 hata, transfer ve seçim. 41–45 ek tanılar. 46–50 yeniden eğitim ve kilit. 51–55 yeni ana sınavlar ve ek araştırmalar. 56–60 belirsizlik, bağımsız sayım, tekrar, sekiz alan ve karar. Her tur bir gerçek araştırma veya denetim adımıdır.
