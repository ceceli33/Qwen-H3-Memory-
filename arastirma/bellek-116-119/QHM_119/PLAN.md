# QHM 119 • Güncel ağı yerinde düzeltmek
29 Aralık 2026 · 10 otomatik CPU turu · Ön plan

Bağlarca DKA1 v2 içerik sözleşmesi 24 görsel + 32 işitsel dörder bitlik değer = 28 bayt. Zaman ve duyu üst bilgisi dahil 32 bayt. Denetim ve eğitim izleri ayrıca sayılır. Kodlayıcı ve 118 başlangıç üreticisi sabit. Çalışmada ayrı alt deneyler bulunur. Her koldaki yeteneğin tek bir sürekli öğreniciye taşındığı sonucuna varılmayacak.

1. 118 son modelini aç, 126 cevap ve kod biçimini doğrula. 119’un düzelteceği bölge/sinyal tanımlarını kontrol et.
2. Yerel koruma hesabının sayısal pilotu. Bölgeye düşen beş korunan yön ve dört değişebilir bağlantı. Geçmiş örnekler, eski ağ ve gizli hedefler yerel düzelticiye verilmeyecek.
3. QHM 30'dan uyarlanan, yalnız ayırt edici gözlemde fayda izini söndüren karşılaştırma. Sabit ve değişen dünyaları ayrı tut.
4. Kullanılmayan bağların sönmesi, önemli ve nadir olayların yeniden gelişi. Etkin bağ sayısı eşit basit yöntemle kıyas.
5. Sınırlı izlerle uyku benzeri ağırlık pekiştirme. Aynı kanıtlı uyanık kontrol, rastgele iz seçimi, yanlış tanıklar.
6. 20 yeni dünya A. 27 bölgede 108 tarihsel, 27 sonradan korumaya alınan ve 108 düzeltilebilir karar. Sabit, tam geçmiş, yerel ve basit karşılaştırmalar.
7. Ayrı 20 dünya B. Aynı ölçümler. Bağların yararı ve seyrek değişimde yeniden çözüm.
8. Stres. Gizli kopyalar, yanıltıcı geçici ihtiyaç, tam ve eksik kanıt, önceki başarılı yanıtların zarar görmesi.
9. Maliyet. Aynı koşullarda aday sayısı, bağlantı sayısı, gerçek CPU süresi ve erişilebiliyorsa enerji sayacı. Karar değişmiyorsa yeniden çalışmayı atlama. Süreler ayrı dosyada tutulur.
10. Örnek ağı bağımsız süreçte aç. 28 baytlık kayıtlar, sayımlar, tekrar, yükleme ve teknik kararlar. Kopya dizinde tam tekrar.

## Ana kararlar

- Ana A ve B koşullarında ilk bildirim yaklaşık %25, sonraki iki bildirim ayrı ayrı %10 hata olasılıklı. Yeni ve önceki doğru kayıpları ayrı gösterilir. Önceki ve yeni koruma grubunda sıfır kayıp aranır. Sıfır kayıp her cevabın baştan doğru olduğu anlamına gelmez.
- Yerel düzeltme, ilk duruma göre iki grupta da daha çok doğru vermeli. Tam geçmişe göre farkın %95 alt sınırı her grupta −2 yüzde puanın üstünde mi? Dünya bazında 5.000 eşli örnekleme. Çoklu sınama düzeltmesi yok. Tüm yöntemlere aynı gözlemler verilir. Yerel yöntemler önceden belirlenen sınırlar içinde bağlantı açıp kapatır. Gerçek hedef puanlama içindir.
- Yeni seçimin işe yarayıp yaramadığını aynı bilgiyle, sadece bağlantı kapatan ve izin verilen bütün bağlantıları açan yöntemler üzerinden de incele. Fayda ve ek maliyeti ayrı göster.
- Az işlem, hız ve enerji ayrı iddialardır. Eşit karar verip işlem azaltan yol tercih edilir. Gerçek joule sayacı yoksa elektrik tasarruf oranı bildirilmeyecek.
- Her tur ayrı bir süreçtir. Teknik hata otomatik geçişi durdurur, bilimsel olarak olumsuz bulgu rapora girer. Eski 118 deneyleriyle aynı olmayan koşullar doğrudan kıyaslanmaz.

## Sayısal ayrıntılar

Her bölge için güncel ilk beş işaret korunur. İlk 4'ü eski, beşinci gün içinde gelen ve ilk bildirimi tutarlı olan bir örnektir. 5 × 4 adet float32 katsayı yönü belirler. Artık hata ve en küçük marjla bölge başına 22 sayı, toplam 2.376 baytlık yardımcı özet çıkar. Son dört olay bölge başına 112 bayt, 27 bölgede 3.024 bayttır. 118'in tam geçmiş yöntemine beşinci kayıt da geri sunulur. Yerel seçici bu kaydı ayrıca kullanmaz. Yön özetini bir kez çıkarmak için korunan örnekler gereklidir. Bu, özet maliyeti olan bir yöntemdir.

118 ile aynı başlangıç üreticisi kullanılır. Her bölge için ilk dört olayda başlangıç kalibre edilir. 5. olaydan itibaren ilk rapora göre 118 seçicisi ile güncel ağ elde edilir. Düzeltme ilk rapor ve iki ek raporun çoğunluğuna dayanır. Üçüncü rapor sadece ilk ikisi ayrışıyorsa istenir. Benzetici tüm raporları eşli kontroller için önceden üretir. İstenen üçüncü gözlem sayısı fiziksel bir sensörün enerji ölçümü değildir. Şüphe odaklı denetimi aynı sorgu sayılı rastgele denetimle kıyasla. Her yerel değişim turu bir kez güncellenir. Yön özetinin çok sayıda ardışık yazımda yeterliliği açık sorudur.

08'de ayrıca ayrı bir etkin bağ faydası sınaması vardır. 8 ek rapor boyunca bağlantı devre dışıyken değişen kararlara göre yarar güncellenir. Negatif olanlar, etkisiz olanlar ve rastgele eş sayılı bağlar incelenir. Birden çok bağı aynı anda kapatmanın verebileceği ek zarar ayrı sayılır. Gerçek hedefler sadece değerlendirmede kullanılır.

Tohumlar · Pilot 729001. Ayırıcı kanıt 729000 ayrı üreteçli 96 dünya. Zayıflama 729100 ve uyku 729200 başlangıçlı 32'şer dünya. Ana gruplar 729300–319 ile 729400–419. Ek yükler 729500, 729520, 729540, 729560, 729580 başlangıçlı 8’er dünya. Maliyet karşılaştırması pilotun güncel modelini kullanır. QHM 115 yerel yedeği geçmiş notunda tutulur, bu turda tam eski ağı saklama yoktur.
