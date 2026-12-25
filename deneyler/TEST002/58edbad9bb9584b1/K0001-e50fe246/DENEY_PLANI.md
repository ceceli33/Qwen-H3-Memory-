# QHM TEST002 deney planı

Kilitli kökenlerde (431, 719, 1013) yeni görev eğitilmeden ve ölçülmeden önce sabitlendi. Metni kodun içindedir ve deney kimliğine girer.

## Sorular

1. TEST001'den gelen aynı öğrenilmiş ağ, önceki kuralı korurken erken bir işarete göre hangi davranışın doğru olduğunu seçmeyi öğrenebiliyor mu?
2. Geçmiş bilgisi yeni dizilerde doğru eyleme ve daha uzun yaşama dönüşüyor mu?
3. Sabit kayıt bütçesinde Qwen'in yalnız olay sonrası tepkisi, aynı ağın pekiştirmesine ek yarar sağlıyor mu?

## Çevre: iki kaynaklı geçit

Bir geçit şu sırayla görünür: ihtiyaç işareti (6 su, 7 besin; yalnız ilk adımda), X veya Y, 2-6 nötr işaret, X veya Y, tek kapı kararı. A dünyasında ilk ve son X/Y aynıysa kapı 0 su, kapı 1 besin verir; farklıysa tersi. B'de kapılar yer değiştirir. Doğru kapı, o turda gereken kaynağı verendir. İhtiyacın anlamı iki dünyada da aynıdır.

Bu yüzden karar üç işaretin birleşimine bağlıdır. İhtiyaç, ilk ve son işaretten herhangi biri veya ikisi tek başına tam %50 verir. Ağ stokları, dünyayı, eşitliği, uzunluğu veya doğru kapıyı görmez. Ağ her adımda yalnız güncel işareti ve kendi durumunu kullanır; durum her geçitte sıfırlanır, stoklar sürer.

Fizik: iki stok 4 birimle başlar, üst sınır 6. Her turda gereken kaynaktan 1 tüketilir, kapı kendi kaynağından 1 verir. İkisi birlikte uygulanır, sonra sınır uygulanır. Sıfıra inen stok yaşamı bitirir. Hep doğru seçen ölmez; bu yüzden yaşam uzunluğu tek başına hüküm vermez.

## Paneller

Panel anahtarı 20000 + köken. A ve B aynı temel dizileri kullanır. Bir ara dizinin sekiz varyantı (ihtiyaç, ilk, son) hep aynı bölümdedir.

- Eğitim 320 durum: 8 iki adımlı, 32 üç adımlı ara dizi.
- Yeni birleşim 192 durum: 8 iki adımlı, 16 üç adımlı.
- Uzun gecikme 512 durum (birincil): 4 ve 6 adımlı 32'şer dizi.
- Eski panel: TEST001'in kilitli 16 üçlüsü, dünya başına 64 karar. Bu üçlüler yeni eğitimde ve yeni birleşimde yoktur.
- Yaşam: 32 bölüm, en çok 64 geçit; ara diziler ötekilerden ayrıdır.

## Ağ ve başlangıç

Altı ebeveyn: her köken ve dünyanın kendi TAM_KAYIT ağı. 16 boyutlu gömme, 48 birimli GRU, iki eylem çıkışı, float64. Gömme tablosuna iki satır eklenir: e ve −e, sabit tohumlu. İlk altı satır değişmez. Temiz pakette bulunmayan sonraki-işaret başlığı yeni kurulur (8 işaret, bütün kollarda aynı); eskisinin devamı değildir. Optimizer her evrede sıfırdan başlar.

## Eğitim

Çevrimiçi yaşam (T0'dan T1'e): 8 blok, her blokta 40 gerçek karar ve aynı stok durumundan dallanan 40 karşıolgusal karar; toplam 320 + 320. Gerçek yaşam yalnız ağın seçimiyle sürer. Ölüm bölümü kapatır. Öğrenme blok bitince yapılır: Adam, hız 0,0005, parti 8, tek geçiş. Her blokta 5 ara dizi vardır; hiçbir dizi iki blokta geçmez.

