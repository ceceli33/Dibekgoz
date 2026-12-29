# Bağlarca · AVUL 0.002 çizim havuzları

Her havuz eski 80 × 80 kart üretecinin dört şekil, dört zemin ve 32 çizim için ürettiği 512 paketten oluşur. Ortak görme ağının girişi yine 28 bayttır. İlk 12 bayt görsel içerik taşır, son 16 bayt onaltılık 88 değerindedir. Şekil ve renk indisleri yalnız ortamın çizimleri oluşturması içindir. Öğrenciye yalnızca görünen paketler veya bunlardan sabit görme ağının ürettiği etkinlikler iletilir.

Sıfır tabanlı j havuzu için 72.000.000 + j × 500.000 numarasından itibaren 500.000 aday sırayla taranır. Bir çizimden üretilen 16 paket kendi içinde ayrık olmalı ve daha önceki hiçbir paketle birebir çakışmamalıdır. Bu ölçütü sağlayan ilk 32 çizim kullanılır. Gözlem başarısına veya herhangi bir modelin tahminine göre eleme yapılmaz.

Karşılaştırma kümesi önceki görme eğitimini, rakamları, eski şekil havuzlarını ve REV10 sonuna kadar kaydedilen sınavları içerir. İlk gelişim havuzundan önce 58.698 benzersiz paket vardır. Eski 12 baytlık görsel kayıtlara karşılaştırma için aynı 16 nötr bayt eklenir. Yeni çizimler önceki 16 renk ve şekil birleşimini korur. Bu işlem yeni paketlere aktarımı ölçer. Tümüyle yeni nesne sınıflarına genellemeyi ölçmez.

`build(n)` ilk n havuzu üretir. `ids(n)` aynı havuzların çizim numaralarını döndürür. Kaydedilmiş numaralarla yapılan `build(n, ids=...)` çağrısı kodlamayı ve ayrıklığı yeniden denetler. Baştan tarama ile çizim numaralarının ilk kabul edilen adaylar olduğu ayrıca doğrulanabilir.

Geliştirme havuzu için 72.000.000'dan başlayan tam tarama iki kez aynı 512 paketi verdi. Süreyi azaltmak için yalnız bu ilk taramanın çizim numaraları modülde tutuldu. Hızlandırılmış üretim de aynı baytları verdi. Ham dizinin C sırasındaki SHA-256 özeti `707d586371501cafdc7ffe83cf8bd1bb5b4cf5674a4729eef674e17e5cc81eef`. Bu kontroller sırasında sonraki havuzlar açılmadı.
