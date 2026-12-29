# Dibekgoz · AVUL 0.002 için tek hedef

**Durum · Tamamlandı.** [AVUL 0.002 sonuçları](0.002/). [0.001](0.001/) dizini korundu. İlk hedef metni aşağıdadır. Sonradan onaylanan iki ayrı %80 başarı eşiği, iki ek gözlem sınırı ve eski ölçütlerin korunması [uygulanan plana](0.002/kit/PLAN.md) kaydedildi. Her iki havuzda da birincil koşullar sağlandı. Son görüntülerin birebir aynı olduğu alt grupta başarı %78,38 ve %77,86 oldu.

## Sınavdan önce belirlenen hedef

**Aynı geçmişi gören öğrenci, farklı bir kart belirdiğinde en fazla iki yeni gözlemle kalıcı değişimi tek seferlik algı hatasından ayırt edebilsin.**

## Bu soruyu neden seçtik?

Bir kareden sonra üçgen belirdi. Bir anlığına mı yanıldık, yoksa önümüzdeki kart gerçekten değişti mi? İlk görüntü her iki durumda da aynı olabilir. Öğrenciye düşünmesi için iki yeni gözlem veriyoruz. Kararın işe yarayıp yaramadığını, öğrenciye cevabı söylemeden sonraki tahmininden ölçeceğiz.

0.001'de farklı dizileri bir araya getirince güncelleme hızı şans düzeyini geçti. [Aynı dizideki olayları karşılaştırınca](0.001/b10/AKIS.md) sıralama puanı 0,433 ve 0,428 oldu. Sık değişen bir dünyada hep hızlı davranmak, tek bir olayın nedenini anladığını göstermez.

## Önerilen tek karar ölçüsü

1. Geliştirme tamamlanınca üreteç, gürültü dağılımı, bağımsız tohumlar, tahmin zamanı, puanlayıcı ve aday sabitlenir. Geliştirmede kullanılan örnekler sınava giremez. 12 başlangıç için iki yeni sınav havuzunun her birinde öğrenci başına 640 eşleştirilmiş çift kullanılır.
2. Her çiftte geçmiş ve şaşırtıcı gözlem bayt bayt aynıdır. Eski kart A, farklı kart B olsun. Bir kolda B kalır, diğerinde gerçek kart A kalmıştır ve yalnız ilk B görüntüsü yanıltıcıdır. Sonraki iki görüntü aynı çizim ve bozulma kurallarıyla üretilir. Kollar aynı durumdan ayrı ayrı yürütülür. Sıra rastgeleleştirilir.
3. Öğrenci her anda yalnızca o ana kadarki 28 baytlık duyumları görür. Çiftin kimliği, olayın zamanı, kol, şekil adı, doğru cevap ve ilerideki görüntüler gizlidir. Elle yazılmış karar kuralı kullanılmaz. Eğitimin hedefi sonraki duyumdur.
4. İkinci ek gözlemin ardından gelen tahmin için puanlayıcı, B'ye kosinüs benzerliğinden A'ya benzerliği çıkarır. A ve B için yeni çizimler ve sabit bir temsil kullanılır. Aynı iki referans her iki kol için de geçerlidir. Kalıcı değişim kolundaki puan daha büyükse 1, eşitse 0,5, küçükse 0 yazılır. Çiftlerin ortalaması öğrencinin ayırma başarısıdır. Bu yeni ölçüm eski hız AUC'si ile doğrudan karşılaştırılamaz.
5. İki havuz **ayrı ayrı** değerlendirilir. Her havuzda 12 öğrenci ortalamasının 10.000 yeniden örneklemeli %95 aralığının alt ucu 0,50'yi aşmalı ve en az 8 öğrencinin puanı 0,50'den yüksek olmalıdır. Birim öğrencidir. Kollar ve öğrenci içindeki örnekler ayrılmaz. İki ek gözlemden önceki okumalar yalnız tanı amacıyla verilir. Ortak önekte aynı tahminin alınması, bilgi sızıntısı denetimidir.

## Sürüm kuralı

Tek hedef iki havuzda da geçilirse ve 0.001'in altı eski ölçütü aynı protokolde korunursa, temiz kurulumda tekrar sonrasında sonuçlar ile kod bu depoda ayrı bir `avul/0.002/` dizinine kaydedilir. Eski sürüm korunur. Hedef geçilmezse sürüm numarası artırılmaz. Başarısız denemeler kaydedilir. Yeni aday için yeni sınav gerekir. Bu belge bir yayın planıdır.