Sonuç ölçüsü: gereken kaynağın stoku korunduysa +1, azaldıysa −1. Kayıp TEST001'dekidir: L = |r| · log(1 + exp(−r · y · (s1 − s0))). Sonraki işaret kaybı 0,05 ağırlıkla, yalnız gerçek adımlarda eklenir. Bölen, geçerli adım sayısıdır.

Pekiştirme (T1'den T2'ye): 300 güncelleme, parti 16, yeni Adam, hız 0,002, gradyan normu en çok 1. Korumalı kollarda her partide 12 yeni, 4 eski kayıt bulunur. Eski kayıtlar, aynı ebeveynin TEST001 eğitim yaşamından seçilen, sonuç vermiş 32 olaydır; 56 yeni kayda ektir.

T3: yalnız gömme, GRU, eylem çıkışı ve ham işaretler yalıtılmış yeni bir Python sürecinde açılır. Kararlar T2 ile aynı, puan farkı en çok 1e-8 olmalıdır. Ebeveyn ağırlığı geri takılır, sonra yeni ağ yeniden takılır.

## Yazma kapısı ve kollar

TEST001'in kapısı değişmeden kullanılır. Bir bloğun faydası (64 altküme denemesi, 10 olay, 10 küçük adım, yalnız kopyada) sonraki blok yaşandıktan sonra bilinir ve yalnız sonraki seçimleri etkiler. İlk blok rastgeledir. Blok başına 80 olaydan 7'si, toplam 56 kayıt.

- YENİ_AĞ: Qwen yok, rastgele kayıt. Birincil aday budur ve sonradan değiştirilmez.
- Q_TEPKİ: gerçek olayın sekiz sayılık tepkisi, yalnız seçime.
- Q_KARIŞIK: blok içinde sabit noktası olmayan permütasyonla yanlış olaya bağlı tepki. Aynı metne denk gelenler ayrıca sayılır.
- BASİT_SONUÇ: yalnız olay metninin değişim türü (artış +1, azalış −1, sabit 0), kalan yedi değer sıfır. Bu çevrede sabit = korundu, azalış = kaybedildi; yani getiriyle birebir aynı bilgidir.
- KİMLİK: metne bağlı sabit rastgele sekiz sayı.
- KORUMASIZ: YENİ_AĞ'ın aynı 56 kaydı, eski örnek yok, partide 16 yeni.
- TAM_KAYIT: 640 olayın hepsi. Eşit bellek kıyasına girmez.

Çevrimiçi yaşam ve fayda her köken ve dünya için bir kez hesaplanır; yedi kol aynı T1'den başlar.

## Olay metni

TEST001'in 48 satırlık sözlüğü ve satır sırası aynen kullanılır; böylece gerçek T4 tablosu yeniden kullanılabilir. Metin, o turda tüketilen kaynağın stokundaki net değişimi anlatır: su ve tahıl için dört yazım kalıbı. Bu fizikte gereken stok ya sabit kalır ya azalır; 16 satır etkindir, net artış oluşmaz ve üretilmez. Qwen'e dizi, kapı, dünya, sayı veya ödül verilmez.

Bilinen sonuç: iki kapılı görevde bir kararın iki sonucu aynı bilgiyi taşır, bu yüzden getirinin yönü hangi anının yararlı olduğunu söylemez. Kaynağın adı ise söyleyebilir, çünkü besin turları ebeveynin kuralını tersine çevirir. KİMLİK kolu bu bilgiyi anlam olmadan da öğrenebilir.

## Ölçüler ve hükümler

Hükümler ayrıdır ve birleştirilmez.

