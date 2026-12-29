# Dibekgoz · AVUL 0.001

**Geliştirme aşamasında** · AkbasCore AI · Ba-larca (Bağlarca) 0.001 · 01B REV10

[Sınavı Colab'da aç](https://colab.research.google.com/github/ceceli33/Dibekgoz/blob/main/avul/0.001/AVUL_0001.ipynb) · [Görsel anlatım ve 3B örnek](https://github.com/ceceli33/Ba-larca/tree/main/surumler/0.001) · [Akademik yöntem ve bulgular](https://github.com/ceceli33/Ba-larca/blob/main/surumler/0.001/AKADEMIK.md) · [Tek sonraki hedef](../HEDEF.md)

Sarı bir zemindeki daire ortamı gösteriyor. Yeşil zeminli kareyi kırmızı zeminli üçgen izliyor. Daha sonra öğrenci aynı ortamı ve kareyi farklı çizimlerle görüyor. Hangi kartın geleceğini hatırlıyor mu? [Gerçek sınavın ilk sorusu](YONTEM_3B.md) bu örneği adım adım gösteriyor.

**Bu klasör tek başına yeterli.** Deney için özel depolama hesabı, eğitilmiş ağırlık, anahtar, API veya GPU gerekmez. Açık girdiler, programlar, sayısal sonuçlar ve doğrulama özetleri burada. Her gözlem 28 bayt. Bu şekil deneyinde 12 bayt görsel veri kullanılıyor, 16 baytlık ses alanı nötr kalıyor.

## En kolay yol

[Defteri açın](https://colab.research.google.com/github/ceceli33/Dibekgoz/blob/main/avul/0.001/AVUL_0001.ipynb) ve CPU ortamında tek kod hücresini çalıştırın. Varsayılan **Tam deney** ağırlıkları baştan üretir. Hücre, GitHub'dan sürüm klasörünü alır ve gerekirse NumPy'ı geçici bir klasöre kurar. Çıktılar çalışma ortamında kalır. Daha kısa bir tanışma için **İlk örnek** seçilebilir.

## Bilgisayarda temiz kurulum

Linux CPU'da Python 3.12.16 ve NumPy 2.3.5 ile yeniden çalıştırıldı. Aşağıdaki komutlar farklı sistemlerde bulunabilen BLAS kitaplıklarından kaynaklanan küçük farkları tümüyle ortadan kaldıramaz. Tekrar kaydınıza Git sürüm kimliğini ve ortam bilgisini ekleyin.

```bash
git clone --depth 1 --filter=blob:none --sparse https://github.com/ceceli33/Dibekgoz.git
cd Dibekgoz
git sparse-checkout set avul/0.001
git rev-parse HEAD
cd avul/0.001
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -B calistir.py --tam --islem 2 --cikti tekrar
```

Kurulumdan sonra deney çevrimdışı çalışır. İşletim sistemi geçici klasörünü kullanmak için `--cikti tekrar` kısmını kaldırın. Tekrarda yeni klasör adı verin. Çalıştırıcı mevcut klasörün üzerine yazmaz. `--islem 1` düşük bellekli sistemlerde kullanılabilir.

| Amaç | Kurulumdan sonra aynı dizinde komut | Ne yapar? |
|---|---|---|
| Hızlı kontrol | `python -B calistir.py` | Girdileri doğrular, kayıtlı puanlardan kararları yeniden hesaplar ve zaman sırasını denetler. Eğitim yapmaz. |
| İlk örnek | `python -B calistir.py --ornek --cikti ilk` | İlk öğrencinin ilgili katmanlarını eğitir. `ilk/yerel/ornek.json` dosyasını üretir. |
| Tam deney | `python -B calistir.py --tam --cikti tekrar` | 12 başlangıç, üç geliştirme havuzu, iki son sınav ve sonuç karşılaştırması. |

**Birebir denetim** için eğitim komutlarına `--birebir` ekleyin. Bu seçenek referansla fark saptandığında işlemi durdurur. Olağan çalışmada yerel ölçümlere ve varsa fark uyarılarına bakın. Sıkıştırma sürümü ve işlemci farkı da dosya özetini değiştirebilir. Kararların eşleşmesi ile her dosyanın eşleşmesi ayrı bulgulardır. Python'un denetimleri devre dışı bırakan `-O` seçeneğini kullanmayın.

## Sonucu nereden okuyacağım?

Tam deneyde `tekrar/yerel/karar.json` ortak sonucu, `tekrar/yerel/sinav/` her sınavın ayrıntısını verir. Aynı dizinin `pilot/` altındaki seçim ve `ornek.json` dosyası da incelenebilir. Kayıtlı referanslarla farklar ekranda bildirilir.

| Ölçüm | Sınav 3 | Teyit 4 |
|---|---:|---:|
| Değişebilen sahnenin ilk anını hatırlama | %60,33 | %60,47 |
| İki bileşenli ipucu, dört farklı yanıt | %89,76 | %87,89 |
| Yanlış başlayan eşleşmeyi düzeltme | %86,51 | %84,26 |
| Dört bölüm sonrasında ortak bellek | %80,88 | %80,06 |
| Üç grupta yeni ilişki, özgün eşleme | %84,42 | %83,48 |
| Geometrik okuma | %86,94 | %86,27 |

Her satır bir ölçüt grubundan seçilmiş bir ortalamadır. **6/6**, iki havuzda da altı grubun kendi geçiş koşullarını sağladığı anlamına gelir. Başarı her soruda %100 olmadı. Beş ek araştırma sorusunun **4/5**'i geçti. İlk doğruyu korumada REV9'a göre üstünlük gösterilemedi. Ayrıca [aynı akış içindeki ek denetimde](b10/AKIS.md) gerçek değişime daha yüksek hız verme puanı 0,433 ve 0,428 oldu. Bu puanlar 0,50 olan şans düzeyinin altında.

- [Sınav 3](b10/son/3_karar.json) ve [teyit 4](b10/son/4_karar.json) kararları, [3](b10/son/3.json) ve [4](b10/son/4.json) numaralı ölçümler ile [iki](b10/son/3_ek.json) [ek denetim](b10/son/4_ek.json) ayrı dosyalarda.
- [Plan](b10/PLAN.md), [devralınan eşikler](b9/PROTOKOL.md), [seçim](b10/secim.json) ve [karar hesabı](b10/kod/karar10.py) birlikte okunmalı. Geçmiş sürümlerin havuz numaraları kendi sürümlerine aittir.
- [Alt katmanların eğitimi ve verilerin lisansları](ALT_KAYNAKLAR.md) ile [ara katmanlar](ORTA_KAYNAKLAR.md) önceki bileşenlerin hangi parçalarının yeniden kurulduğunu açıklar. [Kod lisansı](../../LICENSE.md) ve veri lisansları ayrı uygulanır.

## Deneyi denetlemek isteyenler için

1. [Çalıştırıcı](calistir.py) [dosya özetlerini](MANIFEST.sha256) denetler. Eğitim için yeni bir kopya oluşturur. [Alt](kur_alt.py) ve [orta](kur_orta.py) katmanlardan sonra [eğitim](egitim.py) REV9'un 12 ve REV10'un 60 aday dosyasını yeniden üretir. [Beklenen özetler](b10/agirliklar.json) ağırlıkların SHA-256 değerleridir. Ağırlıklar paylaşılmaz.
2. [Ölçüm](olc.py) geliştirme havuzlarını çalıştırır. 2 numaralı havuzdan çıkan seçimi karşılaştırır. Standart sınavlar kayıtlı 0.001 bileşenlerini kullanır. Seçimde fark olursa uyarı verilir. Karar ve referans karşılaştırması ayrı yazılır. Sınav yanıtları eğitim girdisi yapılmaz.
3. [Sınav](b10/kod/sinav10.py) iki havuzda aynı öğrencileri yeni çizimlerle sınar. [Bağımsız okuma](b10/uzman/DENETIM.md) ve ek kontroller değerlendirme sınırlarını gösterir. Yayımlanmış havuzlar gelecekte yeni adaylar için kör sınav sayılamaz.
4. Eski alt eğitimde doğru veya yanlış geri bildirimi vardı. Son sınavda gizli şekil adı, doğru seçenek veya değişim etiketi öğrenciye verilmez. Duyusal ölçüleri ve deney kurallarını araştırmacı tasarladı. Altı becerinin tek bir sürekli öğrenen ağda birleştiği, konuşma anlama ya da Transformer üstünlüğü gösterilmedi.

**Atıf önerisi** · AkbasCore AI (2026). *Dibekgoz, AVUL 0.001, Ba-larca (Bağlarca) 0.001, 01B REV10*. Deney kodu ve ölçümler. GitHub, ceceli33/Dibekgoz, avul/0.001. Kullandığınız Git kimliğini ekleyin.
