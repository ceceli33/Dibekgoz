# AVUL 0.006 REV1 · İlk yanıta ne zaman geri dönmeli?

**Mustafa Akbaş · AkbasCore AI · 30 Aralık 2026 · Araştırma sürüyor**

[Bağlarca mimarisi ve gerçek bir karar](https://github.com/ceceli33/Ba-larca/tree/main/surumler/0.001/AVUL_0006_REV1) · [Önceki ağ](../0.005/) · [Sınav planı](PLAN.md) · [Alan tanımları](../0.005/ALANLAR.csv) · [Colab](https://colab.research.google.com/github/ceceli33/Dibekgoz/blob/main/avul/0.006/AVUL_0006_REV1.ipynb) · [Lisans](../../LICENSE.md)

REV10 ile aynı soruda ilk yanıtı alıp ek görüş istemenin yararını ölçüyoruz. **A ve B’de ayrı ayrı 84/84 ağ, 7/7 grup ve ortak beş koşul geçti.** 84/84, tüm soruların doğru cevaplandığı anlamına gelmez. Yeni on alanda 397.494/430.080 doğru (%92,42) var. İlk on alanda ayrı bir dondurulmuş yolun 61.440 kararının 61.440’ı aynı kaldı. Bunların 58.851’i doğru. Paket başına 28 bayt korunur. Bu sayı modelin toplam boyutunu göstermez.

## Nasıl çalışıyor?

1. Görüntü ve ses için üretilen sentetik paketler, önceki sürümün dönüştürücüsü ile ortak yönlere taşınır. Geçmiş panoların seçimi REV10'dan gelir. Dondurulmuş öğrencinin ilk yanıtı bir yöndür.
2. **G** ilk yolun 27 ölçüsünü 24 tanh biriminden geçirir. İki puandan yüksek olanı durmayı veya ek hesap istemeyi belirler. Fark, hataları sıralamak için kullanılır. Sınavda sonradan ayarlanmış eşik yoktur.
3. G açarsa aynı geçmişi kullanan iki yol birlikte çalışır. Biri iki ek bağlantı bloğu ile okur, diğeri damıtılmış küçük ağdır. **H**, 66 ölçüyü 40 tanh biriminden geçirir. Üç çıkıştan en yükseğinin yönünü seçer. İlk yanıtı koruma seçeneği de vardır.
4. Dış değerlendirici, dönen yönü dört seçenekle karşılaştırır. Eşitlik yanlış sayılır. Sınav seçenekleri, doğru yanıt, alan ve öğrenci kimlikleri G ve H'ye girmez. Değerlendirici kontrolleri ayrıca çalıştırır. Ana karar bu sonuçları kullanmaz.

G ve H'nin eğitim hedefleri sonraki gözlemden türetilir. G, ilk yönün duyusal merkeze göre yanlışlığını sınıf ağırlıklı kayıpla öğrenir. H, adayların bir bölümünün doğru olduğu 29.081 panoda doğru yollara dağıtılmış hedefi öğrenir. İki ağ 84 öğrenci arasında ortaktır. 100 tur × 84 öğrenci × 64 pano = 537.600 eğitim örneği. Her ağ için 800 güncelleme yapılır. Tur 100 kullanılır. Seçenek listesi, sınıf dengeleme, tek genişleme sınırı ve tanımlayıcılar tasarlanmıştır. Tamamen kendi mimarisini kurabilme iddiası yoktur.

## Önceden tanımlı beş koşul

| Ölçüm | Sınır | Sonuç |
|---|---|---|
| İlk hatayı sıralama | Birleşik AUROC ≥ 0,70 | 0,72344 |
| Hata yoğunlaşması | Açılanlarda en az iki kat, her havuzda daha yüksek | %15,36 ve %4,43, oran 3,47 |
| Seçici çalışma | %5–60, her ağ ve havuzda iki karar da görülmeli | %32,54, her birinde 602–1.546 açılış / 2.560 |
| Net düzeltme | İki havuzda pozitif, ortak farkın %95 alt ucu pozitif | A +843, B +917, alt uç +0,263 puan |
| Eş bütçe ve sürekli açık | Rastgeleye karşı alt uç pozitif, sürekli açıktan en çok 1 puan geride ve en az %40 az çağrı | Alt uç +0,166 puan, sürekli açıktan +0,023 puan, %67,46 az çağrı |

| Aynı sorular | A | B | Toplam |
|---|---:|---:|---:|
| REV10 ilk yanıt | 198.604 | 197.130 | 395.734 |
| REV1 | 199.447 | 198.047 | 397.494 |
| Düzeltilen yanlış | 2.812 | 3.094 | 5.906 |
| Bozulan doğru | 1.969 | 2.177 | 4.146 |
| H her soruda çalışırsa | 199.398 | 197.996 | 397.394 |
| Sürekli sabit ikili okuma | 201.128 | 200.028 | **401.156** |

[Özet](kayit/summary.json) · [168 satır](kayit/scores.json) · [Karşılaştırmalar](kayit/extra.json) · [Alan içi sonuçlar](kayit/strata.json)

Öğrenci ve havuz içinde aynı sayıda açılışı rastgele dağıtmanın tam beklentisi 396.359,51 doğru. Yüzde puan farkı +0,264 [%95 aralık +0,166 ile +0,355]. İlk yola karşı +0,409 [+0,263 ile +0,541]. Sürekli açık H’ye karşı +0,023 [−0,003 ile +0,046]. 12 başlangıç sırası, soy ve havuzlar birlikte tutularak 20.000 kez yeniden örneklendi. Öğrenciler ortak sorular ve eğitim paylaşıyor. Kararlar bağımsız gözlemler gibi ele alınamaz. İki havuz birlikte 71 öğrenci ilerledi, 13 geriledi. Bunların 11’i iki havuzda da geriledi.

## Hangi yorumlar kanıtı aşar?

- **Sabit ikili yöntem daha doğru.** Tüm sorularda 3.662 fazla doğru verdi. Aynı G açılışlarında sürekli ikiliyi seçmek bile 3.378 fazla doğru verdi. Önceden belirlenmiş beş koşul bu yöntemi geçmeyi içermiyor. Bu kontrol sonuçları ana yanıtlara aktarılmadı.
- **G'nin net yararı tam ayrışmadı.** H sabit tutulup hedefleri karıştırılmış G'nin sıralamasından aynı sayıda soru sonradan seçilince 397.621 doğru var. Fark −0,030 [−0,078 ile +0,014] puan. Bu kontrol sınavdaki açılma sayısını kullandığı için canlı sistem değildir. Gerçek G hata sıralamasında daha iyi (0,723 ve 0,661). Alan, ağ ve havuz içindeki tanımlı 1.678 AUROC değerinin ortalaması 0,697. Birleşik ölçütle aynı hesap değildir.
- **H’nin öğrendiği seçimin etkisi var.** G sabitken eğitilmiş H karıştırılmış eğitim hedefli H’den 2.265, başlangıç ağırlıklı H’den 1.305 fazla doğru verdi. Kontroller tek başına genel akıl yürütmeyi kanıtlamaz.
- **Hesap azalması karşılaştırmaya bağlı.** 430.080 son kararın 139.964’ünde iki ek yol açıldı. Matris çarpımlarındaki çarp-topla sayısı ilk yola göre %44,72 daha fazla, sürekli açık H’ye göre %34,99 daha az. 1.978.368 tekilleştirilmiş ara hesap ve 43.008 onarım başlangıcı ayrıca kaydedildi. Kontrol kolları, yönlendirme dışındaki işlemler, belleğe erişim ve süre bu maliyete dahil edilmedi. A havuzundaki 17.920 son kararın çağrıları doğrudan izlenince 12.764 kapalı örnekte ek yol çalışmadı.
- Deney sentetik görevlerle sınırlı. Gerçek video, fiziksel enerji tüketimi, QHM'nin 126 olaylık halkası ve büyük dil modeli çağrısı sınanmadı.

## Yeniden üretim

Linux, Python 3.11+ ve tam deney için NumPy 2.3.5 kullanın. Depo kökünden başlayın. Çıktı dizini önceden var olmamalı. Tam işlem CPU üzerinde saatler sürebilir. Python'un doğrulamaları kapatan -O kipini kullanmayın.

```bash
python -B avul/0.006/tekrar.py --hizli
python -m pip install -r avul/0.006/requirements.txt
python -Bu avul/0.006/tekrar.py --tam --cikti deney006
```

Hızlı yol kayıtlı sayımları denetler. AUROC ve güven aralıklarını özetten okur. Yeni eğitim veya ham karar denetimi yapmaz. Tam yol [0.005'in](../0.005/tekrar.py) yeniden üretimini de başlatır. Tam bir REV10 çıktısı zaten varsa ikinci komut grubunun son satırı yerine aşağıdaki kısayolu kullanabilirsiniz.

```bash
python -Bu avul/0.006/tekrar.py --tam --rev10 deney005 --cikti deney006
```

Kısayol 968 girdi özetini karşılaştırır. Tam sınamada 0.006 bileşenleri yeniden eğitilir. Eğitim tohumu 6001679, değerlendirme tohumu 3350948600511, A bankaları 1701–1702, B bankaları 1703–1704. Yeni soru bankaları açılmadan plan ve model özetleri yerelde kaydedildi. Bu işlem bağımsız zaman damgası sağlamaz. Artık açık olan tohumlar yalnız tekrar içindir. Yeni çalışmalar yeni sınav gerektirir.

[274 dosyanın özeti](kayit/tekrar.json) 100 turu, ağırlıkları, kontrolleri ve 168 ham sınav dosyasını denetler. Ham kararlar ve ağırlıklar yerelde üretilir. Özel çalışmadaki önceki denemeye özgü kullanılmayan işlevler yayımlanan six/mind.py dosyasından çıkarıldı. Dolayısıyla kaynak kilidinin özeti farklıdır. Karşılaştırılan çıktıların listesi aynıdır. Farklı işlemciler ve sayısal kitaplıklar bayt düzeyinde fark yaratabilir. Hata halinde sonuçları eşleşmiş kabul etmeyin.

| İnceleme | Dosyalar |
|---|---|
| Kararı takip etmek | [Ağ](alt/neuron.py), [eğitim](alt/revlearn.py), [örnek üretimi](alt/prepare.py) |
| Eski kararları ve tohumları doğrulamak | [İlk on alan](alt/once.py), [kilit](alt/checkpoint.py) |
| Sınavı denetlemek | [Akış](alt/exam.py), [puanlama](alt/count.py), [bağımsız sayım](alt/karsisay.py) |
| Ek denetimler | [Hedef karıştırma](alt/extra.py), [işlem](alt/yuk.py), [çağrı](alt/uyku.py), [örnek K07](alt/ornek.py) |

Tam koşudan sonra deney006/alt/R1/ içindeki ornek.json, extra.json, strata.json ve trial/summary.json dosyalarına bakın.
