# QHM 116 · On oturumluk CPU araştırması

29 Aralık 2026. QHM 115'in geçici bellek kaldırıldıktan sonraki ağırlık sınamasını temel alıyoruz. 113'ün kabul konumu değişmeyecek. Eski 3B görevdeki tam başarı ile buradaki salt ağırlık başarısı farklıdır. Kapsam 116 içinde on oturumdur. Üç uzman kolu ve bir koordinatör çalışır. Örnekler yapaydır.

1. 115'in salt ağırlık çalışmasını ve 146 → 38 hasar tanısını koddan tekrar üret.
2. Ortak ağırlıklarda aynı adresleri seçip yazım yönünü ayır. 116080–091 dünyalarında pilot. Sıfır yazma kontrolünü de ölç.
3. Bağlantı uzmanı, 3B bölgelerde koruma ve maliyet pilotu.
4. Duyu uzmanı, Bağlarca vektörlerini doğrudan sinirsel okumaya aktar.
5. Kırmızı takım, kanıt ve bağımsız kaynak sorgusu pilotu.
6. Ana karar için A 116100–147 ve B 116150–197, aynı 115 akışının hiç kullanılmamış tohumları. İki kümeyi birleştirme.
7. 3B bölgeler ve uyuyan bağlantılarda bağımsız sınama.
8. Duyu karışımı, eksik veya yanlış adres ve kapasite sınaması.
9. Kopya, kaynak rolü değişimi ve gözlemleri eş ikizlerle bağımsız saldırı.
10. C 116210–241 ve D 116250–281. Değişim takvimini adres başına kaydır, farklı test grubunda tekrarla. Ek olarak ağırlık uzayı dolunca kalan hareket alanını ölç. İlk dokuz çıktının sırasını ve bütünlüğünü denetle.

Her adım sıfır dönüş kodu ve çözülebilir ölçüm belgesi oluşunca otomatik olarak sonrakini başlatır. Hipotezin olumsuz çıkması teknik hata değildir. Bir önceki sonucun özeti yeni kayda bağlanır. Pilotlar kör sonuçların seçimine katılmaz. Başlamadan önce tüm kod ve planlar sabitlenir. Kod düzeltmesi gerekirse yeni yürütmede açıkça belirtilir.

## Ana yöntem

115'in 24 giriş, 64 ortak çıkış ağırlığı ve 20 × 64 tanh kodlayıcısı korunur. Önceki 257 katsayılı kapı kendi eski geliştirme verisinden yeniden öğrenir. Eski kolda seçilen yazımlar, aynı adres ve zaman ile ayrıştırılmış kola da verilir. İkinci kolda, değişen ağırlıklar yalnız seçilen adreslerin çıktısını değiştirecek yönde ilerler. Bu doğrusal cebirle tasarlanmış bir güncellemedir. Her adrese ayrı bir çıktı ağı veya gizli doğruluk bilgisi verilmez. Adresleri ayırma 24 kodu birden tutmayı ve tam satır rütbesini gerektirir.

Yeni kapı 116000–039 eğitiminde iki hızlı rapor ve iki adım geç ulaşan üçüncü raporun geçmişinden öğrenir. Öğretici, ilgili anda henüz görünmeyen ve sonradan ulaşan üçüncü ölçümdür. Son iki adımın henüz gelmeyen ölçümleri eğitimden çıkarılır. Öğrencinin asıl hedefi görmesine izin verilmez. Dört ziyaret sonunda en riskli altı farklı adrese yazılır. Önerinin mevcut işareti değiştirmesi için öngörülen karşıt sonuç olasılığı en az 0,75 olmalı. Bu eşik ve uyku aralığı tasarım kararıdır. Aynı aralıkta son dört gecikmiş sonuçla çalışan basit kural ve eski yöntemle kıyasla. 84 ana yazım ve 24 ek görev güncellemesi aynı kalır. Her grupta doğrusal ayırmanın, seçimin ve gecikmiş kanıtın etkilerini ayır. Eski kodlayıcı sabittir, ortak okuma ağırlığı değişir.

Geçici kanıtları sil. Yalnız kodlayıcı ve ortak çıkıştan 24 eski cevabı yeniden oku. Sonra 12 yeni girdinin her birini iki kez öğret. Korunan kolda ek güncellemeleri eski kodlara dik yönlere yansıt. Eski cevabı geri yazma. Sadece eski başarıyı donduran yöntemlerin görünmesi için yeni görevdeki isabeti ve ilk değişim, dönüş, tekrar değişimin aynı adreste doğru olmasını da ölç. Tam kopya ikizlerinde son işaretler zıt ve bütün gözlemler aynı olduğundan ortalama %50 denetimi zorunlu.

## Önceden belirlenmiş kararlar

Ana 6. oturumda her iki grup ve hem bağımsız hem ortak hızlı hata için ayrı karar ver. Koruma etkisi, eski kapının aynı yazma seçimleriyle ayrıştırılmış kolun eski yönteme kıyasla sağlam adreslerde herhangi bir hasarı azaltması ve aynı adresin üç değişimi birlikte izlemesini beş yüzde puandan fazla düşürmemesidir. Hasar farkında eşli %95 aralığın üst sınırı sıfırdan küçük olmalıdır.

Yeni öğrenilmiş ve ayrıştırılmış adayın uygulama eşiği her dört durumda sağlam adreste herhangi bir hasar ≤%5, üç geçiş birlikte ≥%90, ek eğitimden sonra tüm eski adreslerde doğruluk ≥%95 ve ek görevde ≥%85. Ön koşul sıfır yazmamak, eski işareti aynen tekrarla kontrolünü değişim izleme bakımından geçmek, ek öğretimin eski doğruyu bozmaması ve sızıntı denetimleridir. Daha güçlü üstünlük iddiası için gecikmiş doğruluk ve üç değişimde basit ayrıştırılmış kural karşısında eşli %95 aralıkların alt uçları da pozitif olmalıdır. Saklı 10. oturumun farklı takviminde aynı eşikleri bağımsız raporla. Ek yanıltıcı ve tam kopya koşullarını hiçbir ortalamada gizleme. Dünya biriminde 5.000 eşli yeniden örnekleme. Çoklu sınama düzeltmesi yok. Tek bir ağ eğitiminin farklı dünyaları denenir. Uzmanların farklı görevleri bu sayılara eklenmez.

Kilit öncesi ikinci inceleme. Tanıksız karşılaştırmada aynı kapasitedeki ağı, gecikmiş tanığın sekiz geçmiş girdisi eğitimde ve sınamada sıfırlanarak yeniden eğit. Öğretici iki kolda da eğitimden sonra ulaşan gözlemdir. Bu kontrol yalnız canlı girdinin ek katkısını ölçer. Aynı adres ve zamanda yazılan eski kontrolün adım büyüklüğü her kolun kendi mevcut cevabından yeniden hesaplanır. Son oturumda karşıt ikizlerin takvimi değişmez. Diğer üç ortamda adres başına değişim anları kaydırılır. Çoklu saldırı görevlerinde ortak puan oluşturulmaz.
