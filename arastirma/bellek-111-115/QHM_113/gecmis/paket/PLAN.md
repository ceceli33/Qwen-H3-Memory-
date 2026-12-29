# QHM 113 · On sınıflı AVUL aktarım planı

Önce AVUL T170 tam kopya ile karşıt gerçekli ikizde bütün olası soruların ham işaretlerini ve asıl seçicinin gözlemlerini karşılaştır. Üç ek yolun hepsi ilk yanıtı kopyalıyorsa iki dünya 48. turda farklı hedeflere rağmen aynı görünür bilgiyi taşır. Bir çiftte doğru sayısı 10’u, iki yönde doğru sayısı hasarı aşamaz. Sonra aynı mevcut gecikmiş bilgi bütçesini koruyup görünen deneme sonucunu değiştir.

1. Tam kopya ilk işareti tekrarlar.
2. Açık durumda üç yol da kendi %4 hatalı fiziksel işaretini verir.
3. Tek durumda yalnız bir yol bağımsızdır.
4. Devir sırasında 28–44 arasında rastgele seçilen gizli turda bağımsız yol değişir.
5. Sahte durumda devirden sonra eski bağımsız yol fiziksel işaretin tersini taşır.

Beş kolda aynı öncül duyular, soru, eksiklik ve varışlar kullanılacak. Yöntemler eşit ağırlık, son itiraz eden yol, birikimli çelişki oranı, doğrusal lojistik tahmin ve sekiz hücreli ağ. Son iki modelin tek eğitim hedefi gelen yanıtın ilk işaretten ayrışmasıdır. Her yöntem için aynı sekiz eşik, önce açık, tek, devir toplamında çift yön eksi hasar, sonra daha az hasar, ardından toplam doğru ile seçilir. Sinir ağı ana adaydır. Sahte ve tam kopya eğitim ve ayara giremez.

Başlangıçlar 113900–113919 eğitim, 113920–113931 eşik, 113932–113955 grup A, 113956–113979 grup B. Ölçü birimi iki karşıt dünya tek bir başlangıç sayılacak şekilde çifttir. Her grup ve koşul ayrı verilir. On bin eşli yeniden örneklemede devir ve sahte koşulunda adayın dört karşılaştırmaya göre net farkının %95 alt sınırı her iki grupta sıfırı aşmadan üstünlük ilan edilmez. Tekrar için Python, NumPy ve SciPy gerekir.
