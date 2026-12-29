# Birleşim · Bağlarca vektörlerinden 3B bağlantılara

`kafes.egit(x, eski, rapor, model, kol, seed)` bir ikili kayıt ve toplu ölçüm sözlüğü döndürür. Eğitim için `src` ile `temel` Python arama yolunda olmalı. Model QHM 117'deki `yerel117.teach(range(117300,117340))` seçicisidir. Okuma için NumPy ve bu modül yeterlidir.

**Girdiler.** Adresleme ve normalleştirme çağıran tarafta yapılır. Her biri 9 olay taşıyan 27 merkez için 56 bileşenli, merkezden arındırılmış, birim uzunlukta float32 vektör gelir. İlk dört işaret daha önce görülmüş kalibrasyon sonucu, sonraki beş işaret yeni gözlemdir. İkisi de ±1 değer alır. Öğrenme yordamı yeni gizli doğruyu almaz. `oku(blob, x, merkez)` n × 56 sorgu ile 0–26 arasında n tamsayı alır, n adet ±1 işareti döndürür. Aynı girdi aynı merkeze yönlendirilmelidir. Merkez bulma işlemi bu modülün kapsamında değildir.

## Öğrenme

- Tek çevrimsel 3 × 3 × 3 kafeste 27 ortak kaynak, her birinde 56 sabit rastgele katsayı vardır. Başlangıçta her merkez kendi kaynak nöronuna ve dört komşuya bağlıdır. Dört ek komşu önceden belirlenmiştir. Her açık bağlantı bir tanh kaynağından yerel doğrusal çıkışa gider. Kalibrasyonda ilk beş bağlantının ağırlıkları dört eski örnek için sözde tersle öğrenilir. Çok küçük tekil değerler, en büyüğün milyonda biri eşiğinde kesilir. İlk doğru sayısı ölçülür.
- Bağ seçerken önceki ağın dört tahmini ve beş yeni görünür işaret kullanılır. Eski hedefler ilk kalibrasyon ile denetim sayımı dışında verilmez. Eski gözlem sıklıkları bilinmediği için seçicide dört eski tahmine eşit 1,75 ağırlık verilir. Bu, QHM 117'deki toplam yediye karşılık gelir. İlk ağ yeni işaretlerin tümünü biliyorsa merkez uyur. İkili raporun gücü hakkında ek bilgi yoktur. 117 seçicisinin sürekli güven özellikleri bu aktarımda yalnız tam işaret görür.
- `ag` özgün öğrenilmiş seçiciyi, `rastgele` ve `basit` aynı merkezde aynı sayıda ek bağlantı açan iki kontrolü kullanır. Basit kol, QHM 117'nin görünür hata farkını kullanır. `sabit` beş, `tam` dokuz bağlantı kullanır. `korumasiz` öğrenilmiş kolla aynı maskede 117'nin ortak ağırlıklı çözümünü uygular. Bu kol, korumalı çözücüden kayıp işlevi bakımından da farklıdır.
- `uyarlanir` ayrı bir insan kuralıdır. Önce beşli yapıdaki korumalı güncellemeyi dener. Yanlış gözlenen işaret kaldıkça aynı merkeze önceden belirlenmiş sırada birer bağlantı ekler. En az gözlem hatası veren ilk yapıyı saklar. Eşitlikte daha küçük yapı kalır. Karşılaştırmada bu kol ile öğrenilmiş kolun büyüme bütçeleri farklı olabilir.
- Korumalı çözüm eski etkinliklerin satır uzayını tekil değer ayrışımıyla bulur. Yeni satırlardan bu uzayın bileşenleri çıkarılır. Kalan doğrultularda eski çıkıştan yeni rapora olan farkı azaltan, 0,0001 düzenlileştirmeli en küçük kareler adımı uygulanır. Bu bir tasarım kuralıdır. 4 bağımsız eski satır varsa 5–9 etkin ağırlıkta 1–5 serbest yön kalır. Ağırlıklar float32 biçiminde açılıp yeniden okunduğunda eski işaretlerden biri değişirse o merkezdeki güncelleme eski ağırlıklara geri alınır. Eklenen yuvalar açık ve sıfır katsayılı kalır. Geri alma özgün eski etiketi kullanmaz. Yanlış eski cevabı da koruyabilir.
- `ek` tutulan yeni bağlantıların sayısıdır. `buyuyen` büyüyen merkezleri, `uyuyan` başta beş yeni işaretle de uyumlu merkezleri, `degisim` kalibrasyondan sonra değişmiş çıkış katsayılarını, `sayisal_geri` geri alınan merkezleri sayar. `eski_once` başlangıçtaki doğru, `eski_kayip` bunların arasından sonradan yanlış okunan kayıt sayısıdır.

