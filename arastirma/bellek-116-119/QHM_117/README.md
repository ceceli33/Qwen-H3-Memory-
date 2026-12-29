# QHM 117 • İhtiyaca göre kapasite artışı

29 Aralık 2026 • CPU • 10 ardışık oturum ve tam tekrar

Bu paketin ana sorusu, önemli bir kaydı koruyarak yeni kayıt öğrenmenin mevcut ağırlıklarla artık mümkün olmadığı durumda ağın kendi gözlemleriyle büyüyüp büyüyemeyeceğidir. Kısa yanıt, kontrollü görevde büyümenin işe yaradığıdır. Öğrenilmiş büyüme kararının basit bir kurala üstünlüğü ve gereksiz büyümeyi kendiliğinden durdurması gösterilemedi.

## Kanıt haritası

| Oturum | Ne yapıldı | Sonuç dosyası |
|---|---|---|
| 01 | QHM 116 ana ölçümlerinin tamamını yeniden üretme, 64 yönün dolması | [01](sonuclar/01.json) |
| 02 | Büyüme pilotu | [02](sonuclar/02.json) |
| 03 | Bölgesel büyüme ve eski öncelikler pilotu | [03](sonuclar/03.json) |
| 04 | Yan ağ, duyusal iz ve uyku pilotu | [04](sonuclar/04.json) |
| 05 | Bağımsız deney ve aldatma pilotu | [05](sonuclar/05.json) |
| 06 | İki yeni dünya grubunda dört ana ölçüm | [06](sonuclar/06.json) |
| 07 | Yerel ağ, eşit sayıda farklı bağ, önem ve yanıltma | [07](sonuclar/07.json) |
| 08 | DKA1, geçici öğrenme, tanık ve yalnız ana ağdan okuma | [08](sonuclar/08.json) |
| 09 | Kırmızı takım, gerçeği saklayan ve taklit eden kaynaklar | [09](sonuclar/09.json) |
| 10 | Gereksiz büyüme, değişken yük, tanık ve belleğin yeniden dolması | [10](sonuclar/10.json) |

Koordinatör ana ağı, sınama planını, otomatik yürütmeyi ve denetimi hazırladı. Üç ayrı uzman ajan yerel bağlantıları, duyusal yan ağı ve kırmızı takım deneyini üstlendi. Uzmanlar diğer kolları da okuyup kilit öncesinde uyarı yaptı. Duyusal deneyde aynı adreslere tanık değerini yazma, ana deneyde aynı toplam genişliğe sahip zamanlama, ayrı tanık ve durgunlukta yazmayı durdurma kontrolleri bu aşamada yer aldı. Oturumlar ayrı Python süreçleridir. Bunlar on ayrı sohbet veya on farklı yapay zekâ modeli değildir. Bu dört deney kolu birbiriyle ilişkili bilimsel soruları ayrı küçük ağlarda sınar.

## Birinci sonuç • Öğrenme yöntemi ile büyümenin ayrılması

Her dünya 24 önceden bilinen, 60 yeni rastgele ikili ilişkiden oluşur. Her ana grupta 48 dünya var. Bağımsız ve ortak gürültü koşulları önceki görevde aynı dünyaların eşli sürümleridir. 192 ölçüm 96 ayrı dünya tohumunu kullanır. Toplamlar betimseldir. Her bir koşulun kararı ayrıca verilir. Doğrudan işaret alan yeni öğrenme evresinde aynı adresler tekrar sorulur. Sonuçlar açık uçlu zekâ, gerçek kamera verisi veya ezberlenmemiş örneklere genelleme ölçmez.

