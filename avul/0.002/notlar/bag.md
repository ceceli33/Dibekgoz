# AVUL · Yeni gözlemle bağ kurma

[Üç kanallı aday](../kit/bag.py) her anda 32 boyutlu görsel etkinliği ve geçmişten taşıdığı üç vektörü kullanır. Üç geçici kanal sıfırdan başlar. Ağın 12 girdisi kanalların birbirleriyle ve o anki etkinlikle iç çarpımlarıdır. 16 birimli ara katman üç yazma ve üç okuma değeri üretir. Yazmada sigmoid her kanalın yeni duyuma ne kadar yaklaşacağını, okumada softmax her kanalın tahmindeki payını belirler. Normalize edilen birleşim bir sonraki duyum tahminidir.

Öğrenci bütün geçişlerde aynı işlemi yapar. Gözlem numarasını, değişimin zamanını, şekil kimliğini ve sınav etiketlerini almaz. Sınavda yeni kalıcı bağlantı oluşturulmaz. Geçici bağların gücü değişir. Üç kanal ve öğrenme yöntemi araştırmacı seçimidir.

Eğitimde her t anında t+1 gözlemi ile kosinüs kaybı hesaplanır ve zaman boyunca geriye yayılır. Altı dönem, en fazla 128 akışlık gruplar ve Adam kullanılır. Öğrenilen 310 Float32 değer 1.240 bayt, akış başına üç geçici vektör 384 bayt tutar. Görme yolu ve geçici hesap alanları bu sayılara dahil değildir.

## Birim denetimi

Şekil sınavından bağımsız sentetik kontrolde 16 rastgele merkez, değişim olasılığı 0,12 ve tek gözlemlik bozulma olasılığı 0,24 kullanıldı. Her vektöre standart sapması 0,15 olan Gauss gürültüsü eklendi. 4.096 eğitim ve 600 denetim akışı 26'şar adım sürdü. Veri tohumu 45090, eğitim tohumu 800 idi.

- Sonraki gözleme ortalama kosinüs benzerliği 0,5589, son gözlemi kopyalama 0,4942 oldu.
- 1–25 uzunluğunda her önekte ve akışların sırası ters çevrildiğinde en büyük tahmin farkı sıfırdı.
- 16 parametrede çift duyarlıklı merkezî sonlu fark ile geriye yayılım arasındaki en büyük mutlak fark 4,1 × 10⁻¹² idi.
- Bu sayılar yalnız uygulama kontrolüdür. AVUL 0.002 kabul sınavına puan olarak girmez.
