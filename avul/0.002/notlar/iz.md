# Geçici bellek — iz adayı

Ağ, yeni görüntünün gelmesinden sonra sekiz kaydın birbirini ne ölçüde desteklediğini değerlendirir. Dördü yakın geçmişteki tekil gözlemler, dördü farklı zaman aralıklarını özetleyen üstel izlerdir. Bu düzen son gözlemin etkisiyle birlikte daha uzun geçmişin katkısını da ölçmeye izin verir.

Her 28 baytlık paketi mevcut görme ağı işler. Aday, gelen 32 boyutlu etkinlikleri birim uzunluğa getirir. Sekiz kaydı da ilk gözlem başlatır. Son dört gözlem sırayla kaydırılır. Her üstel iz, yeni gözlem ile önceki izi arasındaki farkın sırasıyla 1/2, 1/4, 1/8 veya 1/16'sını alarak güncellenir. Bu zaman sabitleri tasarım seçimi, karar payları öğrenilmiş değerlerdir.

Sekiz yönün ikili kosinüs benzerlikleri 28 ölçü verir. Buna dört üstel izin uzunlukları eklenir. Eğitim verisiyle standartlaştırılan bu 32 ölçü, 48 gizli birimli tanh ağına girer. Sekiz çıktıya softmax uygulanır. Her çıktı o andaki bir iz yönünün payını belirler. Ağırlıklı toplam bir sonraki gözlemin tahminidir. Puanlayıcı kosinüs benzerliği kullanacaksa bu toplamı yeniden birim uzunluğa getirmelidir.

Eğitim hedefi izleyen duyumun birim vektörüne göre yarım karesel hatadır. Her dizinin ardışık tüm konumları kullanılır. Adam ile 12 geçiş, 512 örneklik gruplar, öğrenme hızı 0,003. Ağ, dağılımı dışarıdan verilmiş olay etiketi, deney zamanı, eş bilgisi, şekil kimliği veya cevap anahtarı almaz. Eğitimdeki karıştırma için verilen başlangıç değeri kullanılır. Tahminler her dizinin kendi geçmişiyle hesaplanır.

## Denetim

Rastgele 4.096 × 26 × 32 eğitim girdisinde tek iş parçacıklı NumPy ile eğitim yaklaşık 3,27 saniye sürdü. Eğitim girdisi tohum değeri 375, ağ tohum değeri 526 idi. Parametreler ve standartlaştırma bilgisi toplam 2.040 Float32, yani 8.160 bayt tutar. Sekiz geçici iz dizi başına 1.024 bayt yer tutar. Donmuş görme ağı ve ara hesap alanları bu toplamlara dahil değildir.

Rastgele 17 × 13 × 32 sınama girdisinde bütün 13 öneği ayrı çalıştırmak veya sonrasını değiştirmek önceki tahminleri değiştirmedi. Satırları ters çevirmede fark sıfır, birinci satırı tek başına işlemede azami fark 9,69 × 10⁻⁸ oldu. Bu testler yalnızca uygulamanın zaman sırasını ve satır bağımsızlığını denetler. Araştırma hedefi için başarı ölçümü asıl sınavla yapılır.