| Grup ve eski gözlem | İlk 12, QHM 116 | Tüm yeni, sabit 64 | Tüm yeni, öğrenilmiş büyüme | Son 12, öğrenilmiş büyüme | Kazanç ve %95 aralık, yüzde puan |
|---|---:|---:|---:|---:|---:|
| A bağımsız | %65,45 | %82,50 | %99,31 | %97,57 | +16,81 [15,56–18,12] |
| A ortak | %64,58 | %82,01 | %99,06 | %96,53 | +17,05 [15,63–18,54] |
| B bağımsız | %63,54 | %81,84 | %99,72 | %99,31 | +17,88 [16,84–18,89] |
| B ortak | %64,76 | %82,08 | %99,69 | %99,31 | +17,60 [16,53–18,65] |

İlk 12 adreste 1.488/2.304 doğru, büyümeden ortak çözümle 2.304/2.304 oldu. İlk üç blok boyunca ağ 64 birimde kaldı. Önceki 24 ve sonraki 36 kayıt birlikte 60 yöne ulaştı. Sonraki blok 12 ek kayıt istediğinde tüm dünyalarda yeni birimler açıldı. Son çıkışlarda doğru olan 4.600 eski kararın hiçbiri bozulmadı. İlk evreden gelen sekiz yanlış da kaldı. Bu koruma kayıt anahtarlarının yeniden kullanıldığı sayısal bir kısıttır. Sonuçlar QHM 116’nın eski bir ağırlık dosyasını açarak değil, aynı kod ve eğitimi çalıştırıp her yeni dünyada oluşan ağırlıkları sürdürerek elde edildi.

Öğrenilmiş büyüme 11.456/11.520, sabit 64 ise 9.459/11.520 doğru verdi. Basit kural ve baştan geniş ağ 11.520/11.520 doğru verdi. Sabit 96’nın ilk 64 birimi aynı eski evreden gelir, ilave 32 birim yeni görev öncesinde sıfır çıkışlı eklenir. Öğrenilmiş seçiciye göre ortalama genişliği biraz daha yüksek olan basit kural, deneme yazımında herhangi bir yanlış varsa tekrar büyür. Aday 1.499 deneme çözümü ve 1.497 seçici değerlendirmesi kullandı. Sabit 64 ile 96 ayrı ayrı 960, basit kural 1.524 çözüm çağırdı. Doğrusal denklem boyutları farklıdır.

Geriye dönük karşılaştırmaların tümü aynı nihai büyüklüğü alır. Baştan açma 11.472, rastgele zaman 11.417, toplam genişliği de koruyan alternatif zamanlama 11.335 doğru verdi. Son karşılaştırmada 192 yürütmenin 54’ünde farklı takvim kurulabildi. Diğerlerinde aynı takvim kaldı. Eşleştirme eğitim maliyetini denkleştirmez. Ana seçici bu son karşılaştırmada dört koşulda da önde, basit kural ve baştan açmaya karşı üstünlük yok.

## Sınırlar ve diğer kollar

