# AVUL 0.001 · Belleği ve önceki okuyucuları yeniden eğitme

Bu basamakta kullanılan ağırlıklar çalıştıranın bilgisayarında üretilir. [Eğitim betiği](kur_orta.py) önce [önceki görme yolunu](ALT_KAYNAKLAR.md) kullanarak eğitim kartlarını sinir ağının 32 sayılık iç etkinliklerine dönüştürür. Bu iç gösterim hesap sırasında oluşur. Tek bir dış duyumun boyutu 28 bayt kalır.

## REV7 · On iki gözlemden dördünü hatırlamak

Bir öğrenciye 12 ipucu ve karşılık çifti gösterildiğini düşünün. Daha sonra sorunun hangi ipucuyla ilgili olacağı bilinmiyor. [Seçici](b7/kod/kalici7.py) kayıtların benzerliklerine bakarak 12 kayıttan seçilebilecek 495 farklı dörtlüğü puanlar. Eğitimde sonraki gözlem bir kayıp hesabında kullanılır. Seçim anında bu gözlem verilmez. Eğitim, başlangıç başına 500 adımda 96'şar bölüm görür. Aynı seçici sonraki aşamalarda karşılaştırma amacıyla kullanılır.

Bu seçicinin başlatma tohumu `21200000+i`, örnekleme tohumu `21320000+i` değerindedir. İçeriğini diğer REV7 başlıklarından bağımsız öğrenir. Bu nedenle paket, REV6'nın eğitimini ve REV7'nin kullanılmayan kollarını içermez. Seçicinin [dokuz parametre dizisi](b7/kod/temel7.py) tüm 12 başlangıçta tarihsel deneydekiyle birebir karşılaştırıldı. REV6, REV7 ve REV8'in girdi bankaları, sonraki sınavlarda eski bir paketin tekrarlanıp tekrarlanmadığını sınamak için tutulur. Her bankada 512 sentetik duyum ve 32 stil numarası bulunur.

## REV8 · Gözlem, aktarım ve seçim

- [Gözlem](b8/kod/algila8.py) için 49.152 görüntü dizisi oluşturulur. Öğrenci bir sahneye kaç kez bakacağını ve açık görüntüleri nasıl karıştıracağını öğrenir.
- [Aktarım](b8/kod/aktar8.py) 480 × 64 eğitim bölümünde bir ipucu, bağlam ve karşılık arasındaki ilişkilerden yeni bir görüntü tahmin eder.
- [Esnek seçici](b8/kod/sec8.py) 24.576 bölümde her biri 12 kayıt içeren geçmişlere bakar. Boş olmayan 4.095 alt kümeyi değerlendirir. Hatalı tahminin yanı sıra bir kaydı saklamanın da işlem bedeli vardır. Bedel katsayısı araştırmacı tarafından belirlenmiştir.

REV10 bu üç ağı [kaynak kodundan](b8/kod/kos8.py) yeniden eğitir ve sabitler. Karşılaştırmalar için gereken dosyalar çalışma sırasında yerel olarak oluşur.

## Doğrulama

Yalnız bu basamağı ayrıca çalıştırmak için [alt katmanları](kur_alt.py) daha önce kurmuş olduğunuz bir kopyada `python -B kur_orta.py --strict` komutunu kullanın. `--adet 1` seçeneği yalnız ilk öğrenciyi üretir. Tam ölçüm 12 başlangıç gerektirir. Yeni çıktılar mevcut çalışmaların üzerine yazılmaz. [Kaynak ve girdi özetlerini](b8/ORTA.sha256) ve [üretilen ağırlık dosyalarının beklenen özetlerini](b8/beklenen.sha256) ayrı ayrı inceleyebilirsiniz. Sayısal kütüphane veya sıkıştırıcı farkı dosya özetlerini değiştirebilir. Bu durumda `--strict` durur, varsayılan çalışma bir uyarı gösterir.