- Yeni örüntü (kol başına, her üç kökende): uzun panelde A ve B birlikte doğru en az %75; iki dünyada da ihtiyaç işareti çevrilince iki kararı da doğru çift oranı en az %70; ihtiyaç işaretinden sonra durumu sıfırlamaya göre en az 15 puan üstünlük; temiz açılış tam. Hepsi geçerse OLUMLU, kökenler ayrışırsa BELİRSİZ, hiçbiri geçmezse eşik altı.
- Eski beceri: her eski panelde en az 60/64 ve kayıp en çok 4 karar.
- Yaşam: aynı T3 ağının geçmişi açık eksi her adımda sıfırlanmış hali, aynı bölüm anahtarlarıyla geçilen geçit farkı. %95 alt sınır sıfırın üstünde ve üç köken de pozitifse katkı yazılır. İhtiyaç sonrası sıfırlama ikinci ölçüdür.
- Qwen: 0, 25, 75, 150 ve 300. güncellemede uzun paneldeki log kaybının trapez alanı / 300. Ana fark Q_KARIŞIK eksi Q_TEPKİ: %95 alt sınır sıfırın üstünde ve üç köken pozitif olmalı. Ek yarar için BASİT_SONUÇ ve KİMLİK farklarının %97,5 alt sınırı da sıfırın üstünde ve eski beceri korunmuş olmalı. Yalnız ana fark geçerse "doğru eşleme yararlı, Qwen'e özgü yarar gösterilmedi" yazılır.

Belirsizlik: 4.000 yeniden örnekleme; önce köken, sonra ara dizi grubu (uzunluk katmanlı, sekiz varyant ve iki dünya birlikte) ya da yaşam bölümü. Bir köken dışarıda bırakılmış ortalamalar verilir.

Ek ölçüler: tek dünya doğruluğu, durum takası, her adımda ihtiyaç sondası (yalnız eğitim dizilerinde öğrenir), puan farkı ve marj, T1 gövdesi donukken yalnız çıkışı eğitme, T0 gövdesine aynı kayıtlarla en iyi doğrusal çıkış, düşük stokta geçen tur, tükenen kaynak, ilk ölüm.

Aracılık: Q_TEPKİ bankası diske yazılıp Qwen verisi olmadan yeniden pekiştirilir; bütün ağırlıkların özeti aynı kalmalıdır. Kalmazsa ilgili hüküm geçersizdir.

Karar anında geçici bankayı okuyan yol yoktur; anı açık/kapalı ölçümü bu yüzden yoktur.

## Tasarım aşaması

Altı ayrı tasarım kökeni (11, 23, 37, 53, 71, 83) ve uydurma tepki kullanıldı. Kilitli ebeveynlerde yalnız TEST001 doğrulaması yapıldı.

- Çevrimiçi hız üç değerde denendi (0,0005 · 0,001 · 0,002). TEST001'deki 0,0005 korundu; T1'de tek dünya doğruluğu ortalama %60 kaldı ve pekiştirmeye yer bıraktı.
- Kapasite 56 ve 112 denendi. Görev belgesindeki 56 korundu.
- Öteki bütün ayarlar belgedeki öneridir. Eşikler değişmedi. Eski kayıt sayısı (32) denenmeden seçildi.
- 56 kayıtla YENİ_AĞ uzun panel ortak doğruluğu: 74, 100, 99, 88, 100, 99. KORUMASIZ kolda eski beceri 64'ten 20-64 aralığına indi.
- Sonra yazılım provası (9001, 9002, 9003) çalıştırıldı: YENİ_AĞ 58, 79, 86; 6 adımlı dizilerde belirgin düşüş. Bu görüldükten sonra hiçbir ayar değiştirilmedi.

Beklenti: 6 adımlı gecikmeye aktarım kökene göre çok değişiyor. Üç kökenin birden eşiği geçmemesi, yani BELİRSİZ hüküm, olağan bir sonuçtur.
