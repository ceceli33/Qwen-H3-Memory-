# QHM 112 ek aktarım · Geri bildirim kaynakları

Bu ek deney eski AVUL 0.4 simülasyonunu ve QHM 111’in 64 birimli sinir ağını kullanır. QHM 112’nin ana 3B sınamasından ayrı değerlendirilir. Duyu ve eylem akışı bütün kollarda aynıdır. Değişen bileşen, belleğin hangi adayı tuttuğudur.

**Geliştirmede seçilen kaynak indirimi tekrarlanabilir bir üstünlük göstermedi.** A ve B’de eski yöntem beş ortamdan üçünü geçti. Yeni aday sırasıyla bir ve iki ortamı geçti. İki grup da 24 yeni başlangıç içerir. Her ortamda 120 sabit ve 120 değişen adres vardır. Hasar, son 48 okumada en az bir kez yanlış okunan sabit adres sayısıdır. Çift yön aynı değişen adresin 48 ve 64. tur sonunda doğru olmasıdır. Geçmek için ortam başına en fazla 6 hasar ve en az 84 çift yön gerekir.

| Ortam | Eski A | Aday A | Eski B | Aday B |
|---|---:|---:|---:|---:|
| Tek kopya | 1 / 112 | 6 / 112 | 4 / 112 | 4 / 112 |
| Seyrek | 0 / 89 | 7 / 90 | 2 / 88 | 7 / 91 |
| Doğal gürültü, üç bağımsız kaynak | 2 / 114 | 8 / 115 | 2 / 115 | 3 / 117 |
| Doğal gürültü, tek kopya | 11 / 115 | 13 / 116 | 12 / 117 | 8 / 114 |
| Doğal gürültü, seyrek | 9 / 84 | 10 / 91 | 10 / 83 | 7 / 93 |
| İlk beş ortam toplamı | 23 / 514 | 44 / 524 | 30 / 515 | 29 / 527 |

Her hücrede önce hasar, ardından çift yön yer alır. Doğal gürültü ve seyrek sonuçta çift yön farkının 24 başlangıç üzerinden 10.000 eşli yeniden örneklemeyle hesaplanan %95 aralığı A’da +1 ile +14, B’de +3 ile +17 adrestir. Normal seyrek ortamda ek hasar farkı A’da +2 ile +12, B’de +1 ile +10 aralığındadır. Aralıklar tek tek karşılaştırmalar için verilmiştir. Çoklu sınama düzeltmesi yapılmadı.

## Neyin katkısını ölçtük?

QHM 111’in ek kanıt kolu, aynı eğitim akışı ve 226 adımla yeniden kuruldu. 5.506 eğitim örneği ve amaç değeri 0,29918469177359486, eski kilit kaydıyla eşleşti. Eski ağırlık dosyaları kullanılmadı. Bütün kollarda bellek hızı, eşik ve çevrimiçi adım sırasıyla 0,18, 0,9 ve 1,1 olarak tutuldu. Yalnız ek çoklu kanıt izlerinin sönümü değiştirildi. Tabanın yerel olumlu ve olumsuz izleri her kolda aynı kaldı.

| Kol | Eğitim başlangıçları | Kaynak indirimi | Destek / itiraz çarpanı | A ve B geçişleri |
|---|---|---|---|---|
| referans | 111500–111511 | Yok | 0,89 / 0,89 | 3 ve 3 |
| yeniden | 112500–112511 | Yok | 0,89 / 0,89 | 3 ve 3 |
| kaynak | 112500–112511 | Var | 0,89 / 0,89 | 1 ve 2 |
| sonum | 112500–112511 | Yok | 0,94 / 0,76 | 2 ve 3 |
| birlesik | 112500–112511 | Var | 0,94 / 0,76 | 1 ve 4 |
| ters | 112500–112511 | Var | 0,76 / 0,94 | 3 ve 3 |

Yol başına aynı dünyanın on adresindeki ulaşmış gözlemler birleştirildi. Yalnız önceki tam turların ilk işaret ve ek yanıt çiftleri sayıldı. Bir yol ilk işareti hiç yalanlamamışsa, n çift sonrasında katkısını 1/(n+2) ile çarptık. En az bir kez yalanladıysa çarpan 1 oldu. Bu katsayı, hep kopyalayan kaynak ile uyuşmazlık olasılığı 0–1 arasında tekdüze olan kaynağa başlangıçta eşit olasılık veren bir varsayımdan türetildi. Uyuşmazlık oranı deneyimle güncellenir. Bu kuralı araştırmacı belirledi. Ağ yolları ve okuyucu katsayılarını öğrendi. İlk işaretle sürekli uyuşmak kaynağın kopya olduğunu kanıtlamaz. Tek bir karşı örnek de kaynağın güvenilirliğini kanıtlamaz. Kaynağın katkısını ayırmak için kaynak ile yeniden kollarını karşılaştırmak gerekir. İkisinin ilk beş ortamda toplam hasarı A’da 44 ve 25, B’de 29 ve 29 oldu.

Sekiz geliştirme başlangıcında (112600–112607) üç indirimli koldan kaynak seçildi. Öncelik geçilen ortam sayısı, ardından hedeflerden toplam sapma ve eski QHM 111 sıralamasıdır. [Ayar kaydı](AYAR.json) A (112700–112723) ve B (112800–112823) okumalarından önce yazıldı. [Ölçümler](SONUC.json) ilk beş ortamın ardından üç tanı ortamını ayrı tutar. Tam kopyada eski kol A ve B’de 102 ve 112, aday 101 ve 107 hasara ulaştı. İkiz ortamlarda tahminler ve son iç durumlar eşleşti. 480. olaydan sonra ulaşan işaretler ters çevrildiğinde ilk 48 turun kararları değişmedi. Ağın gözlem arayüzüne doğru yanıt, değişen adres listesi veya görev etiketi verilmedi.

**Sonradan sorulan soru.** Seyrek ortamda 32. turun sonuna kadar üç yolun da en az bir kez ilk işarete itiraz ettiği dünya sayısı A’da 0/24, B’de 1/24 idi. 48. tur sonunda 21/24 ve 24/24 oldu. İlk dönemde yetersiz kanıtın kopya şüphesi sayılması yararlı yanıtları bastırmış olabilir. Bu gözlem nedenselliği göstermez. [Tanı sayımları](TANI.json) alındıktan sonra ayar değiştirilmedi.

## Yerel tekrar

QHM 112 kökünden çalıştırın. QHM_111 ortam değişkeni önceki teslim dizinini, QHM_T170 yerel AVUL T170 kaynak dizinini göstermelidir. Python, NumPy ve SciPy gerekir. İlk komut daha önce aynı beş akış üretildiyse atlanır.

```sh
python3 -B uret.py
python3 -B alan/paket/aktar.py sec
python3 -B alan/paket/aktar.py sinama
python3 -B alan/paket/tani.py
```

Mevcut kayıtlarla tekrar sırasında betikler özetleri değiştirmeden eşitliği denetler. QHM 111’in kaynak dosyaları ile üç geliştirme akışı içerik özetleriyle doğrulanır. Farklı sayısal kitaplıklar, işlemci veya sıkıştırma biçimi birebir eşleşmeyi etkileyebilir. Gözlem akışları, öğrenci parametreleri ve ham çıktılar bu ekin dışında tutulur.