- **Yerel ağ.** Yoğunda A ve B için 810 bölgede 571 ve 564 bağlantı açıldı. Rastgeleye karşı 147 ve 157 ek doğru, basit seçime karşı yalnız birer doğru artışı var. Önemli eski hasar eşit öncelikte 19 ve 18 iken sıklıkla 1 ve 0 oldu. Toplam eski hasar 153 ve 160’tan 254 ve 259’a çıktı. Sıklık ağırlıklı maliyet de 210 ve 214’ten 257 ve 259’a yükseldi. Yalnız seçilen ölçüte bakmak bu kaybı saklar.
- **Yan ağ.** İlk raporların her grupta 480/480’ini öğrendi, gerçek karşılığı 360/480 doğru. Esnek büyüme, sabit genişlik ve aynı maske yaklaşımı birbirine yakın kaldı. Eski kodları koruyan izdüşüm kaldırıldığında 24 eski olay koşulunda 720 üzerinden 287 ve 290 doğru kaybedildi. Son okumada yalnız 7.428 baytlık ana ağ, yeniden sunulan duyusal ipuçlarını aldı. Kusursuz tanık doğrudan doğru işareti açığa çıkarır.
- **Kırmızı takım.** Her grupta 30 dünya, 180 ek nöron üst sınırı. Yoğun baskıda aday 11 ve 4 gereksiz büyüme yaptı. Aynı yolda üç destek arayan basit kural da 11 ve 4. Tümü sahte baskıda 46 ve 22 gereksiz açılış, basit kuralda 24 ve 7. Ortak yanlışta açılan 91 ve 105 gereksiz nöron dürüst veri geldikten sonra da kaldı. İlk evredeki hasar 16, son durum dört adım boyunca ölçülür. Aynı gözlemi veren ters hedefli ikizler ayrışan kanıt gelince 353/360 ortak doğruya ulaştı.
- **Zorlama.** Durgunlukta ağın ilk kararları zaten doğrudur. Çıkışı yine de ±1’e uydurmak yeni hata baskısı yaratır. 31/32 ve 32/32 dünyada büyüme oldu. 79 ve 81 sekizli eklendi. Programlı durdurma ile sıfır ekleme ve tam isabet sağlandı. Tavanı aşan yükte son blok %49,74 ve %47,66. Aynı yanlış geri bildirimde tüm yeni %74,74 ve %75,05. Ayrı tanık ile %81,88 ve %82,81. Eşik %85’ti.

Bir sonraki deney için öneri, kalıcı açılıştan önce yazmadan bekleme, geçici ekleme ve kalıcı ekleme arasında seçim yapmayı sonradan gelen kanıtla öğretmektir. Aynı miktarda bilgi, işlem ve bellekle basit kurala karşı sınanmalı. Yanlış eklemeler geri çekildiğinde kaybedilen yeni beceriler ayrıca sayılmalı. Bu pakette o deney çalıştırılmadı.

## Dosyalar ve tekrar

[Ön plan](PLAN.md), [yerel](yerel/PLAN.md), [duyu](duyu/PLAN.md), [kırmızı takım](red/PLAN.md), [kilit](KILIT.json), [ilk koşu](sonuclar/ZINCIR.json), [tekrar](denetim/TEKRAR.json), [ölçümler](denetim/ANA.csv). Bağlarca kaynak ve lisansı duyu altında. Temel dizini yalnız geçmişten gerekli kaynakları ve sonucu içerir. Geçmiş deneylerin bağımsız tam paketini temsil etmez.

CSV’de eski, ilk, yeni ve son doğru adetleridir. İlk 12, son ise son bloğun boyutudur. Hasar ilk 24 karar arasında yeni hataya dönen doğru sayısıdır. Ek sekizli grup sayısı, soru iç karar sayısı, ortalama blok sonu genişliğidir. Norm çıkış ağırlıklarının Öklid normu ortancası, sapma en büyük eski çıkış farkı, bayt yalnız ana ağın son ortalama boyutudur. 10. oturumdaki ilk116 değeri temiz referanstır, gürültülü kollarla aynı bilgiye sahip bir rakip değildir.

Python 3.12.16, NumPy 2.3.5, Linux CPU. İnternet, GPU veya kişisel veri gerekmez. Paketi açıp QHM_117 klasöründe çalıştırın.

~~~sh
python3 -B dogrula.py
python3 -B yonet.py --kos yeni_kosu
python3 -B yonet.py --karsilastir yeni_kosu
~~~

İlk komut dosyaları, iki zinciri, sayımları ve kararları sınar. Koşu için henüz var olmayan bir dizin adı seçin. İkinci yürütme temiz kopyada on JSON sonucunu bayt bayt yeniden üretti. Kayıt zamanları farklıdır. Farklı sayısal kitaplıklarda küçük değişiklikler olabilir. Bütünlük kaydı dış zaman damgası veya bağımsız laboratuvar doğrulaması sağlamaz. Öğrenilen ağırlıklar, özel hesap ve klasör bilgileri, gerçek görüntü veya ses dosyası pakette yer almaz.