## KFS1 ikili kayıt

Bütün çok baytlı alanlar küçük uçludur. `dogrula(blob)` yapısal doğrulamadan sonra sürüm, kaynak, boyut, bağlantı, ek bağlantı, büyüyen merkez ve bayt sayılarını döndürür. Geçersiz kayıt `ValueError` üretir.

| Sıra | Alan | Bayt |
|---|---|---:|
| 1 | KFS1, 27 ve 56 için birer uint8, toplam bağlantı için uint16 | 8 |
| 2 | 27 × 56 kaynak katsayısı, satır sırasında float32 | 6.048 |
| 3 | Her merkez için bir uint8 bağlantı sayısı | 27 |
| 4 | Merkez sırasında her açık bağlantıya uint8 kaynak numarası ve float32 ağırlık | 5 × bağlantı |
| 5 | Önceki tüm baytların CRC32 değeri | 4 |

Önce 135 bağlantı, en çok 108 ek bağlantı vardır. Kayıt 6.762 + 5 × ek bayttır. Üst sınır 7.302 bayttır. Açılmayan bağlantı, eski olay, hedef, anahtar, izdüşüm, rastgelelik tohumu veya büyüme modeli kayda girmez. Bunlar çıkarım için gerekmez. DKA1 ve yönlendirici, eğitim sırasında okunan eski kayıtlar, geçici çözücü alanları ile adayların hesaplanması bu boyuta dahil değildir.

Yükleyici uzunluğu, başlığı, sonlu değerleri, dosya bütünlüğünü, bağlantı sayılarını, izin verilen komşuları, yinelenmeleri ve kanonik sıralamayı denetler. CRC32 taşıma hatalarını sınamak içindir. Kaynağın kimliğini veya kötü niyetli değişikliklere karşı özgünlüğü kanıtlamaz.

## Ana birleşik yöntem ve eş sayılı kontroller

`birlesik` önce 117'nin öğrendiği seçicinin açtığı bağlantıları tutar. Aynı korumalı çözümden sonra yeni gözlemlerle çelişki kalan merkezlerde bir ek insan kuralı uygulanır. Açılmamış komşuların her biri ayrı deneme kopyasında değerlendirilir. O adımda en az yanlış işaret, eşitlikte en düşük karesel hata ve son eşitlikte ilk komşu seçilir. İlk deneme iyileştirmese de aynı yolda daha büyük yapı denenir. Sıfır hata elde edildiğinde veya dört ek uç dolduğunda durulur. Denenen yol üzerinde en düşük yanlış işaret sayısına ulaşan en küçük yapı saklanır. Bu, bütün bağlantı alt kümelerini taramaz. Uyuyan bölgeler başlangıçta kalır.

`denk_basit` ile `denk_rastgele`, birleşik yöntemin her merkezde sakladığı **toplam ek bağlantı sayısını** alır. İlk kontrol 117'nin görünür hata azalması sıralamasını kullanır. İkinci kontrol dört olası uç arasından aynı sayıda rastgele seçim yapar. Her üçünde de aynı eski kod koruması ve aynı kalibrasyon geçerlidir. Saklanan bağlantı sayısı ve kayıt boyutu eşittir. Ek adayları denemenin çalışma süresi ve geçici maliyeti bu eşitliğin dışında kalır. Birleşik yöntemin kazancı doğrudan öğrenilmiş seçiciye mal edilemez. `ag` ile `uyarlanir` ayrı karşılaştırma sağlar. Yalnız görünen rapora uyumun artması, yanıltıcı raporun düzeltilmesi anlamına gelmez.
