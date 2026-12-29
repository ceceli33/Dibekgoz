# Bir sonraki görüntüyü öngörme

Öğrenci birbiri ardına 26 görüntü alır. Her görüntü tek bir 28 baytlık duyumdan gelir. Sınavda aynı dizide bir çizim stili tekrar etmez. Her dizide ayrı seçilen gerçek değişim olasılığı %0,5–32, algı bozulma olasılığı %3–42 arasındadır. İki olasılık bağımsızdır. Öğrenci hiçbirini almaz. Değişim önceki gizli rengi veya şekli değiştirir. Algı hatası tek bir gösterimi etkiler. Bu ayrım sadece ortamı kuran ve son puanı hesaplayan koda açıktır.

## Öğrenci

Dört üstel ortalama aynı görüntünün farklı zaman aralıklarındaki geçmişini saklar. Güncelleme hızları 0,08 / 0,25 / 0,55 / 1 olarak tasarlandı. Bir ortalama yeni görüntüyü hızlı izlerken diğeri geç değişir. Dört ortalamanın her biri t anındaki duyumu görmeden önce onu tahmin etmiş sayılır. Bir önceki ortalamanın yönü ile gerçek duyumun yönü arasındaki fark, iki ayrı zaman ölçeğinde birikir. Geçmişin iç tutarlılığı, güncel benzerlik ve bu farkların özetleri karışım ağının girdilerini oluşturur.

Ağ bu dört ortalamayı ne oranda karıştıracağını öğrenir. Eğitim hedefi t+1'de gelen, hatalı olabilen gerçek duyuma yön olarak yaklaşmaktır. Doğru şekil, hangi gözlemin bozuk olduğu ve hangi hızın seçilmesi gerektiği eğitimde verilmez. Önceden eğitilmiş görme çekirdeği kullanılır. Bir öğrenci için eski eğitim bankasından 1.536 akış ve 36.864 ardışık tahmin çifti vardır. Her bir karıştırıcı 32 giriş, 32 ve 16 gizli birim, 4 çıkış ve giriş normalleştirmesiyle 1.716 Float32 sayı tutar. Bir model 6.864 bayt, iki kontrolle birlikte 20.592 bayt. Geçici dört ortalama ve hata özetleri ayrıca 136 Float32 sayı gerektirir. Ağın tamamı 28 bayta sığmaz.

## Kontroller

- Bütün akışlara aynı payları veren ağ da aynı eğitim hedefiyle öğrenir.
- Aynı sayıda ağırlık kullanan ikinci ağın sekiz geçmiş hata özeti sıfırlanır. Gözlem benzerlikleri hâlâ açık kalır.
- Son karşılaştırmada, aynı anda farklı dizilerin tahmin payları bir satır kaydırılır. Bu yalnız puanlayıcının kurduğu bir kontroldür.

Her son havuzda 12 başlangıç × 640 akış × 20 puanlanan an vardır. Öğrencinin sonraki duyumla ortalama kosinüs benzerliği değerlendirilir. Bu sayı doğru yanıt yüzdesi değildir. Gelecek gizlenerek önek kontrolleri yapılır. Öğrenci sınav sırasında yeni gözleme karşı geçici durumunu değiştirir, eğitim parametrelerini değiştirmez.

## Bilgi değerinin sınırı

Birincil AUC, gözlenen gerçek değişim ve yalnız bozulma durumlarında dört hızın ağırlıklı ortalamasını karşılaştırır. İki olayın aynı anda olduğu ve ikisinin de olmadığı anlar dışarıda kalır. Ortalama hız son görüntünün gerçek katkısının doğrudan ölçüsü değildir. Dört ortalama tek tek normalleştirilir. AUC 0,50 ise sıralama şans düzeyindedir. 0,55, rastgele seçilmiş bir değişim ve bir bozulma anından değişime yaklaşık %55 olasılıkla daha yüksek hız verildiğini anlatır.

Farklı dizilerin değişim olasılıkları farklıdır. Öğrenci sadece sık değişen diziyi tanısa da havuzlanmış AUC artabilir. Bu yüzden ana sınavdan önce iki ek teşhis tanımlandı. Her iki olayın da gerçekleştiği dizilerde ikililer yalnız aynı dizi içinde karşılaştırılır. Her uygun dizinin ağırlığı eşittir. İkinci ek ölçüm önceki ve yeni tahmin farkının güncel duyum doğrultusundaki bileşenini karşılaştırır. Her ikisi de yorum içindir, önceden belirlenen geçiş kuralını değiştirmez. Bu koldaki sonuçlar ortak ağırlıklara yazan bellekle birleştirilmiş bir sistemin kanıtı sayılamaz.

[Öğrenci ve ortam](kod/akis10.py) · [Ek denetim](kod/ek10.py) · [Bağımsız kod kontrolü](uzman/DENETIM.md)
